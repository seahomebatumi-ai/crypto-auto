# TZ-102 — a New York holiday is no session the ETF record missed

**Contract:** v36 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-102-etf-holidays.md`
**Report:** `CryptoReports/TZ-102-etf-holidays-report.md`
**Class:** branch TZ (contract §8) — it authorises two repository files besides its report.
**Branch:** `claude/tz-102-etf-holidays`
**Host:** the VPS — R1 is a reading from that machine.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, takes one
reading twice, runs the checks and judges nothing.
**Base:** `main` at `345d298` with pull request #86 (TZ-101) merged and this delivery's uploads — contract v36, the methodology
and the map both at `2026-12-26-a`, `ARCHITECT-PROOF.py` with the exchanges' closures.
**Rests on:** map §10 row «The press was audited one figure a day»; inv. 21, inv. 38; contract §4, §7 items 6 and 14, §7b
item 15, §8, §9.
**Previous TZ:** TZ-101, pull request #86, accepted. Where it is not merged, §0's added files differ and this TZ is BLOCKED.
**Trigger:** `EXECUTE TZ-102`, with nothing under it.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-26-a.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-26-a.**` |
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
| `ANALYST-INSTRUCTIONS.md` | 2133 | `8a175dd357d51f7eb2a28228bd4b061f` | equal — section AF reads its new sentence |
| `vps/press.py` | 2250 | `ac5a0b729911ca9eda7442f079b4dfa9` | equal — §6's patch is written against these bytes, TZ-101's |
| `vps/selftest.py` | 8007 | `99e814581bc57c1e5d7885efc8cc8185` | equal — the same |

The map itself: 2804 lines, MD5 `2399aaa2508c2a69cb9367870c34d10e` — reported, not enforced.

---

## 1. Goal and scope

**The audit of TZ-101** read every figure of the press right but one its proof had never been given: `read_etf()` takes every
weekday for a session of the New York exchanges, so a holiday reads as a session the ETF record missed.

| Where | What the press said | True | What it costs |
|---|---|---|---|
| both briefs of 27.11.2026, the day after Thanksgiving | «sessions not caught: 2026-11-26», the fifth sign unread | none missed; three outflows, 🔴 | the count of ten signs left to the model |
| every press from 26.12T09:00Z until the session of 28.12 prints | «sessions not caught: 2026-12-25» | none missed | the BOOK hunter searches for flows that never were; the answer may call its table out of date |
| Tuesday 29.12, before the flows of 28.12 print | «record stale»: the newest session is five days old | it stands | no ETF table, the fifth sign unread |

New Year's Day and 18.01.2027 do the same.

- **`vps/press.py`** — `us_session()`: a weekday that is none of the ten holidays the New York exchanges keep, by their own
  rule; `read_etf()` counts the sessions missed among its days, and no holiday in the record's age. The two hours, the four
  days and the twelve hours stand.
- **`vps/selftest.py`** — section AF: the closures the exchanges publish for 2026 to 2028, every other weekday a session, seven
  records at their edges, and the methodology's sentence.

### Files to Create
None.

### Files to Modify
`vps/press.py`, `vps/selftest.py` — both by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
R1 reads the ETF lane's own record twice, before the patch and after it, and writes one temporary file it removes. No request
leaves the host, no unit is started, stopped or installed, no analysis is started and no message is sent: the deployer
installs the merge.

### Not touched
Every other file of `vps/`, the methodology, the map, the contract, the kit, `ARCHITECT-PROOF.py`, `analyst/**`, `journal/**`,
`index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| R1 | Registers nothing; **the reading:** both logs whole, three lines each — the record as it stands now, then dated 28.12T15:00Z and 29.12T05:07Z. While its newest session is 24.12, the first program names 2026-12-25 missed in the second line and calls the third stale, the second program does neither | the Architect's run of both on the record of 25.12.2026T07:07Z, rebuilt from that press |
| G1 | Baseline: `selftest: sections 41 checks 1396 failed 0 empty 0` | the Architect's runs of the base with this delivery's documents under Python 3.12 and 3.13 |
| G2 | After it: `selftest: sections 41 checks 1404 failed 0 empty 0`; AF reads 173 where it read 165, no other line differs | the same runs of the patched tree |

---

## 3. Run order

1. **`kit open TZ-102`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1; then R1's first reading:

```
cat > /tmp/etf.sh <<'EOS'
cd vps && python3 -c "
import json, os, tempfile, press
from datetime import datetime, timezone as z
doc, path = json.load(open(press.ETF_JSON)), tempfile.mktemp()
for at in (datetime.now(z.utc), datetime(2026, 12, 28, 15, tzinfo=z.utc), datetime(2026, 12, 29, 5, 7, tzinfo=z.utc)):
    with open(path, 'w') as fh:
        json.dump(dict(doc, ts=press.iso_z(at)), fh)
    r = press.read_etf(path, at)
    print(press.iso_z(at), 'stands', r['stands'], r.get('why', ''), r.get('days', ''), 'missed', r.get('missing', ''))
