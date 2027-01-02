#!/usr/bin/env python3
"""The Telegram bot (TZ-54 B4, TZ-55 B3, TZ-60 B2, TZ-99): answers the owner's chat and
nothing else, starts a run from one button, asks for the owner's typed stop, passes his
word for a new Claude login and its code to crypto-login.service, and
delivers the outbox. An outbox file one of whose chunks is refused in both forms
is set aside as <name>.dead, so it never holds the files behind it.

    bot.py                       the service: long poll, owner filter, outbox delivery
    bot.py --bind                bind the one private chat that sent /start (exit 3: zero or several)
    bot.py --send-outbox-once    send every outbox file once (exit 0 only when every chunk was accepted)

Reads its token and the owner binding only from $CREDENTIALS_DIRECTORY and
prints neither, nor the chat id.
"""
import argparse
import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

API = "https://api.telegram.org/bot%s/%s"
TEXT_LIMIT = 4096                     # sendMessage `text`, 1-4096 characters (report A9)
CHUNK_LIMIT = TEXT_LIMIT - 96         # TZ-54 §12.3
MAX_AGE_S = 600                       # TZ-54 §12.4
POLL_TIMEOUT_S = 10
CHUNK_SPACING_S = 1.0
BACKOFF_MAX_S = 60
OFFSET_FILE = os.path.join(common.STATE_DIR, "bot-offset")
COUNTERS_FILE = os.path.join(common.STATE_DIR, "bot-counters.json")
KEYBOARD = {"keyboard": [[{"text": common.S1}]], "resize_keyboard": True, "is_persistent": True}
NO_PREVIEW = {"is_disabled": True}
DEAD_SUFFIX = ".dead"                 # TZ-55 B3: outbox_files() never lists it; cleanup.py ages it out
STOP_WORDS = ("stop", "/stop", "\u0441\u0442\u043e\u043f")   # TZ-60 §12.6
LOGIN_WORDS = ("login", "/login", "\u0432\u0445\u043e\u0434")   # TZ-99
A_CODE = re.compile(r"\S{20,}")      # TZ-99: one long word; whether it is the link's code, vps/login.py judges


# --- TZ-54 §12.3: conversion; TZ-71 adds code spans, fenced blocks and quotes -----
_HEADER = re.compile(r"^#{1,6} (.+)$")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_CODE = re.compile(r"`([^`]+)`")    # TZ-71: a code span -- Telegram copies its text on a tap
FENCE = "```"                       # TZ-71: a fenced block, its lines verbatim in one <pre>
BREAK = "\u2063"                     # TZ-99: a line holding this alone ends a message (methodology section 2)
QUOTE, FOLD = "> ", ">> "           # TZ-71: a quote, and a quote that opens on a tap


