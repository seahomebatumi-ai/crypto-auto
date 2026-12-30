#!/usr/bin/env python3
"""The incident watch (TZ-106): a hack, a stopped network, a robbed or a closed exchange, told within seconds.

    alarm.py [--state-dir DIR] [--outbox DIR]     the service, crypto-alarm.service
    alarm.py --probe SECONDS                       the stream read that long and its counts printed; writes nothing

Two public sources, read without a key, so the unit holds none. news.treeofalpha.com's stream: over eight hundred
accounts of X -- the projects' own, Lookonchain, Wu Blockchain, The Block, CertiK, GoPlus --, the crypto press, and
Upbit's and Bithumb's notices, each line sent as it appears. And ZachXBT's channel on Telegram, whose word on Bybit's
theft came 17 minutes before the stream's first: its public page, asked every CHANNEL_S for the posts after the last. It
runs no model and requests no run: the owner decides whether to press.

judge() names what a line is about and the kind of its incident. The kinds its words prove are told at once: an
unscheduled closure of deposits, a warning or a delisting at a Korean exchange; an exchange robbed, or one that closed
its withdrawals; a network or service that stopped, its coin the subject of the sentence; a hack of HUGE_USD or more
anywhere. A line that only names a hack beside a coin waits for the price, for such words tell sixteen stories a month
and the price confirms one: shock() does where the coin, measured against BTC, has fallen from its high of the hour
before the line by SIGMAS of its own hourly moves and by FALL_MIN within WAIT_MIN minutes. One it never confirms is
recorded and not told. Map section 10's row of the watch holds the replay every constant here was read on. One alert a
coin and kind in QUIET_H hours, a robbed exchange in RAID_H; each carries the line, its author and link, the price and
the book's view of the coin, the radar's own.

alarm.json keeps every judged line KEEP_D days with what became of it: the record the monthly audit scores. After a
reconnect the stream's history is asked once for what the gap held. A stream silent for SILENT_S is told once, and its
return once. Imports `websocket` from Ubuntu's python3-websocket, as vps/announce.py does; the pages are read by curl,
the radar's own fetch; the rest is the standard library.
"""
import argparse
import collections
import html
import json
import math
import os
import queue
import re
import sys
import tempfile
import threading
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import announce  # noqa: E402
import book  # noqa: E402
import common  # noqa: E402
import paper  # noqa: E402
import radar  # noqa: E402
import score  # noqa: E402

STREAM = "wss://news.treeofalpha.com/ws"
HISTORY = "https://news.treeofalpha.com/api/history?limit=300"
CHANNEL, CHANNEL_SRC = "https://t.me/s/investigations", "ZachXBT"
CHANNEL_S = 30
RECORD = "alarm.json"
MINUTE_MS, HOUR_MS, DAY_MS = 60_000, 3_600_000, 86_400_000
PING_S, LIVE_S = 20, 60                 # vps/liq.py's heartbeat: three unanswered and the stream is dead
FIRST_S, MAX_S = 5, 300                 # reconnect delays, vps/announce.py's
SILENT_S = 3600
LATE_MIN = 360                          # a line the gap held is told this late and no later, its own hour printed
KEEP_D = 45                             # the monthly audit reads a whole month
SIGMAS, FALL_MIN = 3.0, 0.015
SIGMA_H = 720                           # the hourly moves of 30 days
WAIT_MIN = 20
CHECK_S = 20
QUIET_H, RAID_H = 24, 168               # an exchange is robbed once, and the press retells it for days
HUGE_USD = 50e6
HUGE_CHARS, TAIL_CHARS = 200, 60
HEAD_CHARS = 260                        # a line is judged on its opening, where the news stands
NEAR_CHARS = 60
COINS_MAX = 3                           # a line naming more coins is about none of them
MARKET, BTC = "MARKET", "BTCUSDT"
LOOT = ("ETH",)                         # every hacker's money passes through it, so a hack beside it is another's

# --- the coins as a line names them; the keys are index.html's tokens[], and the selftest holds the two equal ----
NAMES = {
    "SUI": "SUI|Sui", "ONDO": "ONDO|Ondo", "LINK": r"\$LINK|Chainlink|ChainLink|CHAINLINK",
    "RENDER": "RENDER|RNDR|Render Network", "NEAR": r"\$NEAR|(?:NEAR|Near) (?:Protocol|Intents|Foundation)",
    "YFI": "YFI|Yearn|yearn|YEARN", "AAVE": "AAVE|Aave", "AVAX": "AVAX|Avalanche|AVALANCHE",
    "FET": r"FET|Fetch\.ai|ASI Alliance|Artificial Superintelligence Alliance", "ENA": "ENA|Ethena|ETHENA|USDe",
    "TAO": "TAO|Bittensor|BitTensor|BITTENSOR|Open(?:t|\u03c4)ensor", "GRAM": "GRAM|TON|Toncoin|TONCOIN",
    "XRP": "XRP|XRPL|Ripple|RIPPLE", "ADA": "ADA|Cardano|CARDANO", "TRX": "TRX|TRON|Tron",
    "SOL": "SOL|Solana|SOLANA", "BCH": "BCH|Bitcoin Cash|BITCOIN CASH", "HYPE": r"\$HYPE|Hyperliquid|HYPERLIQUID|HyperEVM",
    "SKY": r"\$SKY|\$MKR|USDS|MakerDAO|Sky(?:['\u2019]s| Protocol| Ecosystem| token)", "ETH": "ETH|Ethereum|ETHEREUM",
    "HBAR": "HBAR|Hedera|HEDERA", "XLM": "XLM|Stellar|STELLAR", "ALGO": "ALGO|Algorand|ALGORAND",
    "BNB": "BNB|BSC|Binance|BINANCE", "ZEC": "ZEC|Zcash|ZCASH", "UNI": r"\$UNI|Uniswap|UNISWAP",
    "XMR": "XMR|Monero|MONERO", "LIT": "LIT|Lighter|LIGHTER", "MORPHO": "MORPHO|Morpho", "ARB": "ARB|Arbitrum|ARBITRUM",
}
# The exchanges, one robbed or closed told whatever a list coin does; Binance goes by its coin.
PLACES = {
    "BNB": "Binance|BINANCE|binance", "COINBASE": "Coinbase|COINBASE", "BYBIT": "Bybit|BYBIT|ByBit", "OKX": "OKX|OKEx|okx",
    "KRAKEN": "Kraken|KRAKEN|krakenfx", "BITGET": "Bitget|BITGET|BitGet|bitgetglobal", "UPBIT": "Upbit|UPBIT",
    "BITHUMB": "Bithumb|BITHUMB", "KUCOIN": "KuCoin|KUCOIN|Kucoin|kucoincom", "GATE": r"Gate\.io|Gate\.com|GATE\.IO|gate_io",
    "HTX": "HTX|Huobi|HUOBI", "MEXC": "MEXC", "BITFINEX": "Bitfinex|BITFINEX|bitfinex", "BINGX": "BingX|BINGX",
    "CRYPTO.COM": r"Crypto\.com|CRYPTO\.COM|cryptocom", "GEMINI": "GEMINI|Gemini(?= (?:exchange|crypto))", "BITMEX": "BitMEX|BITMEX",
    "DERIBIT": "Deribit|DERIBIT", "BITSTAMP": "Bitstamp|BITSTAMP", "PHEMEX": "Phemex|PHEMEX", "BITMART": "BitMart|BITMART",
    "WHITEBIT": "WhiteBIT|WHITEBIT", "LBANK": "LBank|LBANK", "POLONIEX": "Poloniex|POLONIEX",
}
_NAMED = {sym: re.compile(r"(?<![\w.])[$#@]?(?:%s)(?!\w)" % words) for sym, words in NAMES.items()}

