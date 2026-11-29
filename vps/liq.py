#!/usr/bin/env python3
"""The liquidation collector (TZ-88): the public liquidation streams of BTC's USDT perpetual on Binance, Bybit and
OKX, each event in its venue's one-minute bucket, kept RETAIN_H hours beside the spans each stream was live, and
written to /var/lib/crypto-auto/deriv.json every WRITE_S seconds -- map section 10, row "Liquidations reach the answer
from OKX alone". Methodology section 16 step E reads the file first; vps/press.py sums it with window().

    liq.py [--out PATH] [--minutes N]      the service; with --minutes, N minutes, then the record and exit 0

Runs no model, holds no credential and sends no message. Imports `websocket` from Ubuntu's python3-websocket, as
vps/announce.py does, and adds no header of its own to a handshake; everything else is the standard library. A
handshake answered 403, 418, 429 or 451, or a subscription refused, ends that venue until the program restarts
(methodology section 16); any other failure reconnects at FIRST_S doubling to MAX_S. A stream is live from its
subscription's answer -- Binance's from the handshake -- while a frame arrives within LIVE_S, and its span ends at
its last frame, never at the moment the silence was noticed. Binance's stream is a snapshot, at most one order a
second, so its sums are a floor. Time is UTC everywhere.

An event counts only where its stamp lies within STRAY_MS of its message's arrival (TZ-89); any other is a stray,
never bucketed, recorded by its arrival minute with its offsets, and a venue's cover restarts after its last stray --
map section 10, row "The record dates its sums by the exchange and its coverage by the clock". The record is v 2; one
of any other version starts new.
"""
import argparse
import json
import math
import os
import resource
import signal
import sys
import threading
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

OUT = common.STATE_DIR + "/deriv.json"
V = 2                           # the record's version: 2 since TZ-89, every bucket stamp-checked against its arrival
SYMBOL = "BTCUSDT"
MINUTE_MS = 60_000
HOUR_MS = 3_600_000
WINDOW_MS = 24 * HOUR_MS        # methodology section 16 step E: the 24 hours before the freeze
RETAIN_H = 25                   # the window, and the hour a freeze may lie past the last write
WRITE_S = 60
PING_S = 20                     # Bybit's documented heartbeat; OKX closes a connection silent for 30 s
LIVE_S = 3 * PING_S             # three heartbeats unanswered: the stream is dead
STRAY_MS = LIVE_S * 1000        # a stamp further from its arrival than the silence that ends a span is a stray
FIRST_S, MAX_S = 5, 300         # reconnect delays, vps/announce.py's
REFRESH_S = 23.5 * 3600         # Binance closes a connection at 24 hours
HOLD_CODES = (403, 418, 429, 451)       # methodology section 16: a refusal ends that endpoint's reads
OKX_CT = 0.01                   # BTC per BTC-USDT-SWAP contract (methodology section 16 step E)
# name, URL, subscription, heartbeat -- None is a ping frame (Binance answers it with a pong frame)
VENUES = (
    ("binance", "wss://fstream.binance.com/market/ws/btcusdt@forceOrder", None, None),
    ("bybit", "wss://stream.bybit.com/v5/public/linear",
     '{"op":"subscribe","args":["allLiquidation.BTCUSDT"]}', '{"op":"ping"}'),
    ("okx", "wss://ws.okx.com:8443/ws/v5/public",
     '{"op":"subscribe","args":[{"channel":"liquidation-orders","instType":"SWAP"}]}', "ping"),
)
NAMES = tuple(v[0] for v in VENUES)


