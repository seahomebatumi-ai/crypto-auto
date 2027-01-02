#!/usr/bin/env python3
"""Retention of run records and the spool (TZ-54 B7, TZ-55 B6), and the end of finished sessions (TZ-98).

    cleanup.py [--dry-run]

Removes exactly: the run unit's own record directory's old entries under the run user's
/var/lib/cryptorun/.claude/projects/, the spools' -- whatever stands in them, a .dead file and what
common.spooled() set aside included (TZ-112) -- and announcements.jsonl. No other
directory under any .claude/ and no clone. --dry-run prints what would be
removed or ended and does neither.

TZ-98: a Claude Code session opened from the owner's phone is a process its remote-control server keeps for good:
Claude Code ends none by itself (anthropics/claude-code issue 93549), and on 01.10.2026 this host held seven of them,
the oldest six days old. finished_sessions() names the ones of this project that are done, end_sessions() sends each
SIGTERM: daily from here, and before every run from run.py --limits. Nothing is lost -- the conversation is on disk,
and a message sent to it starts it again.
"""
import argparse
import json
import os
import re
import shutil
import signal
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

# The directory the headless run of crypto-run.service creates as cryptorun (TZ-55 E4:
# the directory TZ-55 D2's reading named).
RUN_RECORDS = "/var/lib/cryptorun/.claude/projects/-var-lib-cryptorun-crypto-auto"
# [Architect's decision: about 20 runs, two weeks]
KEEP_NEWEST = 40
KEEP_AGE_S = 14 * 86400
OUTBOX_MAX_AGE_S = 7 * 86400
REQUEST_MAX_AGE_S = 86400
ANNOUNCEMENT_MAX_AGE_MS = 30 * 86400 * 1000
ANNOUNCEMENTS = os.path.join(common.STATE_DIR, "announcements.jsonl")
# TZ-98: the owner's clone, where every session of this project works, in it or in a worktree under it; the records
# Claude Code writes of them, one directory per working directory; and the silence after which a session is done.
SESSION_ROOT = "/root/crypto-auto"
SESSION_RECORDS = "/root/.claude/projects"
SESSION_IDLE_S = 3600
SESSION_WAIT_S = 10
PROC = "/proc"


def select_records(entries, now):
    """entries: (name, mtime). Kept while among the newest KEEP_NEWEST by mtime
    AND younger than KEEP_AGE_S. Returns (kept, removed), each sorted by name."""
    newest = sorted(entries, key=lambda e: e[1], reverse=True)
    kept = {name for rank, (name, mtime) in enumerate(newest) if rank < KEEP_NEWEST and now - mtime < KEEP_AGE_S}
    return sorted(kept), sorted(name for name, _ in entries if name not in kept)


def remove(path, dry_run):
    print(("cleanup: would remove %s" if dry_run else "cleanup: remove %s") % ascii(path)[1:-1], flush=True)
    if dry_run:
        return
    try:
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.unlink(path)
    except (OSError, RecursionError) as exc:      # one that cannot go never keeps the rest
        print("cleanup: %s stays (%s)" % (ascii(path)[1:-1], exc.__class__.__name__), flush=True)


def old_entries(directory, max_age_s, now):
    """Whatever a spool has held longer than max_age_s. None of them has a directory of its own."""
    try:
        names = sorted(os.listdir(directory))
    except FileNotFoundError:
        return []
    out = []
    for name in names:
        path = os.path.join(directory, name)
        try:
            if now - os.lstat(path).st_mtime > max_age_s:
                out.append(path)
        except FileNotFoundError:
            pass
    return out


def trim_announcements(path, now_ms, dry_run):
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except FileNotFoundError:
        return 0
    keep, dropped = [], 0
    for line in lines:
        try:
            published = json.loads(line).get("publishDate")
        except (ValueError, AttributeError):
            published = None
        if isinstance(published, int) and now_ms - published > ANNOUNCEMENT_MAX_AGE_MS:
            dropped += 1
        else:
            keep.append(line)
    if dropped and not dry_run:
        common.atomic_write(path, "".join(line + "\n" for line in keep))
    return dropped


def _stat(pid, proc):
    """(parent pid, start time) of a process, or None once it is gone or only waits for its parent to notice."""
    try:
        with open(os.path.join(proc, str(pid), "stat"), encoding="utf-8", errors="replace") as fh:
            fields = fh.read().rsplit(")", 1)[1].split()
        return None if fields[0] in ("Z", "X") else (int(fields[1]), int(fields[19]))
    except (OSError, IndexError, ValueError):
        return None


