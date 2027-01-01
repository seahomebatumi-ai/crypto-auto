# Implementation Report — TZ-110

## Status

COMPLETED.

**Read before merging pull request #95. The shipped patch's selftest writes the live view of the whale feed, and the
session's V3 run did so on this host.** The deployer runs that selftest as root, so the merge would do it again. See
`## Deviations` (1) and `## Remaining Risks`. TZ-110 states that nothing under `/var/spool/crypto-auto/` is written and
no message is sent; neither held.

## Inbound Filing

None.

## Scope Executed

Branch TZ (contract §8). §6's patch applied by `kit stage` to `vps/paper.py`, `vps/whales.py`, `vps/selftest.py`, no hand
edit. V1–V7, R1, R2, the push, the runner, the pull request.

## Files Created

None besides this report.

## Files Modified

`vps/paper.py`, `vps/selftest.py`, `vps/whales.py`.

## Files Renamed

None.

## Files Deleted

None.

## Implementation Summary

The code is the Architect's patch: TWAP slices read beside the plain fills, `startPosition` read at the finest size step,
the one-time restore, and the feed's TWAP messages, whole account, hourly standing and owner's candidates.

## Validation

- `kit open TZ-110`: `ready: PASS detached HEAD 2766230 = origin/main · tracked tree clean · clone complete · previous TZ-109 merged · 0 branch(es) ahead`,
  `number: PASS`, `fingerprint: PASS`, `host: PASS the VPS`, `open: PASS … shipped 1 file(s)`.
- **G1, baseline:** `selftest: sections 46 checks 1817 failed 0 empty 0` (log `selftest-base`, SHA-256 `3734e830…9835119`).
  The exit line was cut from the session's view; `main()` returns 0 on `failed 0 empty 0`.
- **V1:** `stage: PASS branch claude/tz-110-whale-orders · 3 file(s) staged = manifest`.
- **V2:** `log: syntax exit 0 lines 0` (`e3b0c442…7852b855`).
- **V3 / G2:** `log: selftest exit 0` (`aab609b7…3ece5147`): `selftest: sections 46 checks 1857 failed 0 empty 0`,
  `install: test passed`. `log: sections exit 1` (`1901eccc…95a2b56`), exactly three lines differ: W 173 → 177, AK 22 → 35,
  AL 59 → 82, each `failed 0`.
- **V4 / G4:** run twice (Deviations 2).
  - First, log `whales-probe` (`8693f780…bc4ded1`), exit 0: `whales=3 … PASS`: `0x3e68…0cc9`, `0xc9ac…b378` and the
    selftest's `0xaaaa…aaaa`; both picks absent. **G4 not held:** it read the view the V3 run had overwritten.
  - Second, log `whales-probe-2` (`16641192…abb9ad`), exit 0, after the recorder had rewritten the view:
    `0x3e68…0cc9`, `0x8fc7…b0f7`, `0xa5fd…15ff`, `0xc9ac…b378`, each `answered=5 states=13`, `whales=4 … PASS`. **G4 held.**
- **V5 / G5:** log `restore-plan` (`8b6e8f43…1272cc0`), exit 0, 7 min:
  - `0xa5fd…15ff slices=0 complete=yes gaps=0 unread=0 closed=0 open=13 differ=0`
  - `0x8fc7…b0f7 slices=4014 complete=yes gaps=0 unread=0 closed=17 open=2 differ=0`
  - **G5 held.**
- **V6 / G3:** under `## CI Execution`.
- **V7:** `units: PASS 33 crypto unit(s) read · none transient`; `/var/lib/crypto-tz110` absent;
  `git status --porcelain --untracked-files=no` after the commit: 0 lines.

## Test Results

Selftest 1817 → 1857 checks, 0 failed (local, this host). Runner: 14 steps, 1 360 064 checks (the sum of the counts
below), success.

## Deviations

1. **The live host was written, and the owner's bot very probably sent one message.**
   - Section AK's new test calls `paper.service(tmp, tmp)` without redirecting `common.COPY_VIEW`. Run as root (V3), it
     replaced `/var/spool/crypto-auto/copy/view.json` at 20:14:54 UTC with one test pick `0xaaaa…aaaa`, rank 2, and no
     real pick. The file kept its owner `cryptopaper`.
   - The running recorder rewrote the real view at 20:18:18 (`0xa5fd…15ff` rank 1, `0x8fc7…b0f7` rank 2).
   - The running feed (old code) read the test view. `/var/lib/crypto-auto/whales.json` holds an account entry for
     `0xaaaa…aaaa` and `keyboard [1, 2, 2]`. The code stores that value only after `T_HELLO` is sent, so the welcome
     message with «WHALE #1», «WHALE #2», «WHALE #2» and the test button reached the bot's chat at about 20:15 UTC.
     Inferred from state and code; the journal logs no send.
   - By the old code's button loop, «WHALE #2» answers with the real pick, which was inserted first. The entry and the
     extra button stay until `crypto-whales` restarts. The session restarted nothing and edited no state.
