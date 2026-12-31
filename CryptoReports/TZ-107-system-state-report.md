# Implementation Report — TZ-107

## Status

COMPLETED — every gate G1 to G6 met. Pull request #92 is open and NOT IN EFFECT UNTIL MERGED.

## Inbound Filing

None.

## Scope Executed

Branch TZ (contract §8). Scopes A (the calculator and its carrier), B (the workflows) and C (the press), all by §6's
patch and nothing else. The previous TZ-106 is merged (`kit ready`).

## Files Created

`vps/states.py`, `vps/units/crypto-states.service`, `vps/units/crypto-states.timer`.

## Files Modified

`index.html`, `bench/render_bench.py`, `.github/workflows/bench.yml`, `.github/workflows/main.yml`, `vps/manifest`,
`vps/press.py`, `vps/selftest.py`.

## Files Renamed

None.

## Files Deleted

None.

## Implementation Summary

- `open: PASS CryptoTZ/TZ-107-system-state.md · shipped 1 file(s)`
- `stage: PASS branch claude/tz-107-system-state · 10 file(s) staged = manifest`
- No file was edited by hand in the implementation commit. The negative control's one-line break of `index.html` is
  reverted on the branch; `git diff --exit-code 10761b7 HEAD` exits 0.
- On the VPS: the staged `vps/` was copied to `/run/tz107-vps` for R1 and removed; one transient unit ran with
  `--wait --collect`. No persistent unit was started, enabled or installed. Nothing was pushed by R1.

## Validation

- **V1** — the `stage: PASS` line above.
- **V2** — `log: syntax exit 0 lines 0`.
- **V3** — selftest exit 0; `sections` shows only AF 215→225, AQ 59→63 and the new AS 32; render bench exit 0.
- **V4** — `log: unit-verify exit 0 lines 0`.
- **V5** — run before the commit: 13 lines, each counting 2, one for each function of contract §7b item 1
  (`log: closed exit 141 lines 13`; see Deviations).
- **V6 (R1)** — exit 0, `Finished with result: success`, under `MemoryMax=128M`:
  `states: 2026-12-30 rows=30 unread=0 entering=- dry run:`
- **V7** — under CI Execution.
- **V8** — `units: PASS 27 crypto unit(s) read · none transient`; `git status --porcelain --untracked-files=no` after
  the last commit printed no line.

Logs in `/tmp/kit/`, name and SHA-256:

| Log | SHA-256 |
|---|---|
| `selftest-base.log` | `ff2d7bdd252e5ae74ef98540b6db8d286ef65f28d418d5819255511fe20b2f6c` |
| `bench-base.log` | `d1796883ff5e36afd2afc068333c203cbe838f57473dadfc31d710a0dc935887` |
| `syntax.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `selftest.log` | `04904ee88eb31edd74b6e394203d9a6edec3d51ae9643f7925df8ef88ec4bf5f` |
| `sections.log` | `80b619a0f81dc36dd4dfb0cf250979179506e3071362f3cffc43214be90d41ee` |
| `bench.log` | `683cb594d62ec357af65c95b87a5a36680f31de1fbdc00b48f5db2829b4bc572` |
| `unit-verify.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `closed.log` | `f1dff0e561f255ba1fe5ec48eef0f707b394af0707825acda996390e7b8cc32f` |
| `states-dry.log` | `e54523bd8c1ac9ceb0d7d7784388fd72196424e77f13dad789e54cb74839f598` |
| `negative.log` | `424e0db15aa22438fb7b4ac8316a66fdbb8a0c7187894ecf7e9dcbb4b0c9178e` |
| `ci-impl.log` | `e969abbbf5742828668e55cd89368b178a0f212d65c12e809ab1929d1caf1e2f` |
| `ci-negative.log` | `c8abcd6102538ee94477235311a7d33ea6cba54292da5baec0ce1b7050e56548` |
| `ci-revert.log` | `617bab93d762d3a651d9d814f05d0419f8711d3b80b10df273287f0e017f1e6b` |

## Test Results

| Gate | Registered | Read |
|---|---|---|
| G1 selftest | sections 44 checks 1627 failed 0 empty 0 | the same, exit 0 |
| G1 render | 123 scenarios, 20414 checks, 0 failures | the same, exit 0 |
| G2 | sections 45 checks 1673 failed 0 empty 0 | the same, exit 0 |
| G3 | 123 scenarios, 31540 checks, 0 failures; 8 books, 85 entries | the same, exit 0 |
| G4 | gate success, 14 steps | success; counts below |
| G5 local | exit 1, 31540 checks, 63 failures | the same |
| G5 runner | red at the render step and no earlier; green after revert | the same |
| G6 | exit 0, rows=30 unread=0, asof the UTC day before | the same, asof 2026-12-30 |

