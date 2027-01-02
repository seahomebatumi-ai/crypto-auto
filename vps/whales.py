#!/usr/bin/env python3
"""The whale feed (TZ-90; map section 10, rows "Hyperliquid's large accounts" and "Which whales to follow"): the accounts
analyst/owner.json names, ten at most, each in its place, the best first. Of the first four, every action on a coin
Binance USD-M lists -- a new position, an add, a trim, a close, a flip, a liquidation, margin or money moved -- is sent by
the owner's copy bot the moment Hyperliquid's stream carries it; the rest are the reserve, read hourly (TZ-112). On his
buttons: a panel per whale, red while the whale is in a downturn, the table of places and the copy test; the test's
notices delivered.

    whales.py                 the service
    whales.py --bind          binds the one private chat that sent /start to the copy bot (exit 3: zero or several)
    whales.py --probe [SEC]   SEC seconds of the stream for every whale of the first four places; counts only

Python 3.12's standard library and python3-websocket. Reads the copy bot's token and the owner's chat id from
$CREDENTIALS_DIRECTORY and prints neither. Reads the paper test's view and notices; writes nothing under analyst/,
places no order and asks the info API for at most WEIGHT_PER_MIN.
"""
import argparse
import html
import http.client
import io
import json
import math
import os
import queue
import re
import resource
import struct
import sys
import threading
import time
import urllib.error
import urllib.request
import zlib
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
SUBSCRIPTIONS = {"userFills": "fills", "clearinghouseState": "state", "userNonFundingLedgerUpdates": "ledger",
                 "userTwapSliceFills": "slices", "userTwapHistory": "twaps"}   # TZ-110: a TWAP order's slices and plan
                              # stand in channels of their own: of 21 live slices userFills carried none (01.01.2027)
WEIGHT_PER_MIN = 240          # a fifth of the info API's documented 1 200 per IP; the paper test holds 600
PING_S = 30                   # the stream drops a connection silent for 60 s
STALE_S = 90                  # no frame for this long: the connection is dead
RECONNECT_MAX_S = 60
BURST_GAP_S = 60              # one coin's actions no further apart join one message (measured 02.12.2026: 123
BURST_MAX_S = 900             # messages in 30 days for whale 1 against 870 orders); a message grows 15 min at most
TWAP_GAP_S = 300              # TZ-110: a TWAP order's slices, one every 30 s, are one message from the first to the
TWAP_MAX_S = 3 * 86400        # last -- the longest order seen ran 48.5 h --, its text brought up to date once a minute
TWAP_EDIT_S = 60
EDIT_EVERY_S = 3
SEND_SPACING_S = 1.05         # Telegram's one message a second to one chat
LATE_S = 120                  # an action read this long after it happened says so
CATCHUP_MAX_S = 6 * 3600      # after an outage, the actions of six hours at most
MARGIN_MIN_USD = 100.0        # an isolated position's margin moved by less, or by less than
MARGIN_MIN_SHARE = 0.02       # this share of it, is no message
MONEY_MIN_USD = 1000.0        # an account's deposit, withdrawal or transfer below this is no message
LOG_KEEP_MS = paper.DAY_MS    # the panel's actions: the last 24 hours
TEST_KEEP_MS = 15 * 60000     # a test position the view no longer lists stays marked this long for its close
LOG_ROWS = 10                 # TZ-92: the panel's last actions, newest first
PANEL_STYLE = {1: "island"}   # TZ-93: whale 1's panel in the guard bot's style, every other whale's in the feed's own
MARKS_NAME = "whalemarks"     # TZ-92: the copy bot's own set of price marks, <name>_by_<bot username>
MARKS_TITLE = "Whale price marks"
MARKS_RETRY_S = 3600          # a set not read or not created is tried again an hour later
MARK_KEYS = ("up-gain", "up-loss", "down-gain", "down-loss")
MARK_RGB = {True: (52, 199, 89), False: (255, 59, 48)}     # the whale's gain green, his loss red (iOS colours)
VIEW_EVERY_S = 30
SYMBOLS_EVERY_S = 900
NOTICES_EVERY_S = 5
STAND_EVERY_S = 3600          # TZ-110: each whale's whole account
POLL_TIMEOUT_S = 25
MAX_AGE_S = 600               # a button pressed longer ago than this is not answered
SEEN_KEEP_MS = 2 * 3600000
TEXT_SAFE = 4000              # under Telegram's 4 096 characters
STATE_PATH = os.path.join(common.STATE_DIR, "whales.json")
OFFSET_PATH = os.path.join(common.STATE_DIR, "whales-offset")
PERPETUALS_PATH = os.path.join(common.STATE_DIR, exchange.PERPETUALS)
SELECTION_PATH = os.path.join(common.DEPLOY_CLONE, paper.RECORD_DIR, "selection.json")
OWNER_FILE = os.path.join(common.DEPLOY_CLONE, "analyst", "owner.json")   # TZ-110: the whales followed; TZ-112: in their places
USERS_MAX = 10                # the accounts one address may follow on Hyperliquid's stream, and the owner's own limit
PLACES = 4                    # TZ-112: the places told live
# TZ-112: a whale is in a downturn from the moment his account stands further under its peak of 52 weeks than the test's own
# rule allows, until it is back within DOWN_OUT: two lines, for one reading an hour must not flip the button back and forth.
DOWN_IN, DOWN_OUT = paper.DRAWDOWN_MAX, 0.20
YEAR_MS, MONTH_MS = paper.LOOKBACK_WEEKS * paper.WEEK_MS, 28 * paper.DAY_MS
TOKEN, OWNER = "copy-bot-token", "copy-owner-chat-id"
NO_PREVIEW = {"is_disabled": True}

# --- the texts, character for character (TZ-90 section 2; TZ-92 the layout) ---------------------------------------
# TZ-92: a line of a message fits the owner's screen, and one that still meets a narrower screen breaks only after a
# list's dot, an arrow, a dash or a comma -- every number is glued to its label and its unit by a no-break space.
NB = "\u00a0"
MINUS = "\u2212"
SEP = NB + "\u00b7 "               # a list's dot, glued to what stands before it: a line breaks only after it
DOT = NB + "\u00b7" + NB           # the dot inside one unit, which no line break splits
ARROW = NB + "\u2192 "             # entry to price: a line breaks only after the arrow
SUB = "\u21b3" + NB                # the second line of the entry above it
WHALE = "\U0001f40b"
SIDE = {1: "\U0001f7e2" + NB + "LONG", -1: "\U0001f534" + NB + "SHORT"}
SIDE_WORD = {1: "LONG", -1: "SHORT"}
GAIN, LOSS = "\U0001f7e9", "\U0001f7e5"
POINT = "\U0001f449"
MARK_ALT = {True: "\U0001f4c8", False: "\U0001f4c9"}   # a price mark's own emoji: where a custom one is not shown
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
T_NOT_IN_TEST = "\u041d\u0435 \u0432 \u0437\u0430\u0447\u0451\u0442\u0435 \u0442\u0435\u0441\u0442\u0430"
T_LATE = "\u23f1" + NB + "\u041e\u043f\u043e\u0437\u0434\u0430\u043d\u0438\u0435" + SEP + "\u0441\u0434\u0435\u043b\u043a\u0430" + NB + "{hhmm}"
T_NA = "\u043d/\u0434"
T_MLN = "\u043c\u043b\u043d"
T_ISOLATED = "\u0438\u0437\u043e\u043b."
T_YESTERDAY = "\u0432\u0447\u0435\u0440\u0430 "
T_SIDE_LINE = "<b>{side}" + NB + "{coin}</b>"
T_SHARE = SEP + "{share}" + NB + "\u0441\u0447\u0451\u0442\u0430"
T_ENTRY = "\u0412\u0445\u043e\u0434" + NB + "<code>{px}</code>"
T_EXIT = "\u0412\u044b\u0445\u043e\u0434" + NB + "<code>{px}</code>"
T_MOVE = "\u0412\u0445\u043e\u0434" + NB + "<code>{entry}</code>" + ARROW + "{mark}" + NB + "<code>{now}</code>"
T_SIZE = "\u041f\u043e\u0437\u0438\u0446\u0438\u044f" + NB + "=" + NB + "{value}"
T_LEFT = "\u041e\u0441\u0442\u0430\u0442\u043e\u043a \u0432 \u0441\u0434\u0435\u043b\u043a\u0435" + NB + "=" + NB + "{value}"
T_TAKE = "\u0422\u0435\u0439\u043a" + NB + "<code>{px}</code>" + SEP + "{pct}{more}"
T_STOP = "\u0421\u0442\u043e\u043f" + NB + "<code>{px}</code>" + SEP + "{pct}{more}"
T_TAKE_NONE = "\u0422\u0435\u0439\u043a" + NB + "\u043d\u0435\u0442"
T_STOP_NONE = "\u0421\u0442\u043e\u043f" + NB + "\u043d\u0435\u0442"
T_EXITS_NONE = "\u0422\u0435\u0439\u043a \u0438 \u0441\u0442\u043e\u043f:" + NB + "\u043d\u0435\u0442"
T_EXITS_NA = "\u0422\u0435\u0439\u043a \u0438 \u0441\u0442\u043e\u043f:" + NB + "\u043d/\u0434"
T_MORE = SEP + "\u0435\u0449\u0451" + NB + "{n}"
T_TWAP = {True: "\u23f3" + NB + "\u041d\u0430\u0431\u0438\u0440\u0430\u0435\u0442 \u0447\u0430\u0441\u0442\u044f\u043c\u0438", False: "\u23f3" + NB + "\u0417\u0430\u043a\u0440\u044b\u0432\u0430\u0435\u0442 \u0447\u0430\u0441\u0442\u044f\u043c\u0438"}   # TZ-110
T_TWAP_PLAN = "\u041f\u043b\u0430\u043d:" + NB + "{value} \u0437\u0430" + NB + "{held}"
T_LIQ_LINE = "\u041b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u044f" + NB + "<code>{px}</code>" + SEP + "\u0434\u043e \u043d\u0435\u0451" + NB + "{room}"
T_LIQ_NONE = "\u041b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u044f:" + NB + "\u043d\u0435" + NB + "\u0433\u0440\u043e\u0437\u0438\u0442"
T_ADD_LINE = "\u0414\u043e\u0431\u0430\u0432\u0438\u043b" + NB + POINT + NB + "{value} \u043f\u043e" + NB + "<code>{px}</code>"
T_AVG = "\u0421\u0440\u0435\u0434\u043d\u0438\u0439 \u0432\u0445\u043e\u0434" + NB + "<code>{was}</code>" + ARROW + "<code>{now}</code>"
T_WITH = GAIN + NB + "\u0414\u043e\u0431\u043e\u0440 \u0432 \u043f\u043b\u044e\u0441\u0435:" + NB + "{pct}"
T_AGAINST = LOSS + NB + "\u0423\u0441\u0440\u0435\u0434\u043d\u0435\u043d\u0438\u0435 \u0432 \u043c\u0438\u043d\u0443\u0441\u0435:" + NB + "{pct}"
T_TRIM_LINE = "\u0417\u0430\u043a\u0440\u044b\u043b" + NB + POINT + NB + "{value}" + SEP + "{part}" + NB + "\u043f\u043e\u0437\u0438\u0446\u0438\u0438"
T_FIXED = "\u0417\u0430\u0444\u0438\u043a\u0441\u0438\u0440\u043e\u0432\u0430\u043b" + NB + "{mark}" + NB + "{pnl}"
T_RESULT = "\u0420\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442 \u043a\u0438\u0442\u0430:" + NB + "{mark}" + NB + "{pnl}"
T_RESULT_LAST = "\u0420\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442 \u043e\u0441\u0442\u0430\u0442\u043a\u0430:" + NB + "{mark}" + NB + "{pnl}"
T_HELD = "\u0412 \u0441\u0434\u0435\u043b\u043a\u0435" + NB + "{held}"
T_FLIP_SIDE = "<b>{was}" + ARROW + "{now}" + NB + "{coin}</b>"
T_FLIP_CLOSED = "{icon}" + NB + "{side}" + NB + "\u0437\u0430\u043a\u0440\u044b\u0442" + SEP + "{mark}" + NB + "{pnl}"
T_FLIP_OPENED = "\U0001f195" + NB + "{side}" + NB + "\u043f\u043e" + NB + "<code>{px}</code>{share}"
T_LIQ_PART = "\u0411\u0438\u0440\u0436\u0430 \u0437\u0430\u043a\u0440\u044b\u043b\u0430" + NB + POINT + NB + "{part}" + NB + "\u043f\u043e\u0437\u0438\u0446\u0438\u0438"
T_MARGIN_MOVE = {True: "\u0414\u043e\u0431\u0430\u0432\u0438\u043b" + NB + POINT + NB + "{amount}", False: "\u0421\u043d\u044f\u043b" + NB + POINT + NB + "{amount}"}
T_MARGIN_NOW = "\u041c\u0430\u0440\u0436\u0430" + NB + "=" + NB + "{value}"
T_MARGIN_LIQ = "\u041b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u044f" + NB + "<code>{was}</code>" + ARROW + "<code>{now}</code>"
T_MARGIN_ROOM = "\u0414\u043e \u043b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u0438" + NB + "{was}" + ARROW + "{now}"
T_MONEY_LINE = "{amount}" + SEP + "{source}"
MONEY_SOURCE = {"deposit": "\u0434\u0435\u043f\u043e\u0437\u0438\u0442", "withdraw": "\u0432\u044b\u0432\u043e\u0434", "toPerp": "\u043f\u0435\u0440\u0435\u0432\u043e\u0434 \u0441\u043e \u0441\u043f\u043e\u0442\u0430", "fromPerp": "\u043f\u0435\u0440\u0435\u0432\u043e\u0434 \u043d\u0430 \u0441\u043f\u043e\u0442",
                "subAccountTransfer": "\u043f\u0435\u0440\u0435\u0432\u043e\u0434 \u043c\u0435\u0436\u0434\u0443 \u0441\u0443\u0431\u0441\u0447\u0435\u0442\u0430\u043c\u0438", "vaultDeposit": "\u0432\u043b\u043e\u0436\u0435\u043d\u0438\u0435 \u0432 \u0445\u0440\u0430\u043d\u0438\u043b\u0438\u0449\u0435",
                "vaultWithdraw": "\u0432\u044b\u0432\u043e\u0434 \u0438\u0437 \u0445\u0440\u0430\u043d\u0438\u043b\u0438\u0449\u0430"}
