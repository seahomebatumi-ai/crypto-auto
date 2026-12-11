# TZ-95 — the board reads Binance Futures only, and one coin is ranked on one side

**Contract:** v35 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-95-futures-feed-one-side.md`
**Report:** `CryptoReports/TZ-95-futures-feed-one-side-report.md`
**Class:** branch TZ (contract §8) — it authorises four repository files besides its report.
**Branch:** `claude/tz-95-futures-feed-one-side`
**Host:** any checkout with Python 3.11 or later, `numpy` and `requests` as `bench.yml` installs them, and Node 20 or
later — no step reads a host machine or the network.
**Model:** Sonnet 5.5 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs
the gate and judges nothing.
**Base:** `main` at `c199619` with this delivery's uploads — the map at `2026-12-11-b`; none of the patch's four files
moves with them.
**Rests on:** the owner's two decisions of 11.12.2026 as the map records them — §3.14 and inv. 5, 11, 12 (the board
prices from the perpetual), §3.12 and inv. 30, 34, 36 (one coin, one list); §3.16 (the measure on the perpetual's
range); contract §7b items 1, 2, 4, 7, 11 and 12, §8, §9.
**Previous TZ:** TZ-94, merged at `4020815`.
**Trigger:** `EXECUTE TZ-95`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-11-b.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-11-b.**` |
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
| `bench/render_bench.py` | 443 | `22a2c790487215ebfa713d072d580668` | equal — §6's patch is written against these bytes |
| `bench/direction_bench.py` | 961 | `b176cea7b1ba1d62294a50d255d6057c` | equal — the same |
| `bench/exhaustion_bench.js` | 1803 | `c2d3dc7f22f8fdfc074139b2483c1f8a` | equal — the same |

The map itself: 2763 lines, MD5 `2bdeeea80f26e26d4ff99e2d0a48372b` — reported, not enforced.

---

## 1. Goal and scope

**The owner's decisions of 11.12.2026:** every number the calculator shows comes from Binance USD-M perpetuals, and
no coin is offered on both sides. Before this TZ the board priced 25 coins and BTC from Binance Spot, and the journal
held a coin ranked on both the ЛОНГ and the ШОРТ list on 463 of 2 670 coin-days — 86 of 107 days — while the engine
never allowed a trade on both.

- **`index.html`:**
  1. The ticker is `fapi/v1/ticker/24hr`, the whole list in one request every 30 s. One response fills
     `cachedMarketData` and its symbol index `cachedFutTickers`, so BTC and all thirty rows read the perpetual. The spot
     `?symbols=` request, its full-ticker fallback and the per-symbol futures requests are removed; `update()`'s row
     lookup is unchanged.
  2. `directionVerdict` gains one field, `closed`, set on its three regime refusals — stress, the side against the
     trend, the weaker mean-reversion side. No number, branch, action or other field moves (G4) — hard floor item 1
     bars math, and none moves.
  3. `offWhyOf(row, isLong)`: the list's fold rule as one named function — `side` (a `closed` verdict) ahead of the
     existing `low` and `pos`, in that order. `update()` folds through it, and the strip counts side-folded rows
     under the verdict's own reason.
  4. `boardVerdict(row, isLong)`: a board turned to a side the list did not compute — flipped, or opened from the
     overview — prints the engine's verdict for that side: its score, its glyph and the «нет сделки» line.
  5. The §3.17 caption's coverage sentence becomes «Список считается по 25 монетам, на которых откалиброван порог;
     ещё пять в калибровке не участвовали и в меру не входят.» — the 25 no longer read spot (map §3.16).
  6. The comments that described the spot path are rewritten; `listExhaustion`'s code is unchanged.
- **`bench/render_bench.py`:** check 8 — one book rendered ЛОНГ and ШОРТ ranks no coin on both; check 9 — a ranked
  coin's board flipped to the other side carries the refusal glyph, the «нет сделки» line and no rank; check 10 — the
  page requests fapi's whole list and names no spot API host.
- **`bench/direction_bench.py`:** `--display` folds its lists through production's `offWhyOf` before numbering and
  fails on a coin numbered on both sides, which it printed before as «разрешено»; `REL_LOW`, `REL_HIGH` and `offWhyOf`
  join its extraction lists.
- **`bench/exhaustion_bench.js`:** the live book of sections K–M puts even rows near their 90-day low and odd rows
  near their high — fields the measure does not read — so each side still lists coins under the new rule; section
  M's expected caption and coverage clause are the new sentence. No assertion is removed, loosened or re-counted.