# --- the words of an incident ------------------------------------------------------------------------------------
INCIDENT = re.compile(
    r"(?<![\w-])(?:hack(?:ed|er|ers|s)?|exploit(?:ed|er|ers|s)?|drain(?:ed|s)?|breach(?:ed)?|compromised|under attack"
    r"|51% (?:hashrate )?attack|attack(?:er|ers|s)?|security (?:incident|issue|breach|event|vulnerability)|stolen|theft|looted"
    r"|infinite mint|unauthori[sz]ed|depeg(?:s|ged|ging)?|vulnerability|critical bug|bug|counterfeit|insolven\w+|bad debt"
    r"|frozen|halt(?:s|ed)?|outage|network stall|stop(?:s|ped)? producing|no (?:new )?blocks|downtime|disrupted|offline"
    r"|(?:is|be|being|been|goes|went|gone) (?:currently )?down(?! (?:\d|over|more|about|nearly|almost|from))"
    r"|(?:paus(?:es|ed)|suspend(?:s|ed)) (?:all |the |its |user )?(?:withdrawals?|deposits?))(?![\w-])", re.I)
# A story retold, an event's advertising or its end: no incident of any kind.
STALE = re.compile(
    r"hackathon|hack ?house|hacker ?house|hackers league|hacking (?:on|period)|open (?:house )?hack|hack season|bnb hack"
    r"|hack (?:india|meridian|week|seoul|tokyo)|hack2build|\bhack:|growth hack|life ?hack|ethical hack|bug bounty|contest"
    r"|post-?mortem|recap|case study|sentenc|plead|guilty|trial|lawsuit|anniversar|weekly|monthly|(?:last|this) week"
    r"|\bthe daily\b|newsletter|guide|(?:years?|months?|weeks?) (?:ago|after|since)|last year|(?:from|in) 20\d\d|20\d\d hack"
    r"|quantum|halving|uptime|(?:zero|no) downtime|never goes down|podcast|summit|price (?:prediction|analysis)|top \d"
    r"|crypto to buy|presale|resum|restor|resolution|back online|resolv|refut|\bfud\b"
    r"|(?:outage|incident|annual|security) report|raises|questions", re.I)
# Words that stand beside a hack in advice, markets and courts; a hack alone is judged by them, a stopped network is not.
ASIDE = re.compile(
    r"\bhow\b|prevent|protect(?:s|ed|ing)? (?:against|from)|\betfs?\b|market cap|rall(?:y|ies)|bulls?\b|bears?\b|whale|vitalik"
    r"|saylor|treasury (?:firm|company)|framework|propos(?:al|es|ed)|\bvote\b|refund|compensat|reimburs|recover|fixe[sd]"
    r"|laund|identif|suspects?\b(?! an? )|\btrust\b|painful reminder|you set|migrat(?:es|ed|ion)", re.I)
# A network that stopped, its coin the subject of the clause: a conjunction or another product's name ends the reach.
# Between two anchors a pattern steps by whole words, \w+ and what is not a word, which split a line one way only: a class
# that shares a sign with the gap beside it holds the loop for hours on a line of dashes.
_REACH = (r"(?!(?:as|after|amid|while|following|across|when|but|by|via|like|unlike|layer[- ]?2|l2|rollup|based|protocol|defi|dex"
          r"|wallet|app|dapp|bridge|bot|etf|tokens?|treasury|ecosystem|price|trader|holder|staking|history|funds|stolen|hacker"
          r"|hack|employee|incident|potential|prevents?|avoid(?:s|ed)|nearly)\b)\w+")
