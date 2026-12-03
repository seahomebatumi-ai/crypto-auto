# Implementation Report — TZ-91

## Status
COMPLETED.

## Inbound Filing
None. `CryptoTZ/TZ-91-hunt-where-a-card-stands.md` and `CryptoTZ/TZ-91-hunt-where-a-card-stands.patch` arrived on
`origin/main` at `2fd7c6e` under their canonical names; `kit number` PASS, no `git mv`.

## Scope Executed
**Branch TZ** (contract §8) — three repository files besides its report. §6's patch applied by `kit stage` and nothing
else; no file created, none deleted, nothing done on the VPS (no unit, timer or service started, stopped, enabled or
installed — item 15), and nothing outside §1's three paths touched.

## Files Created
None.

## Files Modified
| Path | Lines after | SHA-256 after | = §6 manifest |
|---|---:|---|---|
| `vps/press.py` | 2163 | `858a43704e9899fd` | yes |
| `vps/score.py` | 957 | `359af9e9c6415d97` | yes |
| `vps/selftest.py` | 6757 | `0dd8d0f509c73972` | yes |

`git diff --stat 2fd7c6e 8eb3b0e`: 3 files changed, 72 insertions(+), 19 deletions(-) — `vps/press.py` 48,
`vps/score.py` 6, `vps/selftest.py` 37.

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
The patch was applied by `kit stage TZ-91` and not edited; the session judged nothing in it. What it carries, per §1:

- **`vps/press.py`** — `can_card(state)`: true for a flat state or one whose entry is due, false for a hold, an exit,
  `short-history`, `unread` and no state. `hunter_prompt()`: «Turnover order» and «Movers, list» take only the list
  rows `can_card` admits, the movers still measured from the whole list's median; every other line unchanged.
  `state_view(…, search=None)`: with `search`, a `coins` lane is named unread only for a coin in it.
  `state_items(…, search_bases=None)`: item 91's discovery shortfall and its `coins` lanes read under another text
  count only `search_bases`, labelled «Turnover order coins without this run's discovery search»; item 104 and item 99
  unchanged. `main()`'s `state` mode passes both, from the record's `states`, BTC left out as before. `score_block()`'s
  «Итог» line reads the gate's count from `score.GATE_N`.
- **`vps/score.py`** — `GATE_N = 100`, and `T_SCORE` reads «закрыто **N** из 100 нужных для проверки».
- **`vps/selftest.py`** — section AF's eight new checks: the fixture's «Turnover order» without CCC, the hold; a unit
  world where the hold and the exit move most; `can_card`'s cases; item 91 and the view scoped; the `state` command end
  to end; the alert's count; and the score line's registered text (contract §7b item 2).

Nothing was implemented, widened or corrected beyond the patch (§6, §14).

## Validation
All four items ran; none was skipped and none failed.

| Item | Command | Result |
|---|---|---|
| open | `kit open TZ-91` | PASS — ready, number, fingerprint, shipped bytes; no FAIL, no host block (`Host: any checkout`) |
| G1 | `kit log selftest-base -- python3 vps/selftest.py` | exit 0 · `selftest: sections 38 checks 1185 failed 0 empty 0` · `section AF: checks 153 failed 0` — equal to G1 |
| V1 | `kit stage TZ-91` | PASS — branch `claude/tz-91-hunt-where-a-card-stands` from `origin/main`, 3 file(s) staged = manifest, all three at their §6 lines and SHA-256 |
| V2 | `kit log pycompile -- python3 -m py_compile vps/press.py vps/score.py vps/selftest.py` | exit 0, 0 lines |
| V3a | `kit log selftest -- python3 vps/selftest.py` | exit 0 · `selftest: sections 38 checks 1193 failed 0 empty 0` · `section AF: checks 161 failed 0` — equal to G2 |
| V3b | `kit log sections --sh -- "diff <(grep '^section ' …selftest-base.log \| grep -v '^section AF:') <(grep '^section ' …selftest.log \| grep -v '^section AF:')"` | exit 0, no line — every other section's line equal to G1's log |
| V4 | `git status --porcelain --untracked-files=no` after the commit | no line |

**G2's delta is the measured one:** 1193 − 1185 = 8 checks, and `section AF` 161 − 153 = 8 — every new check in AF and
no other section's count moved (V3b).

Logs, by name and SHA-256 (not pasted, §10):

| Log | SHA-256 |
|---|---|
| `selftest-base.log` | `3b0993deb6a6db3c1d691b00fb326e6cf0847787dac99dbc8b09b488bec44b45` |
| `pycompile.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty) |
| `selftest.log` | `016732f7fae9dc289320f65a58956d5012eeb51ca35df312958ae974a2f00e8b` |
| `sections.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty) |

G3 registers nothing and was not read by this session: the reading — the first press after the merge, its prompt's
«Turnover order», each hunt record's searches and its `usage.json`'s turns and `cost_usd` — is the Architect's from the
repository, per §2 of the TZ.

`kit units`: `PASS 22 crypto unit(s) read · none transient` — this session started no unit (item 15).

## Test Results
`selftest` baseline → patched, both local, both exit 0:

| | sections | checks | failed | empty | section AF |
|---|---:|---:|---:|---:|---|
| `2fd7c6e` (G1) | 38 | 1185 | 0 | 0 | `checks 153 failed 0` |
| `8eb3b0e` (G2) | 38 | 1193 | 0 | 0 | `checks 161 failed 0` |

Python of the runs: `python3` as installed on this checkout. No validator passed with no data — every section's count is
non-zero and `empty 0` (inv. 22).

## Deviations
- **Model.** The header names `Sonnet 5.5 · medium`; `kit usage` records `claude-opus-5` for this session's 21 calls.
  The session applied §6's patch and judged nothing in it (§15: a model other than the header's is stated here).