2. **R1 was run a second time,** the same command under the log name `whales-probe-2`, because the first read the
   overwritten view. Both are reported above.
3. **One measurement the TZ does not name,** to place the defect without touching the host again: `unshare -m` with empty
   tmpfs over `/var/spool/crypto-auto`, `/var/lib/crypto-auto` and `/var/lib/cryptopaper`, then the selftest of each tree
   from a `git archive` in the scratchpad. Base `2766230`: 1817 checks, 0 failed, **no file written** under the three.
   `35d4c06`: 1857 checks, 0 failed, **`copy/view.json` written** with `0xaaaa…aaaa`. The host view was unchanged by it.
4. The session started in `/root/crypto-auto`, whose `main` stands at `93dd62c`; the work ran in a new linked worktree
   `.claude/worktrees/tz-110`, detached at `origin/main`.
5. The standing decision «The tracked whales are the owner's» has no `kit map` row selector (`is not in the map`); it was
   read from `kit map 10`'s output.
6. The implementation commit carries a `Co-Authored-By` trailer after §7's message, as the previous TZs' commits do.

## Pre-existing Issues

- `/root/crypto-auto` is 1188 commits behind `origin/main` and holds an untracked `.claude/settings.json`
  (`permissions.defaultMode: auto`) where the repository's file holds `"autoMemoryEnabled": false`. A fast-forward there
  aborts on it. A session started there is offered auto memory; this one wrote none.

## Remaining Risks

- **Every deploy of a changed `vps/` tree would overwrite the live view once this is merged:** `deploy.sh` runs
  `install.sh --test`, which runs the selftest as root, unsandboxed.
- **At this merge** (inferred from the code's order, not measured): the deployer writes the test view, then restarts both
  services. The recorder writes its view at the end of its loop body, after `restore_next` and the polls, so the restarted
  feed can read the test view first, take `0xaaaa…aaaa` as a pick and tell the owner about it.
- The fix is the Architect's: section AK's service test needs its view path (and outbox) redirected, as section AL does.
  A correction, or a merge as is, must land before 16.01.2027 12:51 UTC.

## Commit

Pushed on `claude/tz-110-whale-orders`: `35d4c060d5a6d162946386a3e87067dc2748cb16`, «TZ-110: vps — a whale's TWAP orders
and his whole account, in the copy test and in his bot»; the three `vps/` files, 891 insertions, 215 deletions.

## Pull Request

https://github.com/seahomebatumi-ai/crypto-auto/pull/95 — its body states the selftest defect.

## CI Execution

`Bench gate`, runner, run `53195265093`, push of `35d4c06`: **success**, job `bench`, all 14 steps. Counts off
`gh run view --log`: 109 · 130 · 372 · 74 · 255 708 · 3 424 · 774 130 · 24 692 · 24 598 · 36 078 · 19 605 · 220 598 · 40 ·
506, as map §0 lists them. Watch log `ci-impl` (`3244f202…a135a13`). No CI step executes `vps/selftest.py`: its runs are
this host's.

## Final Repository State

Branch `claude/tz-110-whale-orders` pushed at `35d4c06`, pull request #95. **NOT IN EFFECT UNTIL MERGED.**

## Fingerprints

```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2027-01-01-a.**`
fingerprint: anchor direction engine     map line 55 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 56 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 57 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 58 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 59 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 60 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 4225 babd6bf61e881a4862b636e9e5f67d16 = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added vps/paper.py 1986 0ac2c1550333e7e85cd799c03dce9ab1 = header
fingerprint: added vps/whales.py 1656 86c6687523231ca120cc0dcb685f0f84 = header
fingerprint: added vps/selftest.py 9783 d304fc930601f45c83f838430fa57427 = header
fingerprint: map 2760 lines md5 63437e25df5a9dd63db82c54ebb05f8a revision 2027-01-01-a
fingerprint: PASS revision 2027-01-01-a · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 63437e25
```

## Tokens

```
usage: selector tz TZ-110 · sessions 1 · records 417 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-sonnet-5-6 calls 44 input 88 cache_creation 116655 cache_read 5058361 output 25637
usage: PASS calls 44 (main chain 44) input 88 cache_creation 116655 cache_read 5058361 output 25637 · peak context 155054 · 2027-01-01T20:12:53.011Z to 2027-01-01T20:30:44.969Z
```