T_ACCOUNT = "\u0421\u0447\u0451\u0442" + NB + "{value}" + SEP + "\u043f\u043b\u0435\u0447\u043e" + NB + "\u00d7{lev}"
T_PANEL_HEAD = "<b>{whale}" + NB + "\u041a\u0418\u0422" + NB + "\u2116{rank}" + SEP + "{addr}</b>"
T_PANEL_CONT = "<b>{whale}" + NB + "\u041a\u0418\u0422" + NB + "\u2116{rank}" + SEP + "\u043f\u0440\u043e\u0434\u043e\u043b\u0436\u0435\u043d\u0438\u0435</b>"
T_PANEL_COUNT = "{n}" + NB + "{word}:" + NB + "{sides}"
T_PANEL_SIDES = {1: "\U0001f7e2" + NB + "{n}" + NB + "LONG", -1: "\U0001f534" + NB + "{n}" + NB + "SHORT"}
POSITION_WORDS = ("\u043f\u043e\u0437\u0438\u0446\u0438\u044f", "\u043f\u043e\u0437\u0438\u0446\u0438\u0438", "\u043f\u043e\u0437\u0438\u0446\u0438\u0439")
T_PANEL_NONE = "\u041f\u043e\u0437\u0438\u0446\u0438\u0439 \u043d\u0435\u0442"
T_PANEL_UPNL = "\u041e\u0442\u043a\u0440\u044b\u0442\u044b\u0439 \u0440\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442:" + NB + "{mark}" + NB + "{pnl}"
T_PANEL_TEST = "\U0001f9ea" + NB + "=" + NB + "\u0432 \u0437\u0430\u0447\u0451\u0442\u0435 \u0442\u0435\u0441\u0442\u0430:" + NB + "{n}" + NB + "\u0438\u0437" + NB + "{total}"
T_PANEL_OFF = "\u0412\u043d\u0435 Binance Futures:" + NB + "{coins}"
T_PANEL_AT = "<i>\u0414\u0430\u043d\u043d\u044b\u0435 \u043d\u0430" + NB + "{hhmm}" + NB + "\u0422\u0431\u0438\u043b\u0438\u0441\u0438</i>"
# TZ-110: how the whale himself has fared since he is followed; TZ-112: how far he stands under his own peak
DOWN = "\U0001f53b"
H_DOWN = {True: DOWN + " \u041a\u0418\u0422 \u0412 \u0421\u041f\u0410\u0414\u0415", False: "\u2705 \u041a\u0418\u0422 \u0412\u042b\u0428\u0415\u041b \u0418\u0417 \u0421\u041f\u0410\u0414\u0410"}
T_SINCE = "\u0421" + NB + "{date}:" + NB + "{mark}" + NB + "{pct}"
T_PEAK = "\u041e\u0442 \u043f\u0438\u043a\u0430:" + NB + "{pct}"
T_DOWN = "\u0412 \u0441\u043f\u0430\u0434\u0435 \u0441" + NB + "{date}:" + NB + "{pct}" + NB + "\u043e\u0442 \u043f\u0438\u043a\u0430"
T_MONTH = "\u0417\u0430" + NB + "4" + NB + "\u043d\u0435\u0434\u0435\u043b\u0438:" + NB + "{mark}" + NB + "{pct}"
T_DOWN_FOOT = "\u0415\u0433\u043e \u0441\u0434\u0435\u043b\u043a\u0438 \u2014 \u043d\u0435 \u043e\u043f\u043e\u0440\u0430 \u0434\u043b\u044f \u0432\u0445\u043e\u0434\u0430."
T_DOWN_BUTTON = "\u041a\u043d\u043e\u043f\u043a\u0430 \u043a\u0440\u0430\u0441\u043d\u0430\u044f \u0434\u043e \u0432\u043e\u0441\u0441\u0442\u0430\u043d\u043e\u0432\u043b\u0435\u043d\u0438\u044f."
I_PEAK, I_DOWN, I_MONTH = "\u041e\u0442 \u043f\u0438\u043a\u0430", "\u0412 \u0441\u043f\u0430\u0434\u0435 \u0441", "\u0417\u0430 4 \u043d\u0435\u0434."
# TZ-112: the table of places
PLACES_BUTTON = "\U0001f3c6 \u041c\u0415\u0421\u0422\u0410"
H_PLACES = "<b>\U0001f3c6 \u041c\u0415\u0421\u0422\u0410 \u041a\u0418\u0422\u041e\u0412</b>"
PLACES_HEAD = ("\u2116", "\u043a\u0438\u0442", "\u0433\u043e\u0434", "4\u043d\u0435\u0434", "\u043f\u0438\u043a")
T_PLACES_WHAT = ("\u041c\u0435\u0441\u0442\u0430" + NB + "\u2014 \u043f\u043e \u0442\u043e\u0447\u043d\u043e\u0441\u0442\u0438 \u0441\u0434\u0435\u043b\u043e\u043a \u043a\u0438\u0442\u0430,\n\u043d\u0435 \u043f\u043e \u0440\u043e\u0441\u0442\u0443 \u0435\u0433\u043e \u0441\u0447\u0451\u0442\u0430.\n"
                 "\u0413\u043e\u0434 \u0438" + NB + "4" + NB + "\u043d\u0435\u0434\u0435\u043b\u0438" + NB + "\u2014 \u0432\u0435\u0441\u044c \u0435\u0433\u043e \u0441\u0447\u0451\u0442,\n\u043f\u0438\u043a \u2014 \u043d\u0430\u0441\u043a\u043e\u043b\u044c\u043a\u043e \u043e\u043d \u043d\u0438\u0436\u0435 \u043c\u0430\u043a\u0441\u0438\u043c\u0443\u043c\u0430.\n"
                 + DOWN + NB + "\u2014 \u043d\u0438\u0436\u0435 \u043f\u0438\u043a\u0430 \u0431\u043e\u043b\u044c\u0448\u0435 \u0447\u0435\u043c \u043d\u0430" + NB + "{most}")
