# TZ-108 — on the day the system enters a coin, its board is that trade

**Contract:** v38 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-108-entry-board.md`
**Report:** `CryptoReports/TZ-108-entry-board-report.md`
**Class:** branch TZ (contract §8) — it authorises two repository files besides its report.
**Branch:** `claude/tz-108-entry-board`
**Host:** any checkout with Python 3.11 or later and Node 20 or later — no step reads a host machine.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs the
checks and one negative control, and judges nothing.
**Base:** `main` after the merge of pull request #92 — `index.html` and `bench/render_bench.py` as `e6a2c84` carries them —
with this delivery's map.
**Rests on:** map §3.2, §3.4, §3.7, §3.18 and §10 rows «The calculator's entry contradicts the tested system» and
«`index.html:799` restates the registry schema»; inv. 9, 20, 21, 22, 35, 38, 40 and 42; contract §7b items 1, 2, 4, 7 and
12, §8, §9.
**Previous TZ:** TZ-107, pull request #92, accepted on 31.12.2026.
**Trigger:** `EXECUTE TZ-108`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-31-c.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-31-c.**` |
| direction engine | `### 3.12 Direction engine — veto cascade` |
| catalyst registry | `### 3.15 Catalyst registry` |
| exhaustion measure | `### 3.16 List exhaustion — the day-range measure` |
| analytical engine | `## 11. Analytical engine` |
| squeeze block | `### 3.17 «РИСК ВЫНОСА» — the day's own risk` |
| newest invariant | `74. **A chat is handed off only under a marker` |

| File | Lines | MD5 |
|---|---:|---|
| `index.html` | 4190 | `14562c0309b5ebfb958adf77e92941ba` |
| `main.py` | 518 | `0e3ead8c300d2ee6783303c4bf2fb6b5` |
| `catalysts.json` | 17 | `f9b2dd4a3594134b2b7b603de19075c3` |
| `bench/exhaustion-calibration.txt` | 175 | `3b8730b254467c9df4c0a845a0f3cfb3` |

Files this TZ's gate adds:

| Added file | Lines | MD5 | Required |
|---|---:|---|---|
| `index.html` | 4190 | `14562c0309b5ebfb958adf77e92941ba` | equal — §6's patch is written against these bytes |
| `bench/render_bench.py` | 1174 | `b0c1f7ce3df38ef12b91def4daca44b2` | equal — the same |

A difference in either means pull request #92 is not merged: BLOCKED, and the closing message says that merge is what
unblocks it.

The map itself: 2787 lines, MD5 `73b385f063cab616a2b725ed3159c26d` — reported, not enforced.

---

## 1. Goal and scope

TZ-107 put the tested system's trade on the calculator's card. Its audit opened the board of each of the 61 entries the
system made on the list from 22.08 to 29.12.2026: under the new line the board still argued from the August engine, which
trades something else.

- **The exit.** «ИДЕЯ МЕРТВА — ПОРА ВЫХОДИТЬ» stood 1.5 to 4.2 times as far from the price as the system's stop, 1.9 in the
  median. Of the 58 entries the page let in, 40 boards called the entry one against the owner's own rule, 56 said no stop
  can be placed, 50 that it is a trade for spot or a smaller size, and 13 allowed less than his least 3X.
- **The target.** The page drew it from the day's open, the answer's card from the price it prints at: 0.97 ATR apart in
  the median hour of the archive's entry days.
- **A young coin.** The day's bar was kept only beside ninety days of history, so GRAM's entry of 27.09.2026, which the
  press deals, was refused as unread.
- **A held coin.** Nothing said that the exit on its board is a new trade's and not the open position's.

**The page repairs all four (map §3.18).** On the day and the side of an entry that stands, `systemDecision()` answers in
place of `leverageDecision()`: the exit is the system's stop, the ceiling is `cardLev()`'s, the one leverage test of the page
and the press; the target is the card's, by `sysTarget()`, and half closes there; the blocks that judge the August trade are
not drawn. The day's bar is kept apart from the levels, for a coin of any age, and a bar that did not parse is none. The
board of a held coin, and of one whose entry is refused, says which line leads the open position. The registry comment
over `CATALYSTS` lists its fields no more.

