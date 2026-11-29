# Implementation Report — TZ-89

## Status
COMPLETED. Every item of §4 ran; G1, G2, G3 and G5 hold as registered; G4 and G6 are readings and are stated below.

## Inbound Filing
None. `CryptoTZ/TZ-89-liq-stamp-check.md`, its patch and its reading script were found at their canonical names on `origin/main`.

## Scope Executed
**Branch TZ** (contract §8): three repository files besides the report. Branch `claude/tz-89-liq-stamp-check`, from `origin/main` at `9df0944` (the TZ's Base is `6cbc314` with this delivery's uploads; the patch applied to `9df0944` and every result file matched the manifest).
On the VPS, as authorised: R0 read `/var/lib/crypto-auto/deriv.json` and wrote nothing; R1 ran one transient unit `crypto-tz89-liq` under `--wait --collect` in the scratch directory `/var/lib/crypto-tz89-r1`, removed afterwards. No persistent unit, timer or service was started, stopped, enabled or installed.

## Files Created
None.

## Files Modified
`vps/liq.py` (389 → 466 lines), `vps/press.py` (2141 → 2147), `vps/selftest.py` (6197 → 6351), by the shipped patch alone — `git show --stat`: 3 files changed, 257 insertions, 20 deletions.

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
`kit stage TZ-89` put the shipped patch on the branch. No hand edit was made to any file of the branch. The patch carries the TZ's §1 and §5: `split()`, `strays()`, `V = 2`, `STRAY_MS`, `Store.stray()`, the cover restart in `window()`, the stray log line once per connection, `press.read_liq()` reading `v` 2 and printing the stamp check, and selftest section AJ with section AH's version check at 2.

## Validation
- **V1** `kit stage TZ-89`: `stage: PASS branch claude/tz-89-liq-stamp-check · 3 file(s) staged = manifest` — `vps/liq.py` 466 lines `0742d96bc9b63898`, `vps/press.py` 2147 lines `1ec51f9627a2922f`, `vps/selftest.py` 6351 lines `c538c690907241ed`, each equal to the manifest.
- **V2** `kit log pycompile`: exit 0, lines 0, sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- **V3** `kit log selftest`: exit 0, lines 39, sha256 `95b7103a28b999f8e294c9e0e0e85f4fea163f6632d773ec2543e1581f38364d`; closing line `selftest: sections 36 checks 1151 failed 0 empty 0`, `section AJ: checks 18 failed 0`, AH 32 and AI 23. `kit log sections` (the diff of every `section` line of the baseline against the patched run without AJ): exit 0, lines 0, sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- **V4** R0 — below.
- **V5** R1 — below.
- **V6** `kit units`: `units: PASS 21 crypto unit(s) read · none transient`, run after R1 and again before the report; `git status --porcelain --untracked-files=no` after the commit: 0 lines.
- Baseline, before the patch: `kit log selftest-base`: exit 0, lines 38, sha256 `b2631a27d89ae1c0522249ddfae83e5cc9ab27be0f8d73d994212c5a0d2452bc`; closing line `selftest: sections 35 checks 1133 failed 0 empty 0`.
- Python 3.12.3 on this host. `index.html` and `main.py` untouched, so no `main.py`/`<script>` compile check applies; no CI file touched, so no negative test applies.

Logs, by name and SHA-256, none pasted: `selftest-base` `b2631a27…52bc` · `liq-r0` `6fddb7d0cb5121f6802bb0d82244f39ec2a737df8d486636c15580c0d73937ed` · `pycompile` and `sections` (both empty) as above · `selftest` as above · `liq-r1` `691f5a9865054479bbc89f10edc4d1ec1b3133c667daada42a53192771f0549f` · `liq-r1-record` `b7ed481e1ea773f7236ca9271f6fff043fd897c4f51d2c95becfe103727f3133`.

## Test Results
| Gate | Registered | Measured |
|---|---|---|
| G1 | `sections 35 checks 1133 failed 0 empty 0` | equal |
| G2 | `sections 36 checks 1151 failed 0 empty 0`, AJ 18, every other section equal to G1's log | equal; the section diff has 0 lines |
| G3 | R0 exits 0, a header line and one line per venue | holds: exit 0, 4 lines (header and binance, bybit, okx) |
| G4 | a reading | below |
| G5 | R1 exits 0 at `--minutes 10` under `MemoryMax=128M`, the closing line names the three venues each with `strays` and a `maxrss_kib` under 131 072, the record reads `v 2` | holds: exit 0, `Service runtime: 10min 758ms`, `Memory peak: 2.2M`, closing line `binance … strays 0 … | bybit … strays 0 … | okx … strays 2 … | maxrss_kib 27520`, record `v 2` |
| G6 | a reading | below |

**G4 — R0, the deployed record, read 2026-11-29T19:27Z.** The record reads `v 1`, `ts 2026-11-29T19:27:27Z`, no `strays` field. All three venues: state `live`, connects 1, one span of 10.05 h (−10.05 h to −0.00 h), covered 10.04 h.
- binance: buckets 182, events 611, stamped −10.02 h to −0.09 h, outside every span 0.
- bybit: buckets 89, events 1127, stamped −9.92 h to −0.06 h, outside every span 0.
- okx: buckets 64, events 228, stamped **−24.31 h** to −0.09 h, **outside every span 6**; `h24` n 225, covered 10.04 h.

