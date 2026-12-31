#!/usr/bin/env python3
"""The run unit's program (TZ-54 B3, TZ-55 B2, TZ-56 B2, TZ-59 B1, TZ-60 B3, TZ-83, TZ-84, TZ-87, TZ-98, TZ-99, TZ-109): the
writer, the press, then one headless role-2 session, admitted when the host's available memory less
RESERVE_BYTES covers this unit's ceiling and its free swap covers this unit's swap
ceiling, or when the free swap covers both (TZ-98); the answer goes to the outbox. The run has its own user and its
own clone.

    run.py [--tree <dir>]          default /var/lib/cryptorun/crypto-auto
    run.py --limits                the unit's ExecStartPre=, as root: the finished sessions of this project ended
                                   (vps/cleanup.py, TZ-98), then this start's
                                   MemoryMax= and MemorySwapMax= (TZ-56 12.2); exits 0

The run's own Claude login is read from $CREDENTIALS_DIRECTORY and placed in the
environment of the claude child alone. Never prints the answer. Exit 0 answer
handed to the outbox · 1 no session answered: one notice names the cause, a refused login asks
crypto-login.service for a new one, and the press's own numbers follow (TZ-99)
· 75 not admitted (notice S6; SuccessExitStatus=75), or main's vps not installed (notice S31, TZ-104). A SIGTERM while
crypto-stop.service runs is the owner's stop (TZ-60 B3): logged, and no notice S7. An
answer whose day log did not reach origin/main is followed by notice S16 (TZ-84): its
cards are ones the card ledger never scores. TZ-87: the press (vps/press.py) writes the run's numbers into
analyst/press/ and they reach main before the session starts, so the session's tree is clean and the record precedes
the answer; after it, on origin/main, the session's usage and every closed trade the ledger holds that main does not
are committed beside them (contract section 2, rows press record and score record). TZ-109: this unit's user holds no
key, for the session's shell reads what that user reads: every file goes to main through common.hand_over(), the
session's own two -- the state and the day log -- taken from its tree once it has answered, committed there or not.
"""
import argparse
import json
import math
import os
import re
import signal
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cleanup  # noqa: E402
import common  # noqa: E402

ADMISSION_POLL_S = 30
# TZ-98: only a host whose swap is spent refuses now, and waiting does not empty it: the owner is told in five
# minutes, not in thirty.
ADMISSION_MAX_S = 300
EXIT_NOT_ADMITTED = 75
WRITER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "writer.py")
# TZ-87: the press, under its own ceiling inside this unit's; a press that fails or overruns starts the session anyway.
PRESS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "press.py")
PRESS_TIMEOUT_S = 600
PRESS_DIR = "analyst/press"
# TZ-104: the tree the deployer last installed, written by deploy.sh once install.sh has passed.
INSTALLED_TREE = os.path.join(common.STATE_DIR, "deployed-vps-tree")
STATE = "analyst/state.json"
DAY_LOG = re.compile(r"analyst/log/[^/]+\.md")
LOGIN_CREDENTIAL = "claude-oauth-token"   # TZ-55 B2.3: the run's own Claude login
LOGIN_ENV = "CLAUDE_CODE_OAUTH_TOKEN"
# TZ-55 B2.4: categorical fields of result.json for the second summary line; never `result`.
RESULT_CATEGORIES = ("subtype", "api_error_status", "terminal_reason", "stop_reason")
# TZ-83: one summary line per model id of result.json's modelUsage -- the run's own tokens by model.
MODEL_FIELDS = (("input", "inputTokens"), ("output", "outputTokens"), ("thinking", "thinkingTokens"),
                ("cache_read", "cacheReadInputTokens"), ("cache_creation", "cacheCreationInputTokens"),
                ("web_searches", "webSearchRequests"))
# TZ-63: the market answer's first line opens with this head (ANALYST-INSTRUCTIONS.md section 2,
# contract v28 section 4); a final message with no line opening with it is not an answer.
ANSWER_HEAD = "\u0412\u0440\u0435\u043c\u044f \u0430\u043d\u0430\u043b\u0438\u0437\u0430:"
ANSWER_MARKS = " \t*_#>"   # set aside before the head: indentation and markdown emphasis or heading

