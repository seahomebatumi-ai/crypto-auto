#!/usr/bin/env python3
"""What an analysis run wrote, to main (TZ-109, map §11).

    python3 vps/push.py

The run's session and its hunters read web pages with a shell of the run's own user, and a key that user can read
pushes to every path of main: the page, the bot, a workflow. So that user holds none. common.hand_over() leaves a
request in the spool -- a message, whole files as text, the version of main each replaces -- and crypto-push.path starts
this program, as cryptopaper, with the deploy key and no model. TABLE is all it writes: the payload and the state in
place of main's, a press's record and a day log once and never again (inv. 38). A request that names any other path, or
other bytes for a record main holds, is refused whole. Beside the run's usage go the closed trades of the two ledgers,
copied from the scorecard's own directory and never taken from a request.

Exit 0 every request served, 1 one of them did not reach main.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import states  # noqa: E402

STEM = r"\d{4}-\d\d-\d\d(?:-\d{1,2})?"
PAYLOAD, STATE = "analyst/live.json", "analyst/state.json"
# (path, whether main's own file may be replaced)
TABLE = tuple((re.compile(path), again) for path, again in (
    (re.escape(PAYLOAD), True), (re.escape(STATE), True),
    (r"analyst/press/%s\.(?:json|md)" % STEM, False),
    (r"analyst/press/(?:%s|run-\d{8}T\d{6}Z)-usage\.json" % STEM, False),
    (r"analyst/log/%s(?:(?:\.book)?\.hunt)?\.md" % STEM, False)))
MESSAGE = re.compile(r"analyst: [A-Za-z0-9 .():-]{1,80}")
MAX_BYTES = 4 * common.MiB                 # of one file: the largest on main is the payload, 0.3 MB
TO = "HEAD:main"                           # where a push lands, named inside the command (contract section 8)
TRIES, PAUSE_S = 3, 5
ANSWER_MAX_AGE_S = 3600
# TZ-87: the two ledgers the gate reads (map section 10), each closed trade a file written once, copied as it is.
LEDGERS = (("score-cards", "analyst/score/cards"), ("score-held", "analyst/score/held"))


def replaces(rel):
    """Whether a request may put rel in place of main's own file; None for a path no request may name."""
    return next((again for path, again in TABLE if path.fullmatch(rel)), None)


def refusal(doc):
    """What is wrong with a request before main is read, or None."""
    files = doc.get("files")
    if not isinstance(files, dict) or not files or not isinstance(doc.get("was"), dict):
        return "no request"
    if not MESSAGE.fullmatch(str(doc.get("message"))):
        return "message"
    for rel, text in files.items():
        if replaces(rel) is None:
            return "path %s" % str(rel)[:120]
        if not isinstance(text, str) or not text or len(text.encode("utf-8", "surrogatepass")) > MAX_BYTES:
            return "size %s" % rel
        try:
            text.encode("utf-8")
            if rel.endswith(".json") and not isinstance(json.loads(text), dict):
                return "content %s" % rel
        except ValueError:
            return "content %s" % rel
    return None


def on_main(tree, rel):
    """main's own bytes of rel, or None."""
    try:
        with open(os.path.join(tree, rel), "rb") as fh:
            return fh.read()
    except OSError:
        return None


def moved_on(tree, rel, old, doc):
    """Whether main's own version of a file a request replaces is not to be replaced: a later payload than this one's,
    or a state another run wrote since this one read it."""
    if rel == PAYLOAD:
        try:
            return str(json.loads(old).get("ts")) > str(json.loads(doc["files"][rel]).get("ts"))
        except (ValueError, AttributeError):
            return False
    return rel in doc["was"] and states.git("-C", tree, "rev-parse", "HEAD:" + rel) != doc["was"][rel]


def ledger_files(tree, state_dir=None):
    """TZ-87: every closed trade of the two ledgers that the clone does not carry, copied in: [relative paths]. A
    file main already holds is never rewritten -- a record is written once (inv. 38)."""
    state_dir = state_dir or common.STATE_DIR
    copied = []
    for src_name, dst_rel in LEDGERS:
        src = os.path.join(state_dir, src_name)
        try:
            names = sorted(n for n in os.listdir(src) if n.endswith(".json") and not n.startswith("."))
        except OSError:
            continue
        for name in names:
            dst = os.path.join(tree, dst_rel, name)
            if os.path.exists(dst):
                continue
            try:
                with open(os.path.join(src, name), "rb") as fh:
                    blob = fh.read()
                json.loads(blob)
            except (OSError, ValueError):
                continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            common.atomic_write(dst, blob, mode=0o644)
            copied.append(os.path.join(dst_rel, name))
    return copied