STOPPED = re.compile(
    r"(?:[^\w.!?]+" + _REACH + r"){0,9}?[^\w.!?]+(?:"
    r"(?:halt|stop|paus|suspend|freez)(?:s|es|ped|ed)\W+(?:(?:the|its|all|user)\W+)?(?:network|mainnet|blockchain|chain"
    r"|ledger|blocks?|producing|transactions|withdrawals?|deposits?|markets?|services?)|freezes (?:\w+\W+){1,4}markets"
    r"|(?:have|has) been (?:frozen|paused|halted)"
    r"|(?:major |network |mainnet |brief |partial )?outage|network stall|standstill|no (?:new )?blocks|safe mode"
    r"|(?:network|mainnet|blockchain|chain|ledger|layer 1|services?|markets?)(?:[^\w.!?]+" + _REACH + r"){0,5}?"
    r"[^\w.!?]+(?:halts|halted|stalls|stalled|disrupted|offline|frozen|paused|(?:is|being|been|goes|went|gone) (?:currently )?down"
    r"(?! (?:\d|over|more|about|nearly|almost|from|on|to|by|for)))"
    r")(?![\w-])", re.I)
# A hack of any victim as it breaks: the blow and its sum in one breath, and none of the words of a story retold.
_USD = r"\$ ?(\d[\d,]*(?:\.\d+)?) ?(m|mn|mln|million|b|bn|bln|billion)\b\+?"
_ABOUT = r"(?:(?:over|more than|about|around|approximately|nearly|almost|at least|up to|an? estimated|some|roughly|~|US)\W*){0,2}"
_BLOW = r"(?:hack|exploit|breach|heist|theft|attack|cyberattack)"
HUGE = re.compile(
    r"\b(?:hacked|exploited|drained|robbed|attacked|looted)(?: and)? (?:for|of|losing|lost|loses)\W+" + _ABOUT + _USD
    + r"|\b(?:suffer(?:s|ed)?|hit by|hit with|loses|lost|confirms?|discloses?)\W+(?:an?\W+|the\W+)?" + _ABOUT + _USD
    + r"(?:\W+\w+){0,3}?\W+" + _BLOW + r"\b"
    + r"|" + _USD + r"(?:\W+(?:worth|in)\W+(?:of\W+)?[\w$ ]{0,30}?)?\W+(?:(?:has|have) been |was |were )?(?:stolen|drained)\b"
    + r"|\b" + _BLOW + r" of [\w' ]{0,40}?(?:estimated at|worth)\W+" + _ABOUT + _USD
    + r"|\bdrain(?:s|ed) " + _ABOUT + _USD + r"[^.!?]{0,40}? from\b"
    + r"|\b(?:suspicious|abnormal|irregular) (?:\w+ )?(?:outflows?|withdrawals?|transfers?)\b[^.!?$]{0,45}?" + _USD
    + r"|" + _USD + r"[^.!?$]{0,45}?\babnormally (?:transferred|moved|withdrawn)\b", re.I)
_OLD = (
    r"since|hackers? (?:who|that|move|sold|swap|sent|transfer|bought|has|is)|victims?|report|study"
    r"|quarter|total|so far|this year|first half|seiz\w*|forfeit\w*|arrest\w*|charged|accuse\w*|court|judge|fbi|doj|covered"
    r"|north korea\w*|dprk|lazarus|phishing|scams?|dating back|gone dark|replaces?|replenish\w*|risks?|proved|saved|news|plans"
    r"|attacks|losses|20[12]\d|(?:late|early|mid|in|since|over|during)[- ](?:the (?:past|last)|january|february|march|april|may"
    r"|june|july|august|september|october|november|december|q[1-4]|h[12])"
    r"|on (?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2}")
RETOLD = re.compile(r"\b(?:after|following|fr(?:eez|oz)\w*|trader|bitcoiner|investor|holder|poisoning|social[- ]engineering|%s)\b"
                    r"|\bupdate:" % _OLD, re.I)              # nor a person robbed, nor what became of the money
# An exchange robbed, or closed: it is the sentence's subject or the place the money left. Told only up to the blow itself,
# and never where the words before it are a story retold or a leak of names and mail rather than of money.
LEAKED = re.compile(
    r"\b(?:%s|record|data (?:breach|theft|leak|exposure)|(?:users?|customers?|personal) (?:data|info\w*|details)|database|kyc"
    r"|vendor|third[- ]party|x account|twitter|discord|telegram|phishing|shipping|police|authorities|fake|extort\w*|brib\w+"
    r"|social[- ]engineering|clipboard|impersonat\w*|pod|trace|role)\b" % _OLD, re.I)
_SUBJECT = "".join("(?<!%s )" % w for w in "and with serving on from by to of at via like after for in against than or".split())
_BETWEEN = (r"(?:\W+(?!(?:users?|customers?|clients?|accounts?|hackers?|exploiters?|ceo|founder|research|ventures|card|agents?"
            r"|employees?|former|support|after|since|following|for|to|via|with|and|like|linked|tied|if|when|unless|not|no"
            r"|denie[sd]|deny|warns?|aids?|help(?:s|ed)?|trac(?:es?|ks?)|that|third|vendor|ask(?:s|ed)?|says|reclaim\w*"
            r"|recover\w*|return\w*|fr(?:eez|oz)\w*|t)\b)\w+)")
_THEFT = (r"(?:hack|exploit|breach|theft|heist|stolen|security (?:incident|breach)|cyberattack"
          r"|unauthori[sz]ed (?:access|withdrawals?|transfers?))\b")
_RAID = (
    r"SUBJECT BETWEEN{0,4}?\W+(?:hacked|exploited|breached|drained|compromised|robbed|looted|under attack)\b"
    r"|SUBJECT BETWEEN{0,3}?\W+(?:(?:confirm|disclos|report|suffer|investigat)(?:s|es|ed|ing)?|hit (?:by|with)|loses|lost)"
    r"(?: that)?BETWEEN{0,12}?\W+THEFT|\bTHEFT\W+(?:of|at|on|against|from|hits|strikes|rocks)\W+(?:the \w+ )?(?:exchange )?PLACE"
    r"(?!\W+(?:users?|customers?|clients?|hackers?)\b)|\b(?:potential|possible|suspected|alleged|apparent)\W+PLACE\W+THEFT"
    r"|\b(?:withdrawn|drained|outflows?|stolen|taken|missing)\W+from\W+PLACE[^.!?]{0,60}?\bTHEFT")
