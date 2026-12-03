# TZ-92 — the whale feed's layout: no line wraps, the price's colour mark, the panel's last ten actions

**Contract:** v35 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-92-whale-display.md`
**Report:** `CryptoReports/TZ-92-whale-display-report.md`
**Class:** branch TZ (contract §8) — it authorises two repository files besides its report.
**Branch:** `claude/tz-92-whale-display`
**Host:** any checkout with Python 3.11 or later — no step reads a host machine; the deployer installs the merge.
**Model:** Sonnet 5.5 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs
the checks and judges nothing.
**Base:** `main` at `d3e747e`.
**Rests on:** map §10 row «Hyperliquid's large accounts — copied by their twelve-month record; the owner's assistant's
proposal of 16.10.2026» — the owner's decision of 02.12.2026 that built the feed and his rule of 06.11.2026 that binds
every change to the test; contract §8, §7 item 6 and §7b items 2 and 15; inv. 55.
**Previous TZ:** TZ-91, merged at `4e97b77`.
**Trigger:** `EXECUTE TZ-92`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-03-b.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-03-b.**` |
| direction engine | `### 3.12 Direction engine — veto cascade` |
| catalyst registry | `### 3.15 Catalyst registry` |
| exhaustion measure | `### 3.16 List exhaustion — the day-range measure` |
| analytical engine | `## 11. Analytical engine` |
| squeeze block | `### 3.17 «РИСК ВЫНОСА» — the day's own risk` |
| newest invariant | `74. **A chat is handed off only under a marker` |

| File | Lines | MD5 |
|---|---:|---|
| `index.html` | 3799 | `4e71da9badca3ccae85b656fdc3773e8` |
| `main.py` | 518 | `0e3ead8c300d2ee6783303c4bf2fb6b5` |
| `catalysts.json` | 17 | `f9b2dd4a3594134b2b7b603de19075c3` |
| `bench/exhaustion-calibration.txt` | 175 | `3b8730b254467c9df4c0a845a0f3cfb3` |

Files this TZ's gate adds:

| Added file | Lines | MD5 | Required |
|---|---:|---|---|
| `vps/whales.py` | 1401 | `be653ac54d8bc09fd729cbb8dd4dac93` | equal — §6's patch is written against these bytes |
| `vps/selftest.py` | 6757 | `154fa317d70f47dbdf323b8c26c07ce5` | equal — the same |

The map itself: 2781 lines, MD5 `464c2616c95e3ad23f7285c2f411ad52` — reported, not enforced.

---

## 1. Goal and scope

**The owner's orders of 03.12.2026,** given on screenshots of the copy bot and of his own guard bot: lines that wrap
and leave a number alone on the next line; a quote under each action he cannot read — fills, execution time, fee, coin
quantities; the price after the arrow coloured by the whale's result — a short's red above its entry and green below,
a long's the reverse; the actions fold the ten newest, newest first. On the layout's mockup he accepted the content and
ordered one thing more: the square set before that price sits beside the result's square and clutters the line — the
mark must be a symbol used nowhere else in the feed, in colour, by what his Telegram Premium allows.

**Value gate.** The change betters no decision of the «Анализ рынка» answer and costs no model token — the feed is
code. It betters the owner's reading of the copy-trading feed, and it proceeds on his explicit orders of 03.12.2026,
recorded as his decisions. **His rule of 06.11.2026 is kept by construction:** `vps/whales.py` renders and stores
display lines only; `vps/paper.py`, every rule, constant and booked number of the test are untouched.

- **`vps/whales.py`, the layout.** A line breaks only after a list's dot or an arrow — a no-break space before them, a
  plain space after (`SEP`, `ARROW`) — and every number is glued to its label and unit, so a line that still meets a
  narrower screen moves whole units. **Actions:** no quote; the size in USDT with the leverage; take and stop each on
  its own line with its distance from the entry; the liquidation when isolated or nearer than `LIQ_SHOWN`, with its
  distance; the trim reads «Закрыл» for either side — «Продал» would mis-state a short's buy-back — then entry → exit
  with the move, the fixed result and «Остаток в сделке» in USDT. **Panel:** each of the five largest positions a card
  — side, coin, share and 🧪; entry → price; size and leverage; result, liquidation and its distance; take and stop;
  folded rows one line each, take, stop and liquidation on a `↳` line; «Вне Binance Futures» only when such a coin
  exists; actions `LOG_ROWS` = 10 newest, a head line and a `↳` line each, stored as head + newline + line — an entry
  written before the merge, one line, is shown as written for its remaining hours.