### Files to Create
None.

### Files to Modify
`index.html`, `bench/render_bench.py`, `bench/direction_bench.py`, `bench/exhaustion_bench.js`, by §6's patch and
nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
Nothing. No unit, timer or service is started, stopped, enabled or installed (item 15).

### Not touched
`main.py` and its CoinGecko history (map §10 row «The board's 90-day levels are hourly closes, not the perpetual's
traded extremes»), `journal/write.js` — a runner reads the spot mirror (map §3.13) —, `catalysts.json`, every
workflow, `vps/**`, `analyst/**`, the map, both contracts, the kit, and the gate's ten other bench files.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline on Base, the 14 commands of §4 in `bench.yml`'s order: 109 · 130 · 372 · 74 · 255 708 · 3 424 · 774 130 · 24 692 · 24 598 · 16 171 · 15 629 · 220 598 · 40 · 506 = **1 336 181**, every exit 0 | the Architect's run of `c199619`; the total equals map §0's runner figure |
| G2 | After the patch: steps 1–9 and 12–14 as G1; step 10 `render_bench.py` **19 651**, step 11 `direction_bench.py --display` **19 605**; total **1 343 637**; every exit 0; step 10 prints `render_bench: one coin, one list -- 61 book pairs compared` | the Architect's runs of the patched tree under Python 3.12 and 3.13. Step 10: −1 048 for the 139 rows the regime now folds (−139 order, −101 × 4 badge and −101 × 5 board checks), +1 830 for check 8 (61 pairs × 30 rows), +2 696 for check 9 (674 flipped boards × 4), +2 for check 10. Step 11: +3 976, one comparison per coin, 142 worlds × 28 |
| G3 | The new checks fail on the old page: the patched `render_bench.py` beside Base's `index.html` exits 1 with 1 712 failures | the Architect's run (§8) |
| G4 | `directionVerdict` moves only by `closed`: on 200 000 random inputs over all three regimes and all three actions, 0 differing fields against Base, and `closed` true exactly on the three refusals | the Architect's harness on both pages (§8) |
| G6 | Two expectations the patch moves in `bench/exhaustion_bench.js`: section M's caption is §1 item 5's sentence, character for character, and its coverage clause «25 монетам, на которых откалиброван порог»; the K–M book's even rows carry min 90, max 160, min30 95, max30 150 and its odd rows 40, 110, 50, 105 | the sentence: the owner's decision and map §3.16's replay on both venues. The ranges: production's own `scoreCandidate` at the book's price 100 — even rows score 60.0–61.4 long against 33.1–34.2 short, odd rows 35.5–36.9 against 73.9–75.0, probed across the thirty rows — in the range regime the book's BTC gives (z 0.076, efficiency 0.107); every check of sections K–M passes at an unchanged count |
| G5 | Registers nothing; **the reading:** the merged page prices every card as the owner's Binance Futures screen does, and in a downtrend its ЛОНГ list is empty under «против тренда рынка» | the Architect's render of the patched page on the payload of 10.12.2026 — fapi rows — and the bot's data of that evening: ЛОНГ «30 — против тренда рынка», where the old page ranked ALGO #1 82 … UNI #14 35 |

---

## 3. Run order

1. **`kit open TZ-95`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** the 14 commands of §4, each under `kit log base-NN -- <command>` with NN its step — G1.
3. **`kit stage TZ-95`**, then V1–V5 (§4), then a commit with §7's message.
4. Push: `git push -u origin claude/tz-95-futures-feed-one-side`.
5. A pull request titled `TZ-95: the board reads Binance Futures only, and one coin is ranked on one side`, its body
   naming this TZ — or contract §8's fallback.