def num(value):
    """A finite positive float, or None."""
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) and out > 0 else None


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def events(venue, doc):
    """The liquidations of BTC's USDT perpetual one message carries: (ms, side, USD), side +1 where a long position
    was liquidated and -1 a short -- Binance's SELL order, Bybit's Buy position side and OKX's long position side
    (its sell order where no position side is named) close a long."""
    out = []
    if not isinstance(doc, dict):
        return out
    if venue == "binance" and doc.get("e") == "forceOrder" and isinstance(doc.get("o"), dict):
        o = doc["o"]
        px, qty = num(o.get("ap")), num(o.get("z"))
        if px is None or qty is None:
            px, qty = num(o.get("p")), num(o.get("q"))
        rows = [(o.get("s"), o.get("T"), {"SELL": 1, "BUY": -1}.get(o.get("S")), px, qty)]
    elif venue == "bybit" and doc.get("topic") == "allLiquidation." + SYMBOL and isinstance(doc.get("data"), list):
        rows = [(d.get("s"), d.get("T"), {"Buy": 1, "Sell": -1}.get(d.get("S")), num(d.get("p")), num(d.get("v")))
                for d in doc["data"] if isinstance(d, dict)]
    elif venue == "okx" and (doc.get("arg") or {}).get("channel") == "liquidation-orders" \
            and isinstance(doc.get("data"), list):
        rows = []
        for row in doc["data"]:
            if not isinstance(row, dict) or row.get("instId") != "BTC-USDT-SWAP":
                continue
            for d in row.get("details") or []:
                if not isinstance(d, dict):
                    continue
                side = {"long": 1, "short": -1}.get(d.get("posSide")) or {"sell": 1, "buy": -1}.get(d.get("side"))
                sz = num(d.get("sz"))
                rows.append((SYMBOL, d.get("ts"), side, num(d.get("bkPx")), sz * OKX_CT if sz else None))
    else:
        return out
    for sym, t, side, px, qty in rows:
        t = num(t)
        if sym == SYMBOL and t is not None and side is not None and px is not None and qty is not None:
            out.append((int(t), side, px * qty))
    return out


def split(evs, arrival_ms):
    """Events against the moment their message arrived: (kept, offsets) -- an event counts where its stamp lies
    within STRAY_MS of the arrival, and every other is a stray, its offset the arrival less its stamp (TZ-89)."""
    kept, offsets = [], []
    for ev in evs:
        off = arrival_ms - ev[0]
        if abs(off) <= STRAY_MS:
            kept.append(ev)
        else:
            offsets.append(off)
    return kept, offsets


def answer(venue, doc, text):
    """`ok` for the subscription's confirmation, `refused` for its refusal, None for anything else."""
    if not isinstance(doc, dict):
        return None
    if venue == "bybit" and doc.get("op") == "subscribe":
        return "ok" if doc.get("success") is True else "refused"
    if venue == "okx" and doc.get("event") == "subscribe":
        return "ok"
    if venue == "okx" and doc.get("event") == "error":
        return "refused"
    return None


