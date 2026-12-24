#!/usr/bin/env python3
"""ARCHITECT-PROOF.py -- the proof bench of the CANON's proof gate: what the trading rule in force earned on history
it was never fitted to, and whether a proposed change earns more. No model, no credential, no order; it writes only
into the folder it is given and calls the repository's own rule (vps/book.py), never a copy of it.

    fetch DIR [--to DAY]          data.binance.vision's daily bars and funding: every USDT perpetual, the delisted
                                  included, and the USDT spot pairs before perpetuals existed
    rule  DIR [--to DAY]          the rule in force after costs and funding, and the exam of map section 10
    markets DIR                   the same rule on futures markets outside crypto since 1970, read once on 24.12.2026
    try   DIR FILE [--holdout K]  a candidate against the rule in force

The universe is point in time: on each day the 30 coins with the largest median turnover of the 30 days BEFORE it,
60 closed bars at least; no coin is chosen by what it did later. A ticker that stood still and came back is another
coin (LIT: Litentry until 02.2025, Lighter since 12.2025). Fills are the next open, costs book.COST_SIDE a side, the
funding the exchange's own prints. Intervals resample months in blocks of two (trades) or blocks of twenty days.

A candidate FILE defines one of
    weights(m)      an array [day, asset] of raw weights, each row decided at that day's close from m up to that close
    change(book)    an edit of vps/book.py's constants or functions, in memory
Without --holdout it is read on DISCOVERY alone. --holdout K opens the later window ONCE, for a candidate named in
map section 10 beforehand; K counts every reading ever made of that window, this one included, and divides the bar.
A candidate is adopted only if all four clauses read PASS. Any look into the future stops the reading.
"""
import argparse
import collections
import concurrent.futures
import csv
import importlib.util
import json
import os
import re
import subprocess
import sys
import urllib.parse
import zipfile
from datetime import date, datetime, timedelta, timezone

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "vps"))
import book  # noqa: E402
import paper  # noqa: E402
import score  # noqa: E402
import writer  # noqa: E402

LISTING = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
FILES = "https://data.binance.vision/"
BASE, DAY = date(2017, 8, 1), 86_400_000
T0 = int(datetime(2017, 8, 1, tzinfo=timezone.utc).timestamp() * 1000)
TOP, MIN_BARS, MAX_GAP = 30, 60, 3
DISCOVERY = (date(2020, 7, 1), date(2024, 1, 1))
# What the rule's own study had read before 22.12.2026: the owner's coins from 2023 on. Everything else is unseen --
# the perpetuals before, the other coins, every month after, and spot before the perpetuals' universe begins.
SEEN = (date(2023, 1, 1), date(2026, 12, 21))
SPOT_END, SPOT_LAST = date(2020, 3, 1), "2020-06"
LEVEL = 97.06                              # the unseen record was looked at twice: Pocock's level for two looks at 5 %
FORMER = {"RNDR", "MKR", "TON"}            # the list's coins under their earlier tickers
VOL_TARGET, GROSS_CAP, DRAWS = 0.20, 2.0, 10_000
FUTURES = ("https://github.com/robcarver17/pysystemtrade", "bbf5cf823e16be1cca27493a94099eb8cf33f6e7")
ANSWERS = 3                                # the exam's complete answers in a row, each audited
# Contracts that are no crypto asset -- equities, funds, commodities, indices, stablecoins -- by name, 22.12.2026.
OTHER = set("""
AAOI AAPL ABBV ACN ADBE AGPU AKAM ALAB AMAT AMC AMD AMDL AMGN AMZN ANET ANTHROPIC APLD APP ARM ASML ASTS AVGO AXTI
BABA BAC BE BIDU BITO BLSH BMNR BOT BRKB BSP BX BYD BZ CBRS CCJ CEG CIEN CL COHR COIN COPPER COST CRCL CRDO CRM CRML
CRWD CRWV CSCO CSOPSAMSUNG2L CSOPSKHYNIX2L CVNA CXMT DDOG DELL DIS DJT DKNG DRAM EBAY ETN EQT EWJ EWT EWY EWZ EWZS
FLEX FLNC FRHC FWDI GDX GEV GIGADEV GLW GME GOOGL GPRO GS GTLB HANMI HD HIMS HK0625 HK0700 HK0992 HK1810 HK1888 HOOD
HPE HUT HYUNDAI IBIT IBKR IBM IGV INTC INTW INX IONQ IREN IWM JNJ JPM KLAC KODEX200 KORU KSTR KUAISHOU LGELECTRONICS
LITE LLY LRCX MARA MDB MEITUAN META MINIMAX MOONSHOT MP MRK MRNA MRVL MSFT MSTR MSTU MU MUU MVLL NATGAS NAVER NBIS NET
NFLX NIO NKE NOK NOW NU NVDA NVDL NVO OKLO ON ONDS OPENAI ORCL OURA PANW PAXG PAYP PDD PFE PLTR POPMART PYPL QCOM QNTX
QQQ RDDT RDW RIVN RKLB RUM SAMSUNG SAMSUNGEM SECZ SHAZ SHOP SKDD SKHY SKHYNIX SKUU SMCI SMH SMR SNDK SNOW SNPS SNXX
SOFI SONY SOXL SOXS SOXX SPCX SPY SQQQ STRC STXX TEAM TEM TENCENT TER TMF TQQQ TSLA TSLL TSM TTWO TWST TXN TZA UBER
UNH UNITREE URNM USAR USDBRL UVXY VKTX VRT WDC WMT XAG XAU XAUT XBI XIAOMI XLE XOM XPD XPT ZHIPU ZHONGJI ZM ZS USDC
BUSD TUSD FDUSD USDEX DAI USTC BTCDOM DEFI FOOTBALL BLUEBIRD PAX USDS USDSB SUSD EUR GBP AUD TRY""".split())