def lay(tree, doc, state_dir=None):
    """The request's files on the clone as main stands there now: (paths to commit, files main already holds, files left
    off). Raises ValueError where a record of main would change."""
    paths, same, left = [], [], []
    for rel, text in doc["files"].items():
        old, new = on_main(tree, rel), text.encode("utf-8")
        if old == new:
            same.append(rel)
        elif old is not None and not replaces(rel):
            raise ValueError("%s stands on main" % rel)
        elif old is not None and moved_on(tree, rel, old, doc):
            left.append(rel)
        else:
            os.makedirs(os.path.dirname(os.path.join(tree, rel)), exist_ok=True)
            common.atomic_write(os.path.join(tree, rel), new, mode=0o644)
            paths.append(rel)
    if any(rel.endswith("-usage.json") for rel in doc["files"]):       # the run's last request
        paths += ledger_files(tree, state_dir)
    return paths, same, left


def serve(tree, doc, state_dir=None):
    """One request on main: {files, head, why}. A push main refused, or a network that failed, is tried again on main as
    it then stands."""
    why = refusal(doc)
    if why:
        return dict(files=0, head=None, why="refused: " + why)
    for k in range(TRIES):
        if k:
            time.sleep(PAUSE_S)
        try:
            if not os.path.isdir(os.path.join(tree, ".git")):
                shutil.rmtree(tree, ignore_errors=True)
                states.clone(tree)
            else:
                states.git("-C", tree, "fetch", "-q", "--depth", "1", "origin", "main")
                states.git("-C", tree, "reset", "-q", "--hard", "FETCH_HEAD")
                states.git("-C", tree, "clean", "-q", "-fdx")
            paths, same, left = lay(tree, doc, state_dir)
            if paths:
                states.git("-C", tree, "add", "--", *paths)
                states.git("-C", tree, "commit", "-q", "-m", doc["message"], "--", *paths)
                states.git("-C", tree, "push", "-q", "origin", TO)
            why = "left off: " + " ".join(left) if left else None
            return dict(files=len(paths) + len(same), head=states.git("-C", tree, "rev-parse", "HEAD"), why=why)
        except ValueError as exc:
            return dict(files=0, head=None, why="refused: %s" % exc)
        except (subprocess.SubprocessError, OSError) as exc:
            said = (getattr(exc, "stderr", None) or "").strip().splitlines()
            why = "%s %s" % (exc.__class__.__name__, " ".join(said[:2])[:160])
    return dict(files=0, head=None, why=why)


def main():
    names, scratch, lost = sorted(common.spooled(common.PUSH_DIR, ".push")), None, 0
    for name in common.spooled(common.PUSH_DIR, ".done"):      # an answer whose run is gone
        path = os.path.join(common.PUSH_DIR, name)
        if time.time() - os.path.getmtime(path) > ANSWER_MAX_AGE_S:
            os.unlink(path)
    try:
        for name in names:
            path = os.path.join(common.PUSH_DIR, name)
            doc = {} if os.path.islink(path) else common.take(path)
            if os.path.lexists(path):
                os.unlink(path)                                # consumed before anything that can fail: no path unit loops
            scratch = scratch or tempfile.mkdtemp(prefix="crypto-push.", dir=states.SCRATCH)
            try:
                said = serve(os.path.join(scratch, "main"), doc)
            except Exception as exc:
                said = dict(files=0, head=None, why=exc.__class__.__name__)
            common.atomic_write(path[:-len(".push")] + ".done", said, mode=0o660)
            lost += not said["files"]
            common.log("crypto-push: %s files=%d why=%s" % (doc.get("message"), said["files"], said["why"] or "-"))
    finally:
        if scratch:
            shutil.rmtree(scratch, ignore_errors=True)
    return 1 if lost else 0


if __name__ == "__main__":
    sys.exit(main())
