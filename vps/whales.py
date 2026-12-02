#!/usr/bin/env python3
"""The whale feed (TZ-90; map section 10, row "Hyperliquid's large accounts"): every action the copy-trading test's
tracked whales take on a coin Binance USD-M lists -- a new position, an add, a trim, a close, a flip, a liquidation,
margin or money moved -- sent by the owner's copy bot the moment Hyperliquid's stream carries it; a panel per whale
and one for the test on his buttons; the test's notices delivered.

    whales.py                 the service
    whales.py --bind          binds the one private chat that sent /start to the copy bot (exit 3: zero or several)
    whales.py --probe [SEC]   SEC seconds of the stream for every whale; counts only

Python 3.12's standard library and python3-websocket. Reads the copy bot's token and the owner's chat id from
$CREDENTIALS_DIRECTORY and prints neither. Reads the paper test's view and notices; writes nothing under analyst/,
places no order and asks the info API for at most WEIGHT_PER_MIN.
"""
import argparse
import html
import json
import math
import os
import queue
import re
import resource
import sys
import threading
import time
from datetime import datetime
from decimal import Decimal
from itertools import groupby

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import announce  # noqa: E402
import bot  # noqa: E402
import common  # noqa: E402
import exchange  # noqa: E402
import paper  # noqa: E402

WS_URL = "wss://api.hyperliquid.xyz/ws"
SUBSCRIPTIONS = ("userFills", "clearinghouseState", "userNonFundingLedgerUpdates")
WEIGHT_PER_MIN = 120          # a tenth of the info API's documented 1 200 per IP; the paper test holds 600
PING_S = 30                   # the stream drops a connection silent for 60 s
STALE_S = 90                  # no frame for this long: the connection is dead
RECONNECT_MAX_S = 60
BURST_GAP_S = 60              # one coin's actions no further apart join one message (measured 02.12.2026: 123
BURST_MAX_S = 900             # messages in 30 days for whale 1 against 870 orders); a message grows 15 min at most
EDIT_EVERY_S = 3
SEND_SPACING_S = 1.05         # Telegram's one message a second to one chat
LATE_S = 120                  # an action read this long after it happened says so
CATCHUP_MAX_S = 6 * 3600      # after an outage, the actions of six hours at most
MARGIN_MIN_USD = 100.0        # an isolated position's margin moved by less, or by less than
MARGIN_MIN_SHARE = 0.02       # this share of it, is no message
MONEY_MIN_USD = 1000.0        # an account's deposit, withdrawal or transfer below this is no message
LOG_KEEP_MS = paper.DAY_MS    # the panel's actions: the last 24 hours
TEST_KEEP_MS = 15 * 60000     # a test position the view no longer lists stays marked this long for its close
TOP_ROWS = 5
REST_ROWS = 40
LIQ_SHOWN = 0.5               # a cross liquidation price nearer than this share of the price is printed
VIEW_EVERY_S = 30
SYMBOLS_EVERY_S = 900
NOTICES_EVERY_S = 5
POLL_TIMEOUT_S = 25
MAX_AGE_S = 600               # a button pressed longer ago than this is not answered
SEEN_KEEP_MS = 2 * 3600000
TEXT_SAFE = 4000              # under Telegram's 4 096 characters
STATE_PATH = os.path.join(common.STATE_DIR, "whales.json")
OFFSET_PATH = os.path.join(common.STATE_DIR, "whales-offset")
PERPETUALS_PATH = os.path.join(common.STATE_DIR, exchange.PERPETUALS)
SELECTION_PATH = os.path.join(common.DEPLOY_CLONE, paper.RECORD_DIR, "selection.json")
TOKEN, OWNER = "copy-bot-token", "copy-owner-chat-id"
NO_PREVIEW = {"is_disabled": True}

# --- the texts, character for character (TZ-90 section 2) ------------------------------------------------------
NB = "\u00a0"
MINUS = "\u2212"
WHALE = "\U0001f40b"
SIDE = {1: "\U0001f7e2 LONG", -1: "\U0001f534 SHORT"}
SIDE_WORD = {1: "LONG", -1: "SHORT"}
GAIN, LOSS = "\U0001f7e9", "\U0001f7e5"
TEST_MARK = "\U0001f9ea"
TEST_BUTTON = "\U0001f9ea \u0422\u0415\u0421\u0422"
H_OPEN = "\U0001f195 \u041d\u041e\u0412\u0410\u042f \u041f\u041e\u0417\u0418\u0426\u0418\u042f"
H_ADD = "\u2795 \u0414\u041e\u0411\u041e\u0420"
H_TRIM = "\u2796 \u0427\u0410\u0421\u0422\u0418\u0427\u041d\u041e \u0417\u0410\u041a\u0420\u042b\u041b"
H_CLOSE = {True: "\u2705 \u0417\u0410\u041a\u0420\u042b\u041b \u0412 \u041f\u041b\u042e\u0421", False: "\u274c \u0417\u0410\u041a\u0420\u042b\u041b \u0412 \u041c\u0418\u041d\u0423\u0421"}
H_FLIP = "\U0001f501 \u0420\u0410\u0417\u0412\u041e\u0420\u041e\u0422"
H_LIQ = "\u26a0\ufe0f \u041b\u0418\u041a\u0412\u0418\u0414\u0410\u0426\u0418\u042f"
H_MARGIN = {True: "\U0001f4b0 \u0414\u041e\u0411\u0410\u0412\u0418\u041b \u041c\u0410\u0420\u0416\u0423", False: "\U0001f4b8 \u0421\u041d\u042f\u041b \u041c\u0410\u0420\u0416\u0423"}
H_MONEY = {True: "\U0001f4b0 \u041f\u041e\u041f\u041e\u041b\u041d\u0418\u041b \u0421\u0427\u0401\u0422", False: "\U0001f4b8 \u0412\u042b\u0412\u0415\u041b \u0421\u041e \u0421\u0427\u0401\u0422\u0410"}
T_IN_TEST = "\U0001f9ea \u0412 \u0437\u0430\u0447\u0451\u0442\u0435 \u0442\u0435\u0441\u0442\u0430"
T_LATE = "\u23f1 \u0421\u0434\u0435\u043b\u043a\u0430 \u0432 {hhmm} \u2014 \u0441\u043e\u043e\u0431\u0449\u0435\u043d\u0438\u0435 \u0441 \u043e\u043f\u043e\u0437\u0434\u0430\u043d\u0438\u0435\u043c"
T_NA = "\u043d/\u0434"
T_NONE = "\u043d\u0435\u0442"
T_MLN = "\u043c\u043b\u043d"
T_ACCOUNT = "\u0421\u0447\u0451\u0442 \u043a\u0438\u0442\u0430 {value} \u00b7 \u043f\u043b\u0435\u0447\u043e \u0441\u0447\u0451\u0442\u0430 \u00d7{lev}"
T_FILLS = "{n} {word} \u0437\u0430 {sec} \u0441"
FILL_WORDS = ("\u0441\u0434\u0435\u043b\u043a\u0430", "\u0441\u0434\u0435\u043b\u043a\u0438", "\u0441\u0434\u0435\u043b\u043e\u043a")
T_EXITS = "\u0421\u0442\u043e\u043f \u043a\u0438\u0442\u0430: {sl} \u00b7 \u0442\u0435\u0439\u043a: {tp}"
T_EXITS_NA = "\u0421\u0442\u043e\u043f \u0438 \u0442\u0435\u0439\u043a \u043a\u0438\u0442\u0430: \u043d/\u0434"
T_EXIT = "<code>{px}</code> ({pct})"
T_EXIT_PLAIN = "{px} ({pct})"
T_MORE = " \u0438 \u0435\u0449\u0451 {n}"
T_OPEN_ENTRY = "\u0412\u0445\u043e\u0434 \u043a\u0438\u0442\u0430 <code>{px}</code> \u00b7 {value}"
T_OPEN_SHARE = "{approx}{share} \u0441\u0447\u0451\u0442\u0430 \u00b7 \u043f\u043b\u0435\u0447\u043e {lev}"
T_OPEN_SHARE_NOLEV = "\u2248{share} \u0441\u0447\u0451\u0442\u0430"
T_VOLUME = "\u041e\u0431\u044a\u0451\u043c: {qty} {coin} \u00b7 {fills}"
T_LIQ_AT = "\u041b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u044f \u043a\u0438\u0442\u0430: {px}"
T_BINANCE = "Binance: {symbol}"
T_ADD_LINE = "\u0414\u043e\u0431\u0430\u0432\u0438\u043b {qty} {coin} \u043f\u043e <code>{px}</code> = {value}"
T_ADD_POS = "\u041f\u043e\u0437\u0438\u0446\u0438\u044f +{grow} \u2192 {qty} {coin} \u00b7 {share} \u0441\u0447\u0451\u0442\u0430"
T_ADD_POS_NOSHARE = "\u041f\u043e\u0437\u0438\u0446\u0438\u044f +{grow} \u2192 {qty} {coin}"
T_AVG = "\u0421\u0440\u0435\u0434\u043d\u044f\u044f \u043a\u0438\u0442\u0430: <code>{was}</code> \u2192 <code>{now}</code>"
T_WITH = "\u0414\u043e\u0431\u043e\u0440 \u043f\u043e \u0445\u043e\u0434\u0443 \u0441\u0434\u0435\u043b\u043a\u0438: \u043f\u043e\u0437\u0438\u0446\u0438\u044f \u0432 \u043f\u043b\u044e\u0441\u0435 \u043d\u0430 {pct}"
T_AGAINST = "\u0423\u0441\u0440\u0435\u0434\u043d\u0435\u043d\u0438\u0435 \u043f\u0440\u043e\u0442\u0438\u0432 \u0445\u043e\u0434\u0430: \u043f\u043e\u0437\u0438\u0446\u0438\u044f \u0432 \u043c\u0438\u043d\u0443\u0441\u0435 \u043d\u0430 {pct}"
T_LEV_LIQ = "\u041f\u043b\u0435\u0447\u043e {lev} \u00b7 \u043b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u044f {liq}"
T_LEV_ONLY = "\u041f\u043b\u0435\u0447\u043e {lev}"
T_TRIM_LINE = {1: "\u041f\u0440\u043e\u0434\u0430\u043b {qty} {coin} \u043f\u043e <code>{px}</code> \u2014 {part} \u043f\u043e\u0437\u0438\u0446\u0438\u0438",
               -1: "\u041e\u0442\u043a\u0443\u043f\u0438\u043b {qty} {coin} \u043f\u043e <code>{px}</code> \u2014 {part} \u043f\u043e\u0437\u0438\u0446\u0438\u0438"}