_SHUT = (r"SUBJECT BETWEEN{0,3}?\W+(?:halt|paus|suspend|freez)(?:s|es|ed)\W+(?:all\W+|its\W+)?(?:(?:crypto|user|customer)\W+)?"
         r"(?:deposits? and withdrawals?|withdrawals?(?: and deposits?)?)\b(?!\W+(?:for|of|on|in|across|via)\b)")


def _of_places(pattern):
    """The pattern once for every exchange, its own names in the place of the capital words."""
    out = {}
    for place, names in PLACES.items():
        word = r"(?<![\w.])[$#@]?(?:%s)(?:['\u2019]s?)?(?![\w-])" % names
        text = pattern.replace("SUBJECT ", "(?-i:%s%s)" % (_SUBJECT, word)).replace("PLACE", "(?-i:%s)" % word)
        out[place] = re.compile(text.replace("BETWEEN", _BETWEEN).replace("THEFT", _THEFT), re.I)
    return out


RAIDED, SHUT = _of_places(_RAID), _of_places(_SHUT)
_ANY_PLACE = re.compile("|".join(PLACES.values()))

# --- the Korean exchanges' notices, in their own words ------------------------------------------------------------
KOREAN = ("Upbit", "Bithumb")
K_CLOSED = re.compile("\uc77c\uc2dc ?(?:\uc911\ub2e8|\uc911\uc9c0)|(?:\uc785\ucd9c\uae08|\ucd9c\uae08|\uc785\uae08) \uc911\ub2e8")
K_PLANNED = re.compile(r"\(\s*\d{1,2}/\d{1,2}|\d{1,2}\uc6d4 ?\d{1,2}\uc77c|\d{1,2}/\d{1,2} ?(?:\uc624\uc804|\uc624\ud6c4|\d{1,2}[:\uc2dc])"
                       "|\uc608\uc815|\uc810\uac80|\uc5c5\uadf8\ub808\uc774\ub4dc|\ud558\ub4dc\ud3ec\ud06c|\uc8fc\uc18c \ubcc0\uacbd|\ucc98\ub9ac\ub7c9|\ud3ec\ud06c")
K_WARNED = re.compile("\uc720\uc758 ?\ucd09\uad6c|\uc720\uc758 ?\uc885\ubaa9 \uc9c0\uc815(?! \ud574\uc81c)")
K_DELISTED = re.compile("\uac70\ub798 ?\uc9c0\uc6d0 \uc885\ub8cc")
K_LIFTED = re.compile("\ud574\uc81c|\uc5f0\uc7a5|\uc5f0\uae30|\uc0ac\uce6d|\ud53c\uc2f1")


def line_of(item):
    """One stream item as a line: its id, stamp, source, author, words and link, or None where it carries no words.
    The live stream sends a post as its author's name and its body, the history as both in one title."""
    if not isinstance(item, dict) or not isinstance(item.get("time"), (int, float)):
        return None
    src, title = str(item.get("source") or ""), str(item.get("title") or "")
    post = re.match(r"([^\n]{0,120}?\(@\w+\))(?::\s|$)", title)
    if post:
        src, who, text = "X", post.group(1), str(item.get("body") or "") or title[post.end():]
    else:
        text = str(item.get("en") or title)
        press = re.match(r"([A-Z0-9][A-Z0-9 .&'/-]{1,40}): ", text)
        who, text = (press.group(1), text[press.end():]) if press else (src, text)
    text = re.sub(r"\s(?:Quote|RT) \[@.*", "", re.sub(r"https?://\S+", " ", html.unescape(text)), flags=re.S)
    text = re.sub(r"\s+", " ", text.replace("`", "'").replace("**", "")).strip()
    if not text:
        return None
    return {"id": str(item.get("_id") or item.get("time")), "ms": int(item["time"]), "src": src, "who": who,
            "text": text, "ko": title if src in KOREAN else "", "url": str(item.get("url") or item.get("link") or "").rstrip("#")}


def named(text):
    """The list coins a text names, in the order of NAMES."""
    return [sym for sym, pattern in _NAMED.items() if pattern.search(text)]


def beside(sym, text, pattern):
    """True where the pattern stands within NEAR_CHARS of the coin's name."""
    spots = [m.span() for m in pattern.finditer(text)]
    return any(max(a - end, start - b) <= NEAR_CHARS for a, b in (m.span() for m in _NAMED[sym].finditer(text))
               for start, end in spots)


def stopped(sym, text):
    """True where the coin is the subject of a stopped network."""
    return any(STOPPED.match(text, m.end()) for m in _NAMED[sym].finditer(text))


def struck(text):
    """The sum of a hack as its line breaks it, in dollars; 0 where the line names none, or where the words before the sum
    and the TAIL_CHARS after it, inside its sentence, tell an old story."""
    m = HUGE.search(text[:HUGE_CHARS])
    if m is None:
        return 0.0
    told = text[:m.end()] + re.split(r"[.!?](?: |$)", text[m.end():m.end() + TAIL_CHARS], maxsplit=1)[0]
    if ASIDE.search(told) or RETOLD.search(told):
        return 0.0
    n, unit = [g for g in m.groups() if g is not None]
    return float(n.replace(",", "")) * (1e9 if unit[0] in "bB" else 1e6)


def raided(text):
    """{exchange: fresh} of the exchanges a line calls robbed, False where the words up to the blow retell the story, give
    advice or tell of leaked data."""
    if not _ANY_PLACE.search(text):
        return {}
    found = {place: pattern.search(text) for place, pattern in RAIDED.items()}
    return {place: not (ASIDE.search(text[:m.end()]) or LEAKED.search(text[:m.end()])) for place, m in found.items() if m}