- **`vps/whales.py`, the price's mark.** Telegram gives a bot no text colour; since Bot API 9.4 of 09.02.2026 a bot
  may put custom emoji in the messages it sends to a private chat when its owner has Telegram Premium. The price after
  the arrow carries one of four custom emoji the bot draws itself (`mark_png`): a triangle with rounded corners, up
  where the price stands above the entry and down below it, green where that gains the whale and red where it loses
  him — a short above its entry red ▲, below green ▼; a long green ▲, red ▼. The feed reads them at its first tick
  (`ensure_marks`): the ids kept in `whales.json`, else `getStickerSet` of `whalemarks_by_<bot username>`, and only
  when Telegram answers 400 — the set absent — it creates the set once with `createNewStickerSet`, owned by the owner,
  the four PNGs sent as multipart (`upload`), then reads it back. Without the ids every mark is the emoji it stands for,
  📈 or 📉 — never a square; a text Telegram refuses with them goes again with those emoji, still HTML, and the marks
  stay off until the service restarts. The token stays inside the request: an error prints its class, redacted.
- **`vps/selftest.py`, section AL:** the registered texts the layout changes, and eleven checks — the width budget (§2
  G3) and the glue over every alert and panel the section renders, no quote in an alert, the card's and the 0G trim's
  exact texts with the marks, the ten actions with a pre-merge entry, the four PNGs, the mark on both sides and without
  a set, the set created only when absent, ids kept or read and never created twice, and a refusal's resend.

### Files to Create
None.

### Files to Modify
`vps/whales.py`, `vps/selftest.py`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
Nothing. No unit, timer or service is started, stopped, enabled or installed (item 15): the deployer installs the
merge, `crypto-whales.service` restarts on it, and the service creates its set of marks itself at its first tick.

### Not touched
The methodology, the map, the contract, the kit, every unit and the manifest, `analyst/**`, `vps/paper.py`,
`vps/bot.py` and every other file of `vps/`, `index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline: `selftest: sections 38 checks 1193 failed 0 empty 0`, `section AL: checks 44 failed 0` | the Architect's runs of `d3e747e` under Python 3.11, 3.12 and 3.13 |
| G2 | After it: `selftest: sections 38 checks 1204 failed 0 empty 0` — `section AL: checks 55 failed 0` — and every other section's line equal to G1's log | the Architect's runs of the patched tree under 3.11, 3.12 and 3.13; 19 of 19 mutations of the patch turned it red (§8) |
| G3 | A message line is at most **36** wide, **40** inside a fold, an emoji, a keycap or a custom emoji counting two | the owner's screenshots of 03.12.2026: in his message bubble a line of 38 fit and one of 41 wrapped («🟢 XMR LONG ×7 · –2,6% ↘ · ликв. 10,6%» against «🔴 HYPE SHORT ×7 · +14,4% ↘ · ликв. 32,2%»); in a fold one of 44 fit and an uppercase-heavy one of 42 wrapped («🟢 LONG NEAR · 9.5 % · 🟩 +3.2 % · тейк 3.77» against «19:23 🆕 SHORT ETH по 1602.5 · 150 235 USDT»). The budget sits two under the narrowest of each |
| G4 | A mark is a static emoji Telegram takes: a **100 × 100** PNG, RGBA, green `52 199 89` for the whale's gain and red `255 59 48` for his loss | core.telegram.org/stickers: «For emoji, images must be exactly 100x100 pixels in size», PNG or WEBP; the colours are iOS's system green and red, read on light and dark bubbles |
| G5 | Registers nothing else; **the reading:** the owner's first panel after the deployer installs the merge — coloured triangles on each card's price; 📈 or 📉 there means the marks are off, and the service journal's `whales: marks …` line names why | a reading by the owner, never by this session |

**Every derived figure was read on the Architect's own runs, never assumed:** G2's eleven new checks are section AL's
delta, and each registered text is the output the patched code printed on its fixture.

---

## 3. Run order

1. **`kit open TZ-92`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **`kit stage TZ-92`**, then V1–V3 (§4), then a commit with §7's message.
4. Push: `git push -u origin claude/tz-92-whale-display`.
5. A pull request titled `TZ-92: vps — the whale feed's layout: no line wraps, the price's colour mark, the panel's
   last ten actions`, its body naming this TZ — or contract §8's fallback.
6. `kit usage TZ-92`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-92`; the report to
   `main` by `git push origin HEAD:main`; `kit clean TZ-92`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-92` — PASS, the two files of §6's second table at their lines and SHA-256.
- **V2.** `kit log pycompile -- python3 -W error -m py_compile vps/whales.py vps/selftest.py` — exit 0.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then `kit log sections --sh -- "diff <(grep
  '^section ' /tmp/kit/selftest-base.log | grep -v '^section AL:') <(grep '^section ' /tmp/kit/selftest.log | grep
  -v '^section AL:')"` — exit 0, no line.