def merge(spans):
    """Spans [from, to] in ms, sorted and merged where they touch."""
    out = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def window(venue, lo_ms, hi_ms):
    """One venue of the record over [lo_ms, hi_ms): (long USD, short USD, events, covered ms) on the whole minutes
    inside it -- a bucket counts only where its whole minute lies inside, so no event stamped after hi_ms is summed --
    and the covered ms of those same minutes from the minute after the venue's last stray before their end: a stray
    proves the stream's stamps disagreed with its clock, so no hour before it is cover, and a stray row that cannot
    be read leaves none (TZ-89). The one sum of the record, the press's and the record's own `h24`."""
    a = -(-lo_ms // MINUTE_MS) * MINUTE_MS
    b = hi_ms - hi_ms % MINUTE_MS
    lg = sh = 0.0
    n = 0
    for row in venue.get("buckets") or []:
        try:
            m, x, y, k = int(row[0]), float(row[1]), float(row[2]), int(row[3])
        except (TypeError, ValueError, IndexError):
            continue
        if a <= m and m + MINUTE_MS <= b:
            lg, sh, n = lg + x, sh + y, n + k
    since = a
    for row in venue.get("strays") or []:
        try:
            m = int(row[0])
        except (TypeError, ValueError, IndexError, KeyError):
            m = b - MINUTE_MS
        if m < b:
            since = max(since, m + MINUTE_MS)
    cov = 0
    for span in venue.get("spans") or []:
        try:
            s0, s1 = int(span[0]), int(span[1])
        except (TypeError, ValueError, IndexError):
            continue
        cov += max(0, min(s1, b) - max(s0, since))
    return lg, sh, n, cov


def strays(venue, lo_ms, hi_ms):
    """One venue's strays whose arrival minute lies whole inside [lo_ms, hi_ms), the minutes window() reads:
    (count, least offset ms, greatest offset ms), an offset being the arrival less the stamp; a row that cannot be
    read counts one, with no offset."""
    a = -(-lo_ms // MINUTE_MS) * MINUTE_MS
    b = hi_ms - hi_ms % MINUTE_MS
    k, lo, hi = 0, None, None
    for row in venue.get("strays") or []:
        try:
            m, c, x, y = int(row[0]), int(row[1]), int(row[2]), int(row[3])
        except (TypeError, ValueError, IndexError, KeyError):
            k += 1
            continue
        if a <= m and m + MINUTE_MS <= b:
            k, lo, hi = k + c, x if lo is None else min(lo, x), y if hi is None else max(hi, y)
    return k, lo, hi


class Store:
    """Every venue's buckets, strays, closed spans and open span, under one lock."""

    def __init__(self):
        self.lock = threading.Lock()
        self.v = {name: dict(buckets={}, strays={}, spans=[], open=None, state="down", status=None, error=None,
                             connects=0) for name in NAMES}

    def add(self, venue, evs):
        with self.lock:
            b = self.v[venue]["buckets"]
            for t, side, usd in evs:
                cell = b.setdefault(t - t % MINUTE_MS, [0.0, 0.0, 0])
                cell[0 if side > 0 else 1] += usd
                cell[2] += 1

    def stray(self, venue, arrival_ms, offsets):
        """Strays by their arrival minute: count, least and greatest offset."""
        with self.lock:
            cell = self.v[venue]["strays"].setdefault(arrival_ms - arrival_ms % MINUTE_MS, [0, None, None])
            for off in offsets:
                cell[0] += 1
                cell[1] = off if cell[1] is None else min(cell[1], off)
                cell[2] = off if cell[2] is None else max(cell[2], off)

    def live(self, venue, start, last, connected=False):
        with self.lock:
            v = self.v[venue]
            v["open"], v["state"], v["status"], v["error"] = [start, last], "live", None, None
            v["connects"] += 1 if connected else 0

    def down(self, venue, state="down", status=None, error=None):
        with self.lock:
            v = self.v[venue]
            if v["open"] is not None:
                v["spans"] = merge(v["spans"] + [v["open"]])
                v["open"] = None
            v["state"], v["status"], v["error"] = state, status, error

    def load(self, path, now_ms):
        """The previous process's buckets, strays and spans, so that a restart costs its own gap and no more; a venue
        whose strays cannot all be read starts new."""
        try:
            with open(path, encoding="utf-8") as fh:
                doc = json.load(fh)
        except (OSError, ValueError):
            return False
        if not isinstance(doc, dict) or doc.get("k") != "deriv" or doc.get("v") != V or doc.get("symbol") != SYMBOL:
            return False
        venues = doc.get("venues") if isinstance(doc.get("venues"), dict) else {}
        with self.lock:
            for name in NAMES:
                v = venues.get(name)
                if not isinstance(v, dict):
                    continue
                buckets, spans, strayed = {}, [], {}
                try:
                    for row in v.get("strays") or []:
                        strayed[int(row[0])] = [int(row[1]), int(row[2]), int(row[3])]
                except (TypeError, ValueError, IndexError, KeyError):
                    continue
                for row in v.get("buckets") or []:
                    try:
                        buckets[int(row[0])] = [float(row[1]), float(row[2]), int(row[3])]
                    except (TypeError, ValueError, IndexError):
                        continue
                for span in v.get("spans") or []:
                    try:
                        s0, s1 = int(span[0]), int(span[1])
                    except (TypeError, ValueError, IndexError):
                        continue
                    if s0 < s1 <= now_ms:
                        spans.append([s0, s1])
                self.v[name]["buckets"], self.v[name]["spans"] = buckets, merge(spans)
                self.v[name]["strays"] = strayed
        return True

    def doc(self, now_ms):
        """The record: per venue its state, spans, buckets and strays of the last RETAIN_H hours, and its own `h24`."""
        lo = now_ms - RETAIN_H * HOUR_MS
        out = {}
        with self.lock:
            for name, (_, url, _, _) in zip(NAMES, VENUES):
                v = self.v[name]
                for m in [m for m in v["buckets"] if m < lo]:
                    del v["buckets"][m]
                for m in [m for m in v["strays"] if m < lo]:
                    del v["strays"][m]
                v["spans"] = [[max(a, lo), b] for a, b in v["spans"] if b > lo]
                spans = merge(v["spans"] + ([list(v["open"])] if v["open"] is not None else []))
                rec = dict(url=url, state=v["state"], status=v["status"], error=v["error"], connects=v["connects"],
                           spans=[[max(a, lo), b] for a, b in spans if b > lo],
                           buckets=[[m, round(c[0], 2), round(c[1], 2), c[2]] for m, c in sorted(v["buckets"].items())],
                           strays=[[m] + c for m, c in sorted(v["strays"].items())])
                lg, sh, n, cov = window(rec, now_ms - WINDOW_MS, now_ms)
                rec["h24"] = dict(long=round(lg, 2), short=round(sh, 2), n=n, covered_h=round(cov / HOUR_MS, 2),
                                  to=iso(now_ms))
                out[name] = rec
        return {"v": V, "k": "deriv", "ts": iso(now_ms), "symbol": SYMBOL, "venues": out}


class Venue(threading.Thread):
    """One venue's stream, reconnected until the stop event is set or the venue refuses."""

    def __init__(self, name, url, subscribe, ping, store, stop, ws_module=None):
        super().__init__(name="liq-" + name, daemon=True)
        self.venue, self.url, self.subscribe, self.ping = name, url, subscribe, ping
        self.store, self.stop, self.ws_module = store, stop, ws_module
        self.mono = time.monotonic
        self.wall = lambda: int(time.time() * 1000)

    def run(self):
        websocket = self.ws_module
        if websocket is None:
            import websocket  # python3-websocket
        delay = FIRST_S
        while not self.stop.is_set():
            outcome = self.session(websocket)
            if outcome in ("refused", "stopped"):
                return
            if outcome == "served":
                delay = FIRST_S
            self.stop.wait(delay)
            if outcome != "served":
                delay = min(MAX_S, delay * 2)

    def session(self, websocket):
        """One connection: `refused`, `stopped`, `served` where it went live, else `failed`."""
        try:
            ws = websocket.create_connection(self.url, timeout=common.HTTP_TIMEOUT_S)
        except websocket.WebSocketBadStatusException as exc:
            status = getattr(exc, "status_code", None)
            if status in HOLD_CODES:
                self.store.down(self.venue, "refused", status=status)
                common.log("liq: %s answered %s, asked nothing more" % (self.venue, status))
                return "refused"
            self.store.down(self.venue, error="status %s" % status)
            return "failed"
        except Exception as exc:
            self.store.down(self.venue, error=exc.__class__.__name__)
            return "failed"
        try:
            return self.serve(ws, websocket)
        finally:
            try:
                ws.close()
            except Exception:
                pass

    def serve(self, ws, websocket):
        opened = last_frame = last_ping = self.mono()
        start = None
        error = "stopped"
        strayed = False
        ws.settimeout(1.0)
        try:
            if self.subscribe is None:
                start = self.wall()
                self.store.live(self.venue, start, start, connected=True)
                common.log("liq: %s live" % self.venue)
            else:
                ws.send(self.subscribe)
            while not self.stop.is_set():
                now = self.mono()
                if start is None and now - opened >= common.HTTP_TIMEOUT_S:
                    error = "no subscription answer"
                    break
                if now - last_frame >= LIVE_S:
                    error = "silent %d s" % (now - last_frame)
                    break
                if self.subscribe is None and now - opened >= REFRESH_S:
                    error = "planned refresh"
                    break
                if now - last_ping >= PING_S:
                    if self.ping is None:
                        ws.ping()
                    else:
                        ws.send(self.ping)
                    last_ping = now
                try:
                    opcode, frame = ws.recv_data_frame(True)
                except websocket.WebSocketTimeoutException:
                    continue
                last_frame = self.mono()
                if opcode == websocket.ABNF.OPCODE_CLOSE:
                    error = "closed by the venue"
                    break
                if start is not None:
                    self.store.live(self.venue, start, self.wall())
                if opcode != websocket.ABNF.OPCODE_TEXT:
                    continue
                data = frame.data
                text = data.decode("utf-8", "replace") if isinstance(data, bytes) else data
                try:
                    doc = json.loads(text)
                except ValueError:
                    doc = None
                said = answer(self.venue, doc, text)
                if said == "refused":
                    self.store.down(self.venue, "refused", error=text[:200])
                    common.log("liq: %s refused the subscription, asked nothing more" % self.venue)
                    return "refused"
                if said == "ok" and start is None:
                    start = self.wall()
                    self.store.live(self.venue, start, start, connected=True)
                    common.log("liq: %s live" % self.venue)
                    continue
                evs = events(self.venue, doc)
                if evs:
                    arrival = self.wall()
                    kept, offsets = split(evs, arrival)
                    self.store.add(self.venue, kept)
                    if offsets:
                        self.store.stray(self.venue, arrival, offsets)
                        if not strayed:
                            strayed = True
                            common.log("liq: %s stray, its arrival less its stamp %.1f s" % (
                                self.venue, offsets[0] / 1000.0))
        except Exception as exc:
            error = exc.__class__.__name__
        self.store.down(self.venue, error=error)
        if self.stop.is_set():
            return "stopped"
        common.log("liq: %s down (%s)" % (self.venue, error))
        return "served" if start is not None else "failed"


def write(store, path):
    common.atomic_write(path, store.doc(int(time.time() * 1000)), mode=0o640)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="liq.py")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--minutes", type=float, default=None)
    a = ap.parse_args(argv)
    store = Store()
    loaded = store.load(a.out, int(time.time() * 1000))
    write(store, a.out)     # at once: a record this process did not load never outlives its restart (TZ-89)
    stop = threading.Event()
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, lambda *_: stop.set())
    threads = [Venue(name, url, sub, ping, store, stop) for name, url, sub, ping in VENUES]
    for t in threads:
        t.start()
    end = time.monotonic() + a.minutes * 60 if a.minutes else None
    common.log("liq: started, record %s" % ("carried over" if loaded else "new"))
    while not stop.is_set():
        stop.wait(WRITE_S if end is None else max(0.0, min(WRITE_S, end - time.monotonic())))
        write(store, a.out)
        if end is not None and time.monotonic() >= end:
            stop.set()
    for t in threads:
        t.join(timeout=5)
    write(store, a.out)
    doc = store.doc(int(time.time() * 1000))
    common.log("liq: " + " | ".join("%s %s %s connects %d events %d strays %d spans %d" % (
        name, v["state"], v["status"] or v["error"] or "-", v["connects"], sum(r[3] for r in v["buckets"]),
        sum(r[1] for r in v["strays"]), len(v["spans"]))
        for name, v in doc["venues"].items()) + " | maxrss_kib %d" % resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return 0


if __name__ == "__main__":
    sys.exit(main())
