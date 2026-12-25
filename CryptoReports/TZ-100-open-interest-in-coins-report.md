# Implementation Report — TZ-100

## Status
COMPLETED

## Inbound Filing
None.

## Scope Executed
Branch TZ. R1, G1, the §6 patch by `kit stage`, V1–V4, R2, commit, push, pull request. No unit was started, stopped or installed, no analysis was started, no message was sent.

## Files Created
None.

## Files Modified
`vps/press.py`, `vps/score.py`, `vps/selftest.py`.

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
The three files are §6's patch applied by `kit stage`; no hand edit.

R1 — **not obtained: `504`, one request made, not repeated.** §1 authorises one request and §2 lets a refusal block nothing. The body was not JSON, so the reading's second half raised. `algo-releases.log`, SHA-256 `766e0af35f313bc5fa5bf7aac2d79f78a19f77a78e549c7662a03c1a1a7c8a0c`, whole:

```
504 https://api.github.com/repos/algorand/go-algorand/releases?per_page=5 54881
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/usr/lib/python3.12/json/__init__.py", line 293, in load
    return loads(fp.read(),
           ^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/json/__init__.py", line 346, in loads
    return _default_decoder.decode(s)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/json/decoder.py", line 337, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/json/decoder.py", line 355, in raw_decode
    raise JSONDecodeError("Expecting value", s, err.value) from None
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
```

No `tag_name` or `published_at` was read. A 504 is a gateway timeout on that one request; it does not show whether the address answers this machine at other times.

R2 — taken once, started 2026-12-25T07:19:26Z, from the staged tree before the commit. `coins-live.log`, exit 0, SHA-256 `ca6c75f738d402f10ef45a947d0c2693c8717dd3585370e6e5df4104abf05e45`, whole:

~~~
Binance · Bybit · OKX · данные на 07:00 UTC
```
Открытый интерес  $11.0 млрд
OI за сутки, в монетах +0.9%
Позиции:       без изменений
Покупатели/продавцы  50%/50%
Funding, средний 8ч +0.0067%
Ликвидации 24ч    $118.0 млн
  лонгов           $33.0 млн
  шортов           $85.0 млн
```
⚪ Открытых позиций почти столько же, сколько сутки назад, шорты ликвидируют чаще
{'binance': 0.58, 'bybit': -0.73, 'okx': 5.83} binance 4h -0.59 ordinary 1.75 []
~~~

Reading: three venues in the head, each with a `day` figure; ordinary 1.75, above zero; no note. Matches R2. No venue was asked again.

## Validation
- `kit open`: `ready: PASS`, `number: PASS`, `fingerprint: PASS`, `host: PASS the VPS`, `open: PASS`.
- G1: `selftest-base.log` `ac97a180002c22d3fe96dd75b85a43b21a5eebdb674edf5539e0bf23eb3658f0`; its exit code was not captured, because the session cut the kit's output to its last lines. The closing line is G1's.
- V1: `stage: PASS branch claude/tz-100-open-interest-in-coins · 3 file(s) staged = manifest`.
- V2: `syntax.log` exit 0, 0 lines.
- V3: `selftest.log` `78df7b6890a77db830957c5dbd31a45427608a5953998eba575e507366f067b0`, exit 0. `sections.log` `cb18a748a6f1e28e1597f7680c446e8e80a051dd49c068269eca2a75e5ece5fc`, exit 1 (`diff`'s own).
- V4: `git status --porcelain --untracked-files=no` after the commit: 0 lines.
- `units: PASS 26 crypto unit(s) read · none transient`.

## Test Results
- G1: `selftest: sections 39 checks 1334 failed 0 empty 0` — as registered.
- G2: `selftest: sections 40 checks 1361 failed 0 empty 0` — as registered. `sections.log` whole:

```
28c28
< section AB: checks 144 failed 0
---
> section AB: checks 145 failed 0
32c32
< section AF: checks 161 failed 0
---
> section AF: checks 162 failed 0
39a40
> section AN: checks 25 failed 0
```

- G3: registers nothing; the Architect's, from the next press.

## Deviations
- **The shipped patch was printed in the session,** in part, before the contract's reading rules (§15) had been read. It was not edited; `stage` found its bytes and all three results equal to the manifest.
- The session did not run on the header's model (Sonnet 5.6); effort was medium, as the header asks. `kit usage` holds no line that would show the model.
- The main checkout `/root/crypto-auto` could not fast-forward: its untracked `.claude/settings.json` would be overwritten by the tracked one. It was left as found, and the run used a linked worktree `.claude/worktrees/tz-100` at detached `origin/main`. The worktree remains.
- The commit message is §7's line followed by the `Co-Authored-By: Claude Code` trailer, as on TZ-99's commit.

## Pre-existing Issues
- The main checkout's untracked `.claude/settings.json` still lacks `"autoMemoryEnabled": false` (contract §2), as TZ-99's report states; this session's harness offered auto memory and nothing was written to it. The checkout's `main` stands at `93dd62c`. Not changed.

## Remaining Risks
- In R2 the venues disagree: OKX +5.83 %, Binance +0.58 %, Bybit −0.73 %. The block's +0.9 % is their sum on their level, and its class, «без изменений», is within the ordinary 1.75. Why OKX stands apart was not investigated.
- In R2's block the label «OI за сутки, в монетах» is longer than its column, so its value stands out of line with the rows above and below; «Покупатели/продавцы» does the same. Display only.
- The deployer's install was not observed: nothing is installed from a branch.

## Commit
`TZ-100: vps — BTC's open interest is counted in coins, its takers in one unit` — three files under `vps/`, commit `389301dda16db5946673ff1544060974190a305e`, pushed.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/85

## CI Execution
`Bench gate` ran on GitHub for `389301d`: run 51746433720 (push) `success`; run 51746438602 (pull_request) `success`. No CI step executes `vps/selftest.py`; its results above are local, on the VPS.

## Final Repository State
Branch `claude/tz-100-open-interest-in-coins` pushed at `389301d`; pull request 85 open. **NOT IN EFFECT UNTIL MERGED.** Fingerprints taken against detached `HEAD` `852a59d`.

## Fingerprints
```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-25-a.**`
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
fingerprint: added ANALYST-INSTRUCTIONS.md 2151 735100a461bc9e6fac019df8a22ba620 = header
fingerprint: added vps/press.py 2220 1a4172b85893c9dbb2859e1998446ad2 = header
fingerprint: added vps/score.py 957 de684c5f925a9ab201c2cdc56ead0b02 = header
fingerprint: added vps/selftest.py 7707 3f8c104c1cb88c857c816cc9afc5eb3d = header
fingerprint: map 2803 lines md5 2650f80e4bbcaee68e3b288b9230ea5f revision 2026-12-25-a
fingerprint: PASS revision 2026-12-25-a · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 2650f80e
```

## Tokens
Absent — the measurement was not obtained:

```
usage: transcripts 0 file(s) under no project directory
usage: selector tz TZ-100 · sessions 0 · records 0 · unreadable lines 0 · subagent calls of no trigger 0
usage: FAIL no assistant usage matches -- the measurement is absent, and the report says so
```