**No closed function of contract §7b item 1 is edited:** they answer for every other board as before, and those boards stay
byte for byte (§8).

### Files to Create
None.

### Files to Modify
`index.html`, `bench/render_bench.py`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
Nothing.

### Not touched
`vps/**`, `main.py`, `catalysts.json`, `states.json`, `journal/**`, every other bench, every workflow, `analyst/**`, the map,
the contract, the methodology, the kit and `ARCHITECT-PROOF.py`.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline, exit 0: `render_bench: 123 scenarios, 31540 checks, 0 failures` and `selftest: sections 45 checks 1673 failed 0 empty 0` | the runner's log of TZ-107's branch (map §0) and the Architect's runs of the merged tree |
| G2 | After it, exit 0: `render_bench: 123 scenarios, 36061 checks, 0 failures` and `the system's layer -- 8 books, 92 entries compared` | the Architect's runs of the patched tree under Node 20, 22 and 26. Check 21 is new; 17, 18 and 20 read the card's target, the stop in the system's sentence and a day bar that did not parse. A board is right where its exit, target, loss, gain and ceiling equal the card `vps/press.py` deals on the same bars, prices and `states.json` row (inv. 42) |
| G3 | The selftest's line after it is G1's | the same tree under Python 3.11, 3.12 and 3.13: the press cuts its functions out of this page |
| G4 | On the runner, the implementation's push: `Bench gate` success, all 14 steps; every count as map §0 lists it but step 10's, which is G2's | the Architect's run of the 14 commands on the patched tree |
| G5 | The negative control: locally exit 1 and `36061 checks, 506 failures`; on the runner failure at the step «Отрисовка списка целиком (render_bench.py)» and at no step before it; after the revert success | the Architect's run of the same one-line break: the other thirteen commands stay green |

---

## 3. Run order

1. **`kit open TZ-108`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log bench-base -- python3 bench/render_bench.py` and `kit log selftest-base -- python3 vps/selftest.py`
   — G1.
3. **`kit stage TZ-108`**, then V1–V4 (§4), then a commit with §7's message; note its SHA as `<impl>`.
4. Push: `git push -u origin claude/tz-108-entry-board`; the `Bench gate` it starts is watched to its end — G4. **A run is
   found by its commit, never as the newest** — an empty line means it is not registered yet and is asked again — and then
   watched by its id:

```
gh run list --workflow "Bench gate" --event push --commit "$(git rev-parse HEAD)" --json databaseId -q '.[0].databaseId'
python3 -I EXECUTOR-KIT.py log ci-impl -- gh run watch <id> --exit-status --interval 20
```

5. **The negative control** — G5: the first line breaks one line of the page and exits 1; the second pushes the break, whose
   run is found and watched the same way to its red end, as `ci-negative`; the third reverts it, pushes and prints nothing,
   and that run is watched to its green end, as `ci-revert`:

```
sed -i "s/var dec = plan ? systemDecision/var dec = false ? systemDecision/" index.html; python3 -I EXECUTOR-KIT.py log negative -- python3 bench/render_bench.py
git commit -qam "TZ-108: negative control for the gate, reverted by the next commit" && git push -q
git revert --no-edit HEAD >/dev/null && git push -q && git diff --exit-code <impl> HEAD
```

6. A pull request titled `TZ-108: on the day the system enters a coin, its board is that trade`, its body naming this TZ —
   or contract §8's fallback.
7. `kit usage TZ-108` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-108`; the
   report to `main` by `git push origin HEAD:main`; `kit clean TZ-108`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-108` — PASS, the two files of §6's second table at their lines and SHA-256.
- **V2.** Syntax — exit 0, then `rm -rf bench/__pycache__ __pycache__`:

```
python3 -I EXECUTOR-KIT.py log syntax --sh -- "python3 -m py_compile main.py bench/render_bench.py && python3 -c \"s=open('index.html',encoding='utf-8').read(); a=s.index('<script>')+8; open('/tmp/kit/page.js','w',encoding='utf-8').write(s[a:s.index('</script>',a)])\" && node --check /tmp/kit/page.js"
```

- **V3.** `kit log bench -- python3 bench/render_bench.py` — exit 0 and G2; `kit log selftest -- python3 vps/selftest.py` —
  exit 0 and G3.
- **V4, the closed functions** — run before the commit: exit 0, 13 lines, each counting 2:

```
python3 -I EXECUTOR-KIT.py log closed --sh -- 'for f in scoreCandidate momentumScore qualityScore scoreFinish tradeGeometry marketRegime directionVerdict leverageDecision invalidationInfo protectionPlan liqPrice liqTouchProb residual7; do for t in origin/main:index.html :index.html; do git show $t | awk -v f="$f" "\$0 ~ \"^function \" f \"[(]\" {p=1} p {print; n++} p && /^}/ {p=0} END {exit !n}" | sha256sum | cut -c1-16; done | sort | uniq -c | sed "s/\$/ $f/"; done'
```

- **V5.** The runner — G4 and G5, each run's id, commit and conclusion under `## CI Execution`, or that it could not be read
  (contract §9): the other thirteen commands of the gate are the runner's and not this host's.