def _escape(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _is_table(line):
    return line.lstrip(" \t").startswith("|")


def _quote_kind(line):
    """'fold' for a line opening with FOLD, 'quote' for one opening with QUOTE, None otherwise."""
    if line.startswith(FOLD):
        return "fold"
    if line.startswith(QUOTE):
        return "quote"
    return None


def _inline(escaped):
    """Code spans first, their text kept as it stands; bold in the text between them. Telegram
    nests no entity inside a code span, so a bold span never crosses one."""
    out, pos = [], 0
    for m in _CODE.finditer(escaped):
        out.append(_BOLD.sub(r"<b>\1</b>", escaped[pos:m.start()]))
        out.append("<code>" + m.group(1) + "</code>")
        pos = m.end()
    out.append(_BOLD.sub(r"<b>\1</b>", escaped[pos:]))
    return "".join(out)


def convert_line(line):
    escaped = _escape(line)
    head = _HEADER.match(escaped)
    if head:
        return "<b>" + head.group(1).replace("**", "") + "</b>"
    return _inline(escaped)


def pre_block(lines):
    return "<pre>" + "\n".join(_escape(line) for line in lines) + "</pre>"


def quote_block(lines, kind):
    """One quote of lines whose marker is already removed. Telegram nests no code span inside a
    quote, so a span keeps its text and loses its backticks; bold converts as on a plain line."""
    tag = "<blockquote expandable>" if kind == "fold" else "<blockquote>"
    return tag + "\n".join(_BOLD.sub(r"<b>\1</b>", _CODE.sub(r"\1", _escape(line))) for line in lines) + "</blockquote>"


def visible_len(unit_html):
    """Length with tags removed and &lt; &gt; &amp; read as one character each."""
    text = re.sub(r"<[^>]*>", "", unit_html)
    return len(text.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"))


def convert(text):
    """The whole conversion, line by line: (html, source) per unit."""
    return [html_ for html_, _ in _units(text.split("\n"), None)]


def _block(out, block, render, limit):
    """One block as one unit, or, where it is longer than the limit, split at its own line breaks
    with every piece rendered whole -- a tag is never left open across two chunks."""
    if limit is None or visible_len(render(block)) <= limit:
        out.append((render(block), "\n".join(block)))
        return
    group = []
    for line in block:
        for piece in _cut(line, limit):
            if group and visible_len(render(group + [piece])) > limit:
                out.append((render(group), "\n".join(group)))
                group = []
            group.append(piece)
    if group:
        out.append((render(group), "\n".join(group)))


def _units(lines, limit):
    """Units in order: a fenced block's lines are one <pre> block (TZ-71), a maximal run of table
    lines is one <pre> block, a maximal run of quote lines of one kind is one quote (TZ-71), and
    every other line is one unit. With a limit, a block longer than it is split at its own line
    breaks, and a longer plain line is cut in its source text before conversion. A fence with no
    closing fence is a plain line. Each unit is (html, source)."""
    out = []
    i = 0
    while i < len(lines):
        if lines[i].rstrip().startswith(FENCE):
            close = next((k for k in range(i + 1, len(lines)) if lines[k].strip() == FENCE), None)
            if close is not None:
                if close > i + 1:
                    _block(out, lines[i + 1:close], pre_block, limit)
                i = close + 1
                continue
        if _is_table(lines[i]):
            j = i
            while j < len(lines) and _is_table(lines[j]):
                j += 1
            _block(out, lines[i:j], pre_block, limit)
            i = j
            continue
        kind = _quote_kind(lines[i])
        if kind:
            marker = FOLD if kind == "fold" else QUOTE
            j = i
            while j < len(lines) and _quote_kind(lines[j]) == kind:
                j += 1
            _block(out, [line[len(marker):] for line in lines[i:j]],
                   lambda block, k=kind: quote_block(block, k), limit)
            i = j
            continue
        line = lines[i]
        if limit is not None and visible_len(convert_line(line)) > limit:
            for piece in _cut(line, limit):
                out.append((convert_line(piece), piece))
        else:
            out.append((convert_line(line), line))
        i += 1
    return out


def _cut(source, limit):
    return [source[k:k + limit] for k in range(0, len(source), limit)] or [source]


def messages(text):
    """The text's messages: its lines between two BREAK lines (TZ-99)."""
    out = [[]]
    for line in text.split("\n"):
        if line.strip() == BREAK:
            out.append([])
        else:
            out[-1].append(line)
    return out


def chunk(text, limit=CHUNK_LIMIT):
    """Each message of the text packed on its own: units in order while a chunk's visible length — each unit's
    visible length plus one for the joining newline — stays within the limit, a longer message cut at its last
    blank line, so that a card or an event stays whole (TZ-99), and between two units where it has none.
    Empty or blank chunks are dropped. Each chunk is (html, plain fallback)."""
    chunks = []
    for lines in messages(text):
        units, size = [], 0
        for unit in _units(lines, limit):
            cost = visible_len(unit[0]) + 1
            if units and size + cost - 1 > limit:
                blank = max((k for k in range(1, len(units)) if units[k][1].strip() == ""), default=None)
                chunks.append(units[:blank])
                units = units[blank + 1:] if blank else []
                size = sum(visible_len(u[0]) + 1 for u in units)
            units.append(unit)
            size += cost
        if units:
            chunks.append(units)
    result = []
    for group in chunks:
        body = "\n".join(u[0] for u in group)
        plain = "\n".join(u[1] for u in group)
        if plain.strip() == "" and re.sub(r"<[^>]*>", "", body).strip() == "":
            continue
        result.append((body, plain))
    return result


# --- TZ-54 §12.4: the owner filter ---------------------------------------------
def is_word(text, words):
    """The text with surrounding whitespace and a trailing «!» or «.» removed, case-folded, is one of the words."""
    return isinstance(text, str) and text.strip().rstrip("!.").strip().casefold() in words


def classify(update, owner_id, now):
    """S2, request, stop, login, code, S8 or dropped."""
    msg = update.get("message") if isinstance(update, dict) else None
    if not isinstance(msg, dict):
        return "dropped"
    chat = msg.get("chat") if isinstance(msg.get("chat"), dict) else {}
    if chat.get("type") != "private" or chat.get("id") != owner_id:
        return "dropped"
    date = msg.get("date")
    if not isinstance(date, int) or now - date > MAX_AGE_S:
        return "dropped"
    text = msg.get("text")
    if text == "/start":
        return "S2"
    if text in ("/run", common.S1):
        return "request"
    if is_word(text, STOP_WORDS):
        return "stop"
    if is_word(text, LOGIN_WORDS):
        return "login"
    if isinstance(text, str) and A_CODE.fullmatch(text.strip()):
        return "code"
    return "S8"


# --- the Bot API ---------------------------------------------------------------
class Api:
    def __init__(self, token):
        self.token = token
        self.last_send = 0.0

    def call(self, method, params, timeout=common.HTTP_TIMEOUT_S):
        """POST form-encoded (urllib adds the form content type; no header of
        ours). Returns (status, doc); status 0 is a network error."""
        form = {}
        for key, value in params.items():
            form[key] = json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list, bool)) else value
        req = urllib.request.Request(API % (self.token, method), data=urllib.parse.urlencode(form).encode("utf-8"))
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, json.loads(resp.read())
        except urllib.error.HTTPError as exc:
            try:
                return exc.code, json.loads(exc.read())
            except ValueError:
                return exc.code, {}
        except (OSError, ValueError, http.client.HTTPException) as exc:
            return 0, {"description": common.redact(exc.__class__.__name__)}

    def send(self, chat_id, text, parse_mode=None, keyboard=False):
        wait = CHUNK_SPACING_S - (time.monotonic() - self.last_send)
        if wait > 0:
            time.sleep(wait)
        params = {"chat_id": chat_id, "text": text, "link_preview_options": NO_PREVIEW}
        if parse_mode:
            params["parse_mode"] = parse_mode
        if keyboard:
            params["reply_markup"] = KEYBOARD
        status, doc = self.call("sendMessage", params)
        self.last_send = time.monotonic()
        return status, doc


