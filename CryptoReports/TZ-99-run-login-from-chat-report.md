# Implementation Report — TZ-99

## Status
COMPLETED

## Inbound Filing
None.

## Scope Executed
Branch TZ. R1, R2, G1, the §6 patch by `kit stage`, V1–V5, commit, push, pull request. No login was minted, tried, read or replaced; `vps/login.py` ran only inside the selftest's stand-in; no message was sent; no unit, timer or service was started, stopped, enabled or installed.

## Files Created
`vps/login.py`, `vps/units/crypto-login.service`, `vps/units/crypto-login.path`, `vps/units/crypto-login-check.service`, `vps/units/crypto-login-check.timer`.

## Files Modified
`vps/run.py`, `vps/common.py`, `vps/bot.py`, `vps/press.py`, `vps/cleanup.py`, `vps/install.sh`, `vps/manifest`, `vps/selftest.py`.

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
The thirteen files are §6's patch applied by `kit stage`; no hand edit.

R1 — `refused.log`, SHA-256 `8bc92f5625c5fb2fcc1d5babafde60a75ca3b1e71cc46b6d2958daf981dcf61a`, whole:

```
2026-12-24T10:39:02+00:00 vultr python3[3253791]: crypto-run: sessions finished=0 ended=0 kept=1
2026-12-24T10:39:02+00:00 vultr python3[3253791]: crypto-run: limits unit=crypto-run.service mem_available=171753472 swap_free=2523029504 budget=704643072 memory_max=167772160 memory_swap_max=536870912 set=0
2026-12-24T10:39:42+00:00 vultr python3[3253795]: crypto-run: press: stem=2026-12-24 gate=0 cards=0 refused=2 reads=208 seconds=26.4 brief_bytes=5556 sha256=2ce5c9755091 book=list_31/31_outside_17/17 coingecko=ok deriv=ok_binance,bybit,okx etf=stands liq=short_binance,bybit;_okx_pages_23.5h map=ok_180_bars positioning=read_33_unread_0 production=ok score=ok structural=2026-12-23.jsonl_ok whales=ok_2/2
2026-12-24T10:39:52+00:00 vultr python3[3253795]: crypto-run: requests=1 admitted=yes waited_s=0 writer_exit=0 claude_exit=1 is_error=true num_turns=1 duration_ms=2408 denials=0 answer_chars=0 log=-
2026-12-24T10:39:52+00:00 vultr python3[3253795]: crypto-run: models=- unpinned=- denied_tools=- subtype=success api_error_status=401 terminal_reason=api_error stop_reason=stop_sequence
2026-12-24T10:39:52+00:00 vultr python3[3253795]: crypto-run: memory_max=167772160 memory_swap_max=536870912 mem_available=173359104 swap_free=2523029504 memory_peak=167772160 memory_swap_peak=9809920 input_tokens=0 output_tokens=0 cache_read_tokens=0 cache_creation_tokens=0 cost_usd=0
2026-12-24T10:39:52+00:00 vultr python3[3253795]: crypto-run: press_exit=0 press_pushed=yes record=2
2026-12-24T10:40:13+00:00 vultr python3[3254429]: crypto-run: sessions finished=0 ended=0 kept=1
2026-12-24T10:40:13+00:00 vultr python3[3254429]: crypto-run: limits unit=crypto-run.service mem_available=249552896 swap_free=2495643648 budget=704643072 memory_max=167772160 memory_swap_max=536870912 set=0
2026-12-24T10:40:53+00:00 vultr python3[3254433]: crypto-run: press: stem=2026-12-24-2 gate=0 cards=0 refused=2 reads=208 seconds=27.8 brief_bytes=5564 sha256=4658f9236366 book=list_31/31_outside_17/17 coingecko=ok deriv=ok_binance,bybit,okx etf=stands liq=short_binance,bybit;_okx_pages_23.5h map=ok_180_bars positioning=read_33_unread_0 production=ok score=ok structural=2026-12-23.jsonl_ok whales=ok_2/2
2026-12-24T10:41:02+00:00 vultr python3[3254433]: crypto-run: requests=1 admitted=yes waited_s=0 writer_exit=0 claude_exit=1 is_error=true num_turns=1 duration_ms=2212 denials=0 answer_chars=0 log=-
2026-12-24T10:41:02+00:00 vultr python3[3254433]: crypto-run: models=- unpinned=- denied_tools=- subtype=success api_error_status=401 terminal_reason=api_error stop_reason=stop_sequence
2026-12-24T10:41:02+00:00 vultr python3[3254433]: crypto-run: memory_max=167772160 memory_swap_max=536870912 mem_available=248393728 swap_free=2495643648 memory_peak=167772160 memory_swap_peak=10182656 input_tokens=0 output_tokens=0 cache_read_tokens=0 cache_creation_tokens=0 cost_usd=0
2026-12-24T10:41:02+00:00 vultr python3[3254433]: crypto-run: press_exit=0 press_pushed=yes record=1
```

