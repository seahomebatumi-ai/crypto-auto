# Implementation Report — TZ-92

## Status
COMPLETED. Every validation item V1–V4 passed, G1 and G2 were read as registered, and the pull request is open. The hosted gate's two runs on the implementation commit are `success` (see `## CI Execution`). G5 is the owner's reading after the merge, never this session's, and is open by its own definition.

## Inbound Filing
None.

## Scope Executed
**Branch TZ** (contract §8): the TZ authorises two repository files besides its report. §4a steps 1–8 ran in order: `open`, baseline, `stage`, V2–V4, commit, push, pull request, `usage`/`units`, report. The only code written was `kit stage`'s application of §6's patch; no hand edit was made to any shipped byte.

## Files Created
None.

## Files Modified
| Path | Lines before → after | SHA-256 after |
|---|---|---|
| `vps/whales.py` | 1401 → 1576 | `804cbc3ba3e2d397affc5c189e327dd791deb0ea39ce741b6aeb2ffa794af61a` |
| `vps/selftest.py` | 6757 → 7026 | `90cfb64d1323cd8c448f0cb6be975695af6f109eba36ec9bb01be4e373a7fa1a` |

`git show --stat` of the implementation commit: 2 files changed, 711 insertions, 267 deletions (`vps/selftest.py` 313, `vps/whales.py` 665).

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
`kit stage TZ-92` created `claude/tz-92-whale-display` from `origin/main` at `0f66546`, ran `git apply --check` on `CryptoTZ/TZ-92-whale-display.patch` and applied it to the index. The patch and the TZ's shipped file were not opened or edited (§15 reading rules). Nothing under `vps/paper.py`, the map, the contract, the kit, any unit, `analyst/**`, `index.html`, `main.py`, `catalysts.json`, the benches or any workflow was touched. No VPS action was taken: no unit, timer or service was started, stopped, enabled or installed.

## Validation
- **Baseline (G1):** `kit log selftest-base -- python3 vps/selftest.py` — exit 0, 41 lines, sha256 `016732f7fae9dc289320f65a58956d5012eeb51ca35df312958ae974a2f00e8b`. Last line `selftest: sections 38 checks 1193 failed 0 empty 0`; `section AL: checks 44 failed 0`. Equal to G1.
- **V1:** `stage: PASS branch claude/tz-92-whale-display · 2 file(s) staged = manifest`. Shipped patch 89553 bytes, sha256 `7227034888c940c5…` = manifest; both result files' lines and SHA-256 = manifest.
- **V2:** `kit log pycompile -- python3 -W error -m py_compile vps/whales.py vps/selftest.py` — exit 0, 0 lines, sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- **V3, selftest:** `kit log selftest -- python3 vps/selftest.py` — exit 0, sha256 `8486ea57e00671330ed1b6f8596a87d6ff627a21156263a7619c53d4e9447533`. Last line `selftest: sections 38 checks 1204 failed 0 empty 0`; `section AL: checks 55 failed 0`. Equal to G2.
- **V3, other sections:** `kit log sections --sh -- "diff <(…baseline minus AL) <(…patched minus AL)"` — exit 0, 0 lines, sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. Each side held 38 `^section ` lines before AL was excluded, so the empty diff compared 37 sections and not nothing.
- **V4:** `git status --porcelain --untracked-files=no` after the commit — 0 lines.
- **§8 path check, before the first push:** `.github/workflows/main.yml` `on.push.paths` read in the checkout — still an allow-list of exactly `main.py` and `.github/workflows/main.yml`.

## Test Results
`vps/selftest.py`: 38 sections, 1204 checks, 0 failed, 0 empty — section AL 55 checks (44 before), 11 new, every other section's line identical to the baseline log. Run under Python 3.12.3 only; the TZ's pre-send record carries 3.11 and 3.13 as well, and this session did not repeat them. No session step contacted Telegram: section AL exercises the marks' code against its own fixtures (its `whales: marks …` lines are in `selftest.log`).

## Deviations
None from the TZ's run order. Three procedural notes, none a departure from a rule:
- The session began in a linked worktree on a local branch behind `origin/main` (at the TZ-91 report commit), so the TZ file was absent. Per §3 it was fetched and the worktree branch fast-forwarded (`git merge --ff-only origin/main`) before the contract and the TZ were read; `kit open` then detached `HEAD` at `origin/main` as its `ready` block does where another worktree holds `main`.
- The implementation commit's message is the TZ's `## Commit Message` verbatim (§8) and carries no trailer line.
- This conversation held no earlier TZ; `kit usage`'s one model is the header's model.

