# Implementation Report — TZ-93

## Status
COMPLETED

## Inbound Filing
None.

## Scope Executed
Branch TZ (contract §8): two repository files besides the report, by §6's patch via `kit stage`. Nothing was done on the VPS (item 15); no unit, timer or service was started or left.

## Files Created
None.

## Files Modified
- `vps/whales.py` — 1576 → 1656 lines, SHA-256 `74bd6eee9215f10b…` = manifest.
- `vps/selftest.py` — 7026 → 7105 lines, SHA-256 `534822a290d48fb8…` = manifest.

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
`kit stage TZ-93` applied `CryptoTZ/TZ-93-whale-cards.patch` onto branch `claude/tz-93-whale-cards`, cut from `origin/main` at `bf7c0da`. No hand edit was made. Nothing outside the two named files changed.

## Validation
- Baseline (G1), `kit log selftest-base`: `section AL: checks 55 failed 0`, `selftest: sections 38 checks 1204 failed 0 empty 0`. Log `selftest-base.log`, SHA-256 `8486ea57e00671330ed1b6f8596a87d6ff627a21156263a7619c53d4e9447533`.
- V1, `kit stage TZ-93`: `stage: PASS branch claude/tz-93-whale-cards · 2 file(s) staged = manifest`.
- V2, `kit log pycompile -- python3 -W error -m py_compile vps/whales.py vps/selftest.py`: `exit 0 lines 0`, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty output).
- V3, `kit log selftest`: exit 0. `section AL: checks 59 failed 0`, `selftest: sections 38 checks 1208 failed 0 empty 0` = G2. Log `selftest.log`, SHA-256 `7c322bfc285befc69427dd112bed44d014d49a8c39ab14c6b02f86c9ca412c24`.
- V3, section-line diff excluding AL (`kit log sections --sh`): `exit 0 lines 0`, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. Every other section's line equals G1's.
- V4, `git status --porcelain --untracked-files=no` after the commit: 0 lines.
- Python used: 3.12.3.

## Test Results
`vps/selftest.py`: 1208 checks, 0 failed, 0 empty. Section AL has 59 checks, four more than baseline.

## Deviations
- The commit message is the TZ's §7 line verbatim, followed by the session's `Co-Authored-By` attribution trailer.
- `kit usage` shows one session and one model, `claude-sonnet-5-5`, as the header names.

## Pre-existing Issues
`kit close` warns of 7 anthropic-key-shaped patterns in `vps/selftest.py`; `git grep sk-ant` counts the same 7 on `origin/main` before this change, and 0 secret values were found (`values 11 · 0 value hits`). Not touched.

## Remaining Risks
- G4 is the owner's reading: his press of 🐋1 and 🐋2 after the deployer installs the merge, and his pick. It is not this session's.
- No CI step executes `vps/selftest.py`; the selftest ran locally only.

## Commit
Implementation commit on `claude/tz-93-whale-cards`, message: `TZ-93: vps — the whale panels as cards: whale 1 in the guard bot's style, whale 2 in the feed's own`. It carries `vps/whales.py` (298 lines changed) and `vps/selftest.py` (187 lines changed): 322 insertions, 163 deletions in all. It was pushed before this section was written.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/78 — titled as §3 step 5 fixes, body naming this TZ.

## CI Execution
Local: `vps/selftest.py` and `py_compile`, as above. On a runner: `bench.yml` is triggered on `claude/**` pushes and on the pull request, and its two runs were `pending` when read (`gh pr checks 78`). No conclusion was read, so none is stated. `main.yml` (allow-list `main.py`, `main.yml`) and `calib.yml` (`bench/exhaustion_calib.py`) are not triggered by this change's paths. `journal.yml` and `backtest_bench.yml` are schedule/manual only.

## Final Repository State
Branch `claude/tz-93-whale-cards`, pushed, one commit over `bf7c0da`, tracked tree clean. The fingerprints were taken against detached `HEAD` at `bf7c0da`. **NOT IN EFFECT UNTIL MERGED.**

## Fingerprints
- `fingerprint: PASS revision 2026-12-03-b · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 464c2616`
- `fingerprint: map 2781 lines md5 464c2616c95e3ad23f7285c2f411ad52 revision 2026-12-03-b`
- `fingerprint: map table rows 7 · header rows 7 · compared 7`
- `fingerprint: anchor revision             map line 17 · quoted yes · matched **Revision 2026-12-03-b.**`
- `fingerprint: anchor direction engine     map line 52 · quoted yes · matched ### 3.12 Direction engine — veto cascade`
- `fingerprint: anchor catalyst registry    map line 53 · quoted yes · matched ### 3.15 Catalyst registry`
- `fingerprint: anchor exhaustion measure   map line 54 · quoted yes · matched ### 3.16 List exhaustion — the day-range measure`
- `fingerprint: anchor analytical engine    map line 55 · quoted yes · matched ## 11. Analytical engine`
- `fingerprint: anchor squeeze block        map line 56 · quoted yes · matched ### 3.17 «РИСК ВЫНОСА» — the day's own risk`
- `fingerprint: anchor newest invariant     map line 57 · quoted yes · matched 74. **A chat is handed off only under a marker`
- `fingerprint: file index.html 3799 4e71da9badca3ccae85b656fdc3773e8 = map`
- `fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map`
- `fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map`
- `fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map`
- `fingerprint: added vps/whales.py 1576 ae213abe0b1e11135bbd04d7d1418eda = header`
- `fingerprint: added vps/selftest.py 7026 50083fb37130a0a58a136e8bc21a9852 = header`

## Tokens
usage: selector tz TZ-93 · sessions 1 · records 89 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-sonnet-5-5 calls 11 input 22 cache_creation 48603 cache_read 885051 output 2889
usage: PASS calls 11 (main chain 11) input 22 cache_creation 48603 cache_read 885051 output 2889 · peak context 95592 · 2026-12-03T21:37:50.719Z to 2026-12-03T21:38:44.783Z
units: PASS 22 crypto unit(s) read · none transient
