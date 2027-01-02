#!/usr/bin/env python3
"""The tested system's state for the calculator (TZ-107, map §3.18).

    python3 vps/states.py [--dry-run]

After the daily close, every coin of tokens[] through book.state_of under the plan in force -- the state the alert
prints, the press takes its cards from and the exam replays -- into states.json at the repository's root, which
index.html reads as it reads catalysts.json. One file, replaced in place, on main by a clone thrown away afterwards.
The timer asks every hour and the program does nothing while main's file stands on the last close whole, so a close
that could not be read or pushed is repaired within the hour; the page meanwhile closes the layer itself (inv. 40).

--dry-run reads and prints the same and pushes nothing. Exit 0 published or in place, 4 no coin read, 5 not pushed.
"""
import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import book  # noqa: E402
import common  # noqa: E402
import order  # noqa: E402
import press  # noqa: E402

FILE = "states.json"
ON_MAIN = "https://raw.githubusercontent.com/seahomebatumi-ai/crypto-auto/main/" + FILE
FETCH = "https://github.com/seahomebatumi-ai/crypto-auto.git"
PUSH = "git@github.com:seahomebatumi-ai/crypto-auto.git"
IDENTITY = "/var/lib/cryptopaper/crypto-auto"      # the clone of the unit's own user, whose committer this one takes
SCRATCH = "/var/tmp"                               # the unit's own (PrivateTmp), on the disk
GIT_S = 60                                         # one git command; the clone, the largest of them, is 10 MB
WORKERS = 8


def stamp(ms, fmt="%Y-%m-%d"):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime(fmt)


def last_close(now_ms):
    """The date of the last closed UTC day."""
    return stamp(now_ms // book.DAY_MS * book.DAY_MS - book.DAY_MS)


def row_of(state, score=None):
    """What index.html reads of one coin's state: the two closes a flat coin waits for; of a position its side, its
    day, the stop that holds it now and its exit; on the day it is entered also the target, the price half-way to the
    stop (book.card_of's void), what the coin moves in an hour, in USDT (press.vol_hour), and with its score, what the
    message prints of it (vps/order.py, TZ-113)."""
    if state["state"] not in ("long", "short"):
        return {k: state[k] for k in ("state", "long_trigger", "short_trigger") if k in state}
    row = {k: state[k] for k in ("state", "entry_date", "exit_level", "entry_due", "exit_due", "scale_date") if k in state}
    row["stop"] = state.get("stop_now", state["stop"])
    if state["entry_due"]:
        row.update(target=state["target"], limit=book.card_of(state, state["entry"])["void"],
                   vol=press.vol_hour(state["atr20"], 1.0))
        if score is not None:
            grade = order.grade(score, 1 if state["state"] == "long" else -1)
            row.update(score=order.points(score), grade=grade, stars=order.STARS[grade])
    return row


def read_rows(symbols, now_ms):
    """{symbol: row} of every symbol read: one symbol's failure never hides the others."""
    def one(symbol):
        try:
            bars, open_now = book.live_bars(symbol, now_ms)
            if stamp(bars[-1][0]) != last_close(now_ms):
                raise ValueError("its last closed day is " + stamp(bars[-1][0]))
            state, score = book.state_of(symbol, bars, open_now, book.SCALE_R)[0], None
            if state.get("entry_due"):
                score = order.of_entry(lambda url: json.loads(book._get(url)), symbol, 1 if state["state"] == "long" else -1,
                                       state["entry"], state["stop"], bars[-1][0] + book.DAY_MS)[0]
            return row_of(state, score)
        except Exception as exc:
            common.log("states: %s unread, %s: %s" % (symbol, exc.__class__.__name__, exc))
            return None
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as ex:
        return {s: r for s, r in zip(symbols, ex.map(one, symbols)) if r}


def document(rows, unread, card, now_ms):
    return dict(v=1, k="states", ts=stamp(now_ms, "%Y-%m-%dT%H:%M:%SZ"), asof=last_close(now_ms),
                lev_min=card["lev_min"], lev_max=card["lev_max"], rows=rows, unread=unread)


def stands(doc, now_ms):
    """Whether a file of main is the last close's, whole."""
    return isinstance(doc, dict) and doc.get("asof") == last_close(now_ms) and not doc.get("unread")


def parsed(text):
    try:
        return json.loads(text)
    except ValueError:
        return None


def held_on_main():
    """main's file as anyone reads it, None where it was not read."""
    try:
        return parsed(book._get(ON_MAIN))
    except (OSError, ValueError):
        return None


def git(*args):
    return subprocess.run(["git"] + list(args), check=True, capture_output=True, text=True, timeout=GIT_S).stdout.strip()


def clone(tree):
    """A shallow clone of main: fetched over HTTPS, pushed over SSH with the key the unit loads, its committer the one
    of the clone the same user already commits from."""
    git("clone", "-q", "--depth", "1", FETCH, tree)
    for key in ("user.name", "user.email"):
        git("-C", tree, "config", key, git("-C", IDENTITY, "config", "--get", key))
    git("-C", tree, "config", "remote.origin.pushurl", PUSH)


def main(argv=None, now_ms=None):
    ap = argparse.ArgumentParser(description="The tested system's state for the calculator.")
    ap.add_argument("--dry-run", action="store_true", help="read and print, push nothing")
    dry = ap.parse_args(argv).dry_run
    now_ms = now_ms or int(time.time() * 1000)
    if not dry and stands(held_on_main(), now_ms):
        common.log("states: %s in place" % last_close(now_ms))
        return 0
    scratch = tempfile.mkdtemp(prefix="crypto-states.", dir=SCRATCH)
    try:
        tree = os.path.join(scratch, "main")
        try:
            clone(tree)
        except (subprocess.SubprocessError, OSError) as exc:
            said = (getattr(exc, "stderr", None) or "").strip().splitlines()
            common.log("states: %s no clone of main, %s %s" % (last_close(now_ms), exc.__class__.__name__, "".join(said[-1:])))
            return 5
        path, had = os.path.join(tree, FILE), {}
        if not dry and os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                held = parsed(fh.read())
            if stands(held, now_ms):
                common.log("states: %s in place" % last_close(now_ms))
                return 0
            if isinstance(held, dict) and held.get("asof") == last_close(now_ms):
                had = held["rows"]                  # the same close: only what it lacks is read again
        with open(os.path.join(tree, "index.html"), encoding="utf-8") as fh:
            symbols = [row["s"] for row in common.cut_tokens(fh.read())]
        with open(os.path.join(tree, "analyst", "owner.json"), encoding="utf-8") as fh:
            card = json.load(fh)["card"]
        read = read_rows([s for s in symbols if s not in had], now_ms)
        rows = {s: read.get(s) or had.get(s) for s in symbols if s in read or s in had}
        doc = document(rows, [s for s in symbols if s not in rows], card, now_ms)
        line = "states: %s rows=%d unread=%d entering=%s" % (
            doc["asof"], len(rows), len(doc["unread"]), ",".join(s for s in rows if rows[s].get("entry_due")) or "-")
        if dry:
            common.log(line + " dry run: " + json.dumps(doc, sort_keys=True))
            return 0 if rows else 4
        if not read:
            common.log(line + " nothing new")
            return 0 if rows else 4
        common.atomic_write(path, doc, mode=0o644)
        pushed = common.publish(tree, [FILE], "states: " + doc["asof"])[1]
        common.log(line + (" published" if pushed else " not pushed"))
        return 0 if pushed else 5
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
