# Implementation Report — TZ-113

## Status

COMPLETED. NOT IN EFFECT UNTIL MERGED.

## Inbound Filing

None.

## Scope Executed

Class: branch TZ (contract §8). The nine files of §1 `Files to Modify`, by §6's patch applied with `kit stage`, no hand edit.
On the VPS: the baseline and V3, the deployer's own test of the tree, and G5's trial press in `/tmp/trial`, removed after. No unit
was started, stopped, enabled or installed.

## Files Created

None.

## Files Modified

`bench/render_bench.py`, `index.html`, `vps/book.py`, `vps/order.py`, `vps/press.py`, `vps/radar.py`, `vps/score.py`,
`vps/selftest.py`, `vps/states.py` — 1119 insertions, 666 deletions.

## Files Renamed

None.

## Files Deleted

None.

## Implementation Summary

The shipped patch is the whole implementation (TZ §1): one order of the entries in the answer «Анализ рынка» and on the page,
only a met stop ends a signal, a passed level keeps its card, and the ledger and alert words follow. Every result file equals
§6's manifest in lines and SHA-256.

## Validation

Block closing lines:

```
self: PASS kit sha256 3716dc4b6b98de30 = pin of contract v40
ready: PASS main 785dc1c = origin/main · tracked tree clean · clone complete · previous TZ-112 merged · 0 branch(es) ahead
number: PASS CryptoTZ/TZ-113-answer-in-one-order.md · the report to write CryptoReports/TZ-113-answer-in-one-order-report.md
fingerprint: PASS revision 2027-01-02-e · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 e7d8a1cb
host: PASS the VPS
open: PASS CryptoTZ/TZ-113-answer-in-one-order.md · shipped 1 file(s)
stage: PASS branch claude/tz-113-answer-in-one-order · 9 file(s) staged = manifest
units: PASS 33 crypto unit(s) read · none transient
```

`kit ready` listed as untracked, pre-existing: `.claude/settings.local.json.bak` and directories under `.claude/worktrees/`.

- **V1** PASS — the `stage` line above.
- **V2** PASS — `syntax` exit 0, 0 lines (sha256 `e3b0c442…b855`). The trial, exit 0 (`trial` sha256 `eef7c16d…59a22`):

```
press: stem=2027-01-02 gate=0 cards=3 refused=0 reads=524 seconds=65.2 brief_bytes=8157 sha256=d525d58da671 book=list_31/31_outside_71/71 coingecko=ok deriv=ok_binance,bybit,okx etf=stands hours=ok hundred=ok liq=ok_binance,bybit,okx map=ok_180_bars news=ok_ChainCatcher_71h_·_PANews_35h_·_PANews-articles_126h positioning=read_33_unread_0 production=ok score=ok whales=ok_2/2
final 0 lines 32
```

  Then `/tmp/trial` and every `__pycache__` were removed.
- **V3** PASS — `bash vps/install.sh --test` exit 0 (`selftest` sha256 `e3bf6d32…9f09`), no `a test writes on the host` line.
  `sections` exit 1, `diff`'s own (sha256 `b6330bf2…39e1`).
- **V4** PASS — see `## CI Execution`.
- **V5** PASS — `units` line above; `git status --porcelain --untracked-files=no` printed no line after the last commit.

## Test Results

| Gate | Result |
|---|---|
| G1 | PASS — exit 1, `selftest: sections 49 checks 1909 failed 2 empty 0`; the two `FAIL` lines are AF's on `per_page=100` and AQ's on «signals refused today» (`selftest-base` sha256 `950fdec6…b32`) |
| G2 | PASS — exit 0, `selftest: sections 49 checks 1998 failed 0 empty 0`, `install: test passed`; the only differing section lines are AC 30→32, AF 225→300, AQ 63→73, AS 32→33, AW 56→57, each `failed 0` on the patched tree |
| G3 | PASS — runner, `Bench gate` success, 11 steps, counts 109 · 130 · 372 · 255708 · 3424 · 24692 · 24598 · 37800 · 19605 · 220598 · 40 |
| G4 | PASS — local `render_bench.py` exit 1, `123 scenarios, 37800 checks, 16 failures` (`negative` sha256 `c00f61c4…df10`); runner red at `render_bench.py` with the same line; green after the revert; `git diff --exit-code 714fec3 HEAD` exit 0 |
| G5 | PASS — first run, exit 0: `gate=0`, `coingecko=ok`, `hundred=ok`, `production=ok`, `book=list_31/31`, `final 0` |