T_FIXED = "\u0417\u0430\u0444\u0438\u043a\u0441\u0438\u0440\u043e\u0432\u0430\u043b {mark} {pnl}"
T_LEFT = "\u041e\u0441\u0442\u0430\u043b\u043e\u0441\u044c {qty} {coin} \u00b7 {share} \u0441\u0447\u0451\u0442\u0430"
T_LEFT_NOSHARE = "\u041e\u0441\u0442\u0430\u043b\u043e\u0441\u044c {qty} {coin}"
T_NOT_IN_TEST = "\u041d\u0435 \u0432 \u0437\u0430\u0447\u0451\u0442\u0435 \u0442\u0435\u0441\u0442\u0430"
T_ENTRY_EXIT = "\u0421\u0440\u0435\u0434\u043d\u0438\u0439 \u0432\u0445\u043e\u0434 \u043a\u0438\u0442\u0430 {entry} \u2192 \u0432\u044b\u0445\u043e\u0434 {exit}: {pct}"
T_FEE = " \u00b7 \u043a\u043e\u043c\u0438\u0441\u0441\u0438\u044f {fee}"
T_CLOSE_MOVE = "\u0412\u0445\u043e\u0434 <code>{entry}</code> \u2192 \u0432\u044b\u0445\u043e\u0434 <code>{exit}</code> \u00b7 {mark} {pct}"
T_CLOSE_EXIT = "\u0412\u044b\u0445\u043e\u0434 <code>{exit}</code>"
T_RESULT = "\u0420\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442 \u043a\u0438\u0442\u0430: {mark} {pnl}"
T_RESULT_LAST = "\u0420\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442 \u043d\u0430 \u0437\u0430\u043a\u0440\u044b\u0442\u0438\u0438 \u043e\u0441\u0442\u0430\u0442\u043a\u0430: {mark} {pnl}"
T_HELD = "\u0412 \u043f\u043e\u0437\u0438\u0446\u0438\u0438 {held}"
T_CLOSED_QTY = "\u0417\u0430\u043a\u0440\u044b\u0442\u043e {qty} {coin} = {value} \u00b7 {fills}"
T_FLIP_SIDE = "<b>{was} \u2192 {now} {coin}</b>"
T_FLIP_LINE = {1: "\u041a\u0443\u043f\u0438\u043b {qty} {coin} \u043f\u043e <code>{px}</code>", -1: "\u041f\u0440\u043e\u0434\u0430\u043b {qty} {coin} \u043f\u043e <code>{px}</code>"}
T_FLIP_CLOSED = "\u274c {side} \u0437\u0430\u043a\u0440\u044b\u0442: {move}{result}"
T_FLIP_CLOSED_WIN = "\u2705 {side} \u0437\u0430\u043a\u0440\u044b\u0442: {move}{result}"
T_FLIP_OPENED = "\U0001f195 {side} \u043e\u0442\u043a\u0440\u044b\u0442: {qty} {coin} = {value}{share}{lev}"
T_LIQ_LINE = "\u0411\u0438\u0440\u0436\u0430 \u0437\u0430\u043a\u0440\u044b\u043b\u0430 {qty} {coin} \u043f\u043e <code>{px}</code> \u2014 {part} \u043f\u043e\u0437\u0438\u0446\u0438\u0438"
T_MARGIN_LINE = "{amount} \u0438\u0437\u043e\u043b\u0438\u0440\u043e\u0432\u0430\u043d\u043d\u043e\u0439 \u043c\u0430\u0440\u0436\u0438 \u2192 {margin}"
T_MARGIN_LIQ = "\u041b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u044f \u043a\u0438\u0442\u0430: <code>{was}</code> \u2192 <code>{now}</code>"
T_MARGIN_ROOM = "\u0417\u0430\u043f\u0430\u0441 \u0434\u043e \u043b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u0438: {was} \u2192 {now}"
T_MONEY_LINE = "{amount} \u00b7 {source}"
MONEY_SOURCE = {"deposit": "\u0434\u0435\u043f\u043e\u0437\u0438\u0442", "withdraw": "\u0432\u044b\u0432\u043e\u0434", "toPerp": "\u043f\u0435\u0440\u0435\u0432\u043e\u0434 \u0441\u043e \u0441\u043f\u043e\u0442\u0430", "fromPerp": "\u043f\u0435\u0440\u0435\u0432\u043e\u0434 \u043d\u0430 \u0441\u043f\u043e\u0442",
                "subAccountTransfer": "\u043f\u0435\u0440\u0435\u0432\u043e\u0434 \u043c\u0435\u0436\u0434\u0443 \u0441\u0443\u0431\u0441\u0447\u0435\u0442\u0430\u043c\u0438", "vaultDeposit": "\u0432\u043b\u043e\u0436\u0435\u043d\u0438\u0435 \u0432 \u0445\u0440\u0430\u043d\u0438\u043b\u0438\u0449\u0435",
                "vaultWithdraw": "\u0432\u044b\u0432\u043e\u0434 \u0438\u0437 \u0445\u0440\u0430\u043d\u0438\u043b\u0438\u0449\u0430"}
T_PANEL_HEAD = "<b>{whale} \u041a\u0418\u0422 \u2116{rank} \u00b7 {addr}</b>"
T_PANEL_ACCOUNT = "\u0421\u0447\u0451\u0442 {value} \u00b7 \u043f\u043b\u0435\u0447\u043e \u00d7{lev}"
T_PANEL_COUNT = "{n} {word}: {sides}"
POSITION_WORDS = ("\u043f\u043e\u0437\u0438\u0446\u0438\u044f", "\u043f\u043e\u0437\u0438\u0446\u0438\u0438", "\u043f\u043e\u0437\u0438\u0446\u0438\u0439")
T_PANEL_NONE = "\u041f\u043e\u0437\u0438\u0446\u0438\u0439 \u043d\u0435\u0442"
T_PANEL_UPNL = "\u041e\u0442\u043a\u0440\u044b\u0442\u044b\u0439 \u0440\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442: {mark} {pnl}"
T_PANEL_ROW1 = "<b>{side} {coin}</b> \u00b7 {share} \u00b7 {lev}{test}"
T_PANEL_ROW2 = "<code>{entry}</code> \u2192 <code>{mark}</code> \u00b7 {pmark} {pct}{extra}"
T_PANEL_REST = "<b>\u0415\u0449\u0451 {n} {word}</b>"
T_PANEL_REST_ROW = "{side} {coin} \u00b7 {share} \u00b7 {pmark} {pct}{extra}{test}"
T_PANEL_MORE = "\u2026\u0438 \u0435\u0449\u0451 {n}"
T_PANEL_OFF = "\u0412\u043d\u0435 Binance Futures: {coins}"
T_PANEL_OFF_NONE = "\u0412\u043d\u0435 Binance Futures: \u043d\u0435\u0442"
T_PANEL_ACTIONS = "<b>\u0414\u0435\u0439\u0441\u0442\u0432\u0438\u044f \u0437\u0430 24 \u0447: {n}</b>"
T_PANEL_ACTIONS_NONE = "\u0414\u0435\u0439\u0441\u0442\u0432\u0438\u0439 \u0437\u0430 24 \u0447 \u043d\u0435\u0442"
T_PANEL_TEST = "\U0001f9ea \u2014 \u0432 \u0437\u0430\u0447\u0451\u0442\u0435 \u0442\u0435\u0441\u0442\u0430: {n} \u0438\u0437 {total}"
T_PANEL_AT = "<i>\u0414\u0430\u043d\u043d\u044b\u0435 \u043d\u0430 {hhmm} \u0422\u0431\u0438\u043b\u0438\u0441\u0438</i>"
T_PANEL_UNREAD = "\u0421\u0447\u0451\u0442 \u043a\u0438\u0442\u0430 \u0441\u0435\u0439\u0447\u0430\u0441 \u043d\u0435 \u0447\u0438\u0442\u0430\u0435\u0442\u0441\u044f \u2014 Hyperliquid \u043d\u0435 \u043e\u0442\u0432\u0435\u0442\u0438\u043b. \u041d\u0430\u0436\u043c\u0438 \u043a\u043d\u043e\u043f\u043a\u0443 \u0435\u0449\u0451 \u0440\u0430\u0437 \u0447\u0435\u0440\u0435\u0437 \u043c\u0438\u043d\u0443\u0442\u0443."
T_STOP = " \u00b7 \u0441\u0442\u043e\u043f <code>{px}</code>"
T_TAKE = " \u00b7 \u0442\u0435\u0439\u043a <code>{px}</code>"
T_LIQ = " \u00b7 \u043b\u0438\u043a\u0432. <code>{px}</code>"
T_LIQ_PLAIN = " \u00b7 \u043b\u0438\u043a\u0432. {px}"
T_ISOLATED = "\u0438\u0437\u043e\u043b\u0438\u0440."
T_YESTERDAY = "\u0432\u0447\u0435\u0440\u0430 "
T_TEST_HEAD = "<b>\U0001f9ea \u0411\u0423\u041c\u0410\u0416\u041d\u042b\u0419 \u0422\u0415\u0421\u0422 \u041a\u041e\u041f\u0418\u0420\u041e\u0412\u0410\u041d\u0418\u042f</b>"
T_TEST_DAY = "\u0414\u0435\u043d\u044c {day} \u0438\u0437 {days} \u00b7 \u0441\u0442\u0430\u0440\u0442 {start}"
T_TEST_BOOKED = "<b>\u0412 \u0437\u0430\u0447\u0451\u0442\u0435: {n} \u0438\u0437 {need} \u0441\u0434\u0435\u043b\u043e\u043a</b>"
T_TEST_OPEN = "\u041e\u0442\u043a\u0440\u044b\u0442\u044b \u0441\u0435\u0439\u0447\u0430\u0441: {line}"
T_TEST_END = "\u0418\u0442\u043e\u0433: {end} \u2014 \u0438\u043b\u0438 \u043f\u043e\u0437\u0436\u0435, \u043f\u043e\u043a\u0430 \u043d\u0435 \u043d\u0430\u0431\u0435\u0440\u0451\u0442\u0441\u044f {need} \u0441\u0434\u0435\u043b\u043e\u043a, \u043d\u043e \u043d\u0435 \u043f\u043e\u0437\u0436\u0435 {cap}"
T_TEST_RUN_ON = "13 \u043d\u0435\u0434\u0435\u043b\u044c \u043f\u0440\u043e\u0448\u043b\u0438: \u043e\u043a\u043d\u043e \u043f\u0440\u043e\u0434\u043b\u0435\u043d\u043e \u0434\u043e {need}-\u0439 \u0441\u0434\u0435\u043b\u043a\u0438, \u043d\u0435 \u043f\u043e\u0437\u0436\u0435 {cap}"
T_TEST_FIXED = "\u041e\u043a\u043d\u043e \u0437\u0430\u043a\u0440\u043e\u0435\u0442\u0441\u044f {end}"
T_TEST_CUT = "\u041e\u043a\u043d\u043e \u0437\u0430\u043a\u0440\u044b\u0442\u043e \u2014 \u0438\u0442\u043e\u0433 \u043f\u043e\u0441\u043b\u0435 \u043f\u0443\u0431\u043b\u0438\u043a\u0430\u0446\u0438\u0438 \u0434\u0430\u043d\u043d\u044b\u0445 Binance"
T_TEST_HOW = ("<blockquote expandable><b>\u041a\u0430\u043a \u0441\u0447\u0438\u0442\u0430\u0435\u0442\u0441\u044f \u0438\u0442\u043e\u0433</b>\n"
              "\u041a\u0430\u0436\u0434\u0430\u044f \u0441\u0434\u0435\u043b\u043a\u0430 \u043a\u0438\u0442\u0430 \u043a\u043e\u043f\u0438\u0440\u0443\u0435\u0442\u0441\u044f \u043d\u0430 \u0431\u0443\u043c\u0430\u0433\u0435 \u043f\u043e \u0446\u0435\u043d\u0430\u043c Binance \u2014 \u0441 \u0437\u0430\u0434\u0435\u0440\u0436\u043a\u043e\u0439 30 \u043c\u0438\u043d \u0438 2 \u0447, \u0441 \u043a\u043e\u043c\u0438\u0441\u0441\u0438\u0435\u0439 \u0438 \u0444\u0430\u043d\u0434\u0438\u043d\u0433\u043e\u043c\n"
              "\u0418\u0442\u043e\u0433 \u043f\u043e \u043a\u0430\u0436\u0434\u043e\u043c\u0443 \u043a\u0438\u0442\u0443 \u043e\u0442\u0434\u0435\u043b\u044c\u043d\u043e \u2014 \u043f\u0440\u043e\u0442\u0438\u0432 30 \u0441\u043b\u0443\u0447\u0430\u0439\u043d\u044b\u0445 \u0441\u0447\u0435\u0442\u043e\u0432, \u0441\u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u043d\u044b\u0445 \u0442\u0430\u043a \u0436\u0435\n"
              "\u041f\u0440\u0430\u0432\u0438\u043b\u043e \u00ab\u043f\u0440\u043e\u0448\u0451\u043b / \u043d\u0435 \u043f\u0440\u043e\u0448\u0451\u043b\u00bb \u0437\u0430\u0444\u0438\u043a\u0441\u0438\u0440\u043e\u0432\u0430\u043d\u043e \u0434\u043e \u0441\u0442\u0430\u0440\u0442\u0430 \u0438 \u043d\u0435 \u043c\u0435\u043d\u044f\u0435\u0442\u0441\u044f</blockquote>")