def send_chunk(api, chat_id, html_text, plain):
    """One chunk: HTML, then once more as plain text on 400; 429 waits
    retry_after. Returns (accepted, plain_used, message_id, status)."""
    plain_used = False
    while True:
        if plain_used:
            status, doc = api.send(chat_id, plain)
        else:
            status, doc = api.send(chat_id, html_text, parse_mode="HTML")
        if status == 200 and doc.get("ok"):
            return True, plain_used, doc.get("result", {}).get("message_id"), status
        if status == 429:
            time.sleep(int((doc.get("parameters") or {}).get("retry_after", 5)) + 1)
            continue
        if status == 400 and not plain_used:
            plain_used = True
            continue
        return False, plain_used, None, status


def set_dead(path, stats, why):
    """A file no pass can deliver renamed <name>.dead beside itself, so that it never holds the files behind it."""
    os.replace(path, path + DEAD_SUFFIX)
    name = os.path.basename(path)
    common.log("bot: outbox file %s %s, renamed %s%s" % (name, why, name, DEAD_SUFFIX))
    return dict(stats, dead=True)


def send_file(api, chat_id, path):
    """Every chunk of one outbox file. The file is deleted only once every chunk
    was accepted, and rewritten atomically with the unsent chunks after a
    partial send. A chunk refused in both forms — HTML, then plain text, both
    HTTP 400 — renames the file <name>.dead beside itself, logged once by name
    (TZ-55 B3), and so does a file that holds no message (TZ-112). Returns a
    stats dict."""
    doc = common.parsed(common.read_plain(path))
    stats = {"kind": doc.get("kind", "-"), "chunks": 0, "accepted": 0, "plain": 0, "ids": [], "complete": False,
             "dead": False, "status": 200}
    if not isinstance(doc.get("text"), str):
        return set_dead(path, stats, "holds no message")
    chunks = chunk(doc["text"])
    stats["chunks"] = len(chunks)
    for index, (html_text, plain) in enumerate(chunks):
        accepted, plain_used, message_id, status = send_chunk(api, chat_id, html_text, plain)
        if not accepted:
            stats["status"] = status
            if status == 400 and plain_used:
                return set_dead(path, stats, "refused in both forms")
            if index > 0:
                rest = ("\n" + BREAK + "\n").join(p for _, p in chunks[index:])
                common.atomic_write(path, {"kind": doc.get("kind"), "text": rest,
                                           "created_ms": doc.get("created_ms")})
            return stats
        stats["accepted"] += 1
        stats["plain"] += 1 if plain_used else 0
        stats["ids"].append(message_id)
    os.unlink(path)
    stats["complete"] = True
    return stats


