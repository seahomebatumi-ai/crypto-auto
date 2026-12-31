# Implementation Report — TZ-109

## Status

PARTIAL — the eighteen files are on the pushed branch with G1 to G6 read; **H3 failed (G7 not met)**: the main checkout
`/root/crypto-auto` is as it was, at `93dd62c`. Cause under `## Pre-existing Issues`.

## Inbound Filing

None.

## Scope Executed

Branch TZ (contract §8). §6's patch applied by `kit stage`, V1–V6, G4's negative control, the pull request, H1, H2, H3.

- `open: PASS CryptoTZ/TZ-109-run-without-key.md · shipped 1 file(s)`
- `ready: PASS detached HEAD 139ae7a = origin/main · tracked tree clean · clone complete · previous TZ-108 merged · 0 branch(es) ahead`
- `number: PASS`, `host: PASS the VPS`

## Files Created

`vps/push.py`, `vps/health.py`, `vps/units/crypto-push.path`, `vps/units/crypto-push.service`,
`vps/units/crypto-health.timer`, `vps/units/crypto-health.service`.

## Files Modified

`vps/common.py`, `vps/run.py`, `vps/writer.py`, `vps/states.py`, `vps/cleanup.py`, `vps/deploy.sh`, `vps/install.sh`,
`vps/manifest`, `vps/selftest.py`, `vps/units/crypto-run.service`, `index.html`, `bench/render_bench.py`.

## Files Renamed

None. H3's rename did not happen.

## Files Deleted

None.

## Implementation Summary

The shipped patch, unedited; `git diff --stat` against `origin/main`: 18 files, 1148 insertions, 132 deletions. No line
of code was written or judged by this session.

## Validation

Logs are in `/tmp/kit/`, each named with its SHA-256.

- **Baseline (G1), local.** `bench-base.log` `4041deb3da61090ede3ec5c98256edd153f8fc8632e812adea8c034b6e672e7a`, exit 0:
  `render_bench: 123 scenarios, 36061 checks, 0 failures`. `selftest-base.log`
  `04904ee88eb31edd74b6e394203d9a6edec3d51ae9643f7925df8ef88ec4bf5f`, exit 0: `selftest: sections 45 checks 1673 failed 0 empty 0`.