T_TEST_FOOT = "\u0414\u043e \u0438\u0442\u043e\u0433\u0430 \u2014 \u043d\u0430\u0431\u043b\u044e\u0434\u0435\u043d\u0438\u0435, \u043d\u0435 \u0441\u0438\u0433\u043d\u0430\u043b\u044b \u043a \u0441\u0434\u0435\u043b\u043a\u0430\u043c."
T_TEST_WAIT = "\u0421\u0447\u0451\u0442 \u0442\u0435\u0441\u0442\u0430 \u043f\u043e\u044f\u0432\u0438\u0442\u0441\u044f, \u043a\u043e\u0433\u0434\u0430 \u0437\u0430\u043f\u0438\u0441\u044c \u0442\u0435\u0441\u0442\u0430 \u043e\u0431\u043d\u043e\u0432\u0438\u0442\u0441\u044f."
T_VERDICT = {"passed": "<b>\u0418\u0442\u043e\u0433 \u0437\u0430\u043f\u0438\u0441\u0430\u043d: \u0442\u0435\u0441\u0442 \u043f\u0440\u043e\u0439\u0434\u0435\u043d \u2705</b>", "failed": "<b>\u0418\u0442\u043e\u0433 \u0437\u0430\u043f\u0438\u0441\u0430\u043d: \u0442\u0435\u0441\u0442 \u043d\u0435 \u043f\u0440\u043e\u0439\u0434\u0435\u043d \u274c</b>",
             "unreadable": "<b>\u0418\u0442\u043e\u0433 \u0437\u0430\u043f\u0438\u0441\u0430\u043d: \u043c\u0430\u043b\u043e \u0441\u0434\u0435\u043b\u043e\u043a \u2014 \u0442\u0435\u0441\u0442 \u043d\u0435 \u0447\u0438\u0442\u0430\u0435\u0442\u0441\u044f</b>"}
T_VERDICT_WHALE = "{whale} 30 \u043c\u0438\u043d: {r1} \u00b7 2 \u0447: {r2} \u00b7 \u043b\u0443\u0447\u0448\u0435 {beat} \u0438\u0437 {n} \u0441\u043b\u0443\u0447\u0430\u0439\u043d\u044b\u0445 \u0441\u0447\u0435\u0442\u043e\u0432"
T_VERDICT_NULL = "\u041f\u0430\u0440\u044b \u0441\u043b\u0443\u0447\u0430\u0439\u043d\u044b\u0445 \u0441\u0447\u0435\u0442\u043e\u0432, \u043c\u0435\u0434\u0438\u0430\u043d\u0430: 30 \u043c\u0438\u043d {m1} \u00b7 2 \u0447 {m2}"
T_VERDICT_FOOT = "\u0420\u0430\u0437\u0431\u043e\u0440 \u2014 \u0443 \u0410\u0440\u0445\u0438\u0442\u0435\u043a\u0442\u043e\u0440\u0430. \u0420\u0435\u0430\u043b\u044c\u043d\u044b\u0435 \u0434\u0435\u043d\u044c\u0433\u0438 \u2014 \u0442\u043e\u043b\u044c\u043a\u043e \u043f\u043e\u0441\u043b\u0435 \u043d\u0435\u0433\u043e."
T_VIEW_OLD = "<i>\u0414\u0430\u043d\u043d\u044b\u0435 \u0442\u0435\u0441\u0442\u0430 \u043d\u0435 \u043e\u0431\u043d\u043e\u0432\u043b\u044f\u043b\u0438\u0441\u044c \u0441 {when}</i>"
T_HELLO = ("<b>\U0001f40b \u041b\u0435\u043d\u0442\u0430 \u043a\u0438\u0442\u043e\u0432</b>\n"
           "\u041a\u0430\u0436\u0434\u043e\u0435 \u0434\u0435\u0439\u0441\u0442\u0432\u0438\u0435 \u043e\u0442\u0441\u043b\u0435\u0436\u0438\u0432\u0430\u0435\u043c\u044b\u0445 \u043a\u0438\u0442\u043e\u0432 \u043f\u043e \u043c\u043e\u043d\u0435\u0442\u0430\u043c Binance Futures \u043f\u0440\u0438\u0445\u043e\u0434\u0438\u0442 \u0441\u044e\u0434\u0430 \u0441\u0440\u0430\u0437\u0443:\n"
           "\U0001f195 \u043d\u043e\u0432\u0430\u044f \u043f\u043e\u0437\u0438\u0446\u0438\u044f \u00b7 \u2795 \u0434\u043e\u0431\u043e\u0440 \u00b7 \u2796 \u0447\u0430\u0441\u0442\u0438\u0447\u043d\u043e\u0435 \u0437\u0430\u043a\u0440\u044b\u0442\u0438\u0435 \u00b7 \u2705 / \u274c \u0437\u0430\u043a\u0440\u044b\u0442\u0438\u0435 \u00b7 \U0001f501 \u0440\u0430\u0437\u0432\u043e\u0440\u043e\u0442 \u00b7 \U0001f4b0 \u043c\u0430\u0440\u0436\u0430 \u00b7 "
           "\u26a0\ufe0f \u043b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u044f\n"
           "\U0001f7e2 / \U0001f534 \u2014 \u0441\u0442\u043e\u0440\u043e\u043d\u0430 \u0441\u0434\u0435\u043b\u043a\u0438, \U0001f7e9 / \U0001f7e5 \u2014 \u043f\u0440\u0438\u0431\u044b\u043b\u044c \u0438\u043b\u0438 \u0443\u0431\u044b\u0442\u043e\u043a, \U0001f9ea \u2014 \u0441\u0434\u0435\u043b\u043a\u0430 \u0432 \u0437\u0430\u0447\u0451\u0442\u0435 \u0431\u0443\u043c\u0430\u0436\u043d\u043e\u0433\u043e \u0442\u0435\u0441\u0442\u0430\n"
           "\u041a\u043d\u043e\u043f\u043a\u0438 \u0432\u043d\u0438\u0437\u0443: \U0001f40b \u2014 \u0441\u0447\u0451\u0442 \u043a\u0438\u0442\u0430 \u0441\u0435\u0439\u0447\u0430\u0441, \U0001f9ea \u0422\u0415\u0421\u0422 \u2014 \u0441\u0447\u0451\u0442 \u0431\u0443\u043c\u0430\u0436\u043d\u043e\u0433\u043e \u0442\u0435\u0441\u0442\u0430.\n"
           "\u042d\u0442\u043e \u043d\u0430\u0431\u043b\u044e\u0434\u0435\u043d\u0438\u0435, \u043d\u0435 \u0441\u0438\u0433\u043d\u0430\u043b\u044b \u043a \u0441\u0434\u0435\u043b\u043a\u0430\u043c.")
T_BOUND = "\u0411\u043e\u0442 \u043f\u043e\u0434\u043a\u043b\u044e\u0447\u0451\u043d. \u041b\u0435\u043d\u0442\u0430 \u043a\u0438\u0442\u043e\u0432 \u043d\u0430\u0447\u043d\u0451\u0442\u0441\u044f \u043f\u043e\u0441\u043b\u0435 \u043e\u0431\u043d\u043e\u0432\u043b\u0435\u043d\u0438\u044f \u0441\u0435\u0440\u0432\u0435\u0440\u0430."
DAYS_WORD, HOURS_WORD, MINUTES_WORD = "\u0434\u043d", "\u0447", "\u043c\u0438\u043d"


# --- numbers as the owner reads them ------------------------------------------------------------------------------
def sign(x):
    return (x > 0) - (x < 0)


def plural(n, words):
    """The Russian form of words for n: (1, 2-4, 5+)."""
    n = abs(int(n))
    if n % 10 == 1 and n % 100 != 11:
        return words[0]
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return words[1]
    return words[2]


def esc(text):
    return html.escape(str(text), quote=False)


def grouped(n):
    """A whole number, its thousands apart by a no-break space: 400 530."""
    return "{:,}".format(int(round(abs(n)))).replace(",", NB)


def usd(x, signed=False):
    """An amount: 100 000 USDT, 12.3 \u043c\u043b\u043d USDT; signed, +37 677 USDT or \u221252 USDT."""
    body = ("%.1f" % (abs(x) / 1e6) + NB + T_MLN) if abs(x) >= 1e7 else grouped(x)
    mark = ("+" if x > 0 else MINUS if x < 0 else "") if signed else (MINUS if x <= -0.5 else "")
    return mark + body + NB + "USDT"


def pct(x, signed=True):
    """A fraction as a percent, one decimal: +4.2 %, \u221235.5 %."""
    text = "%.1f" % abs(100 * x)
    mark = ("+" if x > 0 else MINUS if x < 0 else "") if signed and text != "0.0" else ""
    return mark + text + NB + "%"


def capital(x):
    """The test's net result as a share of its capital, two decimals: +0.12 %."""
    text = "%.2f" % abs(100 * x)
    return (("+" if x > 0 else MINUS if x < 0 else "") if text != "0.00" else "") + text + NB + "%"


def part(x):
    """A part of a position: 96 %, 23 %, under ten with one decimal: 4.5 %."""
    v = 100 * abs(x)
    return ("%d" % round(v) if v >= 10 else "%.1f" % v) + NB + "%"


def share(x):
    """A position's share of an account: 39.8 %, under 0.1 % as <0.1 % (escaped, the text is HTML)."""
    return ("%.1f" % (100 * x) if 100 * x >= 0.1 else "&lt;0.1") + NB + "%"


def price(x):
    """A price as the owner copies it into an order: five significant digits, no grouping, no trailing zero."""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return T_NA
    if not (x > 0 and math.isfinite(x)):
        return T_NA
    text = "%.*f" % (max(0, 4 - int(math.floor(math.log10(x)))), x)
    return text.rstrip("0").rstrip(".") if "." in text else text


def qty(q):
    """A size in coins: 6.5, 138 121, 17.0 \u043c\u043b\u043d."""
    q = abs(float(q))
    if q >= 1e6:
        return "%.1f" % (q / 1e6) + NB + T_MLN
    if q >= 1000:
        return grouped(q)
    text = ("%.1f" if q >= 100 else "%.2f" if q >= 10 else "%.3f") % q
    return text.rstrip("0").rstrip(".")


