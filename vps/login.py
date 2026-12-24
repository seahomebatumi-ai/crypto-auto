#!/usr/bin/env python3
"""The analysis run's Claude login (TZ-99): renewed from the owner's chat, and watched at no token.

    login.py            crypto-login.service, root, started by a .start file of the bot or of a refused run: one login.
                        The run's own CLI runs `claude setup-token` on a pseudo-terminal as the run's user; its link
                        goes to the owner, the code he sends back goes to it, and the token it prints goes to the
                        credential file once the API has not refused it. The login it replaces stands until then
    login.py --check    crypto-login-check.service: whether the API still takes the stored login; a refusal is told
                        once, and login.json keeps the last time the login was taken and the first it was refused

No value is printed or logged: the code is single-use and bound to this program's own link, and the token goes from
the command's screen to its file. The check names a model that does not exist: the API judges the login before the
model, so a dead login answers 401, a live one 404, no model runs and no limit moves; a 401 is asked once more with
a real model before the owner hears of it.
Exit 0 renewed, or checked - 1 not renewed - 2 a wrong argument.
"""
import argparse
import fcntl
import json
import os
import pty
import re
import select
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import termios
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import run  # noqa: E402

CREDENTIAL = os.path.join(common.CREDENTIALS_ROOT, run.LOGIN_CREDENTIAL)
RUN_USER = "cryptorun"                    # the CLI never runs as root (contract section 7 item 6)
NO_MODEL = "claude-login-check"           # no model has this id
LINK_S, CODE_S, TOKEN_S, ASK_S = 90, 900, 60, 180
COLUMNS = 1000                            # a narrower terminal breaks the link and the token across lines
# What the CLI draws between words is a control sequence, so each one reads as a space and none is dropped: dropped,
# the word after the token joins it (TZ-73's report, C2).
SEQUENCE = re.compile(rb"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-?]*[ -/]*[@-~]|\x1b.", re.S)
LINK = re.compile(rb"(https://\S+/oauth/authorize\?\S*\bstate=([A-Za-z0-9_-]+))\s")
TOKEN = re.compile(rb"(sk-ant-oat01-[A-Za-z0-9_-]{60,})\s")
REFUSED = re.compile(rb"OAuth\s+error")
CLI_ENV = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "LANG": "C.UTF-8",
           "TERM": "xterm-256color", "BROWSER": "/bin/false", "DISABLE_AUTOUPDATER": "1",
           "CLAUDE_CODE_FULL_SIGN_IN_LINK": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
           "CLAUDE_CODE_DISABLE_BACKGROUND_TASKS": "1"}


def iso(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def as_run_user():
    """Popen's arguments that make the CLI the run's user, or none where this program is not root."""
    return dict(user=RUN_USER, group=RUN_USER, extra_groups=[]) if RUN_USER and os.geteuid() == 0 else {}


def scratch():
    """A home of the CLI's own under this unit's runtime directory, gone with it."""
    home = tempfile.mkdtemp(prefix="home.", dir=os.environ.get("RUNTIME_DIRECTORY") or None)
    if as_run_user():
        shutil.chown(home, RUN_USER, RUN_USER)
    return home


# ------------------------------------------------------------------ whether the API takes a login

def ask(token):
    """(verdict, why) of the API on a login: taken, refused with the word of its reason, or unknown -- an answer that
    is neither, a busy server among them."""
    why = "-"
    for model in (NO_MODEL, run.HUNTER_MODEL):
        home = scratch()
        try:
            out = subprocess.run([run.CLI, "-p", "ok", "--output-format", "json", "--max-turns", "1", "--model", model],
                                 cwd=home, env=dict(CLI_ENV, HOME=home, **{run.LOGIN_ENV: token}),
                                 stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 timeout=ASK_S, **as_run_user()).stdout
            doc = json.loads(out)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            return "unknown", exc.__class__.__name__
        finally:
            shutil.rmtree(home, ignore_errors=True)
        status, why = run.refusal(doc)
        if (status == "404" and model == NO_MODEL) or doc.get("is_error") is False:
            return "taken", "-"
        if status != run.LOGIN_STATUS and why != run.PLAN:
            return "unknown", status
    return "refused", why


def record(**fields):
    """login.json brought up to date for the login the credential file holds: `born` is that file's time, and a new
    birth starts a new record. A field given None leaves it. Returns the record."""
    born = iso(os.stat(CREDENTIAL).st_mtime) if os.path.exists(CREDENTIAL) else "-"
    doc = common.read_login()
    if doc.get("born") != born:
        doc = {"k": "login", "born": born}
    for name, value in fields.items():
        if value is None:
            doc.pop(name, None)
        else:
            doc[name] = value
    common.atomic_write(common.LOGIN_JSON, doc, mode=0o644)
    return doc


def check():
    """The stored login asked once; a login first refused is told to the owner once."""
    if common.run_active() or common.login_active():
        common.log("crypto-login: check skipped, a run or a login is under way")
        return 0
    verdict, why = ask(common.load_credential(run.LOGIN_CREDENTIAL))
    now = iso(time.time())
    if verdict == "taken":
        doc = record(taken=now, refused=None, why=None)
    elif verdict == "refused":
        doc = record()
        if "refused" not in doc:
            common.write_outbox("notice", common.S19 if why == run.PLAN else common.S29)
            doc = record(refused=now, why=why)
    else:
        doc = record()
    common.log("crypto-login: check verdict=%s why=%s born=%s taken=%s refused=%s"
               % (verdict, why, doc["born"], doc.get("taken", "-"), doc.get("refused", "-")))
    return 0


# ------------------------------------------------------------------ a new login

def requests():
    """The .start files consumed, so that the path unit cannot loop: how many there were, and the word of the refusal
    a run left in one of them."""
    n, why = 0, None
    for name in sorted(common.spooled(common.LOGIN_DIR, ".start")):
        doc = common.take(os.path.join(common.LOGIN_DIR, name))
        n, why = n + 1, doc.get("why") or why
    return n, why


class Cli:
    """`claude setup-token` on a pseudo-terminal; what it drew is read as text, never shown."""

    def __init__(self):
        self.home, self.drawn = scratch(), b""
        self.master, slave = pty.openpty()
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 50, COLUMNS, 0, 0))
        try:
            self.proc = subprocess.Popen([run.CLI, "setup-token"], cwd=self.home, env=dict(CLI_ENV, HOME=self.home),
                                         stdin=slave, stdout=slave, stderr=slave, start_new_session=True,
                                         **as_run_user())
        finally:
            os.close(slave)

    def text(self):
        return SEQUENCE.sub(b" ", self.drawn) + (b"\n" if self.proc.poll() is not None else b"")

    def until(self, patterns, seconds):
        """The first match of one of the patterns in what the CLI draws, or None once it left or the time is up."""
        deadline, gone = time.monotonic() + seconds, False
        while True:
            for pattern in patterns:
                found = pattern.search(self.text())
                if found:
                    return found
            if gone or time.monotonic() > deadline:
                return None
            if select.select([self.master], [], [], 0.2)[0]:
                try:
                    self.drawn += os.read(self.master, 65536)
                except OSError:
                    gone = True
            else:
                gone = self.proc.poll() is not None

    def type(self, text):
        os.write(self.master, text.encode("ascii"))
        time.sleep(0.5)                    # the CLI takes text and its Enter in one write for a paste
        os.write(self.master, b"\r")
        self.drawn = b""

    def close(self):
        for sig in (signal.SIGTERM, signal.SIGKILL):
            if self.proc.poll() is None:
                try:
                    os.killpg(self.proc.pid, sig)
                    self.proc.wait(5)
                except (OSError, subprocess.SubprocessError):
                    pass
        os.close(self.master)
        self.drawn = b""
        shutil.rmtree(self.home, ignore_errors=True)