## Pre-existing Issues
None in the work. `kit open` measured the map's four files at the map's lines and MD5 (0 differ) and both added files at the header's.

One `kit close` warning, proved pre-existing and left as it is (§12): `secrets: WARN review origin/claude/tz-92-whale-display:vps/selftest.py: 7 anthropic key pattern(s)`. `git show origin/main:vps/selftest.py | grep -cE 'sk-ant-[A-Za-z0-9_-]+'` = 7 and the same command on the branch = 7, so the patch added and removed none. Each hit is a literal `sk-ant-oat01-selftest…` prefix with `os.urandom(6).hex()` appended at run time (lines 611, 612, 1037, 1212, 2413, 4181, 5470 of the patched file), a planted value for the selftest's own secret-leak checks and not a credential. The same `close` line reports `values 11 · 0 value hits`, and `close: PASS`.

## Remaining Risks
- **G5 is open.** The coloured marks and the set's creation by `createNewStickerSet` depend on Telegram's live behaviour (a bot's custom emoji in a private chat, the owner's Premium, the set's name); this session made no call to Telegram, and the first reading is the owner's first panel after the deployer installs the merge. A 📈 or 📉 on a card's price means the marks are off, and the service journal's `whales: marks …` line names why.
- The patched code has run in this session under one Python version (3.12.3).
- No CI step executes `vps/selftest.py` (the workflows' other `--selftest` references are `backtest_bench.py`, `exhaustion_calib.py` and `analyst/live-gate.sh`), so the selftest result above is a local run only.

## Commit
Implementation commit, on `claude/tz-92-whale-display`, pushed; hash `36703cd8f3afe5bd65a38482e30224cf072cbf7c`:
`TZ-92: vps — the whale feed's layout: no line wraps, the price's colour mark, the panel's last ten actions`
Contents: `vps/whales.py` and `vps/selftest.py` as §6's patch writes them. The report's own commit is `TZ-92: report` and carries this file alone.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/77 — titled `TZ-92: vps — the whale feed's layout: no line wraps, the price's colour mark, the panel's last ten actions`, base `main`, head `claude/tz-92-whale-display`, body naming TZ-92. Not merged by this session (§8).

## CI Execution
Read with `gh run list --branch claude/tz-92-whale-display` after the push, on commit `36703cd`:
- `Bench gate`, event `push`, run `47192527225` — completed, `success`.
- `Bench gate`, event `pull_request`, run `47192558017` — completed, `success`.

No other workflow ran: `main.yml` is a `paths` allow-list that excludes `vps/**` and fires on `main` only; `calib.yml` filters on `bench/exhaustion_calib.py` and its own file; `backtest_bench.yml` and `journal.yml` are dispatch and schedule only. `Bench gate` has no step that runs `vps/selftest.py`, so the two successes are not a result of this TZ's selftest.

## Final Repository State
Branch `claude/tz-92-whale-display` at `36703cd8f3afe5bd65a38482e30224cf072cbf7c`, pushed, equal to its remote, one commit ahead of `0f66546`, changing `vps/whales.py` and `vps/selftest.py` only. **NOT IN EFFECT UNTIL MERGED.** The fingerprints below were taken against a clean detached `HEAD` at `0f66546` = `origin/main` at that moment.

## Fingerprints
```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-03-b.**`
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
fingerprint: added vps/whales.py 1401 be653ac54d8bc09fd729cbb8dd4dac93 = header
fingerprint: added vps/selftest.py 6757 154fa317d70f47dbdf323b8c26c07ce5 = header
fingerprint: map 2781 lines md5 464c2616c95e3ad23f7285c2f411ad52 revision 2026-12-03-b
fingerprint: PASS revision 2026-12-03-b · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 464c2616
```
Also: `open: PASS CryptoTZ/TZ-92-whale-display.md · shipped 1 file(s)`; `ready: PASS detached HEAD 0f66546 = origin/main · tracked tree clean · clone complete · previous TZ-91 merged · 0 branch(es) ahead`; `units: PASS 22 crypto unit(s) read · none transient`.

## Tokens
```
usage: selector tz TZ-92 · sessions 1 · records 151 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-sonnet-5-5 calls 19 input 38 cache_creation 59082 cache_read 1668406 output 7983
usage: PASS calls 19 (main chain 19) input 38 cache_creation 59082 cache_read 1668406 output 7983 · peak context 107408 · 2026-12-03T20:06:15.382Z to 2026-12-03T20:09:06.365Z
```
