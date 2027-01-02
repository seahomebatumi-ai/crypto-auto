#!/usr/bin/env python3
"""What the radar left (TZ-86, retired by TZ-112): what vps/press.py and vps/alarm.py share. The rules cut at run time from
the files that own them -- the holding window and UNLOCK_MATERIAL from ANALYST-INSTRUCTIONS.md, the CoinGecko ids from
main.py's TOKENS --, one read as methodology section 6a measured it, and the book's view of a coin at its last price with
its words: book.card_of() on book.state_of(), the run's own cards' function (methodology section 4).

The radar itself read section 6a's channels and the unlock index twice a day; in five weeks it named no incident and no
answer read its record (map section 10). Python 3.12's standard library and curl.
"""
import ast
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import book  # noqa: E402
import score  # noqa: E402

CHANNEL_S = 20                 # methodology section 6a: every channel row was measured as curl -sS -L -m 20
WRITE_OUT = "%{http_code} %{url_effective} %{size_download}"

H_UNREAD = "\u21b3 \u0446\u0435\u043d\u0430 \u043d\u0435 \u043f\u0440\u043e\u0447\u0438\u0442\u0430\u043d\u0430"
H_SHORT = "\u21b3 \u0438\u0441\u0442\u043e\u0440\u0438\u044f \u043a\u043e\u0440\u043e\u0447\u0435 \u043e\u043a\u043d\u0430 \u043a\u043d\u0438\u0433\u0438 \u2014 \u043a\u043d\u0438\u0433\u0430 \u043c\u043e\u043b\u0447\u0438\u0442"
H_EXIT = "\u21b3 \u0442\u0440\u0435\u043d\u0434 \u0437\u0430\u043a\u0440\u044b\u0432\u0430\u0435\u0442\u0441\u044f \u0441\u0435\u0433\u043e\u0434\u043d\u044f \u2014 \u0432\u0445\u043e\u0434\u0430 \u043d\u0435\u0442"
H_FLAT = "\u21b3 \u0432\u043d\u0435 \u0442\u0440\u0435\u043d\u0434\u0430 \u00b7 \u043b\u043e\u043d\u0433 \u2014 \u0437\u0430\u043a\u0440\u044b\u0442\u0438\u0435 \u0434\u043d\u044f \u0432\u044b\u0448\u0435 `{trigger}`, {d} ATR \u043e\u0442 \u0446\u0435\u043d\u044b"
H_BREAK = "\u21b3 \u043f\u0440\u043e\u0431\u043e\u0439 \u0438\u0434\u0451\u0442: \u0437\u0430\u043a\u0440\u044b\u0442\u0438\u0435 \u0434\u043d\u044f \u0432\u044b\u0448\u0435 `{trigger}` \u043e\u0442\u043a\u0440\u043e\u0435\u0442 \u043b\u043e\u043d\u0433"
H_ENTRY = "\u21b3 \u0441\u0438\u0433\u043d\u0430\u043b: {side} \u0441\u0435\u0433\u043e\u0434\u043d\u044f \u00b7 \u0432\u0445\u043e\u0434 \u043e\u0442\u043a\u0440\u044b\u0442, {bound} `{void}` \u00b7 \u0441\u0442\u043e\u043f `{stop}`"
H_NEAR = "\u21b3 \u0441\u0438\u0433\u043d\u0430\u043b: {side} \u0441\u0435\u0433\u043e\u0434\u043d\u044f, \u043d\u043e \u0446\u0435\u043d\u0430 \u0443 \u0441\u0442\u043e\u043f\u0430 \u2014 \u0432\u0445\u043e\u0434 \u043f\u043e \u043f\u0440\u0430\u0432\u0438\u043b\u0443 \u0437\u0430\u043a\u0440\u044b\u0442"
H_CLOSED = "\u21b3 \u0446\u0435\u043d\u0430 \u0437\u0430 \u0441\u0442\u043e\u043f\u043e\u043c \u0441\u0438\u0433\u043d\u0430\u043b\u0430 \u2014 \u0432\u0445\u043e\u0434\u0430 \u043d\u0435\u0442"
H_HOLD = "\u21b3 \u0443\u0436\u0435 \u0432 \u0442\u0440\u0435\u043d\u0434\u0435: {side} \u0441 {date} \u2014 \u043f\u043e\u0437\u0434\u043d\u0438\u0439 \u0432\u0445\u043e\u0434 \u043d\u0430 \u0438\u0441\u0442\u043e\u0440\u0438\u0438 \u0443\u0431\u044b\u0442\u043e\u0447\u0435\u043d, \u043a\u043d\u0438\u0433\u0430 \u0435\u0433\u043e \u043d\u0435 \u0434\u0430\u0451\u0442"
BOUND = {1: "\u043d\u0435 \u043d\u0438\u0436\u0435", -1: "\u043d\u0435 \u0432\u044b\u0448\u0435"}