# TZ-54 §12.2, exactly: the production trigger verbatim, one appended sentence
# naming the contract (contract §4), nothing else. TZ-83: the sentence names Part A, the part
# contract §4b step 1 gives role 2, by the one command that prints it.
PROMPT = ("ANALYZE TODAY'S CRYPTO MARKET AND DETERMINE THE STRATEGY FOR ENTERING ALTCOINS "
          "ON BINANCE FUTURES.")
APPEND = ("Before anything else, run sed '/^# PART B/q' EXECUTOR-INSTRUCTIONS.md at the repository root "
          "and read what it prints, and nothing of that file below it: it is your contract, and the user "
          "message is a trigger from its \u00a74.")
MODEL  = "claude-opus-5-6"
# TZ-84: the trader back at high -- the first press at xhigh (TZ-83), 26.11.2026, spent 86 % of the owner's
# five-hour window, his report of that day; the pinned CLI lists the level for this model in its own catalog.
EFFORT = "high"
# TZ-84: the API's answer to an account whose window is spent; TZ-99: to a login it does not take.
LIMIT_STATUS = "429"
LOGIN_STATUS = "401"
# TZ-99: why the API refused, one word by the CLI's own sentence for it (2.1.355) -- the record keeps the word, never
# the sentence.
PLAN = "plan"
REASONS = (("revoked", "revoked"), ("has expired", "expired"), ("token is invalid", "invalid"),
           ("Invalid authentication credentials", "credentials"), ("subscription", PLAN))
# TZ-66: each alias a subagent call can name resolves to one full id in the session's environment. The Agent
# tool's per-call model outranks any agent definition (Claude Code docs, "Subagents", read 19.10.2026), and the
# methodology names the hunter's as `sonnet`; the sheriff runs on MODEL, the session's own.
# TZ-72: the hunter and the CLI's page reader on the current generation, and CLI_VERSION moves with it: a CLI older
# than its models runs them as unknown ids -- a 200 000-token window and 32 000 output tokens where a known id gets
# 1 000 000 and 128 000 (TZ-96, measured on 2.1.308 against 2.1.355).
HUNTER_MODEL = "claude-sonnet-5-6"
# TZ-67: the CLI's own helper model -- the one that reads every fetched page for the hunter -- named by
# TZ-66's A3 in every run since 09.10.2026 and pinned to that id; TZ-72 moves the pin; TZ-83 moves the page
# reader to Sonnet (the owner's proposal of 25.11.2026), so the haiku alias resolves to the hunter's id.
HELPER_MODEL = "claude-sonnet-5-6"
PINS = {"ANTHROPIC_DEFAULT_OPUS_MODEL": MODEL, "ANTHROPIC_DEFAULT_SONNET_MODEL": HUNTER_MODEL,
        "ANTHROPIC_DEFAULT_HAIKU_MODEL": HELPER_MODEL}
# TZ-96: a subagent whose call names no effort ran at the session's on 2.1.308 and falls to its model's own default,
# medium, on 2.1.355; the CLI's variable holds it at the session's, and a call that names a level keeps that level.
SUBAGENT_EFFORT = {"CLAUDE_CODE_SUBAGENT_EFFORT": EFFORT}
# TZ-72: the run's own Claude Code, which vps/install.sh fetches from npm's registry at this version and
# installs only where its SHA-256 is the one that script pins -- never the host's shared /usr/bin/claude.
CLI_VERSION = "2.1.355"
CLI = "/usr/local/libexec/crypto-auto/claude-code/" + CLI_VERSION + "/claude"
# TZ-109: a session can write its user's home, and the CLI read that home at the next start: settings with their hooks, a
# CLAUDE.md, MCP servers. From the repository's settings alone it reads none of the three, and what it sends from a clean
# home stays byte for byte the same (measured on 2.1.355).
CLAUDE = [CLI, "-p", PROMPT, "--setting-sources", "project",
          "--output-format", "json", "--model", MODEL, "--effort", EFFORT,
          "--allowedTools", "Bash Read Write Edit Glob Grep WebSearch WebFetch",
          "--append-system-prompt", APPEND]