G7: `entering=-`, no coin; it registers nothing.

Runner counts of run 52866972377, steps in gate order: 109 · 130 · 372 · 74 · 255 708 · 3 424 · 774 130 · 24 692 ·
24 598 · 31 540 · 19 605 · 220 598 · 40 · 506. All equal map §0's except the tenth, which is G3's.

## Deviations

- **Checkout.** `/root/crypto-auto` holds `main`, at `93dd62c` of 30.08.2026, and could not fast-forward: its untracked
  `.claude/settings.json` would be overwritten by the tracked one. The file was left as it was. The run used a linked
  worktree, `.claude/worktrees/tz-107`, detached at `origin/main` `199f6c9` (contract §4a step 1).
- **V5's exit code** was 141, the status of a broken pipe, while its 13 lines are the registered ones. The TZ
  registers the lines and no exit code.

## Pre-existing Issues

- The untracked `.claude/settings.json` of `/root/crypto-auto` holds `permissions.defaultMode: auto` and lacks
  `"autoMemoryEnabled": false`, which contract §2 requires of the repository's settings. This session was started
  there, with the memory feature offered to it; it wrote no memory. Not touched.

## Remaining Risks

- Until the carrier's first run after the merge the page prints the layer as unavailable and no entry (TZ §5).
- The proof of the new `paths-ignore` line for `states.json` (inv. 53) is the carrier's first real push: the audit's
  reading.
- The press's two repairs and the carrier were not run live by this session, beyond the benches and R1's dry run.

## Commit

Pushed on `claude/tz-107-system-state`:

1. `10761b7` — §7's message verbatim, with the trailer `Co-Authored-By: Claude Code <noreply@anthropic.com>`. The ten
   files of §6.
2. `84afa22` — `TZ-107: negative control for the gate, reverted by the next commit`. One line of `index.html`.
3. `e6a2c84` — the revert of `84afa22`.

## Pull Request

https://github.com/seahomebatumi-ai/crypto-auto/pull/92

## CI Execution

Workflow `Bench gate`, on a GitHub runner, read with `gh`:

| Run | Commit | Conclusion |
|---|---|---|
| 52866972377 | `10761b7` | success, all 14 steps |
| 52867282991 | `84afa22` | failure at «Отрисовка списка целиком (render_bench.py)» (jobs API step 15), every earlier step success; `31540 checks, 63 failures` |
| 52867545512 | `e6a2c84` | success; `31540 checks, 0 failures` |

`main.yml` did not run: the branch is not `main`. The local runs under Validation ran on the VPS; of the gate's 14
commands only the render bench was run there.

## Final Repository State

Branch `claude/tz-107-system-state` pushed at `e6a2c84`, its tree equal to `10761b7`'s. Pull request #92 open.
**NOT IN EFFECT UNTIL MERGED.** The fingerprints were taken against `199f6c9`; the worktree is back on it, detached.

## Fingerprints

```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-31-a.**`
fingerprint: anchor direction engine     map line 54 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 55 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 56 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 57 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 58 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 59 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 4018 6af774367ca4cb8db1ed90bf10746aae = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added ANALYST-INSTRUCTIONS.md 2031 86407048d6ea5a905b98a52a58f331cc = header
fingerprint: added vps/press.py 2541 01555aa12752b5db85ef6e43a799520d = header
fingerprint: added vps/selftest.py 8993 382625d84c9d5dce9ec9345b188d9d5f = header
fingerprint: added bench/render_bench.py 851 10b18808b60e8ad17145e1edffb212dd = header
fingerprint: map 2788 lines md5 ed1f6031aa4cc117a81b8b965d6eedbc revision 2026-12-31-a
fingerprint: PASS revision 2026-12-31-a · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 ed1f6031
```

## Tokens

```
usage: transcripts 11 file(s) under /root/.claude-8j/projects/-root-crypto-auto
usage: selector tz TZ-107 · sessions 1 · records 593 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-sonnet-5-6 calls 21 input 42 cache_creation 82588 cache_read 2146369 output 9405
usage: PASS calls 21 (main chain 21) input 42 cache_creation 82588 cache_read 2146369 output 9405 · peak context 127875 · 2026-12-30T23:59:33.920Z to 2026-12-31T00:07:55.853Z
```
