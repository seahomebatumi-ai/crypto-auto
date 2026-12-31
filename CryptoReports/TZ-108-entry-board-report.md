# Implementation Report — TZ-108

## Status
COMPLETED

## Inbound Filing
None.

## Scope Executed
Branch TZ. §6's patch on `claude/tz-108-entry-board`, V1–V6, the negative control, the pull request. Nothing on the VPS.

## Files Created
None.

## Files Modified
- `index.html`
- `bench/render_bench.py`

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
`stage` applied `CryptoTZ/TZ-108-entry-board.patch` (42610 bytes, sha256 `50c2f7e5ef565bbf…` = manifest); no hand edit. Result files:
- `bench/render_bench.py`: 1230 lines, sha256 `d23ff2356ede2984…` = manifest
- `index.html`: 4224 lines, sha256 `0daf8bcd4f838c87…` = manifest

## Validation
- `open`: PASS `CryptoTZ/TZ-108-entry-board.md · shipped 1 file(s)`.
- **V1**: `stage: PASS branch claude/tz-108-entry-board · 2 file(s) staged = manifest`.
- **V2**: `syntax` exit 0, 0 lines (log sha256 `e3b0c44298fc1c14…`).
- **V3**: `bench` exit 0 (`4041deb3da61090e…`), `selftest` exit 0 (`04904ee88eb31edd…`).
- **V4**: `closed` exit 0 (`f1dff0e561f255ba…`), 13 lines, each counting 2, run before the commit.
- **V5**: see CI Execution.
- **V6**: `units: PASS 29 crypto unit(s) read · none transient`; `git status --porcelain --untracked-files=no` after the last commit: 0 lines.

## Test Results
| Gate | Result |
|---|---|
| G1 baseline | `123 scenarios, 31540 checks, 0 failures` (`683cb594d62ec357…`); `selftest: sections 45 checks 1673 failed 0 empty 0` |
| G2 | `123 scenarios, 36061 checks, 0 failures`; `the system's layer -- 8 books, 92 entries compared` |
| G3 | `selftest: sections 45 checks 1673 failed 0 empty 0`, the same log hash as the baseline |
| G4 | run `52940370526`: success, 14 of 14 bench steps |
| G5 | local exit 1, `36061 checks, 506 failures` (`d7140f1d83e49dbe…`); runner red at the render step, then green after the revert |

G4's per-step counts, read off the runner's log (`eff803ca1bfb5353…`): 109 · 130 · 372 · 74 · 255708 · 3424 · 774130 · 24692 · 24598 · **36061** · 19605 · 220598 · 40 · 506. All but step 10 equal map §0's.

## Deviations
- **Linked worktree.** In `/root/crypto-auto`, `git merge --ff-only origin/main` aborted: the untracked `.claude/settings.json` there would be overwritten. That file was neither moved nor edited, and that checkout stays at `93dd62c`. The run used `.claude/worktrees/tz-108`, detached at `origin/main` (`82b055a`).
- **Commit trailer.** Each commit carries `Co-Authored-By: Claude Code <noreply@anthropic.com>` below its message, as TZ-107's commits do. The implementation subject is §7's, verbatim. The revert was amended to add the trailer before it was pushed; no pushed commit was rewritten.
- **Reading.** The contract was read whole, not in §4a step 2's three calls. Of the map parts `Rests on` names, only §3.18 and one §10 row were read before the implementation; §3.2, §3.4, §3.7, the other row and the invariants were read after the pull request was opened.
- **Selftest.** Its first run after the patch was typed with a stray `--` argument. It was rerun exactly as written, with the same log hash.

## Pre-existing Issues
- The primary checkout `/root/crypto-auto` is far behind `origin/main`. Its untracked `.claude/settings.json` sets `permissions.defaultMode` and not `"autoMemoryEnabled": false` (contract §2). This session started there and was offered an auto-memory directory; the directory held no index and nothing was written to it. Not fixed.

## Remaining Risks
- The other thirteen gate commands ran on the runner only, as V5 has it.
- What the merge does is §5's: Pages serves the new page at once. No live page was opened by this session.

## Commit
Pushed on `claude/tz-108-entry-board`:
- `759bb791f96776fc1263940b484632dfd3ae41b6`: `TZ-108: on the day the system enters a coin, its board is that trade — the system's stop, the card's target and leverage, and no word of the August engine's` (`index.html`, `bench/render_bench.py`)
- `1d69ee8477a1d570f9dd494d0db7246dc58cab19`: `TZ-108: negative control for the gate, reverted by the next commit`
- `826c6a2760065fbf0fb1bdef7c5faee637ba8d51`: its revert; `git diff --exit-code 759bb79 HEAD` exit 0

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/93

## CI Execution
`Bench gate` on GitHub:

| Run | Event | Commit | Conclusion |
|---|---|---|---|
| `52940370526` | push | `759bb79` | success, all 14 bench steps |
| `52940638586` | push | `1d69ee8` | failure at «Отрисовка списка целиком (render_bench.py)», `36061 checks, 506 failures`; every step before it success, the four after it skipped |
| `52940843606` | push | `826c6a2` | success, `36061 checks, 0 failures` |
| `52941043701` | pull_request | `826c6a2` | success |

Watch logs: `ci-impl` `7e0de808b116b2d4…`, `ci-negative` `0320c9de171f81a9…`, `ci-revert` `9bb57639a10520ec…`, `ci-pr` `c9abcf7e1a45afd3…`.

## Final Repository State
Branch `claude/tz-108-entry-board` pushed at `826c6a2`; pull request #93 open, `mergeable_state` read as `clean`. The worktree is detached at `82b055a`. **NOT IN EFFECT UNTIL MERGED.**

## Fingerprints
```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-31-c.**`
fingerprint: anchor direction engine     map line 54 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 55 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 56 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 57 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 58 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 59 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 4190 14562c0309b5ebfb958adf77e92941ba = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added index.html 4190 14562c0309b5ebfb958adf77e92941ba = header
fingerprint: added bench/render_bench.py 1174 b0c1f7ce3df38ef12b91def4daca44b2 = header
fingerprint: map 2787 lines md5 73b385f063cab616a2b725ed3159c26d revision 2026-12-31-c
fingerprint: PASS revision 2026-12-31-c · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 73b385f0
```

## Tokens
```
usage: claude-sonnet-5-6 calls 38 input 76 cache_creation 98701 cache_read 4237391 output 15625
usage: PASS calls 38 (main chain 38) input 76 cache_creation 98701 cache_read 4237391 output 15625 · peak context 143988 · 2026-12-31T09:29:42.837Z to 2026-12-31T09:38:38.124Z
```
