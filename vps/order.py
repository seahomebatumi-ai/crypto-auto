#!/usr/bin/env python3
"""The order of the entries (TZ-112): one score for a coin of the owner's list and for any other, read by the daily alert
and by the press alike, so that one entry has one place in both (map inv. 38). It adds no entry, drops none and moves no
level; it says which of them stands first.

A score is the mean of three places, each among the entries of ITS side that the rule made on the hundred largest
perpetuals from 07.2020 to 12.2023 -- the reference, frozen in PLACES:

    calm    the distance from the entry to its stop, over the entry: the nearer the better;
    money   the share of market buys in the signal day's turnover against the coin's thirty days before it, in their
            deviation, on the trade's side: the larger the better;
    crowd   the funding the side pays, the mean day of the seven to the signal's close: the less the better.

Its terms were written down before the one reading of 01.2024-12.2026 (map section 10, row "The order of the entries"):
of two entries of one side within five days the better-placed earned +0.16 R more, [+0.06; +0.26], p 0.0006, on 1 543
entries; the upper third +0.16 R an entry, the middle +0.04, the lower -0.13. The cuts of the thirds are the
reference's. No model, no credential, no file: the caller brings the reader.

    python3 vps/order.py          the exchange itself read by it: the hundred, what did not answer, one entry's score;
                                  exit 0 where the hundred are whole and every part of the score answered, else 1
"""
import bisect
import concurrent.futures
import json
import math
import sys
import time