Reading: two runs, each `admitted=yes waited_s=0 is_error=true num_turns=1 api_error_status=401`. The line before each is `sessions finished=0 ended=0 kept=1`. At the `limits` line `mem_available` / `swap_free` were 171753472 / 2523029504 (10:39:02Z) and 249552896 / 2495643648 (10:40:13Z). Matches R1.

R2 — `login-file.log`, SHA-256 `45bc112add5061c3429a1172af3989be26d82452186ebf341347adbcd58ba487`:

```
2026-12-21 21:30:45.125133898 +0000 600 root:root 109
```

Reading: mode 600, `root:root`, dated 2026-12-21 21:30:45 UTC, before both refusals: the file has not been renewed since the refused login.

## Validation
- `kit open`: `ready: PASS`, `number: PASS`, `fingerprint: PASS`, `host: PASS the VPS`, `open: PASS`.
- G1: `selftest-base.log` `b6b85b4ffc4ef8bbccfc501fb827fc379d1f3bd5ed5f5dba3c7b39782299f9c1`, exit 0.
- V1: `stage: PASS branch claude/tz-99-run-login-from-chat · 13 file(s) staged = manifest`.
- V2: `syntax.log` exit 0, 0 lines.
- V3: `selftest.log` `ac97a180002c22d3fe96dd75b85a43b21a5eebdb674edf5539e0bf23eb3658f0`, exit 0. `sections.log` `2e3e3774bbca87cd10e87d383e56b47fb8f588894ebe0daade2048fef6788f94`, exit 1 (`diff`'s own).
- V4: `units-verify.log` exit 0, 0 lines.
- V5: `git status --porcelain --untracked-files=no` after the commit: 0 lines.
- `units: PASS 22 crypto unit(s) read · none transient`.

## Test Results
- G1: `selftest: sections 38 checks 1221 failed 0 empty 0` — as registered.
- G2: `selftest: sections 39 checks 1334 failed 0 empty 0` — as registered. `sections.log` whole:

```
38a39
> section AM: checks 113 failed 0
```

- G3: not measurable until the merge and the renewal; the Architect's.

## Deviations
- The main checkout `/root/crypto-auto` could not fast-forward: its untracked `.claude/settings.json` would be overwritten by the tracked one. That file was left as found, and the run used a linked worktree `.claude/worktrees/tz-99` at detached `origin/main`. The worktree remains.
- The commit message is §7's line followed by the `Co-Authored-By: Claude Code` trailer, as on TZ-98's commits.

## Pre-existing Issues
- The main checkout's untracked `.claude/settings.json` holds `permissions.defaultMode: auto` and lacks `"autoMemoryEnabled": false` (contract §2), so a session started there does not get that setting from it; this session's harness offered auto memory. Nothing was written to it. The checkout's `main` was at `93dd62c`, behind `origin/main`. Not changed.

## Remaining Risks
- The login dated 2026-12-21 is still the one on the host. After the merge and the deploy the Boss sends «ВХОД»; until then a press is refused as before.
- The deployer's install of the four units was not observed: nothing is installed from a branch.

## Commit
`TZ-99: vps — a press no session answered names its cause, and the run's login is renewed from the owner's chat` — thirteen files under `vps/`, commit `8224a45558ffec2a2a0b3e8d481473d54c944913`, pushed.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/84

## CI Execution
`Bench gate` ran on GitHub for `8224a45`: run 51646447050 (push) `success`; run 51646462366 (pull_request) `success`. No CI step executes `vps/selftest.py`; its results above are local, on the VPS.

## Final Repository State
Branch `claude/tz-99-run-login-from-chat` pushed at `8224a45`; pull request 84 open. **NOT IN EFFECT UNTIL MERGED.** Fingerprints taken against detached `HEAD` `7647a5f`.

## Fingerprints
```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-24-a.**`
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
fingerprint: added vps/run.py 567 e5de7e016349361efcb978ee5517cd92 = header
fingerprint: added vps/common.py 421 31fe2a2233fdec72f4acce191d30931c = header
fingerprint: added vps/bot.py 496 2bf99362c01bf0fc638c7352c64aea91 = header
fingerprint: added vps/press.py 2166 23208d9d74c3fb15f6d1790de766c24a = header
fingerprint: added vps/cleanup.py 201 36721fa33b5a6332c6adbb617b195207 = header
fingerprint: added vps/install.sh 338 9f7d51d646f957bd62622b1bd4e10b8e = header
fingerprint: added vps/manifest 14 d7a50424730f1a0337f6de0aad7e3c23 = header
fingerprint: added vps/selftest.py 7229 b4c91af36ce5b62d5ec68e4670c475e7 = header
fingerprint: map 2796 lines md5 b876fcfd1a3c60c5972b8ae50c4a46e4 revision 2026-12-24-a
fingerprint: PASS revision 2026-12-24-a · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 b876fcfd
```

## Tokens
Absent — the measurement was not obtained:

```
usage: transcripts 0 file(s) under no project directory
usage: selector tz TZ-99 · sessions 0 · records 0 · unreadable lines 0 · subagent calls of no trigger 0
usage: FAIL no assistant usage matches -- the measurement is absent, and the report says so
```