class TreeUnreadable(Exception):
    pass


# --- the rules, cut from the files that own them (inv. 21, 38) -----------------------------------------
_NUMBERS = {w: i for i, w in enumerate("one two three four five six seven eight nine ten eleven twelve thirteen "
                                       "fourteen".split(), 1)}


def _one(pattern, text, what):
    found = re.findall(pattern, text, re.M)
    if len(found) != 1:
        raise TreeUnreadable("%s: %d definitions" % (what, len(found)))
    return found[0]


def cut_window(text):
    """The holding window, in days (methodology section 6)."""
    word = _one(r"the holding window, ([a-z]+) days from the freeze", text, "the holding window")
    if word not in _NUMBERS:
        raise TreeUnreadable("the holding window: %r" % word)
    return _NUMBERS[word]


def cut_material(text):
    """UNLOCK_MATERIAL, in per cent of the supply the dataset counts as circulating (section 6a)."""
    return float(_one(r"\*\*`UNLOCK_MATERIAL` = ([0-9]+(?:\.[0-9]+)?) %", text, "UNLOCK_MATERIAL"))


def cut_ids(main_py):
    """main.py's TOKENS, coin -> CoinGecko id, read by the parser and never executed."""
    for node in ast.parse(main_py).body:
        if isinstance(node, ast.Assign) and [getattr(t, "id", None) for t in node.targets] == ["TOKENS"]:
            ids = ast.literal_eval(node.value)
            if isinstance(ids, dict) and ids and all(isinstance(k, str) and isinstance(v, str)
                                                    for k, v in ids.items()):
                return ids
    raise TreeUnreadable("main.py: TOKENS unread")


# --- one read, in the measured form -------------------------------------------------------------------------
def fetch(url, timeout, path):
    """One request as methodology section 6a measured it, curl -sS -L -m <timeout>, the body to path: (status, the
    URL it landed on, bytes). Status 0 is curl's own failure, a refusal by transport."""
    try:
        proc = subprocess.run(["curl", "-sS", "-L", "-m", str(timeout), "-o", path, "-w", WRITE_OUT, url],
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=timeout + 15)
    except (OSError, subprocess.TimeoutExpired):
        return 0, url, 0
    parts = proc.stdout.split()
    if proc.returncode != 0 or len(parts) != 3 or not parts[0].isdigit():
        return 0, parts[1] if len(parts) == 3 else url, 0
    return int(parts[0]), parts[1], int(parts[2]) if parts[2].isdigit() else 0


# --- the book's view of a coin at its last price ------------------------------------------------------------------
def heat(symbol, now_ms):
    """card_of() on the rule's state, at the forming day's last price -- the function every card of the run comes
    from (book.py, methodology section 4)."""
    try:
        bars, today = book.live_day(symbol, now_ms)
        state, _trades, _pos = book.state_of(symbol, bars, today[1])
    except Exception as exc:
        return {"state": "unread", "error": exc.__class__.__name__}
    card = book.card_of(state, today[4], today) if state.get("state") in ("long", "short", "flat") else None
    return {"state": state.get("state"), "p": today[4], "card": card,
            "entry_date": state.get("entry_date"), "exit_due": bool(state.get("exit_due"))}


def heat_text(h):
    st, card = h.get("state"), h.get("card")
    if st == "unread" or st is None:
        return H_UNREAD
    if st == "short-history":
        return H_SHORT
    side = 1 if st == "long" else -1
    if st == "flat":
        if not card:
            return H_SHORT
        if h["p"] >= card["long"]["anchor"]:
            return H_BREAK.format(trigger=score.px(card["long"]["anchor"]))
        return H_FLAT.format(trigger=score.px(card["long"]["anchor"]), d="%.1f" % card["long"]["d"])
    if h.get("exit_due") or not card:
        return H_EXIT
    if card["kind"] == "late":
        return H_HOLD.format(side=score.SIDE[side], date=score.ddmm(h.get("entry_date") or "0000-00-00"))
    if card.get("band") == "closed":
        return H_CLOSED
    if card.get("band") == "near":
        return H_NEAR.format(side=score.SIDE[side])
    return H_ENTRY.format(side=score.SIDE[side], bound=BOUND[side], void=score.px(card["void"]),
                          stop=score.px(card["stop"]))


def iso(ms):
    return None if ms is None else datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