def korean(line):
    """A Korean exchange's notice: (coins, kind), kind closed, warned or delisted, or None. A closure it dated or gave
    a planned reason for is maintenance; a notice that lifts, extends or warns of a forgery is no incident."""
    ko = line["ko"]
    if K_LIFTED.search(ko):
        return None
    kind = ("delisted" if K_DELISTED.search(ko) else "warned" if K_WARNED.search(ko)
            else "closed" if K_CLOSED.search(ko) and not K_PLANNED.search(ko) else None)
    coins = [sym for sym in NAMES if re.search(r"\(%s\)" % sym, ko)] or named(re.sub(r"\([A-Z0-9]+\)", "", ko))
    return (coins, kind) if kind and coins else None


def judge(line):
    """[(coin or exchange, kind)] of one line: closed, warned, delisted, raid, shut, stopped and huge, the last under
    MARKET, told at once, and hack, which waits for the price. A line about no incident gives none; one that calls an
    exchange robbed is about nothing else, so an old robbery retold gives none either."""
    if line["src"] in KOREAN:
        found = korean(line)
        return [(sym, found[1]) for sym in found[0]] if found else []
    text = line["text"][:HEAD_CHARS]
    if STALE.search(text):
        return []
    raids = raided(text[:HUGE_CHARS])
    if raids:
        return [(place, "raid") for place, fresh in raids.items() if fresh]
    shut = SHUT.items() if _ANY_PLACE.search(text) else ()
    out = [(place, "shut") for place, pattern in shut if pattern.search(text)]
    coins = named(text)
    if len(coins) <= COINS_MAX:
        for sym in coins:
            if (sym, "shut") in out:
                continue
            if stopped(sym, text):
                out.append((sym, "stopped"))
            elif sym not in LOOT and beside(sym, text, INCIDENT) and not ASIDE.search(text):
                out.append((sym, "hack"))
    if struck(text) >= HUGE_USD:
        out.append((MARKET, "huge"))
    return out


# --- the price ----------------------------------------------------------------------------------------------------
def sigma(coin, btc):
    """The size of a coin's hourly move against BTC: the root mean square of its last SIGMA_H hourly moves, from two
    aligned lists of hourly closes; None on fewer."""
    ratio = [math.log(a / b) for a, b in zip(coin, btc)][-(SIGMA_H + 1):]
    moves = [b - a for a, b in zip(ratio, ratio[1:])]
    return math.sqrt(sum(m * m for m in moves) / len(moves)) if len(moves) == SIGMA_H else None


def shock(coin, btc, sg):
    """(fall, confirmed): the coin's fall against BTC from the highest minute close of the window to its last, a
    negative share, and whether it reaches SIGMAS hourly moves and FALL_MIN."""
    ratio = [math.log(a / b) for a, b in zip(coin, btc)]
    fall = ratio[-1] - max(ratio)
    return math.expm1(fall), sg is not None and fall <= -max(SIGMAS * sg, FALL_MIN)


def closes(symbol, interval, lo_ms, hi_ms):
    """One perpetual's closes by their opening stamps, the forming one its last price."""
    rows = json.loads(book._get(paper.FAPI_KLINES % (symbol, interval, lo_ms, hi_ms)))
    return {int(r[0]): float(r[4]) for r in rows}


def against(symbol, interval, lo_ms, hi_ms):
    """Two aligned lists of closes: the coin's and BTC's, or BTC's own and the dollar for BTC."""
    coin = closes(symbol, interval, lo_ms, hi_ms)
    btc = closes(BTC, interval, lo_ms, hi_ms) if symbol != BTC else dict.fromkeys(coin, 1.0)
    stamps = sorted(set(coin) & set(btc))
    return [coin[t] for t in stamps], [btc[t] for t in stamps]


def hourly(symbol, ms):
    """The size of the coin's hourly move before the hour that holds ms."""
    hour = ms - ms % HOUR_MS
    return sigma(*against(symbol, "1h", hour - (SIGMA_H + 1) * HOUR_MS, hour - 1))


def moved(symbol, line_ms, now_ms, sg=None):
    """(last price, fall, confirmed) of the window from the hour before the line's minute to now."""
    coin, btc = against(symbol, "1m", line_ms - line_ms % MINUTE_MS - HOUR_MS, now_ms)
    return (coin[-1],) + shock(coin, btc, sg)


# --- the alert ----------------------------------------------------------------------------------------------------
A_HEAD = "\U0001f6a8 **{coins} \u00b7 {what}** \u00b7 {hhmm} \u0422\u0431\u0438\u043b\u0438\u0441\u0438"
WHAT = {"closed": "{who} \u043f\u0440\u0438\u043e\u0441\u0442\u0430\u043d\u043e\u0432\u0438\u043b \u0432\u0432\u043e\u0434 \u0438\u043b\u0438 \u0432\u044b\u0432\u043e\u0434", "warned": "{who} \u043f\u0440\u0435\u0434\u0443\u043f\u0440\u0435\u0434\u0438\u043b \u043e \u0440\u0438\u0441\u043a\u0435 \u043c\u043e\u043d\u0435\u0442\u044b",
        "delisted": "{who} \u043f\u0440\u0435\u043a\u0440\u0430\u0449\u0430\u0435\u0442 \u0442\u043e\u0440\u0433\u0438", "stopped": "\u0441\u0435\u0442\u044c \u0438\u043b\u0438 \u0441\u0435\u0440\u0432\u0438\u0441 \u043e\u0441\u0442\u0430\u043d\u043e\u0432\u043b\u0435\u043d\u044b",
        "raid": "\u0441\u043e\u043e\u0431\u0449\u0430\u044e\u0442 \u043e \u0432\u0437\u043b\u043e\u043c\u0435 \u0431\u0438\u0440\u0436\u0438", "shut": "\u0431\u0438\u0440\u0436\u0430 \u0437\u0430\u043a\u0440\u044b\u043b\u0430 \u0432\u044b\u0432\u043e\u0434 \u0441\u0440\u0435\u0434\u0441\u0442\u0432",
        "hack": "\u0432\u0437\u043b\u043e\u043c \u0438\u043b\u0438 \u0441\u0431\u043e\u0439, \u0446\u0435\u043d\u0430 \u043f\u0430\u0434\u0430\u0435\u0442", "huge": "\u0432\u0437\u043b\u043e\u043c \u0431\u043e\u043b\u044c\u0448\u0435 $%d \u043c\u043b\u043d" % (HUGE_USD / 1e6)}
