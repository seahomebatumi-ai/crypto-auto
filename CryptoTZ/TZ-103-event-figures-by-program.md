# TZ-103 — an event's range, hour and distance and the coverage line are the program's

**Contract:** v36 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-103-event-figures-by-program.md`
**Report:** `CryptoReports/TZ-103-event-figures-by-program-report.md`
**Class:** branch TZ (contract §8) — it authorises two repository files besides its report.
**Branch:** `claude/tz-103-event-figures-by-program`
**Host:** any checkout with Python 3.11 or later — no step reads a host machine; the deployer installs the merge.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs the
checks and judges nothing.
**Base:** `main` at `faf0958` with pull request #87 (TZ-102) merged and this delivery's uploads — contract v36, the methodology
and the map both at `2026-12-28-a`, `ARCHITECT-PROOF.py` reading the exam's fifth check off the map.
**Rests on:** map §10 row «An event's range came from dates the model gathered»; inv. 21, inv. 38; contract §4, §7 items 6 and
14, §7b item 15, §8, §9.
**Previous TZ:** TZ-102, pull request #87, merged.
**Trigger:** `EXECUTE TZ-103`, with nothing under it.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-28-a.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-28-a.**` |
| direction engine | `### 3.12 Direction engine — veto cascade` |
| catalyst registry | `### 3.15 Catalyst registry` |
| exhaustion measure | `### 3.16 List exhaustion — the day-range measure` |
| analytical engine | `## 11. Analytical engine` |
| squeeze block | `### 3.17 «РИСК ВЫНОСА» — the day's own risk` |
| newest invariant | `74. **A chat is handed off only under a marker` |

| File | Lines | MD5 |
|---|---:|---|
| `index.html` | 4018 | `6af774367ca4cb8db1ed90bf10746aae` |
| `main.py` | 518 | `0e3ead8c300d2ee6783303c4bf2fb6b5` |
| `catalysts.json` | 17 | `f9b2dd4a3594134b2b7b603de19075c3` |
| `bench/exhaustion-calibration.txt` | 175 | `3b8730b254467c9df4c0a845a0f3cfb3` |

Files this TZ's gate adds:

| Added file | Lines | MD5 | Required |
|---|---:|---|---|
| `ANALYST-INSTRUCTIONS.md` | 2031 | `58288a3f8c12776ed4fedd5b06a6fbb4` | equal — section AF reads its sentences |
| `vps/press.py` | 2270 | `3bb7596c748be8e8adbb9f36d624fd38` | equal — §6's patch is written against these bytes, TZ-102's |
| `vps/selftest.py` | 8025 | `1071dece8b9e15bbfd08ac2e1a0a7c9a` | equal — the same |

The map itself: 2803 lines, MD5 `986c5c51db8cc9d12bd667fa1392186d` — reported, not enforced.

---

## 1. Goal and scope

**The audit of the answers of 26 and 27.12.2026** found every price, count and flow of the press right, and false or made two
ways exactly the figures the model still made itself:

| Figure | Printed 26.12 · 27.12 | True, or the rule's |
|---|---|---|
| HBAR's move at its network upgrade of 29.12 | ±4.3 % · ±8.6 %, on 6 and 4 past dates the model gathered | ±2.2 % over the network's 15 upgrades of the year; ±3.3 · ±3.1 % by the coin's last thirty days |
| the hours to the Bank of Japan's opinions | 29 h for 28 h 37 min · 11 h for 11 h 36 min | one rounding: 29 · 12 |
| the coverage line, the same work done | 31 list coins, 17 events · 8 list coins, 19 events | 31 and 15 · 31 and 16 |

- **`vps/press.py`** — the record carries every read coin's two-day move, the median and the upper quartile of its last thirty
  days; `press.py state <stem>` prints beside each event of the window what the answer prints of it — day and hour in Tbilisi,
  distance, that move — and, after the hunt, the coverage line; `press.py check` fails an answer that prints another of any of
  the three; `press.py scale` keeps the move since a publication and takes no list of dates; the hunter's prompt loses its two
  «Movers» lines, whose searches the methodology no longer asks for.
- **`vps/selftest.py`** — section AF: a week of events at the edges of the window, the noun of the coverage line, the state
  command before and after the hunt, twelve answers altered in one figure, the methodology's sentences.

### Files to Create
None.

### Files to Modify
`vps/press.py`, `vps/selftest.py` — both by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
Nothing: no request leaves the host for this TZ, no unit is started, stopped or installed, no analysis is started and no
message is sent. The deployer installs the merge.

