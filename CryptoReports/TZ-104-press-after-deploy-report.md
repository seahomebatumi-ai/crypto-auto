# Implementation Report — TZ-104

## Status
COMPLETED

## Inbound Filing
None.

## Scope Executed
Branch TZ. `kit open`, G1, `kit stage`, V1–V3, commit, V4, push, pull request. No unit was started, stopped or installed, no analysis was started, no message was sent.

## Files Created
None.

## Files Modified
`vps/common.py`, `vps/press.py`, `vps/run.py`, `vps/selftest.py`, all by §6's patch.

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
§6's patch applied by `kit stage`; no hand edit.

## Validation
- `kit open`: `self: PASS`, `ready: PASS` (previous TZ-103 merged, 0 branches ahead), `number: PASS`, `fingerprint: PASS`, `open: PASS`; shipped patch 16478 bytes, `ea3e2bc199bda9cf = manifest`.
- G1: `selftest: sections 41 checks 1439 failed 0 empty 0`, exit 0; `selftest-base.log` `f4c66106360aa32c3b03bb80b3be6b2657c10d9e86f79597367688e687af6e76`.
- V1: `stage: PASS branch claude/tz-104-press-after-deploy · 4 file(s) staged = manifest`; `vps/common.py` 501 lines `1b0533c1dd256472`, `vps/press.py` 2309 lines `2c8a7f321a87820f`, `vps/run.py` 648 lines `056f4f48997d1233`, `vps/selftest.py` 8216 lines `0a5655f1122564f9`, all `= manifest`.
- V2: `syntax` exit 0, 0 lines; `vps/__pycache__` removed.
- V3 / G2: `selftest: sections 42 checks 1450 failed 0 empty 0`, exit 0; `selftest.log` `6001c47541367eebdc7294807890df4fb8c61d726335c68dc5d9a0d099074b59`. `sections.log` `bfbe7563b514cf81d500cccf8498faf1febf35e84adb02e98f42ed34ba47011d`, exit 1 (`diff`'s own):

```
32c32
< section AF: checks 208 failed 0
---
> section AF: checks 210 failed 0
40c40
< section AN: checks 25 failed 0
---
> section AN: checks 27 failed 0
41a42
> section AP: checks 7 failed 0
```

- V4: `git status --porcelain --untracked-files=no` after the commit, 0 lines.
- `kit units`: `units: PASS 26 crypto unit(s) read · none transient`.
- Beyond the TZ, read in the repository's code and not on the host: the run unit can read the marker. `vps/install.sh` makes `/var/lib/crypto-auto` `0750 cryptoauto:cryptoauto`, `vps/deploy.sh` writes the marker `0644`, and `vps/units/crypto-run.service` carries `SupplementaryGroups=cryptoauto`.

## Test Results
The selftest figures above are local runs under Python 3.12.3.

## Deviations
- Before `kit open`, `git show` printed the shipped patch, which §15's reading rules say is never opened. Nothing in it was edited; the code reached the branch by `kit stage` alone.
- The commit message is §7's line followed by a blank line and `Co-Authored-By: Claude Code <noreply@anthropic.com>`, the harness's attribution; the pull-request body carries the harness's attribution line too.
- The work ran in a new linked worktree, `.claude/worktrees/tz-104`, detached at `origin/main` (§4a step 1). The fast-forward in `/root/crypto-auto` was refused over its untracked `.claude/settings.json`; no file there was changed.

## Pre-existing Issues
- As TZ-103's report states: the main checkout `/root/crypto-auto` is at `93dd62c`, far behind `origin/main` (1069 commits at this session's start), with an untracked `.claude/`.
- That checkout's untracked `.claude/settings.json` does not hold `"autoMemoryEnabled": false` (§2). This session started there and the harness offered it a memory directory; the directory was empty and nothing was written to it.
- `kit usage` again found no transcripts (see `## Tokens`). This session runs with `CLAUDE_CONFIG_DIR=/root/.claude-diva`. That the kit looks elsewhere is an inference: the kit was not read.

## Remaining Risks
- As §5 states, the installed `run.py` has no guard until the deployer's tick after the merge: no press for five minutes after it.
- A merge landing between a run's tree reset and the session's own pull is still unseen (map §10).
- While the deployer refuses a tree, every press is refused (§1's stated behaviour).
- The token figures and the serving model of this run are not measured.

## Commit
Implementation commit `3a2253596bc23b8261915c27f447434bd026be0f` on `claude/tz-104-press-after-deploy`, pushed: `TZ-104: vps — no press until main's vps tree is installed; calendar days for a distance; liquidations compare dollars`; four files, 128 insertions, 4 deletions.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/89

## CI Execution
`Bench gate` on the implementation commit: run `52241003003` (push) success, run `52241025124` (pull_request) success. No CI step executes `vps/selftest.py`.

## Final Repository State
The pushed branch `claude/tz-104-press-after-deploy`, pull request #89 open. NOT IN EFFECT UNTIL MERGED.

## Fingerprints
```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-28-b.**`
fingerprint: anchor direction engine     map line 55 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 56 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 57 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 58 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 59 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 60 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 4018 6af774367ca4cb8db1ed90bf10746aae = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added ANALYST-INSTRUCTIONS.md 2031 58288a3f8c12776ed4fedd5b06a6fbb4 = header
fingerprint: added vps/common.py 497 136983df31e4f3024a6756cb20c22e8f = header
fingerprint: added vps/press.py 2309 7485d398826a1a85d1367fd387d6224e = header
fingerprint: added vps/run.py 626 c5f866bffcefb74aa9d4a86b7faeaeaf = header
fingerprint: added vps/selftest.py 8118 969cce3ffaee0b6637635dde727717f9 = header
fingerprint: map 2803 lines md5 0cf996dd6f2e8581d4e4f554202195d7 revision 2026-12-28-b
fingerprint: PASS revision 2026-12-28-b · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 0cf996dd
```

## Tokens
```
usage: transcripts 0 file(s) under no project directory
usage: selector tz TZ-104 · sessions 0 · records 0 · unreadable lines 0 · subagent calls of no trigger 0
usage: FAIL no assistant usage matches -- the measurement is absent, and the report says so
```