def deliver_outbox(api, owner):
    """One pass over the outbox, oldest first. A file set aside as .dead lets the
    pass go on to the next file; any other failure — a network error, a refusal
    that is not a double 400 — ends the pass and returns False, so the caller
    backs off with the file kept (TZ-54's behaviour). True when the pass ran through."""
    for path in outbox_files():
        try:
            stats = send_file(api, owner, path)
        except OSError as exc:
            common.log("bot: outbox file %s unreadable (%s)" % (os.path.basename(path), exc.__class__.__name__))
            continue
        common.log("bot: sent %s kind=%s chunks=%d accepted=%d plain_fallbacks=%d"
                   % (os.path.basename(path), stats["kind"], stats["chunks"], stats["accepted"], stats["plain"]))
        if stats["dead"]:
            continue
        if not stats["complete"]:
            return False
    return True


def outbox_files(outbox_dir=None):
    """The files of an outbox, oldest first."""
    outbox_dir = outbox_dir or common.OUTBOX_DIR
    return [os.path.join(outbox_dir, n) for n in sorted(common.spooled(outbox_dir, ".json"))]


def owner_id_from_credentials():
    return int(common.load_credential("owner-chat-id"))


# --- modes ---------------------------------------------------------------------
def bind():
    api = Api(common.load_credential("telegram-bot-token"))
    out = {"getme": "failed", "username": "-", "updates": 0, "start_chats": 0, "bound": "no", "confirm_sent": "no"}

    def report(code):
        print("bind: getme=%(getme)s username=%(username)s updates=%(updates)s start_chats=%(start_chats)s "
              "bound=%(bound)s confirm_sent=%(confirm_sent)s" % out, flush=True)
        return code

    status, me = api.call("getMe", {})
    if status == 200 and me.get("ok"):
        out["getme"] = "ok"
        out["username"] = me.get("result", {}).get("username", "-")
    else:
        return report(4)
    status, doc = api.call("getUpdates", {"timeout": 0})
    if not (status == 200 and doc.get("ok")):
        return report(4)
    updates = [u for u in doc.get("result", []) if isinstance(u, dict)]
    out["updates"] = len(updates)
    chats = set()
    for update in updates:
        msg = update.get("message") or {}
        chat = msg.get("chat") or {}
        if chat.get("type") == "private" and msg.get("text") == "/start":
            chats.add(chat.get("id"))
    out["start_chats"] = len(chats)
    if len(chats) != 1:
        return report(3)
    chat_id = chats.pop()
    common.remember_secret(str(chat_id))
    common.atomic_write(common.OWNER_BINDING, str(chat_id), mode=0o600)
    out["bound"] = "yes"
    api.call("getUpdates", {"offset": max(u["update_id"] for u in updates) + 1, "timeout": 0})
    status, sent = api.send(chat_id, common.S9, keyboard=True)
    if status == 200 and sent.get("ok"):
        out["confirm_sent"] = "yes"
        return report(0)
    return report(5)