- **V1.** `stage: PASS branch claude/tz-109-run-without-key · 18 file(s) staged = manifest`.
- **V2.** `syntax.log` `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`, exit 0, empty.
- **V3 (G2), local.** `bench.log` `f25c357ae3197245c3cbba9c9bd8526bead5c894d2a66025bac7e1480b9fea4a`, exit 0:
  `render_bench: 123 scenarios, 36078 checks, 0 failures`. `selftest.log` (`bash vps/install.sh --test`)
  `57b081975a519ce1f6d43e90c5c8963102da09052974e4d12ecdfff006177a0a`, exit 0:
  `selftest: sections 46 checks 1817 failed 0 empty 0`, `install: test passed`. `sections.log`
  `2dfcd37adad3a3724f8f532d9e7647a35c7e64abe3b0b000d138e2450e74fe11`, exit 1 (`diff`'s own): section O 45 → 46, `section AT:
  checks 143 failed 0` new, no other line.
- **V4.** `closed.log` `f1dff0e561f255ba1fe5ec48eef0f707b394af0707825acda996390e7b8cc32f`, exit 0, 13 lines, each counting 2.
- **V6.** `units: PASS 29 crypto unit(s) read · none transient`; `git status --porcelain --untracked-files=no`, no line.
- **Secrets.** `secrets: PASS files 132 scanned · values 11 · 0 value hits · 1 pattern warning(s)` — the warning is the 10 token
  patterns of `vps/selftest.py` that V6 names.

## Test Results

| Gate | Result |
|---|---|
| G1 | met |
| G2 | met |
| G3 | met — `## CI Execution` |
| G4 | met, locally and on the runner |
| G5 | met |
| G6 | read; names under `## Pre-existing Issues` |
| G7 | **not met** — H3 exit 1 |

**G4, local.** `negative.log` `74dcdc9e82f0149064d14f04228d61a355be51324d22f2605f749abb7bec03d4`, exit 1:
`render_bench: 123 scenarios, 36078 checks, 16 failures` (the one-line break, `1 1 index.html`).

**H1**, `health.log` `5ee131f2177dae4c079719f2df090611d961e4c14ec10da4904e8421b3d2e756`, exit 0, in full:

```
health: units=33 still=crypto-health.timer:inactive,crypto-push.path:inactive told=-
```

No other unit is named.

**H2**, `run-home.log` `b3c8f06754f76faa9d808706c7352e2c3e86e04a32faf5fa8ec99e59ff2ce9b4`, exit 0. No file was opened or
removed. The names G6 asks for are under `## Pre-existing Issues`.

**H3**, `main-checkout.log` `2a096f6104cabef947f954a2aff6c574405014430993962f025daa4e5874ba43`, exit 1, in full:

```
mv: not replacing '.claude/settings.local.json'
```

The chain stopped at `mv`: nothing renamed, nothing added to `.git/info/exclude`, no merge. No other way was tried.

## Deviations

- The first watch of the negative run carried a misplaced `--grep`; `gh` refused the flag and watched nothing. The same
  run was then watched with the TZ's command, and `ci-negative.log` holds that second reading.
- The revert commit was amended before its push, to add the attribution trailer; no pushed commit was rewritten.
- The three commit messages carry a `Co-Authored-By: Claude Code` trailer after their text, as TZ-108's do; the
  implementation commit's subject is §7's, verbatim.

## Pre-existing Issues

- **H3 cannot succeed as written.** `/root/crypto-auto/.claude/` holds, beside the untracked `settings.json` (53 bytes,
  2026-08-30), a `settings.local.json` (2530 bytes, 2026-11-28) and a `settings.local.json.bak` (2333 bytes, 2026-10-02).
  Map §10's row «The VPS's main checkout cannot fast-forward» names the first alone. `mv -n` refused to replace the
  second. None was opened.
- **G6, names in the run's home `/var/lib/cryptorun`**, all owned by `cryptorun`: `.claude/remote-settings.json`
  (2 bytes, 2026-12-30), a settings file under `.claude/`. Listed too because the CLI may read them at a start, which
  this reading does not establish: `.claude.json` (219247 bytes, 2026-12-30), `.claude/policy-limits.json` (329 bytes,
  2026-12-30), `.claude/plugins/` (directory, 2026-12-24).
- H2 showed no `.bashrc`, `.profile`, `.gitconfig`, `.config/git` or `.local/lib`, no hook that is no sample, no alias
  and no `core.hooksPath`. The clone's origin is this repository (`https` to fetch, `ssh` to push).
- The map's `## 0` table states `index.html` as it was before this TZ; the implementation commit's differs
  (`## Fingerprints`).

## Remaining Risks

- Until H3's cause is dealt with, a session on this host works in a linked worktree and `kit usage` needs `--dir`.
- Nothing under `vps/` is installed until the merge. The first press after it is what proves the carrier on this host
  (§5 of the TZ).

## Commit

1. `TZ-109: an analysis run holds no key to main — a carrier without a model takes its files there; units that stand still
   are told; a new tree is tried beside the clone; the board's long lines wrap` — `0d90b13f4eba7125ee5760780ec51fb8869ca453`,
   the implementation, 18 files.
2. `TZ-109: negative control for the gate, reverted by the next commit` — `65ec822e328ee0acbb4f833abf13110c9814f60a`.
3. `Revert "TZ-109: negative control for the gate, reverted by the next commit"` —
   `9ce474848ab062c07a65e91b3ad61a6e88800645`; `git diff --exit-code` against the first: empty.

## Pull Request

https://github.com/seahomebatumi-ai/crypto-auto/pull/94

## CI Execution

Workflow `Bench gate`, on a GitHub runner, read with `gh`:

| Run | Commit | Conclusion |
|---|---|---|
| `52958783413` | `0d90b13` | success, all 14 steps |
| `52959066658` | `65ec822` | failure at «Отрисовка списка целиком (render_bench.py)», every step before it success, the later ones skipped |
| `52959251672` | `9ce4748` | success |

Counts of run `52958783413`, its 14 steps in order: 109 · 130 · 372 · 74 · 255708 · 3424 · 774130 · 24692 · 24598 ·
36078 · 19605 · 220598 · 40 · 506. Each equals map §0's but step 10's, which is G2's.
`ci-impl.log` `38af1c2702fe03d7efcfdfb732915fa166fe30f94f6016b028e1ab6ab1ad7948`, `ci-negative.log`
`95972df52505cff7270ebf92b97c08584a92b8ab1fa6b21f6149140d0c27179c`, `ci-revert.log`
`384b782bf0d7ecd20de8ec6fb0412268b039364c038dcb35c626910b01296610`.

No CI step executes `vps/selftest.py`: its runs are this host's.

## Final Repository State

Branch `claude/tz-109-run-without-key` pushed at `9ce4748`, pull request #94 open, `Bench gate` success on that commit.
**NOT IN EFFECT UNTIL MERGED.** The session's worktree is `.claude/worktrees/tz-109`, detached.

## Fingerprints

Before the patch, against `139ae7a` (`kit open`):

```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-31-d.**`
fingerprint: anchor direction engine     map line 55 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 56 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 57 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 58 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 59 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 60 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 4224 1803f9e425419d66db9b26861fd27593 = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added index.html 4224 1803f9e425419d66db9b26861fd27593 = header
fingerprint: added bench/render_bench.py 1230 819ba89042caa9062346635f9a153c2c = header
fingerprint: added vps/run.py 648 3958be52c122af75b7526c2254b25528 = header
fingerprint: added vps/selftest.py 9256 cbe31c2c1b92252cc887c78360cef72d = header
fingerprint: added ANALYST-INSTRUCTIONS.md 2031 86407048d6ea5a905b98a52a58f331cc = header
fingerprint: map 2769 lines md5 b2deaa4489162aac9308155ab4d6c171 revision 2026-12-31-d
fingerprint: PASS revision 2026-12-31-d · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 b2deaa44
```

At the implementation commit `0d90b13` (`git show`, `wc -l`, `md5sum`):

```
index.html 4225 babd6bf61e881a4862b636e9e5f67d16          differs from the map: this TZ's change
main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5
catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3
bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3
bench/render_bench.py 1249 949067dda075253c7f568122459e3d59
vps/run.py 650 b7656fe804a47c3adeeea97f3f5202dd
vps/selftest.py 9783 d304fc930601f45c83f838430fa57427
ANALYST-INSTRUCTIONS.md 2031 86407048d6ea5a905b98a52a58f331cc
```

## Tokens

```
usage: transcripts 13 file(s) under /root/.claude-8j/projects/-root-crypto-auto
usage: selector tz TZ-109 · sessions 1 · records 1113 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-sonnet-5-6 calls 24 input 48 cache_creation 91221 cache_read 2687010 output 12738
usage: PASS calls 24 (main chain 24) input 48 cache_creation 91221 cache_read 2687010 output 12738 · peak context 136508 · 2026-12-31T11:42:59.825Z to 2026-12-31T11:50:51.911Z
```