def _link(pid, name, proc):
    """A process's `exe` or `cwd`, without the mark the kernel puts on a path since removed; "" when unreadable."""
    try:
        path = os.readlink(os.path.join(proc, str(pid), name))
    except OSError:
        return ""
    return path[:-len(" (deleted)")] if path.endswith(" (deleted)") else path


def _is_claude(exe):
    return "/claude-code/" in exe or "/claude/versions/" in exe or os.path.basename(exe) in ("claude", "claude.exe")


def _last_record(cwd, records):
    """The newest write among the records Claude Code keeps for a working directory, or None when it has none."""
    newest = None
    for top, _, names in os.walk(os.path.join(records, re.sub(r"[^A-Za-z0-9]", "-", cwd))):
        for name in names:
            try:
                written = os.path.getmtime(os.path.join(top, name))
            except OSError:
                continue
            newest = written if newest is None else max(newest, written)
    return newest


def finished_sessions(now, proc=PROC, root=SESSION_ROOT, records=SESSION_RECORDS):
    """(finished, kept), each [(pid, start time)]: the sessions a remote-control server holds for this project -- a
    Claude Code process whose parent is one too, its directory root or below it. Finished is one with no process of
    its own at work and no record written for SESSION_IDLE_S; one whose records are not found is kept. The server, a
    session in the owner's own terminal and another project's are neither."""
    table = {int(name): _stat(name, proc) for name in os.listdir(proc) if name.isdigit()}
    table = {pid: seen for pid, seen in table.items() if seen is not None}
    claude = {pid for pid in table if _is_claude(_link(pid, "exe", proc))}
    at_work = {parent for parent, _ in table.values()}
    finished, kept = [], []
    for pid in sorted(claude):
        parent, start = table[pid]
        cwd = _link(pid, "cwd", proc)
        if parent not in claude or not (cwd == root or cwd.startswith(root + "/")):
            continue
        last = _last_record(cwd, records)
        done = pid not in at_work and last is not None and now - last > SESSION_IDLE_S
        (finished if done else kept).append((pid, start))
    return finished, kept


def end_sessions(found, proc=PROC, kill=os.kill, wait_s=SESSION_WAIT_S):
    """SIGTERM to each (pid, start time) that is still that process, then a wait for them to leave; how many left."""
    def there():
        return [(pid, start) for pid, start in found if (_stat(pid, proc) or (0, None))[1] == start]
    asked = there()
    for pid, _ in asked:
        try:
            kill(pid, signal.SIGTERM)
        except OSError:
            pass
    deadline = time.monotonic() + wait_s
    while there() and time.monotonic() < deadline:
        time.sleep(0.2)
    return len(asked) - len(there())


def main(argv=None):
    parser = argparse.ArgumentParser(description="retention of run records and spool, and the end of finished sessions")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    now = time.time()
    kept = removed = 0
    if os.path.isdir(RUN_RECORDS):
        entries = [(name, os.lstat(os.path.join(RUN_RECORDS, name)).st_mtime) for name in os.listdir(RUN_RECORDS)]
        keep, drop = select_records(entries, now)
        kept, removed = len(keep), len(drop)
        for name in drop:
            remove(os.path.join(RUN_RECORDS, name), args.dry_run)
    outbox = [path for spool in (common.OUTBOX_DIR, common.COPY_OUTBOX) for path in old_entries(spool, OUTBOX_MAX_AGE_S, now)]
    requests = [path for spool in (common.REQUESTS_DIR, common.STOP_DIR, common.LOGIN_DIR, common.PUSH_DIR)
                for path in old_entries(spool, REQUEST_MAX_AGE_S, now)]
    for path in outbox + requests:
        remove(path, args.dry_run)
    trimmed = trim_announcements(ANNOUNCEMENTS, int(now * 1000), args.dry_run)
    finished, open_ = finished_sessions(now)
    ended = 0 if args.dry_run else end_sessions(finished)
    print("cleanup: run_records kept=%d removed=%d outbox_removed=%d requests_removed=%d "
          "announcements_removed=%d sessions_finished=%d sessions_ended=%d sessions_kept=%d dry_run=%s"
          % (kept, removed, len(outbox), len(requests), trimmed, len(finished), ended, len(open_),
             "yes" if args.dry_run else "no"), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