## Deviations

- Each of the three commits carries a `Co-Authored-By: Claude Code` trailer under its message, as TZ-112's implementation commit
  did; the revert was amended for it before its push.
- The first `log ci-revert` call had a `--grep` that `gh run watch` rejects: exit 1, nothing watched. Run again without it,
  exit 0; the log named below is the second.
- V2's `trial` call had the same stray `--grep` after its command; the program ignores its arguments and the log held the two
  lines alone.

## Pre-existing Issues

None.

## Remaining Risks

- Merging deploys: the deployer installs `vps/` and Pages serves the page. The page's entries carry their stars from the next
  daily close (TZ §5).
- Until the merge, the methodology on `main` names what only the branch's programs print: no analysis run should be started
  (TZ §5).
- The map's `## 0` table states `index.html` as it was; the implementation commit's is below.

## Commit

- `714fec3` — `TZ-113: the answer and the page in one proven order, no limit before a signal` — the nine files.
- `c94fd8b` — `TZ-113: negative control for the gate, reverted by the next commit` — one line of `index.html`.
- `96cc094` — `Revert "TZ-113: negative control for the gate, reverted by the next commit"`.

## Pull Request

https://github.com/seahomebatumi-ai/crypto-auto/pull/98

## CI Execution

Workflow `Bench gate`, event push, on the runner:

| Run | Commit | Conclusion | Log sha256 |
|---|---|---|---|
| 53302831541 | `714fec3` | success | `ci-impl` `061cfa42…04fc` |
| 53303029918 | `c94fd8b` | failure, at `render_bench.py` | `ci-negative` `f7c40486…fe2a` |
| 53303154459 | `96cc094` | success | `ci-revert` `81b183cc…901b` |

No other workflow's result was read.

## Final Repository State

Branch `claude/tz-113-answer-in-one-order` pushed at `96cc094`, its tree equal to `714fec3`'s. Pull request #98 open; its last
`Bench gate` run: success. **NOT IN EFFECT UNTIL MERGED.**

## Fingerprints

Measured on `origin/main` at `785dc1c`, before the patch.

```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2027-01-02-e.**`
fingerprint: anchor direction engine     map line 47 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 48 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 49 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 50 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 51 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 52 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 4225 babd6bf61e881a4862b636e9e5f67d16 = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added ANALYST-INSTRUCTIONS.md 1971 63146594ee167fce65debb5faf0321e8 = header
fingerprint: added ARCHITECT-PROOF.py 2180 ab20e10b168c3ba0d755c810f9b7a8db = header
fingerprint: added bench/render_bench.py 1249 949067dda075253c7f568122459e3d59 = header
fingerprint: added vps/book.py 582 8209ed7c28394bfb273871eed065e3a5 = header
fingerprint: added vps/order.py 182 cccc5a9a48d77ee59f801bcc02dabb07 = header
fingerprint: added vps/press.py 2590 c6d66135852144bd21e1a385399df60c = header
fingerprint: added vps/radar.py 131 dbc69ca61cfc84d592b884ecd155a5b0 = header
fingerprint: added vps/score.py 1143 0bd7e367700a7c658b153e566b162949 = header
fingerprint: added vps/selftest.py 10613 bf2ae3e43ac0ca291d8a2b9ef0c058f7 = header
fingerprint: added vps/states.py 166 548e7c45539f5037d121caec55f4ef76 = header
fingerprint: map 2158 lines md5 e7d8a1cb4e6c09ba00cb3be55debc75c revision 2027-01-02-e
```

At the implementation commit `714fec3`: `index.html` 4250 lines, MD5 `6818996afecac43bf440ce0ae90b368e`.

## Tokens

```
usage: selector tz TZ-113 · sessions 1 · records 1122 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-sonnet-5-6 calls 24 input 48 cache_creation 83673 cache_read 2369624 output 9112
usage: PASS calls 24 (main chain 24) input 48 cache_creation 83673 cache_read 2369624 output 9112 · peak context 122072 · 2027-01-02T13:14:13.325Z to 2027-01-02T13:22:39.018Z
```