def when(d):
    return BASE + timedelta(int(d))


def at(day):
    return (day - BASE).days


# ---------------------------------------------------------------- the archive

def fetch(folder, to):
    import requests
    for kind in ("um", "spot"):
        os.makedirs(os.path.join(folder, kind), exist_ok=True)
    web = requests.Session()
    web.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=48, max_retries=4))

    def listing(prefix, tag):
        out, marker = [], ""
        while True:
            q = {"prefix": prefix, "marker": marker}
            if tag == "Prefix":
                q["delimiter"] = "/"
            r = web.get(LISTING + "?" + urllib.parse.urlencode(q), timeout=60)
            r.raise_for_status()
            got = re.findall(r"<CommonPrefixes><Prefix>([^<]+)<" if tag == "Prefix" else r"<Key>([^<]+)<", r.text)
            out += got
            if "<IsTruncated>true" not in r.text or not got:
                return out
            marker = got[-1]

    def one(key):
        path = os.path.join(folder, "spot" if "/spot/" in key else "um", os.path.basename(key))
        if os.path.exists(path):
            return 0
        r = web.get(FILES + urllib.parse.quote(key), timeout=60)
        if r.status_code == 404:
            return key
        r.raise_for_status()
        with open(path + ".part", "wb") as fh:
            fh.write(r.content)
        os.replace(path + ".part", path)
        return 0

    def pairs(prefix):
        got = [x.split("/")[-2] for x in listing(prefix, "Prefix")]
        return [s for s in got if s.endswith("USDT") and "_" not in s and s[:-4] not in OTHER]

    um, spot = "data/futures/um/", "data/spot/monthly/klines/"
    names = pairs(um + "monthly/klines/")
    early = [s for s in pairs(spot) if not re.search("(BULL|BEAR|UP|DOWN)USDT$", s)]
    with concurrent.futures.ThreadPoolExecutor(48) as pool:
        keys = [k for part in pool.map(lambda s: listing(um + "monthly/klines/%s/1d/" % s, "Key")
                                       + listing(um + "monthly/fundingRate/%s/" % s, "Key"), names)
                for k in part if k.endswith(".zip")]
        last = max(k[-11:-4] for k in keys if "-1d-" in k)
        have = {os.path.basename(k) for k in keys}
        alive = [s for s in names if "%s-1d-%s.zip" % (s, last) in have]
        d = date(int(last[:4]) + (last[5:] == "12"), int(last[5:]) % 12 + 1, 1)
        while d <= to:
            keys += [um + "daily/klines/%s/1d/%s-1d-%s.zip" % (s, s, d) for s in alive]
            d += timedelta(1)
        keys += [k for part in pool.map(lambda s: listing(spot + "%s/1d/" % s, "Key"), early)
                 for k in part if k.endswith(".zip") and k[-11:-4] <= SPOT_LAST]
        absent = [x for x in pool.map(one, keys) if x]
    print("%d perpetuals, %d of them trading in %s, %d files, %d absent" % (len(names), len(alive), last, len(keys),
                                                                            len(absent)))


def read(folder, to, kind="um"):
    """{ticker: {day: (open, high, low, close, turnover, trades, taker turnover)}}, {ticker: {day: funding paid}}. A
    day without turnover is no trading day: the archive prints a dead ticker's last price until a coin takes it."""
    ms = lambda t: int(t) // 1000 if int(t) > 10 ** 14 else int(t)
    bars, paid = collections.defaultdict(dict), collections.defaultdict(lambda: collections.defaultdict(float))
    end = at(to)
    raw = os.path.join(folder, kind)
    for name in sorted(os.listdir(raw)):
        cut = re.fullmatch(r"(.+)USDT-(1d|fundingRate)-[\d-]+\.zip", name)
        if not cut:
            continue
        with zipfile.ZipFile(os.path.join(raw, name)) as z:
            text = z.read(z.namelist()[0]).decode()
        for line in text.splitlines():
            if not line[:1].isdigit():
                continue
            x = line.split(",")
            if cut[2] == "1d":
                d = (ms(x[0]) - T0) // DAY
                if 0 <= d <= end and float(x[7]) > 0:
                    bars[cut[1]][d] = tuple(float(x[i]) for i in (1, 2, 3, 4, 7, 8, 10))
            else:                                  # a print at 00:00 is paid by the holder of the day before
                d = (ms(x[0]) - T0 - 60_000) // DAY
                if 0 <= d <= end:
                    paid[cut[1]][d] += float(x[2])
    return bars, paid


