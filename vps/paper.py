#!/usr/bin/env python3
"""The copy-trading paper test (TZ-64, TZ-65; map section 10, row \u00abHyperliquid's large accounts\u00bb):
Hyperliquid accounts selected once by their twelve-month record, followed in real time,
every copied episode booked on Binance USD-M prices at four delays, and the verdict
read at week 13 against random eligible accounts copied the same way -- or, when thirteen
weeks cannot make it readable, at the thirtieth booked pick episode, by week 26 (TZ-77).

    paper.py [--state-dir <dir>] [--tree <dir>]      the service
    paper.py --probe                                  one read of every interface; counts only
    paper.py --restore-plan                           TZ-110's restore of the picks on the state as it stands; counts only

Python 3.12's standard library only. Holds no credential but the deploy key its unit
passes to git, and prints no value. Writes the owner's notices to the copy bot's outbox and its picks'
view for the whale feed (TZ-90), alerts nobody and requests no run. Its records are written under
analyst/paper/ of its own clone and pushed to main (contract v30 section 8); a record
is written once and never reopened.
"""
import argparse
import array
import bisect
import codecs
import hashlib
import heapq
import http.client
import io
import json
import math
import os
import resource
import shutil
import statistics
import sys
import threading
import time
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from itertools import combinations, groupby

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import announce  # noqa: E402
import common  # noqa: E402
import exchange  # noqa: E402

INFO_URL = "https://api.hyperliquid.xyz/info"
LEADERBOARD_URL = "https://stats-data.hyperliquid.xyz/Mainnet/leaderboard"
VISION = "https://data.binance.vision/data/futures/um"
FAPI_KLINES = "https://fapi.binance.com/fapi/v1/klines?symbol=%s&interval=%s&startTime=%d&endTime=%d&limit=1500"

# --- The rule, registered by TZ-64 before any data: moved only by a TZ, never after a reading.
POOL_VOLUME_MIN = 200e6       # all-time volume on the leaderboard, USD
LOOKBACK_WEEKS = 52
BLOCK_WEEKS = 4               # thirteen blocks of four weeks
BLOCKS_MIN = 10               # positive blocks of thirteen
DRAWDOWN_MAX = 0.25
VALUE_MIN_WEEK = 10000.0      # account value at every lookback week's start, USD
VALUE_MIN_T0 = 50000.0        # account value at T0, USD
TURNOVER_MAX = 10.0           # perpetual volume per day over the mean account value, last month
TOP_K = 3
NULL_M = 30
WINDOW_DAYS = 91              # thirteen weeks: the follow window, and the copyability window before T0
VENUE_SHARE_MIN = 0.80
DELAYS_S = (5, 300, 1800, 7200)
DECIDING_S = (1800, 7200)
SIGMA_DAYS = 30
EPISODES_MIN = 30
NULL_MIN = 10
RESCAN_FIRST_DAYS = 14        # TZ-75 B: the rule re-applied two weeks after follow_from,
RESCAN_EVERY_DAYS = 28        # then every four weeks while picks are short of TOP_K
RESCAN_MIN_LEFT_DAYS = 28     # and only while at least four weeks of the window remain
RUN_ON_MAX_DAYS = 182         # TZ-77 (1): past thirteen weeks the window runs on only to the verdict's thirtieth booked
                              # pick episode, and never past 26 weeks after follow_from
READABLE_AT_S = 1800          # the delay whose booked pick episodes make the verdict readable (TZ-64 12.4.2)
PROBE_ACCOUNT = "0xf97ad6704baec104d00b88e0c157e2b7b3a1ddd1"   # the reading's first account

# --- Operation.
WEIGHT_PER_MIN = 600          # half the info API's documented 1 200 per IP per minute: at 900 the
                              # Architect's workspace met runs of 429 answers on 16.10.2026
INFO_WEIGHT = 20              # documented weight of portfolio and userFillsByTime
FILLS_PAGE = 2000             # documented maximum fills per userFillsByTime answer
FILL_KEYS = ("coin", "px", "sz", "side", "time", "startPosition", "tid", "oid")   # all a fill is read for; oid TZ-77
PLAIN, SLICES = "userFillsByTime", "userTwapSliceFillsByTime"   # TZ-110: the API keeps a TWAP order's slices out of the
                              # first; the two together leave no step of a position unread (measured 01.01.2027)
MERGE_LAG_S = 10              # a poll reads both to this long ago, so neither runs ahead of the other
SIZE_STEP = Decimal("0.00001")   # the finest size step on Hyperliquid; finer digits are the API's float noise (TZ-110)
PICK_POLL_S = 30
NULL_POLL_S = 600
DAY_SETTLE_S = 600            # a day is written once every account was polled this long after it ended
ABSENT_AFTER_DAYS = 7         # a 404 for a file dated further back is an absence, nearer is unpublished (TZ-76)
WORK_EVERY_S = 3600           # booking, funding and the verdict are attempted hourly; a failed rescan resumes as often
RESCAN_WEIGHT_PER_MIN = 300   # a rescan's share of WEIGHT_PER_MIN; the service holds the rest while one runs
RESTORE_FILLS_MAX = 50000     # TZ-110: an account of more copyable fills is not replayed: 25 pages at 120 weight are
                              # five minutes of the recorder's budget, and the API no longer serves most of it
PLAN_WEIGHT_PER_MIN = 200     # TZ-90: --restore-plan beside the running service stays under 900 a minute
PUBLISH_EVERY_S = 300
REBOOK_PREFIX = "/daily/klines/"   # TZ-77 (0): an archive file named in a book line written before the API fallback
ORDERS_COMPLETE = 2000        # TZ-77 (2): historicalOrders answers its latest 2 000 rows; fewer is the whole record
ANNOUNCED_S = PICK_POLL_S     # TZ-77 (2): an order resting this long before its fill would reach an order poll first
TRANSPORT_MAX = 30            # consecutive transport failures on one selection step
TRANSPORT_WAIT_S = 60
LOOP_S = 5
DAY_MS = 86400000
WEEK_MS = 7 * DAY_MS
STATE_DIR = "/var/lib/cryptopaper"
TREE = STATE_DIR + "/crypto-auto"
RECORD_DIR = "analyst/paper"
DEPLOYED_TREE = os.path.join(common.STATE_DIR, "deployed-vps-tree")
REPO = os.path.dirname(common.VPS_DIR)

COPY_LEV = 3   # TZ-78: the owner's lowest leverage, his statement of 06.11.2026; a copy's loss does not depend on it
N_START = ("\u0411\u0443\u043c\u0430\u0436\u043d\u044b\u0439 \u0442\u0435\u0441\u0442 \u043a\u043e\u043f\u0438\u0440"
           "\u043e\u0432\u0430\u043d\u0438\u044f \u043d\u0430\u0447\u0430\u0442: \u043e\u0442\u043e\u0431\u0440\u0430"
           "\u043d\u043e \u0441\u0447\u0435\u0442\u043e\u0432 Hyperliquid \u2014 {k}, \u043e\u043a\u043d\u043e 13 "
           "\u043d\u0435\u0434\u0435\u043b\u044c, \u0434\u043e {date}. \u0421\u043e\u043e\u0431\u0449\u0435\u043d\u0438"
           "\u044f \u0441 \u043f\u043e\u043c\u0435\u0442\u043a\u043e\u0439 \u00ab\u0411\u0443\u043c\u0430\u0436\u043d"
           "\u044b\u0439 \u0442\u0435\u0441\u0442\u00bb \u2014 \u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 "
           "\u043c\u0435\u0442\u043e\u0434\u0430 \u0434\u043e \u0440\u0435\u0448\u0435\u043d\u0438\u044f \u043e "
           "\u043f\u0438\u043b\u043e\u0442\u0435.")
N_NONE = ("\u0411\u0443\u043c\u0430\u0436\u043d\u044b\u0439 \u0442\u0435\u0441\u0442 \u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u044f \u043d\u0435 \u043d\u0430\u0447\u0430\u0442: \u043e\u0442\u0431\u043e\u0440 Hyperliquid \u043d\u0435 \u0434\u0430\u043b \u043d\u0443\u0436\u043d\u043e\u0433\u043e \u0447\u0438\u0441\u043b\u0430 \u0441\u0447\u0435\u0442\u043e\u0432.")
N_CLOSED = ("\u0411\u0443\u043c\u0430\u0436\u043d\u044b\u0439 \u0442\u0435\u0441\u0442 \u043a\u043e\u043f\u0438\u0440"
            "\u043e\u0432\u0430\u043d\u0438\u044f: 13 \u043d\u0435\u0434\u0435\u043b\u044c \u043f\u0440\u043e\u0448"
            "\u043b\u0438, \u043e\u043f\u043e\u0432\u0435\u0449\u0435\u043d\u0438\u044f \u043e\u0441\u0442\u0430\u043d"
            "\u043e\u0432\u043b\u0435\u043d\u044b. \u0418\u0442\u043e\u0433 \u2014 \u043f\u043e\u0441\u043b\u0435 "
            "\u043f\u0443\u0431\u043b\u0438\u043a\u0430\u0446\u0438\u0438 \u0434\u0430\u043d\u043d\u044b\u0445 Binance.")
N_VERDICT = ("\u0411\u0443\u043c\u0430\u0436\u043d\u044b\u0439 \u0442\u0435\u0441\u0442 \u043a\u043e\u043f\u0438"
             "\u0440\u043e\u0432\u0430\u043d\u0438\u044f: \u0438\u0442\u043e\u0433 \u0437\u0430\u043f\u0438\u0441"
             "\u0430\u043d \u0438 \u0436\u0434\u0451\u0442 \u0440\u0430\u0437\u0431\u043e\u0440\u0430 \u0410\u0440"
             "\u0445\u0438\u0442\u0435\u043a\u0442\u043e\u0440\u0430.")
N_ADDED = "\u0411\u0443\u043c\u0430\u0436\u043d\u044b\u0439 \u0442\u0435\u0441\u0442: \u043d\u043e\u0432\u044b\u0439 \u043a\u0438\u0442 \U0001f40b{num} {addr} \u2014 \u043f\u0440\u043e\u0448\u0451\u043b \u0442\u043e \u0436\u0435 \u043f\u0440\u0430\u0432\u0438\u043b\u043e \u043e\u0442\u0431\u043e\u0440\u0430 \u043d\u0430 {date}, \u043e\u043f\u043e\u0432\u0435\u0449\u0435\u043d\u0438\u044f \u0434\u043e {end}."
N_RESCAN_NONE = "\u0411\u0443\u043c\u0430\u0436\u043d\u044b\u0439 \u0442\u0435\u0441\u0442 \u00b7 \u043f\u043e\u0438\u0441\u043a \u043a\u0438\u0442\u043e\u0432 {date}: \u043f\u0440\u0430\u0432\u0438\u043b\u043e 12 \u043c\u0435\u0441\u044f\u0446\u0435\u0432 \u043f\u0440\u043e\u0448\u043b\u0438 {r12} \u0438\u0437 {eligible} \u0441\u0447\u0435\u0442\u043e\u0432, \u043d\u043e\u0432\u044b\u0445 \u043a\u043e\u043f\u0438\u0440\u0443\u0435\u043c\u044b\u0445 \u043d\u0435\u0442."
# --- TZ-77 (1): the window that runs on past thirteen weeks.
N_RUN_ON = "\u0411\u0443\u043c\u0430\u0436\u043d\u044b\u0439 \u0442\u0435\u0441\u0442 \u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u044f: \u0441\u0434\u0435\u043b\u043e\u043a \u043a\u0438\u0442\u043e\u0432 \u0437\u0430 13 \u043d\u0435\u0434\u0435\u043b\u044c \u2014 {n} \u0438\u0437 30 \u043d\u0443\u0436\u043d\u044b\u0445, \u043e\u043a\u043d\u043e \u043f\u0440\u043e\u0434\u043b\u0435\u043d\u043e \u0434\u043e 30-\u0439, \u043d\u043e \u043d\u0435 \u0434\u043e\u043b\u044c\u0448\u0435 {date}."
N_END_SET = "\u0411\u0443\u043c\u0430\u0436\u043d\u044b\u0439 \u0442\u0435\u0441\u0442 \u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u044f: \u0443\u0447\u0442\u0451\u043d\u043d\u044b\u0445 \u0441\u0434\u0435\u043b\u043e\u043a \u043a\u0438\u0442\u043e\u0432 \u2014 {n} \u0438\u0437 30 \u043d\u0443\u0436\u043d\u044b\u0445, \u043e\u043a\u043d\u043e \u0437\u0430\u043a\u0440\u043e\u0435\u0442\u0441\u044f {date}."
N_CLOSED_RUN_ON = "\u0411\u0443\u043c\u0430\u0436\u043d\u044b\u0439 \u0442\u0435\u0441\u0442 \u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u044f: \u043e\u043a\u043d\u043e \u0437\u0430\u043a\u0440\u044b\u0442\u043e {date}, \u043e\u043f\u043e\u0432\u0435\u0449\u0435\u043d\u0438\u044f \u043e\u0441\u0442\u0430\u043d\u043e\u0432\u043b\u0435\u043d\u044b. \u0418\u0442\u043e\u0433 \u2014 \u043f\u043e\u0441\u043b\u0435 \u043f\u0443\u0431\u043b\u0438\u043a\u0430\u0446\u0438\u0438 \u0434\u0430\u043d\u043d\u044b\u0445 Binance."


