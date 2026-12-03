# TZ-93 — the whale panels as cards: whale 1 in the guard bot's style, whale 2 in the feed's own

**Contract:** v35 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-93-whale-cards.md`
**Report:** `CryptoReports/TZ-93-whale-cards-report.md`
**Class:** branch TZ (contract §8) — it authorises two repository files besides its report.
**Branch:** `claude/tz-93-whale-cards`
**Host:** any checkout with Python 3.11 or later — no step reads a host machine; the deployer installs the merge.
**Model:** Sonnet 5.5 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs
the checks and judges nothing.
**Base:** `main` at `32e5174`.
**Rests on:** map §10 row «Hyperliquid's large accounts — copied by their twelve-month record; the owner's assistant's
proposal of 16.10.2026» — the owner's decision of 02.12.2026 that built the feed and his rule of 06.11.2026 that binds
every change to the test; TZ-92, merged at `32e5174`; contract §8 and §7b items 2 and 15; inv. 55.
**Previous TZ:** TZ-92, merged at `32e5174`.
**Trigger:** `EXECUTE TZ-93`, with nothing under it: no credential arrives and the Boss is asked for nothing.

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
| `vps/whales.py` | 1576 | `ae213abe0b1e11135bbd04d7d1418eda` | equal — §6's patch is written against these bytes |
| `vps/selftest.py` | 7026 | `50083fb37130a0a58a136e8bc21a9852` | equal — the same |

The map itself: 2781 lines, MD5 `464c2616c95e3ad23f7285c2f411ad52` — reported, not enforced.

---

## 1. Goal and scope

**The owner's order of 04.12.2026,** given on screenshots of the live panel after TZ-92 and of his own guard bot
(«Сторож»): the liquidation and its distance in every position's card — «ликв. 1500.45 / 37%» —, shown today only
when isolated or within half the price; every position in the full card, none folded into a one-line row; the last
actions readable, not a solid run of text; and each position a card with its own block inside, as the guard bot draws
them, the last actions a separate block after the cards. **He orders two designs to compare live:** whale 1's panel in
the guard bot's style, whale 2's in the feed's own design with every fix, and he picks one after seeing both.

**Value gate.** The change betters no decision of the «Анализ рынка» answer and costs no model token — the feed is
code. It betters the owner's reading of the copy-trading feed, and it proceeds on his explicit order of 04.12.2026,
recorded as his decision. **His rule of 06.11.2026 is kept by construction:** `vps/whales.py` renders display texts
only; `vps/paper.py`, every rule, constant and booked number of the test are untouched.

- **`vps/whales.py`, the panel.** `panel()` returns a list of messages: the account's summary and a card per position
  on Binance — as many cards to a message as Telegram's 4 096 characters hold (`TEXT_SAFE`), a further message titled
  «продолжение» —, then the last actions as a message of their own. **One message per position is not sent:** at
  Telegram's one message a second to a chat, a whale of fifteen positions would take fifteen seconds, every whale alert
  waiting behind it. `PANEL_STYLE = {1: "island"}` gives whale 1 the guard bot's style and every other whale the
  feed's own; the owner's pick is that one constant.
  - **The guard bot's style** (`card_island`): a title «🔴 SUI · SHORT ×10»; a line in colour — the result's square,
    the move, the share of the account, 🧪 —; a table in a preformatted block: entry, price, liquidation and its
    distance, position, PnL, ROE (PnL over the margin), take, stop, time in the trade. The summary is such a table; the
    last actions one table, time and head, price and money under them, yesterday's after «вчера».
  - **The feed's own style** (`card_quote`): the title; entry → price with TZ-92's colour mark and both prices to copy;
    a quote with the result, the liquidation and its distance, the position and its leverage, take and stop, the time
    in the trade. The last actions a head in bold and a `↳` line each, an empty line between, yesterday's after
    «вчера». **The Bot API lets neither a preformatted block nor a quote contain code or a custom emoji**, so the copyable
    prices and the mark stand above the quote, and the guard style's colour on the line above its table.
  - **Every card names the liquidation;** «не грозит» where Hyperliquid names no price at which the position would be
    liquidated. **The time in the trade** comes from the open time the paper test's view holds for its episode, else
    from the feed's own record of an open it saw; unknown, the row is left out. An entry written before TZ-92 — one line
    — is cut before its «по» like every other.
- **`vps/whales.py`, the alerts:** a new position's, an add's and a flip's message names the liquidation whenever the
  position is read — far as near —, «Ликвидация: не грозит» where none is named; «В позиции» reads «В сделке».
- **`vps/selftest.py`, section AL:** the registered texts the panels change, and four checks more — each style's card
  as registered text, the styles per whale with every position carded once, both styles' last actions, and the
  liquidation in every alert; the width check gains the table's budget (§2 G3); sixty positions are carded in both
  styles across their messages; both buttons of the feed's flow are pressed.

### Files to Create
None.

### Files to Modify
`vps/whales.py`, `vps/selftest.py`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
Nothing. No unit, timer or service is started, stopped, enabled or installed (item 15): the deployer installs the
merge and `crypto-whales.service` restarts on it.

### Not touched
The methodology, the map, the contract, the kit, every unit and the manifest, `analyst/**`, `vps/paper.py`,
`vps/bot.py` and every other file of `vps/`, `index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline: `selftest: sections 38 checks 1204 failed 0 empty 0`, `section AL: checks 55 failed 0` | TZ-92's report, its V3; the Architect's runs of `32e5174` under Python 3.11, 3.12 and 3.13 |
| G2 | After it: `selftest: sections 38 checks 1208 failed 0 empty 0` — `section AL: checks 59 failed 0` — and every other section's line equal to G1's log | the Architect's runs of the patched tree under 3.11, 3.12 and 3.13; 18 of 18 mutations of the patch turned it red (§8) |
| G3 | A message line is at most **36** wide, **40** inside a quote, **32** inside a table, an emoji, a keycap or a custom emoji counting two | TZ-92's G3 for the first two; the table's from the owner's screenshot of the guard bot of 04.12.2026: a table line of 18 monospace characters spans 485 of the bubble's ~1 060 text pixels — about 39 columns —, the budget seven under |
| G4 | Registers nothing else; **the reading:** the owner's press of 🐋1 and of 🐋2 after the deployer installs the merge — up to ten minutes after it —, and his pick | a reading by the owner, never by this session |

**Every derived figure was read on the Architect's own runs, never assumed:** G2's four new checks are section AL's
delta, and each registered text is the output the patched code printed on its fixture.

---

## 3. Run order

1. **`kit open TZ-93`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **`kit stage TZ-93`**, then V1–V3 (§4), then a commit with §7's message.
4. Push: `git push -u origin claude/tz-93-whale-cards`.
5. A pull request titled `TZ-93: vps — the whale panels as cards: whale 1 in the guard bot's style, whale 2 in the
   feed's own`, its body naming this TZ — or contract §8's fallback.
6. `kit usage TZ-93`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-93`; the report to
   `main` by `git push origin HEAD:main`; `kit clean TZ-93`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-93` — PASS, the two files of §6's second table at their lines and SHA-256.
- **V2.** `kit log pycompile -- python3 -W error -m py_compile vps/whales.py vps/selftest.py` — exit 0.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then `kit log sections --sh -- "diff <(grep
  '^section ' /tmp/kit/selftest-base.log | grep -v '^section AL:') <(grep '^section ' /tmp/kit/selftest.log | grep
  -v '^section AL:')"` — exit 0, no line.
- **V4.** `git status --porcelain --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).

---

## 5. Parameters

`PANEL_STYLE = {1: "island"}` — the guard bot's style for whale 1, the feed's own for every other · `ISLAND_PAD = 11`
— the table's label column, «Ликвидация» and a space · the guard card's rows — «Вход», «Цена», «Ликвидация» (price ·
distance, or «не грозит»), «Позиция», «PnL», «ROE» (when the margin is above zero), «Тейк», «Стоп», «В сделке», each
of the last three only when it exists · the guard summary's rows — «Счёт», «Плечо», «Позиции» (n · LONG · SHORT),
«Результат», «В тесте» · the feed card — «<side> <coin> · <share> · 🧪» / «Вход <entry> → <mark> <price>» / quote:
«<square> <move> · ликв. <price> · <distance>» (or «ликв. не грозит») / «Позиция = <USDT> · ×<lev>» / «Тейк <price> ·
стоп <price>» / «В сделке <time>» · the last actions — «🕒 Действия за 24 ч · <k> из <n>», or «· <n>» up to
`LOG_ROWS` (10), «🕒 Действий за 24 ч нет» when none; the table's line under a head six spaces in, its «по» cut ·
`TEXT_SAFE = 4000` — unchanged · the keyboard on a panel's last message · G3's budgets in `al_width` and `al_lines`.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-93-whale-cards.patch` | 50188 | `63308faf067cad9765f2ae3db31ff970c82fb6d0e2a7ffc0f6c121c8c7f8c492` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/whales.py` | 1656 | `74bd6eee9215f10bb7cfc6c834e8fd76a1bbbd83c58e1ea6f37374244c597dc7` |
| `vps/selftest.py` | 7105 | `534822a290d48fb89c7f24ed0749d45812952dfb1596c7e2b3cf35f040f19cb0` |

---

## 7. Commit Message

```
TZ-93: vps — the whale panels as cards: whale 1 in the guard bot's style, whale 2 in the feed's own
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- The selftest of `32e5174` and of the patched tree under Python 3.11, 3.12 and 3.13: G1 and G2 on every one; both
  files compile under `-W error` on all three.
- Eighteen mutations, each turning G2 red: whale 1 in the feed's style; no liquidation line where none is named; a code
  span in the card's quote; the guard card without ROE, or either card without the time in the trade; the table
  keeping «по»; no empty line between actions; a pre-TZ-92 entry left whole; no mark for yesterday; one message
  whatever its length; no continuation title; the coins off Binance not named; the keyboard on every message; and
  TZ-92's list dot, trim word and the marks' direction and colours.
- Both styles rendered on the owner's figures of 03–04.12.2026 — fifteen positions of whale 1, a coin under a cent at
  ×3 isolated, fourteen actions with entries of both earlier formats among them — and measured: no line over G3, none outside a
  table failing the glue; fifteen cards in one message in either style.
- `kit stage TZ-93` on a fresh clone of `32e5174` with this file and its patch committed, then V2 and V3 there;
  `kit caps` on this file.
