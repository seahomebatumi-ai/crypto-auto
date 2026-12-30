# TZ-105 — a refused signal is told, a coin's news of the day reaches the hunt, a run of ETF days is counted by program

**Contract:** v36 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-105-coin-news-and-refusals.md`
**Report:** `CryptoReports/TZ-105-coin-news-and-refusals-report.md`
**Class:** branch TZ (contract §8) — it authorises three repository files besides its report.
**Branch:** `claude/tz-105-coin-news-and-refusals`
**Host:** any checkout with Python 3.11 or later — no step reads a host machine; the deployer installs the merge.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs the
checks and judges nothing.
**Base:** `main` at `5ece396` with this delivery's upload — the map and the methodology at `2026-12-30-a`.
**Rests on:** map §10 rows «A signal the press refused left the answer» and «The day's news of a coin reached no hunt»;
inv. 22; contract §4, §7 item 14, §7b items 2 and 15, §8, §9.
**Previous TZ:** TZ-104, pull request #89, merged.
**Trigger:** `EXECUTE TZ-105`, with nothing under it.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-30-a.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-30-a.**` |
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
| `ANALYST-INSTRUCTIONS.md` | 2029 | `08b4bad6b2c3f959eb7c3578acc9db14` | equal — section AF reads its sentences |
| `vps/etf.py` | 164 | `76cd0747d02e12fcbc700a98699ce2af` | equal — §6's patch is written against these bytes |
| `vps/press.py` | 2309 | `b4e2b914849865b972ea617f502c908a` | equal — the same |
| `vps/selftest.py` | 8216 | `17bc7c40eaddd230c8ea82000c83485c` | equal — the same |

The map itself: 2777 lines, MD5 `eca8e374841b47b82781cf36faa01436` — reported, not enforced.

---

## 1. Goal and scope

**The audit of the answer of 30.12.2026 at 10:24** (`2026-12-30`). Every figure its press made is right, and the answer
was not: it said that no coin had given a signal, while the press had refused MAGMA's long of that close and the brief sent
the refusal to the appendix alone; it counted two days of ETF inflow where there were three, the record holding three
sessions in all; and it named no cause for the four largest moves, MAGMA, ZEC, LIT and TAO, each published before its
freeze, because thirty-one searches never asked what had happened.

- **`vps/press.py`** — *refusals:* the brief sends every refused signal to «⛔ Не входить», one outside the list marked «вне
  списка», the digest and `final`'s head line name them, and `check` fails an answer that drops one or whose verdict
  denies it. *Coin news:* two feeds are read once a press; the lines of the last 24 hours that name a coin, and the coins
  that moved more than in their usual two days, stand in the record, the hunters' prompt and the brief, and `check` wants
  one `MOVED` line per such list coin; a feed that does not answer is named in the lane and stops nothing. *ETF:* the run
  is counted on every session of the record and printed under the table. *Liquidations:* a venue counts from 23.5 covered
  hours, and OKX's pages are whole where they run out. *State:* `--write` stores the calendar's rows of the window, and the
  view prints each event's text, where the book stands on its coin and what a past one's coin has done since. The BTC
  corridor leaves the brief, the digest and the prices `check` allows; the futures' line takes its indicator's circle.
- **`vps/etf.py`** — the record keeps thirty sessions, not three.
- **`vps/selftest.py`** — section AQ, 59 checks; Y one more; AF three more, without `limit=25`, a sentence the methodology no
  longer states.

### Files to Create
None.

### Files to Modify
`vps/etf.py`, `vps/press.py`, `vps/selftest.py` — all by §6's patch and nothing else.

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
| G1 | Baseline, exit 1: `selftest: sections 42 checks 1450 failed 1 empty 0`, its one failure `FAIL section AF: the methodology still states limit=25, which the press restates` | the Architect's run of the base beside this delivery's methodology, which states it no more: a stale expectation (contract §7b item 2), replaced by §6's patch |
| G2 | After it, exit 0: `selftest: sections 43 checks 1513 failed 0 empty 0`; AF reads 213 where it read 210, Y 55 where it read 54, AQ 59 is new, no other line differs | the same runs of the patched tree under Python 3.11, 3.12 and 3.13 |