class Transport(Exception):
    """A request that produced no readable answer: a fact about the network, never an absence (inv. 70)."""


class NotPublished(Exception):
    """data.binance.vision answered 404."""


class NotReady(Exception):
    """An input is not yet published; the pass is retried later."""


class Absent(Exception):
    """An input that should have been published by now and was not."""


# --- time --------------------------------------------------------------------
def now_ms():
    return int(time.time() * 1000)


def utc_date(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d")


def day_start(date):
    return int(datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)


def add_days(date, n):
    return (datetime.strptime(date, "%Y-%m-%d") + timedelta(days=n)).strftime("%Y-%m-%d")


def days_between(first, last):
    """Every date from first to last inclusive."""
    out, d = [], first
    while d <= last:
        out.append(d)
        d = add_days(d, 1)
    return out


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def minute(ms):
    return ms // 60000 * 60000


# --- the rule's inputs read from the checkout ---------------------------------
def owner_book(repo=REPO):
    """TZ-78: the owner's capital, medium risk, and side and book ceilings, from analyst/owner.json as it stands."""
    with open(os.path.join(repo, "analyst", "owner.json"), encoding="utf-8") as fh:
        owner = json.load(fh)
    return {"capital_usdt": float(owner["capital"]["usdt"]), "risk_pct": float(owner["risk"]["risk_pct_medium"]),
            "side_max_pct": float(owner["risk"]["side_max_pct"]), "book_max_pct": float(owner["risk"]["book_max_pct"])}


def owner_now(repo=REPO):
    """TZ-78: owner_book at the signal, so the owner's next declaration reaches the next signal; None when the file
    cannot be read, and the signal then prints no copy line."""
    try:
        return owner_book(repo)
    except (OSError, ValueError, KeyError, TypeError):
        return None


def load_rule(repo=REPO):
    """Capital and medium risk from analyst/owner.json, through owner_book; INV_FLOOR_SD and FEE_TAKER cut from
    index.html (inv. 20: one number per threshold, system-wide)."""
    own = owner_book(repo)
    with open(os.path.join(repo, "index.html"), encoding="utf-8") as fh:
        page = fh.read()
    return {"capital_usdt": own["capital_usdt"], "risk_pct": own["risk_pct"],
            "inv_floor_sd": common.cut_number(page, "INV_FLOOR_SD"), "fee_taker": common.cut_number(page, "FEE_TAKER")}


def fingerprint():
    """The installed vps tree and this file's MD5 (inv. 38(3))."""
    try:
        with open(DEPLOYED_TREE, encoding="utf-8") as fh:
            tree = fh.read().strip() or "-"
    except OSError:
        tree = "-"
    with open(os.path.abspath(__file__), "rb") as fh:
        md5 = hashlib.md5(fh.read()).hexdigest()
    return {"vps_tree": tree, "paper_md5": md5}


# --- HTTP ----------------------------------------------------------------------
def http_get(url):
    """One GET; the body, or NotPublished on 404, or Transport."""
    try:
        with urllib.request.urlopen(url, timeout=common.HTTP_TIMEOUT_S) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise NotPublished(url) from None
        raise Transport("HTTP %d" % exc.code) from None
    except (urllib.error.URLError, OSError, http.client.HTTPException) as exc:
        raise Transport(exc.__class__.__name__) from None


def http_post(url, body):
    """One POST of a JSON body; the parsed answer, or Transport. The outcome is decided
    after the parse, the last step that can fail (inv. 70)."""
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=common.HTTP_TIMEOUT_S) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        raise Transport("HTTP %d" % exc.code) from None
    except (urllib.error.URLError, OSError, http.client.HTTPException) as exc:
        raise Transport(exc.__class__.__name__) from None
    try:
        return json.loads(raw)
    except ValueError:
        raise Transport("unparseable") from None


class Limiter:
    """The weight spent in the last 60 s, held at or under per_min."""

    def __init__(self, per_min=WEIGHT_PER_MIN, clock=time.monotonic, sleep=time.sleep):
        self.per_min, self.clock, self.sleep, self.spent = per_min, clock, sleep, []

    def spend(self, weight):
        while True:
            now = self.clock()
            self.spent = [(t, w) for t, w in self.spent if now - t < 60]
            if not self.spent or sum(w for _, w in self.spent) + weight <= self.per_min:
                self.spent.append((now, weight))
                return
            self.sleep(60 - (now - self.spent[0][0]) + 0.01)