def consume_requests():
    """Step 1, before anything that can fail, so a path unit cannot loop."""
    n = 0
    try:
        names = os.listdir(common.REQUESTS_DIR)
    except FileNotFoundError:
        return 0
    for name in names:
        if name.endswith(".req") and not name.startswith("."):
            try:
                os.unlink(os.path.join(common.REQUESTS_DIR, name))
                n += 1
            except FileNotFoundError:
                pass
    return n


def _own_cgroup():
    """This process's own cgroup path, relative to /sys/fs/cgroup."""
    with open("/proc/self/cgroup", encoding="utf-8") as fh:
        return fh.read().strip().splitlines()[-1].split("::", 1)[-1]


def _own_cgroup_limit(name):
    """One file of this unit's own cgroup: an int, the string `max`, or None when
    unreadable."""
    try:
        with open("/sys/fs/cgroup" + _own_cgroup() + "/" + name, encoding="utf-8") as fh:
            value = fh.read().strip()
        return value if value == "max" else int(value)
    except (OSError, ValueError, IndexError):
        return None


def own_memory_max():
    """This unit's memory.max from its cgroup: an int, `max`, or None when unreadable."""
    return _own_cgroup_limit("memory.max")


def own_swap_max():
    """This unit's memory.swap.max from its cgroup: an int, `max`, or None when unreadable."""
    return _own_cgroup_limit("memory.swap.max")


