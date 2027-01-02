#!/usr/bin/env python3
"""ARCHITECT-PROOF.py -- the proof bench of the CANON's proof gate: what the trading rule in force earned on history
it was never fitted to, and whether a proposed change earns more. No model, no credential, no order; it writes only
into the folder it is given and calls the repository's own rule (vps/book.py), never a copy of it.

    fetch DIR [--to DAY]          data.binance.vision's daily bars and funding: every USDT perpetual, the delisted
                                  included, and the USDT spot pairs before perpetuals existed
    rule  DIR [--to DAY]          the rule in force after costs and funding, and the exam of map section 10
    limits DIR [--to DAY]         what each limit between the rule and the owner kept back on his list, and what it made
    order DIR [--to DAY]          vps/order.py itself on every entry of the hundred largest: does the better-placed earn more;
                                  and the entries the morning message told, each against the archive's
    markets DIR                   the same rule on futures markets outside crypto since 1970, read once on 24.12.2026
    try   DIR FILE [--holdout K]  a candidate against the rule in force
    replay DIR [--per N]          the proof of the program itself, after `fetch`: vps/press.py of this tree at N random
                                  minutes of each day of the last eight weeks, every figure it prints against the
                                  archive; a clone of another commit with this file laid in it reads that commit
    watch DIR                     vps/alarm.py itself on the last month of the two sources it reads: every alert, its
                                  minutes after the line and where the coin went in the four hours after
    whales DIR [--to DAY]         the search for whales worth following: every living account of Hyperliquid's leaderboard by
                                  the year of its whole money, those that pass by their own trades copied 30 minutes late on
                                  Binance; three hours, nearly all of them the API's rate; begun again it goes on
    places DIR [--to DAY]         the order of the whales followed and of the frozen twenty: every trade the API serves, copied as
                                  `whales` copies them; fifteen minutes, begun again it goes on
    copytest                      the copy test as it stands and the whales followed, for the owner's report; JSON
    chain                         the monthly audit's first command: every part of the chain by what it left behind

The universe is point in time: on each day the 30 coins with the largest median turnover of the 30 days BEFORE it,
60 closed bars at least; no coin is chosen by what it did later. A ticker that stood still and came back is another
asset: LIT~1 is Lighter, ANT~1 Anthropic's share. Fills are the next open, costs book.COST_SIDE a side, the funding the
exchange's prints. Intervals resample months in blocks of two (trades) or blocks of twenty days.

A candidate FILE defines one of
    weights(m)      an array [day, asset] of raw weights, each row decided at that day's close from m up to that close
    change(book)    an edit of vps/book.py's constants or functions, in memory
Without --holdout it is read on DISCOVERY alone. --holdout K opens the later window ONCE, for a candidate named in
map section 10 beforehand; K counts every reading ever made of that window, this one included, and divides the bar.
A candidate is adopted only if all four clauses read PASS. Any look into the future stops the reading.
"""
import argparse
import bisect
import collections
import concurrent.futures
import csv
import importlib.util
import json
import math
import multiprocessing
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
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
try:
    import order as placing  # noqa: E402