def info(body, limiter):
    limiter.spend(INFO_WEIGHT)
    doc = http_post(INFO_URL, body)
    if body.get("type") in (PLAIN, SLICES, "historicalOrders") and isinstance(doc, list):
        limiter.spend(len(doc) // 20)    # documented: one more per 20 items returned
    return doc


def position_before(fill):
    """The position a fill met: its startPosition at the size step -- the API prints some with float noise,
    1812457.8999999999 for 1812457.9, which read as it stands is never flat (TZ-110)."""
    return Decimal(fill["startPosition"]).quantize(SIZE_STEP)


def position_after(fill):
    """The position a fill leaves: the one it met plus a buy's size, or less a sell's."""
    start, size = position_before(fill), Decimal(fill["sz"])
    return start + size if fill["side"] == "B" else start - size


def in_position_order(fills, before=None):
    """TZ-90: the fills of one coin in one millisecond in the order the position moved through them, each fill's
    startPosition the position the one before it left. One order sweeping the book fills at one instant and the API
    lists those fills by trade id, which is not that order: a sweep through zero read by trade id loses its episode.
    The chain starts at the position before the group where it is known and one fill starts there, else at the one
    fill no other fill leads to; a set that does not chain into one line keeps its sells by falling startPosition and
    its buys by rising."""
    fills = list(fills)
    starts = [position_before(f) for f in fills]
    afters = [position_after(f) for f in fills]
    heads = [i for i in range(len(fills)) if before is not None and starts[i] == before]
    if len(heads) != 1:
        heads = [i for i in range(len(fills)) if starts[i] not in afters]
    if len(heads) == 1:
        order, left = [heads[0]], set(range(len(fills))) - {heads[0]}
        while left:
            nxt = [i for i in left if starts[i] == afters[order[-1]]]
            if len(nxt) != 1:
                break
            order.append(nxt[0])
            left.discard(nxt[0])
        if not left:
            return [fills[i] for i in order]
    return sorted(fills, key=lambda f: (f["side"], -position_before(f) if f["side"] == "A" else position_before(f)))


def fill_time(f):
    return int(f["time"]), f["coin"], int(f["tid"])


def iter_stream(addr, kind, start_ms, limiter, end_ms=None, whole=False):
    """Every fill of one of the API's two answers from start_ms (inclusive; to end_ms inclusive when given), by time,
    coin and trade id, each tid once, holding only FILL_KEYS and one page at a time: an account with a hundred
    thousand fills never sits in memory whole. A full page's last millisecond is held back and read whole from the
    next page, which starts at it; a full page inside one millisecond cannot advance and raises. whole: an order's
    partial fills as one fill, up to twenty times fewer, the same episodes (945 of 946, 01.01.2027)."""
    t, tids_at_t, asked = start_ms, set(), start_ms
    while True:
        body = {"type": kind, "user": addr, "startTime": asked}
        if end_ms is not None:
            body["endTime"] = end_ms
        if whole:
            body["aggregateByTime"] = True
        page = info(body, limiter)
        if not isinstance(page, list):
            raise ValueError("fills: not a list")
        if kind == SLICES:
            page = [x["fill"] for x in page]
        full = len(page) >= FILLS_PAGE
        last = max((int(f["time"]) for f in page), default=asked)
        if full and last == asked:
            raise ValueError("fills: a full page inside one millisecond")
        rows = [f for f in page if (int(f["time"]) > t or (int(f["time"]) == t and f["tid"] not in tids_at_t))
                and not (full and int(f["time"]) == last)]
        for f in sorted(rows, key=fill_time):
            if int(f["time"]) > t:
                t, tids_at_t = int(f["time"]), set()
            if f["tid"] in tids_at_t:
                continue
            tids_at_t.add(f["tid"])
            kept = {k: f.get(k) if k == "oid" else f[k] for k in FILL_KEYS}   # an answer naming no order: oid None
            yield dict(kept, twap=True) if kind == SLICES else kept
        if not full:
            return
        asked = last


def iter_fills(addr, start_ms, limiter, end_ms=None, position_order=True, kinds=(PLAIN, SLICES), whole=False):
    """Every fill of addr from start_ms (inclusive; to end_ms inclusive when given), ascending: the plain ones and the
    slices of its TWAP orders, which the API answers apart (TZ-110), read side by side. One coin's fills of one
    millisecond come in position order (TZ-90); the selection's reading -- the rule as T0 applied it -- asks for the
    plain ones alone in trade-id order."""
    held = {}
    streams = [iter_stream(addr, kind, start_ms, limiter, end_ms, whole) for kind in kinds]
    for (_, coin), group in groupby(heapq.merge(*streams, key=fill_time), key=lambda f: (int(f["time"]), f["coin"])):
        for f in in_position_order(group, held.get(coin)) if position_order else group:
            held[coin] = position_after(f)
            yield f


def fills_since(addr, start_ms, limiter, end_ms=None):
    """iter_fills as a list, for reads that are short by construction: a poll, the probe."""
    return list(iter_fills(addr, start_ms, limiter, end_ms))


# --- the leaderboard, one row at a time ---------------------------------------
def iter_rows(chunks):
    """Each object of the "leaderboardRows" array, decoded one at a time from an iterable of
    bytes: the 39 MB document never exists as one Python object."""
    decoder = json.JSONDecoder()
    utf8 = codecs.getincrementaldecoder("utf-8")()
    chunks = iter(chunks)
    buf, pos, rows, eof = "", 0, False, False
    while True:
        if not rows:
            i = buf.find('"leaderboardRows"', pos)
            j = buf.find("[", i) if i >= 0 else -1
            if j >= 0:
                pos, rows = j + 1, True
                continue
            pos = i if i >= 0 else max(0, len(buf) - 32)
        else:
            while pos < len(buf) and buf[pos] in " \t\r\n,":
                pos += 1
            if pos < len(buf):
                if buf[pos] == "]":
                    return
                try:
                    obj, end = decoder.raw_decode(buf, pos)
                except json.JSONDecodeError:
                    obj = None
                if obj is not None:
                    pos = end
                    yield obj
                    continue
        if eof:
            raise ValueError("leaderboard: the document ended before its rows did")
        try:
            chunk = next(chunks)
        except StopIteration:
            chunk, eof = b"", True
        buf = buf[pos:] + utf8.decode(chunk, final=eof)
        pos = 0


def leaderboard_chunks():
    try:
        resp = urllib.request.urlopen(LEADERBOARD_URL, timeout=common.HTTP_TIMEOUT_S)
    except (urllib.error.URLError, OSError, http.client.HTTPException) as exc:
        raise Transport(exc.__class__.__name__) from None
    with resp:
        while True:
            try:
                chunk = resp.read(65536)
            except (OSError, http.client.HTTPException) as exc:
                raise Transport(exc.__class__.__name__) from None
            if not chunk:
                return
            yield chunk


def pool_of(rows):
    """(sorted addresses with all-time volume >= POOL_VOLUME_MIN, rows read, rows unreadable)."""
    pool, n, bad = set(), 0, 0
    for row in rows:
        n += 1
        try:
            vlm = float(dict(row["windowPerformances"])["allTime"]["vlm"])
            addr = row["ethAddress"].lower()
        except (KeyError, TypeError, ValueError, AttributeError):
            bad += 1
            continue
        if vlm >= POOL_VOLUME_MIN:
            pool.add(addr)
    return sorted(pool), n, bad


# --- the twelve-month record ----------------------------------------------------
def step_at(history, t):
    """The value of the last point at or before t, or None: the series steps between points."""
    value = None
    for ms, v in history:
        if ms > t:
            break
        value = v
    return value


def series(points):
    return sorted((int(ms), float(v)) for ms, v in points)


def weekly(pf, t0_ms):
    """Account value and cumulative PnL of perpAllTime at the 53 grid instants T0 - 52 weeks ... T0."""
    w = pf["perpAllTime"]
    av, pn = series(w["accountValueHistory"]), series(w["pnlHistory"])
    grid = [t0_ms - (LOOKBACK_WEEKS - j) * WEEK_MS for j in range(LOOKBACK_WEEKS + 1)]
    return [step_at(av, g) for g in grid], [step_at(pn, g) for g in grid]


def weekly_returns(values, pnls):
    """r_j = (P_j - P_{j-1}) / V_{j-1}, j = 1 ... 52; None when an input is missing or a value is not positive."""
    out = []
    for j in range(1, len(values)):
        if None in (values[j - 1], pnls[j - 1], pnls[j]) or values[j - 1] <= 0:
            return None
        out.append((pnls[j] - pnls[j - 1]) / values[j - 1])
    return out


def turnover(pf):
    """perpMonth volume per day over the mean of perpMonth's account values; None when undefined."""
    w = pf["perpMonth"]
    pts = series(w["accountValueHistory"])
    if len(pts) < 2:
        return None
    span = (pts[-1][0] - pts[0][0]) / DAY_MS
    mean = sum(v for _, v in pts) / len(pts)
    if span < 1 or mean <= 0:
        return None
    return float(w["vlm"]) / mean / span


def record(returns):
    """(passes, positive blocks, maximum drawdown, weekly Sharpe or None, 52-week return)."""
    blocks = sum(1 for b in range(LOOKBACK_WEEKS // BLOCK_WEEKS)
                 if math.prod(1 + r for r in returns[b * BLOCK_WEEKS:(b + 1) * BLOCK_WEEKS]) - 1 > 0)
    wealth, peak, dd = 1.0, 1.0, 0.0
    for r in returns:
        wealth *= 1 + r
        peak = max(peak, wealth)
        dd = max(dd, 1 - wealth / peak)
    sd = statistics.pstdev(returns)
    sharpe = statistics.fmean(returns) / sd if sd > 0 else None
    return blocks >= BLOCKS_MIN and dd <= DRAWDOWN_MAX, blocks, dd, sharpe, wealth - 1


def metrics(pf, t0_ms):
    """The selection's measures of one account's portfolio answer."""
    pf = dict(pf)
    values, pnls = weekly(pf, t0_ms)
    to = turnover(pf)
    m = {"value_t0": values[-1], "turnover": to, "eligible": False, "r12": False}
    if (to is None or to > TURNOVER_MAX or values[-1] is None or values[-1] < VALUE_MIN_T0
            or any(v is None or v < VALUE_MIN_WEEK for v in values[:-1])):
        return m
    rets = weekly_returns(values, pnls)
    if rets is None:
        return m
    passes, blocks, dd, sharpe, ret = record(rets)
    m.update(eligible=True, r12=passes and sharpe is not None, blocks=blocks, drawdown=dd, sharpe=sharpe, ret52=ret)
    return m


# --- a followed account's own result ---------------------------------------------
def whole(pf):
    """The portfolio answer with the whole account in its perpetual part's place. In a unified account, the exchange's
    default since February 2026, `perpAllTime` values the margin in use alone: an account without a position is worth
    nothing there. The test's selection reads that part, as T0 did; what is told of a whale reads this (TZ-110)."""
    return dict(pf, perpAllTime=pf["allTime"], perpMonth=pf["month"])


def points_from(pf, since_ms):
    """The whole account's (ms, value, cumulative PnL) from the last point at or before since_ms on."""
    w = whole(pf)["perpAllTime"]
    pnl = dict(series(w["pnlHistory"]))
    pts = [(ms, v, pnl[ms]) for ms, v in series(w["accountValueHistory"]) if ms in pnl]
    first = max((i for i, x in enumerate(pts) if x[0] <= since_ms), default=0)
    return pts[first:]


def standing(points):
    """(the result, the deepest fall from a peak) of an account over its points: each step's PnL over the value at its
    start plus the money paid in during it, so a deposit is never a gain nor a withdrawal a loss."""
    wealth, peak, fall = 1.0, 1.0, 0.0
    for (_, v0, p0), (_, v1, p1) in zip(points, points[1:]):
        base = v0 + max(0.0, (v1 - v0) - (p1 - p0))
        wealth *= max(0.0, 1 + (p1 - p0) / base) if base > 0 else 1.0
        peak = max(peak, wealth)
        fall = max(fall, 1 - wealth / peak)
    return wealth - 1, fall


# --- episodes -------------------------------------------------------------------
def sign(x):
    return (x > 0) - (x < 0)


def symbol_for(coin, symbols):
    """The Binance USD-M symbol a Hyperliquid perpetual is copied on, or None: spot, a builder
    market and a coin without that exact symbol are not copyable; a "k" coin is the 1000 contract."""
    if "/" in coin or ":" in coin or coin.startswith("@"):
        return None
    base = "1000" + coin[1:] if coin[:1] == "k" and coin[1:2].isupper() else coin
    sym = base + "USDT"
    return sym if sym in symbols else None


def apply_fill(coins, fill, symbol):
    """One fill on one copyable coin against coins[coin], the open episode or None. The position
    before the fill is the fill's own startPosition, so a coin first seen with a position open has
    no episode until it is flat. Returns the events in order: ("lost", ep) when the episode held
    disagrees with startPosition, ("close", ep) when the fill flattens or flips it, ("open", ep)
    when the fill opens from flat or by the flip. Each episode names the order of its opening and of
    its closing fill (TZ-77 (2)), None when the fill names none."""
    coin = fill["coin"]
    start, after = position_before(fill), position_after(fill)
    t, px = int(fill["time"]), fill["px"]
    ep, events = coins.get(coin), []
    if ep is not None and ep["side"] != sign(start):
        events.append(("lost", ep))
        ep = None
    if ep is not None and sign(after) != ep["side"]:
        events.append(("close", dict(ep, t_close=t, px_close=px, n=ep["n"] + 1, oid_close=fill.get("oid"))))
        ep = None
    elif ep is not None:
        ep = dict(ep, n=ep["n"] + 1)
    if ep is None and after != 0 and sign(start) != sign(after):
        ep = {"coin": coin, "symbol": symbol, "side": sign(after), "t_open": t, "px_open": px, "n": 1,
              "oid_open": fill.get("oid")}
        events.append(("open", ep))
    coins[coin] = ep
    return events


def copyability(fills, symbols, t_from, t_to):
    """Venue share of perpetual notional on copyable coins and the median closed-episode
    duration, over fills in [t_from, t_to); copyable when the share is at least VENUE_SHARE_MIN
    and the median is at least the longest delay."""
    total = copyable = 0.0
    coins, durations = {}, []
    for f in fills:
        t, coin = int(f["time"]), f["coin"]
        if not t_from <= t < t_to or "/" in coin or coin.startswith("@"):
            continue
        notional = float(f["px"]) * float(f["sz"])
        total += notional
        sym = symbol_for(coin, symbols)
        if sym is None:
            continue
        copyable += notional
        for kind, ep in apply_fill(coins, f, sym):
            if kind == "close":
                durations.append((ep["t_close"] - ep["t_open"]) / 1000)
    share = copyable / total if total > 0 else 0.0
    median = statistics.median(durations) if durations else None
    return {"share": share, "median_episode_s": median, "closed_episodes": len(durations),
            "copyable": share >= VENUE_SHARE_MIN and median is not None and median >= max(DELAYS_S)}


def null_order(t0_ms, addresses):
    """The null's draw order: by SHA-256 of T0's ISO instant and the address, reproducible anywhere."""
    stamp = iso(t0_ms)
    return sorted(addresses, key=lambda a: hashlib.sha256((stamp + a).encode("ascii")).hexdigest())


# --- booking ----------------------------------------------------------------------
def daily_sigma(closes):
    """Population standard deviation of the daily simple returns of consecutive closes."""
    return statistics.pstdev([closes[i + 1] / closes[i] - 1 for i in range(len(closes) - 1)])


def risk_usdt(capital, risk_frac):
    """TZ-78: what one copy may lose to its stop -- the booking's size and the signal's copy line alike (inv. 38)."""
    return risk_frac * capital


def book_delay(ep, delay_s, dist, kl, capital, risk_frac, fee, window_end):
    """One episode copied at one delay. kl = (open times ascending, rows (o, h, l, c)). Entry at
    the close of the minute containing t_open + delay; exit at the close of the minute containing
    t_close + delay, or of window_end's minute for a cut episode; the stop variant leaves at
    entry -/+ dist on the first later minute through the exit minute that touches it, at the stop
    or at that minute's open when it opened beyond. None when the copier would enter after its exit."""
    times, rows = kl
    side = ep["side"]
    entry_m = minute(ep["t_open"] + delay_s * 1000)
    exit_m = minute(window_end) if ep.get("cut") else minute(ep["t_close"] + delay_s * 1000)
    if entry_m > exit_m:
        return None
    i = bisect.bisect_right(times, entry_m) - 1
    j = bisect.bisect_right(times, exit_m) - 1
    if i < 0:
        raise Absent("no kline at or before the entry minute")
    entry = rows[i][3]
    qty = risk_usdt(capital, risk_frac) / (entry * dist)
    stop = entry * (1 - side * dist)
    hit = None
    for k in range(i + 1, j + 1):
        o, h, low, _ = rows[k]
        if side > 0 and low <= stop:
            hit = (times[k], min(o, stop))
            break
        if side < 0 and h >= stop:
            hit = (times[k], max(o, stop))
            break

    def leg(exit_ms, px):
        return {"exit_ms": exit_ms, "px": px, "gross": side * qty * (px - entry), "fee": fee * qty * (entry + px)}

    src = leg(exit_m, rows[j][3])
    return {"entry_ms": entry_m, "entry_px": entry, "qty": qty, "stop_px": stop, "stopped": hit is not None,
            "src": src, "stop": leg(*hit) if hit else dict(src)}


def funding_paid(side, qty, entry_px, hold_from, hold_to, rates):
    """side * qty * entry_px * the sum of rates at hold_from < t <= hold_to: positive is paid.
    The notional is the entry's, not the mark at each event (a stated simplification)."""
    return side * qty * entry_px * sum(r for t, r in rates if hold_from < t <= hold_to)


def vision_rows(path):
    """The CSV rows of one data.binance.vision zip, a header line dropped."""
    blob = http_get(VISION + path)
    try:
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            text = z.read(z.namelist()[0]).decode("utf-8")
    except (zipfile.BadZipFile, IndexError, UnicodeDecodeError):
        raise Transport("unreadable zip") from None
    rows = [line.split(",") for line in text.splitlines() if line.strip()]
    return rows[1:] if rows and not rows[0][0].strip().isdigit() else rows


def fapi_klines(sym, interval, date):
    """TZ-77 (0): sym's klines at interval opening inside UTC day date from the exchange's own API, in the
    archive's column order -- for a day data.binance.vision never published. Absent when the exchange has
    none or refuses the request itself (HTTP 400); Transport otherwise (inv. 70)."""
    start = day_start(date)
    try:
        with urllib.request.urlopen(FAPI_KLINES % (sym, interval, start, start + DAY_MS - 1),
                                    timeout=common.HTTP_TIMEOUT_S) as resp:
            doc = json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        if exc.code == 400:
            raise Absent("fapi %s %s %s: HTTP 400" % (sym, interval, date)) from None
        raise Transport("HTTP %d" % exc.code) from None
    except (urllib.error.URLError, OSError, http.client.HTTPException) as exc:
        raise Transport(exc.__class__.__name__) from None
    except ValueError:
        raise Transport("unparseable") from None
    if not isinstance(doc, list):
        raise Transport("klines: not a list")
    try:
        rows = [r for r in doc if start <= int(r[0]) < start + DAY_MS]
        for r in rows:
            float(r[1]), float(r[2]), float(r[3]), float(r[4])
    except (TypeError, ValueError, IndexError, KeyError):
        raise Transport("klines: unreadable") from None
    if not rows:
        raise Absent("fapi %s %s %s: no klines" % (sym, interval, date))
    return rows


class Rows:
    """The (open, high, low, close) of consecutive minutes, four doubles a minute in one array: a
    symbol-day is kept in 63 KiB with its times, against 375 KiB as a list of tuples (12.3.6)."""

    def __init__(self, flat):
        self.flat = flat

    def __len__(self):
        return len(self.flat) // 4

    def __getitem__(self, k):
        if not 0 <= k < len(self):
            raise IndexError(k)
        return tuple(self.flat[4 * k:4 * k + 4])


class Inputs:
    """data.binance.vision inputs of one pass: 1m klines of one symbol at a time by day, daily
    closes kept on disk, funding rates by symbol and month. A 404 dated more than ABSENT_AFTER_DAYS
    before today is Absent; nearer is NotReady. With a fallback (TZ-77 (0)) an Absent day of klines
    is read from the exchange's own API instead, and every symbol-day so read is kept on disk, so a
    book line names the days it took from there (`used`, which the caller clears)."""

    def __init__(self, state_dir, today, rows=vision_rows, fallback=None):
        self.today, self.rows, self.klines, self.kl_sym, self.rates_by = today, rows, {}, None, {}
        self.fallback, self.used = fallback, set()
        self.closes_path = os.path.join(state_dir, "closes.json")
        try:
            with open(self.closes_path, encoding="utf-8") as fh:
                self.closes = json.load(fh)
        except (OSError, ValueError):
            self.closes = {}
        self.api_path = os.path.join(state_dir, "api-days.json")
        try:
            with open(self.api_path, encoding="utf-8") as fh:
                self.api = set(json.load(fh))
        except (OSError, ValueError):
            self.api = set()

    def from_api(self, sym, interval, date):
        """The fallback's rows for one symbol-day, the day remembered on disk."""
        rows = self.fallback(sym, interval, date)
        key = "%s %s %s" % (sym, interval, date)
        if key not in self.api:
            self.api.add(key)
            common.atomic_write(self.api_path, sorted(self.api), mode=0o640)
        return rows

    def mark(self, sym, interval, date):
        if "%s %s %s" % (sym, interval, date) in self.api:
            self.used.add("%s %s" % (interval, date))

    def fetch(self, path, ref_date):
        try:
            return self.rows(path)
        except NotPublished:
            gap = (datetime.strptime(self.today, "%Y-%m-%d") - datetime.strptime(ref_date, "%Y-%m-%d")).days
            raise (Absent if gap > ABSENT_AFTER_DAYS else NotReady)(path) from None

    def minutes(self, sym, date):
        """One day of sym's minutes inside that day, ascending: (open times, Rows' flat array). Only
        sym's days are kept -- asking for another symbol drops them (12.3.6)."""
        if sym != self.kl_sym:
            self.klines, self.kl_sym = {}, sym
        if (sym, date) not in self.klines:
            start = day_start(date)
            try:
                got = self.fetch("/daily/klines/%s/1m/%s-1m-%s.zip" % (sym, sym, date), date)
            except Absent:
                if self.fallback is None:
                    raise
                got = self.from_api(sym, "1m", date)
            rows = sorted(x for x in ((int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4])) for r in got)
                          if start <= x[0] < start + DAY_MS)
            self.klines[(sym, date)] = (array.array("q", [x[0] for x in rows]),
                                        array.array("d", [v for x in rows for v in x[1:]]))
        self.mark(sym, "1m", date)
        return self.klines[(sym, date)]

    def kl(self, sym, first, last):
        """sym's minutes from day first to day last: (open times, Rows), ascending across the days."""
        times, flat = array.array("q"), array.array("d")
        for d in days_between(first, last):
            t, f = self.minutes(sym, d)
            times.extend(t)
            flat.extend(f)
        return times, Rows(flat)

    def drop_minutes(self):
        self.klines, self.kl_sym = {}, None

    def close_on(self, sym, date):
        have = self.closes.setdefault(sym, {})
        if date not in have:
            try:
                rows = self.fetch("/daily/klines/%s/1d/%s-1d-%s.zip" % (sym, sym, date), date)
            except Absent:
                if self.fallback is None:
                    raise
                rows = self.from_api(sym, "1d", date)
            have[date] = float(rows[0][4])
            common.atomic_write(self.closes_path, self.closes, mode=0o640)
        self.mark(sym, "1d", date)
        return have[date]

    def rates(self, sym, month):
        key = (sym, month)
        if key not in self.rates_by:
            last_day = add_days((datetime.strptime(month + "-01", "%Y-%m-%d") + timedelta(days=32))
                                .strftime("%Y-%m-01"), -1)
            rows = self.fetch("/monthly/fundingRate/%s/%s-fundingRate-%s.zip" % (sym, sym, month), last_day)
            self.rates_by[key] = [(int(r[0]), float(r[2])) for r in rows]
        return self.rates_by[key]


