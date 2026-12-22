# Implementation Report — TZ-96

## Status

COMPLETED

## Inbound Filing

None.

## Scope Executed

Branch TZ. The shipped patch on `vps/run.py`, `vps/install.sh` and `vps/selftest.py`, and the two VPS readings R1 and
R2. Nothing else on the VPS was changed: no unit, timer or service was started, stopped, enabled or installed, no
analysis was started, and the run's login was not touched.

## Files Created

None besides this report.

## Files Modified

`vps/run.py`, `vps/install.sh`, `vps/selftest.py` — by the patch, applied by `kit stage`, no hand edit.

## Files Renamed

None.

## Files Deleted

None.

## Implementation Summary

- The run's trader, sheriff, hunters and page reader move to the 5.6 models; the CLI pin moves to 2.1.355; the
  subagents' effort is held by `SUBAGENT_EFFORT`.
- The installer carries the same version and the SHA-256 of its file.
- The selftest's section O follows, with one new check.
- `git diff --stat`: 3 files, 39 insertions, 29 deletions.

## Validation

- `open: PASS CryptoTZ/TZ-96-run-models-5-6.md · shipped 1 file(s)`
- `ready: PASS detached HEAD c90ee48 = origin/main · tracked tree clean · clone complete · previous TZ-95 merged · 0 branch(es) ahead`
- `number: WARN TZ-97 exists: this is not the newest TZ` — expected by §3 step 1.
- `host: PASS the VPS`
- **R1 — PASS.** `df -Pk /usr/local/libexec/crypto-auto /var/tmp`: 8208680 KiB available on each (one file system),
  bar 1048576.
- **R2 — PASS.** Log `cli`, exit 0, sha256 `4b4262c06cfeb0d451447f2fe72a0256675983b1406d7e1ffaae37f86b107dcb`. File
  SHA-256 `74c5538dddbdbacc701f55ada9b49f5b28790929678fcefe7e2e0c0331e48eb2`; line `2.1.355 (Claude Code)`. Afterwards
  `ls -d /var/tmp/tz96.*` found nothing.
- **V1 — PASS.** `stage: PASS branch claude/tz-96-run-models-5-6 · 3 file(s) staged = manifest`
  - `vps/run.py` 552 lines `aaa992dd215244a6`
  - `vps/install.sh` 338 lines `efb15fd02dc52577`
  - `vps/selftest.py` 7113 lines `a235ace391006e65`
- **V2 — PASS.** Log `syntax`, exit 0, 0 lines, sha256
  `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- **V3 — PASS.** See Test Results.
- **V4 — PASS.** The grep prints two lines, `vps/run.py:78` and `vps/run.py:86`, both comments about 2.1.308.
- **V5 — PASS.** `git status --porcelain --untracked-files=no` after the commit: 0 lines.

## Test Results

All local, on the VPS.

| Run | Log | Exit | Result | Log SHA-256 |
|---|---|---|---|---|
| G1, base | `selftest-base` | 0 | `selftest: sections 38 checks 1208 failed 0 empty 0`; section O 39 | `7c322bfc285befc69427dd112bed44d014d49a8c39ab14c6b02f86c9ca412c24` |
| G2, patched | `selftest` | 0 | `selftest: sections 38 checks 1209 failed 0 empty 0`; section O 40 | `84465081280f98ff0972fb8773115c80a502ef9e6f4f7c6649a9c1f223cd9aa6` |
| section diff | `sections` | 1 (`diff`'s own) | one pair, section O `39` → `40` | `3fe4bcfd6fb0a80b23250412eb9b44af33f3fc41a82c469a1fcedcfe2a317f7c` |

G3 is read on the first press after the merge and is not part of this session.

## Deviations

- **Two models served this session**, one of them not the header's `**Model:**`. See Tokens. The effort level was not
  measured.
- **Model identifiers are replaced in Tokens** by `header model` and `other model`: the session's environment forbids
  writing them into anything pushed to the repository. The counts are `kit usage`'s, unchanged.
- The commit message is §7's line verbatim as its subject, followed by a `Co-Authored-By: Claude Code` trailer the
  session's environment requires.
- The map was read outside `kit map` twice: a repository-wide search for `TZ-96`, before this contract was read,
  printed map lines 17, 2460, 2465 and 2528; and line 1724 was printed to resolve the `kit map inv.7` FAIL below.
- The cited map parts were read after the commit, not before it: inv. 46 by `kit map`; the two §10 rows from the
  search above.

## Pre-existing Issues

- `kit map inv.7` ends `map: FAIL inv.7 is not in the map` (log `map`, sha256
  `885061a419a43e446f4dec2025c69d5d5a5219e74ba71d6af46752f6e6e2c31f`), while map §4 holds item 7 at line 1724. The
  TZ's `**Rests on:**` line cites it.
- Map §4 item 7 counts five credential exceptions and cites contract §7 item 6, which at v35 counts six (the copy
  bot's Telegram token).
- `kit close` warns of 7 Anthropic key patterns in `vps/selftest.py`: `secrets: PASS … 0 value hits`; the base holds the
  same 7 lines with `sk-ant` and the diff adds none.

## Remaining Risks

- On merge the deployer fetches the new CLI file. Until that fetch succeeds a press starts no session (TZ §5).
- The new models' first real run, and the session's memory footprint on this host, are unmeasured until the first
  press after the merge (G3).
- Reverting the pull request is the rollback the TZ names.

## Commit

`TZ-96: vps — the run on Opus 5.6 and Sonnet 5.6, on Claude Code 2.1.355` — `988265c5753671687fc861d2e646b678a304aa1f`,
pushed on `claude/tz-96-run-models-5-6`; the three `vps/` files above.

## Pull Request

https://github.com/seahomebatumi-ai/crypto-auto/pull/81

## CI Execution

Read with `gh`, both on `988265c`:

- `Bench gate`, push, run 51035102229 — success.
- `Bench gate`, pull_request, run 51035133490 — success.

No workflow executes `vps/selftest.py`; its results above are local.

## Final Repository State

Branch `claude/tz-96-run-models-5-6` pushed, with pull request 81. **NOT IN EFFECT UNTIL MERGED.** The session's checkout
is back on a detached `HEAD` at `c90ee48`, where the fingerprints below were taken. `kit units`:
`units: PASS 22 crypto unit(s) read · none transient`.

## Fingerprints

```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-22-a.**`
fingerprint: anchor direction engine     map line 55 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 56 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 57 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 58 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 59 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 60 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 3822 ce5480a9ffa34239af8ba38937ecaf8c = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added vps/run.py 547 178e468b1f038886a98de7b4a618f99c = header
fingerprint: added vps/install.sh 338 4558171bda9444c83177d4be2bcbf13e = header
fingerprint: added vps/selftest.py 7108 10705e448f6414e52de7af0a81fd02e2 = header
fingerprint: map 2798 lines md5 cd507f18a9810002cef71c04ee8f6b91 revision 2026-12-22-a
fingerprint: PASS revision 2026-12-22-a · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 cd507f18
```

## Tokens

```
usage: selector tz TZ-96 · sessions 1 · records 144 · unreadable lines 0 · subagent calls of no trigger 0
usage: other model  calls 6 input 12 cache_creation 93827 cache_read 379055 output 3685
usage: header model calls 10 input 20 cache_creation 59245 cache_read 928813 output 5399
usage: PASS calls 16 (main chain 16) input 32 cache_creation 153072 cache_read 1307868 output 9084 · peak context 104611 · 2026-12-22T10:31:00.358Z to 2026-12-22T10:34:20.675Z
```