T_MOVED = "{addr}:" + NB + "{was}" + ARROW + "{now}"
T_MOVED_NEW, T_MOVED_OUT = "\u043d\u043e\u0432\u044b\u0439", "\u0441\u043d\u044f\u0442"
T_RESERVE = "\u0420\u0435\u0437\u0435\u0440\u0432: \u0435\u0433\u043e \u0441\u0434\u0435\u043b\u043a\u0438 \u0441\u044e\u0434\u0430 \u043d\u0435 \u043f\u0440\u0438\u0445\u043e\u0434\u044f\u0442"
T_PANEL_UNREAD = "\u0421\u0447\u0451\u0442 \u043a\u0438\u0442\u0430 \u0441\u0435\u0439\u0447\u0430\u0441 \u043d\u0435 \u0447\u0438\u0442\u0430\u0435\u0442\u0441\u044f \u2014 Hyperliquid \u043d\u0435 \u043e\u0442\u0432\u0435\u0442\u0438\u043b. \u041d\u0430\u0436\u043c\u0438 \u043a\u043d\u043e\u043f\u043a\u0443 \u0435\u0449\u0451 \u0440\u0430\u0437 \u0447\u0435\u0440\u0435\u0437 \u043c\u0438\u043d\u0443\u0442\u0443."
# TZ-93, the feed's own card: its title, the price line with its mark, and the details in a quote -- a quote holds no
# code and no custom emoji (the Bot API's rules on nesting), so the copyable prices and the mark stand above it
T_CARD_HEAD = "<b>{side}" + NB + "{coin}</b>" + SEP + "{share}{test}"
T_CARD_RESULT = "{mark}" + NB + "{pct}"
T_CARD_LIQ = SEP + "\u043b\u0438\u043a\u0432." + NB + "{px}" + DOT + "{room}"
T_CARD_NOLIQ = SEP + "\u043b\u0438\u043a\u0432." + NB + "\u043d\u0435" + NB + "\u0433\u0440\u043e\u0437\u0438\u0442"
T_CARD_EXIT = {"take": "\u0442\u0435\u0439\u043a" + NB + "{px}", "stop": "\u0441\u0442\u043e\u043f" + NB + "{px}"}
T_CARD_HELD = "\u0412 \u0441\u0434\u0435\u043b\u043a\u0435" + NB + "{held}"
# TZ-93, the guard bot's card (the owner's screenshots of 04.12.2026): a title, a line in colour, a table in a block
T_ISLAND_TITLE = "<b>{dot}" + NB + "{coin}" + SEP + "{side}" + NB + "{lev}</b>"
T_ISLAND_LINE = "{mark}" + NB + "{pct}" + SEP + "{share}" + NB + "\u0441\u0447\u0451\u0442\u0430{test}"
ISLAND_PAD = 11                 # the table's label column: \u00ab\u041b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u044f\u00bb and a space
DOT_SIDE = {1: "\U0001f7e2", -1: "\U0001f534"}
I_ENTRY, I_PRICE, I_LIQ, I_SIZE, I_PNL, I_ROE, I_TAKE, I_STOP, I_HELD = (
    "\u0412\u0445\u043e\u0434", "\u0426\u0435\u043d\u0430", "\u041b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u044f", "\u041f\u043e\u0437\u0438\u0446\u0438\u044f", "PnL", "ROE", "\u0422\u0435\u0439\u043a", "\u0421\u0442\u043e\u043f", "\u0412 \u0441\u0434\u0435\u043b\u043a\u0435")
I_ACCOUNT, I_LEV, I_POSITIONS, I_UPNL, I_TEST = "\u0421\u0447\u0451\u0442", "\u041f\u043b\u0435\u0447\u043e", "\u041f\u043e\u0437\u0438\u0446\u0438\u0438", "\u0420\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442", "\u0412 \u0442\u0435\u0441\u0442\u0435"
I_LIQ_NONE, I_NONE = "\u043d\u0435 \u0433\u0440\u043e\u0437\u0438\u0442", "\u043d\u0435\u0442"
T_ISLAND_SIDES = "{n} \u00b7 {sides}"
T_ISLAND_TEST = "{n} \u0438\u0437 {total}"
# TZ-93, the last actions: a message of their own after the cards
T_ACTIONS_HEAD = "<b>\U0001f552" + NB + "\u0414\u0435\u0439\u0441\u0442\u0432\u0438\u044f \u0437\u0430" + NB + "24" + NB + "\u0447" + SEP + "{shown}</b>"
T_ACTIONS_OF = "{k}" + NB + "\u0438\u0437" + NB + "{n}"
T_ACTIONS_NONE = "<b>\U0001f552" + NB + "\u0414\u0435\u0439\u0441\u0442\u0432\u0438\u0439 \u0437\u0430" + NB + "24" + NB + "\u0447 \u043d\u0435\u0442</b>"
T_ACTIONS_DAY = "\u0432\u0447\u0435\u0440\u0430"
T_LOG_HEAD = "{icon}" + NB + "{what}"
T_LOG_PRICE = "\u043f\u043e" + NB
T_LOG_SUB = T_LOG_PRICE + "{px}" + SEP + "{money}"
T_LOG_WORD = {"close": NB + "\u0437\u0430\u043a\u0440\u044b\u0442", "liq": NB + "\u043b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u044f", "margin": NB + "\u043c\u0430\u0440\u0436\u0430"}
T_LOG_MONEY = {True: "\U0001f4b0" + NB + "\u0421\u0447\u0451\u0442 \u043f\u043e\u043f\u043e\u043b\u043d\u0435\u043d", False: "\U0001f4b8" + NB + "\u0412\u044b\u0432\u043e\u0434 \u0441\u043e \u0441\u0447\u0451\u0442\u0430"}
LOG_ICON = {"open": "\U0001f195", "add": "\u2795", "trim": "\u2796", "flip": "\U0001f501", "liq": "\u26a0\ufe0f"}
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
           "\u041a\u0430\u0436\u0434\u043e\u0435 \u0434\u0435\u0439\u0441\u0442\u0432\u0438\u0435 \u043a\u0438\u0442\u043e\u0432 \u043d\u0430 \u043c\u0435\u0441\u0442\u0430\u0445 1\u2013{places} \u043f\u043e \u043c\u043e\u043d\u0435\u0442\u0430\u043c Binance Futures \u043f\u0440\u0438\u0445\u043e\u0434\u0438\u0442 \u0441\u044e\u0434\u0430 \u0441\u0440\u0430\u0437\u0443:\n"
           "\U0001f195 \u043d\u043e\u0432\u0430\u044f \u043f\u043e\u0437\u0438\u0446\u0438\u044f \u00b7 \u2795 \u0434\u043e\u0431\u043e\u0440 \u00b7 \u2796 \u0447\u0430\u0441\u0442\u0438\u0447\u043d\u043e\u0435 \u0437\u0430\u043a\u0440\u044b\u0442\u0438\u0435 \u00b7 \u2705 / \u274c \u0437\u0430\u043a\u0440\u044b\u0442\u0438\u0435 \u00b7 \U0001f501 \u0440\u0430\u0437\u0432\u043e\u0440\u043e\u0442 \u00b7 \U0001f4b0 \u043c\u0430\u0440\u0436\u0430 \u00b7 "
           "\u26a0\ufe0f \u043b\u0438\u043a\u0432\u0438\u0434\u0430\u0446\u0438\u044f\n"
           "\U0001f7e2 / \U0001f534 \u2014 \u0441\u0442\u043e\u0440\u043e\u043d\u0430 \u0441\u0434\u0435\u043b\u043a\u0438, \U0001f7e9 / \U0001f7e5 \u2014 \u043f\u0440\u0438\u0431\u044b\u043b\u044c \u0438\u043b\u0438 \u0443\u0431\u044b\u0442\u043e\u043a, \U0001f9ea \u2014 \u0441\u0434\u0435\u043b\u043a\u0430 \u0432 \u0437\u0430\u0447\u0451\u0442\u0435 \u0431\u0443\u043c\u0430\u0436\u043d\u043e\u0433\u043e \u0442\u0435\u0441\u0442\u0430\n"
           "\u23f3 \u2014 \u043a\u0438\u0442 \u043d\u0430\u0431\u0438\u0440\u0430\u0435\u0442 \u0438\u043b\u0438 \u0437\u0430\u043a\u0440\u044b\u0432\u0430\u0435\u0442 \u0447\u0430\u0441\u0442\u044f\u043c\u0438\n"
           "\u041a\u043d\u043e\u043f\u043a\u0438 \u0432\u043d\u0438\u0437\u0443: \U0001f40b \u2014 \u0441\u0447\u0451\u0442 \u043a\u0438\u0442\u0430 \u0441\u0435\u0439\u0447\u0430\u0441, \u0446\u0438\u0444\u0440\u0430 \u0431\u0435\u0437 \u043a\u0438\u0442\u0430 \u2014 \u0440\u0435\u0437\u0435\u0440\u0432, \u0435\u0433\u043e \u0441\u0434\u0435\u043b\u043a\u0438 \u0441\u044e\u0434\u0430 \u043d\u0435 \u043f\u0440\u0438\u0445\u043e\u0434\u044f\u0442, \U0001f3c6 \u2014 \u043c\u0435\u0441\u0442\u0430, \U0001f9ea \u2014 \u0431\u0443\u043c\u0430\u0436\u043d\u044b\u0439 \u0442\u0435\u0441\u0442.\n"
           "\u041a\u0440\u0430\u0441\u043d\u0430\u044f \u043a\u043d\u043e\u043f\u043a\u0430 \u0438 \U0001f53b \u2014 \u043a\u0438\u0442 \u0432 \u0441\u043f\u0430\u0434\u0435: \u0435\u0433\u043e \u0441\u0447\u0451\u0442 \u043d\u0438\u0436\u0435 \u0441\u0432\u043e\u0435\u0433\u043e \u043f\u0438\u043a\u0430 \u0431\u043e\u043b\u044c\u0448\u0435 \u0447\u0435\u043c \u043d\u0430 {most}.\n"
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


def number(rank):
    return "\U0001f51f" if rank == 10 else paper.number(rank)


def tag(rank):
    """The whale as his messages and his button name him: his place's number, in the reserve without the whale."""
    return (WHALE if rank <= PLACES else "") + number(rank)


def ddmm(ms):
    return paper.tbilisi_date(ms)[:5]


def lev_text(lev):
    """The position's leverage setting: \u00d710 for cross, \u00d73 \u0438\u0437\u043e\u043b. for isolated."""
    kind, value = lev
    return "\u00d7%d" % value if kind == "cross" else "\u00d7%d%s%s" % (value, NB, T_ISOLATED)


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


def since(points, ms):
    """The points from the one nearest to ms on: the API's own stand two weeks apart, so a result is told from the day of the
    point it begins at."""
    return points[min(range(len(points)), key=lambda i: abs(points[i][0] - ms)):]