**G6 — R1, the patched collector, 2026-11-29T19:28:43Z to 19:38:44Z.** Events bucketed: binance 5, bybit 2, okx 2 (its `h24` n 2). Strays: binance 0, bybit 0, okx 2 in 2 minutes, arrival less stamp 96 591.0 to 96 636.0 s. The log line `liq: okx stray, its arrival less its stamp 96591.0 s` appears once. okx `h24` covered 0.0 h against 0.15 h for binance and bybit. Binance's and Bybit's events all lay within `STRAY_MS`. R1's record `ts 2026-11-29T19:38:43Z`, `v 2`.

## Deviations
1. **A shipped file was printed.** The first inspection command of the session `cat`-ed `CryptoTZ/TZ-89-liq-stamp-check.patch` and the reading script alongside the TZ; the patch's text then entered the session's context in part, through a saved tool result. Contract §15 reads the TZ's shipped files never. Nothing was edited, and nothing was applied from the printed text: the code on the branch is `kit stage`'s. The session's tokens include that text.
2. **`KIT_DIR` set to the session's scratchpad** for every kit call, in place of the default `/tmp/kit`, which holds earlier sessions' logs under the same names. §4's V3 `diff` command names `/tmp/kit/selftest-base.log` and `/tmp/kit/selftest.log`; the same two files were read from `$KIT_DIR`.
3. **One-TZ-per-conversation rule:** the conversation held no earlier TZ. The one model in `kit usage` is `claude-sonnet-5-5`, the header's Sonnet 5.5.

## Pre-existing Issues
`kit close`'s secrets block closed `PASS · 0 value hits · 1 pattern warning(s)`: 7 strings of the anthropic-key shape in `vps/selftest.py`. Proven pre-existing: `git show origin/main:vps/selftest.py` holds the same 7 (lines 607, 608, 1033, 1208, 2563, 4334, 5590 on the branch), and the patch adds 0. Each is a fixture the selftest plants itself — a fake `sk-ant-oat01-` prefix with `os.urandom(6).hex()` appended — not a credential value. Not fixed (§12).

## Remaining Risks
- **Not in effect until the merge and the deployer's install.** The deployed record is `v 1`: the patched collector starts a new record at its first start, so every venue's covered hours restart from zero and no venue counts for the record until its cover reaches 24.0 again.
- **No CI step executes `vps/selftest.py`.** G1 and G2 are local runs on this host (Python 3.12.3); the Bench gate's success below says nothing about them.
- R1's live evidence of the stray path is two OKX strays in ten minutes; Binance's and Bybit's streams produced seven events between them in the same ten minutes.

## Commit
Branch commit, one, the TZ's message verbatim: `TZ-89: vps — the liquidation record checks each stamp against its arrival` — contents: `vps/liq.py`, `vps/press.py`, `vps/selftest.py`, by the shipped patch. Pushed: `d08f9d3960d37153a0f5477d9b9e6f7fda36802f`.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/74 — `TZ-89: vps — the liquidation record checks each stamp against its arrival`, base `main`, head `claude/tz-89-liq-stamp-check`.

## CI Execution
Read with `gh` before this report was written. Workflow **Bench gate** (`bench.yml`) ran on a runner twice for head `d08f9d3`: run 46302064478, event `push`, conclusion `success`; run 46302074628, event `pull_request`, conclusion `success`. `main.yml` did not run: its `paths` allow-list is `main.py` and `.github/workflows/main.yml`, read before the push, and neither changed. `calib.yml`, `backtest_bench.yml` and `journal.yml` did not run: their triggers name neither the pushed paths nor this event. No step of any workflow executes `vps/selftest.py`.

## Final Repository State
The pushed branch `claude/tz-89-liq-stamp-check` holds one commit, `d08f9d3960d37153a0f5477d9b9e6f7fda36802f`, on `9df0944fc9f0cea7772e5d38bfc3752da2875587`; pull request 74 is open. The fingerprints below were taken against the checkout at detached `HEAD` `9df0944fc9f0cea7772e5d38bfc3752da2875587`. Transient unit `crypto-tz89-liq` is gone and `/var/lib/crypto-tz89-r1` is removed. **NOT IN EFFECT UNTIL MERGED.**

## Fingerprints
```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-11-29-b.**`
fingerprint: anchor direction engine     map line 52 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 53 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 54 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 55 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 56 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 57 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 3799 4e71da9badca3ccae85b656fdc3773e8 = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added vps/liq.py 389 a27f321a302dffd04df717c1d6b519bf = header
fingerprint: added vps/press.py 2141 953d8aeb99f9fd69346b3c76fd77082c = header
fingerprint: added vps/selftest.py 6197 a1fba13a33035dd353979dd8ab555eaa = header
fingerprint: map 2777 lines md5 c4ed2ad554b28d3a0a2b536911100c88 revision 2026-11-29-b
fingerprint: PASS revision 2026-11-29-b · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 c4ed2ad5
```
The three added files are measured at the base `9df0944`, before the patch; their bytes after it are V1's manifest lines.

## Tokens
```
usage: transcripts 1 file(s) under /root/.claude-diva/projects/-root-crypto-auto--claude-worktrees-bridge-cse-01GFB2X7sqELrhhQp87sGkuM
usage: selector tz TZ-89 · sessions 1 · records 207 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-sonnet-5-5 calls 27 input 58 cache_creation 75760 cache_read 2923657 output 13487
usage: PASS calls 27 (main chain 27) input 58 cache_creation 75760 cache_read 2923657 output 13487 · peak context 129601 · 2026-11-29T19:27:21.251Z to 2026-11-29T19:40:17.385Z
```
