# Implementation Report — TZ-106

## Status
COMPLETED. NOT IN EFFECT UNTIL MERGED. The previous TZ's branch is merged (`previous TZ-105 merged · 0 branch(es) ahead`).

## Inbound Filing
None.

## Scope Executed
Branch TZ (§8): the five files of §6, applied by `kit stage`, and on the VPS §1's copy at `/run/tz106-vps` and R1's one transient unit. No persistent unit was started, enabled or installed, and the session ran no program that sends a message.

## Files Created
- `vps/alarm.py`
- `vps/units/crypto-alarm.service`

## Files Modified
- `vps/manifest`
- `vps/press.py`
- `vps/selftest.py`

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
The shipped patch and nothing else; no hand edit. `git show --stat`: 5 files changed, 1263 insertions(+), 21 deletions(-).

## Validation
- open: `ready: PASS detached HEAD 6633ea8 = origin/main · tracked tree clean · clone complete · previous TZ-105 merged · 0 branch(es) ahead` · `number: PASS` · `fingerprint: PASS revision 2026-12-30-c · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 244367de` · `host: PASS the VPS` · `open: PASS CryptoTZ/TZ-106-incident-watch.md · shipped 1 file(s)`
- V1: `stage: PASS branch claude/tz-106-incident-watch · 5 file(s) staged = manifest`
- V2: `syntax` exit 0, 0 lines, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`; `vps/__pycache__` removed.
- V3: see Test Results.
- V4: `unit-verify` exit 0, 0 lines, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- V5 (R1, G3): met. Exit 0, `open=1`, `history=298`, TAO price and hourly move read, under `MemoryMax=128M`. `alarm-probe` SHA-256 `da49f34949c6abaab4d2b89af32d96c28647abdc3de794e4b437f34ef15221ad`, in full:

```
Running as unit: crypto-tz106-probe.service
alarm: stream open
alarm: channel HTTP 200
alarm-probe: open=1 lines=0 judged=0 history=298 newest=2026-12-30T15:40:21Z judged=15 channel: HTTP 200, post 380; TAO price and hourly move 156.07 0.74%
Finished with result: success
Main processes terminated with: code=exited/status=0
Service runtime: 1min 2.384s
CPU time consumed: 518ms
Memory peak: 852.0K
Memory swap peak: 0B
```

- G4 (a reading): `lines=0` in the probe's 60 s; the channel answered the VPS, `HTTP 200, post 380`.
- The copy at `/run/tz106-vps` was removed; `ls` found no such path.
- V6: `units: PASS 26 crypto unit(s) read · none transient`; `git status --porcelain --untracked-files=no` after the commit printed no line.
- `kit close`, `secrets`: `PASS files 105 scanned · values 11 · 0 value hits · 1 pattern warning(s)`; the warning is the one §4 names, key patterns in `vps/selftest.py`.

## Test Results
- G1, base: `selftest: sections 43 checks 1513 failed 0 empty 0`, exit 0. `selftest-base` SHA-256 `fb00ba54b7f667e77811f45e485a32028e6c742c33bdadd4db5b7af16f796594`.
- G2, patched: `selftest: sections 44 checks 1627 failed 0 empty 0`, exit 0. `selftest` SHA-256 `ff2d7bdd252e5ae74ef98540b6db8d286ef65f28d418d5819255511fe20b2f6c`.
- V3's `diff` of the section lines, exit 1, no other line:

```
32c32
< section AF: checks 213 failed 0
---
> section AF: checks 215 failed 0
35c35
< section AI: checks 23 failed 0
---
> section AI: checks 25 failed 0
43a44
> section AR: checks 110 failed 0
```

Both runs were local, on the VPS.

## Deviations
- The commit message is §7's line, a blank line and `Co-Authored-By: Claude Code <noreply@anthropic.com>`, the harness's attribution, as in TZ-105; the pull-request body carries the harness's attribution line too.
- The work ran in a new linked worktree, `.claude/worktrees/tz-106`, detached at `origin/main` (§4a step 1). The fast-forward in `/root/crypto-auto` was refused over its untracked `.claude/settings.json`; no file there was changed.
- §4a step 2 was met late: the output limit cut part of this file (§1's end, §4, §4b, §7 items 6 and 9) from the first reads, and the session read the cut lines after the pull request was opened. Nothing in them changed a step.
- One selftest call before V3 carried a stray argument, `--none`, with its output discarded. Its result is not used; V3's run, as written, replaced its log.
- One `kit map` call used a row name of the TZ cut short by the session and returned `map: FAIL … is not in the map`. Both full names resolve; no TZ reference is defective.

## Pre-existing Issues
- `kit usage` finds no transcript (`## Tokens`), as TZ-105's report records. The session's `CLAUDE_CONFIG_DIR` is `/root/.claude-8j`; the cause was not investigated.
- The checkout `/root/crypto-auto`, where this session started, is at `93dd62c`, and its `.claude/settings.json` is an untracked file holding `permissions.defaultMode: "auto"` and no `autoMemoryEnabled`. The tracked file holds `"autoMemoryEnabled": false` (§2). This session was offered a persistent memory directory, `/root/.claude-8j/projects/-root-crypto-auto/memory/`; it is empty and the session wrote nothing to it. Nothing was changed.

## Remaining Risks
- R1 read no live line: `lines=0`. The stream's open socket and its history are measured; delivery of a new line on the VPS is not.
- R1's `Memory peak: 852.0K` is systemd's line as printed; it is far below what a Python interpreter occupies and was not investigated, so it is no measure of the program's footprint.
- R1 is a 60 s probe: it says nothing about reconnects, silence or a delivered alert.

## Commit
On `claude/tz-106-incident-watch`, pushed: `75853f4` — `TZ-106: vps — the incident watch: hacks, stopped networks and robbed exchanges told within seconds; the futures' table keeps its lines`. Contents: the five files above.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/91 — open, not merged; read as `mergeable_state` `clean`.

## CI Execution
On a GitHub runner, for `75853f4`: `Bench gate`, run 52783424749 (push) — success; run 52783462491 (pull_request) — success. No workflow names `vps/selftest.py` (`grep -c 'vps/selftest'` over `.github/workflows/*.yml`: 0 in each of five), so no runner executed it.

## Final Repository State
`claude/tz-106-incident-watch` is pushed at `75853f4`; pull request #91 is open. NOT IN EFFECT UNTIL MERGED. No transient unit is left.

## Fingerprints
```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-30-c.**`
fingerprint: anchor direction engine     map line 53 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 54 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 55 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 56 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 57 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 58 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 4018 6af774367ca4cb8db1ed90bf10746aae = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added ANALYST-INSTRUCTIONS.md 2029 678a3b11c98f68e95f436a4d13aaa74d = header
fingerprint: added vps/press.py 2536 2d9cd242da99f8f4872703ce8e0b3253 = header
fingerprint: added vps/selftest.py 8459 3f6fefd519b3acb3d701b60109079882 = header
fingerprint: added vps/manifest 16 1b0454e2e3d606c9f28238fc4ae8edff = header
fingerprint: map 2780 lines md5 244367de983b9d12c3d84f2db520ef78 revision 2026-12-30-c
fingerprint: PASS revision 2026-12-30-c · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 244367de
```

## Tokens
```
usage: transcripts 0 file(s) under no project directory
usage: selector tz TZ-106 · sessions 0 · records 0 · unreadable lines 0 · subagent calls of no trigger 0
usage: FAIL no assistant usage matches -- the measurement is absent, and the report says so
```