def daily(kept, read):
    """An account's (ms, value, PnL) points, one a day, the day's last: the API's own stand two weeks apart, so the ones read
    before are kept beside what it answers now, which stands over them."""
    days = {}
    for ms, value, pnl in [*kept, *read]:
        if ms >= days.get(ms // paper.DAY_MS, [0])[0]:
            days[ms // paper.DAY_MS] = [ms, value, pnl]
    return [days[d] for d in sorted(days)]


def under_peak(points):
    """TZ-112: (how far the account stands under its highest result of these points, when its downturn began or None): one
    begins where the fall passes DOWN_IN and ends where it is back within DOWN_OUT."""
    wealth, peak, fall, began = 1.0, 1.0, 0.0, None
    for last, point in zip(points, points[1:]):
        wealth *= 1 + paper.standing([last, point])[0]
        peak = max(peak, wealth)
        fall = 1 - wealth / peak
        if began is None and fall > DOWN_IN:
            began = point[0]
        elif began is not None and fall < DOWN_OUT:
            began = None
    return fall, began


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
            "liq": any(liquidated(f, addr) for f in fills), "twap": any(f.get("twap") for f in fills)}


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


def limits(twap):
    """(the longest gap inside one message, its longest life, the seconds between its edits)."""
    return (TWAP_GAP_S, TWAP_MAX_S, TWAP_EDIT_S) if twap else (BURST_GAP_S, BURST_MAX_S, EDIT_EVERY_S)


def slices_of(rows):
    """TZ-110: a TWAP order's slices as fills, each marked."""
    return [dict(x["fill"], twap=True) for x in rows]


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


# --- the price marks (TZ-92): four custom emoji the copy bot draws, uploads once and reads back ------------------
MARKS = None      # MARK_KEYS -> custom emoji id, set by the feed once its set is read; None: the emoji MARK_ALT


def mark_png(up, gain, size=100, sub=4):
    """A 100\u00d7100 PNG, the size Telegram takes for a static emoji: a triangle with rounded corners, pointing up or
    down, green or red, on transparency -- each pixel the share of its sub \u00d7 sub samples inside the shape."""
    red, green, blue = MARK_RGB[gain]
    top, bottom, half, mid, round_ = 0.25, 0.75, 0.29, 0.54, 0.05     # the inner triangle and its corner radius
    pts = ((mid, top), (mid - half, bottom), (mid + half, bottom))

    def dist(px, py):
        """The distance from a point to the inner triangle, zero inside it."""
        (ax, ay), (bx, by), (cx, cy) = pts
        def side_of(x1, y1, x2, y2):
            return (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)
        d1, d2, d3 = side_of(ax, ay, bx, by), side_of(bx, by, cx, cy), side_of(cx, cy, ax, ay)
        if (d1 >= 0 and d2 >= 0 and d3 >= 0) or (d1 <= 0 and d2 <= 0 and d3 <= 0):
            return 0.0
        best = 9.0
        for (x1, y1), (x2, y2) in (((ax, ay), (bx, by)), ((bx, by), (cx, cy)), ((cx, cy), (ax, ay))):
            dx, dy = x2 - x1, y2 - y1
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(px - x1 - t * dx, py - y1 - t * dy))
        return best
    raw = bytearray()
    for y in range(size):
        raw.append(0)
        for x in range(size):
            inside = 0
            for sy in range(sub):
                for sx in range(sub):
                    py = (y + (sy + 0.5) / sub) / size
                    inside += dist((x + (sx + 0.5) / sub) / size, py if up else 1 - py) <= round_
            raw += bytes((red, green, blue, round(255 * inside / (sub * sub))))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def bare(text):
    """The text with every custom emoji replaced by the emoji it stands for."""
    return re.sub(r'<tg-emoji emoji-id="\d+">(.*?)</tg-emoji>', r"\1", text)