def last_day(ep, window_end):
    """The last day whose minutes the episode's book reads: its exit at the longest delay, or
    window_end's day for a cut episode."""
    return utc_date(window_end if ep.get("cut") else ep["t_close"] + max(DELAYS_S) * 1000)


def book_episode(ep, inputs, rule, window_end):
    """The book line of one episode: sigma_for, the stop distance INV_FLOOR_SD sigma, and every
    delay; or an unbookable line. A pick's episode that closed also books, beside the verdict and
    deciding nothing, the copy entered at each delay and left at the pick's own exit, `x` (TZ-77 (2));
    a line whose inputs came from the exchange's API names those days, `api` (TZ-77 (0))."""
    line = {"k": "book", "a": ep["a"], "coin": ep["coin"], "symbol": ep["symbol"], "side": ep["side"],
            "t_open": ep["t_open"]}
    first = utc_date(ep["t_open"])
    inputs.used = set()
    try:
        sigma = sigma_for(inputs, ep["symbol"], ep["t_open"])
        dist = rule["inv_floor_sd"] * sigma
        if not dist > 0:
            raise Absent("sigma is zero")
        kl = inputs.kl(ep["symbol"], first, last_day(ep, window_end))
        line.update(sigma_d=sigma, dist=dist, d={
            str(d): book_delay(ep, d, dist, kl, rule["capital_usdt"], rule["risk_pct"] / 100, rule["fee_taker"],
                               window_end) for d in DELAYS_S})
        if ep.get("role") == "pick" and not ep.get("cut"):
            line["x"] = {str(d): book_delay(dict(ep, t_close=ep["t_close"] - d * 1000), d, dist, kl,
                                            rule["capital_usdt"], rule["risk_pct"] / 100, rule["fee_taker"], window_end)
                         for d in DELAYS_S}
    except Absent as exc:
        line["unbookable"] = str(exc)
    if inputs.used:
        line["api"] = sorted(inputs.used)
    return line


def funding_line(book, inputs):
    """The funding of one booked episode, per delay and variant, from the monthly archives."""
    line = {"k": "funding", "a": book["a"], "coin": book["coin"], "t_open": book["t_open"], "absent": False, "d": {}}
    if "d" not in book:
        line["unbooked"] = True
        return line
    spans = [(b["entry_ms"] + 60000, b[v]["exit_ms"] + 60000) for b in book["d"].values() if b for v in ("src", "stop")]
    rates = []
    if spans:
        month, end = utc_date(min(s for s, _ in spans))[:7], utc_date(max(e for _, e in spans))[:7]
        while month <= end:
            try:
                rates += inputs.rates(book["symbol"], month)
            except Absent:
                line["absent"] = True
            month = (datetime.strptime(month + "-01", "%Y-%m-%d") + timedelta(days=32)).strftime("%Y-%m")
    for d, b in book["d"].items():
        line["d"][d] = None if b is None else {
            v: funding_paid(book["side"], b["qty"], b["entry_px"], b["entry_ms"] + 60000, b[v]["exit_ms"] + 60000, rates)
            for v in ("src", "stop")}
    return line


def booked_at(b, d):
    """A book line's copy at delay d, or None: unbookable, or entered after its exit."""
    return b["d"][str(d)] if "d" in b else None


def awaits_rebook(b):
    """TZ-77 (0): a line written unbookable for an archive file before the API fallback, not yet booked again."""
    return str(b.get("unbookable", "")).startswith(REBOOK_PREFIX)


def book_lines(root, day):
    """The book lines of one day in the book file's order, each replaced by its line in rebook/<day>.jsonl
    where that file holds one (TZ-77 (0))."""
    lines = [b for b in read_jsonl(os.path.join(root, "book", day + ".jsonl")) if b["k"] == "book"]
    path = os.path.join(root, "rebook", day + ".jsonl")
    if os.path.exists(path):
        again = {(r["a"], r["coin"], r["t_open"]): r for r in read_jsonl(path) if r["k"] == "book"}
        lines = [again.get((b["a"], b["coin"], b["t_open"]), b) for b in lines]
    return lines


# --- the verdict -----------------------------------------------------------------
def decide(picks, null, results, pick_episodes):
    """results[a][d][v]: net over capital. TOP is the picks' mean; the null is every k-subset of the
    null accounts. Readable with at least one pick, NULL_MIN null accounts and EPISODES_MIN booked
    pick episodes at 1 800 s; passed when readable and, at every deciding delay on the stop
    variant, TOP > 0 and TOP > the null subsets' median."""
    k, out = len(picks), {}
    subsets = list(combinations(null, k)) if 0 < k <= len(null) else []
    for d in DELAYS_S:
        for v in ("stop", "src"):
            top = statistics.fmean(results[a][d][v] for a in picks) if k else None
            means = [statistics.fmean(results[a][d][v] for a in c) for c in subsets]
            med = statistics.median(means) if means else None
            share = sum(1 for x in means if x >= top) / len(means) if means else None
            out["%d/%s" % (d, v)] = {"top": top, "null_median": med, "null_share_at_or_above": share,
                                     "picks": {a: results[a][d][v] for a in picks}}
    readable = k >= 1 and len(null) >= NULL_MIN and pick_episodes >= EPISODES_MIN
    passed = readable and all(out["%d/stop" % d]["top"] > 0 and out["%d/stop" % d]["top"] > out["%d/stop" % d]["null_median"]
                              for d in DECIDING_S)
    return {"readable": readable, "passed": passed, "cells": out}


def nearest_rank(values, q):
    if not values:
        return None
    ordered = sorted(values)
    return ordered[max(0, math.ceil(q * len(ordered)) - 1)]


