# Implementation Report — TZ-103

## Status
COMPLETED

## Inbound Filing
None.

## Scope Executed
Branch TZ. `kit open`, G1, `kit stage`, V1–V3, commit, V4, push, pull request. No unit was started, stopped or installed, no analysis was started, no message was sent.

## Files Created
None.

## Files Modified
`vps/press.py`, `vps/selftest.py`, both by §6's patch.

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
§6's patch applied by `kit stage`; no hand edit.

## Validation
- `kit open`: `self: PASS`, `ready: PASS` (previous TZ-102 merged, 0 branches ahead), `number: PASS`, `fingerprint: PASS`, `open: PASS`; shipped patch 41282 bytes, `e681f4c7f065742f = manifest`.
- G1: `selftest: sections 41 checks 1404 failed 0 empty 0`, exit 0; `selftest-base.log` `07aa5c69b07d42a605198a8e2eda9f4aae091b0ce75d661d6165b862a24cf8af`.
- V1: `stage: PASS branch claude/tz-103-event-figures-by-program · 2 file(s) staged = manifest`; `vps/press.py` 2309 lines `6950f1d8889ba281`, `vps/selftest.py` 8118 lines `0916d23e94199fe4`, both `= manifest`.
- V2: `syntax` exit 0, 0 lines; `vps/__pycache__` removed.
- V3 / G2: `selftest: sections 41 checks 1439 failed 0 empty 0`, exit 0. `sections.log` `2031a237a85e4adc439635dda69c64f7e1fa51c8e74c4ee0e704f779c0eee55d`, exit 1 (`diff`'s own):

```
32c32
< section AF: checks 173 failed 0
---
> section AF: checks 208 failed 0
```

- V4: `git status --porcelain --untracked-files=no` after the commit, 0 lines.
- `kit units`: `units: PASS 26 crypto unit(s) read · none transient`.

## Test Results
The selftest figures above are local runs.

## Deviations
- The commit message is §7's line followed by a blank line and `Co-Authored-By: Claude Code <noreply@anthropic.com>`, the harness's attribution; the pull-request body carries the harness's attribution line too.
- The work ran in a new linked worktree, `.claude/worktrees/tz-103`, detached at `origin/main` (§4a step 1). The fast-forward in `/root/crypto-auto` was refused over its untracked `.claude/settings.json`; nothing there was changed.
- A first `kit open` was run in that stale checkout, which holds no kit: exit 2, `can't open file`. Its output was redirected through an unset `TMPDIR` to `/open103.txt`, a 98-byte file outside the repository. Its removal was refused by the harness's safety check, so the file remains.

## Pre-existing Issues
- As TZ-101's and TZ-102's reports state: the main checkout `/root/crypto-auto` is at `93dd62c`, far behind `origin/main`, with an untracked `.claude/`.
- `kit usage` again found no transcripts (see `## Tokens`). This session runs with `CLAUDE_CONFIG_DIR=/root/.claude-diva`, and `.jsonl` files exist under its `projects/` directory. That the kit looks elsewhere is an inference: the kit was not read.

## Remaining Risks
- The token figures and the serving model of this run are not measured.
- As §5 states, between the methodology's upload and the merge no analysis is to be started: the trader's text names a line the installed program does not print.

## Commit
Implementation commit `5d18a301f28e5ea38015bc08e958b83a8cc372b4` on `claude/tz-103-event-figures-by-program`, pushed: `TZ-103: vps — an event's range, hour and distance and the coverage line are the press's, and check refuses any other`; two files, 222 insertions, 90 deletions.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/88

## CI Execution
`Bench gate` on the implementation commit: run `52186470291` (push) success, run `52186479695` (pull_request) success. No CI step executes `vps/selftest.py`.

## Final Repository State
The pushed branch `claude/tz-103-event-figures-by-program`, pull request #88 open. NOT IN EFFECT UNTIL MERGED.

## Fingerprints
```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-28-a.**`
fingerprint: anchor direction engine     map line 56 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 57 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 58 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 59 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 60 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 61 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 4018 6af774367ca4cb8db1ed90bf10746aae = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added ANALYST-INSTRUCTIONS.md 2031 58288a3f8c12776ed4fedd5b06a6fbb4 = header
fingerprint: added vps/press.py 2270 3bb7596c748be8e8adbb9f36d624fd38 = header
fingerprint: added vps/selftest.py 8025 1071dece8b9e15bbfd08ac2e1a0a7c9a = header
fingerprint: map 2803 lines md5 986c5c51db8cc9d12bd667fa1392186d revision 2026-12-28-a
fingerprint: PASS revision 2026-12-28-a · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 986c5c51
```

## Tokens
```
usage: transcripts 0 file(s) under no project directory
usage: selector tz TZ-103 · sessions 0 · records 0 · unreadable lines 0 · subagent calls of no trigger 0
usage: FAIL no assistant usage matches -- the measurement is absent, and the report says so
```