6. `kit usage TZ-95`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-95`; the report to
   `main` by `git push origin HEAD:main`; `kit clean TZ-95`; the closing message.

---

## 4. Validation

| Step | Command |
|---:|---|
| 1 | `node bench/verify_board.js` |
| 2 | `node bench/board2_bench.js` |
| 3 | `node bench/prot_bench.js index.html` |
| 4 | `python3 bench/verify_bench.py` |
| 5 | `python3 bench/direction_bench.py --props --fixtures --control --sim` |
| 6 | `node bench/fresh_bench.js` |
| 7 | `node bench/journal_bench.js` |
| 8 | `node bench/catalyst_bench.js` |
| 9 | `python3 bench/display_bench.py` |
| 10 | `python3 bench/render_bench.py` |
| 11 | `python3 bench/direction_bench.py --display` |
| 12 | `node bench/exhaustion_bench.js` |
| 13 | `bash analyst/live-gate.sh --selftest` |
| 14 | `python3 bench/backtest_guard_bench.py` |

- **V1.** `kit stage TZ-95` — PASS, the four files of §6's second table at their lines and SHA-256.
- **V2.** `kit log pycompile -- python3 -m py_compile main.py` — exit 0; then `kit log nodecheck --sh -- "node -e
  'var f=require(\"fs\");var s=f.readFileSync(\"index.html\",\"utf8\");f.writeFileSync(\"/tmp/tz95-script.js\",
  s.split(\"<script>\")[1].split(\"</script>\")[0])' && node --check /tmp/tz95-script.js"` — exit 0 (contract §9).
- **V3.** The 14 commands, each under `kit log after-NN -- <command>` — G2, every exit 0, each count read off its log's
  last lines.
- **V4.** `kit log pairs --grep 'one coin, one list -- 61 book pairs compared' -- python3 bench/render_bench.py` —
  exit 0, 1 matching line.
- **V5.** `git status --porcelain --untracked-files=no` after the commit — no line.
- The pushed branch matches `bench.yml`'s `claude/**`: `## CI Execution` states its run and conclusion where `gh`
  reads them, and only that the branch was pushed where it cannot (contract §9).

---

## 5. Parameters

The ticker — `https://fapi.binance.com/fapi/v1/ticker/24hr`, no parameter, every 30 s and on the page's return to
view; funding unchanged, `fapi/v1/premiumIndex` every 5 min · a failed ticker read keeps the last snapshot · the fold
order — `side`, then `low` (score under `TIER_MIN`), then `pos` (`sideRelevant`) · the strip's side group — «N — <the
verdict's `why`>», one per distinct reason · `boardVerdict` — the row's current price, `leverageDecision` at it, the
render's `lastRegime` (`marketRegime` where none), `residual7`, no clock · the board's number — only where the board's
side is the list's.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-95-futures-feed-one-side.patch` | 40129 | `b45f1f030f4f35ecfcd179f678fdc2d6ed239efc61d1b349f6ddbd7594b64712` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `index.html` | 3822 | `9c9d186b0d2416a5dae1e88c26003c4bedf5da271c417d1029ada2528c0ffdd2` |
| `bench/render_bench.py` | 523 | `8ce1e7c78cd3517f50685003abdc6e6802426cae57122d224b49b981654779d3` |
| `bench/direction_bench.py` | 967 | `8cafdffad738365c19aa892cc7420885f6d41df563f6d431af1af57218c18b6d` |
| `bench/exhaustion_bench.js` | 1810 | `17bc243ddd54976c6893d1e3dc3513e99676b1a9dbbe112509acb0fc8d8d4bb7` |

---

## 7. Commit Message

```
TZ-95: the board reads Binance Futures only, and one coin is ranked on one side
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- The 14 commands on `c199619` (G1) and on the patched tree (G2) under Python 3.13; steps 4, 5, 9, 10, 11 and 14 also
  under Python 3.12 with `numpy` and `requests`, as `bench.yml` installs them — the same counts.
- G3: the patched `render_bench.py` beside Base's page — 1 712 failures, checks 8, 9 and 10 each among them.
- Seven mutations of the patched page, each turning a step red: the range refusal left open (steps 10, 11), the
  trend refusal left open (10, 11), the stress refusal left open (11 — `render_bench.py`'s books never reach stress),
  `offWhyOf` without `side` (10, 11), the flipped board silent (10), the spot ticker restored (10), the old caption
  restored (12).
- G4's harness: Base's and the patched `directionVerdict` cut out by `direction_bench.py`'s own extractor and run on
  200 000 seeded inputs.
- The measurements the map records at `2026-12-11-b`, all on `data.binance.vision`'s hourly bars and the journal's own
  records: the perpetual-spot basis (§3.14), the day-range measure on both venues (§3.16) and the 90-day levels
  (§10).
- `kit stage TZ-95` on a fresh clone of this delivery's tree at `c199619` with the map, this file and its patch
  committed, then V2–V4 there; `kit caps` on this file; `kit grow` on the map.