FAPI = "https://fapi.binance.com"
KLINES = FAPI + "/fapi/v1/klines?symbol=%s&interval=1d&limit=%d"
FUNDING = FAPI + "/fapi/v1/fundingRate?symbol=%s&startTime=%d&endTime=%d&limit=1000"
INFO, DAY_TICKER = FAPI + "/fapi/v1/exchangeInfo", FAPI + "/fapi/v1/ticker/24hr"
DAY_MS = 86_400_000
MONEY_N, CROWD_D = 30, 7            # the days the day's buys are held against, and the days whose funding is counted
HIGH, LOW = 0.5934, 0.42            # the reference's own thirds
HUNDRED, USUAL_D, MIN_BARS = 100, 30, 60    # the universe the reference and the reading stand on (ARCHITECT-PROOF.py)
# What both messages print of it: a grade's stars and their meaning, why a low one has no size, and from which end to take.
STARS = {"high": "\u2605\u2605\u2605", "middle": "\u2605\u2605", "low": "\u2605"}
STARS_RU = "\u2605\u2605\u2605 \u0441\u0438\u043b\u044c\u043d\u044b\u0439 \u0432\u0445\u043e\u0434 \u00b7 \u2605\u2605 \u0441\u0440\u0435\u0434\u043d\u0438\u0439 \u00b7 \u2605 \u0441\u043b\u0430\u0431\u044b\u0439: \u0432 \u0430\u0440\u0445\u0438\u0432\u0435 \u0442\u0430\u043a\u0438\u0435 \u0442\u0435\u0440\u044f\u043b\u0438, \u0440\u0430\u0437\u043c\u0435\u0440 \u043d\u0435 \u0434\u0430\u044e."
WILD_RU, LONG_RU = "\u0432\u043e\u043b\u0430\u0442\u0438\u043b\u044c\u043d\u043e\u0441\u0442\u044c \u0432\u044b\u0448\u0435 \u043f\u0440\u0435\u0434\u0435\u043b\u0430", "\u0442\u0430\u043a\u0438\u0435 \u043b\u043e\u043d\u0433\u0438 \u0442\u0435\u0440\u044f\u044e\u0442 \u0441 2024"
TOP_RU = "\u041c\u0435\u0441\u0442\u0430 \u2014 \u043f\u043e \u043e\u0446\u0435\u043d\u043a\u0435. \u0411\u0435\u0440\u0438\u0442\u0435 \u0441\u0432\u0435\u0440\u0445\u0443: \u043c\u043e\u043d\u0435\u0442\u044b \u0445\u043e\u0434\u044f\u0442 \u0432\u043c\u0435\u0441\u0442\u0435, \u0438 \u0432\u0441\u0451 \u0441\u0440\u0430\u0437\u0443 \u2014 \u043e\u0434\u043d\u0430 \u0431\u043e\u043b\u044c\u0448\u0430\u044f \u0441\u0442\u0430\u0432\u043a\u0430"
# The coins whose thirty days are read to find the hundred: the largest by the day's own turnover. Derived from the
# archive: on the days of 2024-2026 a coin of the hundred stood below the 300th place of its day in 0.08 % of cases.
FIRST = 300
WORKERS = 8
PLACES = {
    1: {
        "calm": (
            0.032424, 0.069456, 0.080097, 0.085669, 0.090702, 0.095299, 0.099894, 0.10539, 0.10777, 0.11158, 0.11615,
            0.11931, 0.12244, 0.12572, 0.12791, 0.1311, 0.13382, 0.13706, 0.13885, 0.14255, 0.14539, 0.14752, 0.1506,
            0.15364, 0.15695, 0.16066, 0.16487, 0.16813, 0.17054, 0.17444, 0.17867, 0.18214, 0.19032, 0.19448, 0.20085,
            0.20871, 0.21931, 0.22862, 0.24114, 0.26419, 0.34187),
        "money": (
            -2.4647, -1.267, -0.82148, -0.64253, -0.48449, -0.38261, -0.2692, -0.19468, -0.12266, 0.00041897, 0.072594,
            0.16949, 0.21646, 0.28646, 0.33775, 0.38944, 0.46136, 0.51984, 0.61438, 0.69649, 0.74418, 0.80752, 0.87664,
            0.93417, 1.0113, 1.0669, 1.1342, 1.1902, 1.2569, 1.3325, 1.4253, 1.4928, 1.5866, 1.6762, 1.7864, 1.93,
            2.0349, 2.2003, 2.395, 2.5892, 3.4633),
        "crowd": (
            -0.021191, -0.0016371, -0.0006972, -0.00032497, -0.00015678, -1.973e-05, 4.9908e-05, 0.00011526, 0.00015281,
            0.00018666, 0.00021147, 0.00023118, 0.000255, 0.0002721, 0.00028566, 0.00029537, 0.0003, 0.0003, 0.0003,
            0.00031421, 0.00033236, 0.00035564, 0.00039494, 0.00044866, 0.00048868, 0.00054728, 0.00063242, 0.00071891,
            0.00078546, 0.00088739, 0.00095893, 0.0010625, 0.0012281, 0.001409, 0.0016657, 0.0018876, 0.0021326,
            0.002584, 0.0036855, 0.0049147, 0.0080958)},
    -1: {
        "calm": (
            0.040793, 0.072659, 0.089905, 0.099427, 0.10594, 0.11323, 0.12069, 0.12556, 0.13277, 0.13897, 0.14327,
            0.14835, 0.1552, 0.1605, 0.16468, 0.16947, 0.17684, 0.18352, 0.18922, 0.1936, 0.19925, 0.20436, 0.21127,
            0.21741, 0.2266, 0.2338, 0.24211, 0.24848, 0.25494, 0.26145, 0.27158, 0.28224, 0.29432, 0.31058, 0.33859,
            0.37982, 0.41388, 0.46215, 0.54019, 0.6243, 0.94163),
        "money": (
            -4.0585, -1.4453, -1.0488, -0.81775, -0.65456, -0.57278, -0.49577, -0.42921, -0.34059, -0.28927, -0.2161,
            -0.17158, -0.091522, -0.0041949, 0.069066, 0.15189, 0.19736, 0.26545, 0.30906, 0.37001, 0.41953, 0.46664,
            0.53308, 0.6145, 0.67683, 0.73591, 0.81229, 0.88232, 0.97192, 1.0277, 1.1205, 1.2658, 1.3675, 1.5131, 1.6198,
            1.8511, 2.064, 2.3237, 2.5616, 3.086, 5.6267),
        "crowd": (
            -0.0017172, -0.00042542, -0.00033923, -0.0003, -0.0003, -0.0003, -0.00029876, -0.00029359, -0.0002871,
            -0.00027953, -0.00027089, -0.00026165, -0.00025371, -0.00024639, -0.00023622, -0.00022107, -0.00021279,
            -0.00019797, -0.00018008, -0.00016606, -0.00015175, -0.00014018, -0.00012592, -0.00010713, -8.8322e-05,
            -6.8337e-05, -3.3041e-05, -1.3339e-05, 8.616e-06, 4.1072e-05, 8.1821e-05, 0.00011797, 0.00018102, 0.00029305,
            0.00038036, 0.00050493, 0.00070922, 0.00079762, 0.00094818, 0.0012598, 0.0038587)}}


def place(side, part, value):
    """Where the value stands among the reference entries of the side, 0 to 1 by linear steps; 0.5 for None."""
    if value is None or value != value:
        return 0.5
    cuts = PLACES[side][part]
    if value <= cuts[0] or value >= cuts[-1]:
        return 0.0 if value <= cuts[0] else 1.0
    k = bisect.bisect_right(cuts, value) - 1
    step = cuts[k + 1] - cuts[k]
    return (k + ((value - cuts[k]) / step if step else 0.0)) / (len(cuts) - 1)


def score(side, calm, money, crowd):
    return (1 - place(side, "calm", calm) + place(side, "money", money) + 1 - place(side, "crowd", crowd)) / 3


def grade(value, side=-1, listed=True):
    """The third of the reference a score stands in. A long on a coin outside the owner's list is low at any score: the
    531 the rule made on the hundred from 01.2024 to 12.2026 lost 0.32 R each, [-0.50; -0.13] at 97.5 %, in every third
    and each of the three years, where 712 before them had earned (map section 10); `order` reads them each month."""
    if side > 0 and not listed:
        return "low"
    return "high" if value >= HIGH else "low" if value <= LOW else "middle"