### Not touched
Every other file of `vps/`, the methodology, the map, the contract, the kit, `ARCHITECT-PROOF.py`, `analyst/**`, `journal/**`,
`index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline: `selftest: sections 41 checks 1404 failed 0 empty 0` | the Architect's runs of the base with this delivery's documents under Python 3.12 and 3.13 |
| G2 | After it: `selftest: sections 41 checks 1439 failed 0 empty 0`; AF reads 208 where it read 173, no other line differs | the same runs of the patched tree |

---

## 3. Run order

1. **`kit open TZ-103`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **`kit stage TZ-103`**, then V1–V3 (§4), then a commit with §7's message, then V4.
4. Push: `git push -u origin claude/tz-103-event-figures-by-program`.
5. A pull request titled `TZ-103: vps — an event's figures and the coverage line are the press's`, its body naming this TZ — or
   contract §8's fallback.
6. `kit usage TZ-103` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-103`; the report
   to `main` by `git push origin HEAD:main`; `kit clean TZ-103`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-103` — PASS, the two files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax -- python3 -m py_compile vps/press.py vps/selftest.py` — exit 0; then `rm -rf vps/__pycache__`.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then this, which prints the line G2 names and no
  other (its exit is 1, `diff`'s own):

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4.** `git status --porcelain --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).
- `kit close`'s `secrets` step may warn of token patterns in `vps/selftest.py`: they are built at run time and are no value.

---

## 5. Parameters

| Name | Value | Where it stands |
|---|---|---|
| `WINDOW_D` | 7 days | methodology §2: the window of `СОБЫТИЯ`, seven days from the freeze and the twenty-four hours before it |
| `SCALE_DAYS` | 30 days, unmoved | methodology §4a |

Removed with their readers: `CLASS_DAYS`, `CLASS_MIN`, `MOVERS`.

**What the merge does on the host:** the deployer installs it behind the selftest within minutes, and the next press writes the
new field. A record written before it carries none: its state view reads «ход не измерен», and `check` passes over the three new
lines. **Between the upload of the methodology and the merge no analysis is started:** the trader's text then names a line the
installed program does not print. **Reverting this pull request and the methodology's upload together is the whole rollback.**

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-103-event-figures-by-program.patch` | 41282 | `e681f4c7f065742fe09449f47ed87ecd9fc21d751fc0ccb166e3e110ff2e78ee` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/press.py` | 2309 | `6950f1d8889ba28127402938ae4517d0ffa7e43fafa45e07eb5ba1278ddfc524` |
| `vps/selftest.py` | 8118 | `0916d23e94199fe42cad1929cfb10569c09b0af724bee8760a7641b3bd3bc8bd` |

---

## 7. Commit Message

```
TZ-103: vps — an event's range, hour and distance and the coverage line are the press's, and check refuses any other
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defect reproduced and gone** — the two real answers, their records given the field §6's program writes: it passes every
  other line of both and fails 26.12's for BTC 1.4 and 0.9, HBAR 4.3 and the coverage line, 27.12's for BTC 1.4 and 0.9, HBAR
  8.6, «через 11 ч» and the coverage line. TZ-102's program passes both whole.
- **It refuses nothing true:** the four answers of 24 to 27.12 carry 29 dated lines; 28 equal the program's, the twenty-ninth is
  the cut hour.
- **The measure itself:** on 313 rate decisions, minutes and US prints of 2021–2026 BTC's last thirty days told its two-day move
  better than the kind's own instances of the year before — the median nearer by 0.18 points [+0.03; +0.33].
- **Every other output equal:** 105 presses at random minutes of the last five weeks by both programs: every brief and every money
  line equal; of the record only the new field, BTC's own copy of it without the four class fields, and the hunter's prompt
  without its two lines.
- `ARCHITECT-PROOF.py replay`: 336 minutes, 61 263 figures, 0 wrong — every coin's two days among them, by code that shares none
  of the program's.
- Forty-three mutations of the new lines, forty-two turning section AF red — among them the window a day shorter, the hour in
  UTC, the distance cut, a past event counted, a signed move without its upper quartile let through; the forty-third, an
  item of `scale` without its moment, reads `unread` either way.
- The selftest of the base and of the patched tree under Python 3.12 and 3.13: G1 and G2. The installed program passes
  its own selftest with this delivery's documents, so no order of the uploads and the merge turns one red.
- `kit open TZ-103` and `kit stage TZ-103` on a fresh clone of this delivery's final tree, then V2 to V4 there; `kit caps` on this
  file; `kit grow` on the methodology, the map and the bench.