- No other deviation. No `KIT DEFECT`: every block exited 0 or 1 by its own rule, none exited 3. No earlier TZ was in
  this session's context.

## Pre-existing Issues
- **`kit close`'s one secrets warning is pre-existing and not this patch's.**
  `secrets: WARN review origin/claude/tz-91-hunt-where-a-card-stands:vps/selftest.py: 7 anthropic key pattern(s)`,
  beside `secrets: PASS files 39 scanned · values 11 · 0 value hits · 1 pattern warning(s)` — no credential value hit.
  The seven matches are the suite's own fixture strings: `git show 2fd7c6e:vps/selftest.py | grep -c` gives 7 and
  `git show 8eb3b0e:vps/selftest.py | grep -c` gives 7, and `git diff 2fd7c6e 8eb3b0e -- vps/selftest.py` has no added
  or removed line matching the pattern. Not acted on (§12, §6).

Every file of the map's `## 0` table measured equal to the map — `index.html` 3799 / `4e71da9b…`,
`main.py` 518 / `0e3ead8c…`, `catalysts.json` 17 / `f9b2dd4a…`, `bench/exhaustion-calibration.txt` 175 / `3b8730b2…`
— 4 measured, 0 differ, and all three files the TZ's gate adds equal to the header's `equal` rows.

`/tmp/kit/` holds logs of earlier sessions' TZs beside this one's four; they are outside the repository and nothing was
removed (§13 — no sweep).

## Remaining Risks
- **The reading is still open.** G3 is three presses after the merge, read by the Architect: this session proves the
  code arrived as written and that the suite is green, not that the hunt's cost fell. The map's row «The run spends its
  account on reading» stays open until those three presses are read.
- **Nothing is live until the deployer installs the merge** (item 15): the next press runs this code only after `main`
  carries it and the deployer fast-forwards.
- The patched `state` mode and `hunter_prompt()` were exercised by section AF's fixtures alone; no press ran in this
  session, and none could — a session fetch stands behind no product fact (item 9).

## Commit
Implementation commit, on the branch, pushed: `8eb3b0e729f3669cb82531c70023778f7ef84fc4`

```
TZ-91: vps — the hunt searches where a card can stand; the gate's count in every score line
```

Contents: `vps/press.py`, `vps/score.py`, `vps/selftest.py` — the three files `kit stage` wrote from §6's patch, and
nothing else (V4: tree clean after it).

Report commit: message `TZ-91: report`, contents `CryptoReports/TZ-91-hunt-where-a-card-stands-report.md` alone.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/76 — `claude/tz-91-hunt-where-a-card-stands` → `main`, titled
`TZ-91: vps — the hunt searches where a card can stand; the gate's count in every score line`, its body naming this TZ.

## CI Execution
Ran on a GitHub runner, on the branch, both read by `gh`:

| Run | Workflow | Event | Conclusion |
|---|---|---|---|
| `47117290378` | Bench gate (`bench.yml`) | `push` | **success** |
| `47117329022` | Bench gate (`bench.yml`) | `pull_request` | **success** |

Did not run, and why: `main.yml` — its `paths` allow-list is the two literals `main.py` and
`.github/workflows/main.yml`, neither in this change, and its `branches` is `[ main ]`; `calib.yml` — its `paths` are
`bench/exhaustion_calib.py` and `.github/workflows/calib.yml`, neither in this change; `backtest_bench.yml` and
`journal.yml` — `workflow_dispatch`/`schedule`, not triggered by a push.

**No CI step executes `vps/selftest.py`** (TZ §4): V3 ran locally in this session, and no runner ran it. The
`main.yml` allow-list was read from the workflow and confirmed still an allow-list before the report's push (§8).

## Final Repository State
Pushed branch `claude/tz-91-hunt-where-a-card-stands` at `8eb3b0e`, carrying exactly the implementation commit above;
its three files at the §6 manifest's lines and SHA-256. The fingerprints below were taken against the session's
checkout at `2fd7c6e` (detached `HEAD` at `origin/main`; `main` is held by the worktree at `/root/crypto-auto`).

**NOT IN EFFECT UNTIL MERGED.**

## Fingerprints
`kit fingerprint`'s lines, inside `kit open TZ-91` against `origin/main` after fetching:

```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-03-b.**`
fingerprint: anchor direction engine     map line 52 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 53 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 54 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 55 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 56 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 57 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 3799 4e71da9badca3ccae85b656fdc3773e8 = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added vps/press.py 2147 3dfe97d25d2257d3f0f49eb68ee0b16d = header
fingerprint: added vps/score.py 953 d3f415cea41bb0526673ca9522500730 = header
fingerprint: added vps/selftest.py 6724 b0111a220e81bda3d6e3d56997cbc826 = header
fingerprint: map 2781 lines md5 464c2616c95e3ad23f7285c2f411ad52 revision 2026-12-03-b
fingerprint: PASS revision 2026-12-03-b · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 464c2616
```

Contract: v35, the header's `**Contract:**` line, matched. Kit: SHA-256 `3716dc4b6b98de30…` = the pin of contract v35.

## Tokens
`kit usage TZ-91`, measured before this report was written:

```
usage: transcripts 1 file(s) under /root/.claude-sea/projects/-root-crypto-auto--claude-worktrees-bridge-cse-01KgRjguWDuDcrkn1AB9R1MU
usage: selector tz TZ-91 · sessions 1 · records 186 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-opus-5 calls 21 input 42 cache_creation 113460 cache_read 1919925 output 7689
usage: PASS calls 21 (main chain 21) input 42 cache_creation 113460 cache_read 1919925 output 7689 · peak context 113462 · 2026-12-03T13:33:17.167Z to 2026-12-03T13:35:35.238Z
```