def _meminfo(key):
    with open("/proc/meminfo", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith(key + ":"):
                return int(line.split()[1]) * 1024
    raise RuntimeError("%s absent from /proc/meminfo" % key)


def mem_available():
    return _meminfo("MemAvailable")


def swap_free():
    return _meminfo("SwapFree")


def admissible(available, free_swap, ceiling, swap_ceiling):
    """TZ-56 B2.2 (12.2): MemAvailable less RESERVE_BYTES covers memory.max and,
    where memory.swap.max is a number above 0, SwapFree covers that number. A
    limit that is `max` or unreadable sets no condition.
    TZ-98: MemAvailable leaves out what an idle process holds and the kernel moves to swap for a run that needs the
    room, so it falls short only where SwapFree cannot take the whole budget, both numbers, either. Measured: TZ-54's
    D2 started at 65 216 512 bytes available, ungated, and completed in 605 s."""
    if isinstance(swap_ceiling, int) and swap_ceiling > 0 and free_swap < swap_ceiling:
        return False
    if isinstance(ceiling, int) and available - common.RESERVE_BYTES < ceiling:
        return isinstance(swap_ceiling, int) and free_swap >= ceiling + swap_ceiling
    return True


def admit(seen=None):
    """Step 2: wait until admissible(), polling every ADMISSION_POLL_S for at most ADMISSION_MAX_S.
    Returns (admitted, waited_s). `seen`, a dict, receives the limits admission
    read and the meminfo values of the poll that admitted, or of the last poll."""
    ceiling, swap_ceiling = own_memory_max(), own_swap_max()
    if seen is not None:
        seen.update(memory_max=ceiling, memory_swap_max=swap_ceiling)
    start = time.monotonic()
    while True:
        waited = int(time.monotonic() - start)
        available, free_swap = mem_available(), swap_free()
        if seen is not None:
            seen.update(mem_available=available, swap_free=free_swap)
        if admissible(available, free_swap, ceiling, swap_ceiling):
            return True, waited
        if waited + ADMISSION_POLL_S > ADMISSION_MAX_S:
            return False, waited
        time.sleep(ADMISSION_POLL_S)


def set_limits():
    """--limits, run as root by the unit's ExecStartPre= and doing nothing else:
    the finished sessions of this project ended first (TZ-98), so that their memory is the run's, then
    this start's MemoryMax= and MemorySwapMax= from the host at this instant
    (TZ-56 12.2), set on this unit for the runtime. Two log lines; always 0 — a
    failure leaves the pair already in force, and admission still holds the run
    to it. Reads no credential, consumes no request, touches no tree."""
    try:
        finished, open_ = cleanup.finished_sessions(time.time())
        common.log("crypto-run: sessions finished=%d ended=%d kept=%d"
                   % (len(finished), cleanup.end_sessions(finished), len(open_)))
    except Exception as exc:
        common.log("crypto-run: sessions not read %s" % exc.__class__.__name__)
    f = {"unit": "-", "mem_available": "-", "swap_free": "-", "budget": "-",
         "memory_max": "-", "memory_swap_max": "-", "set": "-"}
    try:
        f["unit"] = _own_cgroup().rstrip("/").rsplit("/", 1)[-1] or "-"
        f["mem_available"], f["swap_free"] = mem_available(), swap_free()
        f["budget"] = int(common.read_record()["budget_bytes"])
        f["memory_max"], f["memory_swap_max"] = common.start_limits(f["mem_available"], f["budget"])
        # A process outside a service (a session, a scope) sets nothing.
        if f["unit"].endswith(".service"):
            f["set"] = subprocess.run(["systemctl", "set-property", "--runtime", f["unit"],
                                       "MemoryMax=%d" % f["memory_max"],
                                       "MemorySwapMax=%d" % f["memory_swap_max"]]).returncode
    except Exception:
        pass
    common.log("crypto-run: limits unit=%(unit)s mem_available=%(mem_available)s swap_free=%(swap_free)s "
               "budget=%(budget)s memory_max=%(memory_max)s memory_swap_max=%(memory_swap_max)s set=%(set)s" % f)
    return 0


def git(tree, *args, capture=False):
    proc = subprocess.run(["git", "-C", tree] + list(args), capture_output=True, text=True)
    return proc.stdout if capture else proc.returncode


def prepare_tree(tree):
    """Step 3, in the run's own clone: no lock is shared with the deployer (TZ-55 B2.1)."""
    git(tree, "fetch", "-q", "origin", "main")
    for subject in git(tree, "log", "--format=%s", "origin/main..HEAD", capture=True).splitlines():
        common.log("crypto-run: commit absent from origin/main:", subject)
    git(tree, "reset", "-q", "--hard", "origin/main")
    git(tree, "clean", "-q", "-fdx")


def not_installed(tree):
    """main's vps tree where the deployer has not installed it -- its five-minute timer not yet run, or the tree
    refused unsigned or red -- else None (TZ-104). The press runs from the deployer's clone, the session from main:
    a press now would put an older program, or a refused one, under the newer text."""
    want = git(tree, "rev-parse", "-q", "--verify", "origin/main:vps", capture=True).strip()
    if not want:
        return None
    try:
        with open(INSTALLED_TREE, encoding="utf-8") as fh:
            return None if fh.read().strip() == want else want
    except OSError:
        return want


def day_logs(tree):
    """The day logs origin/main carries in the clone tree (ANALYST-INSTRUCTIONS.md section 12, TZ-84): the names
    under analyst/log/ ending in .md and not in .hunt.md."""
    names = git(tree, "ls-tree", "--name-only", "origin/main", "analyst/log/", capture=True).splitlines()
    return {n for n in names if n.endswith(".md") and not n.endswith(".hunt.md")}


def writer_env():
    """The writer's environment: this unit's, never carrying the Claude login."""
    return {k: v for k, v in os.environ.items() if k != LOGIN_ENV}


def claude_env():
    """The environment of the claude child alone: this unit's, the model pins and the
    subagents' effort over any value it carries (TZ-66, TZ-96), and the run's own Claude login read from
    $CREDENTIALS_DIRECTORY (TZ-55 B2.3). Raises common.CredentialMissing when the
    login is absent."""
    env = writer_env()
    env.update(PINS)
    env.update(SUBAGENT_EFFORT)
    env[LOGIN_ENV] = common.load_credential(LOGIN_CREDENTIAL)
    return env


def run_press(tree):
    """TZ-87: the press on the clone, as this unit's user and without the Claude login. Returns (exit, stem, s):
    the stem its line names, or None; any failure is logged and the session starts all the same."""
    start = time.monotonic()
    try:
        proc = subprocess.run([sys.executable, PRESS, "press", "--tree", tree], env=writer_env(), capture_output=True,
                              text=True, timeout=PRESS_TIMEOUT_S)
        out = proc.stdout.strip().splitlines()
        if out:
            common.log("crypto-run: " + out[-1])
        m = re.search(r"\bstem=(\S+)", out[-1]) if out else None
        return proc.returncode, (m.group(1) if m else None), round(time.monotonic() - start, 1)
    except (OSError, subprocess.SubprocessError) as exc:
        common.log("crypto-run: press failed %s" % exc.__class__.__name__)
        return "-", None, round(time.monotonic() - start, 1)


def press_record(tree, stem):
    """TZ-99: the press's record as it was written, or None -- read before it is published, because a record git did not
    take leaves the tree (publish_press) and a session can leave the tree changed."""
    try:
        with open(os.path.join(tree, PRESS_DIR, stem + ".json"), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, TypeError, ValueError):
        return None


def refusal(doc):
    """TZ-99: (status, why) of a session's result -- the API's HTTP status, `-` where the result names none, and the word
    of the reason where it refused the login or the subscription."""
    status, text = category(doc.get("api_error_status")), str(doc.get("result"))
    return status, next((word for mark, word in REASONS if status in (LOGIN_STATUS, "403") and mark in text), "-")


def notice_of(status, why):
    """TZ-99: the notice that names why no session answered."""
    if status == LOGIN_STATUS:
        return common.S18
    if status == LIMIT_STATUS:
        return common.S17
    if why == PLAN:
        return common.S19
    return common.S20 if re.fullmatch(r"5\d\d", status) else common.S7


def tell(record, status, why):
    """TZ-99: what the owner reads where no session answered: the cause by its name, then the numbers of the press's
    record (press.digest()). A refused login asks for a new one at once: crypto-login.service sends him its link."""
    text = notice_of(status, why)
    if status == LOGIN_STATUS:
        try:
            common.request_login("run", why)
        except OSError as exc:
            common.log("crypto-run: no login asked for %s" % exc.__class__.__name__)
            text = common.S7
    common.write_outbox("notice", text)
    if record is not None:
        try:
            import press
            own = press.digest(record)
            if own:
                common.write_outbox("notice", own)
        except Exception as exc:
            common.log("crypto-run: no digest %s" % exc.__class__.__name__)


def usage_record(stem, line, doc, extra, press_exit, press_s):
    """TZ-87: what the session spent, the run's own record of it: turns, time, tokens by model and cost."""
    by_model = doc.get("modelUsage") if isinstance(doc.get("modelUsage"), dict) else {}
    models = {}
    for model_id in sorted(by_model):
        entry = by_model[model_id] if isinstance(by_model[model_id], dict) else {}
        models[category(model_id)] = dict({name: entry.get(key) if isinstance(entry.get(key), int) else None
                                           for name, key in MODEL_FIELDS},
                                          cost_usd=entry.get("costUSD") if finite(entry.get("costUSD")) != "-" else None)
    tokens = doc.get("usage") if isinstance(doc.get("usage"), dict) else {}
    return {"v": 1, "k": "usage", "stem": stem, "ts": common.utc_now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "model": MODEL, "effort": EFFORT, "press_exit": press_exit, "press_s": press_s,
            "writer_exit": line["writer_exit"], "claude_exit": line["claude_exit"], "is_error": line["is_error"] == "true",
            "num_turns": doc.get("num_turns"), "duration_ms": doc.get("duration_ms"),
            "answer_chars": line["answer_chars"], "log": line["log"],
            "input_tokens": tokens.get("input_tokens"), "output_tokens": tokens.get("output_tokens"),
            "cache_read_tokens": tokens.get("cache_read_input_tokens"),
            "cache_creation_tokens": tokens.get("cache_creation_input_tokens"),
            "cost_usd": doc.get("total_cost_usd") if finite(doc.get("total_cost_usd")) != "-" else None,
            "models": models, "subtype": extra.get("subtype"), "api_error_status": extra.get("api_error_status"),
            "why": extra.get("why"), "login": common.read_login(), "units": common.read_json(common.HEALTH_JSON)}


def publish_press(tree, stem):
    """TZ-87: the press's record and brief on main before the session: `yes`, `no`, or `-` with no stem."""
    if not stem:
        return "-"
    paths = [p for p in (os.path.join(PRESS_DIR, stem + ext) for ext in (".json", ".md"))
             if os.path.exists(os.path.join(tree, p))]
    if not paths:
        return "-"
    handed, pushed = common.hand_over(tree, paths, "analyst: press %s" % stem)
    if not handed:
        # The session starts on a clean tree (contract section 4b step 2): a record nobody took leaves it, and the
        # session presses in its own read (methodology section 15). One main refused has left it already.
        for rel in paths:
            os.remove(os.path.join(tree, rel))
    return "yes" if pushed else "no"


def session_files(tree, base):
    """What the session changed since the commit of main it stood on, committed or not (TZ-109), and may leave there: the
    state, and each new file of the day log. Whatever else it changed is named in the journal and stays here."""
    moved = set(git(tree, "diff", "--name-only", base, capture=True).splitlines())
    moved |= set(git(tree, "ls-files", "--others", "--exclude-standard", capture=True).splitlines())
    held = set(git(tree, "ls-tree", "-r", "--name-only", base, "analyst/log/", capture=True).splitlines())
    mine = sorted(rel for rel in moved if os.path.isfile(os.path.join(tree, rel))
                  and (rel == STATE or DAY_LOG.fullmatch(rel) and rel not in held))
    other = sorted(moved - set(mine))
    if other:
        common.log("crypto-run: left off main, not the session's to write: %d %s" % (len(other), " ".join(other)[:300]))
    return mine


def publish_session(tree, stem):
    """The session's files on main (contract section 4b step 8): `yes` where the day log is among them, else `no`. The
    state goes with the version of main it replaces, so that it never overwrites another run's."""
    base = git(tree, "merge-base", "HEAD", "origin/main", capture=True).strip()
    mine = session_files(tree, base)
    logs = [rel for rel in mine if rel != STATE]
    if not logs:
        return "no"
    was = git(tree, "rev-parse", "-q", "--verify", base + ":" + STATE, capture=True).strip()
    named = stem or os.path.basename(min(logs, key=len))[:-len(".md")]
    return "yes" if common.hand_over(tree, mine, "analyst: %s" % named, {STATE: was} if was else None)[1] else "no"


def publish_record(tree, stem, record):
    """TZ-87: the usage, with the ledger's new trades beside it, one commit on main (contract section 8). Returns the
    count of that commit's files, or `-` when none reached main."""
    usage = os.path.join(PRESS_DIR, stem + "-usage.json")
    os.makedirs(os.path.join(tree, PRESS_DIR), exist_ok=True)
    common.atomic_write(os.path.join(tree, usage), record, mode=0o644)
    return common.hand_over(tree, [usage], "analyst: usage %s" % stem)[1] or "-"


def record_stem(stem, new_logs, now):
    """TZ-87: the stem the usage is filed under -- the press's; else that of the day log the session landed; else the
    run's own moment -- so that every session's spend reaches main."""
    if stem:
        return stem
    logs = sorted(os.path.basename(name)[:-len(".md")] for name in new_logs)
    return logs[0] if logs else "run-" + now.strftime("%Y%m%dT%H%M%SZ")


def record_run(tree, stem, logs_before, record_of):
    """TZ-87: after the session, the clone back on origin/main -- a commit the session failed to push is logged and
    left behind, never carried (prepare_tree) -- then the usage and the ledger's new trades committed on it."""
    prepare_tree(tree)
    filed = record_stem(stem, day_logs(tree) - logs_before, common.utc_now())
    return publish_record(tree, filed, record_of(filed))


def is_answer(result):
    """TZ-63: True when result is a market answer -- a string with a line that opens with
    ANSWER_HEAD once leading whitespace and markdown marks are set aside. A status, a plan,
    a one-line refusal or an empty string is not an answer, and the run never delivers one."""
    if not isinstance(result, str):
        return False
    return any(line.lstrip(ANSWER_MARKS).startswith(ANSWER_HEAD) for line in result.splitlines())


def category(value):
    """A categorical result.json field as one token for the summary line."""
    if value is None or value == "":
        return "-"
    return re.sub(r"[^A-Za-z0-9_.:-]", "_", str(value))[:64]


def limit_text(value):
    """A cgroup limit for the summary line: the number, `max`, or `-` when unreadable."""
    return "-" if value is None else str(value)


def integer(value):
    """An integer for the summary line, `-` otherwise."""
    return str(value) if isinstance(value, int) and not isinstance(value, bool) else "-"


def finite(value):
    """A finite number for the summary line, `-` otherwise."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return "-"
    return str(value)


def main(argv=None):
    parser = argparse.ArgumentParser(description="one headless analysis run")
    parser.add_argument("--tree", default=common.RUN_TREE)
    parser.add_argument("--limits", action="store_true", help="set this start's limits and exit 0")
    args = parser.parse_args(argv)
    if args.limits:
        return set_limits()
    tree = os.path.abspath(args.tree)
    line = {"requests": 0, "admitted": "no", "waited_s": 0, "writer_exit": "-", "claude_exit": "-",
            "is_error": "true", "num_turns": 0, "duration_ms": 0, "denials": 0, "answer_chars": 0, "log": "-",
            "press_exit": "-", "press_pushed": "-", "record": "-"}
    extra = {"models": "-", "unpinned": "-", "denied_tools": "-", "why": "-"}
    extra.update((name, "-") for name in RESULT_CATEGORIES)
    # TZ-56 12.4: the limits the run ran under, its peaks and its token usage.
    seen = {"memory_max": None, "memory_swap_max": None, "mem_available": "-", "swap_free": "-"}
    usage = {"input_tokens": "-", "output_tokens": "-", "cache_read_tokens": "-",
             "cache_creation_tokens": "-", "cost_usd": "-"}
    in_session = {"on": False, "notified": False}
    per_model = []

    def summary():
        common.log("crypto-run: requests=%(requests)s admitted=%(admitted)s waited_s=%(waited_s)s "
                   "writer_exit=%(writer_exit)s claude_exit=%(claude_exit)s is_error=%(is_error)s "
                   "num_turns=%(num_turns)s duration_ms=%(duration_ms)s denials=%(denials)s "
                   "answer_chars=%(answer_chars)s log=%(log)s" % line)
        # Model ids, denied tool names and result.json's categorical fields (TZ-54 §14,
        # TZ-55 B2.4); never the answer.
        common.log("crypto-run: models=%(models)s unpinned=%(unpinned)s denied_tools=%(denied_tools)s "
                   "subtype=%(subtype)s api_error_status=%(api_error_status)s terminal_reason=%(terminal_reason)s "
                   "stop_reason=%(stop_reason)s" % extra)
        # TZ-56 12.4, every path; never `result`.
        common.log("crypto-run: memory_max=%s memory_swap_max=%s mem_available=%s swap_free=%s memory_peak=%s "
                   "memory_swap_peak=%s input_tokens=%s output_tokens=%s cache_read_tokens=%s "
                   "cache_creation_tokens=%s cost_usd=%s"
                   % (limit_text(seen["memory_max"]), limit_text(seen["memory_swap_max"]), seen["mem_available"],
                      seen["swap_free"], integer(_own_cgroup_limit("memory.peak")),
                      integer(_own_cgroup_limit("memory.swap.peak")), usage["input_tokens"],
                      usage["output_tokens"], usage["cache_read_tokens"], usage["cache_creation_tokens"],
                      usage["cost_usd"]))
        # TZ-83: the tokens of each model the session and its subagents ran on.
        for entry in per_model:
            common.log(entry)
        # TZ-87: the press and the record it left on main.
        common.log("crypto-run: press_exit=%(press_exit)s press_pushed=%(press_pushed)s record=%(record)s" % line)
        common.log("crypto-run: why=%s" % extra["why"])

    def on_term(signum, frame):
        if os.path.exists(common.STOP_ACTIVE):
            common.log("crypto-run: stopped by the owner")
        elif in_session["on"] and not in_session["notified"]:
            in_session["notified"] = True
            common.write_outbox("notice", common.S7)
        summary()
        sys.exit(128 + signum)

    signal.signal(signal.SIGTERM, on_term)

    line["requests"] = consume_requests()
    admitted, waited = admit(seen)
    line["admitted"], line["waited_s"] = ("yes" if admitted else "no"), waited
    if not admitted:
        common.write_outbox("notice", common.S6)
        summary()
        return EXIT_NOT_ADMITTED

    prepare_tree(tree)
    behind = not_installed(tree)
    if behind:
        common.log("crypto-run: vps tree %s is not installed, no press and no session" % behind)
        common.write_outbox("notice", common.S31)
        summary()
        return EXIT_NOT_ADMITTED
    logs_before = day_logs(tree)
    line["writer_exit"] = subprocess.run([sys.executable, WRITER, "--tree", tree], env=writer_env()).returncode
    line["press_exit"], stem, press_s = run_press(tree)
    record = press_record(tree, stem)
    try:
        line["press_pushed"] = publish_press(tree, stem)
    except Exception as exc:
        common.log("crypto-run: press record not published %s" % exc.__class__.__name__)

    runtime_dir = os.environ.get("RUNTIME_DIRECTORY") or tempfile.mkdtemp(prefix="crypto-run.")
    result_path = os.path.join(runtime_dir, "result.json")
    absent = False
    try:
        env = claude_env()
    except common.CredentialMissing:
        env, absent = None, True
        common.log("crypto-run: credential %s absent, no session started" % LOGIN_CREDENTIAL)
    # TZ-72: a CLI the deployer has not put in place is a session that never starts, told as one, never a
    # traceback.
    if env is not None and not os.access(CLAUDE[0], os.X_OK):
        env = None
        common.log("crypto-run: %s not executable, no session started" % CLAUDE[0])
    in_session["on"] = True
    if env is not None:
        with open(result_path, "wb") as out:
            line["claude_exit"] = subprocess.run(CLAUDE, cwd=tree, stdin=subprocess.DEVNULL, stdout=out,
                                                 env=env).returncode
    in_session["on"] = False
    env = None

    try:
        with open(result_path, encoding="utf-8") as fh:
            doc = json.load(fh)
        if not isinstance(doc, dict):
            doc = {}
    except (OSError, ValueError):
        doc = {}
    result = doc.get("result")
    is_error = doc.get("is_error") is not False
    denials = doc.get("permission_denials") or []
    line["is_error"] = "true" if is_error else "false"
    line["num_turns"] = doc.get("num_turns", 0)
    line["duration_ms"] = doc.get("duration_ms", 0)
    line["denials"] = len(denials)
    used = sorted(doc.get("modelUsage") or {})
    extra["models"] = ",".join(used) or "-"
    by_model = doc.get("modelUsage") if isinstance(doc.get("modelUsage"), dict) else {}
    for model_id in used:
        entry = by_model.get(model_id) if isinstance(by_model.get(model_id), dict) else {}
        per_model.append("crypto-run: usage model=%s %s cost_usd=%s" % (
            category(model_id), " ".join("%s=%s" % (name, integer(entry.get(key))) for name, key in MODEL_FIELDS),
            finite(entry.get("costUSD"))))
    extra["unpinned"] = ",".join(m for m in used if m not in PINS.values()) or "-"
    extra["denied_tools"] = ",".join(sorted({str(d.get("tool_name")) for d in denials if isinstance(d, dict)})) or "-"
    for name in RESULT_CATEGORIES:
        extra[name] = category(doc.get(name))
    status, extra["why"] = (LOGIN_STATUS, "absent") if absent else refusal(doc)
    tokens = doc.get("usage") if isinstance(doc.get("usage"), dict) else {}
    for field, key in (("input_tokens", "input_tokens"), ("output_tokens", "output_tokens"),
                       ("cache_read_tokens", "cache_read_input_tokens"),
                       ("cache_creation_tokens", "cache_creation_input_tokens")):
        usage[field] = integer(tokens.get(key))
    usage["cost_usd"] = finite(doc.get("total_cost_usd"))
    answered = (not is_error) and is_answer(result)
    if not is_error and isinstance(result, str) and result.strip() != "" and not answered:
        common.log("crypto-run: final message is not an answer chars=%d" % len(result))
    if answered:
        common.write_outbox("answer", result)
        line["answer_chars"] = len(result)
        # TZ-84: the day log on main is the record's one source of this answer's cards.
        line["log"] = publish_session(tree, stem)
        if line["log"] == "no":
            common.write_outbox("notice", common.S16)
    else:
        tell(record, status, extra["why"])
    # TZ-87: what the session spent and the ledger's new trades reach main, on origin/main; never the answer.
    try:
        line["record"] = record_run(tree, stem, logs_before,
                                    lambda filed: usage_record(filed, line, doc, extra, line["press_exit"], press_s))
    except Exception as exc:
        common.log("crypto-run: record not published %s" % exc.__class__.__name__)

    # Step 7: the run's own scratch.
    git(tree, "clean", "-q", "-fdx")
    git(tree, "checkout", "-q", "--", ".")
    summary()
    return 0 if answered else 1


if __name__ == "__main__":
    sys.exit(main())