except ModuleNotFoundError:                # it reaches main with TZ-112, after this file
    placing = None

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
# No crypto asset -- equities, funds, commodities, indices, stablecoins -- by Market's name.
OTHER = set("""
ANT~1 AAOI AAPL ABBV ACN ADBE AGPU AKAM ALAB AMAT AMC AMD AMDL AMGN AMZN ANET ANTHROPIC APLD APP ARM ASML ASTS AVGO AXTI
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

def session():
    import requests
    web = requests.Session()
    web.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=48, max_retries=4))
    return web


def keep(web, key, path):
    """One file of the archive at `path`, read once: 0, or its key where the archive has none."""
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


def fetch(folder, to):
    for kind in ("um", "spot"):
        os.makedirs(os.path.join(folder, kind), exist_ok=True)
    web = session()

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
        return keep(web, key, os.path.join(folder, "spot" if "/spot/" in key else "um", os.path.basename(key)))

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
                run, name = days[a:b], "%s~%d" % (s, k) if k else s
                if run[-1] - run[0] < 30 or name in OTHER:
                    continue
                x = np.full((n, 8), np.nan)
                for d in run:
                    x[d, :7] = bars[s][d]
                    x[d, 7] = paid[s].get(d, 0.0) if s in paid else 0.0
                for d in range(run[0] + 1, run[-1] + 1):
                    if np.isnan(x[d, 3]):
                        x[d] = (x[d - 1, 3],) * 4 + (0, 0, 0, 0)
                cols.append(x)
                self.name.append(name)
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
    """The repository's press records, oldest first."""
    folder, out = os.path.join(ROOT, "analyst", "press"), []
    for name in os.listdir(folder):
        got = re.fullmatch(r"(\d{4}-\d\d-\d\d)(?:-(\d+))?\.json", name)
        if got:
            with open(os.path.join(folder, name), encoding="utf-8") as fh:
                out.append((got.group(1), int(got.group(2) or 1), json.load(fh)))
    return [x[2] for x in sorted(out, key=lambda x: x[:2])]


def same_states(m, records):
    """How many states the server printed under the plan (records of v 2, TZ-101) equal the archive's: side, day, entry,
    stops, target, exit level, ATR; and a position today has closed, the one that stood and what closed it. What the
    archive cannot tell yet is unread, never unequal (map inv. 70): a coin's day still out, every state on the bar that
    fills it, and an entry filled at the open after the archive's last day."""
    newest, total, equal, unread = {n.split("~")[0]: j for j, n in enumerate(m.name)}, 0, 0, 0
    near = lambda x, y: x == y or (isinstance(x, (int, float)) and isinstance(y, (int, float)) and y
                                   and abs(x / y - 1) < 1e-6)
    for rec in records:
        for s, st in ((rec.get("states") or {}) if rec.get("v", 1) >= 2 else {}).items():
            j, d = newest.get(s[:-4]), at(date.fromisoformat(st["asof"])) if st.get("asof") else m.days
            if st.get("state") not in ("long", "short", "flat") or j is None or d >= m.days:
                continue
            if not m.alive[d, j] or (m.turnover[max(m.first[j], d - 398):d + 1, j] == 0).any() \
                    or d + 1 >= m.days and (st.get("entry_date") or "") > st["asof"]:
                unread += 1
                continue
            bars = [(T0 + k * DAY, m.open[k, j], m.high[k, j], m.low[k, j], m.close[k, j])
                    for k in range(max(m.first[j], d - 398), d + 1)]
            mine = book.state_of(s, bars, m.open[d + 1, j] if d + 1 < m.days else None, book.SCALE_R)[0]
            total += 1
            if st.get("left"):
                stop, up = mine.get("stop_now", mine.get("stop")), mine["state"] == "long"
                shut = d + 1 >= m.days or (m.low[d + 1, j] <= stop if up else m.high[d + 1, j] >= stop)
                equal += st["left"][0] == mine["state"] and (mine.get("exit_due") if st["left"][1] == "exit" else shut)
                continue
            equal += all(near(st.get(k), mine.get(k)) for k in ("state", "entry_date", "entry", "stop", "stop_now",
                                                                 "target", "exit_level", "atr20"))
    return equal, total, unread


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
    equal, states, unread = same_states(m, presses())
    tested, ledger = {("%sUSDT" % m.name[j].split("~")[0], t["t_entry"]): (t, r) for j, t, r, c in mine if c}, 0
    folder = os.path.join(ROOT, "analyst", "score", "held")
    files = sorted(os.listdir(folder)) if os.path.isdir(folder) else []
    for name in files:
        with open(os.path.join(folder, name), encoding="utf-8") as fh:
            x = json.load(fh)
        t, r = tested.get((x["symbol"], x["t_entry"]), (None, None))
        ledger += t is not None and abs(t["entry"] / x["entry"] - 1) + abs(t["exit"] / x["exit"] - 1) < 1e-9
    with open(os.path.join(ROOT, "SYSTEM-MAP-CRYPTOCALCUL.md"), encoding="utf-8") as fh:
        row = int(re.search(r"\*\*(\d) of %d\*\*, counted in this row" % ANSWERS, fh.read())[1])
    print("THE EXAM before real money")
    for text, ok in (
            ("1 the record it never saw: lower end %+.3f R" % (low or 0), bool(low) and low > 0),
            ("2 the same rule outside crypto: 18 434 trades, lower end +0.084 R -- a closed archive, read 24.12.2026 "
             "(`markets`)", True),
            ("3 the server's book is the tested plan: %d of %d states printed since TZ-101, %d of %d closed trades%s"
             % (equal, states, ledger, len(files), "; %d the archive cannot tell yet" % unread if unread
                else ""), states and equal == states and ledger == len(files)),
            ("4 the held book at the last close %+.2f R, %d of %d closed: above %.0f %% of %d earlier windows of %d "
             "days, their 5th percentile %+.1f R" % (total, sum(c for _, c in now), len(now),
                                                     100 * (past < total).mean(), len(past), days, bar), total > bar),
            ("5 complete answers in a row, each audited with no false figure: %d of %d by map section 10" % (row, ANSWERS),
             row >= ANSWERS)):
        unread = text[0] == "5" or text[0] == "3" and not states
        print("  %s  %s" % ("PASS" if ok else "OPEN" if unread else "FAIL", text))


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
    top = m.universe()[0]
    fresh = [m.name[j] for j in np.nonzero(top.any(0))[0] if when(top[:, j].argmax()) > SEEN[1]]
    if fresh:
        print("  new among the 30 largest since %s: %s -- what is no coin goes into OTHER"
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
    rank = of_list(m)
    own = held(m, rows, lambda j, d: rank.get(j), ceilings)
    print("the owner's list of today, %d coins -- chosen in 2025-2026, so its past flatters it" % len(rank))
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


def of_list(m):
    """The owner's list: each asset that holds one of its tickers today, and its place in book.rank()'s order."""
    lists = [s[:-4] for s in writer.payload_symbols(ROOT)]
    live = {s.split("~")[0]: j for j, s in enumerate(m.name) if s.split("~")[0] in lists}
    order = book.rank([s + "USDT" for s in lists])
    return {j: order[s + "USDT"] for s, j in live.items()}


def limits(folder, to):
    """What stands between the rule and the owner on his list: the signals each limit keeps back or marks, in R after
    costs and funding to the rule's own exit or the last close, beside every signal's. A limit whose signals did not
    lose has no proof, and hides nothing (CANON, the golden rule)."""
    import press
    m = Market(*read(folder, to), to)
    rows, rank, end = replays(m), of_list(m), to + timedelta(1)
    ceilings, go = paper.ceilings(paper.owner_book(ROOT)), date.fromisoformat(score.GO_LIVE)
    paid, last = np.vstack([np.zeros(m.shape[1]), np.cumsum(np.nan_to_num(m.funding), axis=0)]), m.days - 1
    own = [(j, dict(t, t_exit=t.get("t_exit", T0 + m.days * DAY)), marked(m, (j, t, r, shut), paid, last)[0], True)
           for j, t, r, shut in rows if j in rank]
    with open(os.path.join(ROOT, "analyst", "owner.json"), encoding="utf-8") as fh:
        card = json.load(fh)["card"]
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as fh:
        page = fh.read()
    _, lev = press.production(page, [["cardLev", float(abs(t["entry"] - t["stop"]) / t["entry"]),
                                      float(press.vol_hour(t["atr"], t["entry"])), card["lev_max"]] for _, t, _, _ in own])
    key = lambda row: (row[0], row[1]["t_entry"])
    took = {key(x) for x in held(m, rows, lambda j, d: rank.get(j), ceilings)}
    parts = (("every signal", own),
             ("Bitcoin's own", [x for x in own if x[0] == m.btc]),
             ("over %d a side, %d in all" % ceilings, [x for x in own if key(x) not in took]),
             ("under %dx at the stop" % card["lev_min"], [x for x, v in zip(own, lev) if v < card["lev_min"]]))
    print("the owner's list of today, %d coins, to %s" % (len(rank), to))
    for label, a in (("every year", BASE), ("2023 on", SEEN[0]), ("since %s" % go, go)):
        print(label)
        for name, x in parts:
            trades_line(name, x, a, end)
    now = {key(x) for x in held(m, rows, lambda j, d: rank.get(j) if when(d + 1) >= go else None, ceilings)}
    live = [x for x in own if when((x[1]["t_entry"] - T0) // DAY) >= go]
    inside = [x[2] for x in live if key(x) in now]
    print("the forward book since %s, from an empty one: %d signals %+.2f R; %d held %+.2f R; %d over the ceilings %+.2f R"
          % (go, len(live), sum(x[2] for x in live), len(inside), sum(inside), len(live) - len(inside),
             sum(x[2] for x in live) - sum(inside)))


def ranked(m, rows):
    """Every entry of the rule on a coin of the hundred largest at its open, scored by vps/order.py from the days before it:
    (day, asset, side, R to its exit or the last close, score, trade)."""
    member, paid = m.universe(placing.HUNDRED)[0], np.vstack([np.zeros(m.shape[1]), np.cumsum(np.nan_to_num(m.funding), axis=0)])
    out = []
    for j, t, r, shut in rows:
        a = (t["t_entry"] - T0) // DAY
        if a >= m.days or not member[a, j]:
            continue
        x, side = marked(m, (j, t, r, shut), paid, m.days - 1)[0], t["side"]
        days = [(0,) * 7 + (m.turnover[d, j], 0, 0, m.taker[d, j]) for d in range(max(m.first[j], a - placing.MONEY_N - 1), a)]
        prints = [(T0 + (d + 1) * DAY, m.funding[d, j]) for d in range(max(m.first[j], a - placing.CROWD_D - 1), a)]
        s = placing.score(side, abs(t["entry"] - t["stop"]) / t["entry"], placing.money_of(days, side),
                          placing.crowd_of(prints, side, t["t_entry"]))
        if not np.isnan(x):
            out.append((a, j, side, x, s, t))
    return out


def against(label, part, span=5):
    """Two entries of one side within `span` days, the better-placed less the other in R, each group weighing by its entries, months
    resampled; then the thirds the score is cut into."""
    groups = collections.defaultdict(list)
    for x in part:
        groups[x[2], x[0] // span].append(x)
    month = collections.defaultdict(lambda: np.zeros(2))
    for (_, g), x in groups.items():
        if len(x) > 1:
            s, r = np.array([y[4] for y in x]), np.array([y[3] for y in x])
            i, k = np.triu_indices(len(x), 1)
            month[when(g * span).strftime("%Y%m")] += (np.sign(s[i] - s[k]) * (r[i] - r[k])).mean() * len(x), len(x)
    if len(month) < 5:
        print("  %-28s %d entries" % (label, len(part)))
        return
    a, rng = np.array(list(month.values())), np.random.default_rng(1)
    q = a[rng.integers(0, len(a), (DRAWS, len(a)))].sum(1)
    q = q[:, 0] / q[:, 1]
    print("  %-28s %4d entries, the better-placed earns %+.3f R more [%+.3f; %+.3f] p %.4f" % (
        label, len(part), a[:, 0].sum() / a[:, 1].sum(), *np.percentile(q, (2.5, 97.5)), (q <= 0).mean()))
    for name in ("high", "middle", "low"):
        trades_line("  " + name, [(j, dict(t, t_exit=t.get("t_exit", T0 + (d + 1) * DAY)), x, True)
                                  for d, j, _, x, s, t in part if placing.grade(s) == name], BASE, date(2100, 1, 1))


def message(m, got, folder):
    """The entries the morning message told (analyst/score/placed) against the archive's: each scored the same, and none of the hundred's
    left out since the first of them."""
    rows = [json.load(open(os.path.join(folder, n), encoding="utf-8")) for n in sorted(os.listdir(folder))] if os.path.isdir(folder) else []
    if not rows:
        print("no entry told has reached the repository")
        return
    have = {(m.name[j].split("~")[0] + "USDT", t["t_entry"]): (side, t["stop"], s) for _, j, side, _, s, t in got}
    keys, first = {(p["symbol"], p["t_entry"]) for p in rows}, min(p["t_entry"] for p in rows)
    off = ["%s %s %.2f" % (p["symbol"], when((p["t_entry"] - T0) // DAY), p["score"]) for p in rows if (p["symbol"], p["t_entry"]) in have
           and not (lambda h: h[0] == p["side"] and abs(h[1] / p["stop"] - 1) < 1e-6 and abs(h[2] - p["score"]) < 0.01)(
               have[p["symbol"], p["t_entry"]])]
    beyond, last = [k for k in keys if k not in have and (k[1] - T0) // DAY < m.days], T0 + m.days * DAY
    lost = ["%s %s" % (s, when((t - T0) // DAY)) for s, t in sorted(have) if first <= t < last and (s, t) not in keys]
    print("the morning message since %s: %d entries told, %d beyond the archive's hundred; not as the archive scores them: %s; of the "
          "hundred's and never told: %s" % (when((first - T0) // DAY), len(rows), len(beyond), ", ".join(off) or "none", ", ".join(lost) or "none"))


def order(folder, to):
    """The order of the entries as it is shipped, on the reference it was drawn from, on the window it was read on once, and on every
    month since, which nothing has seen; then the message's own record of it."""
    if placing is None:
        sys.exit("order: this tree holds no vps/order.py")
    m = Market(*read(folder, to), to)
    got, mine = ranked(m, replays(m)), of_list(m)
    print("the %d largest perpetuals of each day to %s; of the two the better-placed by vps/order.py" % (placing.HUNDRED, to))
    for label, a, b in (("the reference, to 2023", *DISCOVERY), ("read once, 2024-2026", DISCOVERY[1], date(2027, 1, 1)),
                        ("unseen, 2027 on", date(2027, 1, 1), to + timedelta(1))):
        part = [x for x in got if at(a) <= x[0] < at(b)]
        print(label)
        against("every entry", part)
        against("the owner's list", [x for x in part if x[1] in mine])
        against("outside the list", [x for x in part if x[1] not in mine])
        for side, word in ((1, "longs"), (-1, "shorts")):
            against("outside the list, " + word, [x for x in part if x[1] not in mine and x[2] == side])
    message(m, got, os.path.join(ROOT, "analyst", "score", "placed"))


# ---------------------------------------------------------------- the whole program on past minutes

WEEKS, OUTSIDE = 8, 16                     # the replay's window; the coins outside the list it serves
HOUR, MIN, FOUR = 3_600_000, 60_000, 14_400_000
WORLD = {"BZUSDT": "Нефть Brent", "XAUUSDT": "Золото", "QQQUSDT": "Nasdaq (QQQ)", "SPYUSDT": "S&P 500(SPY)"}
FUNDS = ("us-btc-spot", "us-eth-spot", "us-sol-spot")
# The weekdays the New York exchanges are shut, as they publish them (nyse.com, hours and calendars, 25.12.2026).
SHUT = {"%d-%s" % (y, d) for y, line in (
    (2026, "01-01 01-19 02-16 04-03 05-25 06-19 07-03 09-07 11-26 12-25"),
    (2027, "01-01 01-18 02-15 03-26 05-31 06-18 07-05 09-06 11-25 12-24"),
    (2028, "01-17 02-21 04-14 05-29 06-19 07-04 09-04 11-23 12-25")) for d in line.split()}
BTC = "BTCUSDT"


def stamp(day):
    return T0 + at(day) * DAY


def moment(t):
    return datetime.fromtimestamp(t / 1000, timezone.utc)


def middle(x):
    x = sorted(x)
    return (x[len(x) // 2] + x[(len(x) - 1) // 2]) / 2


def quarter(x, k):
    return sorted(x)[max(1, math.ceil(k * len(x))) - 1]


class Past:
    """The exchange's archive around the replay's minutes, every table keyed by milliseconds: a day, an hour or a
    minute is (open, high, low, close, volume, turnover, taker volume, the takers' turnover), a reading (open interest in coins, the large
    accounts' ratio, the crowd's). Funding whose month is not out yet is a made series, the same for the program and
    for the check, as Bybit's open interest and the ETF flows are."""

    def __init__(self, folder, to):
        um, own = os.path.join(folder, "um"), os.path.join(folder, "past")
        os.makedirs(own, exist_ok=True)
        files = collections.defaultdict(list)
        for name in os.listdir(um):
            files[name.split("-")[0]].append(os.path.join(um, name))
        self.list, self.end = writer.payload_symbols(ROOT), stamp(to) + DAY
        self.start, size = self.end - WEEKS * 7 * DAY, {}
        for s, names in files.items():
            for name in names:
                if s not in self.list and name.endswith(("-1d-%s.zip" % to, "-1d-%s.zip" % str(to)[:7])):
                    size[s] = self.rows(name).get(stamp(to), (0,) * 6)[5]
        self.out = sorted(size, key=lambda s: -size[s])[:OUTSIDE]
        coins, keys = self.list + self.out, []
        for kind, names, back in (("1h", coins + list(WORLD), 31), ("1h", [BTC], 91), ("1m", [BTC, *WORLD], 15),
                                  ("metrics", coins, 31)):
            for s in names:
                for t in range(self.start - back * DAY, self.end, DAY):
                    d = moment(t).date()
                    keys.append("data/futures/um/daily/metrics/%s/%s-metrics-%s.zip" % (s, s, d) if kind == "metrics"
                                else "data/futures/um/daily/klines/%s/%s/%s-%s-%s.zip" % (s, kind, s, kind, d))
        web, keys = session(), sorted(set(keys))
        with concurrent.futures.ThreadPoolExecutor(48) as pool:
            absent = [x for x in pool.map(lambda k: keep(web, k, os.path.join(own, os.path.basename(k))), keys) if x]
        print("%d coins; %d files of hours, minutes and positions, %d absent" % (len(coins), len(keys), len(absent)))
        late = {}                    # a day of the last week a coin has no file of, though it has the day before's
        for x in (os.path.basename(x) for x in absent):
            d = date.fromisoformat(x[-14:-4])
            if d > to - timedelta(7) and os.path.exists(os.path.join(own, x.replace(str(d), str(d - timedelta(1))))):
                late.setdefault(d, set()).add(x.split("-")[0])
        if late:
            self.end = stamp(min(late))
            print("%s is not whole in the archive yet (%s): read to the day before"
                  % (min(late), " ".join(sorted(late[min(late)]))))
        table = lambda: collections.defaultdict(dict)
        self.day, self.hour, self.minute, self.read, self.paid = table(), table(), table(), table(), table()
        for s in coins:
            for name in files[s]:
                if "-1d-" in name:
                    self.day[s].update(self.rows(name))
                else:
                    self.paid[s].update({t // MIN * MIN: x[1] for t, x in self.rows(name, (1, 2)).items()})
            last, k = max(self.paid[s], default=self.start - 40 * DAY), 0
            while last + 8 * HOUR < self.end:
                last, k = last + 8 * HOUR, k + 1
                self.paid[s][last] = round(0.0001 * (1 + math.sin(0.7 * k + len(s) + ord(s[0]))), 8)
        for key in keys:
            path, (s, kind) = os.path.join(own, os.path.basename(key)), os.path.basename(key).split("-")[:2]
            if os.path.exists(path):
                if kind == "metrics":
                    self.read[s].update(self.readings(path))
                else:
                    (self.hour if kind == "1h" else self.minute)[s].update(self.rows(path))

    @staticmethod
    def lines(path):
        with zipfile.ZipFile(path) as z:
            return [x.split(",") for x in z.read(z.namelist()[0]).decode().splitlines() if x[:1].isdigit()]

    def rows(self, path, fields=(1, 2, 3, 4, 5, 7, 9, 10)):
        return {int(x[0]): tuple(float(x[i]) for i in fields) for x in self.lines(path)}

    def readings(self, path):
        out = {}
        for x in self.lines(path):
            if x[0][14:16] == "00" and x[2] and x[5] and x[6]:
                t = datetime.fromisoformat(x[0]).replace(tzinfo=timezone.utc)
                out[int(t.timestamp()) * 1000] = float(x[2]), float(x[5]), float(x[6])
        return out

    def bar(self, s, a, b):
        """(open, high, low, close) of s over [a, b): its whole hours, and where it has them the minutes after."""
        if b - a == DAY and a in self.day[s]:
            return self.day[s][a][:4]
        hours, cut = self.hour[s], b // HOUR * HOUR if b - a >= HOUR else a
        x = [hours[t] for t in range(a, cut, HOUR) if t in hours]
        if s in self.minute:
            x += [self.minute[s][t] for t in range(max(a, cut), b // MIN * MIN, MIN) if t in self.minute[s]]
        return (x[0][0], max(v[1] for v in x), min(v[2] for v in x), x[-1][3]) if x else None

    def turned(self, s, a, b, k=5):
        """The turnover of s over [a, b), in USDT, by its day or its whole hours; with k 7 the market buyers' part of it."""
        if b - a == DAY and a in self.day[s]:
            return self.day[s][a][k]
        return sum(self.hour[s][x][k] for x in range(a, b, HOUR) if x in self.hour[s])

    def price(self, s, t):
        """The price of the minute t stands in; of a coin with no minutes, its last whole hour's close."""
        return self.minute[s][t // MIN * MIN][0] if s in self.minute else self.hour[s][t // HOUR * HOUR - HOUR][3]

    def last(self, s, t):
        """(open, high, low, price, turnover) of the 24 hours before t, or None."""
        step, table = (MIN, self.minute[s]) if s in self.minute else (HOUR, self.hour[s])
        end, hour = t // step * step, t // HOUR * HOUR
        x = [table[k] for k in range(end - DAY, end, step) if k in table]
        if not x:
            return None
        p, turn = self.price(s, t), sum(self.hour[s][k][5] for k in range(hour - DAY, hour, HOUR) if k in self.hour[s])
        return x[0][0], max(p, *(v[1] for v in x)), min(p, *(v[2] for v in x)), p, turn

    def days(self, s, t):
        """The 399 closed days before t and the day that runs, as press.py's own reader returns them."""
        d0 = t // DAY * DAY
        return ([(d, *self.day[s][d][:4]) for d in sorted(self.day[s]) if d < d0][-399:],
                (d0, *self.bar(s, d0, t)[:3], self.price(s, t)))


class Served:
    """What Binance, Bybit and CoinGecko answered at t, from the archive; every other host refuses."""

    def __init__(self, past, t):
        self.past, self.t = past, t

    def __call__(self, url, body=None):
        out = self.answer(urllib.parse.urlsplit(url)) if body is None else None
        return (451, b"") if out is None else (200, json.dumps(out).encode())

    def answer(self, u):
        past, t, q = self.past, self.t, dict(urllib.parse.parse_qsl(u.query))
        s, n, path = q.get("symbol"), int(q.get("limit", 0)), u.path.rsplit("/", 1)[-1]
        if u.netloc == "api.coingecko.com":
            names = [press.underlying(x).lower() for x in past.out]
            return [{"symbol": x} for x in names + ["%d" % k for k in range(press.CG_ROWS - len(names))]]
        if path == "klines":
            step = {"1m": MIN, "1h": HOUR, "4h": FOUR, "1d": DAY}[q["interval"]]
            first = -(-int(q["startTime"]) // step) if "startTime" in q else t // step - n + 1
            opens = range(first * step, min((first + n) * step, t), step)
            bars = ((a, past.bar(s, a, min(a + step, t))) for a in opens)
            return [[a, *map(repr, b), "0", a + step - 1, repr(past.turned(s, a, min(a + step, t))), 1, "0",
                     repr(past.turned(s, a, min(a + step, t), 7)), "0"] for a, b in bars if b]
        if path == "fundingRate":
            return [{"fundingTime": k, "fundingRate": repr(v)} for k, v in sorted(past.paid[s].items())
                    if int(q["startTime"]) <= k <= min(t, int(q.get("endTime", t)))]
        if path == "exchangeInfo":
            return {"symbols": [dict(symbol=x, quoteAsset="USDT", status="TRADING", contractType="PERPETUAL", underlyingType="COIN")
                                for x in past.list + past.out] + [dict(symbol=x, quoteAsset="USDT", status="TRADING",
                                                                       contractType="TRADIFI_PERPETUAL", underlyingType="EQUITY") for x in WORLD]}
        if path == "24hr":
            return [dict(symbol=x, quoteVolume=repr(past.last(x, t)[4])) for x in past.list + past.out + list(WORLD) if past.last(x, t)]
        read, now = past.read[s], t // HOUR * HOUR
        if u.netloc == "api.bybit.com":
            coins = lambda k: bybit(read[k][0], k)
            if path == "tickers":
                return {"result": {"list": [{"openInterestValue": repr(coins(now) * past.price(s, t)),
                                             "fundingRate": "0.00005"}]}}
            return {"result": {"list": [{"timestamp": str(now - k * HOUR), "openInterest": repr(coins(now - k * HOUR))}
                                        for k in range(n)]}}
        if path == "openInterest":
            return {"openInterest": repr(read[now][0])}
        if "/futures/data/" not in u.path:
            return None
        step = {"1h": HOUR, "4h": FOUR}[q["period"]]
        stamps = [k for k in range((t // step - n + 1) * step, t + 1, step) if k in read]
        if path == "takerlongshortRatio":
            flow = lambda k: [sum(x) for x in zip(*((v[4], v[6]) for v in (past.hour[s].get(a) for a in range(
                k - step, k, HOUR)) if v))] or [2, 1]
            return [{"timestamp": k, "buyVol": repr(b), "sellVol": repr(a - b)} for k in stamps for a, b in [flow(k)]]
        i, field = {"openInterestHist": (0, "sumOpenInterest"), "topLongShortPositionRatio": (1, "longShortRatio"),
                    "globalLongShortAccountRatio": (2, "longShortRatio")}[path]
        return [{"timestamp": k, field: repr(read[k][i])} for k in stamps]


def bybit(coins, t):
    """The made open interest of the second venue: a part of the first one's that breathes over the hours."""
    return coins * (0.6 + 0.02 * math.sin(t / HOUR / 5))


def pressed(past, t, tree):
    """vps/press.py run whole at the minute t: its record, brief and priced cards, and what it was given."""
    rnd, now, h = random.Random(t), moment(t), t // HOUR * HOUR
    for path in ("analyst/log", "analyst/press"):
        os.makedirs(os.path.join(tree, path), exist_ok=True)
    for path in ("index.html", "analyst/owner.json", "ANALYST-INSTRUCTIONS.md"):
        shutil.copyfile(os.path.join(ROOT, path), os.path.join(tree, path))
    gate = os.path.join(tree, "analyst", "live-gate.sh")
    with open(gate, "w") as fh:
        fh.write("#!/bin/sh\nexit 0\n")
    os.chmod(gate, 0o755)
    c, x = [], []
    for s in past.list + past.out + list(WORLD):
        if not past.last(s, t):
            continue
        o, high, low, p, turn = past.last(s, t)
        if s in past.list:
            rate = [v for k, v in sorted(past.paid[s].items()) if k <= t]
            c.append(dict(s=s, p=repr(p), chg="%.3f" % ((p / o - 1) * 100), h=repr(high), l=repr(low), qv=repr(turn),
                          fr="%.8f" % rate[-1], oi=repr(past.read[s].get(h, (0,))[0]), mark=repr(p)))
        else:
            x.append(dict(symbol=s, lastPrice=repr(p), quoteVolume=repr(turn), openPrice=repr(o),
                          priceChangePercent="%.3f" % ((p / o - 1) * 100)))
    with open(os.path.join(tree, "analyst", "live.json"), "w") as fh:
        json.dump(dict(v=1, src="replay", ts=press.iso_z(now), n=len(c), c=c, x=x), fh)
    days = [(now - timedelta(days=k, hours=6)).date() for k in range(1, 13)]    # a session's flows are out by 06:00Z
    days = [str(d) for d in days if d.weekday() < 5 and str(d) not in SHUT][:5]
    etf = {k: [dict(date=d, net=rnd.uniform(-4e8, 4e8) / (1 if k == FUNDS[0] else 9)) for d in days] for k in FUNDS}
    with open(os.path.join(tree, "etf.json"), "w") as fh:
        json.dump(dict(k="etf", ts=press.iso_z(now - timedelta(minutes=20)), provider="made", host="made", refused=[],
                       types={k: dict(date=days[0], days=v) for k, v in etf.items()}), fh)
    # The hundred of this small exchange are all its coins that have stood for a month of two.
    press.order.HUNDRED = press.order.FIRST = sum(1 for s in past.list + past.out if past.last(s, t) and len(past.days(s, t)[0]) >= 60)
    rec = press.press(tree, now, net=press.Net(get=Served(past, t)), day_of=lambda s, ms: past.days(s, t),
                      score_paths=("/-", "/-"), etf_path=os.path.join(tree, "etf.json"), deriv_path="/-")
    owner = press.read_owner(tree)
    # What a trader may add: two STRONG at most among the trades that bear it, an outside trigger, a warning of his own.
    live = [d for d in rec["cards"] if not d["refusal"]]
    spec = dict(strong=[(d["sym"], d["side"]) for d in rnd.sample(live, len(live)) if not press.faults(rec, dict(
        strong=[(d["sym"], d["side"])], forward=[], warns={}), owner)][:rnd.randint(0, 2)], forward=[], warns={})
    spec["forward"] = [(d["sym"], d["side"]) for d in live if d["kind"] == "wait" and not d["list"] and rnd.random() < 0.5]
    spec["warns"] = {(d["sym"], d["side"]): ["событие 01.02"] for d in live if rnd.random() < 0.1 and (d["sym"], d["side"]) not in spec["strong"]}
    with open(os.path.join(tree, "index.html"), encoding="utf-8") as fh:
        lines, problems, sized = press.final(rec, spec, None, owner, fh.read())
    return dict(t=t, rec=rec, brief=press.brief(rec), final="\n".join(lines), problems=problems, sized=sized, spec=spec,
                owner=owner, etf=etf, c={r["s"]: r for r in c}, x={r["symbol"]: r for r in x})


def number(text):
    return float(re.sub("[^0-9.-]", "", text.replace("\u2212", "-")))


def walk(bars, today):
    """The rule by the methodology's words, sharing no line with book.py: what is open at the minute, and what today's
    open and today's bar have done. {} where nothing is held."""
    days = bars + [today]
    true = [0] + [max(b[2], a[4]) - min(b[3], a[4]) for a, b in zip(bars, bars[1:])]
    pos, act = {}, None
    for i in range(56, len(days)):
        o, high, low = days[i][1:4]
        shut, act = days[i - 1][4], None
        month, wide = days[i - 21:i - 1], days[i - 56:i - 1]
        if pos and (shut < min(b[3] for b in month) if pos["side"] > 0 else shut > max(b[2] for b in month)):
            pos, act = {}, "exit"
        elif not pos:
            side = 1 if shut > max(b[2] for b in wide) else -1 if shut < min(b[3] for b in wide) else 0
            if side:
                risk = sum(true[i - 20:i]) / 10
                pos, act = dict(side=side, stop=o - side * risk, goal=o + 2 * side * risk, entry=o, half=False), "entry"
        if pos:
            stop = pos["entry"] if pos["half"] else pos["stop"]
            if low <= stop if pos["side"] > 0 else high >= stop:
                pos, act = {}, "entry, stop" if act else "stop"
            elif high >= pos["goal"] if pos["side"] > 0 else low <= pos["goal"]:
                pos["half"] = True
    return pos, act


def figures(past, x):
    """Every figure of one press against the archive, by the methodology's words: (its name, printed, true, equal)."""
    out, t, rec, text = [], x["t"], x["rec"], x["brief"]
    say = lambda name, got, want, near=0.0: out.append((name, got, want, got == want if not near else (
        got is not None and want is not None and abs(got - want) <= near)))
    find = lambda pattern: (lambda m: m.groups() if m else (None,) * 9)(re.search(pattern, text, re.M))
    value = lambda g: None if g is None or g in ("unread", "\u2014") else number(g)
    h, p, hours = t // HOUR * HOUR, float(x["c"][BTC]["p"]), past.hour[BTC]
    since = lambda s, days: (past.price(s, t) / past.minute[s][t // MIN * MIN - days * DAY][0] - 1) * 100
    band = lambda v, b: "red" if v < -b else "green" if v > b else "white"
    days = {s: past.days(s, t) for s in past.list}
    seen = {s: walk(*v) for s, v in days.items() if len(v[0]) > 55}
    held = {s: v[0]["side"] for s, v in seen.items() if v[0]}
    short, long = (sum(1 for v in held.values() if v == k) for k in (-1, 1))
    prices = {s: float(r["p"]) for s, r in x["c"].items()}
    # the head, BTC, the list and the world
    local = moment(t) + timedelta(hours=4)
    say("the head", local.strftime("%d.%m · %H:%M") in text and (moment(t) - timedelta(1)).strftime(
        "по закрытию %d.%m") in text, True)
    say("BTC's day", value(find(r"^BTC .*· \*\*(\S+)%\*\* за сутки")[0]), since(BTC, 1), 0.051)
    say("BTC's week", value(find(r"BTC за неделю: (\S+)")[0]), since(BTC, 7), 0.051)
    say("BTC's two weeks", value(find(r"BTC за 2 недели: (\S+)")[0]), since(BTC, 14), 0.051)
    alts = middle([float(r["chg"]) for s, r in x["c"].items() if s != BTC])
    say("the list's day", value(find(r"Альткоины списка: \*\*(\S+)%")[0]), alts, 0.051)
    for s, name in WORLD.items():
        row = next(line for line in text.split("\n") if line.startswith(name))[len(name):].split(" ")
        row = [v for v in row if v]
        say("the world's day", value(row[-2]), since(s, 1), 0.051)
        say("the world's week", value(row[-1]), since(s, 7), 0.051)
    # BTC's hours: the regime, the corridor, the map
    c = [hours[k][3] for k in range(h - 90 * DAY - HOUR, h, HOUR)]
    vol = float(np.std([b / a - 1 for a, b in zip(c, c[1:])]))
    z, eff = since(BTC, 7) / 100 / (vol * 168 ** 0.5), since(BTC, 14) / 100 / (vol * 336 ** 0.5)
    want = ("перегрев" if z >= 2 else "стресс — резкое движение" if z <= -2 or vol >= 0.02
            else "рост" if eff >= 0.6 else "падение" if eff <= -0.6 else "боковик")
    say("the regime", find(r"^## MARKET .* · regime (.*)")[0], want)
    a, b = find(r"Коридор \$([\d\xa0]+) – \$([\d\xa0]+)")[:2]              # no line of the brief since TZ-105
    for name, got, k in (("the corridor", a, -1), ("the corridor", b, 1)) if a else ():
        say(name, value(got), p * math.exp(k * vol * 48 ** 0.5), p * 2e-5 + 0.51)
    out += the_map(past, x, vol, p)
    # the ordinary moves, BTC's and each coin's two days
    shut = [b[4] for b in days[BTC][0][-32:]]
    one, two = ([abs(b / a - 1) * 100 for a, b in zip(shut[2 - k:], shut[2:])] for k in (1, 2))
    got = find(r"ожидаемый ход ±(\S+)% \(ordinary (\S+)% · two-day median (\S+)% · q75 (\S+)%\)")[:4]
    for name, g, w, near in zip(("the expected move", "BTC's ordinary day", "BTC's two days", "its upper quarter"), got,
                                (middle(two), middle(one), middle(two), quarter(two, 0.75)), (0.051, *(0.0051,) * 3)):
        say(name, value(g), w, near)
    far = {}                                                                  # the movers
    for s in rec["states"]:
        line, got = [b[4] for b in past.days(s, t)[0]][-33:], rec.get("scale", {}).get(s, {})
        own = [abs(b / a - 1) * 100 for a, b in zip(line[-32:], line[-30:])] if len(line) == 33 else []
        chg = float((x["c"][s]["chg"] if s in x["c"] else x["x"][s]["priceChangePercent"]))
        if own and s != BTC and abs(chg) > quarter(own, 0.75):
            far[s] = chg
        say("a coin's two days", got.get("two_med"), middle(own) if own else None, 1e-6 if own else 0)
        say("its upper quarter", got.get("two_q75"), quarter(own, 0.75) if own else None, 1e-6 if own else 0)
    entered = {d["sym"] for d in rec["cards"] if d["kind"] == "now" and not d["refusal"]}         # TZ-113: of the coins off the list
    say("the coins that outran their two days", rec["moved"], [[s, v] for s, v in sorted(far.items(), key=lambda m: -abs(m[1]))
                                                               if s in days or s in entered])
    money = the_money(past, x, p, since(BTC, 1), say, find, value)
    whom = the_positions(past, x, find, say)
    # the ETF table, every cell, and no session said to be missing
    f = x["etf"]
    say("the ETF record", find(r"^## ETF record (stands)")[0], "stands")
    say("the ETF sessions missed", find(r"^## ETF .* sessions not caught: (\S+)")[0], None)
    table = {line[:8]: [v for v in line[8:].split(" ") if v] for line in text.split("\n") if re.match(
        r"(пн|вт|ср|чт|пт|сб|вс) \d\d\.\d\d|За 3 дня", line)}
    for i in range(3):
        d = date.fromisoformat(f[FUNDS[0]][i]["date"])
        row = table.get("%s %s" % ("пн вт ср чт пт".split()[d.weekday()], d.strftime("%d.%m")), [])
        for k, got in zip(FUNDS, row + [None] * 3):
            say("the ETF table", value(got), f[k][i]["net"] / 1e6, 0.051)
    for k, got in zip(FUNDS, table.get("За 3 дня", []) + [None] * 3):
        say("the ETF table", value(got), sum(v["net"] for v in f[k][:3]) / 1e6, 0.16)
    flows = [v["net"] for v in f[FUNDS[0]][:3]]
    if "run" in rec["etf"]:                                                   # TZ-105
        say("the run of ETF sessions", find(r"^. BTC: \*\*\S+\*\* за \S+ \S+ — (.*)$")[0], the_run([v["net"] for v in f[FUNDS[0]]]))
    # the book: what is held, what is due, what waits, and the money of every card
    a, n, b = find(r"Тренд-система: (\d+) из (\d+) в шорте · (\d+) в лонге")[:3]
    say("the trend system", (value(a), value(b), value(n)), (short, long, len(seen)))
    every = dict(seen, **{s: walk(*past.days(s, t)) for s in rec["states"] if s not in days})
    due = {(s, v[0]["side"]) for s, v in every.items() if v[1] == "entry"}
    now = {(d["sym"], d["side"]): d["refusal"] for d in rec["cards"] if d["kind"] == "now"}
    say("the entries due", (due <= set(now), {k for k in set(now) - due if not now[k]}), (True, set()))
    reach, wait, off, far = 7 ** 0.5 / (8 / math.pi) ** 0.5, set(), {1: [], -1: []}, {}
    for s, (pos, act) in every.items():
        if not pos and act != "entry, stop":
            bars, p = past.days(s, t)[0], past.price(s, t)
            for side, level in ((1, max(b[2] for b in bars[-55:])), (-1, min(b[3] for b in bars[-55:]))):
                gone = side * (level - p) / ranged(bars)                      # its distance, below nought once passed
                if s in days:
                    far.setdefault(s, []).append((gone, s, side, (level / p - 1) * 100))
                elif gone <= reach:
                    off[side].append((gone, s, side, (level / p - 1) * 100))
                if s in days and gone <= reach:
                    wait.add((s, side))
    wait |= {v[1:3] for v in sorted(v for v in off[-1] if not wild(past, *v[1:3], t))[:3]}      # a long off the list has no card
    say("the coins that wait", {(d["sym"], d["side"]) for d in rec["cards"] if d["kind"] == "wait"}, wait)
    far = [min(v) for v in far.values() if min(v)[0] > reach] + off[-1]       # a long off the list is a low entry, and so is a wild one
    printed = re.search("Ещё ждут, по близости к сигналу:\\*\\* (.*)", x["final"])
    printed = [] if not printed else [(v.split(" ")[0] + "USDT", 1 if v.split(" ")[1] == "лонг" else -1, "вне списка" in v, "за уровнем" in v, "у самого" in v)
                                      for v in printed[1].split(" · ")]
    card = {(d["sym"], d["side"]) for _, d in sum(map(list, press.dealt(rec, x["spec"]["strong"], x["spec"]["forward"])), [])}
    low = {(s, side) for g, s, side, n in far if s not in days and wild(past, s, side, t)}
    say("the coins that wait behind them", printed, [(s, side, s not in days, g <= 0 and "%.1f" % abs(n) != "0.0", "%.1f" % abs(n) == "0.0") for g, s, side, n in sorted(
        far, key=lambda v: (v[2] * v[3], v[1])) if (s, side) not in card | low])
    the_cards(past, x, say)
    got = re.search(r"book holds long (\d+) · short (\d+)", x["final"])
    old = [v for s, v in held.items() if seen[s][1] != "entry"]
    say("the book's head", (int(got[1]), int(got[2])), (old.count(1), old.count(-1)))
    # the ten signs, their count and the word; the exchange gives the day's change to three decimals, and the press reads it so
    o = middle(one)
    ind = [band(since(BTC, 14), o * 14 ** 0.5), band(since(BTC, 7), o * 7 ** 0.5), band(round(since(BTC, 1), 3), o),
           "red" if 3 * short >= 2 * len(seen) else "green" if 3 * long >= 2 * len(seen) else "white",
           "red" if max(flows) < 0 else "green" if min(flows) > 0 else "white", *money, *whom,
           band(since("QQQUSDT", 7), 1)]
    for k, (got, want) in enumerate(zip(rec["market"]["ind"], ind), 1):
        say("sign %d" % k, got, want)
    red, green = ind.count("red"), ind.count("green")
    word = "bear" if red >= 5 and red - green >= 3 else "bull" if green >= 5 and green - red >= 3 else "flat"
    say("the market's word", rec["market"]["word"], word)
    say("its count", rec["market"]["confidence"], "перевеса нет" if word == "flat" else "%d/10" % max(red, green))
    say("its gauge", rec["market"]["gauge"], "🔴" * red + "⚪" * (10 - red - green) + "🟢" * green)
    return out


def the_run(flows):
    """Which of its sign the newest of these sessions is and what it ended, in the answer's words, no session lacking; a flow that
    prints as 0.0 is a day of neither."""
    words = {"+": "притока", "-": "оттока", "0": "без притока и оттока"}
    sign = "".join("0" if abs(v) < 5e4 else "+" if v > 0 else "-" for v in flows)
    head = sign[:len(sign) - len(sign.lstrip(sign[0]))]
    tail, word = sign[len(head):], words[sign[0]]
    if len(head) > 1:
        return "%s%d-й день %s подряд%s" % ("" if tail else "не меньше чем ", len(head), word, "" if sign[0] == "0" else ", %s %s" % (
            word[:-1], "растёт" if abs(flows[0]) > abs(flows[1]) else "слабеет"))
    if tail[:1] in ("", "0"):
        return "день " + word
    n = len(tail) - len(tail.lstrip(tail[0]))
    return "первый день %s после %s%s %s%s" % (word, "" if len(tail) > n else "не меньше чем ", "дня" if n == 1 else "%d дней" % n,
                                               words[tail[0]], "" if n == 1 else " подряд")


def ranged(bars):
    """ATR(20) of closed days."""
    return sum(max(b[2], a[4]) - min(b[3], a[4]) for a, b in zip(bars[-21:], bars[-20:])) / 20


def the_map(past, x, vol, p):
    """BTC's map: the levels of the day, the week and the month and the turning points, the zones they make, the two
    lines and the way beyond each."""
    out, t, text, hours = [], x["t"], x["brief"], past.hour[BTC]
    whole = lambda v: None if v is None else int(math.floor(v + 0.5))
    line = re.search(r"^zones: (.*)$", text, re.M)
    if not line:
        return [("the map's zones", None, "a map", False)]
    end, four = t // FOUR * FOUR, []
    for a in range(end - 180 * FOUR, end, FOUR):
        b = [hours[k] for k in range(a, a + FOUR, HOUR)]
        four.append((max(v[1] for v in b), min(v[2] for v in b)))
    high, low, eve = float(x["c"][BTC]["h"]), float(x["c"][BTC]["l"]), past.day[BTC][t // DAY * DAY - DAY]
    level = [("H-max", high), ("H-min", low), ("D-max", eve[1]), ("D-min", eve[2])]
    for name, part in (("W", four[-42:]), ("M", four)):
        level += [(name + "-max", max(high, *(b[0] for b in part))), (name + "-min", min(low, *(b[1] for b in part)))]
    named = {k: whole(v) for k, v in level}
    for i in range(2, 178):
        near = [four[k] for k in (i - 2, i - 1, i + 1, i + 2)]
        level += [("S-max", four[i][0])] * all(four[i][0] > b[0] for b in near)
        level += [("S-min", four[i][1])] * all(four[i][1] < b[1] for b in near)
    zones = []
    for name, v in sorted(level, key=lambda k: k[1]):
        if zones and v - zones[-1][0][1] <= 0.5 * vol * 24 ** 0.5 * p:
            zones[-1].append((name, v))
        else:
            zones.append([(name, v)])
    zones = [(z[0][1], z[-1][1], {k for k, _ in z}) for z in zones if len(z) > 1]
    here = [z for z in zones if z[0] <= p <= z[1]]
    under = sorted((z for z in zones if z[1] < p), key=lambda z: -z[1])[:2]
    over = sorted((z for z in zones if z[0] > p), key=lambda z: z[0])[:2]
    want = {name + str(k + 1): z for name, part in (("S", under), ("R", over)) for k, z in enumerate(part)}
    if here:
        want["В ЗОНЕ"] = here[0]
    want = {k: (whole(z[0]), whole(z[1]), z[2]) for k, z in want.items()}
    got = {}
    for k, b, a, names in re.findall(r"(R1|R2|S1|S2|В ЗОНЕ) ([\d\xa0]+)(?:–([\d\xa0]+))? \[([^]]*)\]", line[1]):
        got[k] = (int(number(a or b)), int(number(b)), set(names.split(",")))
    out.append(("the map's zones", got, want, got == want))
    far, edge = 0.25 * vol * 2 * p, vol * 48 ** 0.5
    fall = next((z[0] for z in here + under if p - z[0] >= far), p * math.exp(-edge))
    rise = next((z[1] for z in here + over if z[1] - p >= far), p * math.exp(edge))
    step = vol * 2 * p                                                        # one four-hour deviation: nearer than that is no way on
    up, down = [z[0] for z in zones if z[0] > rise and z[0] - rise >= step], [z[1] for z in zones if z[1] < fall and fall - z[1] >= step]
    want = [whole(v) for v in (fall, rise, min(up) if up else None, max(down) if down else None)]
    m = re.search(r"cancel: bull ([\d\xa0]+) .* · bear ([\d\xa0]+) .* · next resistance ([\d\xa0]+|—) · next support "
                  r"([\d\xa0]+|—)", text)
    got = [None if v == "—" else int(number(v)) for v in m.groups()]
    out.append(("the map's two lines and the way", got, want, all(
        a == b or None not in (a, b) and abs(a - b) <= 1 for a, b in zip(got, want))))
    line = re.search("^named: (.*)$", text, re.M)[1]
    got = {k: int(number(v)) for k, v in re.findall(r"([MWDH]-(?:max|min)) ([\d\xa0]+)", line)}
    out.append(("the map's named levels", got, named, got == named))
    return out


def the_money(past, x, p, day, say, find, value):
    """BTC's futures: the open interest, its day in coins, the takers, the funding, the class; signs 6 and 7."""
    t, read, hours = x["t"], past.read[BTC], past.hour[BTC]
    h = t // HOUR * HOUR
    both = lambda k: read[k][0] + bybit(read[k][0], k)
    change = (both(h) / both(h - DAY) - 1) * 100
    flow = [hours[k] for k in range(h - DAY, h, HOUR)]
    buy = sum(v[6] for v in flow) / sum(v[4] for v in flow) * 100
    rate = [v for k, v in sorted(past.paid[BTC].items()) if k <= t][-1]
    fund = (read[h][0] * rate + bybit(read[h][0], h) * 0.00005) / both(h) * 100
    say("the open interest", value(find(r"^Открытый интерес\s+\$(\S+) млрд")[0]), both(h) * p / 1e9, 0.051)
    say("its day in coins", value(find(r"в монетах\s+(\S+)%")[0]), change, 0.16)
    a, b = find(r"продавцы\s+(\d+)%/(\d+)%")[:2]
    say("the takers", value(a), buy, 0.51)
    say("the takers", value(b), 100 - buy, 0.51)
    say("the funding", value(find(r"средний 8ч\s*(\S+)%")[0]), fund, 6e-5)
    end = t // FOUR * FOUR
    four = [read[k][0] for k in range(end - 179 * FOUR, end + 1, FOUR) if k in read]
    calm = middle([abs(b / a - 1) * 100 for a, b in zip(four, four[6:])])
    want = ("без изменений" if abs(change) <= calm else ("новых шортов" if buy < 50 else "новых лонгов") if change > 0
            else "закрытия лонгов" if day <= 0 else "закрытия шортов")
    got = find(r"^(?:Рост OI за счёт|Падение OI|Позиции):\s+(\S.*)$")[0]
    say("the futures' class", got, got if abs(abs(change) - calm) < 0.16 or abs(buy - 50) < 0.05 else want)
    said = {"новых шортов": "Новые деньги идут в шорт", "новых лонгов": "Новые деньги идут в лонг", "закрытия лонгов": "Лонги выходят",
            "закрытия шортов": "Шорты выходят", "без изменений": "Открытых позиций почти столько же"}
    dot = {"новых шортов": "🔴", "новых лонгов": "🟢"}.get(got, "⚪")             # its indicator's circle since TZ-105
    old = {"закрытия лонгов": "🔴", "закрытия шортов": "🟢"}.get(got, dot)
    say("the futures' sentence", any("\n%s %s" % (k, said.get(got, "-")) in x["brief"] for k in (dot, old)), True)
    return ({"новых шортов": "red", "новых лонгов": "green"}.get(got, "white"),
            "red" if fund > 0.01 else "green" if fund < 0 else "white")


def the_positions(past, x, find, say):
    """Which side the large players build and the crowd is on, coin by coin; signs 8 and 9."""
    t, side = x["t"], {}
    end = t // FOUR * FOUR
    for s in past.list:
        r = [past.read[s][k] for k in range(end - 179 * FOUR, end + 1, FOUR) if k in past.read[s]]
        if len(r) < 84:
            continue
        q, large, crowd = ([math.log(b[i] / a[i]) for a, b in zip(r, r[42:])] for i in range(3))
        day, big = math.log(r[-1][1] / r[-7][1]), 0
        if q[-1] > 0 and r[-1][0] > r[-7][0]:
            if large[-1] >= quarter(large, 0.75) and large[-1] > 0 < day and crowd[-1] <= quarter(crowd, 0.5):
                big = 1
            elif large[-1] <= quarter(large, 0.25) and large[-1] < 0 > day and crowd[-1] >= quarter(crowd, 0.5):
                big = -1
        rate, many = [v for k, v in sorted(past.paid[s].items()) if t - 30 * DAY <= k <= t], [v[2] for v in r]
        side[s] = big, (1 if many[-1] >= quarter(many, 0.75) and rate[-1] >= quarter(rate, 0.75) else -1 if many[-1]
                        <= quarter(many, 0.25) and rate[-1] <= quarter(rate, 0.25) else 0)
    coins = {k: {s[:-4] for s, v in side.items() if s != BTC and v[1] == k} for k in (1, -1)}
    got = find(r"толпа в шорте — \*\*(\d+) из (\d+)\*\*(?: \(([^)]*)\))? · в лонге — (\d+)(?: \(([^)]*)\))?")[:5]
    names = lambda v: set((v or "").split(", ")) - {""}
    say("the crowd's coins", (got[0], got[1], names(got[2]), got[3], names(got[4])),
        (str(len(coins[-1])), str(len(side) - (BTC in side)), coins[-1], str(len(coins[1])), coins[1]))
    for k, word in ((1, "лонг"), (-1, "шорт")):
        got = names((find(r"Крупные игроки набирают %s: \S+ (.*)" % word)[0] or "").replace(" · ", ", "))
        say("the large players' coins", {v for v in got if v + "USDT" in past.list},
            {s[:-4] for s, v in side.items() if s != BTC and v[0] == k})
    big, many = side.get(BTC, (0, 0))
    say("BTC's two classes", find(r"BTC: крупные игроки \S+ (.*) · толпа \S+ (без перекоса|в лонге|в шорте)")[:2],
        (("без перекоса", "набирают лонг", "набирают шорт")[big], ("без перекоса", "в лонге", "в шорте")[many]))
    return ("white", "green", "red")[big], ("white", "red", "green")[many]


def wild(past, s, side, t):
    """Whether the entry a trigger's close would make has no leverage or a target below nought, by the program's own cardLev
    at the methodology's hourly volatility."""
    bars, p = past.days(s, t)[0], past.price(s, t)
    level, step = max(b[2] for b in bars[-55:]) if side > 0 else min(b[3] for b in bars[-55:]), ranged(bars)
    at = p if side * (p - level) > 0 else level
    hourly = step / (at * (8 / math.pi) ** 0.5 * 24 ** 0.5)
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as fh:
        return at + 4 * side * step <= 0 or press.production(fh.read(), [["cardLev", 2 * step / at, hourly, 15]])[1][0] < 1


def scored(past, s, side, t):
    """An entry's score by the methodology's words: the mean of its three places among the reference entries of its side."""
    day, bars = t // DAY * DAY, past.days(s, t)
    calm = 2 * ranged(bars[0]) / bars[1][1]
    share = [past.day[s][k][7] / past.day[s][k][5] for k in range(day - 31 * DAY, day, DAY) if past.day[s].get(k, (0,) * 6)[5] > 0]
    money = side * (share[-1] - np.mean(share[:-1])) / np.std(share[:-1], ddof=1) if len(share) == 31 else None
    paid = [v for k, v in past.paid[s].items() if day - 7 * DAY < k - MIN <= day]
    crowd = round(side * sum(paid) / 7, 8) if paid else None
    out = []
    for part, v, way in (("calm", calm, -1), ("money", money, 1), ("crowd", crowd, -1)):
        cuts = np.array(placing.PLACES[side][part])
        k = np.searchsorted(cuts, v, "right") if v is not None else None
        at = 0.5 if v is None else k / 40 if k == 0 else 1.0 if k == 41 else (k - 1 + (v - cuts[k - 1]) / (cuts[k] - cuts[k - 1])) / 40
        out.append(at if way > 0 else 1 - at)
    return sum(out) / 3


def the_cards(past, x, say):
    """Every trade's level, stop, target, end, score, warnings and place, and the money of each one the program sized."""
    t, card, capital = x["t"], x["owner"]["card"], x["owner"]["capital"]["usdt"]
    by, strong = {(d["sym"], d["side"]): d for d in x["rec"]["cards"]}, x["spec"]["strong"]
    for (s, side), d in by.items():
        bars, today = past.days(s, t)
        step, a = ranged(bars), d["anchor"]
        if d["kind"] == "wait":
            level, p = max(b[2] for b in bars[-55:]) if side > 0 else min(b[3] for b in bars[-55:]), past.price(s, t)
            at = p if side * (p - level) > 0 else level                       # a level already passed: the close's entry is near the price
            for name, got, want in (("level", d["level"], level), ("entry", a, at), ("stop", d["stop"], at - 2 * side * step),
                                    ("target", d["target"], at + 4 * side * step)):
                say("a waiting card's " + name, got, want, 1e-9 * abs(want))
            way = (level / p - 1) * 100
            say("how far a waiting card says", press.to_go(side, d["need"], d["d"]), "цена у самого уровня, решит закрытие дня" if "%.1f" % abs(
                way) == "0.0" else "цена уже %s на %.1f%%, решит закрытие дня" % ("выше" if side > 0 else "ниже", abs(way)) if at != level else
                "нужно ещё %s%%" % ("%+.1f" % way).replace("-", "−"))
            say("a waiting card's grade", d["grade"] == "low", d["target"] <= 0 or d["lmax"] < 1 or side > 0 and not d["list"])
        else:
            stop = today[1] - 2 * side * step
            hit = (today[3] <= stop if side > 0 else today[2] >= stop) or side * (a - stop) <= 0
            say("an entry's stop", d["stop"], stop, 1e-9 * stop)
            say("an entry's end", d["refusal"], "forming-day" if hit else None)
            if hit:
                continue
            value = scored(past, s, side, t)
            low = side > 0 and not d["list"] or d["target"] <= 0 or d["lmax"] < 1
            say("an entry's target", d["target"], a + 2 * (a - stop), 1e-9 * a)
            say("an entry's score", d["score"], value, 1e-9)
            say("an entry's grade", d["grade"], "low" if low or value <= 0.42 else "high" if value >= 0.5934 else "middle")
            say("a price past half its way", "Цена прошла больше половины пути к стопу" in d["warn"], side * (a - stop) < step)
            goal = today[1] + 4 * side * step
            say("a target met today", "Цель сигнала сегодня уже взята" in d["warn"], today[2] >= goal if side > 0 else today[3] <= goal)
        say("a thin day", "Мало ликвидности" in d["warn"], float((x["c"].get(s) or x["x"][s]).get("qv") or x["x"].get(s, {}).get("quoteVolume")) < 1e7)
    # The order: ⭐ as the trader named them, the entries by their score, the triggers by their distance, the low ones last.
    live = {k: d for k, d in by.items() if not d["refusal"] and (d["kind"] == "now" or d["list"] or k in x["spec"]["forward"] + strong)}
    rank = lambda k: (k not in strong, strong.index(k) if k in strong else live[k]["grade"] == "low", live[k]["kind"] != "now",
                      -live[k]["score"] if live[k]["kind"] == "now" else live[k]["d"], k[0])
    line = re.findall(r"^\*\*(\d+)\. (⭐ STRONG · )?\S+ (ЛОНГ|ШОРТ) (\S+)\*\*(?: · оценка \*\*(\d+)\*\*)?(.*)$", x["final"], re.M)
    want = sorted(live, key=rank)
    say("the trades in their order", [(n[3] + "USDT", 1 if n[2] == "ЛОНГ" else -1) for n in line], want)
    say("the coins off the list", [" · вне списка" in n[5] for n in line], [not live[k]["list"] for k in want])
    say("the places", [int(n[0]) for n in line] == sorted(int(n[0]) for n in line) and all(
        (a[0] == b[0]) == (not a[1] and a[4] != "" and a[4] == b[4] and (live[u]["grade"] == "low") == (live[v]["grade"] == "low"))
        for a, b, u, v in zip(line, line[1:], want, want[1:])), True)
    say("the cards it could not size", x["problems"], [])
    say("the sized are all but the low", [(d["sym"], d["side"]) for _, d, _ in x["sized"]], [k for k in want if live[k]["grade"] != "low"])
    for n, d, z in x["sized"]:
        k, a = (d["sym"], d["side"]), d["anchor"]
        badge, step = k in strong, strong.index(k) if k in strong else 0 if d["grade"] == "high" else 2
        margins, risks = (card["margin_strong_usdt"], card["risk_strong_pct"]) if badge else (card["margin_other_usdt"], card["risk_other_pct"])
        part = x["final"][x["final"].index("**%d. %s" % (n, "⭐ STRONG · " if badge else "")):]
        part = part[part.index(k[0][:-4] + "**"):]
        block = x["final"][re.search(r"^T\d+ \S+ #%d %s " % (n, re.escape(k[0][:-4])), x["final"], re.M).start():]
        margin, lev, size, loss, gain, liq = (number(re.search(p, block)[1]) for p in (
            r"margin (\d+)", r", L(\d+),", r"size (\S+) ", r"at stop −\$(\d+)", r"at target \+\$(\d+)", r"liq@L (\S+)%"))
        money = re.match(r"[^\n]*(?:\n(?!\n)[^\n]*)*", part)[0]
        say("the money on the card", "`%d` USDT" % margin in money and "`%d`" % lev in money, True)
        risk, top = capital * risks[min(step, len(risks) - 1)] / 100, max(card["margin_min_usdt"], min(margins[min(step, len(margins) - 1)], card["margin_max_usdt"]))
        lost = size * abs(a - d["stop"]) + size * a * 0.001
        say("the loss at the stop", loss, lost, 1)
        say("the gain at the target", gain, size / 2 * abs(d["target"] - a) - size / 2 * a * 0.001, 1)
        say("the loss inside its risk", lost <= 1.001 * risk or margin <= card["margin_min_usdt"], True)
        say("the margin inside its step", card["margin_min_usdt"] <= margin <= top, True)
        say("the size of its margin", 0.985 * margin * lev <= size * a <= 1.002 * margin * lev + lev, True)
        far = (d["stop"] / a - 1) * 100
        say("the liquidation beyond the stop", liq * far > 0 and abs(liq) > abs(far), True)
        say("the leverage inside his bounds", (card["lev_min"] if badge else 1) <= lev <= min(card["lev_max"], d["lmax"]), True)
        if not badge:                                # no whole leverage and margin of its step lose nearer the risk at the further stop
            f = max(abs(a - d["stop"]) / a, abs(d["fill"] - d["stop"]) / d["fill"] if d["fill"] else 0) + 0.001
            best = min(abs(m * n * f - risk) for n in range(1, d["lmax"] + 1) for m in (card["margin_min_usdt"], top, min(
                top, max(card["margin_min_usdt"], risk / (n * f)))))
            say("the size nearest its grade's risk", abs(margin * lev * f - risk) <= best + lev * f, True)


def one_day(day, per):
    """The day's random minutes, each pressed and checked: [(name, printed, true, equal, when)]."""
    rnd, out, tree = random.Random(day), [], tempfile.mkdtemp(prefix="replay.")
    try:
        for _ in range(per):
            t = day + rnd.randint(61, 1439) * MIN + rnd.randint(1, 59) * 1000
            out += [(*f, moment(t).strftime("%d.%m %H:%M")) for f in figures(PAST, pressed(PAST, t, tree))]
    finally:
        shutil.rmtree(tree, ignore_errors=True)
    return out


def replay(folder, to, per):
    """vps/press.py of this tree at `per` random minutes of each day of the last eight weeks, on the archive in the
    exchange's place, and every figure it prints against the figure the methodology's words give on the same candles by
    code that shares none of its own. Exit 1 where one differs."""
    global PAST, press
    import press
    if not hasattr(press, "dealt"):
        print("replay: vps/press.py has no dealt: TZ-113 is not merged")
        return 2
    PAST, total = Past(folder, to), collections.OrderedDict()
    days = range(PAST.start, PAST.end, DAY)
    with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
        for part in pool.starmap(one_day, [(d, per) for d in days]):
            for name, got, want, equal, when_ in part:
                x = total.setdefault(name, [0, []])
                x[0] += 1
                x[1] += [] if equal else ["%s printed %s, true %s" % (when_, got, want)]
    for name, (n, wrong) in total.items():
        print("%-34s %6d checked %5d wrong  %s" % (name, n, len(wrong), " | ".join(wrong[:2])[:300]))
    wrong = sum(len(x[1]) for x in total.values())
    print("%d minutes, %d figures, %d wrong" % (len(days) * per, sum(x[0] for x in total.values()), wrong))
    return 1 if wrong else 0


# ---------------------------------------------------------------- the incident watch on its sources' last month

def watch(folder, to):
    """The 31 days up to `to` through vps/alarm.py: the stream's own history and the channel's own pages, every line at its
    second, the prices of the archive's minutes and hours. Only the network's edges are replaced; what is told, and when,
    is the program's. Whether an alert named a true incident is the reader's to mark: map section 12 keeps the count."""
    import alarm
    import common
    import radar
    own, web, end = os.path.join(folder, "watch"), session(), stamp(to) + DAY
    os.makedirs(own, exist_ok=True)
    items, before = {}, end
    while before > end - 31 * DAY:
        r = web.get(alarm.HISTORY.split("?")[0], params={"limit": 5000, "before": before}, timeout=90,
                    headers={"User-Agent": "curl/8"})
        r.raise_for_status()
        page = [x for x in r.json() if x["time"] < before]
        if not page:
            break
        items.update((x["_id"], x) for x in page)
        before = min(x["time"] for x in page)
    page, first = [], None
    while first is None or page and page[0]["time"] > end - 31 * DAY:
        r = web.get(alarm.CHANNEL, params=first and {"before": first}, timeout=90)
        r.raise_for_status()
        page = alarm.posts(r.text)
        items.update((x["_id"], x) for x in page if x["time"] < end)
        first = page[0]["_id"][2:] if page else ""
    items = sorted((x for x in items.values() if x["time"] >= end - 31 * DAY), key=lambda x: x["time"])
    held_, clock, told = {}, [0], []

    def closes(s, kind, lo, hi):
        out, step = {}, MIN if kind == "1m" else HOUR
        for t in range(lo // DAY * DAY, min(hi, clock[0]) + 1, DAY):
            name = "%s-%s-%s.zip" % (s, kind, moment(t).date())
            if name not in held_:
                path = os.path.join(own, name)
                gone = keep(web, "data/futures/um/daily/klines/%s/%s/%s" % (s, kind, name), path)
                held_[name] = {} if gone else {int(x[0]): float(x[4]) for x in Past.lines(path)}
            out.update((k, v) for k, v in held_[name].items() if lo <= k <= hi and k + step <= clock[0] + MIN)
        return out

    def after(s, t):
        clock[0], b = t + 5 * HOUR, "BTCUSDT"
        a, c = closes(s, "1m", t, t + 4 * HOUR), closes(b, "1m", t, t + 4 * HOUR) if s != b else None
        x = [math.log(a[k] / (c[k] if c else 1)) for k in sorted(a) if not c or k in c]
        clock[0] = t
        return "worst %+.1f%% end %+.1f%%" % ((min(x) - x[0]) * 100, (x[-1] - x[0]) * 100) if x else "no price"
    alarm.closes, radar.heat, common.log = closes, lambda s, t: None, lambda *x: None
    with tempfile.TemporaryDirectory() as tmp:
        w = alarm.Watch(tmp)
        w.save = lambda t: None
        common.write_outbox = lambda kind, text, box=None: told.append((clock[0], text.split("\n")))
        for x in items:
            while w.waiting and clock[0] + alarm.CHECK_S * 1000 < x["time"]:
                clock[0] += alarm.CHECK_S * 1000
                w.check(clock[0])
            clock[0] = x["time"]
            w.take(x, clock[0])
        rows = [r for r in w.rows if r["told"]]
    for r in rows:
        print("%s  +%d min  %-7s %-8s %s  4 h after: %s | %s: %s" % (
            moment(r["ms"]).strftime("%d.%m %H:%M"), (r["told"] - r["ms"]) // MIN, r["sym"], r["kind"],
            "%+.1f%%" % (r["fall"] * 100) if r["fall"] is not None else "no price",
            after(w.symbols.get(r["sym"], "BTCUSDT"), r["told"]), r["who"][:24], r["text"][:100]))
    count = collections.Counter((r["kind"], r["why"]) for r in w.rows)
    print("%d lines from %s to %s, %d alerts in %d messages; %s" % (len(items), moment(items[0]["time"]).date(), to, len(rows),
          len(told), " · ".join("%s %s %d" % (*k, n) for k, n in sorted(count.items()))))


# ---------------------------------------------------------------- whales worth following

POOL_USD, VALUE_USD = 10e6, 50_000         # all-time volume -- the leaderboard keeps the dead above it --, value now
YEAR, HALF, LIFE = 364, 182, 182           # days: the record read, its later half, the shortest life
FALL, TURNOVER = 0.35, 2.5                 # the deepest fall of the year; volume a day over the value
HOLD_H, A_YEAR, SHARE = 4, 400, 0.05       # for a hand to follow: hours held, positions a year; its share on Binance's coins
LATE_MS, SEEN_MS, SPAN = 30 * MIN, 5 * MIN, 45    # the copy's delay; the owner's, reading his bot; days a trade is compared over
TRADES, DAYS, T_EACH, T_BOTH = 30, 15, 1.65, 3.0      # worth following: two periods, the year and the life before it, and both
T_YEAR, T_EXIT = 3.0, 2.0                  # a candidate: the year alone, nothing behind it (map section 10)
DUST_USD = 1000                            # a position that never reached it is a remainder, not a trade
# The forward test, registered 01.01.2027 before any trade of it: the twenty of that day's search first by t over other days
# of every trade the API served. Judged once, at GROUP_TRADES and not before GROUP_DAY (map section 10).
GROUP_SINCE, GROUP_TRADES, GROUP_DAY = "2027-01-01", 300, "2027-04-01"
GROUP = ("0xc9ac7d67d204257cb1063c710630c676e05fb378 0x2fcb6898d5a0623de19c3691904927685014c4d8 "
         "0x643430283b19fa5bd70a1138b495c2b43523cdd5 0x24555b39d91e53c4c7811219ece75b15fd9eabc3 "
         "0x6e4d47dad1e97833f4ecb0ef56347ba8e6fd1c0e 0x69b05701f8175c276ecd0138387a197948e240bb "
         "0x2bdf0cb47d8c06488022852e9048ef1f7eef9f2a 0xe676708ea7611c93ee106b1d7a2c6f721fc10c18 "
         "0xd46979f07f5d1e86ae2dcc5e6e0f3af5fe270471 0x92ec1dd166d6271a4f2780e8223d00f4ba3d3f44 "
         "0xf83858e57d9f804f5ca1603bce82558119aeac7b 0x1e5cf44f64a66dae56104ed91bf15f6147200ac1 "
         "0xbc26aa64cdb55f160ccbbc4ee31aeb7e4609bde1 0x9a568bfeb8cb19e4bafcb57ee69498d57d9591ca "
         "0x3e6805e8694bb2b717a828c1bfa32df5d6580cc9 0x353bd2e5da5f01707dfad0dd86907561ac66cc38 "
         "0x1223776bf953ee798a53a34109de5e680cf58180 0xba939edf38c0ae0cc689c98b492e0535f43e4550 "
         "0x0c87080e84ad8e91f54c4af0aa921e1f183d601b 0xce508465b243216fcf372d3146fd62e8f7a7b8e2").split()


class Bars:
    """One coin's five-minute bars of the archive, as book_delay() reads them, and its daily sigma as the paper test's."""

    def __init__(self, web, own, symbol, first, to):
        file = lambda kind, when_: "data/futures/um/%s/klines/%s/5m/%s-5m-%s.zip" % (kind, symbol, symbol, when_)
        here = lambda key: os.path.join(own, os.path.basename(key))
        days = [first + timedelta(k) for k in range((to - first).days + 1)]
        month = datetime.now(timezone.utc).date().replace(day=1)
        fresh = {month.strftime("%Y-%m"), (month - timedelta(1)).strftime("%Y-%m")}      # the archive's month may not be out yet
        with concurrent.futures.ThreadPoolExecutor(16) as pool:
            full = sorted({d.strftime("%Y-%m") for d in days if d < month})
            keys = [file("monthly", m) for m in full]
            keys = [k for k, x in zip(keys, pool.map(lambda k: keep(web, k, here(k)), keys)) if not x]
            by_day = [file("daily", d.isoformat()) for d in days if d.strftime("%Y-%m") in fresh
                      and file("monthly", d.strftime("%Y-%m")) not in keys]
            keys += [k for k, x in zip(by_day, pool.map(lambda k: keep(web, k, here(k)), by_day)) if not x]
        rows = sorted((int(x[0]), float(x[1]), float(x[2]), float(x[3]), float(x[4])) for k in keys for x in Past.lines(here(k)))
        self.times, self.rows = [r[0] for r in rows], [r[1:] for r in rows]
        self.daily = {r[0] // DAY: r[4] for r in rows}

    def sigma(self, t):
        x = [self.daily.get(t // DAY - k) for k in range(paper.SIGMA_DAYS + 2, 1, -1)]
        return None if None in x else paper.daily_sigma(x)

    def close(self, t):
        i = bisect.bisect_right(self.times, t) - 1
        return None if i < 0 or t - self.times[i] > HOUR else self.rows[i][3]


def copied(ep, bars, end, floor):
    """One episode copied LATE_MS late on Binance with the paper test's own booking: (R held to his exit, R under the stop,
    the same side of the same coin over the same hours begun on other days near it, hours held, the move his way over the day
    that begins SEEN_MS after his entry less other days'), None where unpriced."""
    sigma = bars.sigma(ep["t_open"])
    if not sigma or bars.close(ep["t_open"] + LATE_MS) is None:
        return None
    dist = floor * sigma
    b = paper.book_delay(ep, LATE_MS // 1000, dist, (bars.times, bars.rows), 1.0, 1.0, book.COST_SIDE, end)
    if b is None:
        return None
    def others(a, z):
        moves = []
        for k in range(-SPAN, SPAN + 1, 3):
            p, q = bars.close(a + k * DAY), bars.close(z + k * DAY) if z + k * DAY <= end else None
            if k and p and q:
                moves.append(ep["side"] * (q / p - 1))
        return sum(moves) / len(moves) if len(moves) >= 8 else None
    a, z, day = b["entry_ms"], b["src"]["exit_ms"], None
    near = others(a, z)
    if near is None:
        return None
    t = ep["t_open"] + SEEN_MS
    p, q = bars.close(t), bars.close(t + DAY) if t + DAY <= end else None
    if p and q and others(t, t + DAY) is not None:
        day = ep["side"] * (q / p - 1) - others(t, t + DAY)
    return b["src"]["gross"] - b["src"]["fee"], b["stop"]["gross"] - b["stop"]["fee"], near / dist, (z - a) / HOUR, day


def priced(web, store, jobs, floor, end):
    """{account: [(episode, *copied())]} of every episode Binance prices, one coin's bars in memory at a time."""
    coins, out = collections.defaultdict(list), collections.defaultdict(list)
    for a, eps in jobs.items():
        for ep in eps:
            coins[ep["symbol"]].append((a, ep))
    day = lambda ms: datetime.fromtimestamp(ms / 1000, timezone.utc).date()
    for symbol, pairs in sorted(coins.items()):
        bars = Bars(web, store, symbol, day(min(ep["t_open"] for _, ep in pairs)) - timedelta(SPAN + paper.SIGMA_DAYS + 3),
                    day(min(end, max(ep["t_close"] for _, ep in pairs) + (SPAN + 1) * DAY)))
        for a, ep in pairs:
            c = copied(ep, bars, end, floor)
            if c:
                out[a].append((ep, *c))
    return out


def by_day(values, days):
    """(mean, its t with the trades opened on one day as one draw)."""
    v, mean, sums = np.array(values), float(np.mean(values)), collections.defaultdict(float)
    for x, d in zip(v, days):
        sums[d] += x - mean
    k = len(sums)
    se = math.sqrt(sum(x * x for x in sums.values()) * k / (k - 1)) / len(v) if k > 1 else 0
    return mean, mean / se if se else 0.0


def whales(folder, to):
    """Three readings. The year of every account alive on the leaderboard, on its whole money: its result with deposits
    never a gain, its deepest fall, its later half. Then the year's trades of those that pass, plain and TWAP, copied as the
    paper test copies: an account's own past foretells nothing by itself (map section 10), so the word is its trades', whose
    entries must beat the same trades begun on other days. Then, of those that do, the trades of the life before that year,
    which chose nobody: the best of one year alone showed nothing in the years before it, so WORTH is one that stands in
    both, and YEAR a candidate that the year alone speaks for. Beside them the whales followed now, by their trades since
    they are. Worth following is not worth money: map section 10 names what is."""
    if not hasattr(paper, "whole"):
        sys.exit("whales: vps/paper.py of this tree reads neither TWAP orders nor the whole account (TZ-110)")
    own, store = os.path.join(folder, "whales", str(to)), os.path.join(folder, "whales", "bars")
    os.makedirs(os.path.join(own, "trades"), exist_ok=True)
    os.makedirs(store, exist_ok=True)
    limiter, end, web = paper.Limiter(1100), stamp(to) + DAY - 1, session()
    first = end - YEAR * DAY
    ask = lambda call: paper.retrying(call, give_up=True)

    def once(name, make):
        path = os.path.join(own, name)
        if not os.path.exists(path):
            made = make()
            with open(path + ".part", "w") as fh:
                json.dump(made, fh)
            os.replace(path + ".part", path)
        with open(path) as fh:
            return json.load(fh)

    def alive():
        out = []
        for row in paper.iter_rows(paper.leaderboard_chunks()):
            w = dict(row["windowPerformances"])
            value, spent, won, month = (float(x) for x in (row["accountValue"], w["allTime"]["vlm"], w["allTime"]["pnl"],
                                                           w["month"]["vlm"]))
            if spent >= POOL_USD and value >= VALUE_USD and won > 0 and 0 < month <= 30 * 10 * value:
                out.append(row["ethAddress"].lower())
        return sorted(out)
    pool, path = once("pool.json", alive), os.path.join(own, "accounts.jsonl")
    known = {x["a"]: x for x in paper.read_work(path)}
    with open(path, "a") as fh:
        for n, a in enumerate([x for x in pool if x not in known]):
            pf = ask(lambda: dict(paper.info({"type": "portfolio", "user": a}, limiter)))
            known[a] = dict(a=a, **year_of(pf, first, end)) if pf else {"a": a, "unread": True}
            fh.write(json.dumps(known[a]) + "\n")
            fh.flush()
            if n % 500 == 499:
                print("  %d of %d accounts read" % (len(known), len(pool)), flush=True)
    good = {a: x for a, x in known.items() if x.get("life", 0) >= LIFE and x["low"] >= 10_000 and x["year"] > 0 and x["half"] > 0
            and x["fall"] <= FALL and x["turnover"] <= TURNOVER}
    print("%s: %d accounts alive above %.0f M USD of volume, %d unread, %d of a life of %d days; %d with a year and a half-year in "
          "gain and no fall past %.0f %%" % (to, len(pool), POOL_USD / 1e6, sum(1 for x in known.values() if x.get("unread")),
          sum(1 for x in known.values() if x.get("life", 0) >= LIFE), LIFE, len(good), 100 * FALL), flush=True)
    with open(os.path.join(ROOT, "analyst", "paper", "selection.json"), encoding="utf-8") as fh:
        test = json.load(fh)
    symbols, floor = set(test["symbols"]), test["rule"]["inv_floor_sd"]
    since = dict({a: t for a, _, t in followed()}, **{p["address"]: test["follow_from_ms"] for p in test["picks"]})
    named = set(since) | set(GROUP)
    got = {a: once("trades/%s.json" % a, lambda: ask(lambda: trades_of(a, first, end, symbols, limiter, a not in named)))
           for a in sorted(set(good) | named)}
    got = {a: x for a, x in got.items() if x and not x["cut"]}
    year = priced(web, store, {a: x["eps"] for a, x in got.items()}, floor, end)
    table = {a: judge(rows) for a, rows in year.items() if len(rows) >= TRADES}
    stands = lambda j: bool(j and j["days"] >= DAYS and j["t"] >= T_EACH and j["own"] > 0)
    chosen = [a for a in sorted(table, key=lambda a: -table[a]["t"]) if a in good and stands(table[a]) and table[a]["hours"] >= HOLD_H]
    older = {a: once("trades/%s-before.json" % a, lambda: ask(lambda: trades_of(a, 0, first - 1, symbols, limiter, False)))
             for a in chosen}
    older = priced(web, store, {a: x["eps"] for a, x in older.items() if x}, floor, end)
    print("%d of them read whole and followable by hand, %d with %d trades on Binance's coins; t of their entries over the same "
          "trades begun on other days: mean %+.2f, at 2 and more %d, at -2 and less %d\n\n  copied 30 minutes late, in R of the "
          "paper test's stop, costs paid" % (sum(1 for a in good if a in got), sum(1 for a in good if a in table), TRADES,
          np.mean([table[a]["t"] for a in good if a in table] or [0]), sum(1 for a in good if a in table and table[a]["t"] >= 2),
          sum(1 for a in good if a in table and table[a]["t"] <= -2)))
    for a in chosen + [a for a in sorted(table, key=lambda a: -table[a]["t"]) if a in good and a not in chosen][:20]:
        x, y, word, j = good[a], table[a], "-", judge(older[a]) if a in chosen and len(older.get(a, ())) >= TRADES else None
        if stands(j) and judge(older[a] + year[a])["t"] >= T_BOTH:
            word = "WORTH"
        elif a in chosen and y["t"] >= T_YEAR and y["t_own"] >= T_EXIT and min(y["halves"]) > 0:
            word = "YEAR"
        print("  %-5s %s value %7.0f year %+5.0f%% half %+5.0f%% fall %2.0f%% | Binance %3.0f%% | %s%s" % (word, a, x["value"],
              100 * x["year"], 100 * x["half"], 100 * x["fall"], 100 * got[a]["share"], told(table[a]),
              "" if a not in chosen else " | the life before: " + (told(j) if j else "%d trades" % len(older.get(a, ())))))
    group = [[r for r in year.get(a, ()) if r[0]["t_open"] >= paper.day_start(GROUP_SINCE)] for a in GROUP]
    n, over, own = sum(map(len, group)), anew([[r[1] - r[3] for r in x] for x in group]), anew([[r[1] for r in x] for x in group])
    ripe = n >= GROUP_TRADES and str(to) >= GROUP_DAY
    print("\n  the group of %d frozen on %s: %d trades of %d; over %+.3f [%+.3f; %+.3f], his exit %+.3f [%+.3f; %+.3f] -- %s" % (
        len(GROUP), GROUP_SINCE, n, GROUP_TRADES, *over, *own, "not judged before %s" % GROUP_DAY if not ripe else
        "PASS" if min(over[1], own[1]) > 0 else "FAIL"))
    print("\n  the whales followed, by their trades since they are")
    for a, t in sorted(since.items(), key=lambda x: x[1]):
        rows = [r for r in year.get(a, ()) if r[0]["t_open"] >= t]
        print("  %s since %s: %s" % (a, paper.utc_date(t), told(judge(rows)) if len(rows) > 2 else "%d trades" % len(rows)))


def followed():
    """[(address, its place, followed from, ms)]: the whales the owner follows, analyst/owner.json's "places" in their order."""
    with open(os.path.join(ROOT, "analyst", "owner.json"), encoding="utf-8") as fh:
        return [(w["address"].lower(), k, paper.day_start(w["since"])) for k, w in enumerate(json.load(fh).get("places") or (), 1)]


def places(folder, to):
    """Who is the best of the whales followed and of the frozen twenty: by t of every trade the API serves over the same side of
    the same coin begun on other days, the one order of accounts that held from a year into the next (map section 10). Beside
    it what decides whether one may take a place: how far he stands under his own peak, and his last trade."""
    import whales as feed
    if not hasattr(feed, "under_peak"):
        sys.exit("vps/whales.py of this tree has no under_peak: TZ-112 is not merged")
    own, store, end = os.path.join(folder, "places", str(to)), os.path.join(folder, "whales", "bars"), stamp(to) + DAY - 1
    os.makedirs(own, exist_ok=True)
    os.makedirs(store, exist_ok=True)
    with open(os.path.join(ROOT, "analyst", "paper", "selection.json"), encoding="utf-8") as fh:
        test = json.load(fh)
    limiter, symbols, now, got = paper.Limiter(1000), set(test["symbols"]), {a: k for a, k, _ in followed()}, {}
    for a in dict.fromkeys([*now, *GROUP]):
        path = os.path.join(own, a + ".json")
        if not os.path.exists(path):
            x = paper.retrying(lambda: dict(trades_of(a, 0, end, symbols, limiter, False), pf=paper.info(
                {"type": "portfolio", "user": a}, limiter)), give_up=True)
            with open(path, "w") as fh:
                json.dump(x, fh)
        with open(path) as fh:
            got[a] = json.load(fh)
    got = {a: x for a, x in got.items() if x}
    rows = priced(session(), store, {a: x["eps"] for a, x in got.items()}, test["rule"]["inv_floor_sd"], end)
    first = end - YEAR * DAY
    word = lambda r: "%4d trades over %+.2f t %+.2f, his exit %+.2f t %+.1f" % tuple(judge(r)[k] for k in (
        "n", "over", "t", "own", "t_own")) if len(r) > 2 else "%4d trades" % len(r)
    for a in sorted((a for a in got if len(rows.get(a, ())) > 2), key=lambda a: -judge(rows[a])["t"]):
        peak, down = feed.under_peak([p for p in paper.points_from(dict(got[a]["pf"]), first) if p[0] <= end])
        print("%-3s %s %s | the year %s | %3.0f%% under his peak%s, last entry %s" % (
            now.get(a, "-"), a, word(rows[a]), word([r for r in rows[a] if r[0]["t_open"] >= first]), 100 * peak,
            ", in a downturn since " + paper.utc_date(down) if down else "", paper.utc_date(max(e["t_open"] for e in got[a]["eps"]))))


def anew(accounts):
    """The mean of every trade and its 90 % interval with the accounts drawn anew; zeros where there is none."""
    sums = np.array([(sum(x), len(x)) for x in accounts if x], dtype=float)
    if not len(sums):
        return 0.0, 0.0, 0.0
    drawn = sums[np.random.default_rng(7).integers(0, len(sums), (DRAWS, len(sums)))].sum(axis=1)
    return (sums[:, 0].sum() / sums[:, 1].sum(), *np.percentile(drawn[:, 0] / drawn[:, 1], (5, 95)))


def told(j):
    return ("%3d trades on %3d days, %4.0f h: over %+.2f t %+.1f, halves %+.2f %+.2f, his exit %+.2f t %+.1f, the stop %+.2f t %+.1f, the "
            "day after his entry %+.1f%% t %+.1f" % (j["n"], j["days"], j["hours"], j["over"], j["t"], *j["halves"], j["own"], j["t_own"],
                                                     j["stop"], j["t_stop"], 100 * j["day"], j["t_day"]))


def year_of(pf, first, end):
    """What the search asks of one account's whole money: its life, its lowest value, the year and its later half, the
    deepest fall, the futures' turnover a day."""
    pts = [p for p in paper.points_from(pf, 0) if p[0] <= end]
    alive = [p for p in pts if p[1] > 0]
    if len(alive) < 2:
        return {"life": 0}
    born, near = alive[0][0], [p for p in paper.points_from(pf, max(first, alive[0][0])) if p[0] <= end]
    year, fall = paper.standing(near)
    half, _ = paper.standing([p for p in paper.points_from(pf, end - HALF * DAY) if p[0] <= end])
    mean, days = sum(p[1] for p in alive) / len(alive), max(1, (end - born) / DAY)
    return {"life": days, "value": pts[-1][1], "low": min(p[1] for p in near), "year": year, "half": half, "fall": fall,
            "turnover": float(pf["perpAllTime"]["vlm"]) / mean / days}


def trades_of(a, first, end, symbols, limiter, by_hand):
    """One account's episodes on Binance's coins, one still open closed at the end; Binance's share of its volume; whether it
    was left after its first page of fills because no hand follows it -- asked of an account the search reads, by_hand.
    Positions are counted and never fills: one resting order is as many fills as there are takers."""
    coins, eps, size, all_, mine, n, start = {}, [], {}, 0.0, 0.0, 0, None
    for f in paper.iter_fills(a, first, limiter, end, whole=True):
        if "/" in f["coin"] or f["coin"].startswith("@"):
            continue
        n, t = n + 1, int(f["time"])
        start = start or t
        usd, s = float(f["px"]) * float(f["sz"]), paper.symbol_for(f["coin"], symbols)
        all_ += usd
        if s:
            mine += usd
            for kind, ep in paper.apply_fill(coins, f, s):
                if kind == "close" and size.pop(f["coin"], 0) >= DUST_USD:
                    eps.append(ep)
            if coins[f["coin"]]:
                size[f["coin"]] = max(size.get(f["coin"], 0), float(abs(paper.position_after(f))) * float(f["px"]))
        if by_hand and n == paper.FILLS_PAGE and (
                mine < SHARE * all_ or len(eps) > A_YEAR * max(t - start, DAY) / (365 * DAY)
                or (eps and np.median([e["t_close"] - e["t_open"] for e in eps]) < HOLD_H * HOUR)):
            return {"eps": [], "share": mine / all_, "cut": True}
    eps += [dict(ep, t_close=end) for c, ep in coins.items() if ep and size.get(c, 0) >= DUST_USD]
    return {"eps": eps, "share": mine / all_ if all_ else 0.0, "cut": False}


def judge(rows):
    days = [r[0]["t_open"] // DAY for r in rows]
    over, mid = [r[1] - r[3] for r in rows], sorted(days)[len(days) // 2]
    mean, t = by_day(over, days)
    own, t_own = by_day([r[1] for r in rows], days)
    stop, t_stop = by_day([r[2] for r in rows], days)
    parts = [[o for o, d in zip(over, days) if (d >= mid) == late] for late in (False, True)]
    halves = [sum(x) / len(x) if x else 0.0 for x in parts]
    hours, after = float(np.median([r[4] for r in rows])), [(r[5], d) for r, d in zip(rows, days) if r[5] is not None]
    day, t_day = by_day(*zip(*after)) if len(after) > 1 else (0.0, 0.0)
    return {"n": len(rows), "days": len(set(days)), "hours": hours, "over": mean, "t": t, "halves": halves, "own": own, "t_own": t_own,
            "stop": stop, "t_stop": t_stop, "day": day, "t_day": t_day}


# ---------------------------------------------------------------- the copy test as it stands

def copytest():
    """What the owner's report of the 1st and the 15th says, as JSON: the copy test's records, its interim by production's own
    verdict function on a temporary copy, and the whales followed -- the picks and the owner's -- by their whole accounts."""
    root = os.path.join(ROOT, paper.RECORD_DIR)

    def load(*path):
        with open(os.path.join(ROOT, "analyst", *path), encoding="utf-8") as fh:
            return json.load(fh)

    def days(sub):
        return sorted(f[:-6] for f in os.listdir(os.path.join(root, sub)) if f.endswith(".jsonl"))
    sel, now = load("paper", "selection.json"), paper.now_ms()
    rescans = [load("paper", "rescan", f) for f in sorted(os.listdir(os.path.join(root, "rescan")))]
    accounts = {p["address"]: {"role": "pick", "rank": p["rank"]} for p in sel["picks"]}
    accounts.update((x["address"], {"role": "pick", "rank": x["rank"], "join_ms": r["joined_ms"]}) for r in rescans for x in r["added"])
    picks, joins = paper.pick_joins({"accounts": accounts}, sel)
    booked, other = dict.fromkeys(picks, 0), 0
    for day in days("book"):
        for b in paper.book_lines(root, day):
            if paper.booked_at(b, paper.READABLE_AT_S) is not None:
                if b["a"] in booked:
                    booked[b["a"]] += 1
                else:
                    other += 1
    first, last, today = paper.utc_date(sel["follow_from_ms"]), paper.utc_date(sel["window_end_ms"]), paper.utc_date(now)
    out = {"today": today, "day": len(paper.days_between(first, min(today, last))), "days": len(paper.days_between(first, last)),
           "window_end": last, "last_file": {k: days(k)[-1] for k in ("episodes", "book", "funding")},
           "booked_30min": booked, "needed": paper.EPISODES_MIN, "booked_of_random_accounts": other,
           "verdict": load("paper", "verdict.json") if os.path.exists(os.path.join(root, "verdict.json")) else None}
    back = os.path.join(root, "restore-twap.json")
    if os.path.exists(back):
        out["trades_given_back"] = {a[:10]: len(x["closed"]) for a, x in load("paper", "restore-twap.json")["accounts"].items()
                                    if x["applied"] and a in picks}
    with tempfile.TemporaryDirectory(prefix="copytest.") as tmp:
        here = os.path.join(tmp, "records", paper.RECORD_DIR)
        shutil.copytree(root, here)
        if out["verdict"] is None:
            to = out["last_file"]["funding"]
            paper.produce_verdict({"accounts": accounts, "verdict": False, "written": {"funding": to}, "pending": []}, tmp,
                                  dict(sel, window_end_ms=paper.day_start(to) + DAY - 1), sel["rule"])
            with open(os.path.join(here, "verdict.json"), encoding="utf-8") as fh:
                doc = json.load(fh)
            out["interim"] = {"to": to, "would_pass": doc["passed"], "stop": {
                k: {"whales": v["top"], "random": v["null_median"], "random_at_or_above": v["null_share_at_or_above"],
                    "each": {a[:10]: x for a, x in v["picks"].items()}} for k, v in doc["cells"].items() if k.endswith("/stop")}}
    closed = [load("score", d, f)["r"] for d in ("held", "cards") for f in sorted(os.listdir(os.path.join(ROOT, "analyst", "score", d)))]
    out["system_record"] = {"closed": len(closed), "sum_r": round(sum(closed), 2)}
    since = paper.add_days(today, -16)
    out["closed_since_" + since] = ["%s %s %s %s -> %s%s" % (e["a"][:6], e["coin"], "LONG" if e["side"] > 0 else "SHORT", e["px_open"],
                                    e["px_close"], " (cut by the window)" if e.get("cut") else "")
                                    for d in days("episodes") if d >= since
                                    for e in paper.read_jsonl(os.path.join(root, "episodes", d + ".jsonl"))
                                    if e["k"] == "ep" and e["role"] == "pick"]
    import whales as feed
    if not hasattr(feed, "under_peak"):
        sys.exit("vps/whales.py of this tree has no under_peak: TZ-112 is not merged")
    place = {a: (k, t) for a, k, t in followed()}
    follow = sorted([(place.get(a, (99, 0))[0], a, joins[a], "pick") for a in picks] + [
        (k, a, t, "followed") for a, (k, t) in place.items() if a not in picks])
    limiter, symbols, out["whales"] = paper.Limiter(), set(sel["symbols"]), []
    for rank, a, t, role in follow:
        ask = lambda body: paper.retrying(lambda: paper.info(dict(body, user=a), limiter), give_up=True)
        pf, state = ask({"type": "portfolio"}), ask({"type": "clearinghouseState"})
        row = {"place": rank, "address": a, "role": role, "since": paper.utc_date(t)}
        out["whales"].append(row)
        if not pf or not state:
            row["unread"] = True
            continue
        whole, held = dict(pf)["allTime"], [x["position"] for x in state["assetPositions"]]
        value = float(whole["accountValueHistory"][-1][1])          # the whole account: a unified one's futures part is its margin
        row.update(account_usd=round(value), leverage=round(sum(float(x["positionValue"]) for x in held) / value, 2), positions=len(held),
                   long=sum(1 for x in held if float(x["szi"]) > 0))
        points = paper.points_from(dict(pf), now - feed.YEAR_MS)
        (peak, down), mine = feed.under_peak(points), feed.since(points, t)
        row.update(result=round(paper.standing(mine)[0], 4), result_since=paper.utc_date(mine[0][0]), under_peak=round(peak, 4),
                   downturn_since=down and paper.utc_date(down),
                   four_weeks=round(paper.standing(feed.since(points, now - feed.MONTH_MS))[0], 4))
        row["largest"] = ["%s %s from %s, %.1f%% of the account%s" % (
            x["coin"], "LONG" if float(x["szi"]) > 0 else "SHORT", x["entryPx"], 100 * float(x["positionValue"]) / value,
            "" if paper.symbol_for(x["coin"], symbols) else ", not on Binance")
            for x in sorted(held, key=lambda x: -float(x["positionValue"]))[:5]]
    print(json.dumps(out, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- the whole chain, by what each part left behind

def chain():
    """The first command of the monthly audit (CANON, the golden rule): the calculator's data and its page, the copy test, the
    whales' places, the presses' lanes, hunts, price and models, the server's units, the searches that find nothing, the closed
    trades, the fingerprints, work outside main, the workflows' actions, the run's CLI and the calendar. LOOK asks for a
    reason; what does not answer is unread, never failed (map inv. 70). A press before TZ-87 left no record here."""
    import hashlib
    import urllib.request
    import common
    import press
    import run
    now, web = datetime.now(timezone.utc), {"User-Agent": "curl/8"}
    here = lambda *p: os.path.join(ROOT, *p)
    text = lambda *p: open(here(*p), encoding="utf-8").read()
    get = lambda url: urllib.request.urlopen(urllib.request.Request(url, headers=web), timeout=30).read()
    git = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, check=True).stdout.splitlines()
    md5 = lambda data: hashlib.md5(data).hexdigest()
    ago = lambda day: (now.date() - date.fromisoformat(day[:10])).days
    page, folder = text("index.html"), here("analyst", "press")
    usage = [json.loads(text("analyst", "press", n)) for n in sorted(os.listdir(folder), key=lambda n: (n[:10], len(n), n))
             if n.endswith("-usage.json")]
    usage = [u for u in usage if u.get("cost_usd")][-10:]

    def bot():
        gist = re.search(r"var GIST_URL\s*=\s*'([^']+)'", page)[1]
        made, seen = json.loads(get(gist)), json.loads(get(gist.replace("coeffs", "debug")))["details"]
        age = (now - datetime.fromisoformat(made["generated_at"])).total_seconds() / 60
        local, late = now + timedelta(hours=4), common.cut_number(page, "STALE_CRIT_MIN")
        first, last = (common.cut_number(page, "SCHED_" + x) for x in ("FIRST_H", "LAST_H"))
        late += 60 * (first - last) if last <= local.hour < first + late / 60 else 0      # the phone sleeps between them
        bad = [s for s, r in seen.items() if r["error"] or r["matched_90d"] <= 120 or r["returns_14d"] < 300]
        want = len(writer.payload_symbols(ROOT)) - 1
        return age <= late and len(made["analysis_data"]) == want and not bad, "%d min old, %d of %d coins, errors: %s" % (
            age, len(made["analysis_data"]), want, " ".join(bad) or "none")

    def copy():
        a, b = (max(os.listdir(here("analyst", "paper", x)))[:10] for x in ("episodes", "book"))
        return ago(a) <= 2 and ago(b) <= 4, "episodes to %s, booked to %s" % (a, b)

    def whale_places():
        named = [a for a, _, _ in followed()]
        return 4 <= len(named) <= 10 and len(set(named)) == len(named), "%d named in analyst/owner.json, %d once" % (
            len(named), len(set(named)))

    def lanes():
        got, short = presses()[-10:], collections.Counter()
        for rec in got:
            short.update(k for k, v in rec["lanes"].items() if not press.lane_ok(k, v))
        return not any(2 * n > len(got) for n in short.values()), "short in the last %d presses: %s" % (
            len(got), " ".join("%s %d" % x for x in short.most_common()) or "none")

    def hunts():
        files = set(os.listdir(here("analyst", "log")))
        gone = [u["stem"] for u in usage if not {u["stem"] + x for x in (".md", ".hunt.md", ".book.hunt.md")} <= files]
        return not gone, "%d of the last %d paid runs left the answer and both hunts; short: %s" % (
            len(usage) - len(gone), len(usage), " ".join(gone) or "none")

    def price():
        used = {k for u in usage[-3:] for k in u["models"]}
        return used <= set(run.PINS.values()), "USD a run: %s; searches %s; models %s" % (
            " ".join("%.2f" % u["cost_usd"] for u in usage),
            " ".join(str(sum(m.get("web_searches", 0) for m in u["models"].values())) for u in usage), " ".join(sorted(used)))

    def units():
        last = usage[-1]["units"]
        return not last["still"], "%d units read %s, the last paid press's hour; standing still: %s" % (
            last["units"], last["ts"][:16], " ".join(last["still"]) or "none")

    def searches():
        found = collections.defaultdict(list)
        for sha in git("log", "--format=%h", "-20", "--", "analyst/state.json"):
            doc = json.loads("\n".join(git("show", sha + ":analyst/state.json")))
            for k, v in doc["sweeps"].get("discovery", {}).items():
                if v["d"][:10] == doc["d"]:
                    found[k].append(v["n"])
        dead = sorted(k for k, n in found.items() if len(n) >= 10 and not any(n[:10]))
        return not dead, "nothing in ten runs in a row: %s" % (" ".join(dead) or "none")

    def trades():
        out = []
        for x in ("held", "cards"):
            r = [json.loads(text("analyst", "score", x, n))["r"] for n in os.listdir(here("analyst", "score", x))]
            out.append("%s %d closed %+.2f R" % (x, len(r), sum(r)))
        return True, "; ".join(out)

    def documents():
        rows = re.findall(r"^\| `([^`]+)` \| (\d+) \| `([0-9a-f]{32})` \|", text("SYSTEM-MAP-CRYPTOCALCUL.md"), re.M)
        moved = [f for f, _, h in rows if md5(open(here(f), "rb").read()) != h]
        live = md5(get("https://seahomebatumi-ai.github.io/crypto-auto/")) == md5(page.encode())
        return bool(rows) and not moved and live, "%d fingerprints, moved: %s; the live page is %s" % (
            len(rows), " ".join(moved) or "none", "main's" if live else "not main's")

    def work():
        left = [b.strip() for b in git("branch", "-r", "--no-merged", "origin/main")]
        done = {n.split("-")[1] for n in os.listdir(here("CryptoReports"))} | {"03"}         # TZ-03 never ran (map section 10)
        wait = sorted({n.split("-")[1] for n in os.listdir(here("CryptoTZ")) if n.endswith(".md")} - done)
        return not left and not wait, "branches outside main: %s; TZ without a report: %s" % (
            " ".join(left) or "none", " ".join(wait) or "none")

    def actions():
        used = collections.defaultdict(set)
        for n in os.listdir(here(".github", "workflows")):
            for name, v in re.findall(r"uses:\s*(\S+)@v(\d+)", text(".github", "workflows", n)):
                used[name].add(int(v))
        tags = {n: max(int(v) for v in re.findall(r"refs/tags/v(\d+)$", "\n".join(
            git("ls-remote", "--tags", "https://github.com/" + n)), re.M)) for n in used}
        old = ["%s v%s of v%d" % (n, "/".join(map(str, sorted(v))), tags[n]) for n, v in sorted(used.items()) if min(v) < tags[n]]
        return not old, "behind: %s" % (" · ".join(old) or "none")

    def cli():
        mine = re.search(r"^CLI_VERSION=(\S+)", text("vps", "install.sh"), re.M)[1]
        doc = json.loads(get("https://registry.npmjs.org/@anthropic-ai/claude-code"))
        last = doc["dist-tags"]["latest"]
        return ago(doc["time"][mine]) <= 31, "pinned %s of %s, newest %s of %s" % (
            mine, doc["time"][mine][:10], last, doc["time"][last][:10])

    def calendar():
        doc = json.loads(text("analyst", "calendar.json"))
        ahead = [r for r in doc["rows"] if r["d"] >= now.date().isoformat()]
        return ago(doc["read"]) <= 31 and bool(ahead), "read %s, %d dates ahead, next %s" % (
            doc["read"], len(ahead), ahead[0]["id"] if ahead else "none")
    def board():
        """states.json, the calculator's entries (TZ-107): the last close's, whole, and equal to the press's of that close, an
        entry's score and stars (TZ-113) included where the press scored it. A score apart while every level is equal was read
        before the funding print of 00:00 was out (map section 10, row «What the next TZ that opens `vps/press.py` carries»)."""
        import states
        doc, day = json.loads(text(states.FILE)), states.last_close(now.timestamp() * 1000)
        rec = next((r for r in reversed(presses()) if any(v.get("asof") == doc["asof"] for v in r["states"].values())), None)
        told = {c["sym"]: c["score"] for c in rec["cards"] if c.get("score") is not None} if rec else {}
        both = {s: states.row_of(v, told.get(s)) for s, v in rec["states"].items() if s in doc["rows"] and v.get("asof") == doc["asof"]
                and "left" not in v} if rec else {}
        apart = {s: [k for k in sorted({*v, *doc["rows"][s]}) if v.get(k) != doc["rows"][s].get(k) and (
            s in told or k not in ("score", "grade", "stars"))] for s, v in both.items()}
        off = ["%s:%s" % (s, ",".join(k)) for s, k in apart.items() if k]
        whole = len(doc["rows"]) == len(writer.payload_symbols(ROOT)) - 1 and not doc["unread"]
        return doc["asof"] == day and whole and not off, "of %s, %d coins, unread %s; %d compared with a press, unequal: %s" % (
            doc["asof"], len(doc["rows"]), " ".join(doc["unread"]) or "none", len(both), " ".join(off) or "none")

    def reads():
        """Every read the methodology and the contract hand a role comes back whole: a tool returns 30 000 bytes at most."""
        size = {}
        rules, contract = "ANALYST-INSTRUCTIONS.md", "EXECUTOR-INSTRUCTIONS.md"
        named = re.findall(r"((?:sed -[ne]|awk -v) .* %s)(?! \|)" % re.escape(rules), text(rules))
        named += [x + " " + contract for x in set(re.findall(r"`(sed (?:-n )?'[^'`]+')`", text(contract)))]
        for cmd in named:
            size[cmd[:60]] = len(subprocess.run(["bash", "-c", cmd], cwd=ROOT, capture_output=True).stdout)
        for rec in presses():
            size["the prompt of " + rec["stem"]] = len(rec["hunter"].encode())
        for n in os.listdir(folder):
            if n.endswith(".md"):
                size["the brief of " + n[:-3]] = os.path.getsize(os.path.join(folder, n))
        worst = max(size, key=size.get)
        return size[worst] <= 30_000 and min(size.values()) > 0, "%d reads, the largest %d bytes: %s" % (len(size), size[worst], worst)
    print("THE CHAIN on %s, main at %s" % (now.strftime("%Y-%m-%d %H:%MZ"), git("log", "-1", "--format=%h", "origin/main")[0]))
    for name, read_ in (("calculator data", bot), ("calculator's system", board), ("documents and page", documents),
                        ("the roles' reads", reads), ("copy test", copy), ("the whales' places", whale_places),
                        ("press lanes", lanes), ("answers and hunts", hunts), ("price and models", price),
                        ("the server's units", units), ("searches", searches), ("closed trades", trades), ("work outside main", work),
                        ("workflow actions", actions), ("the run's CLI", cli), ("calendar", calendar)):
        try:
            ok, said = read_()
        except Exception as exc:
            ok, said = None, "unread: %s %s" % (exc.__class__.__name__, str(exc)[:120])
        print("  %-5s %-20s %s" % ("ok" if ok else "-" if ok is None else "LOOK", name, said))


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
    ap.add_argument("mode", choices=("fetch", "rule", "limits", "order", "markets", "try", "replay", "watch", "whales", "places", "copytest",
                                     "chain"))
    ap.add_argument("folder", nargs="?")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--to", type=date.fromisoformat, default=datetime.now(timezone.utc).date() - timedelta(2))
    ap.add_argument("--holdout", type=int, default=0, metavar="K")
    ap.add_argument("--per", type=int, default=6, metavar="N")
    a = ap.parse_args()
    if a.mode == "chain":
        chain()
    elif a.mode == "copytest":
        copytest()
    elif not a.folder:
        ap.error("%s needs its folder" % a.mode)
    elif a.mode == "fetch":
        fetch(a.folder, a.to)
    elif a.mode == "rule":
        rule(a.folder, a.to)
    elif a.mode == "limits":
        limits(a.folder, a.to)
    elif a.mode == "order":
        order(a.folder, a.to)
    elif a.mode == "markets":
        markets(a.folder)
    elif a.mode == "replay":
        sys.exit(replay(a.folder, a.to, a.per))
    elif a.mode == "watch":
        watch(a.folder, a.to)
    elif a.mode == "whales":
        whales(a.folder, a.to)
    elif a.mode == "places":
        places(a.folder, a.to)
    elif a.file:
        attempt(a.folder, a.file, a.holdout, a.to)
    else:
        ap.error("try needs the candidate's file")


if __name__ == "__main__":
    main()