LABEL = {MARKET: "\u0420\u042b\u041d\u041e\u041a", "BNB": "BNB / BINANCE"}
A_LINE = "> {text}"
A_FROM = "{who} \u00b7 {url}"
A_PRICE = "{sym} `{px}` \u00b7 {fall}% {to} \u0437\u0430 \u0447\u0430\u0441"
A_TO_BTC, A_TO_USD = "\u043a BTC", "\u043a \u0434\u043e\u043b\u043b\u0430\u0440\u0443"
A_FOOT = "\u041d\u0435 \u0432\u0445\u043e\u0434: \u043f\u0440\u043e\u0432\u0435\u0440\u044c \u043e\u0442\u043a\u0440\u044b\u0442\u0443\u044e \u043f\u043e\u0437\u0438\u0446\u0438\u044e, \u043f\u043e\u0442\u043e\u043c \u00ab\u0410\u043d\u0430\u043b\u0438\u0437 \u0440\u044b\u043d\u043a\u0430\u00bb."
A_FOOT_PLACE = "\u041d\u0435 \u0432\u0445\u043e\u0434: \u043f\u0440\u043e\u0432\u0435\u0440\u044c \u0441\u0432\u043e\u0438 \u0441\u0440\u0435\u0434\u0441\u0442\u0432\u0430 \u043d\u0430 \u044d\u0442\u043e\u0439 \u0431\u0438\u0440\u0436\u0435 \u0438 \u043e\u0442\u043a\u0440\u044b\u0442\u0443\u044e \u043f\u043e\u0437\u0438\u0446\u0438\u044e."
N_SILENT = ("\u26a0\ufe0f \u0414\u043e\u0437\u043e\u0440 \u0438\u043d\u0446\u0438\u0434\u0435\u043d\u0442\u043e\u0432 \u0443\u0436\u0435 \u0447\u0430\u0441 \u0431\u0435\u0437 \u043b\u0435\u043d\u0442\u044b \u043d\u043e\u0432\u043e\u0441\u0442\u0435\u0439: \u043e \u0432\u0437\u043b\u043e\u043c\u0430\u0445 \u0438 \u043e\u0441\u0442\u0430\u043d\u043e\u0432\u043a\u0430\u0445 \u0441\u0435\u0442\u0435\u0439 \u043e\u043d \u0441\u0435\u0439\u0447\u0430\u0441 "
            "\u043d\u0435 \u043f\u0440\u0435\u0434\u0443\u043f\u0440\u0435\u0434\u0438\u0442.")
N_BACK = "\u2705 \u0414\u043e\u0437\u043e\u0440 \u0438\u043d\u0446\u0438\u0434\u0435\u043d\u0442\u043e\u0432 \u0441\u043d\u043e\u0432\u0430 \u0432\u0438\u0434\u0438\u0442 \u043b\u0435\u043d\u0442\u0443 \u043d\u043e\u0432\u043e\u0441\u0442\u0435\u0439."


def alert_text(line, kind, coins, views):
    """One alert: views holds each coin's (symbol, price, fall, the book's view), a price None where it was unread."""
    text = line["text"] if len(line["text"]) <= HEAD_CHARS else line["text"][:HEAD_CHARS].rstrip() + "\u2026"
    who = re.sub(r"\s*\(@\w+\)$", "", line["who"])
    out = [A_HEAD.format(coins=", ".join(LABEL.get(sym, sym) for sym in coins), what=WHAT[kind].format(who=who),
                         hhmm=datetime.fromtimestamp(line["ms"] / 1000, tz=announce.TBILISI).strftime("%H:%M")),
           A_LINE.format(text=text), A_FROM.format(who=who, url=line["url"] or "\u2014")]
    for n, (sym, price, fall, view) in enumerate(views):
        if price is not None and sym not in [v[0] for v in views[:n]]:      # BTC once, however many exchanges are named
            out.append(A_PRICE.format(sym=sym, px=score.px(price), fall=score.signed(fall * 100, 1),
                                      to=A_TO_USD if sym == "BTC" else A_TO_BTC))
        if view is not None:
            out.append(radar.heat_text(view))
    return "\n".join(out + [A_FOOT_PLACE if kind in ("raid", "shut") else A_FOOT])