- **V4.** `git status --porcelain --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).

---

## 5. Parameters

`SEP` — no-break space, `·`, space · `DOT` — `·` between two no-break spaces · `ARROW` — no-break space, `→`, space ·
`SUB` — `↳` and a no-break space · `LOG_ROWS = 10` · `TOP_ROWS = 5`, `REST_ROWS = 40`, `LIQ_SHOWN = 0.5`,
`LOG_KEEP_MS` one day — unchanged · `T_ISOLATED` «изол.» · the mark — gain when `side × (price / entry − 1) ≥ 0`, up
when gain equals a long · `MARK_KEYS` — `up-gain`, `up-loss`, `down-gain`, `down-loss`, the set's order · `MARK_RGB`
— G4 · `MARK_ALT` — 📈 up, 📉 down, each mark's own emoji and its sticker's `emoji_list` · the triangle — from 0.25 to
0.75 of the height, half-width 0.29, centred at 0.54 of the width, corners rounded at 0.05, each pixel the share of its
4 × 4 samples inside · `MARKS_NAME` «whalemarks», the set `whalemarks_by_<bot username>`, `MARKS_TITLE` «Whale price
marks», `sticker_type` `custom_emoji`, `format` `static` · `MARKS_RETRY_S = 3600` · the card — «<side> <coin> · <share>
· 🧪» / «Вход <entry> → <mark> <price>» / «Позиция = <USDT> · ×<lev>» / «<square> <move> · ликв. <price> ·
<distance>» / «Тейк <price> · стоп <price>», each part only when it exists · the actions' head — «Действия за 24 ч:
<n> · последние 10», the tail only past ten · the width budget — G3, `al_width` · the glue — `al_glued`.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-92-whale-display.patch` | 89553 | `7227034888c940c5b7f167b00a2ae6cd090e56627989ae00e19abab3a409677f` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/whales.py` | 1576 | `804cbc3ba3e2d397affc5c189e327dd791deb0ea39ce741b6aeb2ffa794af61a` |
| `vps/selftest.py` | 7026 | `90cfb64d1323cd8c448f0cb6be975695af6f109eba36ec9bb01be4e373a7fa1a` |

---

## 7. Commit Message

```
TZ-92: vps — the whale feed's layout: no line wraps, the price's colour mark, the panel's last ten actions
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- The selftest of `d3e747e` and of the patched tree under Python 3.11, 3.12 and 3.13: G1 and G2 on every one; both
  files compile under `-W error` on all three.
- Nineteen mutations, each turning G2 red: the list's dot back to a plain space; a line wider than G3; twelve actions;
  the actions oldest first; a quote back in an alert; the trim reading «Продал»; the leverage back on the price line;
  the held time or the actions' time unglued; a pre-merge entry given a `↳` line; the mark's direction inverted; its
  colours swapped; the square back before the price; a PNG of 99 pixels; an upright triangle for down; the set created
  on any failed read, or never; a refusal sent straight as plain text; the set's ids not kept.
- `upload` posted to a local server and its body parsed by Python's standard multipart parser: the five fields and
  the four PNGs intact; the PNGs decoded by an independent reader and looked at beside text, light and dark.
- `kit stage TZ-92` on a fresh clone of `d3e747e` with this file and its patch committed, then V2 and V3 there;
  `kit caps` on this file.