def upload(token, method, params, files):
    """One Bot API call as multipart/form-data -- the params as fields, lists and dicts as JSON, the files as PNGs
    under their names; (status, doc), status 0 a network error, as bot.Api.call answers."""
    boundary = "whales-%d" % int(time.time() * 1000)
    body = io.BytesIO()
    for key, value in params.items():
        value = json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list, bool)) else str(value)
        body.write(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n' % (boundary, key)).encode("ascii"))
        body.write(value.encode("utf-8") + b"\r\n")
    for name, data in files.items():
        body.write(('--%s\r\nContent-Disposition: form-data; name="%s"; filename="%s.png"\r\nContent-Type: image/png'
                    '\r\n\r\n' % (boundary, name, name)).encode("ascii") + data + b"\r\n")
    body.write(("--%s--\r\n" % boundary).encode("ascii"))
    req = urllib.request.Request(bot.API % (token, method), data=body.getvalue(),
                                 headers={"Content-Type": "multipart/form-data; boundary=" + boundary})
    try:
        with urllib.request.urlopen(req, timeout=common.HTTP_TIMEOUT_S) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.loads(exc.read())
        except ValueError:
            return exc.code, {}
    except (OSError, ValueError, http.client.HTTPException) as exc:
        return 0, {"description": common.redact(exc.__class__.__name__)}


# --- the messages -------------------------------------------------------------------------------------------------
def glued(ms, now=None):
    """hhmm with its own space glued, for a line that must not break inside the time."""
    return hhmm(ms, now).replace(" ", NB)


def share_of(value, acct, approx=False):
    """A position's share of the account as a side line prints it; None when the account is not read."""
    if not (acct and acct["value"] > 0):
        return None
    return ("\u2248" if approx else "") + share(value / acct["value"])


def side_line(b, part_of=None):
    return T_SIDE_LINE.format(side=SIDE[b["side"]], coin=esc(b["coin"])) + (T_SHARE.format(share=part_of) if part_of else "")


def head(title, rank, b, now, part_of=None):
    lines = ["<b>%s%s%s</b>" % (title, SEP, tag(rank)), side_line(b, part_of)]
    if b.get("late"):
        lines.append(T_LATE.format(hhmm=glued(b["t0"], now)))
    return lines


def mark(up, gain):
    """The price mark: a triangle the way the price went from the entry, green where it gains the whale, red where
    it loses him -- the copy bot's own custom emoji once its set is read, else the emoji it stands for."""
    key = ("up" if up else "down") + ("-gain" if gain else "-loss")
    if MARKS and MARKS.get(key):
        return '<tg-emoji emoji-id="%s">%s</tg-emoji>' % (MARKS[key], MARK_ALT[up])
    return MARK_ALT[up]


def move_line(entry, px, side, with_pct=True):
    """\u0412\u0445\u043e\u0434 1602.5 \u2192 \u25b2 1609.3 \u00b7 \u22120.4 %: the price after the arrow carries its mark -- a short's price above the
    entry a red triangle up, below it a green one down; a long's green up, red down."""
    move = side * (px / entry - 1) if entry > 0 else 0.0
    gain = move >= 0
    text = T_MOVE.format(entry=price(entry), mark=mark(gain == (side > 0), gain), now=price(px))
    return text + (SEP + pct(move) if with_pct else "")


def size_line(value, lev=None):
    return T_SIZE.format(value=usd(value)) + (SEP + lev_text(lev) if lev else "")


def exit_lines(b, entry, side):
    """The whale's resting take and stop, each with its distance from his entry; one line when he has neither."""
    if b.get("exits") is None:
        return [T_EXITS_NA]
    stops, targets = b["exits"]
    if not stops and not targets:
        return [T_EXITS_NONE]

    def one(tpl, none, prices):
        if not prices:
            return none
        more = T_MORE.format(n=len(prices) - 1) if len(prices) > 1 else ""
        return tpl.format(px=price(prices[0]), pct=pct(side * (float(prices[0]) / entry - 1)), more=more)
    return [one(T_TAKE, T_TAKE_NONE, targets), one(T_STOP, T_STOP_NONE, stops)]


def room(p):
    return pct(abs(p["liq"] / p["mark"] - 1), signed=False)


def liq_line(pos):
    """TZ-93: the whale's liquidation and its distance, whenever his position is read -- \u00ab\u043d\u0435 \u0433\u0440\u043e\u0437\u0438\u0442\u00bb when Hyperliquid
    names no price at which it would be liquidated."""
    if not pos:
        return []
    return [T_LIQ_LINE.format(px=price(pos["liq"]), room=room(pos)) if pos["liq"] else T_LIQ_NONE]


def twap_lines(b, grows):
    """TZ-110: while a TWAP order fills: that the whale builds or closes in parts, and the order's plan once read."""
    if not b.get("twap"):
        return []
    plan = b.get("plan")
    return [T_TWAP[grows]] + ([T_TWAP_PLAN.format(value=usd(plan["sz"] * b["notional"] / float(b["qty"])),
                                                  held=held(plan["minutes"] * 60000).replace(" ", NB))] if plan else [])


def test_line(b, both=True):
    return [T_IN_TEST] if b.get("in_test") else [T_NOT_IN_TEST] if both else []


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
    lines = head(H_OPEN, rank, b, now, share_of(value, acct, approx=pos is None))
    lines.append(T_ENTRY.format(px=price(entry)))
    lines.append(size_line(value, pos["lev"] if pos else None))
    lines += twap_lines(b, True) + exit_lines(b, entry, b["side"]) + liq_line(pos) + test_line(b, both=False)
    return "\n".join(lines)


def render_add(b, rank, pos, acct, now):
    px = b["notional"] / float(b["qty"])
    value = pos["value"] if pos else float(abs(b["end"])) * px
    lines = head(H_ADD, rank, b, now, share_of(value, acct, approx=pos is None))
    lines.append(T_ADD_LINE.format(value=usd(b["notional"]), px=price(px)))
    lines.append(size_line(value, pos["lev"] if pos else None))
    was, entry = b.get("entry_before"), pos["entry"] if pos else px
    if was:
        entry = pos["entry"] if pos else (float(abs(b["start"])) * was + b["notional"]) / float(abs(b["end"]))
        lines.append(T_AVG.format(was=price(was), now=price(entry)))
        ahead = b["side"] * (px - was) / was      # where the price stood against his average when he added
        lines.append((T_WITH if ahead >= 0 else T_AGAINST).format(pct=pct(ahead)))
    lines += twap_lines(b, True) + exit_lines(b, entry, b["side"]) + liq_line(pos) + test_line(b, both=False)
    return "\n".join(lines)


def render_trim(b, rank, pos, acct, now):
    px = b["notional"] / float(b["qty"])
    left = pos["value"] if pos else float(abs(b["end"])) * px
    lines = head(H_TRIM, rank, b, now, share_of(left, acct, approx=pos is None))
    lines.append(T_TRIM_LINE.format(value=usd(b["notional"]), part=part(float(b["qty"]) / float(abs(b["start"])))))
    lines.append(move_line(b["entry_before"], px, b["side"]) if b.get("entry_before") else T_EXIT.format(px=price(px)))
    lines.append(T_FIXED.format(mark=GAIN if b["pnl"] >= 0 else LOSS, pnl=usd(b["pnl"], signed=True)))
    lines.append(T_LEFT.format(value=usd(left)))
    return "\n".join(lines + twap_lines(b, False) + test_line(b))


def render_close(b, rank, now):
    px = b["notional"] / float(b["qty"])
    total = b.get("realized")
    pnl = total if total is not None else b["pnl"]
    was = b.get("entry_before")
    move = b["side"] * (px / was - 1) if was else None
    win = pnl > 0 if (pnl or move is None) else move > 0
    lines = head(H_CLOSE[win], rank, b, now)
    lines.append(move_line(was, px, b["side"]) if was else T_EXIT.format(px=price(px)))
    lines.append((T_RESULT if total is not None else T_RESULT_LAST).format(mark=GAIN if pnl >= 0 else LOSS,
                                                                            pnl=usd(pnl, signed=True)))
    lines.append(T_SIZE.format(value=usd(b["notional"])))
    if b.get("opened_ms"):
        lines.append(T_HELD.format(held=held(b["t0"] - b["opened_ms"]).replace(" ", NB)))
    return "\n".join(lines + test_line(b))


def render_flip(b, rank, pos, acct, now):
    was_side, side = sign(b["start"]), sign(b["end"])
    lines = ["<b>%s%s%s</b>" % (H_FLIP, SEP, tag(rank)),
             T_FLIP_SIDE.format(was=SIDE[was_side], now=SIDE[side], coin=esc(b["coin"]))]
    if b.get("late"):
        lines.append(T_LATE.format(hhmm=glued(b["t0"], now)))
    px = b["notional"] / float(b["qty"])
    was = b.get("entry_before")
    total = b.get("realized")
    pnl = total if total is not None else b["pnl"]
    lines.append(T_FLIP_CLOSED.format(icon="\u2705" if pnl > 0 else "\u274c", side=SIDE_WORD[was_side],
                                      mark=GAIN if pnl >= 0 else LOSS, pnl=usd(pnl, signed=True)))
    lines.append(move_line(was, px, was_side) if was else T_EXIT.format(px=price(px)))
    value = pos["value"] if pos else float(abs(b["end"])) * px
    entry = pos["entry"] if pos else px
    part_of = share_of(value, acct, approx=pos is None)
    lines.append(T_FLIP_OPENED.format(side=SIDE_WORD[side], px=price(entry),
                                      share=T_SHARE.format(share=part_of) if part_of else ""))
    lines.append(size_line(value, pos["lev"] if pos else None))
    lines += exit_lines(b, entry, side) + liq_line(pos) + test_line(b, both=False)
    return "\n".join(lines)


def render_liq(b, rank, pos, acct, now):
    b = dict(b, side=sign(b["start"]))
    px = b["notional"] / float(b["qty"])
    lines = head(H_LIQ, rank, b, now)
    lines.append(T_LIQ_PART.format(part=part(float(b["qty"]) / float(abs(b["start"])))))
    lines.append(move_line(b["entry_before"], px, b["side"]) if b.get("entry_before") else T_EXIT.format(px=price(px)))
    lines.append(T_RESULT.format(mark=GAIN if b["pnl"] >= 0 else LOSS, pnl=usd(b["pnl"], signed=True)))
    if b["end"] != 0:
        lines.append(T_LEFT.format(value=usd(pos["value"] if pos else float(abs(b["end"])) * px)))
    return "\n".join(lines + test_line(b))


def render_margin(rank, coin, was, now_pos, delta, in_test, at, now):
    lines = ["<b>%s%s%s</b>" % (H_MARGIN[delta > 0], SEP, tag(rank)),
             T_SIDE_LINE.format(side=SIDE[now_pos["side"]], coin=esc(coin))]
    if now - at > LATE_S * 1000:
        lines.append(T_LATE.format(hhmm=glued(at, now)))
    lines.append(T_MARGIN_MOVE[delta > 0].format(amount=usd(abs(delta))))
    lines.append(T_MARGIN_NOW.format(value=usd(now_pos["margin"])))
    if was["liq"] and now_pos["liq"]:
        lines.append(T_MARGIN_LIQ.format(was=price(was["liq"]), now=price(now_pos["liq"])))
        lines.append(T_MARGIN_ROOM.format(was=room(was), now=room(now_pos)))
    if in_test:
        lines.append(T_IN_TEST)
    return "\n".join(lines)


def render_money(rank, amount, source, acct, at, now):
    lines = ["<b>%s%s%s</b>" % (H_MONEY[amount > 0], SEP, tag(rank))]
    if now - at > LATE_S * 1000:
        lines.append(T_LATE.format(hhmm=glued(at, now)))
    lines.append(T_MONEY_LINE.format(amount=usd(amount, signed=True), source=MONEY_SOURCE.get(source, source)))
    if acct and acct["value"] > 0:
        lines.append(T_ACCOUNT.format(value=usd(acct["value"]), lev="%.2f" % (acct["ntl"] / acct["value"])))
    return "\n".join(lines)


def render_down(rank, st):
    """TZ-112: a whale's downturn as it begins or ends: how far under his peak he stands and his last four weeks."""
    return "\n".join(["<b>%s%s%s</b>" % (H_DOWN[bool(st["down"])], SEP, tag(rank))] + peak_lines(st, "")
                     + ([T_DOWN_FOOT, T_DOWN_BUTTON] if st["down"] else []))


def peak_lines(st, mark=DOWN + NB):
    """How far under his peak he stands, in a downturn since when; and his last four weeks, which say whether he comes back."""
    return [mark + T_DOWN.format(date=ddmm(st["down"]), pct=pct(-st["peak"])) if st["down"]
            else T_PEAK.format(pct=pct(-st["peak"])),
            T_MONTH.format(mark=GAIN if st["month"] >= 0 else LOSS, pct=pct(st["month"]))]


def most():
    """What the fall from a peak may be before it is a downturn: 25 %."""
    return pct(DOWN_IN, signed=False).replace(".0", "")


def hello():
    return T_HELLO.format(places=PLACES, most=most())


def whole_pct(x):
    """A fraction as whole percents for the table of places: +171%, \u22128%, 0%."""
    n = round(100 * x)
    return ("%+d%%" % n).replace("-", MINUS) if n else "0%"


def places_text(rows, moved=()):
    """TZ-112: the table of places, the best first: each whale's year, last four weeks and distance from his peak, the mark of
    a downturn beside his number; under it whoever changed place: (address, the number before or None, the number now or
    None)."""
    def line(n, mark, who, *figures):
        return "%-2s" % n + (mark or "  ") + "%-9s" % who + "".join("%6s" % x for x in figures)
    table = [line(PLACES_HEAD[0], None, *PLACES_HEAD[1:])]
    for rank, addr, st in rows:
        st = st if st and "down" in st else None
        table.append(line(rank, st and st["down"] and DOWN, paper.addr_short(addr)[2:],
                          *([whole_pct(st["year"]), whole_pct(st["month"]), whole_pct(-st["peak"])] if st else [T_NA] * 3)))
    return "\n".join([H_PLACES, "<pre>" + "\n".join(table) + "</pre>",
                      T_PLACES_WHAT.format(most=most())]
                     + [T_MOVED.format(addr=paper.addr_short(a)[2:], was=number(was) if was else T_MOVED_NEW,
                                       now=number(now) if now else T_MOVED_OUT) for a, was, now in moved])


def log_line(b):
    """The burst as one entry of the panel's last 24 hours: its head, then -- after a line break -- its price and
    its money: the size of an open or an add, the whale's result of a trim, a close, a flip or a liquidation."""
    k = b["kind"]
    side = SIDE_WORD[sign(b["start"]) or sign(b["end"])]
    px = price(b["notional"] / float(b["qty"]))
    if k in ("open", "add"):
        what = SIDE_WORD[sign(b["end"])] + NB + b["coin"]
        money = usd(b["notional"], signed=k == "add")
    else:
        pnl = b["realized"] if k in ("close", "flip") and b.get("realized") is not None else b["pnl"]
        money = (GAIN if pnl >= 0 else LOSS) + NB + usd(pnl, signed=True)
        what = side + NB + b["coin"]
        if k == "trim":
            what += NB + MINUS + part(float(b["qty"]) / float(abs(b["start"])))
        elif k == "flip":
            what = side + NB + "\u2192" + NB + SIDE_WORD[sign(b["end"])] + NB + b["coin"]
        else:
            what += T_LOG_WORD[k]
    icon = ("\u2705" if (b["realized"] if b.get("realized") is not None else b["pnl"]) > 0 else "\u274c") if k == "close" \
        else LOG_ICON[k]
    return T_LOG_HEAD.format(icon=icon, what=what) + "\n" + T_LOG_SUB.format(px=px, money=money)


def log_margin(side, coin, delta):
    return T_LOG_HEAD.format(icon="\U0001f4b0" if delta > 0 else "\U0001f4b8", what=SIDE_WORD[side] + NB + coin + T_LOG_WORD["margin"]) \
        + "\n" + usd(delta, signed=True)


def log_money(amount, source):
    return T_LOG_MONEY[amount > 0] + "\n" + T_MONEY_LINE.format(amount=usd(amount, signed=True),
                                                                source=MONEY_SOURCE.get(source, source))


def split_entry(line):
    """A log entry's head and the line under it: TZ-92 keeps them apart by a newline; an entry written before it, on
    one line, is cut before its \u00ab\u043f\u043e\u00bb. Every space but the one after a dot or an arrow is glued."""
    if "\n" in line:
        head, _, sub = line.partition("\n")
    else:
        head, cut, rest = line.replace(NB, " ").partition(" \u043f\u043e ")
        sub = "\u043f\u043e " + rest if cut else ""
    return reglue(head), reglue(sub)


def reglue(text):
    t = text.replace(NB, " ").replace(" \u00b7 ", "\x00").replace(" \u2192 ", "\x01").replace(" ", NB)
    return t.replace("\x00", SEP).replace("\x01", ARROW)


def tbilisi(ms):
    return datetime.fromtimestamp(ms / 1000, tz=announce.TBILISI)


def island(rows):
    """A table in a preformatted block: each label padded to ISLAND_PAD, its value after it."""
    return "<pre>" + "\n".join(esc((label.ljust(ISLAND_PAD) + value).replace(NB, " ")) for label, value in rows) + "</pre>"


def moved(p):
    return p["side"] * (p["mark"] / p["entry"] - 1) if p["entry"] > 0 else 0.0


def card_quote(c, p, part_of, ex, test, held_ms):
    """The feed's own card: title; entry \u2192 price with its mark; a quote with the result and the liquidation, the
    position and its leverage, the take and the stop, the time in the trade."""
    move = moved(p)
    inside = [T_CARD_RESULT.format(mark=GAIN if move >= 0 else LOSS, pct=pct(move))
              + (T_CARD_LIQ.format(px=price(p["liq"]), room=room(p)) if p["liq"] else T_CARD_NOLIQ),
              size_line(p["value"], p["lev"])]
    exits_text = SEP.join(T_CARD_EXIT[k].format(px=price(x)) for k, x in ex)
    if exits_text:
        inside.append(exits_text[0].upper() + exits_text[1:])
    if held_ms is not None:
        inside.append(T_CARD_HELD.format(held=held(held_ms).replace(" ", NB)))
    return "\n".join([T_CARD_HEAD.format(side=SIDE[p["side"]], coin=esc(c), share=part_of,
                                         test=SEP + TEST_MARK if test else ""),
                      move_line(p["entry"], p["mark"], p["side"], with_pct=False),
                      "<blockquote>" + "\n".join(inside) + "</blockquote>"])


def card_island(c, p, part_of, ex, test, held_ms):
    """The guard bot's card: title, the result in colour with the share and the test's mark, then the table --
    entry, price, liquidation and its distance, position, PnL, ROE, take, stop, time in the trade."""
    move = moved(p)
    rows = [(I_ENTRY, price(p["entry"])), (I_PRICE, price(p["mark"])),
            (I_LIQ, "%s \u00b7 %s" % (price(p["liq"]), room(p)) if p["liq"] else I_LIQ_NONE),
            (I_SIZE, usd(p["value"])), (I_PNL, usd(p["upnl"], signed=True))]
    if p["margin"] > 0:
        rows.append((I_ROE, pct(p["upnl"] / p["margin"])))
    rows += [(I_TAKE if k == "take" else I_STOP, price(x)) for k, x in ex]
    if held_ms is not None:
        rows.append((I_HELD, held(held_ms)))
    return "\n".join([T_ISLAND_TITLE.format(dot=DOT_SIDE[p["side"]], coin=esc(c), side=SIDE_WORD[p["side"]],
                                            lev=lev_text(p["lev"])),
                      T_ISLAND_LINE.format(mark=GAIN if move >= 0 else LOSS, pct=pct(move), share=part_of,
                                           test=SEP + TEST_MARK if test else ""),
                      island(rows)])


def actions_block(log, now, guard):
    """The whale's last actions of 24 hours, newest first, LOG_ROWS of them: in the guard bot's style one table, in
    the feed's own a head in bold and a line under it each, an empty line between; yesterday's after a mark."""
    recent = sorted((e for e in log if now - e["t"] <= LOG_KEEP_MS), key=lambda e: -e["t"])
    if not recent:
        return T_ACTIONS_NONE
    head = T_ACTIONS_HEAD.format(shown=T_ACTIONS_OF.format(k=LOG_ROWS, n=len(recent)) if len(recent) > LOG_ROWS
                                 else len(recent))
    today, table, parts, marked = tbilisi(now).date(), [], [head], False
    for e in recent[:LOG_ROWS]:
        first, second = split_entry(e["line"])
        at = tbilisi(e["t"])
        if at.date() != today and not marked:
            table.append(T_ACTIONS_DAY)
            parts += ["", "<i>%s</i>" % T_ACTIONS_DAY]
            marked = True
        table.append(esc(("%s %s" % (at.strftime("%H:%M"), first)).replace(NB, " ")))
        parts += ["", "<b>%s%s%s</b>" % (at.strftime("%H:%M"), SEP, esc(first))]
        if second:
            table.append(esc((" " * 6 + second.split(NB, 1)[-1] if second.startswith(T_LOG_PRICE) else " " * 6 + second)
                             .replace(NB, " ")))
            parts.append(SUB + esc(second))
    return head + "\n<pre>" + "\n".join(table) + "</pre>" if guard else "\n".join(parts)


def panel(rank, addr, pos, acct, orders, symbols, test_open, log, at, now, opened=None, style=None, stand=None):
    """The whale's account at one instant, as messages: its summary and a card per position on Binance -- in as many
    messages as Telegram's length needs --, then a message of his last actions; log is None for a whale of the reserve,
    whose actions are not read. Whale 1 in the guard bot's style, every other whale in the feed's own (PANEL_STYLE), until
    the owner picks one."""
    guard = (style or PANEL_STYLE.get(rank, "quote")) == "island"
    whale = tag(rank)
    rows = sorted(pos.items(), key=lambda kv: -kv[1]["value"])
    listed = [(c, p) for c, p in rows if paper.symbol_for(c, symbols)]
    off = [c for c, p in rows if not paper.symbol_for(c, symbols)]
    value = acct["value"] if acct["value"] > 0 else None
    lev = "%.2f" % (acct["ntl"] / acct["value"]) if acct["value"] > 0 else T_NA
    longs = sum(1 for c, p in rows if p["side"] > 0)
    sides = [T_PANEL_SIDES[s].format(n=n) for s, n in ((1, longs), (-1, len(rows) - longs)) if n]
    upnl = sum(p["upnl"] for c, p in rows)
    tested = sum(1 for c, p in rows if test_open and test_open.get(c) == p["side"])
    title = T_PANEL_HEAD.format(whale=whale, rank=rank, addr=esc(paper.addr_short(addr)))
    if guard:
        counts = (["%d LONG" % longs] if longs else []) + (["%d SHORT" % (len(rows) - longs)] if len(rows) > longs else [])
        summary = [(I_ACCOUNT, usd(acct["value"])), (I_LEV, "\u00d7" + lev),
                   (I_POSITIONS, T_ISLAND_SIDES.format(n=len(rows), sides=" \u00b7 ".join(counts)) if rows else I_NONE)]
        if rows:
            summary.append((I_UPNL, usd(upnl, signed=True)))
        if test_open is not None and rows:      # None: the test's view not written yet
            summary.append((I_TEST, T_ISLAND_TEST.format(n=tested, total=len(rows))))
        if stand:
            summary += [("\u0421 " + ddmm(stand["since_ms"]), pct(stand["ret"])), (I_PEAK, pct(-stand["peak"]))]
            summary += [(I_DOWN, ddmm(stand["down"]) + " " + DOWN)] if stand["down"] else []
            summary.append((I_MONTH, pct(stand["month"])))
        first = title + "\n" + island(summary)
    else:
        lines = [title, T_ACCOUNT.format(value=usd(acct["value"]), lev=lev)]
        if rows:
            lines.append(T_PANEL_COUNT.format(n=len(rows), word=plural(len(rows), POSITION_WORDS), sides=SEP.join(sides)))
            lines.append(T_PANEL_UPNL.format(mark=GAIN if upnl >= 0 else LOSS, pnl=usd(upnl, signed=True)))
            if test_open is not None:
                lines.append(T_PANEL_TEST.format(n=tested, total=len(rows)))
        else:
            lines.append(T_PANEL_NONE)
        if stand:
            lines += [T_SINCE.format(date=ddmm(stand["since_ms"]), mark=GAIN if stand["ret"] >= 0 else LOSS, pct=pct(stand["ret"]))]
            lines += peak_lines(stand)
        if log is None:
            lines.append(T_RESERVE)
        first = "\n".join(lines)
    cards = []
    for c, p in listed:
        stops, targets = exits(orders, c, p["side"]) if orders is not None else ([], [])
        ex = ([("take", targets[0])] if targets else []) + ([("stop", stops[0])] if stops else [])
        t_open = (opened or {}).get(c)
        held_ms = now - t_open if t_open is not None and now > t_open else None
        part_of = share(p["value"] / value) if value else T_NA
        test = bool(test_open and test_open.get(c) == p["side"])
        cards.append((card_island if guard else card_quote)(c, p, part_of, ex, test, held_ms))
    foot = ([T_PANEL_OFF.format(coins=", ".join(esc(c) for c in off))] if off else []) + [T_PANEL_AT.format(hhmm=hhmm(at))]
    foot = "\n".join(foot)
    messages, cur = [], first
    for card in cards:
        if visible(cur + "\n\n" + card + "\n\n" + foot) > TEXT_SAFE:
            messages.append(cur)
            cur = T_PANEL_CONT.format(whale=whale, rank=rank)
        cur += "\n\n" + card
    messages.append(cur + "\n\n" + foot)
    return messages + ([actions_block(log, now, guard)] if log is not None else [])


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

    def __init__(self, api, owner, info=None, clock=None, sleep=time.sleep, state_path=STATE_PATH, post=None):
        self.api, self.owner, self.sleep, self.state_path = api, owner, sleep, state_path
        self.post = post or (lambda method, params, files: upload(self.api.token, method, params, files))
        self.marks_off = False
        self.clock = clock or paper.now_ms
        self.limiter = paper.Limiter(WEIGHT_PER_MIN)
        self.info = info or (lambda body: paper.info(body, self.limiter))
        self.q = queue.Queue()
        self.lock = threading.Lock()
        self.whales, self.view, self.symbols = {}, None, set()
        self.state = {"v": 1, "whales": {}}
        self.saved = None
        self.last_call = 0.0
        self.due, self.read_at = {"view": 0, "symbols": 0, "notices": 0, "marks": 0}, {}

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
        return self.state["whales"].setdefault(addr, {"cursor": None, "tids": [], "twap_cursor": None, "twap_tids": [],
                                                       "realized": {}, "in_test": {}, "log": []})

    def wanted(self):
        """The whales told live."""
        with self.lock:
            return {a for a, w in self.whales.items() if w["rank"] <= PLACES}

    def stand(self, addr):
        """The whale's last standing, or None until one is read."""
        st = self.mine(addr).get("stand")
        return st if st and "down" in st else None

    # -- what the test and the exchange say
    def reload_places(self):
        """TZ-112: whom the bot follows and in which place: analyst/owner.json's "places" as main holds it, the best first, ten
        at most, and after them the copy test's picks it does not name, until the test has its verdict. A file that cannot be
        read, or names an account twice, changes nothing."""
        view = self.view or {}
        picks = {p["address"].lower(): p["join_ms"] for p in sorted(view.get("picks") or (), key=lambda p: p["rank"])}
        try:
            with open(OWNER_FILE, encoding="utf-8") as fh:
                rows = [(r["address"].lower(), paper.day_start(r["since"])) for r in json.load(fh).get("places") or ()]
            if len(dict(rows)) < len(rows):
                raise ValueError("an account twice")
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            if self.whales:
                return
            common.log("whales: places not read (%s)" % exc.__class__.__name__)
            rows = []
        if not view.get("verdict"):
            rows += [x for x in picks.items() if x[0] not in dict(rows)]
        want = {a: (k, picks.get(a, day)) for k, (a, day) in enumerate(rows[:USERS_MAX], 1)}
        told = self.state.get("places")
        out = [a for a, w in self.whales.items() if a not in want or w["rank"] <= PLACES < want[a][0]]
        for a in out:
            for coin in list(self.whales[a]["bursts"]):
                self.finish(a, coin)
        with self.lock:
            for a in out:
                del self.whales[a]
            for a, (rank, day) in want.items():
                w = self.whales.setdefault(a, {"snaps": [], "bursts": {}, "seen": {}})
                if rank <= PLACES < min(w.get("rank", USERS_MAX), (told or {a: 1}).get(a, USERS_MAX)):
                    self.mine(a).update(cursor=None, twap_cursor=None)      # told from now on: the days before are no news
                w.update(rank=rank, join_ms=day)

    def reload_view(self):
        """The paper test's view, else the selection the deployer's clone holds; then the places."""
        now = self.clock()
        view = common.read_json(common.COPY_VIEW)
        if not view:
            try:
                with open(SELECTION_PATH, encoding="utf-8") as fh:
                    sel = json.load(fh)
                view = {"follow_from_ms": sel["follow_from_ms"], "window_end_ms": sel["window_end_ms"],
                        "cap_ms": sel["follow_from_ms"] + paper.RUN_ON_MAX_DAYS * paper.DAY_MS,
                        "episodes_min": paper.EPISODES_MIN, "window": None, "cut": False, "verdict": None,
                        "picks": [{"address": p["address"], "rank": p.get("rank"), "join_ms": sel["follow_from_ms"],
                                   "booked": None, "open": []} for p in sel["picks"]], "fallback": True}
            except (OSError, ValueError, KeyError):
                view = self.view
        self.view = view
        for p in (view or {}).get("picks") or ():
            st = self.mine(p["address"].lower())
            for coin, side, t_open in p.get("open") or ():
                st["in_test"][coin] = {"side": side, "t_open": t_open, "seen": now}
            for coin in [c for c, x in st["in_test"].items() if now - x["seen"] > TEST_KEEP_MS]:
                del st["in_test"][coin]
        self.reload_places()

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

    def placed(self):
        """[(number, address)], the best first."""
        return sorted((w["rank"], a) for a, w in self.whales.items())

    def keyboard(self, styled=True):
        """A button per whale -- the places told live, then the reserve --, red and marked while he is in a downturn; under
        them the table of places and the test."""
        rows = [], [], [{"text": PLACES_BUTTON}, {"text": TEST_BUTTON}]
        for rank, a in self.placed():
            down = bool((self.stand(a) or {}).get("down"))
            rows[rank > PLACES].append(dict({"text": tag(rank) + DOWN * down}, **({"style": "danger"} if down and styled else {})))
        return {"keyboard": [r for r in rows if r], "resize_keyboard": True, "is_persistent": True}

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
        if status == 400 and "<tg-emoji" in text:
            params["text"] = text = self.marks_refused(doc, text)
            status, doc = self.call("sendMessage", params)
        if status == 400:                            # the last try: no markup, no colour on a button
            params.pop("parse_mode")
            params["text"] = plain(text)
            if keyboard:
                params["reply_markup"] = self.keyboard(styled=False)
            status, doc = self.call("sendMessage", params)
        if status == 200 and doc.get("ok"):
            return doc["result"]["message_id"]
        common.log("whales: send status=%s" % status)
        return None

    def edit(self, message_id, text):
        params = {"chat_id": self.owner, "message_id": message_id, "text": text, "parse_mode": "HTML",
                  "link_preview_options": NO_PREVIEW}
        status, doc = self.call("editMessageText", params)
        if status == 400 and "<tg-emoji" in text and "not modified" not in str(doc.get("description", "")):
            params["text"] = text = self.marks_refused(doc, text)
            status, doc = self.call("editMessageText", params)
        if status == 400 and "not modified" in str(doc.get("description", "")):
            return True
        if status == 400:
            params.pop("parse_mode")
            params["text"] = plain(text)
            status, doc = self.call("editMessageText", params)
        return status == 200

    # -- the price marks (TZ-92)
    def ensure_marks(self):
        """The four marks' custom emoji ids: kept in the state, else read from the bot's own set, which is created
        once, owned by the owner, when Telegram answers that it does not exist. True once they are known."""
        global MARKS
        kept = (self.state.get("marks") or {}).get("ids")
        if isinstance(kept, list) and len(kept) == len(MARK_KEYS):
            MARKS = dict(zip(MARK_KEYS, kept))
            return True
        status, doc = self.call("getMe", {})
        me = doc.get("result") if status == 200 else None
        if not (isinstance(me, dict) and me.get("username")):
            common.log("whales: marks not read, getMe status=%s" % status)
            return False
        name = "%s_by_%s" % (MARKS_NAME, me["username"])
        status, ids = self.read_marks(name)
        if ids is None and status == 400:
            files = {"m%d" % i: mark_png(k.startswith("up"), k.endswith("gain")) for i, k in enumerate(MARK_KEYS)}
            stickers = [{"sticker": "attach://m%d" % i, "format": "static", "emoji_list": [MARK_ALT[k.startswith("up")]]}
                        for i, k in enumerate(MARK_KEYS)]
            status, doc = self.post("createNewStickerSet", {"user_id": self.owner, "name": name, "title": MARKS_TITLE,
                                                            "sticker_type": "custom_emoji", "stickers": stickers}, files)
            if not (status == 200 and doc.get("ok")):
                common.log("whales: marks not created status=%s (%s)" % (status, common.redact(doc.get("description", ""))))
                return False
            status, ids = self.read_marks(name)
        if ids is None:
            common.log("whales: marks not read, getStickerSet status=%s" % status)
            return False
        self.state["marks"] = {"name": name, "ids": ids}
        MARKS = dict(zip(MARK_KEYS, ids))
        common.log("whales: marks ready (%s)" % name)
        return True

    def read_marks(self, name):
        """(status, ids): the set's custom emoji ids in MARK_KEYS' order, or None when it is not the four marks."""
        status, doc = self.call("getStickerSet", {"name": name})
        found = doc.get("result") if status == 200 and doc.get("ok") else None
        ids = [s.get("custom_emoji_id") for s in (found or {}).get("stickers") or ()] if isinstance(found, dict) else []
        return status, ids if len(ids) == len(MARK_KEYS) and all(isinstance(i, str) and i for i in ids) else None

    def marks_refused(self, doc, text):
        """Telegram refused a text with the marks: they are off until the service restarts, the text goes again with
        the emoji they stand for."""
        global MARKS
        if not self.marks_off:
            common.log("whales: custom emoji refused (%s), marks off" % common.redact(doc.get("description", "")))
        MARKS, self.marks_off = None, True
        return bare(text)

    # -- the stream's answers
    def handle(self, item):
        kind, addr, data = item
        if addr is not None and addr not in self.wanted():      # his place is another's since this was sent
            return
        if kind == "fills" and not data.get("isSnapshot"):
            self.take_fills(addr, data.get("fills") or [])
        elif kind == "slices" and not data.get("isSnapshot"):
            self.take_fills(addr, slices_of(data.get("twapSliceFills") or []))
        elif kind == "twaps":                                    # its snapshot names those that run now
            self.take_twaps(addr, data.get("history") or [])
        elif kind == "state" and not data.get("dex"):            # the main dex; a builder's lists no coin Binance has
            self.take_state(addr, data.get("clearinghouseState") or {})
        elif kind == "ledger" and not data.get("isSnapshot"):
            self.take_ledger(addr, data.get("nonFundingLedgerUpdates") or [])
        elif kind == "up":
            for a in sorted(self.wanted()):
                self.catch_up(a)
        elif kind == "update":
            self.answer(data)

    def catch_up(self, addr):
        """The fills since the last ones taken, plain and sliced, after a start or a reconnect: six hours at most, each
        told late."""
        st, now = self.mine(addr), self.clock()
        new = [key for key in ("cursor", "twap_cursor") if st.get(key) is None]
        for key in new:
            st[key] = now
        if "cursor" in new:
            return
        try:
            fills, slices = (self.info({"type": kind, "user": addr, "startTime": max(st[key], now - CATCHUP_MAX_S * 1000)})
                             for kind, key in ((paper.PLAIN, "cursor"), (paper.SLICES, "twap_cursor")))
            fills = fills + slices_of(slices)
        except paper.READ_FAILED as exc:
            common.log("whales: catch-up %s failed (%s)" % (paper.addr_short(addr), exc.__class__.__name__))
            return
        self.take_fills(addr, fills)

    def take_twaps(self, addr, rows):
        """TZ-110: the TWAP orders that run now, by their id: one activated joins, any other word of it ends it."""
        runs = self.whales[addr].setdefault("twaps", {})
        for x in rows:
            o = x["state"]
            if x["status"]["status"] == "activated":
                runs[x.get("twapId")] = {"coin": o["coin"], "buy": o["side"] == "B", "sz": float(o["sz"]),
                                         "minutes": int(o["minutes"]), "t": int(o["timestamp"])}
            else:
                runs.pop(x.get("twapId"), None)

    def plan_of(self, addr, ex):
        """The running TWAP order an execution is a slice of: its coin's newest on its side, or None."""
        runs = [r for r in self.whales[addr].get("twaps", {}).values()
                if r["coin"] == ex["coin"] and r["buy"] == (ex["end"] > ex["start"])]
        return max(runs, key=lambda r: r["t"], default=None)

    def take_fills(self, addr, fills):
        """New fills only -- after the cursor of their channel, or at its millisecond with a trade id not yet taken, which
        survives a restart in the state -- grouped per coin and millisecond in position order, each group one execution."""
        w, st, now = self.whales[addr], self.mine(addr), self.clock()

        def fresh(f):
            cur, tids = (st.get("twap_cursor"), st.get("twap_tids")) if f.get("twap") else (st["cursor"], st.get("tids"))
            t = int(f["time"])
            return (f["tid"] not in w["seen"] and t >= w.get("join_ms", 0)
                    and (cur is None or t > cur or (t == cur and f["tid"] not in (tids or ()))))
        new = sorted((f for f in fills if fresh(f)), key=paper.fill_time)
        for (t, coin), group in groupby(new, key=lambda f: (int(f["time"]), f["coin"])):
            group = paper.in_position_order(group, self.position_before(addr, coin, t))
            for f in group:
                w["seen"][f["tid"]] = t
            ex = execution(group, addr)
            w.setdefault("ends", {})[coin] = ex["end"]
            self.take_execution(addr, ex, now)
            for cur, tids, mine in (("cursor", "tids", [f["tid"] for f in group if not f.get("twap")]),
                                    ("twap_cursor", "twap_tids", [f["tid"] for f in group if f.get("twap")])):
                if mine:
                    if st.get(cur) is None or t > st[cur]:
                        st[cur], st[tids] = t, []
                    st[tids] = st[tids] + mine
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

    def money(self, addr, acct):
        """acct with the whole account's value where part of its money stands outside the futures part: a unified
        account's state carries its margin alone (TZ-110)."""
        return acct and dict(acct, value=max(acct["value"], self.mine(addr).get("whole") or 0.0))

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
        gap, longest, _ = limits(ex["twap"] or (b is not None and b["twap"]))
        if (b is not None and kind in MERGE.get(b["kind"], ()) and ex["t"] - b["t_last"] <= gap * 1000
                and ex["t"] - b["t0"] <= longest * 1000):
            b.update(end=ex["end"], t_last=ex["t"], n=b["n"] + ex["n"], qty=b["qty"] + ex["qty"],
                     notional=b["notional"] + ex["notional"], pnl=b["pnl"] + ex["pnl"], fee=b["fee"] + ex["fee"],
                     twap=b["twap"] or ex["twap"], plan=b["plan"] or (ex["twap"] and self.plan_of(addr, ex)) or None,
                     post=None, dirty=True)
            return
        if b is not None:
            self.finish(addr, coin)
        was, _ = self.before(addr, coin, ex["t"])
        b = {"kind": kind, "coin": coin, "symbol": symbol, "side": sign(ex["end"]) or sign(ex["start"]),
             "start": ex["start"], "end": ex["end"], "t0": ex["t"], "t_last": ex["t"], "n": ex["n"], "qty": ex["qty"],
             "notional": ex["notional"], "pnl": ex["pnl"], "fee": ex["fee"], "late": now - ex["t"] > LATE_S * 1000,
             "entry_before": was["entry"] if was and sign(was["szi"]) == sign(ex["start"]) else None,
             "twap": ex["twap"], "plan": self.plan_of(addr, ex) if ex["twap"] else None,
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
        text = render(b, w["rank"], pos, self.money(addr, acct), self.clock())
        if b["msg"] is None:
            b["msg"], b["text"] = self.send(text), text
        elif text != b["text"]:
            if self.edit(b["msg"], text):
                b["text"] = text
        b["last_edit"], b["dirty"] = time.monotonic(), False

    def finish(self, addr, coin):
        """The burst ends: its last edit, which no longer calls a TWAP order running, and its line in the panel's last 24
        hours."""
        w, st = self.whales[addr], self.mine(addr)
        b = dict(w["bursts"].pop(coin), twap=False)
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
                    st["log"].append({"t": at, "line": log_margin(p["side"], coin, delta)})
        for coin, b in w["bursts"].items():
            if b.get("post") is None and at >= b["t_last"]:
                b["post"], b["dirty"] = (pos.get(coin), acct), True

    def take_ledger(self, addr, updates):
        w, now = self.whales[addr], self.clock()
        for u in updates:
            moved = money_of(u, addr)
            if moved is None or abs(moved[0]) < MONEY_MIN_USD:
                continue
            acct = self.money(addr, w["snaps"][-1][2] if w["snaps"] else None)
            at = int(u.get("time") or now)
            self.send(render_money(w["rank"], moved[0], moved[1], acct, at, now))
            self.mine(addr)["log"].append({"t": at, "line": log_money(moved[0], moved[1])})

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
        named = text.replace(DOWN, "").replace(WHALE, "")         # a button of an older keyboard names the same place
        for rank, addr in self.placed():
            if named == number(rank):
                texts = self.panel_texts(addr)
                for i, one in enumerate(texts):
                    self.send(one, keyboard=i == len(texts) - 1)
                return
        if text == PLACES_BUTTON:
            self.send(self.places(), keyboard=True)
        elif text == TEST_BUTTON and self.view is not None:
            self.send(test_panel(dict(self.view, picks=[dict(p, rank=self.whales.get(p["address"].lower(), p)["rank"])
                                                        for p in self.view["picks"]]), self.clock()), keyboard=True)
        else:
            self.send(hello(), keyboard=True)

    def places(self, moved=()):
        return places_text([(rank, a, self.stand(a)) for rank, a in self.placed()], moved)

    def panel_texts(self, addr):
        w, now = self.whales[addr], self.clock()
        snaps = w["snaps"]
        try:
            if snaps and now - snaps[-1][0] < 60000:
                at, pos, acct = snaps[-1]
            else:
                cs = self.info({"type": "clearinghouseState", "user": addr})
                at, pos, acct = int(cs.get("time") or now), positions(cs), account(cs)
        except paper.READ_FAILED:
            return [T_PANEL_UNREAD]
        try:
            orders = self.info({"type": "frontendOpenOrders", "user": addr})
        except paper.READ_FAILED:
            orders = None
        test_open = None if self.view is None or self.view.get("fallback") else {}
        opened = {}
        for p in (self.view or {}).get("picks", []):
            if p["address"].lower() == addr:
                opened.update((c, t_open) for c, side, t_open in p.get("open") or ())
                if test_open is not None:
                    test_open = {c: side for c, side, _ in p.get("open") or ()}
        opened.update((c, r["t_open"]) for c, r in self.mine(addr)["realized"].items() if r.get("t_open"))
        return panel(w["rank"], addr, pos, self.money(addr, acct), orders, self.symbols, test_open,
                     self.mine(addr)["log"] if w["rank"] <= PLACES else None, at, now, opened=opened, stand=self.stand(addr))

    def read_standing(self, addr):
        """The whale's whole account (TZ-110): his result since he is followed, his year, his last four weeks and how far under
        his peak he stands; a downturn told as it begins and as it ends (TZ-112)."""
        w, st, now = self.whales[addr], self.mine(addr), self.clock()
        try:
            pf = dict(self.info({"type": "portfolio", "user": addr}))
            points = since(daily(st.get("track") or (), paper.points_from(pf, now - YEAR_MS)), now - YEAR_MS)
            value, part = points[-1][1], float(pf["perpAllTime"]["accountValueHistory"][-1][1])
        except paper.READ_FAILED + (IndexError,) as exc:
            common.log("whales: standing %s failed (%s)" % (paper.addr_short(addr), exc.__class__.__name__))
            return
        was, result, first = self.stand(addr), lambda ms: paper.standing(since(points, ms))[0], since(points, w["join_ms"])[0][0]
        peak, down = under_peak(points)
        st["track"], st["whole"] = points, value if value > 1.02 * part else None
        st["stand"] = {"since_ms": first, "ret": result(first), "year": result(0), "month": result(now - MONTH_MS), "peak": peak,
                       "down": down}
        if was is not None and bool(was["down"]) != bool(down):
            self.send(render_down(w["rank"], st["stand"]), keyboard=True)

    def tell_places(self):
        """TZ-112: the table of places with the keyboard that shows them, whenever they are not the ones last told; at the first
        start the greeting above it."""
        now_, was = {a: w["rank"] for a, w in self.whales.items()}, self.state.get("places")
        if not now_ or now_ == was:
            return
        moved = [(a, was.get(a), now_.get(a)) for a in sorted({**now_, **(was or {})}, key=lambda a: (now_.get(a, 99), was.get(a, 99)))
                 if was.get(a) != now_.get(a)] if was else ()
        if self.send(self.places(moved) if was else hello() + "\n\n" + self.places(), keyboard=True) is not None:
            self.state["places"] = now_

    # -- the clock's work
    def tick(self):
        now = self.clock()
        if MARKS is None and not self.marks_off and now >= self.due["marks"]:
            self.due["marks"] = now + MARKS_RETRY_S * 1000
            self.ensure_marks()
        if now >= self.due["view"]:
            self.due["view"] = now + VIEW_EVERY_S * 1000
            self.reload_view()
        if now >= self.due["symbols"]:
            self.due["symbols"] = now + SYMBOLS_EVERY_S * 1000
            self.reload_symbols()
        for addr, w in self.whales.items():
            for coin, b in list(w["bursts"].items()):
                gap, longest, every = limits(b["twap"])
                if now - b["t_last"] > gap * 1000 or now - b["t0"] > longest * 1000:
                    self.finish(addr, coin)
                elif b["dirty"] and time.monotonic() - b["last_edit"] >= every:
                    self.publish(addr, coin, b)
        if now >= self.due["notices"]:
            self.due["notices"] = now + NOTICES_EVERY_S * 1000
            self.notices()
        due = [a for _, a in self.placed() if now - self.read_at.get(a, 0) >= STAND_EVERY_S * 1000]
        if due:                                                  # one a tick: ten in a row would hold the live feed
            self.read_at[due[0]] = now
            self.read_standing(due[0])
        else:
            self.tell_places()
        self.save()

    def notices(self):
        """The paper test's notices, oldest first, through the copy bot (bot.send_file's delivery)."""
        for path in bot.outbox_files(common.COPY_OUTBOX):
            try:
                stats = bot.send_file(self.api, self.owner, path)
            except OSError as exc:
                common.log("whales: notice %s unreadable (%s)" % (os.path.basename(path), exc.__class__.__name__))
                continue
            if not stats["complete"] and not stats["dead"]:
                return


def margin_moved(was, now):
    """USDT the whale moved into an isolated position between two states of one size: its raw margin's change less
    the funding it paid meanwhile, which the exchange takes from that margin (measured 02.12.2026)."""
    return (now["raw"] - was["raw"]) + (now["funding"] - was["funding"])


def stream(feed, stop):
    """The stream: the fills, state and ledger of every whale told live, a ping every PING_S, a reconnect after STALE_S of
    silence or any failure, at 1 s doubling to RECONNECT_MAX_S, and once the places change hands."""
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
        delay, subscribed = 1, feed.wanted()
        feed.q.put(("up", None, None))
        last_rx = last_ping = time.monotonic()
        try:
            ws.settimeout(1.0)
            for addr in sorted(subscribed):
                for sub in SUBSCRIPTIONS:
                    ws.send(json.dumps({"method": "subscribe", "subscription": {"type": sub, "user": addr}}))
            while not stop.is_set():
                if feed.wanted() != subscribed:                  # a fresh connection asks for the new places alone
                    raise ConnectionError("places")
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
                if channel in SUBSCRIPTIONS and isinstance(data, dict):
                    feed.q.put((SUBSCRIPTIONS[channel], str(data.get("user", "")).lower(), data))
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
    """SEC seconds of the stream for every whale told live: per whale the subscriptions answered, the snapshot's fills, the
    states and the ledger's snapshot; counts only. Exit 0 when every whale's subscriptions all answered and a state
    arrived."""
    import websocket  # python3-websocket
    feed = Feed(api=None, owner=None)
    feed.reload_view()
    addrs = sorted(feed.wanted())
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