# --- the watch ----------------------------------------------------------------------------------------------------
class Watch:
    """The lines judged, the ones waiting for the price, and the record both are kept in."""

    def __init__(self, state_dir, outbox=None):
        self.path, self.outbox = os.path.join(state_dir, RECORD), outbox
        self.symbols = {row["name"]: row["s"] for row in common.read_tokens()}
        self.waiting, self.ids = [], collections.deque(maxlen=5000)
        try:
            with open(self.path, encoding="utf-8") as fh:
                doc = json.load(fh)
            self.rows, self.seen_ms = list(doc["rows"]), doc["seen_ms"] and int(doc["seen_ms"])
        except FileNotFoundError:
            self.rows, self.seen_ms = [], None
        except (OSError, ValueError, KeyError, TypeError):
            common.log("alarm: record unreadable, a new one starts")
            self.rows, self.seen_ms = [], None

    def save(self, now_ms):
        self.rows = [r for r in self.rows if r["ms"] > now_ms - KEEP_D * DAY_MS]
        common.atomic_write(self.path, {"v": 1, "k": "alarm", "seen_ms": self.seen_ms, "rows": self.rows}, mode=0o640)

    def quiet(self, sym, kind, now_ms):
        """True where this coin and kind were told in the last QUIET_H hours, a robbed exchange in the last RAID_H; the
        fall of its coin is the same story."""
        since = now_ms - (RAID_H if kind == "raid" else QUIET_H) * HOUR_MS
        same = ("hack", "raid") if kind == "hack" else (kind,)
        return any(r["sym"] == sym and r["kind"] in same and r["told"] and r["told"] > since for r in self.rows)

    def note(self, line, sym, kind, why, told=None, fall=None):
        """What became of a line for one coin and kind, once: a restart that reads the same line again adds nothing."""
        if any((r["id"], r["sym"], r["kind"]) == (line["id"], sym, kind) for r in self.rows):
            return
        self.rows.append({"id": line["id"], "ms": line["ms"], "sym": sym, "kind": kind, "why": why, "told": told,
                          "fall": None if fall is None else round(fall, 4), "who": line["who"][:60],
                          "text": line["text"][:200], "url": line["url"]})
        common.log("alarm: %s %s %s, line %s" % (sym, kind, why, radar.iso(line["ms"])))

    def tell(self, line, kind, coins, now_ms):
        views = []
        for sym in coins:
            symbol, price, fall = self.symbols.get(sym, BTC), None, None        # the market's and an exchange's is BTC's
            try:
                price, fall, _ = moved(symbol, line["ms"], now_ms)
            except Exception as exc:
                common.log("alarm: %s price unread (%s)" % (sym, exc.__class__.__name__))
            views.append((sym, price, fall, radar.heat(symbol, now_ms)) if sym in self.symbols else ("BTC", price, fall, None))
        common.write_outbox("alert", alert_text(line, kind, coins, views), self.outbox)
        for sym, (_, _, fall, _) in zip(coins, views):
            self.note(line, sym, kind, "told", now_ms, fall)

    def take(self, item, now_ms):
        """One item of the stream: judged once, told, set waiting or recorded."""
        line = line_of(item)
        if line is None or line["id"] in self.ids:
            return
        self.ids.append(line["id"])
        if line["src"] != CHANNEL_SRC:                  # the channel says nothing of what a gap of the stream held
            self.seen_ms = max(self.seen_ms or 0, min(line["ms"], now_ms))
        found = collections.OrderedDict()
        for sym, kind in judge(line):
            if self.quiet(sym, kind, now_ms):
                self.note(line, sym, kind, "told before")
            elif now_ms - line["ms"] > (WAIT_MIN if kind == "hack" else LATE_MIN) * MINUTE_MS:
                self.note(line, sym, kind, "late")
            else:
                found.setdefault(kind, []).append(sym)
        for kind, coins in found.items():
            if kind == "hack":
                self.waiting.extend({"line": line, "sym": sym, "sg": None} for sym in coins)
            else:
                self.tell(line, kind, coins, now_ms)
        self.save(now_ms)

    def check(self, now_ms):
        """Every waiting line against the price: told, dropped where its coin was told, or recorded once its time ends."""
        left = []
        for w in self.waiting:
            line, sym = w["line"], w["sym"]
            symbol = self.symbols[sym]
            if self.quiet(sym, "hack", now_ms):
                self.note(line, sym, "hack", "told before")
                continue
            try:
                if w["sg"] is None:
                    w["sg"] = hourly(symbol, line["ms"])
                _, fall, confirmed = moved(symbol, line["ms"], now_ms, w["sg"])
            except Exception as exc:
                common.log("alarm: %s price unread (%s)" % (sym, exc.__class__.__name__))
                fall, confirmed = None, False
            if confirmed:
                self.tell(line, "hack", [sym], now_ms)
            elif now_ms - line["ms"] > WAIT_MIN * MINUTE_MS:
                self.note(line, sym, "hack", "price unread" if fall is None else "no fall", None, fall)
            else:
                left.append(w)
        if len(left) != len(self.waiting):
            self.waiting = left
            self.save(now_ms)


# --- the stream ---------------------------------------------------------------------------------------------------
def history(tmp):
    """The stream's last lines, oldest first, one read by curl; [] where it is refused or unreadable."""
    path = os.path.join(tmp, "history")
    status, _, _ = radar.fetch(HISTORY, radar.CHANNEL_S, path)
    try:
        with open(path, encoding="utf-8") as fh:
            items = json.load(fh) if status == 200 else []
        os.unlink(path)
    except (OSError, ValueError):
        items = []
    if not items:
        common.log("alarm: history unread, HTTP %d" % status)
    return sorted((i for i in items if isinstance(i, dict) and isinstance(i.get("time"), (int, float))),
                  key=lambda i: i["time"])


_POST = re.compile(r'data-post="investigations/(\d+)"(.*?)(?=data-post="|\Z)', re.S)


def posts(page):
    """The channel's posts on its public page, oldest first, as items of the stream; one without words is none."""
    out = []
    for number, body in _POST.findall(page):
        stamp = re.findall(r'<time datetime="([^"]+)"', body)
        words = re.search(r'tgme_widget_message_text[^>]*>(.*?)</div>', body, re.S)
        if stamp and words:
            title = "ZACHXBT: " + re.sub(r"<[^>]+>", " ", words[1])
            out.append({"title": title, "source": CHANNEL_SRC, "url": "https://t.me/investigations/" + number,
                        "time": int(datetime.fromisoformat(stamp[-1]).timestamp() * 1000), "_id": "tg" + number})
    return out


class Channel(threading.Thread):
    """ZachXBT's channel on a thread of its own, so that a slow page never holds the stream: each post once, in turn."""

    def __init__(self, items):
        super().__init__(name="alarm-channel", daemon=True)
        self.items, self.last, self.state = items, 0, None

    def read(self, tmp):
        path = os.path.join(tmp, "channel")
        status, _, _ = radar.fetch(CHANNEL + ("?after=%d" % self.last if self.last else ""), radar.CHANNEL_S, path)
        if status == 200:
            with open(path, encoding="utf-8", errors="replace") as fh:
                for item in posts(fh.read()):
                    if int(item["_id"][2:]) > self.last:
                        self.last = int(item["_id"][2:])
                        self.items.put(item)
        state = "HTTP %d%s" % (status, "" if self.last else ", no post")
        if state != self.state:
            common.log("alarm: channel " + state)
            self.state = state

    def run(self):
        with tempfile.TemporaryDirectory(prefix="alarm-") as tmp:
            while True:
                try:
                    self.read(tmp)
                except Exception as exc:                # a page that changed its shape is asked again, never fatal
                    common.log("alarm: channel unread (%s)" % exc.__class__.__name__)
                time.sleep(CHANNEL_S)