os.unlink(path)"
EOS
python3 -I EXECUTOR-KIT.py log etf-before -- bash /tmp/etf.sh; rm -rf vps/__pycache__
```

3. **`kit stage TZ-102`**, then V1–V4 (§4), then R1's second reading — `python3 -I EXECUTOR-KIT.py log etf-after -- bash
   /tmp/etf.sh; rm -f /tmp/etf.sh; rm -rf vps/__pycache__` — then a commit with §7's message.
4. Push: `git push -u origin claude/tz-102-etf-holidays`.
5. A pull request titled `TZ-102: vps — a New York holiday is no ETF session missed`, its body naming this TZ — or contract §8's
   fallback.
6. `kit usage TZ-102` and `kit units`; back on step 1's checkout (contract §4a step 7); the report, which copies R1's six lines
   whole; `kit close TZ-102`; the report to `main` by `git push origin HEAD:main`; `kit clean TZ-102`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-102` — PASS, the two files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax -- python3 -m py_compile vps/press.py vps/selftest.py` — exit 0.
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

None is new. The ten holidays are the exchanges' own: New Year's Day, the third Mondays of January and February, Good Friday,
the last Monday of May, 19 June, 4 July, the first Monday of September, the fourth Thursday of November and Christmas; one
fixed to a date is kept on Monday where it falls on a Sunday and on Friday where on a Saturday, a New Year's Day there on none.
A closure nobody can compute — a day of mourning — is still named missed, and the hunter's search answers it.

**What the merge does on the host:** the deployer installs it behind the selftest within minutes; the next press reads the
record by it. **Reverting this pull request is the whole rollback.**

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-102-etf-holidays.patch` | 6494 | `cd49c9f9425d8bd788a57fafcd35781ebd7fa2ee4b1a1b4b120924549b19142e` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/press.py` | 2270 | `83e16aab31c057c95ce5a7c17e7e0220ace8619cec6e2cb50e8dae4b6fc329c1` |
| `vps/selftest.py` | 8025 | `5bbd7398b9b9dc1a6d0e5a5a54d98458e0372e6cbf0506b5d2fbcd8bb0d60ff2` |

---

## 7. Commit Message

```
TZ-102: vps — a New York holiday is no ETF session missed, and no day of the record's age
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defect reproduced and gone** — `ARCHITECT-PROOF.py replay` with the exchanges' published closures in the made ETF record,
  both programs at the same 336 minutes of 30.10 to 24.12.2026: 13 of 38 317 figures wrong in TZ-101's, all of 27.11 — the
  session, the fifth sign, the gauge — and 0 of 38 317 in §6's.
- **On the ten records the server has written,** each read again by §6's program: the two of 27.11 lose «2026-11-26» and their
  fifth sign turns from unread to red; the other eight are equal in every field.
- **Every other output equal:** 105 presses at random minutes of the last five weeks by both programs, record, brief and money
  lines whole: three differ, all of 27.11 after 09:00Z, in the ETF, the market count and the hunter's line, and nowhere else.
- **The calendar against the exchanges' own page** (nyse.com, hours and calendars, read 25.12.2026): 29 closures of 29 for 2026,
  2027 and 2028, and no other weekday.
- Seventeen mutations, each turning section AF red — among them the holiday counted a session, the age without its holiday, one
  day more and one less, Good Friday a Thursday, no shift from a Saturday or a Sunday, a New Year's Day kept on 31 December.
- The selftest of the base and of the patched tree under Python 3.12 and 3.13: G1 and G2. The program before TZ-101 passes its
  own selftest with this delivery's documents too, so no order of the uploads and the merge breaks one.
- R1's command on both programs.
- `kit open TZ-102` and `kit stage TZ-102` on a fresh clone of this delivery's final tree, then V2 to V4 there; `kit caps` on this
  file; `kit grow` on the methodology and the map.