def owner_code(state):
    """The code the owner sends for this link, `again` where he asked for a new link, or None once CODE_S is over. A
    text that is not this link's code is answered and waited past."""
    deadline = time.monotonic() + CODE_S
    while time.monotonic() < deadline:
        if common.spooled(common.LOGIN_DIR, ".start"):
            return "again"
        for name in sorted(common.spooled(common.LOGIN_DIR, ".code")):
            code = str(common.take(os.path.join(common.LOGIN_DIR, name)).get("code"))
            if re.fullmatch(r"[A-Za-z0-9_-]+#" + re.escape(state), code):
                return code
            common.write_outbox("notice", common.S24)
        time.sleep(1)
    return None


def place(token):
    """The credential file replaced in one rename; a write that fails leaves the login that stood."""
    new = CREDENTIAL + ".new"
    try:
        with os.fdopen(os.open(new, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as fh:
            fh.write(token)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(new, CREDENTIAL)
    except BaseException:
        if os.path.exists(new):
            os.unlink(new)
        raise


def renew():
    """One link, one code, one login: (the notice, the log's word), or None where the owner asked for a new link."""
    for name in common.spooled(common.LOGIN_DIR, ".code"):       # sent for an earlier link
        common.take(os.path.join(common.LOGIN_DIR, name))
    cli = Cli()
    try:
        link = cli.until([LINK], LINK_S)
        if link is None:
            return common.S28, "no-link"
        common.write_outbox("notice", common.S22.format(url=link.group(1).decode("ascii")))
        code = owner_code(link.group(2).decode("ascii"))
        if code == "again":
            return None
        if code is None:
            return common.S26, "no-code"
        cli.type(code)
        found = cli.until([TOKEN, REFUSED], TOKEN_S)
        if found is None or found.re is REFUSED:
            return common.S25, "code-refused" if found else "no-token"
        token = found.group(1)
    finally:
        cli.close()
    common.remember_secret(token.decode("ascii"))
    verdict, why = ask(token.decode("ascii"))
    if verdict == "refused":
        return (common.S19 if why == run.PLAN else common.S28), "refused-" + why
    place(token)
    record(taken=iso(time.time()) if verdict == "taken" else None)
    return common.S27, "renewed-" + verdict


def main(argv=None):
    parser = argparse.ArgumentParser(description="the analysis run's Claude login")
    parser.add_argument("--check", action="store_true", help="ask the API whether it still takes the stored login")
    args = parser.parse_args(argv)
    if args.check:
        return check()
    result = None
    while result is None:
        n, why = requests()
        common.log("crypto-login: requests=%d why=%s" % (n, why or "-"))
        try:
            if why and "refused" not in record():
                record(refused=iso(time.time()), why=why)
            result = renew()
        except Exception as exc:
            result = common.S28, exc.__class__.__name__
    common.write_outbox("notice", result[0])
    common.log("crypto-login: %s" % result[1])
    return 0 if result[0] == common.S27 else 1


if __name__ == "__main__":
    sys.exit(main())