class Market:
    """The archive up to a day as arrays [day, asset]: open, high, low, close, turnover, trades, taker, funding, NaN
    where the asset did not trade. name[j], first[j] and last[j] are the asset's."""
    FIELDS = ("open", "high", "low", "close", "turnover", "trades", "taker", "funding")

    def __init__(self, bars, paid, to):
        n, cols, self.name, first, last = at(to) + 1, [], [], [], []
        for s in sorted(bars):
            days = sorted(bars[s])
            cuts = [0] + [i for i in range(1, len(days)) if days[i] - days[i - 1] > MAX_GAP + 1] + [len(days)]
            for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
                run = days[a:b]
                if run[-1] - run[0] < 30:
                    continue
                x = np.full((n, 8), np.nan)
                for d in run:
                    x[d, :7] = bars[s][d]
                    x[d, 7] = paid[s].get(d, 0.0) if s in paid else 0.0
                for d in range(run[0] + 1, run[-1] + 1):
                    if np.isnan(x[d, 3]):
                        x[d] = (x[d - 1, 3],) * 4 + (0, 0, 0, 0)
                cols.append(x)
                self.name.append(s if k == 0 else "%s~%d" % (s, k))
                first.append(run[0])
                last.append(run[-1])
        cube = np.stack(cols, 1)
        for i, f in enumerate(self.FIELDS):
            setattr(self, f, cube[:, :, i])
        self.first, self.last, self.shape = np.array(first), np.array(last), self.close.shape
        self.alive, self.days, self._top = ~np.isnan(self.close), n, {}
        self.ret = np.full(self.shape, np.nan)
        self.ret[1:] = self.close[1:] / self.close[:-1] - 1
        self.btc = self.name.index("BTC")

    def cut(self, d):
        """The same market as it stood at the close of day d."""
        m = object.__new__(Market)
        m.name, m.first, m.btc, m._top = self.name, self.first, self.btc, {}
        for f in self.FIELDS + ("ret", "alive"):
            setattr(m, f, getattr(self, f)[:d + 1])
        m.last, m.days, m.shape = np.minimum(self.last, d), d + 1, (d + 1, self.shape[1])
        return m

    def universe(self, n=TOP):
        """(member, rank) on each day: the n largest by the median turnover of the thirty days before it."""
        if n not in self._top:
            member, rank = np.zeros(self.shape, bool), np.full(self.shape, 9999)
            for d in range(30, self.days):
                w = self.turnover[d - 30:d]
                ok = self.alive[d] & (d - self.first >= MIN_BARS) & ~np.isnan(w).any(0)
                size = np.where(ok, np.median(np.nan_to_num(w), axis=0), -1)
                best = [j for j in np.argsort(-size, kind="stable")[:n] if size[j] > 0]
                member[d, best], rank[d, best] = True, np.arange(len(best))
            self._top[n] = member, rank
        return self._top[n]

    def roll(self, x, n, how):
        return getattr(pd.DataFrame(x).rolling(n, min_periods=n), how)().to_numpy()

    def vol(self, n=30):
        return np.maximum(self.roll(np.log1p(self.ret), n, "std"), 0.005)

    def ranked(self, x, member):
        """Centred ranks across the members of the day, their absolute values summing to one."""
        r = pd.DataFrame(np.where(member & ~np.isnan(x), x, np.nan)).rank(axis=1).to_numpy()
        z = np.nan_to_num(r - np.nanmean(np.where(np.isnan(r).all(1, keepdims=True), 0, r), 1, keepdims=True))
        s = np.abs(z).sum(1, keepdims=True)
        return np.divide(z, s, out=np.zeros_like(z), where=s > 0)


# ---------------------------------------------------------------- the rule in force

def replays(m):
    """Every trade of vps/book.py on every asset: (asset, trade, R, closed). A contract that ended with the position
    open is settled at its last close."""
    out = []
    for j in range(m.shape[1]):
        span = range(m.first[j], m.last[j] + 1)
        bars = [(T0 + d * DAY, m.open[d, j], m.high[d, j], m.low[d, j], m.close[d, j]) for d in span]
        fund = [(T0 + (d + 1) * DAY, m.funding[d, j]) for d in span]
        trades, pos = book.replay(bars, scale=book.SCALE_R)
        if pos is not None and m.last[j] < m.days - 2:
            trades.append(dict(pos, t_exit=bars[-1][0] + DAY - 1, exit=bars[-1][4], why="settled"))
            pos = None
        out += [(j, t, book.result_r(t, fund), True) for t in trades]
        if pos is not None:
            out.append((j, pos, None, False))
    return out