**G1's one failure is registered here and is no reason to stop;** any other failure of the baseline is BLOCKED.

---

## 3. Run order

1. **`kit open TZ-105`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **`kit stage TZ-105`**, then V1–V3 (§4), then a commit with §7's message, then V4.
4. Push: `git push -u origin claude/tz-105-coin-news-and-refusals`.
5. A pull request titled `TZ-105: vps — a refused signal is told, a coin's news reaches the hunt`, its body naming this TZ —
   or contract §8's fallback.
6. `kit usage TZ-105` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-105`; the
   report to `main` by `git push origin HEAD:main`; `kit clean TZ-105`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-105` — PASS, the three files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax -- python3 -m py_compile vps/etf.py vps/press.py vps/selftest.py` — exit 0; then
  `rm -rf vps/__pycache__`.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then this, which prints the lines G2 names and no
  other (its exit is 1, `diff`'s own):

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4.** `git status --porcelain --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).
- `kit close`'s `secrets` step may warn of token patterns in `vps/selftest.py`: they are built at run time and are no value.

---

## 5. Parameters

| Name | Value | Derived from |
|---|---|---|
| `NEWS` | `www.chaincatcher.com/rss/clist` · `www.panewslab.com/rss.xml?lang=en&type=NEWS` | 30.12.2026: open to every client by their `robots.txt`; 71 and 17 hours of items behind the freeze, all four causes among them |
| `NEWS_H` | 24 h | the answer's own past window (methodology §2) |
| `NEWS_LINES` · `_MOVED` · `NEWS_ALL` | 4 · 12 · 90 | that freeze's 56 lines on 20 coins, 8 700 characters: a coin's newest, more for a coin that moved |
| `LIQ_WHOLE_H` | 23.5 h | eighteen presses: a venue was left out of seventeen — a stream's record minutes short, or OKX's pages ended on a quiet hour |
| `ETF_DAYS` | 30 | six weeks of sessions: the longest run to be counted, not printed |

**What the merge does on the host:** the deployer installs it behind the selftest within five minutes, and until then
`run.py` refuses a press by itself (S31). The ETF unit fills the thirty sessions at its next hour; before that a run the
record cuts reads «не меньше чем N». **A rollback is two files:** this pull request reverted and the methodology of
`2026-12-29-b` uploaded again — beside `2026-12-30-a` the base's selftest is red, so the deployer refuses it.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-105-coin-news-and-refusals.patch` | 73587 | `67057a9c147a453fab45933f52511d1bb2d873bbc6c9e873e4ca85b834800817` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/etf.py` | 165 | `e371f2f722e213ce5ca8cfbed24742788f537745119dbc02770634d266686172` |
| `vps/press.py` | 2536 | `6390789d3840556fe61975a07dfd38f595aeb32664199774543ed5eadeb740b6` |
| `vps/selftest.py` | 8459 | `48b62e7d7e821a2b54a66a6c92ce65a745a7bbe92e07939690ac658e510b6c1d` |

---

## 7. Commit Message

```
TZ-105: vps — a refused signal is told, a coin's news of the day reaches the hunt, ETF runs counted by program
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defects read:** the answer of `2026-12-30` against its press record, the ETF publisher's table and each cause's own
  publication minute; the base's `check` passes that answer, the patched one fails it on the refused long and on the
  verdict that denies it.
- **Every other output equal:** `ARCHITECT-PROOF.py replay` of the patched tree on the archive to 28.12.2026 — 330
  minutes, 61 487 figures, 0 wrong; old and new press at sixty random minutes differ in this TZ's lines alone.
- **The feeds:** both read at that freeze by the patched code — 56 lines, 20 coins, the cause of four of the five movers.
- **Twenty-eight mutations, each red.**
- The selftest of the base and of the patched tree under Python 3.11, 3.12 and 3.13: G1 and G2.
- `kit open TZ-105` and `kit stage TZ-105` on a fresh clone of this delivery's final tree, then V2 to V4 there; `kit caps` on
  this file; `kit grow` on the map and the methodology.