def send_outbox_once():
    api = Api(common.load_credential("telegram-bot-token"))
    chat_id = owner_id_from_credentials()
    files = outbox_files()
    all_ok = bool(files)
    for path in files:
        stats = send_file(api, chat_id, path)
        all_ok = all_ok and stats["complete"]
        print("send: file=%s kind=%s chunks=%d accepted=%d plain_fallbacks=%d message_ids=%s status=%s"
              % (os.path.basename(path), stats["kind"], stats["chunks"], stats["accepted"], stats["plain"],
                 ",".join(str(i) for i in stats["ids"]) or "-", stats["status"]), flush=True)
    print("send: files=%d all_accepted=%s" % (len(files), "yes" if all_ok else "no"), flush=True)
    if not files:
        return 2
    return 0 if all_ok else 1


def reply(verdict, text=None):
    """What one acted update asks for, done, and the line that answers it (TZ-60 §12.6, TZ-99)."""
    if verdict == "S2":
        return common.S2
    if verdict == "S8":
        return common.S8
    if verdict == "stop":
        if not (common.run_active() or common.pending_requests()):
            return common.S14
        common.request_stop("bot")
        return common.S12
    if verdict == "login":
        common.request_login("bot")
        return common.S21
    if verdict == "code":
        if not common.login_active():
            return common.S30
        common.leave(common.LOGIN_DIR, "bot", ".code", {"code": text.strip()})
        return common.S23
    if not common.runs_enabled():
        return common.S5
    if common.run_active():
        return common.S4
    return common.S3 if common.request_run("bot") == "requested" else common.S5


def respond(api, owner, verdict, text=None):
    """The answer to one acted update, sent with the button; a line Telegram did not take goes to the outbox, which
    is sent until it is taken (TZ-99)."""
    line = reply(verdict, text)
    status, doc = api.send(owner, line, keyboard=True)
    if not (status == 200 and doc.get("ok")):
        common.log("bot: reply not taken status=%s, left in the outbox" % status)
        common.write_outbox("notice", line)


def read_offset():
    try:
        with open(OFFSET_FILE, encoding="utf-8") as fh:
            return int(fh.read().strip())
    except (OSError, ValueError):
        return 0


def service():
    api = Api(common.load_credential("telegram-bot-token"))
    owner = owner_id_from_credentials()
    offset = read_offset()
    counters = {"acted": 0, "dropped": 0}
    try:
        with open(COUNTERS_FILE, encoding="utf-8") as fh:
            counters.update(json.load(fh))
    except (OSError, ValueError):
        pass
    backoff = 0
    common.log("bot: service started")
    while True:
        status, doc = api.call("getUpdates", {"offset": offset, "timeout": POLL_TIMEOUT_S,
                                              "allowed_updates": ["message"]},
                               timeout=POLL_TIMEOUT_S + common.HTTP_TIMEOUT_S)
        if status == 200 and doc.get("ok"):
            backoff = 0
            updates = [u for u in doc.get("result", []) if isinstance(u, dict) and "update_id" in u]
            if updates:
                offset = max(u["update_id"] for u in updates) + 1
                common.atomic_write(OFFSET_FILE, "%d\n" % offset)
            now = int(time.time())
            for update in updates:
                verdict = classify(update, owner, now)
                if verdict == "dropped":
                    counters["dropped"] += 1
                    continue
                counters["acted"] += 1
                respond(api, owner, verdict, update["message"].get("text"))
            if updates:
                common.atomic_write(COUNTERS_FILE, counters)
                common.log("bot: updates=%d acted_total=%d dropped_total=%d"
                           % (len(updates), counters["acted"], counters["dropped"]))
        else:
            common.log("bot: getUpdates status=%s" % status)
            backoff = min(BACKOFF_MAX_S, max(5, backoff * 2))
            time.sleep(backoff)
        if not deliver_outbox(api, owner):
            backoff = min(BACKOFF_MAX_S, max(5, backoff * 2))
            time.sleep(backoff)


def main(argv=None):
    parser = argparse.ArgumentParser(description="the owner's Telegram bot")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--bind", action="store_true")
    group.add_argument("--send-outbox-once", action="store_true")
    args = parser.parse_args(argv)
    if args.bind:
        return bind()
    if args.send_outbox_once:
        return send_outbox_once()
    return service()


if __name__ == "__main__":
    sys.exit(main())
