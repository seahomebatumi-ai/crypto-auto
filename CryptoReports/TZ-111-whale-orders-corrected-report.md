# Implementation Report — TZ-111

`kit ready`: `previous TZ-110 NOT MERGED: origin/claude/tz-110-whale-orders` — expected by this TZ; nothing here is built
on that branch.

## Status

COMPLETED.

## Inbound Filing

None.

## Scope Executed

Branch TZ (contract §8). §6's patch applied by `kit stage` to `vps/paper.py`, `vps/whales.py`, `vps/selftest.py`, no hand
edit. Baseline, V1–V6, the push, the runner, the pull request, and pull request #95 closed without a merge.

## Files Created

None besides this report.

## Files Modified

`vps/paper.py`, `vps/selftest.py`, `vps/whales.py`.

## Files Renamed

None.

## Files Deleted

None.

## Implementation Summary

The code is the Architect's patch: TZ-110's change, a selftest whose audit hook refuses writes outside the temporary
directory, and every followed whale shown alike.

## Validation

- `kit open TZ-111`: `ready: PASS detached HEAD a4bf013 = origin/main · tracked tree clean · clone complete`,
  `number: PASS`, `fingerprint: PASS`, `host: PASS the VPS`,
  `open: PASS CryptoTZ/TZ-111-whale-orders-corrected.md · shipped 1 file(s)`.
- **G1, baseline, held:** `selftest: sections 46 checks 1817 failed 0 empty 0`
  (log `selftest-base`, exit 0, SHA-256 `3734e830f690e415d3a8e69bfbb57c2a2c5d3773e5c7db2e2d4452a9b9835119`).
- **V1:** `stage: PASS branch claude/tz-111-whale-orders-corrected · 3 file(s) staged = manifest`.
- **V2:** `log: syntax exit 0 lines 0` (`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).
- **V3 / G2, held:** log `selftest` exit 0 (`2a1e04f8b2652ee5f8d9de9275134ff5d3ffed466d57736d4739788e49f798de`):
  `selftest: sections 47 checks 1873 failed 0 empty 0`, `install: test passed`. No line `a test writes on the host`.
- Section diff: log `sections` exit 1 (`0eecd40c584b637f27570aff95d04807a27d614f1f0d94bf60b90af7b6b44bb4`), four sections
  only: W 173 → 177, AK 22 → 36, AL 59 → 83, AU new with 14, each `failed 0`.
- **V4 / G4, held,** read at once after V3, at 22:57:45 UTC: `view: 1 0xa5fd..15ff 2 0x8fc7..b0f7`.
  `view.json` still carried the modification time 22:54:34, earlier than V3's run.
- **V5 / G3, held:** under `## CI Execution`.
- **V6:** `units: PASS 33 crypto unit(s) read · none transient`; `git status --porcelain --untracked-files=no` after
  the commit: 0 lines.
- `kit close`: `secrets: PASS files 118 scanned · values 11 · 0 value hits · 1 pattern warning(s)`; the warning is the
  token patterns in `vps/selftest.py` that §4 foresees.

## Test Results

Selftest 1817 → 1873 checks, 0 failed (local, this host). Runner: 14 steps, 1 360 064 checks, success.

## Deviations

1. The session started in `/root/crypto-auto`, whose `main` is stale and cannot fast-forward over an untracked file; the
   work ran in a new linked worktree `.claude/worktrees/tz-111`, detached at `origin/main` (contract §4a step 1).
2. Two reads of the live host beyond §1's list, both directory listings that wrote nothing: `ls -la` of
   `/var/spool/crypto-auto`, `copy/` and `copy/outbox` before V3 (the outbox was empty), and `ls -l` of `view.json`
   with V4.
3. The map was read partly outside `kit map`: `kit map` answered `row:Hyperliquid's large accounts is not in the map`,
   so the two §10 rows of `**Rests on:**` were printed by line number; map §0's gate paragraph was printed by `sed`.
4. The contract was read from `origin/main` as one saved output, not in §4a step 2's three calls.
5. The `gh pr close 95` comment is §3 step 6's sentence followed by the session's attribution footer.
6. The implementation commit carries a `Co-Authored-By` trailer after §7's message, as the previous TZ's did.

## Pre-existing Issues

- `/root/crypto-auto` stands at `93dd62c`, far behind `origin/main`, with an untracked `.claude/settings.json`
  (`permissions.defaultMode: auto`) where the repository's file holds `"autoMemoryEnabled": false`. A fast-forward
  there aborts on it (TZ-110 reported the same). This session wrote no memory.

## Remaining Risks

- **The merge must land before 16.01.2027 12:51 UTC** (the TZ's §5): a restore after that is not made.
- Until the merge is installed, the deployer's test of a `vps/` tree runs `main`'s selftest, which deletes a notice
  waiting in the copy outbox.
- By Python's design an audit hook sees its own interpreter only, not a child process. The session did not check
  whether any test starts a child that writes.

## Commit

Pushed on `claude/tz-111-whale-orders-corrected`: `e57045274ab20cc3c9926be4e53b7faf7e277d1d`, «TZ-111: vps — a whale's
TWAP orders and his whole account; a selftest that writes nothing on the host»; the three `vps/` files, 985 insertions,
220 deletions.

## Pull Request

https://github.com/seahomebatumi-ai/crypto-auto/pull/96 — its body says it replaces #95.
#95: `closed merged=false`; its branch is left as it stands.

## CI Execution

`Bench gate`, runner, run `53212826980`, push of `e570452`: **success**, job `bench`, all 14 steps. Counts off
`gh run view --log`: 109 · 130 · 372 · 74 · 255 708 · 3 424 · 774 130 · 24 692 · 24 598 · 36 078 · 19 605 · 220 598 ·
40 · 506, as map §0 lists them. Logs `ci-impl`
(`b44492f6c0c7ef526ccb292f35e47e254bbb08abeec6903b334a717ffbcdb798`) and `ci-impl-full` (`2fb3278d757f0470c6ffc68004b088986d9fa4f79c9ca1570005a92f46d17946`). No CI step executes
`vps/selftest.py`: its runs are this host's.

## Final Repository State

Branch `claude/tz-111-whale-orders-corrected` pushed at `e570452`, pull request #96. **NOT IN EFFECT UNTIL MERGED.**

## Fingerprints

Measured on `origin/main` at `a4bf013`, before the patch.

```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2027-01-02-a.**`
fingerprint: anchor direction engine     map line 56 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 57 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 58 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 59 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 60 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 61 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 4225 babd6bf61e881a4862b636e9e5f67d16 = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added vps/paper.py 1986 0ac2c1550333e7e85cd799c03dce9ab1 = header
fingerprint: added vps/whales.py 1656 86c6687523231ca120cc0dcb685f0f84 = header
fingerprint: added vps/selftest.py 9783 d304fc930601f45c83f838430fa57427 = header
fingerprint: map 2758 lines md5 2f44d98dd9928c8564d0951b9d076a43 revision 2027-01-02-a
fingerprint: PASS revision 2027-01-02-a · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 2f44d98d
```

## Tokens

```
usage: selector tz TZ-111 · sessions 1 · records 649 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-sonnet-5-6 calls 23 input 46 cache_creation 78640 cache_read 2110794 output 9485
usage: PASS calls 23 (main chain 23) input 46 cache_creation 78640 cache_read 2110794 output 9485 · peak context 117039 · 2027-01-01T22:55:04.141Z to 2027-01-01T22:59:43.481Z
```