def points(value):
    """A score as it prints, 0 to 100, rounded to the nearest that keeps its grade."""
    near = int(math.floor(value * 100 + 0.5))
    return next(n for n in (near, near + 1, near - 1) if grade(n / 100) == grade(value))


def numbers(keys):
    """The place each of a row of entries prints, from 1: neighbours that print one key share one, the owner's rule."""
    out = []
    for k, key in enumerate(keys):
        out.append(1 if not k else out[-1] + (key != keys[k - 1]))
    return out


def money_of(rows, side):
    """The signal day's share of market buys against the MONEY_N days before it, on the side; rows are fapi's daily
    klines, oldest first, the last one the signal's day. None where the days are short or the coin did not trade."""
    share = [float(r[10]) / float(r[7]) for r in rows[-MONEY_N - 1:] if float(r[7]) > 0]
    if len(share) < MONEY_N + 1:
        return None
    past = share[:-1]
    mean = sum(past) / len(past)
    dev = math.sqrt(sum((x - mean) ** 2 for x in past) / (len(past) - 1))
    return side * (share[-1] - mean) / dev if dev > 0 else None


def crowd_of(prints, side, t_close):
    """What the side paid a day over the CROWD_D days to t_close: a print at a day's first minute is the day's before
    it, as its holder paid it. prints are (time, rate); None where there is none."""
    inside = [rate for t, rate in prints if t_close - CROWD_D * DAY_MS < t - 60_000 <= t_close]
    return round(side * sum(inside) / CROWD_D, 8) if inside else None      # the usual 0.01 % must meet its own cut


def of_entry(get, symbol, side, entry, stop, t_entry):
    """(score, its three parts) of an entry at the open t_entry, from the closed days before it; get takes an address
    and returns its JSON. A part that did not answer is None and counts as the middle; all three are named."""
    calm = abs(entry - stop) / entry
    try:
        rows = [r for r in get(KLINES % (symbol, MONEY_N + 5)) if int(r[0]) < t_entry]
        money = money_of(rows, side)
    except Exception:                     # the score never stops a signal
        money = None
    try:
        crowd = crowd_of([(int(r["fundingTime"]), float(r["fundingRate"])) for r in
                          get(FUNDING % (symbol, t_entry - CROWD_D * DAY_MS, t_entry + 59_999))], side, t_entry)
    except Exception:
        crowd = None
    return score(side, calm, money, crowd), dict(calm=calm, money=money, crowd=crowd)


def coins(info):
    """The USDT perpetuals on a crypto coin that trade, by the exchange's own word: no share, metal, index, no dated one."""
    return {r["symbol"] for r in info["symbols"] if r.get("quoteAsset") == "USDT" and r.get("status") == "TRADING"
            and r.get("contractType") == "PERPETUAL" and r.get("underlyingType") == "COIN"}


def hundred(get, now_ms):
    """The hundred largest of them by the median turnover of their last USUAL_D closed days, MIN_BARS at least, the largest
    first; the symbols of the first look that answered neither of two times; and every coin the exchange trades."""
    known = coins(get(INFO))
    day = sorted((r for r in get(DAY_TICKER) if r.get("symbol") in known), key=lambda r: -float(r["quoteVolume"]))
    first = [r["symbol"] for r in day[:FIRST]]
    if len(first) < HUNDRED:
        raise ValueError("the day's turnover names %d coins" % len(first))

    def usual(symbol):
        try:
            closed = [float(r[7]) for r in get(KLINES % (symbol, MIN_BARS + 2)) if int(r[6]) < now_ms]
        except Exception:                 # one coin's failure never hides the others
            return None
        last = sorted(closed[-USUAL_D:])
        return (last[(USUAL_D - 1) // 2] + last[USUAL_D // 2]) / 2 if len(closed) >= MIN_BARS else 0.0
    size = dict.fromkeys(first)
    for _ in range(2):
        again = [s for s in first if size[s] is None]
        with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
            size.update(zip(again, pool.map(usual, again)))
    return sorted((s for s in first if size[s]), key=lambda s: (-size[s], s))[:HUNDRED], [
        s for s in first if size[s] is None], known


def main():
    import book                           # the reader of the programs that call this one
    now = int(time.time() * 1000)
    largest, missed, known = hundred(lambda url: json.loads(book._get(url)), now)
    print("order: %d coins of %d trading, %d unread, %.0f s: %s .. %s" % (
        len(largest), len(known), len(missed), time.time() - now / 1000, " ".join(largest[:5]), largest[-1]))
    value, parts = of_entry(lambda url: json.loads(book._get(url)), largest[0], 1, 100.0, 90.0, now - now % DAY_MS)
    print("order: %s long at today's open, its stop a tenth away: %.4f %s" % (largest[0], value, parts))
    return 0 if len(largest) == HUNDRED and None not in parts.values() else 1


if __name__ == "__main__":
    sys.exit(main())