class Stream:
    """One connection of the stream after another: pull() gives the next item, or None within a second."""

    def __init__(self, ws_module):
        self.lib, self.ws, self.delay = ws_module, None, FIRST_S
        self.last_frame = self.last_ping = self.alive = self.again = time.monotonic()
        self.opened = 0

    def close(self, why):
        common.log("alarm: stream closed (%s)" % why)
        try:
            self.ws.close()
        except Exception:
            pass
        self.ws, self.again = None, time.monotonic() + self.delay

    def open(self):
        """True once connected; after a failure the next try waits, the delay doubling to MAX_S."""
        if time.monotonic() < self.again:
            time.sleep(1.0)
            return False
        try:
            self.ws = self.lib.create_connection(STREAM, timeout=common.HTTP_TIMEOUT_S)
            self.ws.settimeout(1.0)
        except Exception as exc:
            common.log("alarm: connect failed (%s), again in %d s" % (exc.__class__.__name__, self.delay))
            self.ws, self.again, self.delay = None, time.monotonic() + self.delay, min(MAX_S, self.delay * 2)
            return False
        self.opened += 1
        self.last_frame = self.last_ping = time.monotonic()
        common.log("alarm: stream open")
        return True

    def pull(self):
        now = time.monotonic()
        if now - self.last_frame >= LIVE_S:
            return self.close("silent %d s" % (now - self.last_frame))
        try:
            if now - self.last_ping >= PING_S:
                self.ws.ping()
                self.last_ping = now
            opcode, frame = self.ws.recv_data_frame(True)
        except self.lib.WebSocketTimeoutException:
            return None
        except Exception as exc:
            return self.close(exc.__class__.__name__)
        self.last_frame = self.alive = time.monotonic()
        self.delay = FIRST_S
        if opcode == self.lib.ABNF.OPCODE_CLOSE:
            return self.close("by the host")
        if opcode != self.lib.ABNF.OPCODE_TEXT:
            return None
        try:
            return json.loads(frame.data.decode("utf-8", "replace") if isinstance(frame.data, bytes) else frame.data)
        except ValueError:
            return None


def serve(watch, stream, items, stop=lambda: False):
    """The service: every item judged as it comes, each reconnect's gap filled, the waiting lines priced. The gap reaches
    WAIT_MIN minutes behind the last line seen, so a restart puts the lines that waited for the price back to wait."""
    checked, silent = 0.0, False

    def feed(item):
        try:
            watch.take(item, int(time.time() * 1000))
        except Exception as exc:                        # one unreadable item never costs the next one
            common.log("alarm: item unread (%s)" % exc.__class__.__name__)

    while not stop():
        if stream.ws is None and stream.open():
            since = (watch.seen_ms or int(time.time() * 1000)) - WAIT_MIN * MINUTE_MS
            with tempfile.TemporaryDirectory(prefix="alarm-") as tmp:
                gap = [i for i in history(tmp) if i["time"] > since]
            for item in gap:
                feed(item)
        if stream.ws is not None:
            item = stream.pull()
            if item is not None:
                feed(item)
        while not items.empty():
            feed(items.get())
        if watch.waiting and time.monotonic() - checked >= CHECK_S:
            watch.check(int(time.time() * 1000))
            checked = time.monotonic()
        if silent != (time.monotonic() - stream.alive >= SILENT_S):
            silent = not silent
            common.write_outbox("notice", N_SILENT if silent else N_BACK, watch.outbox)


def probe(stream, seconds):
    """The stream for some seconds, one read of its history, of the channel and of the price: counts printed, nothing
    written; 4 where the stream, its history or the price did not answer."""
    end, lines, judged = time.monotonic() + seconds, 0, 0
    while time.monotonic() < end and (stream.ws is not None or stream.open()):
        line = line_of(stream.pull())
        if line is not None:
            lines, judged = lines + 1, judged + len(judge(line))
    channel = Channel(queue.SimpleQueue())
    with tempfile.TemporaryDirectory(prefix="alarm-") as tmp:
        past = [line for line in map(line_of, history(tmp)) if line is not None]
        channel.read(tmp)
    now = int(time.time() * 1000)
    try:
        price = "%s %.2f%%" % (score.px(moved("TAOUSDT", now, now)[0]), 100 * hourly("TAOUSDT", now))
    except Exception as exc:
        price = "unread (%s)" % exc.__class__.__name__
    common.log("alarm-probe: open=%d lines=%d judged=%d history=%d newest=%s judged=%d channel: %s, post %d; TAO price and "
               "hourly move %s" % (stream.opened, lines, judged, len(past), radar.iso(past[-1]["ms"]) if past else "-",
                                   sum(len(judge(line)) for line in past), channel.state, channel.last, price))
    return 0 if stream.opened and past and not price.startswith("unread") else 4


def main(argv=None):
    parser = argparse.ArgumentParser(description="The incident watch: a hack or a stopped network, told at once")
    parser.add_argument("--state-dir", default=common.STATE_DIR)
    parser.add_argument("--outbox", default=None)
    parser.add_argument("--probe", type=float, metavar="SECONDS")
    args = parser.parse_args(argv)
    import websocket  # python3-websocket
    if args.probe:
        return probe(Stream(websocket), args.probe)
    items = queue.SimpleQueue()
    Channel(items).start()
    serve(Watch(args.state_dir, args.outbox), Stream(websocket), items)
    return 0


if __name__ == "__main__":
    sys.exit(main())