def held(ms):
    """How long a position was held: 10 \u0434\u043d 23 \u0447, 5 \u0447 13 \u043c\u0438\u043d, 43 \u043c\u0438\u043d."""
    minutes = int(ms // 60000)
    if minutes >= 1440:
        return "%d%s%s %d%s%s" % (minutes // 1440, NB, DAYS_WORD, (minutes % 1440) // 60, NB, HOURS_WORD)
    if minutes >= 60:
        return "%d%s%s %d%s%s" % (minutes // 60, NB, HOURS_WORD, minutes % 60, NB, MINUTES_WORD)
    return "%d%s%s" % (max(minutes, 1), NB, MINUTES_WORD)


def hhmm(ms, now=None):
    """Tbilisi's clock; a day before now's says so."""
    at = datetime.fromtimestamp(ms / 1000, tz=announce.TBILISI)
    text = at.strftime("%H:%M")
    if now is not None and at.date() != datetime.fromtimestamp(now / 1000, tz=announce.TBILISI).date():
        text = (T_YESTERDAY + text) if (now - ms) < 2 * paper.DAY_MS else at.strftime("%d.%m %H:%M")
    return text


def tag(rank):
    return WHALE + paper.number(rank)


def lev_text(lev, brief=False):
    """The position's leverage setting: \u00d710 (cross), \u00d73 \u0438\u0437\u043e\u043b\u0438\u0440.; brief, a cross one as \u00d710 alone."""
    kind, value = lev
    if kind == "cross":
        return "\u00d7%d" % value if brief else "\u00d7%d (cross)" % value
    return "\u00d7%d %s" % (value, T_ISOLATED)


def fills_text(n, ms):
    return T_FILLS.format(n=n, word=plural(n, FILL_WORDS), sec="&lt;1" if ms < 1000 else str(int(round(ms / 1000))))


def visible(text):
    return len(html.unescape(re.sub(r"<[^>]*>", "", text)))


def plain(text):
    """A message without its markup, for the one retry Telegram's refusal of the markup earns."""
    return html.unescape(re.sub(r"<[^>]*>", "", text))


# --- what Hyperliquid answers -------------------------------------------------------------------------------------
def positions(cs):
    """coin -> one position of a clearinghouseState: size, side, entry, mark, value, open result, leverage,
    liquidation price, margin, an isolated position's raw margin and the funding it paid since it opened."""
    out = {}
    for ap in cs.get("assetPositions") or ():
        p = ap["position"]
        szi = Decimal(p["szi"])
        if szi == 0:
            continue
        value = float(p["positionValue"])
        lev = p.get("leverage") or {}
        out[p["coin"]] = {
            "szi": szi, "side": 1 if szi > 0 else -1, "entry": float(p["entryPx"]), "value": value,
            "mark": value / abs(float(szi)), "upnl": float(p["unrealizedPnl"]),
            "lev": (lev.get("type", "cross"), int(lev.get("value", 0))),
            "liq": float(p["liquidationPx"]) if p.get("liquidationPx") else None,
            "margin": float(p.get("marginUsed") or 0), "raw": float(lev["rawUsd"]) if "rawUsd" in lev else None,
            "funding": float((p.get("cumFunding") or {}).get("sinceOpen") or 0)}
    return out


def account(cs):
    ms = cs.get("marginSummary") or {}
    return {"value": float(ms.get("accountValue") or 0), "ntl": float(ms.get("totalNtlPos") or 0)}


def exits(orders, coin, side):
    """The whale's resting exits in coin as he placed them, (stops, targets), each in the order it would trigger:
    Stop triggers on the closing side, and Take Profit triggers and reduce-only limits on it; an order waiting on a
    resting parent is left out. TZ-78's reading of frontendOpenOrders, measured 06.11.2026, moved here whole."""
    waiting = {c["oid"] for o in orders for c in o.get("children") or ()}
    stops, targets = [], []
    for o in orders:
        if o["coin"] != coin or o["side"] != ("A" if side > 0 else "B") or o["oid"] in waiting:
            continue
        px = o["triggerPx"] if o["isTrigger"] else o["limitPx"]
        if not (float(px) > 0 and math.isfinite(float(px))):
            continue
        if o["isTrigger"] and o["orderType"].startswith("Stop"):
            stops.append(px)
        elif (o["orderType"].startswith("Take Profit") if o["isTrigger"]
              else o["reduceOnly"] and o["orderType"] == "Limit"):
            targets.append(px)
    return sorted(stops, key=lambda p: -side * float(p)), sorted(targets, key=lambda p: side * float(p))


def liquidated(fill, addr):
    """The fill closed addr's own position by liquidation: its liquidation names addr, or its direction says so."""
    liq = fill.get("liquidation")
    if isinstance(liq, dict):
        return str(liq.get("liquidatedUser", "")).lower() == addr
    return str(fill.get("dir", "")).startswith("Liquidat")


def execution(fills, addr):
    """One coin's fills of one millisecond, in position order, as one action: the position before and after it, its
    size, notional and average price, the whale's realized result and fee, and whether the exchange liquidated."""
    size = sum(Decimal(f["sz"]) for f in fills)
    notional = sum(Decimal(f["sz"]) * Decimal(f["px"]) for f in fills)
    return {"coin": fills[0]["coin"], "t": int(fills[0]["time"]), "start": Decimal(fills[0]["startPosition"]),
            "end": paper.position_after(fills[-1]), "qty": size, "notional": float(notional),
            "pnl": sum(float(f.get("closedPnl") or 0) for f in fills),
            "fee": sum(float(f.get("fee") or 0) for f in fills), "n": len(fills),
            "liq": any(liquidated(f, addr) for f in fills)}


def kind_of(start, end, liq=False):
    if liq:
        return "liq"
    if start == 0:
        return "open"
    if end == 0:
        return "close"
    if (start > 0) != (end > 0):
        return "flip"
    return "add" if abs(end) > abs(start) else "trim"


MERGE = {"open": ("add",), "add": ("add",), "trim": ("trim",)}


def money_of(update, addr):
    """(signed USDT, source) of one ledger update that moves the account's own money, else None."""
    d = update.get("delta") or {}
    kind = d.get("type")
    try:
        if kind in ("deposit", "withdraw"):
            return (1 if kind == "deposit" else -1) * float(d["usdc"]), kind
        if kind == "accountClassTransfer":
            return (1 if d.get("toPerp") else -1) * float(d["usdc"]), "toPerp" if d.get("toPerp") else "fromPerp"
        if kind == "subAccountTransfer":
            if str(d.get("destination", "")).lower() == addr:
                return float(d["usdc"]), kind
            if str(d.get("user", "")).lower() == addr:
                return -float(d["usdc"]), kind
            return None
        if kind == "vaultDeposit":
            return -float(d["usdc"]), kind
        if kind == "vaultWithdraw":
            return float(d.get("netWithdrawnUsd") or d.get("requestedUsd")), kind
    except (KeyError, TypeError, ValueError):
        return None
    return None


# --- the messages -------------------------------------------------------------------------------------------------
def exit_text(prices, entry, side, code=True):
    if not prices:
        return T_NONE
    move = pct(side * (float(prices[0]) / entry - 1))
    text = (T_EXIT if code else T_EXIT_PLAIN).format(px=price(prices[0]), pct=move)
    return text + (T_MORE.format(n=len(prices) - 1) if len(prices) > 1 else "")


def exits_line(b, entry, code=True):
    if b.get("exits") is None:
        return T_EXITS_NA
    stops, targets = b["exits"]
    return T_EXITS.format(sl=exit_text(stops, entry, b["side"], code), tp=exit_text(targets, entry, b["side"], code))


def quote(lines):
    return "<blockquote expandable>" + "\n".join(lines) + "</blockquote>"


def head(title, rank, b, now):
    lines = ["<b>%s \u00b7 %s</b>" % (title, tag(rank)), "<b>%s %s</b>" % (SIDE[b["side"]], esc(b["coin"]))]
    if b.get("late"):
        lines.append(T_LATE.format(hhmm=hhmm(b["t0"], now)))
    return lines


def render(b, rank, pos, acct, now):
    """The message of one burst: what the whale did, from his own fills and his account as it stands after them."""
    k = b["kind"]
    if k == "open":
        return render_open(b, rank, pos, acct, now)
    if k == "add":
        return render_add(b, rank, pos, acct, now)
    if k == "trim":
        return render_trim(b, rank, pos, acct, now)
    if k == "close":
        return render_close(b, rank, now)
    if k == "flip":
        return render_flip(b, rank, pos, acct, now)
    return render_liq(b, rank, pos, acct, now)


def render_open(b, rank, pos, acct, now):
    entry = pos["entry"] if pos else b["notional"] / float(b["qty"])
    value = pos["value"] if pos else b["notional"]
    lines = head(H_OPEN, rank, b, now)
    lines.append(T_OPEN_ENTRY.format(px=price(entry), value=usd(value)))
    if acct and acct["value"] > 0:
        lines.append(T_OPEN_SHARE.format(approx="" if pos else "\u2248", share=share(value / acct["value"]),
                                         lev=lev_text(pos["lev"])) if pos else
                     T_OPEN_SHARE_NOLEV.format(share=share(value / acct["value"])))
    lines.append(exits_line(b, entry))
    if b.get("in_test"):
        lines.append(T_IN_TEST)
    q = [T_VOLUME.format(qty=qty(b["end"]), coin=esc(b["coin"]), fills=fills_text(b["n"], b["t_last"] - b["t0"]))]
    if pos and pos["liq"]:
        q.append(T_LIQ_AT.format(px=price(pos["liq"])))
    if acct and acct["value"] > 0:
        q.append(T_ACCOUNT.format(value=usd(acct["value"]), lev="%.2f" % (acct["ntl"] / acct["value"])))
    q.append(T_BINANCE.format(symbol=b["symbol"]))
    return "\n".join(lines) + "\n" + quote(q)


def render_add(b, rank, pos, acct, now):
    lines = head(H_ADD, rank, b, now)
    px = b["notional"] / float(b["qty"])
    lines.append(T_ADD_LINE.format(qty=qty(b["qty"]), coin=esc(b["coin"]), px=price(px), value=usd(b["notional"])))
    grow = part(float((abs(b["end"]) - abs(b["start"])) / abs(b["start"])))
    if pos and acct and acct["value"] > 0:
        lines.append(T_ADD_POS.format(grow=grow, qty=qty(b["end"]), coin=esc(b["coin"]),
                                      share=share(pos["value"] / acct["value"])))
    else:
        lines.append(T_ADD_POS_NOSHARE.format(grow=grow, qty=qty(b["end"]), coin=esc(b["coin"])))
    was = b.get("entry_before")
    if was:
        after = pos["entry"] if pos else (float(abs(b["start"])) * was + b["notional"]) / float(abs(b["end"]))
        lines.append(T_AVG.format(was=price(was), now=price(after)))
        ahead = b["side"] * (px - was) / was      # where the price stood against his average when he added
        lines.append((T_WITH if ahead >= 0 else T_AGAINST).format(pct=pct(abs(ahead), signed=False)))
    if b.get("in_test"):
        lines.append(T_IN_TEST)
    q = [fills_text(b["n"], b["t_last"] - b["t0"])]
    if pos:
        near = pos["liq"] and abs(pos["liq"] / pos["mark"] - 1) < LIQ_SHOWN
        q.append(T_LEV_LIQ.format(lev=lev_text(pos["lev"]), liq=price(pos["liq"])) if near else
                 T_LEV_ONLY.format(lev=lev_text(pos["lev"])))
    if was:
        q.append(exits_line(b, pos["entry"] if pos else was, code=False))
    return "\n".join(lines) + "\n" + quote(q)


def render_trim(b, rank, pos, acct, now):
    lines = head(H_TRIM, rank, b, now)
    px = b["notional"] / float(b["qty"])
    gone = part(float(b["qty"]) / float(abs(b["start"])))
    lines.append(T_TRIM_LINE[b["side"]].format(qty=qty(b["qty"]), coin=esc(b["coin"]), px=price(px), part=gone))
    lines.append(T_FIXED.format(mark=GAIN if b["pnl"] >= 0 else LOSS, pnl=usd(b["pnl"], signed=True)))
    if pos and acct and acct["value"] > 0:
        lines.append(T_LEFT.format(qty=qty(b["end"]), coin=esc(b["coin"]), share=share(pos["value"] / acct["value"])))
    else:
        lines.append(T_LEFT_NOSHARE.format(qty=qty(b["end"]), coin=esc(b["coin"])))
    lines.append(T_IN_TEST if b.get("in_test") else T_NOT_IN_TEST)
    q = []
    if b.get("entry_before"):
        q.append(T_ENTRY_EXIT.format(entry=price(b["entry_before"]), exit=price(px),
                                     pct=pct(b["side"] * (px / b["entry_before"] - 1))))
    q.append(fills_text(b["n"], b["t_last"] - b["t0"]) + T_FEE.format(fee=usd(b["fee"])))
    return "\n".join(lines) + "\n" + quote(q)


def render_close(b, rank, now):
    px = b["notional"] / float(b["qty"])
    total = b.get("realized")
    pnl = total if total is not None else b["pnl"]
    was = b.get("entry_before")
    move = b["side"] * (px / was - 1) if was else None
    win = pnl > 0 if (pnl or move is None) else move > 0
    lines = head(H_CLOSE[win], rank, b, now)
    if was:
        lines.append(T_CLOSE_MOVE.format(entry=price(was), exit=price(px), mark=GAIN if move > 0 else LOSS,
                                         pct=pct(move)))
    else:
        lines.append(T_CLOSE_EXIT.format(exit=price(px)))
    lines.append((T_RESULT if total is not None else T_RESULT_LAST).format(mark=GAIN if pnl >= 0 else LOSS,
                                                                            pnl=usd(pnl, signed=True)))
    if b.get("opened_ms"):
        lines.append(T_HELD.format(held=held(b["t0"] - b["opened_ms"])))
    lines.append(T_IN_TEST if b.get("in_test") else T_NOT_IN_TEST)
    q = [T_CLOSED_QTY.format(qty=qty(b["qty"]), coin=esc(b["coin"]), value=usd(b["notional"]),
                             fills=fills_text(b["n"], b["t_last"] - b["t0"])) + T_FEE.format(fee=usd(b["fee"]))]
    return "\n".join(lines) + "\n" + quote(q)


def render_flip(b, rank, pos, acct, now):
    was_side, side = sign(b["start"]), sign(b["end"])
    lines = ["<b>%s \u00b7 %s</b>" % (H_FLIP, tag(rank)),
             T_FLIP_SIDE.format(was=SIDE[was_side], now=SIDE[side], coin=esc(b["coin"]))]
    if b.get("late"):
        lines.append(T_LATE.format(hhmm=hhmm(b["t0"], now)))
    px = b["notional"] / float(b["qty"])
    lines.append(T_FLIP_LINE[side].format(qty=qty(b["qty"]), coin=esc(b["coin"]), px=price(px)))
    was = b.get("entry_before")
    total = b.get("realized")
    pnl = total if total is not None else b["pnl"]
    move = was_side * (px / was - 1) if was else None
    text = ("<code>%s</code> \u2192 <code>%s</code> \u00b7 %s %s" % (price(was), price(px), GAIN if move > 0 else LOSS, pct(move))
            if was else "<code>%s</code>" % price(px))
    if b.get("opened_ms"):
        text += " \u00b7 " + held(b["t0"] - b["opened_ms"])
    lines.append((T_FLIP_CLOSED_WIN if pnl > 0 else T_FLIP_CLOSED).format(
        side=SIDE_WORD[was_side], move=text, result=" \u00b7 " + usd(pnl, signed=True)))
    value = pos["value"] if pos else float(abs(b["end"])) * px
    lines.append(T_FLIP_OPENED.format(
        side=SIDE_WORD[side], qty=qty(b["end"]), coin=esc(b["coin"]), value=usd(value),
        share=(" \u00b7 " + ("" if pos else "\u2248") + share(value / acct["value"]) + " \u0441\u0447\u0451\u0442\u0430") if acct and acct["value"] > 0 else "",
        lev=(" \u00b7 " + lev_text(pos["lev"])) if pos else ""))
    if b.get("in_test"):
        lines.append(T_IN_TEST)
    q = [fills_text(b["n"], b["t_last"] - b["t0"]) + T_FEE.format(fee=usd(b["fee"]))]
    if pos and pos["liq"]:
        q.append(T_LIQ_AT.format(px=price(pos["liq"])))
    q.append(exits_line(dict(b, side=side), pos["entry"] if pos else px, code=False))
    return "\n".join(lines) + "\n" + quote(q)


def render_liq(b, rank, pos, acct, now):
    b = dict(b, side=sign(b["start"]))
    lines = head(H_LIQ, rank, b, now)
    px = b["notional"] / float(b["qty"])
    lines.append(T_LIQ_LINE.format(qty=qty(b["qty"]), coin=esc(b["coin"]), px=price(px),
                                   part=part(float(b["qty"]) / float(abs(b["start"])))))
    lines.append(T_RESULT_LAST.format(mark=GAIN if b["pnl"] >= 0 else LOSS, pnl=usd(b["pnl"], signed=True)))
    if b["end"] != 0:
        lines.append(T_LEFT_NOSHARE.format(qty=qty(b["end"]), coin=esc(b["coin"])))
    lines.append(T_IN_TEST if b.get("in_test") else T_NOT_IN_TEST)
    return "\n".join(lines)


def render_margin(rank, coin, was, now_pos, delta, in_test, at, now):
    lines = ["<b>%s \u00b7 %s</b>" % (H_MARGIN[delta > 0], tag(rank)), "<b>%s %s</b>" % (SIDE[now_pos["side"]], esc(coin))]
    if now - at > LATE_S * 1000:
        lines.append(T_LATE.format(hhmm=hhmm(at, now)))
    lines.append(T_MARGIN_LINE.format(amount=usd(delta, signed=True), margin=usd(now_pos["margin"])))
    if was["liq"] and now_pos["liq"]:
        lines.append(T_MARGIN_LIQ.format(was=price(was["liq"]), now=price(now_pos["liq"])))
        lines.append(T_MARGIN_ROOM.format(was=pct(abs(was["liq"] / was["mark"] - 1), signed=False),
                                          now=pct(abs(now_pos["liq"] / now_pos["mark"] - 1), signed=False)))
    if in_test:
        lines.append(T_IN_TEST)
    return "\n".join(lines)


def render_money(rank, amount, source, acct, at, now):
    lines = ["<b>%s \u00b7 %s</b>" % (H_MONEY[amount > 0], tag(rank))]
    if now - at > LATE_S * 1000:
        lines.append(T_LATE.format(hhmm=hhmm(at, now)))
    lines.append(T_MONEY_LINE.format(amount=usd(amount, signed=True), source=MONEY_SOURCE.get(source, source)))
    if acct and acct["value"] > 0:
        lines.append(T_ACCOUNT.format(value=usd(acct["value"]), lev="%.2f" % (acct["ntl"] / acct["value"])))
    return "\n".join(lines)


def log_line(b):
    """The burst as one line of the panel's last 24 hours."""
    side, coin = SIDE_WORD[sign(b["start"]) or sign(b["end"])], b["coin"]
    px = price(b["notional"] / float(b["qty"]))
    k = b["kind"]
    if k == "open":
        return "\U0001f195 %s %s \u043f\u043e %s \u00b7 %s" % (SIDE_WORD[sign(b["end"])], coin, px, usd(b["notional"]))
    if k == "add":
        return "\u2795 %s %s +%s \u043f\u043e %s" % (side, coin, qty(b["qty"]), px)
    if k == "trim":
        return "\u2796 %s %s %s%s \u043f\u043e %s \u00b7 %s %s" % (side, coin, MINUS, part(float(b["qty"]) / float(abs(b["start"]))),
                                              px, GAIN if b["pnl"] >= 0 else LOSS, usd(b["pnl"], signed=True))
    if k == "close":
        pnl = b["realized"] if b.get("realized") is not None else b["pnl"]
        return "%s %s %s \u0437\u0430\u043a\u0440\u044b\u0442 \u043f\u043e %s \u00b7 %s %s" % ("\u2705" if pnl > 0 else "\u274c", side, coin, px,
                                                 GAIN if pnl >= 0 else LOSS, usd(pnl, signed=True))
    if k == "flip":
        return "\U0001f501 %s \u2192 %s %s \u043f\u043e %s" % (side, SIDE_WORD[sign(b["end"])], coin, px)
    return "\u26a0\ufe0f %s %s \u043b\u0438\u043a\u0432\u0438\u0434\u0438\u0440\u043e\u0432\u0430\u043d \u043f\u043e %s" % (side, coin, px)


def panel(rank, addr, pos, acct, orders, symbols, test_open, log, at, now):
    """The whale's account at one instant: its size and leverage, the positions by their share of it -- five in full,
    the rest folded --, the coins Binance does not list, and its actions of the last 24 hours."""
    lines = [T_PANEL_HEAD.format(whale=WHALE + paper.number(rank), rank=rank, addr=esc(paper.addr_short(addr))),
             T_PANEL_ACCOUNT.format(value=usd(acct["value"]),
                                    lev="%.2f" % (acct["ntl"] / acct["value"]) if acct["value"] > 0 else T_NA)]
    rows = sorted(pos.items(), key=lambda kv: -kv[1]["value"])
    listed = [(c, p) for c, p in rows if paper.symbol_for(c, symbols)]
    off = [c for c, p in rows if not paper.symbol_for(c, symbols)]
    if not rows:
        lines.append(T_PANEL_NONE)
    else:
        longs = sum(1 for c, p in rows if p["side"] > 0)
        sides = [("\U0001f7e2 %d LONG" % longs) if longs else "", ("\U0001f534 %d SHORT" % (len(rows) - longs)) if len(rows) > longs else ""]
        lines.append(T_PANEL_COUNT.format(n=len(rows), word=plural(len(rows), POSITION_WORDS),
                                          sides=" \u00b7 ".join(x for x in sides if x)))
        upnl = sum(p["upnl"] for c, p in rows)
        lines.append(T_PANEL_UPNL.format(mark=GAIN if upnl >= 0 else LOSS, pnl=usd(upnl, signed=True)))
    value = acct["value"] if acct["value"] > 0 else None

    def extra(c, p, code):
        out = ""
        stops, targets = exits(orders, c, p["side"]) if orders is not None else ([], [])
        if stops:
            out += T_STOP.format(px=price(stops[0])) if code else " \u00b7 \u0441\u0442\u043e\u043f " + price(stops[0])
        if targets:
            out += T_TAKE.format(px=price(targets[0])) if code else " \u00b7 \u0442\u0435\u0439\u043a " + price(targets[0])
        if p["liq"] and (p["lev"][0] != "cross" or abs(p["liq"] / p["mark"] - 1) < LIQ_SHOWN):
            out += T_LIQ.format(px=price(p["liq"])) if code else T_LIQ_PLAIN.format(px=price(p["liq"]))
        return out

    def mark_test(c, p):
        return " " + TEST_MARK if test_open and test_open.get(c) == p["side"] else ""

    for c, p in listed[:TOP_ROWS]:
        move = p["side"] * (p["mark"] / p["entry"] - 1) if p["entry"] > 0 else 0.0
        lines.append("")
        lines.append(T_PANEL_ROW1.format(side=SIDE[p["side"]], coin=esc(c), share=share(p["value"] / value) if value
                                         else T_NA, lev=lev_text(p["lev"], brief=True), test=mark_test(c, p)))
        lines.append(T_PANEL_ROW2.format(entry=price(p["entry"]), mark=price(p["mark"]), pmark=GAIN if move >= 0 else LOSS,
                                         pct=pct(move), extra=extra(c, p, True)))
    rest = listed[TOP_ROWS:]
    rest_rows = []
    for c, p in rest:
        move = p["side"] * (p["mark"] / p["entry"] - 1) if p["entry"] > 0 else 0.0
        rest_rows.append(T_PANEL_REST_ROW.format(side=SIDE[p["side"]], coin=esc(c), share=share(p["value"] / value)
                                                 if value else T_NA, pmark=GAIN if move >= 0 else LOSS, pct=pct(move),
                                                 extra=extra(c, p, False), test=mark_test(c, p)))
    recent = sorted((e for e in log if now - e["t"] <= LOG_KEEP_MS), key=lambda e: -e["t"])
    actions = ([T_PANEL_ACTIONS.format(n=len(recent))] + ["%s %s" % (hhmm(e["t"], now), esc(e["line"]))
                                                          for e in recent[:30]]) if recent else None
    foot = [T_PANEL_AT.format(hhmm=hhmm(at))]
    if test_open is not None and rows:      # None: the test's view not written yet
        foot.insert(0, T_PANEL_TEST.format(n=sum(1 for c, p in rows if test_open.get(c) == p["side"]), total=len(rows)))
    shown = min(len(rest_rows), REST_ROWS)
    while True:
        folds = []
        if rest or off:
            q = [T_PANEL_REST.format(n=len(rest), word=plural(len(rest), POSITION_WORDS))] if rest else []
            q += rest_rows[:shown] + ([T_PANEL_MORE.format(n=len(rest_rows) - shown)] if shown < len(rest_rows) else [])
            q.append(T_PANEL_OFF.format(coins=", ".join(esc(c) for c in off)) if off else T_PANEL_OFF_NONE)
            folds.append(q)
        if actions:
            folds.append(actions)
        text = "\n".join(lines + [quote(q) for q in folds] + ([] if actions else [T_PANEL_ACTIONS_NONE]) + foot)
        if visible(text) <= TEXT_SAFE or shown == 0:
            return text
        shown -= 1


def test_panel(view, now):
    """The paper test as it stands: its day, the trades booked per whale against the thirty the verdict needs, the
    positions it follows now, its end, and the verdict once written."""
    if view.get("fallback"):
        return "\n".join([T_TEST_HEAD, T_TEST_WAIT, T_TEST_FOOT])
    picks = sorted(view["picks"], key=lambda p: p["rank"])
    start, end, cap = view["follow_from_ms"], view["window_end_ms"], view["cap_ms"]
    first, last = paper.utc_date(start), paper.utc_date(end)
    day = len(paper.days_between(first, max(first, min(paper.utc_date(now), last))))
    days = len(paper.days_between(first, last))
    lines = [T_TEST_HEAD, T_TEST_DAY.format(day=day, days=days, start=paper.tbilisi_date(start)), ""]
    booked = [p.get("booked") for p in picks]
    if all(b is not None for b in booked):
        lines.append(T_TEST_BOOKED.format(n=sum(booked), need=view["episodes_min"]))
        lines.append(" \u00b7 ".join("%s %d" % (tag(p["rank"]), p["booked"]) for p in picks))
    lines.append(T_TEST_OPEN.format(line=" \u00b7 ".join("%s %d" % (tag(p["rank"]), len(p.get("open") or ())) for p in picks)))
    lines.append("")
    w = view.get("window")
    if view.get("cut"):
        lines.append(T_TEST_CUT)
    elif w is None:
        lines.append(T_TEST_END.format(end=paper.tbilisi_date(end), need=view["episodes_min"],
                                       cap=paper.tbilisi_date(cap)))
    elif w.get("run_on") and not w.get("fixed"):
        lines.append(T_TEST_RUN_ON.format(need=view["episodes_min"], cap=paper.tbilisi_date(cap)))
    else:
        lines.append(T_TEST_FIXED.format(end=paper.tbilisi_date(end)))
    v = view.get("verdict")
    if v:
        lines.append("")
        lines.append(T_VERDICT["passed" if v["passed"] else "failed" if v["readable"] else "unreadable"])
        c1, c2 = v["cells"]["1800/stop"], v["cells"]["7200/stop"]
        for p in picks:
            a = p["address"]
            r1, r2 = c1["picks"].get(a), c2["picks"].get(a)
            nulls = list((c1.get("null") or {}).values())
            if r1 is None or r2 is None:
                continue
            lines.append(T_VERDICT_WHALE.format(whale=tag(p["rank"]), r1=capital(r1), r2=capital(r2),
                                                beat=sum(1 for x in nulls if r1 > x), n=len(nulls)))
        if c1.get("null_median") is not None and c2.get("null_median") is not None:
            lines.append(T_VERDICT_NULL.format(m1=capital(c1["null_median"]), m2=capital(c2["null_median"])))
        lines.append(T_VERDICT_FOOT)
    lines.append(T_TEST_HOW)
    lines.append(T_TEST_FOOT)
    if now - view.get("written_ms", now) > 3 * paper.PUBLISH_EVERY_S * 1000:
        lines.append(T_VIEW_OLD.format(when=hhmm(view["written_ms"], now)))
    return "\n".join(lines)


# --- the service ---------------------------------------------------------------------------------------------------
class Feed:
    """The whales, their positions as the stream last answered, the messages still growing and the owner's chat."""

    def __init__(self, api, owner, info=None, clock=None, sleep=time.sleep, state_path=STATE_PATH):
        self.api, self.owner, self.sleep, self.state_path = api, owner, sleep, state_path
        self.clock = clock or paper.now_ms
        self.limiter = paper.Limiter(WEIGHT_PER_MIN)
        self.info = info or (lambda body: paper.info(body, self.limiter))
        self.q = queue.Queue()
        self.lock = threading.Lock()
        self.whales, self.view, self.symbols = {}, None, set()
        self.state = {"v": 1, "keyboard": None, "whales": {}}
        self.saved = None
        self.last_call = 0.0
        self.due = {"view": 0, "symbols": 0, "notices": 0}

    # -- state
    def load(self):
        try:
            with open(self.state_path, encoding="utf-8") as fh:
                doc = json.load(fh)
            if doc.get("v") == 1:
                self.state = doc
        except (OSError, ValueError):
            pass

    def save(self):
        text = json.dumps(self.state, sort_keys=True, separators=(",", ":"))
        if text != self.saved:
            common.atomic_write(self.state_path, text + "\n", mode=0o640)
            self.saved = text

    def mine(self, addr):
        return self.state["whales"].setdefault(addr, {"cursor": None, "tids": [], "realized": {}, "in_test": {},
                                                       "log": []})

    def wanted(self):
        with self.lock:
            return set(self.whales)

    # -- what the test and the exchange say
    def reload_view(self):
        """The paper test's view, else the selection the deployer's clone holds; the whales follow it."""
        now = self.clock()
        try:
            with open(common.COPY_VIEW, encoding="utf-8") as fh:
                view = json.load(fh)
        except (OSError, ValueError):
            view = None
            try:
                with open(SELECTION_PATH, encoding="utf-8") as fh:
                    sel = json.load(fh)
                view = {"follow_from_ms": sel["follow_from_ms"], "window_end_ms": sel["window_end_ms"],
                        "cap_ms": sel["follow_from_ms"] + paper.RUN_ON_MAX_DAYS * paper.DAY_MS,
                        "episodes_min": paper.EPISODES_MIN, "window": None, "cut": False, "verdict": None,
                        "picks": [{"address": p["address"], "rank": p.get("rank"), "join_ms": sel["follow_from_ms"],
                                   "booked": None, "open": []} for p in sel["picks"]], "fallback": True}
            except (OSError, ValueError, KeyError):
                return
        self.view = view
        with self.lock:
            for p in view["picks"]:
                addr = p["address"].lower()
                w = self.whales.setdefault(addr, {"snaps": [], "bursts": {}, "seen": {}})
                w.update(rank=p["rank"], join_ms=p["join_ms"])
        for p in view["picks"]:
            st = self.mine(p["address"].lower())
            for coin, side, t_open in p.get("open") or ():
                st["in_test"][coin] = {"side": side, "t_open": t_open, "seen": now}
            for coin in [c for c, x in st["in_test"].items() if now - x["seen"] > TEST_KEEP_MS]:
                del st["in_test"][coin]

    def reload_symbols(self):
        try:
            with open(PERPETUALS_PATH, encoding="utf-8") as fh:
                found = {r["symbol"] for r in json.load(fh)}
            if found:
                self.symbols = found
                return
        except (OSError, ValueError, KeyError, TypeError):
            pass
        try:
            with open(SELECTION_PATH, encoding="utf-8") as fh:
                self.symbols = set(json.load(fh)["symbols"])
        except (OSError, ValueError, KeyError):
            pass

    def keyboard(self):
        ranks = sorted(w["rank"] for w in self.whales.values() if w.get("rank"))
        return {"keyboard": [[{"text": tag(r)} for r in ranks], [{"text": TEST_BUTTON}]], "resize_keyboard": True,
                "is_persistent": True}

    # -- Telegram
    def call(self, method, params):
        """One Bot API call, a second apart from the last; 429 waits as Telegram asks, once."""
        for attempt in (0, 1):
            wait = SEND_SPACING_S - (time.monotonic() - self.last_call)
            if wait > 0:
                self.sleep(wait)
            status, doc = self.api.call(method, params)
            self.last_call = time.monotonic()
            if status == 429 and attempt == 0:
                self.sleep(min(60, int((doc.get("parameters") or {}).get("retry_after", 5))))
                continue
            return status, doc
        return status, doc

    def send(self, text, keyboard=False):
        params = {"chat_id": self.owner, "text": text, "parse_mode": "HTML", "link_preview_options": NO_PREVIEW}
        if keyboard:
            params["reply_markup"] = self.keyboard()
        status, doc = self.call("sendMessage", params)
        if status == 400:
            params.pop("parse_mode")
            params["text"] = plain(text)
            status, doc = self.call("sendMessage", params)
        if status == 200 and doc.get("ok"):
            return doc["result"]["message_id"]
        common.log("whales: send status=%s" % status)
        return None

    def edit(self, message_id, text):
        params = {"chat_id": self.owner, "message_id": message_id, "text": text, "parse_mode": "HTML",
                  "link_preview_options": NO_PREVIEW}
        status, doc = self.call("editMessageText", params)
        if status == 400 and "not modified" in str(doc.get("description", "")):
            return True
        if status == 400:
            params.pop("parse_mode")
            params["text"] = plain(text)
            status, doc = self.call("editMessageText", params)
        return status == 200

    # -- the stream's answers
    def handle(self, item):
        kind, addr, data = item
        if kind == "fills" and addr in self.whales and not data.get("isSnapshot"):
            self.take_fills(addr, data.get("fills") or [])
        elif kind == "state" and addr in self.whales and not data.get("dex"):    # the main dex; a builder's lists
            self.take_state(addr, data.get("clearinghouseState") or {})           # no coin Binance has
        elif kind == "ledger" and addr in self.whales and not data.get("isSnapshot"):
            self.take_ledger(addr, data.get("nonFundingLedgerUpdates") or [])
        elif kind == "up":
            for a in list(self.whales):
                self.catch_up(a)
        elif kind == "update":
            self.answer(data)

    def catch_up(self, addr):
        """The fills since the last one taken, after a start or a reconnect: six hours at most, each told late."""
        st, now = self.mine(addr), self.clock()
        if st["cursor"] is None:
            st["cursor"] = now
            return
        since = max(st["cursor"], now - CATCHUP_MAX_S * 1000)
        try:
            fills = self.info({"type": "userFillsByTime", "user": addr, "startTime": since})
        except paper.READ_FAILED as exc:
            common.log("whales: catch-up %s failed (%s)" % (paper.addr_short(addr), exc.__class__.__name__))
            return
        if isinstance(fills, list):
            self.take_fills(addr, fills)

    def take_fills(self, addr, fills):
        """New fills only -- after the cursor, or at its millisecond with a trade id not yet taken, which survives a
        restart in the state -- grouped per coin and millisecond in position order, each group one execution."""
        w, st, now = self.whales[addr], self.mine(addr), self.clock()
        cur, cur_tids = st["cursor"], set(st.get("tids") or ())
        fresh = [f for f in fills if f["tid"] not in w["seen"] and int(f["time"]) >= w.get("join_ms", 0)
                 and (cur is None or int(f["time"]) > cur or (int(f["time"]) == cur and f["tid"] not in cur_tids))]
        fresh.sort(key=lambda f: (int(f["time"]), f["coin"], int(f["tid"])))
        for (t, coin), group in groupby(fresh, key=lambda f: (int(f["time"]), f["coin"])):
            group = paper.in_position_order(group, self.position_before(addr, coin, t))
            for f in group:
                w["seen"][f["tid"]] = t
            ex = execution(group, addr)
            w.setdefault("ends", {})[coin] = ex["end"]
            self.take_execution(addr, ex, now)
            if st["cursor"] is None or t > st["cursor"]:
                st["cursor"], st["tids"] = t, []
            st["tids"] = st["tids"] + [f["tid"] for f in group]
        for tid in [x for x, ms in w["seen"].items() if now - ms > SEEN_KEEP_MS]:
            del w["seen"][tid]

    def position_before(self, addr, coin, t):
        """The whale's position in coin before a group at t: the last execution's end, else the last state before t
        (flat when it holds none), else unknown."""
        w = self.whales[addr]
        if coin in w.get("ends", {}):
            return w["ends"][coin]
        for at, pos, acct in reversed(w["snaps"]):
            if at < t:
                return pos[coin]["szi"] if coin in pos else Decimal(0)
        return None

    def before(self, addr, coin, t):
        """The whale's position in coin as the last state read before t answered, and that state's time."""
        for at, pos, acct in reversed(self.whales[addr]["snaps"]):
            if at < t:
                return pos.get(coin), at
        return None, None

    def after(self, addr, coin):
        snaps = self.whales[addr]["snaps"]
        if not snaps:
            return None, None
        at, pos, acct = snaps[-1]
        return pos.get(coin), acct

    def take_execution(self, addr, ex, now):
        w, st = self.whales[addr], self.mine(addr)
        coin = ex["coin"]
        symbol = paper.symbol_for(coin, self.symbols)
        kind = kind_of(ex["start"], ex["end"], ex["liq"])
        real = st["realized"].get(coin)
        if kind == "open":
            st["realized"][coin] = {"t_open": ex["t"], "pnl": 0.0}
        elif real is not None and kind in ("add", "trim", "liq") and ex["end"] != 0:   # a partial liquidation too
            real["pnl"] += ex["pnl"]
        if symbol is None:                      # a coin Binance does not list reaches the panel, not the feed
            if kind in ("close", "flip") or (kind == "liq" and ex["end"] == 0):
                st["realized"].pop(coin, None)
            if kind == "flip":
                st["realized"][coin] = {"t_open": ex["t"], "pnl": 0.0}
            return
        b = w["bursts"].get(coin)
        if (b is not None and kind in MERGE.get(b["kind"], ()) and ex["t"] - b["t_last"] <= BURST_GAP_S * 1000
                and ex["t"] - b["t0"] <= BURST_MAX_S * 1000):
            b.update(end=ex["end"], t_last=ex["t"], n=b["n"] + ex["n"], qty=b["qty"] + ex["qty"],
                     notional=b["notional"] + ex["notional"], pnl=b["pnl"] + ex["pnl"], fee=b["fee"] + ex["fee"],
                     post=None, dirty=True)
            return
        if b is not None:
            self.finish(addr, coin)
        was, _ = self.before(addr, coin, ex["t"])
        b = {"kind": kind, "coin": coin, "symbol": symbol, "side": sign(ex["end"]) or sign(ex["start"]),
             "start": ex["start"], "end": ex["end"], "t0": ex["t"], "t_last": ex["t"], "n": ex["n"], "qty": ex["qty"],
             "notional": ex["notional"], "pnl": ex["pnl"], "fee": ex["fee"], "late": now - ex["t"] > LATE_S * 1000,
             "entry_before": was["entry"] if was and sign(was["szi"]) == sign(ex["start"]) else None,
             "msg": None, "text": None, "dirty": False, "last_edit": 0.0, "post": None}
        if kind in ("close", "flip", "liq"):
            b["side"] = sign(ex["start"]) if kind != "flip" else sign(ex["end"])
            b["realized"] = (real["pnl"] + ex["pnl"]) if real is not None else None
            b["opened_ms"] = real["t_open"] if real is not None else None
            test = st["in_test"].get(coin)
            b["closed_in_test"] = bool(test and test["side"] == sign(ex["start"]))
            if kind == "close" or (kind == "liq" and ex["end"] == 0):
                st["realized"].pop(coin, None)
            if kind == "flip":
                st["realized"][coin] = {"t_open": ex["t"], "pnl": 0.0}
        if kind in ("open", "add", "flip"):
            b["exits"] = self.read_exits(addr, coin, sign(ex["end"]))
        w["bursts"][coin] = b
        self.publish(addr, coin, b)

    def read_exits(self, addr, coin, side):
        try:
            return exits(self.info({"type": "frontendOpenOrders", "user": addr}), coin, side)
        except paper.READ_FAILED:
            return None

    def in_test(self, addr, b):
        """The burst's position is one the paper test follows, as its view last listed it: an open or a flip's new
        side the episode the test opened at the burst's first fill, an add or a trim the episode it already holds;
        a close, a flip's old side or a liquidation the episode it held before."""
        test = self.mine(addr)["in_test"].get(b["coin"])
        now_side = bool(test and test["side"] == sign(b["end"]))
        if b["kind"] in ("open", "flip"):
            now_side = now_side and abs(test["t_open"] - b["t0"]) <= 1000
        if b["kind"] in ("add", "trim", "open"):
            return now_side
        return b.get("closed_in_test", False) or (b["kind"] == "flip" and now_side)

    def publish(self, addr, coin, b):
        """The burst's message: sent the first time -- or again, if Telegram refused it --, edited when its text
        changed."""
        w = self.whales[addr]
        b["in_test"] = self.in_test(addr, b)
        pos, acct = b["post"] if b.get("post") else self.after(addr, coin)
        if pos is not None and sign(pos["szi"]) != sign(b["end"]):
            pos = None
        text = render(b, w["rank"], pos, acct, self.clock())
        if b["msg"] is None:
            b["msg"], b["text"] = self.send(text), text
        elif text != b["text"]:
            if self.edit(b["msg"], text):
                b["text"] = text
        b["last_edit"], b["dirty"] = time.monotonic(), False

    def finish(self, addr, coin):
        """The burst ends: its last edit, and its line in the panel's last 24 hours."""
        w, st = self.whales[addr], self.mine(addr)
        b = w["bursts"].pop(coin)
        self.publish(addr, coin, b)
        st["log"].append({"t": b["t0"], "line": log_line(b)})
        st["log"] = [e for e in st["log"] if self.clock() - e["t"] <= LOG_KEEP_MS]

    def take_state(self, addr, cs):
        """One state of the account: kept beside the last two, an isolated position's margin moved without a fill
        told, and each growing message's position frozen at the first state after its last fill, which edits it
        once -- the prices that move with every state edit nothing."""
        w, now = self.whales[addr], self.clock()
        at = int(cs.get("time") or now)
        pos, acct = positions(cs), account(cs)
        prev = w["snaps"][-1] if w["snaps"] else None
        w["snaps"] = (w["snaps"] + [(at, pos, acct)])[-3:]
        if prev is not None:
            for coin, p in pos.items():
                q = prev[1].get(coin)
                if (q is None or p["lev"][0] != "isolated" or q["lev"][0] != "isolated" or p["szi"] != q["szi"]
                        or p["raw"] is None or q["raw"] is None or coin in w["bursts"]
                        or paper.symbol_for(coin, self.symbols) is None):
                    continue
                delta = margin_moved(q, p)
                if abs(delta) >= max(MARGIN_MIN_USD, MARGIN_MIN_SHARE * q["margin"]):
                    test = self.mine(addr)["in_test"].get(coin)
                    self.send(render_margin(w["rank"], coin, q, p, delta, bool(test and test["side"] == p["side"]),
                                            at, now))
                    st = self.mine(addr)
                    st["log"].append({"t": at, "line": "%s %s %s %s" % ("\U0001f4b0" if delta > 0 else "\U0001f4b8", SIDE_WORD[p["side"]],
                                                                        coin, usd(delta, signed=True))})
        for coin, b in w["bursts"].items():
            if b.get("post") is None and at >= b["t_last"]:
                b["post"], b["dirty"] = (pos.get(coin), acct), True

    def take_ledger(self, addr, updates):
        w, now = self.whales[addr], self.clock()
        for u in updates:
            moved = money_of(u, addr)
            if moved is None or abs(moved[0]) < MONEY_MIN_USD:
                continue
            acct = w["snaps"][-1][2] if w["snaps"] else None
            at = int(u.get("time") or now)
            self.send(render_money(w["rank"], moved[0], moved[1], acct, at, now))
            self.mine(addr)["log"].append({"t": at, "line": "%s %s" % ("\U0001f4b0" if moved[0] > 0 else "\U0001f4b8",
                                                                        usd(moved[0], signed=True))})

    # -- the owner's buttons
    def answer(self, update):
        msg = update.get("message") if isinstance(update, dict) else None
        if not isinstance(msg, dict):
            return
        chat = msg.get("chat") if isinstance(msg.get("chat"), dict) else {}
        if chat.get("type") != "private" or chat.get("id") != self.owner:
            return
        if not isinstance(msg.get("date"), int) or time.time() - msg["date"] > MAX_AGE_S:
            return
        text = (msg.get("text") or "").strip()
        for addr, w in self.whales.items():
            if text == tag(w["rank"]):
                self.send(self.panel_text(addr), keyboard=True)
                return
        if text == TEST_BUTTON and self.view is not None:
            self.send(test_panel(self.view, self.clock()), keyboard=True)
            return
        self.send(T_HELLO, keyboard=True)

    def panel_text(self, addr):
        w, now = self.whales[addr], self.clock()
        snaps = w["snaps"]
        try:
            if snaps and now - snaps[-1][0] < 60000:
                at, pos, acct = snaps[-1]
            else:
                cs = self.info({"type": "clearinghouseState", "user": addr})
                at, pos, acct = int(cs.get("time") or now), positions(cs), account(cs)
        except paper.READ_FAILED:
            return T_PANEL_UNREAD
        try:
            orders = self.info({"type": "frontendOpenOrders", "user": addr})
        except paper.READ_FAILED:
            orders = None
        test_open = None if self.view is None or self.view.get("fallback") else {}
        for p in (self.view or {}).get("picks", []):
            if p["address"].lower() == addr and test_open is not None:
                test_open = {c: side for c, side, _ in p.get("open") or ()}
        return panel(w["rank"], addr, pos, acct, orders, self.symbols, test_open, self.mine(addr)["log"], at, now)

    # -- the clock's work
    def tick(self):
        now = self.clock()
        if now >= self.due["view"]:
            self.due["view"] = now + VIEW_EVERY_S * 1000
            self.reload_view()
        if now >= self.due["symbols"]:
            self.due["symbols"] = now + SYMBOLS_EVERY_S * 1000
            self.reload_symbols()
        for addr, w in self.whales.items():
            for coin, b in list(w["bursts"].items()):
                if now - b["t_last"] > BURST_GAP_S * 1000 or now - b["t0"] > BURST_MAX_S * 1000:
                    self.finish(addr, coin)
                elif b["dirty"] and time.monotonic() - b["last_edit"] >= EDIT_EVERY_S:
                    self.publish(addr, coin, b)
        if now >= self.due["notices"]:
            self.due["notices"] = now + NOTICES_EVERY_S * 1000
            self.notices()
        ranks = sorted(w["rank"] for w in self.whales.values() if w.get("rank"))
        if ranks and self.state.get("keyboard") != ranks:       # the first start, and each whale a rescan adds
            if self.send(T_HELLO, keyboard=True) is not None:
                self.state["keyboard"] = ranks
        self.save()

    def notices(self):
        """The paper test's notices, oldest first, through the copy bot (bot.send_file's delivery)."""
        try:
            names = sorted(n for n in os.listdir(common.COPY_OUTBOX) if n.endswith(".json") and not n.startswith("."))
        except FileNotFoundError:
            return
        for name in names:
            path = os.path.join(common.COPY_OUTBOX, name)
            try:
                stats = bot.send_file(self.api, self.owner, path)
            except (OSError, ValueError) as exc:          # an unreadable file is set aside, never holding the rest
                common.log("whales: notice %s unreadable (%s)" % (name, exc.__class__.__name__))
                try:
                    os.replace(path, path + bot.DEAD_SUFFIX)
                except OSError:
                    pass
                continue
            if not stats["complete"] and not stats["dead"]:
                return


def margin_moved(was, now):
    """USDT the whale moved into an isolated position between two states of one size: its raw margin's change less
    the funding it paid meanwhile, which the exchange takes from that margin (measured 02.12.2026)."""
    return (now["raw"] - was["raw"]) + (now["funding"] - was["funding"])


def stream(feed, stop):
    """The stream: every whale's fills, state and ledger, a ping every PING_S, a reconnect after STALE_S of
    silence or any failure, at 1 s doubling to RECONNECT_MAX_S."""
    import websocket  # python3-websocket
    delay = 1
    while not stop.is_set():
        try:
            ws = websocket.create_connection(WS_URL, timeout=common.HTTP_TIMEOUT_S)
        except Exception as exc:
            common.log("whales: stream connect failed (%s)" % exc.__class__.__name__)
            stop.wait(delay)
            delay = min(RECONNECT_MAX_S, delay * 2)
            continue
        delay, subscribed = 1, set()
        feed.q.put(("up", None, None))
        last_rx = last_ping = time.monotonic()
        try:
            ws.settimeout(1.0)
            while not stop.is_set():
                for addr in sorted(feed.wanted() - subscribed):
                    for sub in SUBSCRIPTIONS:
                        ws.send(json.dumps({"method": "subscribe", "subscription": {"type": sub, "user": addr}}))
                    subscribed.add(addr)
                if time.monotonic() - last_ping >= PING_S:
                    ws.send('{"method":"ping"}')
                    last_ping = time.monotonic()
                if time.monotonic() - last_rx > STALE_S:
                    raise TimeoutError("silent")
                try:
                    raw = ws.recv()
                except websocket.WebSocketTimeoutException:
                    continue
                if not raw:
                    raise ConnectionError("closed")
                last_rx = time.monotonic()
                msg = json.loads(raw)
                channel, data = msg.get("channel"), msg.get("data")
                if channel in ("userFills", "clearinghouseState", "userNonFundingLedgerUpdates") and isinstance(data, dict):
                    kind = {"userFills": "fills", "clearinghouseState": "state"}.get(channel, "ledger")
                    feed.q.put((kind, str(data.get("user", "")).lower(), data))
                elif channel == "error":
                    common.log("whales: stream error %s" % str(data)[:120])
        except Exception as exc:
            common.log("whales: stream ended (%s)" % exc.__class__.__name__)
        finally:
            try:
                ws.close()
            except Exception:
                pass


def telegram(feed, stop):
    """The owner's buttons: a long poll, each update queued for the main loop."""
    try:
        with open(OFFSET_PATH, encoding="utf-8") as fh:
            offset = int(fh.read().strip())
    except (OSError, ValueError):
        offset = 0
    backoff = 0
    while not stop.is_set():
        status, doc = feed.api.call("getUpdates", {"offset": offset, "timeout": POLL_TIMEOUT_S,
                                                   "allowed_updates": ["message"]},
                                    timeout=POLL_TIMEOUT_S + common.HTTP_TIMEOUT_S)
        if status == 200 and doc.get("ok"):
            backoff = 0
            updates = [u for u in doc.get("result", []) if isinstance(u, dict) and "update_id" in u]
            if updates:
                offset = max(u["update_id"] for u in updates) + 1
                common.atomic_write(OFFSET_PATH, "%d\n" % offset)
            for u in updates:
                feed.q.put(("update", None, u))
        else:
            backoff = min(60, max(5, backoff * 2))
            stop.wait(backoff)


def service():
    feed = Feed(bot.Api(common.load_credential(TOKEN)), int(common.load_credential(OWNER)))
    feed.load()
    feed.reload_symbols()
    feed.reload_view()
    stop = threading.Event()
    for target in (stream, telegram):
        threading.Thread(target=target, args=(feed, stop), daemon=True).start()
    common.log("whales: service started whales=%d symbols=%d" % (len(feed.whales), len(feed.symbols)))
    while True:
        try:
            item = feed.q.get(timeout=1.0)
        except queue.Empty:
            item = None
        try:
            if item is not None:
                feed.handle(item)
            feed.tick()
        except Exception as exc:                # one malformed answer never stops the feed
            common.log("whales: %s failed (%s)" % (item[0] if item else "tick", exc.__class__.__name__))


def bind():
    """The one private chat that sent /start to the copy bot, written to its binding; a confirmation sent."""
    api = bot.Api(common.load_credential(TOKEN))
    out = {"getme": "failed", "username": "-", "updates": 0, "start_chats": 0, "bound": "no", "confirm_sent": "no"}

    def report(code):
        print("bind: getme=%(getme)s username=%(username)s updates=%(updates)s start_chats=%(start_chats)s "
              "bound=%(bound)s confirm_sent=%(confirm_sent)s" % out, flush=True)
        return code

    status, me = api.call("getMe", {})
    if not (status == 200 and me.get("ok")):
        return report(4)
    out.update(getme="ok", username=me.get("result", {}).get("username", "-"))
    status, doc = api.call("getUpdates", {"timeout": 0})
    if not (status == 200 and doc.get("ok")):
        return report(4)
    updates = [u for u in doc.get("result", []) if isinstance(u, dict)]
    chats = {(u.get("message") or {}).get("chat", {}).get("id") for u in updates
             if (u.get("message") or {}).get("chat", {}).get("type") == "private"
             and (u.get("message") or {}).get("text") == "/start"}
    out.update(updates=len(updates), start_chats=len(chats))
    if len(chats) != 1:
        return report(3)
    chat_id = chats.pop()
    common.remember_secret(str(chat_id))
    common.atomic_write(common.COPY_OWNER_BINDING, str(chat_id), mode=0o600)
    out["bound"] = "yes"
    api.call("getUpdates", {"offset": max(u["update_id"] for u in updates) + 1, "timeout": 0})
    status, sent = api.call("sendMessage", {"chat_id": chat_id, "text": T_BOUND})
    if status == 200 and sent.get("ok"):
        out["confirm_sent"] = "yes"
        return report(0)
    return report(5)


def probe(seconds):
    """SEC seconds of the stream for every whale of the view, else of the selection: per whale the subscriptions
    answered, the snapshot's fills, the states and the ledger's snapshot; counts only. Exit 0 when every whale's
    three subscriptions answered and a state arrived."""
    import websocket  # python3-websocket
    feed = Feed(api=None, owner=None)
    feed.reload_view()
    addrs = sorted(feed.whales)
    counts = {a: {"answered": 0, "fills": None, "states": 0, "ledger": None} for a in addrs}
    t0 = time.monotonic()
    try:
        ws = websocket.create_connection(WS_URL, timeout=common.HTTP_TIMEOUT_S)
    except Exception as exc:
        print("probe: connect failed (%s)" % exc.__class__.__name__, flush=True)
        return 1
    connected = time.monotonic() - t0
    for a in addrs:
        for sub in SUBSCRIPTIONS:
            ws.send(json.dumps({"method": "subscribe", "subscription": {"type": sub, "user": a}}))
    ws.settimeout(1.0)
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        try:
            msg = json.loads(ws.recv())
        except websocket.WebSocketTimeoutException:
            continue
        data = msg.get("data") if isinstance(msg.get("data"), dict) else {}
        if msg.get("channel") == "subscriptionResponse":
            a = str((data.get("subscription") or {}).get("user", "")).lower()
            if a in counts:
                counts[a]["answered"] += 1
            continue
        a = str(data.get("user", "")).lower()
        if a not in counts:
            continue
        if msg.get("channel") == "userFills" and data.get("isSnapshot"):
            counts[a]["fills"] = len(data.get("fills") or ())
        elif msg.get("channel") == "clearinghouseState":
            counts[a]["states"] += 1
        elif msg.get("channel") == "userNonFundingLedgerUpdates" and data.get("isSnapshot"):
            counts[a]["ledger"] = len(data.get("nonFundingLedgerUpdates") or ())
    ws.close()
    ok = bool(addrs)
    for a in addrs:
        c = counts[a]
        ok = ok and c["answered"] == len(SUBSCRIPTIONS) and c["states"] > 0 and c["fills"] is not None
        print("probe: whale %s answered=%d snapshot_fills=%s states=%d ledger_snapshot=%s" % (
            paper.addr_short(a), c["answered"], c["fills"], c["states"], c["ledger"]), flush=True)
    print("probe: whales=%d connect_s=%.2f seconds=%d maxrss_kib=%d %s" % (
        len(addrs), connected, seconds, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, "PASS" if ok else "FAIL"),
        flush=True)
    return 0 if ok else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description="the whale feed")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--bind", action="store_true")
    group.add_argument("--probe", type=int, nargs="?", const=60)
    args = parser.parse_args(argv)
    if args.bind:
        return bind()
    if args.probe is not None:
        return probe(args.probe)
    return service()


if __name__ == "__main__":
    sys.exit(main())