# --- records ---------------------------------------------------------------------
def write_record(state, state_dir, rel, lines=None, doc=None):
    """One record into the local mirror, atomically, and onto the pending list (inv. 72)."""
    path = os.path.join(state_dir, "records", RECORD_DIR, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if doc is not None:
        data = json.dumps(doc, separators=(",", ":"), allow_nan=False, sort_keys=True) + "\n"
    else:
        data = "".join(json.dumps(x, separators=(",", ":"), allow_nan=False, sort_keys=True) + "\n" for x in lines)
    common.atomic_write(path, data, mode=0o644)
    state["pending"] = sorted(set(state["pending"]) | {rel})


def read_jsonl(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def publish(state, state_dir, tree):
    """Pending records into the clone at origin/main and pushed (contract v30 section 8). A path
    main already holds leaves the list unchanged on main: equal bytes are done, different bytes are
    logged and main's copy stands \u2014 a record is never reopened."""
    git = lambda *a: common.git_quiet(tree, *a)  # noqa: E731
    if git("fetch", "-q", "origin", "main") != 0:
        return "fetch failed"
    git("reset", "-q", "--hard", "origin/main")
    git("clean", "-q", "-fdx", "--", RECORD_DIR)
    copied, done = [], []
    for rel in state["pending"]:
        src = os.path.join(state_dir, "records", RECORD_DIR, rel)
        dst = os.path.join(tree, RECORD_DIR, rel)
        if os.path.exists(dst):
            with open(src, "rb") as a, open(dst, "rb") as b:
                if a.read() != b.read():
                    common.log("paper: %s differs from main; main's copy stands" % rel)
            done.append(rel)
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        copied.append(rel)
    pushed = None
    if copied:
        _, pushed = common.publish(tree, [os.path.join(RECORD_DIR, r) for r in copied], "paper: " + ", ".join(copied))
        if pushed:
            done += copied
    state["pending"] = [r for r in state["pending"] if r not in done]
    return "copied=%d pushed=%s left=%d" % (len(copied), "-" if pushed is None else ("yes" if pushed else "no"),
                                            len(state["pending"]))


# --- selection ----------------------------------------------------------------------
def read_work(path):
    """The work file's lines; a torn last line is dropped."""
    out = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    break
    except FileNotFoundError:
        pass
    return out


def append_work(path, obj):
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, separators=(",", ":"), allow_nan=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def retrying(call, *args, give_up=False):
    """call(*args), waiting TRANSPORT_WAIT_S after each Transport. After TRANSPORT_MAX in a row, a step
    the selection can do without -- one account -- is given up: None, which the caller records as
    unreadable for transport, never as absent (inv. 70); a step it cannot do without ends the process,
    which its unit restarts, and the selection resumes from its work file."""
    for attempt in range(TRANSPORT_MAX):
        try:
            return call(*args)
        except Transport as exc:
            common.log("paper: transport %s, attempt %d of %d" % (exc, attempt + 1, TRANSPORT_MAX))
            time.sleep(TRANSPORT_WAIT_S)
    if give_up:
        return None
    sys.exit(4)


def select(state_dir, rule, limiter, clock=now_ms, work="selection-work.jsonl", symbols=None, exclude=(), k=TOP_K,
           draw_null=True):
    """The selection, resumable: T0, the pool, every pool account's measures, the Binance list, the
    picks walked down the ranking and the null walked down its order, each step kept in the work file.
    A rescan (TZ-75 B) runs this same function on its own work file with the selection's frozen Binance
    list, the accounts already followed excluded from the walk, k the picks still missing and no null."""
    path = os.path.join(state_dir, work)
    work = read_work(path)
    head = next((w for w in work if "t0_ms" in w), None)
    if head is None:
        head = {"t0_ms": day_start(utc_date(clock()))}
        append_work(path, head)
    t0 = head["t0_ms"]
    pool = next((w for w in work if "pool" in w), None)
    if pool is None:
        pool_list, n, bad = retrying(lambda: pool_of(iter_rows(leaderboard_chunks())))
        pool = {"pool": pool_list, "rows": n, "bad_rows": bad}
        append_work(path, pool)
        common.log("paper: pool rows=%d pool=%d bad=%d" % (n, len(pool_list), bad))
    measured = {w["a"]: w["m"] for w in work if "a" in w}
    for addr in pool["pool"]:
        if addr in measured:
            continue
        doc = retrying(info, {"type": "portfolio", "user": addr}, limiter, give_up=True)
        try:
            m = metrics(doc, t0) if doc is not None else {"unreadable": "transport", "eligible": False, "r12": False}
        except (KeyError, TypeError, ValueError, IndexError, ZeroDivisionError, OverflowError):
            m = {"unreadable": "shape", "eligible": False, "r12": False}
        measured[addr] = m
        append_work(path, {"a": addr, "m": m})
        if len(measured) % 500 == 0:
            common.log("paper: measured %d of %d" % (len(measured), len(pool["pool"])))
    symbols = symbols or next((w["symbols"] for w in work if "symbols" in w), None)
    if symbols is None:
        symbols = sorted(p["symbol"] for p in exchange.perpetuals(retrying(fetch_exchange)))
        append_work(path, {"symbols": symbols})
    symbol_set = set(symbols)
    checked = {w["c"]: w["r"] for w in work if "c" in w}

    def check(addr):
        if addr not in checked:
            start = t0 - WINDOW_DAYS * DAY_MS
            try:
                found = retrying(lambda: copyability(iter_fills(addr, start, limiter, t0 - 1, position_order=False,
                                                                kinds=(PLAIN,)), symbol_set, start, t0),
                                 give_up=True)
                checked[addr] = found if found is not None else {"unreadable": "transport", "copyable": False}
            except (KeyError, TypeError, ValueError, ArithmeticError):
                checked[addr] = {"unreadable": "shape", "copyable": False}
            append_work(path, {"c": addr, "r": checked[addr]})
        return checked[addr]

    ranked = sorted((a for a, m in measured.items() if m.get("r12")), key=lambda a: (-measured[a]["sharpe"], a))
    picks, rejected = [], []
    for addr in ranked:
        if len(picks) == k:
            break
        if addr not in exclude:
            (picks if check(addr)["copyable"] else rejected).append(addr)
    eligible = sorted(a for a, m in measured.items() if m.get("eligible"))
    null = []
    for addr in null_order(t0, [a for a in eligible if a not in picks]) if draw_null else ():
        if len(null) == NULL_M:
            break
        if check(addr)["copyable"]:
            null.append(addr)
    follow_from = clock()
    entry = lambda a: {**measured[a], **checked.get(a, {}), "address": a}  # noqa: E731
    return {"v": 1, "k": "paper-selection", "t0": iso(t0), "t0_ms": t0, "follow_from": iso(follow_from),
            "follow_from_ms": follow_from, "window_end": iso(follow_from + WINDOW_DAYS * DAY_MS),
            "window_end_ms": follow_from + WINDOW_DAYS * DAY_MS, "rule": dict(rule, delays_s=list(DELAYS_S)),
            "counts": {"rows": pool["rows"], "bad_rows": pool["bad_rows"], "pool": len(pool["pool"]),
                       "unreadable": sum(1 for m in measured.values() if m.get("unreadable")),
                       "eligible": len(eligible), "r12": len(ranked), "checked": len(checked)},
            "picks": [dict(entry(a), rank=i + 1) for i, a in enumerate(picks)],
            "rejected": [entry(a) for a in rejected], "null": [entry(a) for a in null], "ranked": ranked,
            "eligible": eligible, "symbols": symbols, "fp": fingerprint()}


def fetch_exchange():
    try:
        return exchange.fetch_info()
    except (urllib.error.URLError, OSError, http.client.HTTPException, ValueError) as exc:
        raise Transport(exc.__class__.__name__) from None


# --- following ----------------------------------------------------------------------
def addr_short(addr):
    return addr[:6] + "\u2026" + addr[-4:]


def sigma_for(inputs, sym, t_open):
    """sigma of the 31 daily closes of days D-32 ... D-2, D the opening day: every one is published
    by the time any episode of day D opens."""
    first = utc_date(t_open)
    return daily_sigma([inputs.close_on(sym, add_days(first, -k)) for k in range(SIGMA_DAYS + 2, 1, -1)])


def number(rank):
    """The whale's number: a keycap digit for 1 ... 9, else #rank."""
    return ("%d\ufe0f\u20e3" % rank) if 1 <= rank <= 9 else ("#%d" % rank)


READ_FAILED = (StopIteration, Transport, KeyError, TypeError, ValueError, ArithmeticError, AttributeError)


def leverage_in(doc, coin):
    """((the position's leverage setting, the account's notional over its value), the position, the account's
    value) of coin in one clearinghouseState answer; raises on no position or a malformed answer."""
    pos = next(p["position"] for p in doc["assetPositions"] if p["position"]["coin"] == coin)
    lev = int(pos["leverage"]["value"])
    value = float(doc["marginSummary"]["accountValue"])
    ntl = float(doc["marginSummary"]["totalNtlPos"])
    if lev < 1 or not value > 0 or not math.isfinite(ntl):
        raise ValueError("leverage")
    return (lev, ntl / value), pos, value


def ceilings(own):
    """TZ-80: how many trades at the owner's medium risk his side ceiling and his book ceiling each hold -- the
    copy line's and the book alert's alike (inv. 38)."""
    return int(round(own["side_max_pct"] / own["risk_pct"], 9)), int(round(own["book_max_pct"] / own["risk_pct"], 9))


def copy_lev(dist):
    """TZ-80: the leverage a trade's margin is stated at -- COPY_LEV, or the highest below it at which a stop
    dist of the entry away still stands inside the liquidation distance of one leverage more: an isolated
    position must reach its stop before its liquidation."""
    return max(1, min(COPY_LEV, int(1 / dist) - 1))


def copy_size(own, dist):
    """TZ-80: (notional, margin, leverage, risk) of one trade at the owner's medium risk whose stop stands dist
    of the entry away -- the copy line's and the book alert's alike (inv. 38)."""
    risk = risk_usdt(own["capital_usdt"], own["risk_pct"] / 100)
    lev = copy_lev(dist)
    return risk / dist, risk / dist / lev, lev, risk


def pick_joins(state, sel):
    """Every pick, the selection's in rank order then the rescans' by rank, and the instant each is followed
    from: follow_from for the selection's, its own join for a rescan's."""
    own = [p["address"] for p in sel["picks"]]
    added = sorted((a for a, x in state["accounts"].items() if x["role"] == "pick" and a not in own),
                   key=lambda a: state["accounts"][a]["rank"])
    return own + added, {a: state["accounts"].get(a, {}).get("join_ms", sel["follow_from_ms"]) for a in own + added}


def rescan_state(state, sel):
    """The rescan's own entry of the state, added to a state written before TZ-75 with its first rescan due
    RESCAN_FIRST_DAYS after follow_from."""
    return state.setdefault("rescan", {"n": 0, "due_ms": sel["follow_from_ms"] + RESCAN_FIRST_DAYS * DAY_MS,
                                       "running": False})


def rescan_due(state, sel, now):
    """A rescan starts, or resumes, when it is due, picks are short of TOP_K and four weeks of the window remain."""
    rs = state["rescan"]
    return (rs["due_ms"] is not None and now >= rs["due_ms"] and len(pick_joins(state, sel)[0]) < TOP_K
            and sel["window_end_ms"] - now >= RESCAN_MIN_LEFT_DAYS * DAY_MS)


def rescan_run(box, state_dir, rule, sel, exclude, k, n):
    """The thread: select() on rescan n's own work file and limiter; its result, or the name of what ended it."""
    try:
        box["result"] = select(state_dir, rule, Limiter(RESCAN_WEIGHT_PER_MIN), work="rescan-%d-work.jsonl" % n,
                               symbols=sel["symbols"], exclude=exclude, k=k, draw_null=False)
    except BaseException as exc:   # noqa: B036 -- retrying() ends a step it cannot do without by sys.exit
        box["error"] = exc.__class__.__name__


def tbilisi_date(ms):
    return datetime.fromtimestamp(ms / 1000, tz=announce.TBILISI).strftime("%d.%m.%Y")


def notify(text):
    """A notice of the test to the owner, through the copy bot's outbox (TZ-90)."""
    common.write_outbox("notice", text, common.COPY_OUTBOX)


def adopt(state, state_dir, sel, res, n, now):
    """Rescan n's picks join as picks from now, numbered after the last; the record, written once; a notice per
    whale added, or one notice that none was."""
    have = len(pick_joins(state, sel)[0])
    added = []
    for i, row in enumerate(res["picks"]):
        rank = have + i + 1
        state["accounts"][row["address"]] = {"role": "pick", "rank": rank, "join_ms": now, "last_ms": now,
                                             "last_tids": [], "polled_ms": 0, "due_ms": 0, "coins": {}, "fills": {},
                                             "lost": {}, "failing": False}
        added.append(dict(row, rank=rank))
    doc = {"v": 1, "k": "paper-rescan", "n": n, "t0": res["t0"], "t0_ms": res["t0_ms"], "joined": iso(now),
           "joined_ms": now, "counts": res["counts"], "ranked": res["ranked"], "added": added,
           "rejected": res["rejected"], "fp": fingerprint()}
    write_record(state, state_dir, "rescan/%s.json" % utc_date(res["t0_ms"]), doc=doc)
    for row in added:
        notify(N_ADDED.format(num=number(row["rank"]), addr=addr_short(row["address"]),
                                                     date=tbilisi_date(res["t0_ms"]), end=tbilisi_date(sel["window_end_ms"])))
    if not added:
        notify(N_RESCAN_NONE.format(date=tbilisi_date(res["t0_ms"]), r12=res["counts"]["r12"],
                                                           eligible=res["counts"]["eligible"]))


def starts(sel):
    """The test follows only when it can be read: at least one pick and NULL_MIN null accounts."""
    return len(sel["picks"]) >= 1 and len(sel["null"]) >= NULL_MIN


def new_state(sel):
    accounts = {}
    for role, rows in (("pick", sel["picks"]), ("null", sel["null"])):
        for row in rows:
            accounts[row["address"]] = {"role": role, "rank": row.get("rank"), "last_ms": sel["follow_from_ms"],
                                        "last_tids": [], "polled_ms": 0, "due_ms": 0, "coins": {}, "fills": {},
                                        "lost": {}, "failing": False}
    return {"v": 1, "accounts": accounts, "closed": [], "cut": False, "written": {"episodes": None, "book": None,
            "funding": None, "rebook": None, "orders": None}, "verdict": False, "pending": [], "next_work_ms": 0,
            "next_publish_ms": 0, "closed_notice": False}


def poll(addr, acct, sel, symbols, limiter, now):
    """New fills since the account's last time to MERGE_LAG_S ago, through apply_fill. The account's state changes
    only when the whole poll succeeded."""
    end = now - MERGE_LAG_S * 1000
    fills = fills_since(addr, acct["last_ms"], limiter, end) if end >= acct["last_ms"] else []
    work = json.loads(json.dumps(acct))
    _apply(addr, work, fills, sel, symbols, now)
    acct.clear()
    acct.update(work)


def _apply(addr, acct, fills, sel, symbols, now):
    window_end = sel["window_end_ms"]
    for f in fills:
        t = int(f["time"])
        if (t == acct["last_ms"] and f["tid"] in acct["last_tids"]) or t >= window_end:
            continue
        sym = symbol_for(f["coin"], symbols)
        if sym is None:
            continue
        day = utc_date(t)
        counts = acct.setdefault("twaps", {}) if f.get("twap") else acct["fills"]
        counts[day] = counts.get(day, 0) + 1
        for kind, ep in apply_fill(acct["coins"], f, sym):
            if kind == "lost":
                acct["lost"][day] = acct["lost"].get(day, 0) + 1
            elif kind == "open":
                ep.update(a=addr, role=acct["role"], rank=acct["rank"], seen_open_ms=now)
            else:
                ep.update(seen_close_ms=now, cut=False)
                acct["closed_buffer"] = acct.get("closed_buffer", []) + [ep]
    kept = [f for f in fills if int(f["time"]) < window_end]   # TZ-77 (1): a fill past the end as it stands stays
    if kept:                                                     # unread, so a window that runs on applies it
        acct["last_ms"] = max(acct["last_ms"], max(int(f["time"]) for f in kept))
        acct["last_tids"] = [f["tid"] for f in kept if int(f["time"]) == acct["last_ms"]]
    acct["polled_ms"] = now


def gather_closed(state):
    for acct in state["accounts"].values():
        state["closed"] += acct.pop("closed_buffer", [])


# --- TZ-110: the episodes TWAP orders hid, restored once ---------------------------------------------------------
def recorded_episodes(state, state_dir, sel):
    """Per account, (coin, t_open) -> t_close, None while open, of every episode the record holds: the written
    episode files, the closed not yet written and the open."""
    root = os.path.join(state_dir, "records", RECORD_DIR)
    held = {a: {} for a in state["accounts"]}
    if state["written"]["episodes"] is not None:
        for day in days_between(utc_date(sel["follow_from_ms"]), state["written"]["episodes"]):
            for e in read_jsonl(os.path.join(root, "episodes", day + ".jsonl")):
                if e["k"] == "ep":
                    held.setdefault(e["a"], {})[(e["coin"], e["t_open"])] = e["t_close"]
    for e in state["closed"]:
        held.setdefault(e["a"], {})[(e["coin"], e["t_open"])] = e["t_close"]
    for a, acct in state["accounts"].items():
        for e in acct["coins"].values():
            if e is not None:
                held[a][(e["coin"], e["t_open"])] = None
    return held


def unread_twaps(addr, slices, join, last, symbols, limiter):
    """How many TWAP orders addr ran on copyable coins between join and last executed and left no slice in what was
    read: the API keeps an account's newest slices alone, and every order."""
    doc = info({"type": "twapHistory", "user": addr}, limiter)
    if not isinstance(doc, list):
        raise ValueError("twapHistory: not a list")
    n = 0
    for row in doc:
        o = row["state"]
        t0, t1 = int(o["timestamp"]), int(row["time"]) * 1000 + 999      # an order's end comes in whole seconds
        if (symbol_for(o["coin"], symbols) is not None and float(o["executedSz"]) > 0 and t0 >= join and t1 <= last
                and not any(t0 <= t <= t1 for t in slices.get(o["coin"], ()))):
            n += 1
    return n


def restore_plan(addr, acct, join, held, sel, symbols, limiter):
    """One account replayed from its join to its last poll over both answers, against what the record holds: the closed
    episodes it lacks or still holds open, the open ones as they stand, how many it holds otherwise -- left as written --
    and whether the replay is whole: every plain fill the recorder counted, no step of a position left unexplained by a
    fill, no TWAP order without its slices. Reads only."""
    coins, closed, counts, at, gaps, slices, tids = {}, [], {}, {}, 0, {}, []
    for f in iter_fills(addr, join, limiter, acct["last_ms"]):
        t, sym = int(f["time"]), symbol_for(f["coin"], symbols)
        if t >= sel["window_end_ms"]:
            continue
        if t == acct["last_ms"]:
            tids.append(f["tid"])
        if sym is None:
            continue
        if f.get("twap"):
            slices.setdefault(f["coin"], []).append(t)
        else:
            counts[utc_date(t)] = counts.get(utc_date(t), 0) + 1
        gaps += f["coin"] in at and at[f["coin"]] != position_before(f)
        at[f["coin"]] = position_after(f)
        closed += [ep for kind, ep in apply_fill(coins, f, sym) if kind == "close"]
    unread = unread_twaps(addr, slices, join, acct["last_ms"], symbols, limiter)
    tag = {"a": addr, "role": acct["role"], "rank": acct["rank"], "restored": True, "seen_open_ms": None}
    kept = {c: e for c, e in acct["coins"].items() if e is not None}
    known = lambda ep: held.get((ep["coin"], ep["t_open"]))      # noqa: E731 -- None: unknown to the record, or open there
    return {"closed": [dict(ep, seen_close_ms=None, cut=False, **tag) for ep in closed if known(ep) is None],
            "open": {c: kept[c] if c in kept and kept[c]["t_open"] == ep["t_open"] else dict(ep, **tag)
                     for c, ep in sorted(coins.items()) if ep is not None},
            "differ": sum(1 for ep in closed if known(ep) not in (None, ep["t_close"])),
            "slices": sum(len(x) for x in slices.values()), "gaps": gaps, "unread": unread, "tids": tids,
            "complete": not gaps and not unread
            and all(counts.get(d, 0) == acct["fills"].get(d, 0) for d in set(counts) | set(acct["fills"]))}


def restore_line(p):
    return "slices=%d complete=%s gaps=%d unread=%d closed=%d open=%d differ=%d" % (
        p["slices"], "yes" if p["complete"] else "no", p["gaps"], p["unread"], len(p["closed"]), len(p["open"]), p["differ"])


def restore_next(state, state_dir, sel, symbols, limiter, now):
    """Once per account, one account a call, the picks first: restore_plan applied where the replay is whole -- its
    closed episodes join the closed, written into the next episode file and booked as any other, its open ones are
    followed from here -- and the account left as it was recorded where it is not, so no account's past is copied in
    part. After the last, paper/restore-twap.json holds every account's plan, applied or not. The account read, or
    None when none was left."""
    done = state.setdefault("twaps_restored", {})
    picks, joins = pick_joins(state, sel)
    addr = next((a for a in picks + sorted(state["accounts"]) if a not in done), None)
    if addr is None:
        return None
    acct = state["accounts"][addr]
    join = joins.get(addr, sel["follow_from_ms"])
    row = {"role": acct["role"], "lost": sum(acct["lost"].values()), "applied": False}
    if sum(acct["fills"].values()) <= RESTORE_FILLS_MAX:
        p = restore_plan(addr, acct, join, recorded_episodes(state, state_dir, sel)[addr], sel, symbols, limiter)
        if p["complete"]:
            state["closed"] += p["closed"]
            acct["coins"] = {**dict.fromkeys(acct["coins"]), **p["open"]}
            acct["last_tids"] = sorted(set(acct["last_tids"]) | set(p["tids"]))
        row.update(applied=p["complete"], **{k: p[k] for k in ("complete", "slices", "gaps", "unread", "differ")},
                   closed=[[e["coin"], e["t_open"], e["t_close"]] for e in p["closed"]],
                   open=[[c, e["t_open"]] for c, e in sorted(p["open"].items())])
        common.log("paper: restore %s %s" % (addr_short(addr), restore_line(p)))
    done[addr] = row
    if set(state["accounts"]) <= set(done) and "restored_twap" not in state:
        write_record(state, state_dir, "restore-twap.json", doc={"v": 1, "k": "paper-restore-twap", "at": iso(now),
                                                                 "at_ms": now, "fp": fingerprint(), "accounts": done})
        state["restored_twap"] = now
    return addr


def cut_open(state, sel):
    """At window_end, once every account was polled DAY_SETTLE_S past it: every open episode closes at
    window_end, cut, and following stops."""
    for addr, acct in state["accounts"].items():
        for coin, ep in list(acct["coins"].items()):
            if ep is not None:
                state["closed"].append(dict(ep, t_close=sel["window_end_ms"], px_close=None, seen_close_ms=None,
                                            cut=True))
            acct["coins"][coin] = None
    state["cut"] = True


def next_date(written, first):
    return first if written is None else add_days(written, 1)


def produce_days(state, state_dir, sel, now):
    """Episode files, in date order, for every day all accounts were polled DAY_SETTLE_S past; an
    episode that closed on a day already written goes into the next file, never lost."""
    first, last = utc_date(sel["follow_from_ms"]), utc_date(sel["window_end_ms"])
    settled = min(a["polled_ms"] for a in state["accounts"].values())
    while True:
        day = next_date(state["written"]["episodes"], first)
        if day > last or (day == last and not state["cut"]):
            return
        if day < last and settled < day_start(day) + DAY_MS + DAY_SETTLE_S * 1000:
            return
        eps = sorted((e for e in state["closed"] if utc_date(e["t_close"]) <= day),
                     key=lambda e: (e["t_close"], e["a"], e["coin"], e["t_open"]))
        head = {"k": "day", "date": day, "episodes": len(eps), "accounts": {
            a: {"fills": acct["fills"].get(day, 0), "lost": acct["lost"].get(day, 0), "twaps": acct.get("twaps", {}).get(day, 0)}
            for a, acct in sorted(state["accounts"].items())}}
        write_record(state, state_dir, "episodes/%s.jsonl" % day, [head] + [dict(e, k="ep") for e in eps])
        state["closed"] = [e for e in state["closed"] if utc_date(e["t_close"]) > day]
        state["written"]["episodes"] = day


def produce_books(state, state_dir, sel, rule, inputs):
    """Book files in date order. Per day: the latest day any episode reads is asked for first, so a
    day not yet published ends the pass after one read; then the episodes are booked one symbol at a
    time, that symbol first, so each minute file is read once; the lines keep the episode file's
    order, and the minutes are dropped when the day's pass ends, written or not (12.3.6)."""
    first, window_end = utc_date(sel["follow_from_ms"]), sel["window_end_ms"]
    while True:
        day = next_date(state["written"]["book"], first)
        if state["written"]["episodes"] is None or day > state["written"]["episodes"]:
            return
        eps = [e for e in read_jsonl(os.path.join(state_dir, "records", RECORD_DIR, "episodes", day + ".jsonl"))
               if e["k"] == "ep"]
        latest = max(((last_day(e, window_end), e["symbol"]) for e in eps), default=None)
        lines = [None] * len(eps)
        try:
            if latest is not None:
                try:
                    inputs.minutes(latest[1], latest[0])   # not yet published: NotReady ends the pass here
                except Absent:
                    pass                                   # that episode's own book records it unbookable
            for i in sorted(range(len(eps)), key=lambda i: (eps[i]["symbol"] != latest[1], eps[i]["symbol"], i)):
                lines[i] = book_episode(eps[i], inputs, rule, window_end)   # NotReady ends the pass
        finally:
            inputs.drop_minutes()
        head = {"k": "day", "date": day, "booked": sum(1 for x in lines if "d" in x),
                "unbookable": sum(1 for x in lines if "unbookable" in x)}
        write_record(state, state_dir, "book/%s.jsonl" % day, [head] + lines)
        state["written"]["book"] = day


def produce_rebooks(state, state_dir, sel, rule, inputs):
    """TZ-77 (0): every written book day holding episodes unbookable for an archive file -- written before the API
    fallback -- has those episodes booked again, once, one symbol at a time, into rebook/<day>.jsonl; a day without
    them writes nothing. NotReady ends the pass and the day is booked again whole at the next."""
    first, window_end = utc_date(sel["follow_from_ms"]), sel["window_end_ms"]
    root = os.path.join(state_dir, "records", RECORD_DIR)
    while True:
        day = next_date(state["written"]["rebook"], first)
        if state["written"]["book"] is None or day > state["written"]["book"]:
            return
        targets = [b for b in read_jsonl(os.path.join(root, "book", day + ".jsonl")) if b["k"] == "book"
                   and awaits_rebook(b)]
        if targets:
            eps = {(e["a"], e["coin"], e["t_open"]): e for e in read_jsonl(os.path.join(root, "episodes", day + ".jsonl"))
                   if e["k"] == "ep"}
            lines = [None] * len(targets)
            try:
                for i in sorted(range(len(targets)), key=lambda i: (targets[i]["symbol"], i)):
                    t = targets[i]
                    lines[i] = dict(book_episode(eps[(t["a"], t["coin"], t["t_open"])], inputs, rule, window_end),
                                    rebook=True)
            finally:
                inputs.drop_minutes()
            head = {"k": "day", "date": day, "rebooked": len(lines), "booked": sum(1 for x in lines if "d" in x),
                    "unbookable": sum(1 for x in lines if "unbookable" in x)}
            write_record(state, state_dir, "rebook/%s.jsonl" % day, [head] + lines)
        state["written"]["rebook"] = day


def produce_funding(state, state_dir, sel, inputs):
    first = utc_date(sel["follow_from_ms"])
    while True:
        day = next_date(state["written"]["funding"], first)
        if state["written"]["book"] is None or day > state["written"]["book"]:
            return
        books = book_lines(os.path.join(state_dir, "records", RECORD_DIR), day)
        if any(awaits_rebook(b) for b in books):
            return                               # TZ-77 (0): the day's rebook comes first
        lines = [funding_line(b, inputs) for b in books]
        head = {"k": "day", "date": day, "lines": len(lines), "absent": sum(1 for x in lines if x["absent"])}
        write_record(state, state_dir, "funding/%s.jsonl" % day, [head] + lines)
        state["written"]["funding"] = day


def produce_verdict(state, state_dir, sel, rule):
    last = utc_date(sel["window_end_ms"])
    if state["verdict"] or state["written"]["funding"] != last:
        return False
    root = os.path.join(state_dir, "records", RECORD_DIR)
    days = days_between(utc_date(sel["follow_from_ms"]), last)
    picks, joins = pick_joins(state, sel)
    null = [p["address"] for p in sel["null"]]
    spans = sorted(set(joins.values()))
    results = {a: {d: {"src": 0.0, "stop": 0.0} for d in DELAYS_S} for a in picks}
    spanned = {a: {j: {d: {"src": 0.0, "stop": 0.0} for d in DELAYS_S} for j in spans} for a in null}
    booked = {d: {"pick": 0, "null": 0} for d in DELAYS_S}
    lags, unbookable, absent, rebooked, api = [], 0, 0, 0, 0
    for day in days:
        for e in read_jsonl(os.path.join(root, "episodes", day + ".jsonl")):
            if e["k"] == "ep" and e["role"] == "pick" and e.get("seen_open_ms"):
                lags.append((e["seen_open_ms"] - e["t_open"]) / 1000)
        books = {(b["a"], b["coin"], b["t_open"]): b for b in book_lines(root, day)}
        rebooked += sum(1 for b in books.values() if b.get("rebook"))
        api += sum(1 for b in books.values() if "api" in b)
        for f in read_jsonl(os.path.join(root, "funding", day + ".jsonl")):
            if f["k"] != "funding":
                continue
            b = books[(f["a"], f["coin"], f["t_open"])]
            if "d" not in b:
                unbookable += 1
                continue
            absent += 1 if f["absent"] else 0
            role = "pick" if f["a"] in picks else "null"
            for d in DELAYS_S:
                cell = booked_at(b, d)
                if cell is None:
                    continue
                booked[d][role] += 1
                for v in ("src", "stop"):
                    net = (cell[v]["gross"] - cell[v]["fee"] - f["d"][str(d)][v]) / rule["capital_usdt"]
                    if role == "pick":
                        results[f["a"]][d][v] += net
                    else:
                        for j in spans:
                            if f["t_open"] >= j:
                                spanned[f["a"]][j][d][v] += net
    for a in null:   # a null account's result over every pick's own span, averaged over the picks (TZ-75 B5)
        results[a] = spanned[a][spans[0]] if len(spans) == 1 else {d: {v: statistics.fmean(
            spanned[a][joins[p]][d][v] for p in picks) for v in ("src", "stop")} for d in DELAYS_S}
    verdict = decide(picks, null, results, booked[READABLE_AT_S]["pick"])
    doc = {"v": 1, "k": "paper-verdict", "follow_from": sel["follow_from"], "window_end": sel["window_end"],
           "picks": picks, "joined": {a: iso(joins[a]) for a in picks}, "null": null, "booked": {str(d): booked[d] for d in DELAYS_S}, "unbookable": unbookable,
           "funding_absent": absent, "lag_s": {"n": len(lags), "p50": nearest_rank(lags, 0.5),
                                                 "p95": nearest_rank(lags, 0.95)}, "fp": fingerprint(),
           "window": state.get("window"), "rebooked": rebooked, "api": api}
    doc.update(verdict)
    doc["null_values"] = {"%d/stop" % d: {a: results[a][d]["stop"] for a in null} for d in DECIDING_S}   # TZ-90
    write_record(state, state_dir, "verdict.json", doc=doc)
    state["verdict"] = True
    return True


# --- TZ-77: the window as it stands, and the picks' orders ----------------------------------
def window_view(state, sel):
    """The selection with its window as it stands (TZ-77 (1)): thirteen weeks until the decision at their end,
    then the end that decision and the booking set. selection.json itself never changes."""
    w = state.get("window")
    if w is None:
        return sel
    return dict(sel, window_end_ms=w["end_ms"], window_end=iso(w["end_ms"]))


def pick_book_lines(state, state_dir, sel, picks):
    """The written book's lines of the picks' episodes, rebooks applied."""
    root = os.path.join(state_dir, "records", RECORD_DIR)
    if state["written"]["book"] is not None:
        for day in days_between(utc_date(sel["follow_from_ms"]), state["written"]["book"]):
            for b in book_lines(root, day):
                if b["a"] in picks:
                    yield b


def pick_book(state, state_dir, sel, picks):
    """The written book of the picks' episodes, rebooks applied: (booked at READABLE_AT_S, unbookable for good)."""
    booked = final = 0
    for b in pick_book_lines(state, state_dir, sel, picks):
        if booked_at(b, READABLE_AT_S) is not None:
            booked += 1
        elif "unbookable" in b and not awaits_rebook(b):
            final += 1
    return booked, final


def pick_booked(state, state_dir, sel):
    """TZ-90: per pick, its written book's episodes booked at READABLE_AT_S, rebooks applied."""
    picks = pick_joins(state, sel)[0]
    booked = dict.fromkeys(picks, 0)
    for b in pick_book_lines(state, state_dir, sel, picks):
        booked[b["a"]] += booked_at(b, READABLE_AT_S) is not None
    return booked


def view_doc(state, sel, booked, verdict=None):
    """TZ-90: the picks as the whale feed reads them -- number, address, join, episodes booked at READABLE_AT_S and
    each open episode's coin, side and opening -- with the window as it stands and the verdict once written."""
    picks, joins = pick_joins(state, sel)
    return {"v": 1, "follow_from_ms": sel["follow_from_ms"], "window_end_ms": sel["window_end_ms"],
            "cap_ms": sel["follow_from_ms"] + RUN_ON_MAX_DAYS * DAY_MS, "episodes_min": EPISODES_MIN,
            "window": state.get("window"), "cut": state["cut"], "verdict": verdict,
            "picks": [{"address": a, "rank": state["accounts"][a]["rank"], "join_ms": joins[a], "booked": booked.get(a, 0),
                       "open": sorted([c, e["side"], e["t_open"]] for c, e in state["accounts"][a]["coins"].items()
                                      if e is not None)} for a in picks]}


def verdict_view(state_dir):
    """TZ-90: the written verdict as the feed prints it: readable, passed, and at each deciding delay on the stop
    variant every pick's result, the null subsets' median and every null account's result."""
    with open(os.path.join(state_dir, "records", RECORD_DIR, "verdict.json"), encoding="utf-8") as fh:
        doc = json.load(fh)
    cells = {"%d/stop" % d: dict(doc["cells"]["%d/stop" % d], null=doc.get("null_values", {}).get("%d/stop" % d))
             for d in DECIDING_S}
    return {"readable": doc["readable"], "passed": doc["passed"], "cells": cells}


def seen_pick_episodes(state, state_dir, sel, picks):
    """Every pick episode of the window so far: in the written episode files, closed since, and open."""
    root = os.path.join(state_dir, "records", RECORD_DIR)
    n = 0
    if state["written"]["episodes"] is not None:
        for day in days_between(utc_date(sel["follow_from_ms"]), state["written"]["episodes"]):
            n += sum(1 for e in read_jsonl(os.path.join(root, "episodes", day + ".jsonl"))
                     if e["k"] == "ep" and e["a"] in picks)
    n += sum(1 for e in state["closed"] if e["a"] in picks)
    return n + sum(1 for a, acct in state["accounts"].items() if a in picks
                   for ep in acct["coins"].values() if ep is not None)


def at_window_end(state, state_dir, sel, now):
    """The end as it stands is reached and every account polled DAY_SETTLE_S past it: True when the window closes
    there (TZ-77 (1)). At thirteen weeks it closes whenever its pick episodes -- written, closed since or open, less
    those written unbookable for good -- number EPISODES_MIN or more, so wherever the verdict of thirteen weeks can
    be readable the window is thirteen weeks; otherwise it runs on, to the end fix_end sets or RUN_ON_MAX_DAYS after
    follow_from. A window that ran on closes at its end."""
    if state.get("window") is not None:
        return True
    picks = pick_joins(state, sel)[0]
    seen = seen_pick_episodes(state, state_dir, sel, picks)
    final = pick_book(state, state_dir, sel, picks)[1]
    w = {"weeks13_ms": sel["window_end_ms"], "seen": seen, "unbookable": final, "decided_ms": now}
    if seen - final >= EPISODES_MIN:
        state["window"] = dict(w, run_on=False, end_ms=sel["window_end_ms"], fixed=True)
        return True
    cap = sel["follow_from_ms"] + RUN_ON_MAX_DAYS * DAY_MS
    state["window"] = dict(w, run_on=True, end_ms=cap, fixed=False)
    notify(N_RUN_ON.format(n=seen - final, date=tbilisi_date(cap)))
    return False


def fix_end(state, state_dir, sel, now):
    """While the window runs on and its end is open: once the written book holds EPISODES_MIN pick episodes booked
    at READABLE_AT_S, the end is fixed at the first instant after now on follow_from's daily grid, the cap at the
    latest. Every fill before that end is followed as before, so the window closes there as at thirteen weeks."""
    w = state.get("window")
    if not w or not w["run_on"] or w["fixed"]:
        return False
    booked = pick_book(state, state_dir, sel, pick_joins(state, sel)[0])[0]
    if booked < EPISODES_MIN:
        return False
    e0 = w["weeks13_ms"]
    end = min(e0 + ((now - e0) // DAY_MS + 1) * DAY_MS, w["end_ms"])
    w.update(end_ms=end, fixed=True, booked=booked, fixed_ms=now)
    notify(N_END_SET.format(n=booked, date=tbilisi_date(end)))
    return True


def orders_rows(addr, limiter):
    """Every row historicalOrders answers for addr -- one per status an order took, the latest ORDERS_COMPLETE."""
    doc = info({"type": "historicalOrders", "user": addr}, limiter)
    if not isinstance(doc, list):
        raise ValueError("historicalOrders: not a list")
    return doc


def episode_oid(e, end, limiter):
    """The order of an episode's opening (end "open") or closing fill: the episode's own; for an episode written
    before TZ-77, the order of the account's fill of that coin at that millisecond; None for a cut close or none."""
    key, t = ("oid_open", e["t_open"]) if end == "open" else ("oid_close", e["t_close"])
    if e.get(key) is not None or (end == "close" and e.get("cut")):
        return e.get(key)
    return next((f["oid"] for f in fills_since(e["a"], t, limiter, t) if f["coin"] == e["coin"]), None)


def produce_orders(state, state_dir, sel, limiter, symbols, now):
    """TZ-77 (2), deciding nothing: for each day of the window over DAY_SETTLE_S ago whose episode file is written,
    orders/<day>.jsonl, once -- each pick episode of that file with the orders of its opening and closing fills, and
    every row historicalOrders answered for a pick whose status time falls in the day, on a copyable coin. A pick
    whose answer may have rolled part of that day off is marked incomplete. Transport ends the pass; the day waits."""
    first, last = utc_date(sel["follow_from_ms"]), utc_date(sel["window_end_ms"])
    root = os.path.join(state_dir, "records", RECORD_DIR)
    picks, answers = pick_joins(state, sel)[0], {}
    while True:
        day = next_date(state["written"]["orders"], first)
        start = day_start(day)
        if (day > last or state["written"]["episodes"] is None or day > state["written"]["episodes"]
                or now < start + DAY_MS + DAY_SETTLE_S * 1000):
            return
        for a in picks:
            if a not in answers:
                answers[a] = orders_rows(a, limiter)
        eps = [{"k": "ep", "a": e["a"], "coin": e["coin"], "t_open": e["t_open"], "t_close": e["t_close"],
                "cut": bool(e.get("cut")), "oid_open": episode_oid(e, "open", limiter),
                "oid_close": episode_oid(e, "close", limiter)}
               for e in read_jsonl(os.path.join(root, "episodes", day + ".jsonl")) if e["k"] == "ep" and e["a"] in picks]
        rows, heads = [], {}
        for a in picks:
            got = answers[a]
            oldest = min((int(r["statusTimestamp"]) for r in got), default=None)
            heads[a] = {"rows": len(got), "complete": len(got) < ORDERS_COMPLETE or (oldest is not None and oldest < start)}
            rows += [dict(r, k="row", a=a) for r in got if start <= int(r["statusTimestamp"]) < start + DAY_MS
                     and symbol_for(r["order"]["coin"], symbols) is not None]
        rows.sort(key=lambda r: (int(r["statusTimestamp"]), r["a"], int(r["order"]["oid"]), r["status"]))
        write_record(state, state_dir, "orders/%s.jsonl" % day,
                     [{"k": "day", "date": day, "episodes": len(eps), "rows": len(rows), "picks": heads}] + eps + rows)
        state["written"]["orders"] = day


def produce_readout(state, state_dir, sel, rule):
    """TZ-77 (2), deciding nothing: once the verdict and the window's last orders file are written, orders-readout.json
    -- over the picks' closed episodes inside their spans: how many opening, and how many closing, orders rested at
    least ANNOUNCED_S before their fill, and how long; how many orders able to open a position rested, and how many
    of those opened no episode; and, where the exit rested, the copy entered at each delay and left at the pick's own
    exit against the copy left at that delay, each gross less fees over capital."""
    last = utc_date(sel["window_end_ms"])
    if state.get("readout") or not state["verdict"] or state["written"]["orders"] != last:
        return False
    root = os.path.join(state_dir, "records", RECORD_DIR)
    picks, joins = pick_joins(state, sel)
    days = days_between(utc_date(sel["follow_from_ms"]), last)
    placed, rested, eps, books = {}, set(), [], {}
    for day in days:
        for x in read_jsonl(os.path.join(root, "orders", day + ".jsonl")):
            if x["k"] == "row":
                o = x["order"]
                placed[o["oid"]] = min(placed.get(o["oid"], o["timestamp"]), o["timestamp"])
                if (x["status"] == "open" and not o["reduceOnly"] and x["a"] in joins
                        and joins[x["a"]] <= o["timestamp"] < sel["window_end_ms"]):
                    rested.add((x["a"], o["oid"]))
            elif x["k"] == "ep" and not x["cut"] and x["a"] in joins and x["t_open"] >= joins[x["a"]]:
                eps.append(x)
        for b in book_lines(root, day):
            if b["a"] in joins:
                books[(b["a"], b["coin"], b["t_open"])] = b

    def leads(t, oid):
        return [(e, (e[t] - placed[e[oid]]) / 1000) for e in eps if e[oid] in placed]

    doc = {"v": 1, "k": "paper-orders", "picks": picks, "announced_s": ANNOUNCED_S, "episodes": len(eps), "fp": fingerprint()}
    for name, t, oid in (("entry", "t_open", "oid_open"), ("exit", "t_close", "oid_close")):
        known = leads(t, oid)
        ahead = [s for _, s in known if s >= ANNOUNCED_S]
        doc[name] = {"known": len(known), "rested": len(ahead),
                     "lead_s": {"p50": nearest_rank(ahead, 0.5), "p95": nearest_rank(ahead, 0.95)}}
    opened = {e["oid_open"] for e in eps}
    doc["resting_entries"] = {"rested": len(rested), "opened_no_episode": sum(1 for _, o in rested if o not in opened)}
    doc["exit_copy"] = {}
    for d in DELAYS_S:
        cell = {"n": 0, "at_pick_exit": {"src": 0.0, "stop": 0.0}, "at_delay": {"src": 0.0, "stop": 0.0}}
        for e, s in leads("t_close", "oid_close"):
            b = books.get((e["a"], e["coin"], e["t_open"]))
            if s < ANNOUNCED_S or b is None or booked_at(b, d) is None or (b.get("x") or {}).get(str(d)) is None:
                continue
            cell["n"] += 1
            for v in ("src", "stop"):
                cell["at_pick_exit"][v] += (b["x"][str(d)][v]["gross"] - b["x"][str(d)][v]["fee"]) / rule["capital_usdt"]
                cell["at_delay"][v] += (b["d"][str(d)][v]["gross"] - b["d"][str(d)][v]["fee"]) / rule["capital_usdt"]
        doc["exit_copy"][str(d)] = cell
    write_record(state, state_dir, "orders-readout.json", doc=doc)
    state["readout"] = True
    return True


# --- the service ---------------------------------------------------------------------
def load_state(path, sel):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return new_state(sel)


def stored_selection(state_dir, tree):
    """The selection from the local mirror, else from main."""
    for root in (os.path.join(state_dir, "records"), tree):
        try:
            with open(os.path.join(root, RECORD_DIR, "selection.json"), encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, ValueError):
            continue
    return None


def service(state_dir, tree):
    rule = load_rule()
    limiter = Limiter()
    common.git_quiet(tree, "fetch", "-q", "origin", "main")
    common.git_quiet(tree, "reset", "-q", "--hard", "origin/main")
    sel = stored_selection(state_dir, tree)
    state_path = os.path.join(state_dir, "state.json")
    if sel is None:
        common.log("paper: selection started")
        sel = select(state_dir, rule, limiter)
        state = new_state(sel)
        write_record(state, state_dir, "selection.json", doc=sel)
        end = datetime.fromtimestamp(sel["window_end_ms"] / 1000, tz=announce.TBILISI).strftime("%d.%m.%Y")
        notify(N_START.format(k=len(sel["picks"]), date=end) if starts(sel) else N_NONE)
        common.atomic_write(state_path, state, mode=0o640)
        common.log("paper: selection done picks=%d null=%d" % (len(sel["picks"]), len(sel["null"])))
    rule = sel["rule"]    # frozen at the selection: a later change of owner.json moves nothing here
    state = load_state(state_path, sel)
    rescan_state(state, sel)
    state["written"].setdefault("rebook", None)   # TZ-77: a state written before it
    state["written"].setdefault("orders", None)
    box, thread = {}, None
    written, window_failed = None, False
    restore_due, view_text, view_due, verdict, booked = 0, None, 0, None, (None, {})
    symbols = set(sel["symbols"])
    inputs_box = {}

    def inputs_for():
        today = utc_date(now_ms())
        if inputs_box.get("today") != today:
            inputs_box.update(today=today, inputs=Inputs(state_dir, today, fallback=fapi_klines))
        return inputs_box["inputs"]

    while True:
        now = now_ms()
        view = window_view(state, sel)   # TZ-77 (1): every step below reads the window as it stands
        if starts(sel) and not state["cut"] and now >= restore_due:   # TZ-110, once per account, one a loop
            try:
                if restore_next(state, state_dir, view, symbols, limiter, now) is None:
                    restore_due = float("inf")
            except (Transport, OSError, KeyError, TypeError, ValueError, ArithmeticError) as exc:
                restore_due = now_ms() + WORK_EVERY_S * 1000
                common.log("paper: restore failed (%s), resumes later" % exc.__class__.__name__)
            now = now_ms()   # the replay held the loop: every stamp below is the clock's as it stands
        if starts(sel) and not state["cut"]:
            for addr, acct in state["accounts"].items():
                if now < acct["due_ms"]:
                    continue
                acct["due_ms"] = now + 1000 * (PICK_POLL_S if acct["role"] == "pick" else NULL_POLL_S)
                try:
                    poll(addr, acct, view, symbols, limiter, now)
                    if acct["failing"]:
                        common.log("paper: poll %s answered again" % addr_short(addr))
                    acct["failing"] = False
                except (Transport, KeyError, TypeError, ValueError, ArithmeticError) as exc:
                    if not acct["failing"]:
                        common.log("paper: poll %s failed (%s)" % (addr_short(addr), exc.__class__.__name__))
                    acct["failing"] = True
            gather_closed(state)
            rs = state["rescan"]
            if thread is None and rescan_due(state, view, now):
                picks = pick_joins(state, sel)[0]
                if not rs["running"]:
                    rs.update(n=rs["n"] + 1, running=True)
                box = {}
                thread = threading.Thread(target=rescan_run, daemon=True, args=(
                    box, state_dir, rule, sel, set(picks) | {p["address"] for p in sel["null"]}, TOP_K - len(picks),
                    rs["n"]))
                limiter.per_min = WEIGHT_PER_MIN - RESCAN_WEIGHT_PER_MIN
                thread.start()
                common.log("paper: rescan %d started" % rs["n"])
            elif thread is not None and not thread.is_alive():
                thread, limiter.per_min = None, WEIGHT_PER_MIN
                if "result" in box:
                    adopt(state, state_dir, view, box["result"], rs["n"], now)
                    rs.update(running=False, due_ms=now + RESCAN_EVERY_DAYS * DAY_MS)
                    common.log("paper: rescan %d adopted picks=%d" % (rs["n"], len(box["result"]["picks"])))
                else:
                    rs["due_ms"] = now + WORK_EVERY_S * 1000
                    common.log("paper: rescan %d ended (%s), resumes later" % (rs["n"], box.get("error", "-")))
            end = view["window_end_ms"]
            if now >= end and all(a["polled_ms"] >= end + DAY_SETTLE_S * 1000 for a in state["accounts"].values()):
                try:
                    closes = at_window_end(state, state_dir, sel, now)
                except (OSError, ValueError, KeyError) as exc:   # the decision waits; the window stays as it stands
                    closes = None
                    if not window_failed:
                        common.log("paper: window decision failed (%s)" % exc.__class__.__name__)
                window_failed = closes is None
                view = window_view(state, sel)
                if closes is None:
                    pass
                elif closes:
                    cut_open(state, view)
                    if not state["closed_notice"]:
                        notify(N_CLOSED if not state["window"]["run_on"] else
                                            N_CLOSED_RUN_ON.format(date=tbilisi_date(end)))
                        state["closed_notice"] = True
                else:
                    common.log("paper: window runs on to %s" % view["window_end"])
        if starts(sel):
            try:
                produce_days(state, state_dir, view, now)
            except (OSError, ValueError) as exc:
                common.log("paper: day file failed (%s)" % exc.__class__.__name__)
            if now >= state["next_work_ms"]:
                state["next_work_ms"] = now + WORK_EVERY_S * 1000
                try:
                    produce_rebooks(state, state_dir, view, rule, inputs_for())   # TZ-77 (0): its wait ends only it
                except NotReady:
                    pass
                except (Transport, OSError, ValueError, KeyError, ArithmeticError) as exc:
                    common.log("paper: rebooking failed (%s)" % exc.__class__.__name__)
                try:
                    produce_books(state, state_dir, view, rule, inputs_for())
                    produce_funding(state, state_dir, view, inputs_for())
                    if produce_verdict(state, state_dir, view, rule):
                        notify(N_VERDICT)
                except NotReady:
                    pass
                except (Transport, OSError, ValueError, KeyError, ArithmeticError) as exc:
                    common.log("paper: booking failed (%s)" % exc.__class__.__name__)
                try:
                    if fix_end(state, state_dir, view, now):                       # TZ-77 (1)
                        common.log("paper: window ends %s" % window_view(state, sel)["window_end"])
                except (OSError, ValueError, KeyError) as exc:
                    common.log("paper: window failed (%s)" % exc.__class__.__name__)
                try:
                    produce_orders(state, state_dir, window_view(state, sel), limiter, symbols, now)   # TZ-77 (2)
                    produce_readout(state, state_dir, window_view(state, sel), rule)
                except (Transport, OSError, ValueError, KeyError, TypeError, ArithmeticError) as exc:
                    common.log("paper: orders failed (%s)" % exc.__class__.__name__)
        if starts(sel):   # TZ-90: the view the whale feed reads, written when it changes and every PUBLISH_EVERY_S
            try:
                if state["verdict"] and verdict is None:
                    verdict = verdict_view(state_dir)
                if booked[0] != (state["written"]["book"], len(state["accounts"])):   # the book read when it grows
                    booked = ((state["written"]["book"], len(state["accounts"])), pick_booked(state, state_dir, sel))
                doc = view_doc(state, window_view(state, sel), booked[1], verdict)
                text = json.dumps(doc, sort_keys=True)
                if text != view_text or now >= view_due:
                    common.atomic_write(common.COPY_VIEW, dict(doc, written_ms=now), mode=0o640)
                    view_text, view_due = text, now + PUBLISH_EVERY_S * 1000
            except (OSError, ValueError, KeyError) as exc:
                if view_due != -1:
                    common.log("paper: view failed (%s)" % exc.__class__.__name__)
                view_due = -1
        if state["pending"] and now >= state["next_publish_ms"]:
            state["next_publish_ms"] = now + PUBLISH_EVERY_S * 1000
            common.log("paper: publish " + publish(state, state_dir, tree))
        text = json.dumps(state, separators=(",", ":"), allow_nan=False)
        if text != written:
            common.atomic_write(state_path, text + "\n", mode=0o640)
            written = text
        time.sleep(LOOP_S)


# --- the probe -----------------------------------------------------------------------
def api_against_archive(sym, date):
    """TZ-77 (0): the API fallback against the archive on a day both hold -- minutes compared on (o, h, l, c) and
    the day's close; one line of counts."""
    def by_minute(rows):
        return {int(r[0]): tuple(float(x) for x in r[1:5]) for r in rows}
    arch = by_minute(vision_rows("/daily/klines/%s/1m/%s-1m-%s.zip" % (sym, sym, date)))
    api = by_minute(fapi_klines(sym, "1m", date))
    close_a = float(vision_rows("/daily/klines/%s/1d/%s-1d-%s.zip" % (sym, sym, date))[0][4])
    close_b = float(fapi_klines(sym, "1d", date)[0][4])
    return "%s %s archive=%d api=%d equal=%d close=%s" % (sym, date, len(arch), len(api), sum(
        1 for t, v in arch.items() if api.get(t) == v), "equal" if close_a == close_b else "differs")


def probe():
    """One read of every interface the service uses; one line each, counts only. Exit 0 when every
    read answered."""
    ok, limiter, t0 = True, Limiter(), day_start(utc_date(now_ms()))
    published = add_days(utc_date(now_ms()), -2)   # TZ-77: two days back, a day the archive has published by now
    prev_month = add_days(utc_date(now_ms())[:8] + "01", -1)[:7]
    steps = (
        ("leaderboard", lambda: "rows=%d pool=%d bad=%d" % (lambda p: (p[1], len(p[0]), p[2]))(
            pool_of(iter_rows(leaderboard_chunks())))),
        ("portfolio", lambda: " ".join("%s=%s" % (k, v) for k, v in sorted(
            metrics(info({"type": "portfolio", "user": PROBE_ACCOUNT}, limiter), t0).items()))),
        ("exchange", lambda: "perpetuals=%d" % len(exchange.perpetuals(fetch_exchange()))),
        ("leverage", lambda: "positions=%d" % len(info({"type": "clearinghouseState", "user": PROBE_ACCOUNT},
                                                         limiter)["assetPositions"])),
        ("fills", lambda: (lambda fl: "fills=%d first=%s" % (len(fl), iso(int(fl[0]["time"])) if fl else "-"))(
            fills_since(PROBE_ACCOUNT, t0 - WINDOW_DAYS * DAY_MS, limiter, t0 - 1))),
        ("klines_1m", lambda: "rows=%d" % len(vision_rows("/daily/klines/BTCUSDT/1m/BTCUSDT-1m-%s.zip" % published))),
        ("klines_1d", lambda: "rows=%d" % len(vision_rows("/daily/klines/BTCUSDT/1d/BTCUSDT-1d-%s.zip" % published))),
        ("funding", lambda: "rows=%d" % len(vision_rows(
            "/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-%s.zip" % prev_month))),
        ("api", lambda: api_against_archive("BTCUSDT", published)),
        ("orders", lambda: "rows=%d" % len(orders_rows(PROBE_ACCOUNT, limiter))),
    )
    for name, step in steps:
        try:
            line = step()
        except Exception as exc:
            ok, line = False, "failed (%s)" % exc.__class__.__name__
        common.log("paper: probe %s %s" % (name, line))
    common.log("paper: probe peak_rss_kib=%d" % resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return 0 if ok else 1


def restore_report(state_dir, tree):
    """TZ-110: restore_plan for each pick on the state as it stands, at PLAN_WEIGHT_PER_MIN, one line a pick; writes
    nothing. Exit 0 when it read the state and every pick."""
    sel = stored_selection(state_dir, tree)
    if sel is None:
        common.log("paper: restore-plan no selection")
        return 1
    try:
        with open(os.path.join(state_dir, "state.json"), encoding="utf-8") as fh:
            state = json.load(fh)
        view = window_view(state, sel)
        picks, joins = pick_joins(state, sel)
        held, limiter = recorded_episodes(state, state_dir, view), Limiter(PLAN_WEIGHT_PER_MIN)
        for a in picks:
            p = restore_plan(a, state["accounts"][a], joins[a], held[a], view, set(sel["symbols"]), limiter)
            common.log("paper: restore-plan %s %s" % (addr_short(a), restore_line(p)))
    except (OSError,) + READ_FAILED as exc:
        common.log("paper: restore-plan failed (%s)" % exc.__class__.__name__)
        return 1
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="the copy-trading paper test")
    parser.add_argument("--state-dir", default=STATE_DIR)
    parser.add_argument("--tree", default=TREE)
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--restore-plan", action="store_true")
    args = parser.parse_args(argv)
    if args.probe:
        return probe()
    if args.restore_plan:
        return restore_report(args.state_dir, args.tree)
    return service(args.state_dir, args.tree)


if __name__ == "__main__":
    sys.exit(main())