- **V6.** `kit units` — PASS; `git status --porcelain --untracked-files=no` after the last commit — no line.

---

## 5. Parameters

| Name | Value | Derived from |
|---|---|---|
| the target | as many stops from the price entered as the system's own stands from its open | `book.card_of()`, whose void is `limit`: the open is `2 · limit − stop`, and no multiple is typed on the page (inv. 20) |
| the half | 0.5 of the position at the target | the system's own exit, in its plan since TZ-80 |
| the ceiling | `cardLev()` under `SYS.lev_max` and the page's own `L_CAP`; under `SYS.lev_min` no leverage | map §3.18; `L_CAP` is the last of the page's leverage buttons |
| the page follows the card's target, not the card the page's | — | map §10, closed row «A card taken hours after its open» |

**What the merge does.** Pages serves the page at once and nothing on the VPS changes; the next press cuts the same
functions out of it (G3). **A rollback is this pull request reverted.**

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-108-entry-board.patch` | 42610 | `50c2f7e5ef565bbf4d0e4d6ee4394b84612fc23210ad503566eae2060ae25ab2` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `bench/render_bench.py` | 1230 | `d23ff2356ede29846ce8cc96d0eb425984baad79caafaf677640012356eab3e6` |
| `index.html` | 4224 | `0daf8bcd4f838c8704a5d27eb057c78c7948cfac51edf39c0b8a7158b63e5577` |

---

## 7. Commit Message

```
TZ-108: on the day the system enters a coin, its board is that trade — the system's stop, the card's target and leverage, and no word of the August engine's
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defects read on the old text:** the new bench beside TZ-107's page — exit 1, `36061 checks, 1704 failures`; on the 61
  real entries of 22.08 to 29.12.2026 the old board's exit was the system's stop on none; the new board's exit, target,
  loss and ceiling equal the press's card on all, its two refusals and GRAM's entry included.
- **Every other output equal:** the old page and the new on the bench's eight books — 2 340 boards byte for byte; the rest
  differ in the entered trade's board, the sentence on a held or a refused coin, and the stop in the system's sentence.
- **Forty mutations** of the page, one at a time, each red in the bench.
- The page rendered at 390 px on a day with two entries and on held coins: no line runs under the right column.
- The 14 commands of the gate under Node 26, the render bench under Node 20, 22 and 26, the selftest under Python 3.11, 3.12
  and 3.13.
- `kit open TZ-108` and `kit stage TZ-108` on a fresh clone of this delivery's final tree, then V2 to V4 and G5 there; `kit
  caps` on this file; `kit grow` on the map.
