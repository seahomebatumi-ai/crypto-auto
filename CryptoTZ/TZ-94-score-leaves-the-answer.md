# TZ-94 — the system's record leaves the answer for its own channel

**Contract:** v35 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-94-score-leaves-the-answer.md`
**Report:** `CryptoReports/TZ-94-score-leaves-the-answer-report.md`
**Class:** branch TZ (contract §8) — it authorises two repository files besides its report.
**Branch:** `claude/tz-94-score-leaves-the-answer`
**Host:** any checkout with Python 3.11 or later — no step reads a host machine; the deployer installs the merge.
**Model:** Sonnet 5.5 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs
the checks and judges nothing.
**Base:** `main` at `fd35e2d` with this delivery's uploads — the map and the methodology at `2026-12-04-b`; neither of
the patch's two files moves with them, and the selftest passes on both methodology revisions (§8).
**Rests on:** map §10 row «The answer prints the system's past trades»; methodology `2026-12-04-b` §2 («`# СЧЁТ
СИСТЕМЫ` closes the answer only while the brief carries `SCORE` lines»); contract §8 and §7b item 2; inv. 21, 38, 55.
**Previous TZ:** TZ-93, merged at `02db2e3`.
**Trigger:** `EXECUTE TZ-94`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-04-b.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-04-b.**` |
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
| `vps/press.py` | 2163 | `03258ba1010ac5ade5ec21781eabac40` | equal — §6's patch is written against these bytes |
| `vps/selftest.py` | 7105 | `eed1ed3fa8cd40bd97a4f9a47ccf831f` | equal — the same |

The map itself: 2783 lines, MD5 `25f0e4f84ccb0aca093790007a796ec7` — reported, not enforced.

---

## 1. Goal and scope

**The owner's decision of 04.12.2026:** the answer of «Анализ рынка» carries the trades of the moment he presses, and
the system's own record stays inside the system. Its channel already exists: the scorecard's daily alert carries the
record and, since TZ-91, the count «закрыто N из 100 нужных для проверки», and it is sent on every day a trade enters,
scales, exits or closes — so the hundredth close reaches him the day it happens. A section that repeats it costs a
press and decides nothing (the CANON's value gate).

- **`vps/press.py`** — `brief()` no longer writes the `## SCORE` block; `check()` drops `СЧЁТ СИСТЕМЫ` from its
  print-as-given blocks and gains one check, «СЧЁТ СИСТЕМЫ stays out of the answer»: no heading line of the answer
  names it. `score_block()` and `rec["score"]` are unchanged — the press record keeps the lines for the audit.
- **`vps/selftest.py`** — section AF: the fixture's composed answer carries no score section; the brief's heading
  check drops `## SCORE` and gains «the brief carries no SCORE block»; the check mutation «the score altered» becomes
  «a score section printed», which the new check must fail.

### Files to Create
None.

### Files to Modify
`vps/press.py`, `vps/selftest.py`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
Nothing. No unit, timer or service is started, stopped, enabled or installed (item 15).

### Not touched
`vps/score.py` and its alert, the methodology, the map, the contract, the kit, every unit, `analyst/**`, every other
file of `vps/`, `index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline: `selftest: sections 38 checks 1208 failed 0 empty 0`, `section AF: checks 161 failed 0` | the Architect's runs of `fd35e2d` under Python 3.11, 3.12 and 3.13 |
| G2 | After it: the same two lines — `checks 1208`, `section AF: checks 161` — every section's line equal to G1's log | the Architect's runs of the patched tree under 3.11, 3.12 and 3.13, with the methodology at `2026-12-04-a` and at `2026-12-04-b`: AF trades one heading check for one absence check and one mutation for another; 3 of 3 mutations of the patch turned it red (§8) |
| G3 | Registers nothing; **the reading:** the first press after the merge — no `## SCORE` in its brief and no score section in its answer | a reading, the Architect's from the repository |

---

## 3. Run order

1. **`kit open TZ-94`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **`kit stage TZ-94`**, then V1–V3 (§4), then a commit with §7's message.
4. Push: `git push -u origin claude/tz-94-score-leaves-the-answer`.
5. A pull request titled `TZ-94: vps — the system's record leaves the answer for the daily alert`, its body naming this
   TZ — or contract §8's fallback.
6. `kit usage TZ-94`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-94`; the report to
   `main` by `git push origin HEAD:main`; `kit clean TZ-94`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-94` — PASS, the two files of §6's second table at their lines and SHA-256.
- **V2.** `kit log pycompile -- python3 -m py_compile vps/press.py vps/selftest.py` — exit 0.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then `kit log sections --sh -- "diff <(grep
  '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"` — exit 0, no line.
- **V4.** `git status --porcelain --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).

---

## 5. Parameters

The check's new line — `СЧЁТ СИСТЕМЫ stays out of the answer`: false where a line of the answer starts `# ` and names
«СЧЁТ СИСТЕМЫ» · the brief — every block as before but `## SCORE` · `rec["score"]` — written to the press record as
before, read by no model.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-94-score-leaves-the-answer.patch` | 5320 | `fabd3f018bdacbac9edd32a42b28db16c8398174ac28132cc6ed1f008893b6d9` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/press.py` | 2166 | `9215c434e70448e6c7358f11f56754de85290f56c0f54c80c08020f2007fddc8` |
| `vps/selftest.py` | 7108 | `f05b6f3968c387b5ac29241597799f21254126e7691694ae41e7d25c8fa39a05` |

---

## 7. Commit Message

```
TZ-94: vps — the system's record leaves the answer for the daily alert
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- The selftest of `fd35e2d` and of the patched tree under Python 3.11, 3.12 and 3.13, with the methodology at
  `2026-12-04-a` and at `2026-12-04-b`: G1 and G2 on every one.
- Three mutations, each turning G2 red: the brief's `## SCORE` block restored; the new check made always true; the
  `СЧЁТ СИСТЕМЫ` print-as-given block restored.
- `kit stage TZ-94` on a fresh clone of this delivery's tree at `fd35e2d` with the map, the methodology, this file and
  its patch committed, then V2 and V3 there; `kit caps` on this file; `kit grow` on the methodology and the map.
- `vps/score.py`'s alert carries the count since TZ-91 and is sent on every day with an entry, a scale, an exit or a
  close.