def held(m, rows, ranks, ceilings):
    """book.hold() over the rows whose signal ranks(asset, day) gives a rank, None leaving the entry out."""
    spans, rank, ref = [], {}, {}
    for row in rows:
        j, t, _, closed = row
        k = ranks(j, (t["t_entry"] - T0) // DAY - 1)
        if k is None:
            continue
        key = "%s#%d" % (m.name[j], t["t_entry"])
        rank[key], ref[key] = k, row
        free = (t["t_exit"], book.AT_OPEN if t["why"] == "channel" else book.IN_DAY) if closed else None
        spans.append((key, t["side"], t["t_entry"], free))
    return [ref[k] for k, _ in sorted(book.hold(spans, rank, *ceilings), key=lambda x: (x[1], rank[x[0]]))]


def by_size(m, only=None):
    """The ranking of a point-in-time book: the majors first, as book.rank() does, then the larger turnover."""
    member, rank = m.universe()
    major = {s[:-4] for s in book.MAJORS}
    return lambda j, d: (None if d < 0 or not member[d, j] or (only and not only(m.name[j]))
                         else (0 if m.name[j] in major else 1000) + int(rank[d, j]))


def daily(m, rows):
    """The book's result day by day in R, open to open, scaled to VOL_TARGET a year on its own last sixty days."""
    pnl, raw = np.zeros(m.days), np.zeros(m.shape)
    c = book.COST_SIDE
    for j, t, _, closed in rows:
        a, b = [(x - T0) // DAY if x is not None else m.days for x in (t["t_entry"], t["t_exit"] if closed else None)]
        side, entry, part = t["side"], t["entry"], 1.0
        dist, half = abs(entry - t["stop"]) / entry, (t["t_scale"] - T0) // DAY if "t_scale" in t else None
        for d in range(a, min(b, m.days - 1) + 1):
            if d == b and t["why"] == "channel":
                pnl[d] -= part * c / dist
                break
            nxt = m.open[d + 1, j] if d + 1 < m.days and not np.isnan(m.open[d + 1, j]) else m.close[d, j]
            end, rest = t["exit"] if d == b else nxt, 0.5 if d == half else part
            got = rest * side * (end - m.open[d, j]) / entry - (d == a) * c - (d == b) * rest * c
            if d == half:
                got += 0.5 * side * (t["scale_px"] - m.open[d, j]) / entry - 0.5 * c
            if d < b:
                got -= part * side * m.funding[d, j]
            pnl[d] += got / dist
            raw[d - 1, j] += side * part * m.open[d, j] / entry / dist
            part = rest
    size, ret = np.zeros(m.days), np.nan_to_num(m.ret)
    for d in range(60, m.days):
        k = np.nonzero(raw[d - 1])[0]
        v = (ret[d - 60:d][:, k] @ raw[d - 1, k]).std() * np.sqrt(365) if len(k) else 0
        if v > 0:
            size[d] = min(VOL_TARGET / v, GROSS_CAP / np.abs(raw[d - 1, k]).sum())
    return pnl * size


# ---------------------------------------------------------------- the readings

def of_months(values, months, level):
    """The interval of the mean of the trades at that level, in per cent, and the chance it is not above zero."""
    rng, u = np.random.default_rng(1), np.arange(months.min(), months.max() + 1)
    s, n = np.array([values[months == k].sum() for k in u]), np.array([(months == k).sum() for k in u])
    ix = ((rng.integers(0, len(u), (DRAWS, len(u) // 2 + 1))[:, :, None] + np.arange(2)).reshape(DRAWS, -1)
          [:, :len(u)] % len(u))
    mean = s[ix].sum(1) / np.maximum(n[ix].sum(1), 1)
    return np.percentile(mean, [50 - level / 2, 50 + level / 2]), (mean <= 0).mean()


def trades_line(label, rows, a, b, level=95.0):
    part = [(t, r) for _, t, r, closed in rows if closed and at(a) <= (t["t_entry"] - T0) // DAY < at(b)]
    if len(part) < 5:
        print("  %-26s %d trades" % (label, len(part)))
        return None
    r, day = np.array([x[1] for x in part]), [when((t["t_entry"] - T0) // DAY) for t, _ in part]
    (lo, hi), p = of_months(r, np.array([d.year * 12 + d.month for d in day]), level)
    s = book.summary([x[1] for x in sorted(part, key=lambda x: x[0]["t_exit"])])
    print("  %-26s %4d trades, %2.0f %% win, %+.3f R each [%+.3f; %+.3f] p %.4f, %+7.1f R, PF %.2f, drawdown %4.1f R"
          % (label, s["n"], 100 * s["win"], s["mean"], lo, hi, p, s["total"], s["pf"], s["maxdd"]))
    return lo


def sharpe(x):
    return x.mean() / x.std() * np.sqrt(365) if x.std() > 0 else 0.0


def of_days(x, y=None):
    """The resampled Sharpe ratio of x, or of x less that of y on the same days."""
    rng, n, out = np.random.default_rng(1), len(x), np.empty(DRAWS)
    for i in range(DRAWS):
        new = rng.random(n) < 0.05
        new[0] = True
        pos = np.arange(n)
        start = np.maximum.accumulate(np.where(new, pos, 0))
        ix = (rng.integers(0, n, n)[start] + pos - start) % n
        out[i] = sharpe(x[ix]) - (sharpe(y[ix]) if y is not None else 0.0)
    return out


def days_line(label, x, a, b):
    part, draws = x[a:b], of_days(x[a:b])
    curve, years = np.r_[0, np.cumsum(part)], collections.OrderedDict()
    for d in range(a, b):
        years[when(d).year] = years.get(when(d).year, 0.0) + x[d]
    fall = (np.maximum.accumulate(curve) - curve).max()
    each = " ".join("%d %+.0f" % (y, 100 * v) for y, v in years.items())
    print("  %-26s Sharpe %+.2f [%+.2f; %+.2f] p %.3f, %+5.1f %% a year, drawdown %4.1f %% | %s" % (
        label, sharpe(part), *np.percentile(draws, [2.5, 97.5]), (draws <= 0).mean(), part.mean() * 36500, 100 * fall,
        each))
    return sharpe(part), (draws <= 0).mean(), list(years.values())


def floor(t):
    """What an open trade's own stops leave it, in R after costs: the half taken at its target and the rest at its
    entry, or the whole loss while the target stands."""
    dist = abs(t["entry"] - t["stop"]) / t["entry"]
    got = 0.5 * t["side"] * (t["scale_px"] / t["entry"] - 1) / dist if "t_scale" in t else -1.0
    return got - 2 * book.COST_SIDE / dist


def marked(m, row, paid, last):
    """(R, closed) of a trade as it stood at the close of day `last`, after costs and funding."""
    j, t, r, closed = row
    out = (t["t_exit"] - T0) // DAY if closed else None
    c = m.close[last, j]
    if out is not None and out <= last or np.isnan(c):
        return r, True
    e, side, a = t["entry"], t["side"], (t["t_entry"] - T0) // DAY
    dist, got, part, b = abs(e - t["stop"]) / e, 0.0, 1.0, last + 1
    fee = side * (paid[b, j] - paid[a, j])
    if "t_scale" in t and (t["t_scale"] - T0) // DAY <= last:
        half = (t["t_scale"] - T0) // DAY
        got, part = 0.5 * side * (t["scale_px"] / e - 1), 0.5
        fee = side * (paid[half, j] - paid[a, j] + 0.5 * (paid[b, j] - paid[half, j]))
    return (got + part * side * (c / e - 1) - fee - 2 * book.COST_SIDE) / dist, False


def presses():
    """The repository's press records, oldest first: (stem, record, usage or {})."""
    folder, out = os.path.join(ROOT, "analyst", "press"), []
    for name in os.listdir(folder):
        got = re.fullmatch(r"(\d{4}-\d\d-\d\d)(?:-(\d+))?\.json", name)
        if got:
            stem, docs = name[:-5], []
            for path in (name, stem + "-usage.json"):
                try:
                    with open(os.path.join(folder, path), encoding="utf-8") as fh:
                        docs.append(json.load(fh))
                except (OSError, ValueError):
                    docs.append({})
            out.append((got.group(1), int(got.group(2) or 1), stem, *docs))
    return [x[2:] for x in sorted(out, key=lambda x: x[:2])]


def same_states(m, records):
    """How many rule states the server printed equal the archive's: side, day, entry, stop, target, exit level, ATR."""
    newest, total, equal = {n.split("~")[0]: j for j, n in enumerate(m.name)}, 0, 0
    near = lambda x, y: x == y or (isinstance(x, (int, float)) and isinstance(y, (int, float)) and y
                                   and abs(x / y - 1) < 1e-6)
    for _, rec, _ in records:
        for s, st in (rec.get("states") or {}).items():
            j, d = newest.get(s[:-4]), at(date.fromisoformat(st["asof"])) if st.get("asof") else m.days
            if st.get("state") not in ("long", "short", "flat") or j is None or d >= m.days:
                continue
            bars = [(T0 + k * DAY, m.open[k, j], m.high[k, j], m.low[k, j], m.close[k, j])
                    for k in range(max(m.first[j], d - 398), d + 1)]
            mine = book.state_of(s, bars, m.open[d + 1, j] if d + 1 < m.days else None)[0]
            total += 1
            equal += all(near(st.get(k), mine.get(k)) for k in ("state", "entry_date", "entry", "stop", "target",
                                                                 "exit_level", "atr20"))
    return equal, total


def exam(m, rows, rank, ceilings, low):
    """The five checks before real money (map section 10, row «The engine places no order on the exchange»). A hundred
    closed trades, the exam until 24.12.2026, let a rule with no edge through 47 % of the time."""
    go, end = at(date.fromisoformat(score.GO_LIVE)), m.days - 1
    paid = np.vstack([np.zeros(m.shape[1]), np.cumsum(np.nan_to_num(m.funding), axis=0)])
    begin = lambda row: (row[1]["t_entry"] - T0) // DAY

    def book_of(a, last):
        got = held(m, [x for x in rows if a <= begin(x) <= last], lambda j, d: rank.get(j), ceilings)
        return [marked(m, x, paid, last) for x in got], got
    now, mine = book_of(go, end)
    total, days = sum(r for r, _ in now), end - go + 1
    past = np.array([sum(r for r, _ in book_of(a, a + days - 1)[0]) for a in range(at(DISCOVERY[0]), go - days, 7)])
    bar = np.percentile(past, 5)
    records = presses()
    equal, states = same_states(m, records)
    tested, ledger = {("%sUSDT" % m.name[j].split("~")[0], t["t_entry"]): (t, r) for j, t, r, c in mine if c}, 0
    folder = os.path.join(ROOT, "analyst", "score", "held")
    files = sorted(os.listdir(folder)) if os.path.isdir(folder) else []
    for name in files:
        with open(os.path.join(folder, name), encoding="utf-8") as fh:
            x = json.load(fh)
        t, r = tested.get((x["symbol"], x["t_entry"]), (None, None))
        ledger += t is not None and abs(t["entry"] / x["entry"] - 1) + abs(t["exit"] / x["exit"] - 1) < 1e-9
    row = 0
    for _, _, u in reversed(records):
        if not u.get("answer_chars") or u.get("is_error"):
            break
        row += 1
    print("THE EXAM before real money")
    for text, ok in (
            ("1 the record it never saw: lower end %+.3f R" % (low or 0), bool(low) and low > 0),
            ("2 the same rule outside crypto: 18 434 trades, lower end +0.084 R -- a closed archive, read 24.12.2026 "
             "(`markets`)", True),
            ("3 the server's rule is the tested one: %d of %d printed states, %d of %d closed trades"
             % (equal, states, ledger, len(files)), equal == states and ledger == len(files)),
            ("4 the held book at the last close %+.2f R, %d of %d closed: above %.0f %% of %d earlier windows of %d "
             "days, their 5th percentile %+.1f R" % (total, sum(c for _, c in now), len(now),
                                                     100 * (past < total).mean(), len(past), days, bar), total > bar),
            ("5 complete answers in a row: %d of %d, each to be audited" % (min(row, ANSWERS), ANSWERS),
             row >= ANSWERS)):
        print("  %s  %s" % ("PASS" if ok else "OPEN" if text[0] == "5" else "FAIL", text))


def markets(folder):
    """vps/book.py's rule on every futures market of a public archive, bitcoin and ether out, 1970 to 28.03.2024. The
    files hold one price a day, so a bar opens at its own close and spans the last close and this one: the entry fills
    a whole day late, a stop at the close beyond it, and STOP_ATR doubles, because such a bar's range is half a true
    one. Costs 0.05 R a trade; the bar -- the lower end of the 99 % interval -- was fixed before the reading."""
    repo, sha = FUTURES
    if not os.path.isdir(os.path.join(folder, "data")):
        os.makedirs(folder, exist_ok=True)
        for args in (("init", "-q"), ("fetch", "-q", "--depth", "1", "--filter=blob:none", repo, sha),
                     ("sparse-checkout", "set", "data/futures/adjusted_prices_csv", "data/futures/csvconfig"),
                     ("checkout", "-q", sha)):
            subprocess.run(["git", "-C", folder, *args], check=True)
    base = os.path.join(folder, "data", "futures")
    with open(os.path.join(base, "csvconfig", "instrumentconfig.csv"), encoding="utf-8") as fh:
        kind = {r["Instrument"]: r["AssetClass"] for r in csv.DictReader(fh)}
    best = {}
    for name in sorted(os.listdir(os.path.join(base, "adjusted_prices_csv"))):
        s, px = name[:-4], {}
        with open(os.path.join(base, "adjusted_prices_csv", name), encoding="utf-8") as fh:
            for line in list(fh)[1:]:
                day, value = line.rstrip("\n").split(",")[:2]
                if value and float(value) == float(value) and date.fromisoformat(day[:10]).weekday() < 5:
                    px[day[:10]] = float(value)
        one = re.sub(r"[_-](micro|mini|small)$", "", s, flags=re.I)      # one contract a market, the longest history
        if (len(px) >= 750 and not re.search("BITCOIN|ETHER|CRYPTO", s.upper())
                and len(px) > len(best.get(one, (0, ()))[1])):
            best[one] = (s, px)
    book.STOP_ATR, book.COST_SIDE, out = 2 * book.STOP_ATR, 0.0, []
    for s, px in best.values():
        days, c = sorted(px), np.array([px[d] for d in sorted(px)])
        c = c - min(c.min(), 0) + 10 * (np.abs(np.diff(c)).max() + 1e-9) + np.abs(c).max()     # none below zero
        ms = [int(datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp() * 1000) for d in days]
        bars = [(ms[i], c[i], max(c[i - 1], c[i]), min(c[i - 1], c[i]), c[i]) for i in range(1, len(c))]
        for t in book.replay(bars, scale=book.SCALE_R)[0]:
            day = datetime.fromtimestamp(t["t_entry"] / 1000, timezone.utc)
            out.append((kind.get(s, "?"), day.year, day.year * 12 + day.month, book.result_r(t, []) - 0.05))
    r, year, month = (np.array([x[k] for x in out]) for k in (3, 1, 2))
    kinds = np.array([x[0] for x in out])
    groups = [("every market", r == r, 99.0)] + [("%ds" % y, (year >= y) & (year < y + 10), 95.0)
                                                  for y in range(1970, 2030, 10)]
    groups += [(k, kinds == k, 95.0) for k in sorted(set(kinds)) if (kinds == k).sum() >= 100]
    print("%d markets, %d closed trades, %d-%d" % (len(best), len(r), year.min(), year.max()))
    for label, q, level in groups:
        (lo, hi), p = of_months(r[q], month[q], level)
        print("  %-14s %6d trades, %2.0f %% win, %+.3f R each, %.0f %% [%+.3f; %+.3f] p %.4f"
              % (label, q.sum(), 100 * (r[q] > 0).mean(), r[q].mean(), level, lo, hi, p))


def rule(folder, to):
    bars, paid = read(folder, to)
    m = Market(bars, paid, to)
    lists = [s[:-4] for s in writer.payload_symbols(ROOT)]
    ceilings = paper.ceilings(paper.owner_book(ROOT))
    rows, end = replays(m), to + timedelta(1)
    print("%d assets to %s, funding to %s; the rule %d/%d, stop %.0f ATR, half at %.0f R; at most %d a side, %d in all"
          % (m.shape[1], to, when(max(max(p) for p in paid.values() if p)), book.ENTRY_N, book.EXIT_N, book.STOP_ATR,
             book.SCALE_R, *ceilings))
    fresh = [m.name[j] for j in np.nonzero(m.universe()[0].any(0))[0] if when(m.first[j]) > SEEN[1]]
    if fresh:
        print("  first traded since %s and among the 30 largest: %s -- what is no crypto asset goes into OTHER"
              % (SEEN[1], " ".join(fresh)))
    full = held(m, rows, by_size(m), ceilings)
    mine = set(lists) | FORMER
    other = held(m, rows, by_size(m, lambda s: s.split("~")[0] not in mine), ceilings)
    entry = lambda row: when((row[1]["t_entry"] - T0) // DAY)
    known = lambda row: SEEN[0] <= entry(row) <= SEEN[1]
    unseen = [x for x in full if not known(x)] + [x for x in other if known(x)]
    print("the 30 largest coins of each day")
    for label, a, b in (("2020-2022, never seen", BASE, SEEN[0]), ("2023 on", SEEN[0], end), ("all", BASE, end)):
        trades_line(label, full, a, b)
    last = date(int(SPOT_LAST[:4]), int(SPOT_LAST[5:]), 30)
    s = Market(*read(folder, last, "spot"), last)
    old = [x for x in held(s, replays(s), by_size(s), ceilings) if entry(x) < SPOT_END]
    print("never seen: spot before the perpetuals, every coin before 2023 and after %s, coins outside the list between"
          % SEEN[1])
    trades_line("2017-2020.02, spot", old, BASE, SPOT_END)
    trades_line("the perpetuals", unseen, BASE, end)
    low = trades_line("both, at %.2f %%" % LEVEL, old + unseen, BASE, end, LEVEL)
    print("  GATE, archive condition -- the lower end above zero: %s" % ("PASS" if low and low > 0 else "FAIL"))
    # the owner's list: the coin that holds the ticker today, in book.rank()'s order
    live = {}
    for j, s in enumerate(m.name):
        if s.split("~")[0] in lists:
            live[s.split("~")[0]] = j
    order = book.rank([s + "USDT" for s in lists])
    rank = {j: order[s + "USDT"] for s, j in live.items()}
    own = held(m, rows, lambda j, d: rank.get(j), ceilings)
    print("the owner's list of today, %d coins -- chosen in 2025-2026, so its past flatters it" % len(live))
    trades_line("the list", own, BASE, end)
    a, b = at(DISCOVERY[0]), m.days - 1
    print("day by day, each book scaled to %.0f %% volatility a year" % (100 * VOL_TARGET))
    days_line("the 30 largest", daily(m, full), a, b)
    days_line("the list", daily(m, own), a, b)
    # the forward book: entries since score.GO_LIVE from an empty book, a target's half counted once it is taken
    go = date.fromisoformat(score.GO_LIVE)
    now = held(m, rows, lambda j, d: rank.get(j) if when(d + 1) >= go else None, ceilings)
    done = [r for _, _, r, closed in now if closed]
    left = [floor(t) for _, t, _, closed in now if not closed]
    print("the forward book since %s: %d closed %+.2f R; %d open, no less than %+.2f R at their stops, funding out; "
          "together %+.2f R" % (go, len(done), sum(done), len(left), sum(left), sum(done) + sum(left)))
    exam(m, rows, rank, ceilings, low)


# ---------------------------------------------------------------- a candidate

def scaled(m, raw):
    """The candidate's weights: VOL_TARGET a year by themselves on the last sixty days, then the gross cap."""
    out, ret = np.zeros(m.shape), np.nan_to_num(m.ret)
    raw = np.where(m.alive, np.nan_to_num(raw), 0.0)
    for d in range(60, m.days):
        k = np.nonzero(raw[d])[0]
        v = (ret[d - 59:d + 1][:, k] @ raw[d, k]).std() * np.sqrt(365) if len(k) else 0
        if v > 0:
            x = raw[d, k] * VOL_TARGET / v
            out[d, k] = x * min(1.0, GROSS_CAP / np.abs(x).sum())
    return out


def earned(m, w):
    """What the weights of each close earned from the next open to the one after, on the day they were held."""
    gone, nxt, nxt2 = np.full((2, m.shape[1]), np.nan), None, None
    nxt, nxt2 = np.vstack([m.open, gone])[1:-1], np.vstack([m.open, gone])[2:]
    last = np.vstack([m.close, gone[:1]])[1:]
    ret = np.where(np.isnan(nxt2), last / nxt - 1, nxt2 / nxt - 1)
    w = np.where(np.isnan(ret), 0.0, w)
    paid = np.vstack([np.nan_to_num(m.funding), np.zeros((1, m.shape[1]))])[1:]
    turn = np.abs(np.diff(np.vstack([np.zeros((1, m.shape[1])), w]), axis=0)).sum(1)
    x = (w * np.nan_to_num(ret)).sum(1) - (w * paid).sum(1) - book.COST_SIDE * turn
    return np.r_[0.0, x[:-1]]


def attempt(folder, path, holdout, to):
    spec = importlib.util.spec_from_file_location("candidate", path)
    cand = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cand)
    m = Market(*read(folder, to), to)
    ceilings = paper.ceilings(paper.owner_book(ROOT))
    base = daily(m, held(m, replays(m), by_size(m), ceilings))
    probe = [int(d) for d in np.random.default_rng(7).integers(at(DISCOVERY[0]), at(DISCOVERY[1]), 3)]
    if hasattr(cand, "weights"):
        w = cand.weights(m)
        for d in probe:
            seen = np.nan_to_num(cand.weights(m.cut(d))[d])
            if not np.allclose(seen, np.nan_to_num(w[d]), atol=1e-9):
                sys.exit("LOOK-AHEAD: the weights of %s change once later days are known" % when(d))
        x = earned(m, scaled(m, w))
    else:
        cand.change(book)
        rows = replays(m)
        sign = lambda rs, d: sorted((m.name[j], t["t_entry"], t["side"], round(t["stop"], 12)) for j, t, _, _ in rs
                                    if (t["t_entry"] - T0) // DAY <= d)
        for d in probe:
            if sign(rows, d) != sign(replays(m.cut(d)), d):
                sys.exit("LOOK-AHEAD: the entries to %s change once later days are known" % when(d))
        x = daily(m, held(m, rows, by_size(m), ceilings))
    a, b = at(DISCOVERY[0]), at(DISCOVERY[1])
    print("DISCOVERY %s to %s" % DISCOVERY)
    days_line("the rule in force", base, a, b)
    days_line("the candidate", x, a, b)
    gain = of_days(x[a:b], base[a:b])
    print("  better than the rule in force by %+.2f, p %.3f" % (gain.mean(), (gain <= 0).mean()))
    if not holdout:
        return
    a, b = b, m.days - 1
    print("HOLDOUT %s to %s, reading %d of this window" % (when(a), when(b - 1), holdout))
    days_line("the rule in force", base, a, b)
    s, p, years = days_line("the candidate", x, a, b)
    gain = (of_days(x[a:b], base[a:b]) <= 0).mean()
    lost = [-y for y in years if y < 0]
    bar = (("Sharpe %.2f, 0.80 at least" % s, s >= 0.8),
           ("p %.3f against zero, under %.4f" % (p, 0.05 / holdout), p < 0.05 / holdout),
           ("%d losing years, one at most and under a third of the gains" % len(lost),
            len(lost) <= 1 and 3 * sum(lost) < sum(y for y in years if y > 0)),
           ("p %.3f against the rule in force, under %.4f" % (gain, 0.10 / holdout), gain < 0.10 / holdout))
    for text, ok in bar:
        print("  %s  %s" % ("PASS" if ok else "FAIL", text))
    print("ADOPT" if all(ok for _, ok in bar) else "NOT ADOPTED -- the rule in force stands")


def main():
    ap = argparse.ArgumentParser(description="the proof bench")
    ap.add_argument("mode", choices=("fetch", "rule", "markets", "try"))
    ap.add_argument("folder")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--to", type=date.fromisoformat, default=datetime.now(timezone.utc).date() - timedelta(2))
    ap.add_argument("--holdout", type=int, default=0, metavar="K")
    a = ap.parse_args()
    if a.mode == "fetch":
        fetch(a.folder, a.to)
    elif a.mode == "rule":
        rule(a.folder, a.to)
    elif a.mode == "markets":
        markets(a.folder)
    elif a.file:
        attempt(a.folder, a.file, a.holdout, a.to)
    else:
        ap.error("try needs the candidate's file")


if __name__ == "__main__":
    main()
