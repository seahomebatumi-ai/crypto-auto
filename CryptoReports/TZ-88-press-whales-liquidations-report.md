# Implementation Report — TZ-88

## Status
COMPLETED. G1–G6 met; V1–V7 passed. The branch awaits the Architect's verdict; nothing is merged. One reading for the audit under `## Remaining Risks` (OKX's bucket timestamps in R2).

## Inbound Filing
None.

## Scope Executed
Class: branch TZ (contract §8) — five repository files besides the report. Executed in full: `kit open`, baseline, `kit stage`, V1–V4, commit, R1, R2, push, pull request, usage and units, report. The run was a linked worktree whose `main` another checkout holds, so step 1's checkout is a detached `HEAD` at `origin/main` (`kit ready` took it).

## Files Created
- `vps/liq.py` — 389 lines, SHA-256 `af9871c7806fd1fc08f20b2c8d9f85e0244ecff89fbd3f33cacfa0b477f35f30`
- `vps/units/crypto-liq.service` — 25 lines, SHA-256 `455e098f1a630a430ac1ead31a7270bfc61b92223ef7fffdf6b4d4d68a89869e`

## Files Modified
- `vps/press.py` — 1964 to 2141 lines, SHA-256 `0a7866e3430b2b2016a15bfee5efae2a35344bb8e1c64cc565c9f5df4c8329b1`
- `vps/selftest.py` — 5707 to 6197 lines, SHA-256 `13814136044d5f97fc453eb7f010e3ca1abb6c37d1105e825e134f080fecf26c`
- `vps/manifest` — 12 to 13 lines, SHA-256 `d9de7e5ea291b70491458fcd46d38043d950131b0eafc9d98d1c5ad915a100c1`

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
`kit stage TZ-88` applied `CryptoTZ/TZ-88-press-whales-liquidations.patch` (88500 bytes, SHA-256 `f655d09461dfa9b5` = manifest) onto branch `claude/tz-88-press-whales-liquidations`; each of the five result files equals the manifest's lines and SHA-256. No hand edit. The patch's content was neither opened nor read, and nothing in the shipped files was edited. Two readings were taken with transient units (R1, R2); both scratch trees were removed and both units left none.

## Validation
- **V1** `stage: PASS branch claude/tz-88-press-whales-liquidations · 5 file(s) staged = manifest`.
- **V2** `log pycompile`: exit 0, 0 lines, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- **V3** `log selftest`: exit 0, last line `selftest: sections 35 checks 1133 failed 0 empty 0`; `section AH: checks 32 failed 0`, `section AI: checks 23 failed 0`, `section AF: checks 153 failed 0`. `log sections` (the baseline's section lines against the new log with AH and AI removed): exit 0, 0 lines, SHA-256 `e3b0c442…b855`.
- **V4** `log unit`: exit 0, output `1	0	vps/manifest` and `1`, i.e. `systemd-analyze verify` clean, the manifest diff 1 added 0 removed, `+crypto-liq.service` once.
- **V5** R1: G3 and G4 below.
- **V6** R2: G5 and G6 below.
- **V7** `kit units`: `units: PASS 20 crypto unit(s) read · none transient`, run twice (after R2 and at step 7); `git status --porcelain --untracked-files=no` after the commit: 0 lines.
- No CI step executes `vps/selftest.py`; see `## CI Execution`.

## Test Results
**Gates**

| Gate | Expectation | Reading | Verdict |
|---|---|---|---|
| G1 | `sections 33 checks 1078 failed 0 empty 0` | `selftest: sections 33 checks 1078 failed 0 empty 0`, log `selftest-base`, 36 lines | met |
| G2 | `sections 35 checks 1133 failed 0 empty 0`, AH 32, AI 23, other sections equal G1 | exactly that; the section diff has 0 lines | met |
| G3 | R1 exit 0 under the run unit's `MemoryMax`/`MemorySwapMax`, inside 600 s, one `press:` line | exit 0; `Service runtime: 30.190s`; one `press:` line; `Memory peak: 812.0K` | met |
| G4 | the reading: `deriv=` and `liq=` name `okx`, `whales=` reads `ok_2/2` | `deriv=ok_binance,bybit,okx`, `liq=short_okx;_record_FileNotFoundError`, `whales=ok_2/2`; nothing registered | met (reading) |
| G5 | R2 exit 0 at `--minutes 10` under `MemoryMax=128M`, closing line names three venues, `maxrss_kib` < 131 072, record parses | exit 0; `Service runtime: 10min 1.396s`; closing line names binance, bybit, okx; `maxrss_kib 27776`; `json.tool` exit 0 | met |
| G6 | R2's venue states, connects, events and spans register nothing | all three venues printed `live`; closing states `down stopped` at the end of the run; `connects 1` each; events 11 / 1 / 6; spans 1 each; none refused | reading |

**R1** — the press, one run as `cryptorun` in the run unit's sandbox, on a scratch tree of the branch with `origin/main`'s `analyst/live.json`:

```
press: stem=2026-11-28 gate=3 cards=4 refused=1 reads=213 seconds=30.0 brief_bytes=7893 sha256=b605b386d1e0 book=list_31/31_outside_22/22 coingecko=ok deriv=ok_binance,bybit,okx etf=stands liq=short_okx;_record_FileNotFoundError map=ok_180_bars positioning=read_34_unread_0 production=ok score=ok structural=2026-11-27.jsonl_ok whales=ok_2/2
```

The brief's second line read `lanes short: liq short okx; record FileNotFoundError`: the scratch tree held no `deriv.json` (the collector is not installed until the merge), so the `liq` lane answered from OKX's pages: «Ликвидации 24ч (OKX) $19.7 млн», long $14.9 млн, short $4.8 млн, and the appendix line `okx pages 24.0h counted`. The `ПОЗИЦИИ` block named the crowd's coins in brackets — «в шорте — 2 из 30 (XMR, XLM) · в лонге — 5 (HYPE, NEAR, HBAR, RENDER, YFI)» — and the large players' side «набирают шорт: 🔴 FET». The `КИТЫ` block printed 13 lines (9 on the list, 4 outside it), each carrying coin, side, whale number, entry, leverage, position, share of account and the frozen price's distance from the entry.

**R2** — the collector for ten minutes as `crypto-liq.service` will run it:

```
liq: started, record new
liq: binance live
liq: bybit live
liq: okx live
liq: binance down stopped connects 1 events 11 spans 1 | bybit down stopped connects 1 events 1 spans 1 | okx down stopped connects 1 events 6 spans 1 | maxrss_kib 27776
```

The record parsed: `v` 1, `k` `deriv`, `symbol` `BTCUSDT`, venues binance, bybit, okx; file mode `-rw-r-----` (0640) `cryptoauto:cryptoauto`, 1098 bytes. Per venue (`h24`): binance long 13968.69 / short 17436.98 / n 8; bybit long 471.73 / short 0.0 / n 1; okx long 0.0 / short 0.0 / n 0; `covered_h` 0.16 on each.

**Logs** (name, lines, SHA-256; all under `/tmp/kit/`):

| Log | Lines | SHA-256 |
|---|---:|---|
| `selftest-base.log` | 36 | `c1dde23928814a0e962f1a3317a0a1330cfaaf9b2e23e5da5a89386971c399af` |
| `pycompile.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `selftest.log` | 38 | `b2631a27d89ae1c0522249ddfae83e5cc9ab27be0f8d73d994212c5a0d2452bc` |
| `sections.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `unit.log` | 2 | `e9dba92d35574b9d3f4373acbe9debe391faadcdb4aa462e4c6d3a68872135ea` |
| `press-r1.log` | 8 | `746040cf5cd6b33dda4fee53208cab99c4ff7341a3e2e7b4384abf9529a1ee69` |
| `press-r1-brief.log` | 47 | `0f3dd57d199cb5e76382da679b857fceea3bbc042ffa63de3b7d596d5be30514` |
| `liq-r2.log` | 12 | `bafcf3cca956b03a31214fd2e3acbd8e934dd42da4f39857aef8f99f214ccd36` |
| `liq-r2-record.log` | 122 | `e1cfe7d71e878bda30c0144a60e5ae64f598cd9d61daf3dab0fb3f912b595677` |

## Deviations
None. Two notes, neither a departure from the TZ: the Bash tool moved R2's foreground command to the background at its 600 s limit, so R2's result was read from the completed task's output and `kit log`'s file, which hold the same lines; and `kit usage` shows one model, `claude-sonnet-5-5`, the header's.

## Pre-existing Issues
`kit close` printed `secrets: WARN review origin/claude/tz-88-press-whales-liquidations:vps/selftest.py: 7 anthropic key pattern(s)` beside `secrets: PASS … 0 value hits`. The same 7 lines of `sk-ant-oat01-` shape are in `vps/selftest.py` on `origin/main` (`grep -cE` 7 on `main`, 7 on the branch), so the patch added none; they are the selftest's planted and decoy token fixtures (lines 607, 608, 5590 name `planted` and `decoy`; the others are fixture arguments). Pre-existing, not fixed, no value printed.

## Remaining Risks
- **R2's OKX buckets carry timestamps one day before the collector ran.** The collector ran 2026-11-28T14:43:41Z to 14:53:34Z. Binance's buckets (14:45 to 14:53Z) and Bybit's (14:46Z) lie inside that span. OKX's two buckets are `[1795791060000, 592327.84, 0.0, 2]` and `[1795791120000, 15793.18, 0.0, 4]` — 2026-11-27T14:51:00Z and 14:52:00Z, about 24 hours before OKX's six events arrived — and so `h24` for OKX reads `n 0` with `covered_h` 0.16. The record's `h24` window ending at its `to` (14:53:41Z) excludes them. The cause was not established here — an exchange timestamp the stream sends, or the collector's minute arithmetic, cannot be told apart from the record alone, and the code is not read or edited by this session (§15 reading rules, item 14). **The Architect should read it before relying on the collector's OKX sum:** the press today falls to OKX's pages where the record does not cover OKX, so R1's OKX figure is unaffected.
- R2 covers 0.16 hours per venue; a full 25-hour record, the 24.0 hours that make a venue count in the press, is first reached 24 hours after `crypto-liq.service` starts (map §10 row «Liquidations reach the answer from OKX alone»).
- R1 read no collector record (`FileNotFoundError`); the press's path through a present record was exercised by the selftest alone (sections AH, AI), not by a live reading.
- Binance's stream is a snapshot, one order a second at most; its sum is a floor (TZ §5, map §10).

## Commit
Branch `claude/tz-88-press-whales-liquidations`, one commit, message verbatim from the TZ's `## 7. Commit Message` followed by the attribution line:

```
TZ-88: vps — the press through curl, every positioning coin, the picks' positions and the liquidation collector
```

Contents: `vps/liq.py` and `vps/units/crypto-liq.service` added; `vps/press.py`, `vps/selftest.py` and `vps/manifest` modified — §6's five files, at the manifest's bytes. The implementation commit on the remote is `95886069165ad2ead09013e05228c7ed3997d1e3`. This report goes to `main` as its own commit, `CryptoReports/**` alone.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/73 — titled as the TZ's commit message; base `main`; reported `MERGEABLE`. Awaits the Architect's verdict and the Boss's merge.

## CI Execution
Workflow `Bench gate` ran on a runner twice, at the branch head `95886069165ad2ead09013e05228c7ed3997d1e3`: run 46157035886, event `push`, conclusion `success`; run 46157053407, event `pull_request`, conclusion `success` (read with `gh run view`). No CI step executes `vps/selftest.py`, so the selftest's result (V3) is local. `main.yml` stayed outside: its trigger is still a `paths` allow-list of `main.py` and `.github/workflows/main.yml`, read before the report's push.

## Final Repository State
The branch `claude/tz-88-press-whales-liquidations` is pushed at `95886069165ad2ead09013e05228c7ed3997d1e3`, one commit on `main` at `620702f`. **NOT IN EFFECT UNTIL MERGED.** The checkout the fingerprints were taken against is a detached `HEAD` at `620702f` (`origin/main`). Tracked tree clean; no transient unit left; `/var/lib/cryptorun/tz88-r1` and `/var/lib/crypto-tz88-r2` removed; no file under `/var/lib/crypto-auto/`, `/var/spool/crypto-auto/` or `/var/lib/cryptorun/crypto-auto` written or removed.

## Fingerprints
```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-11-28-b.**`
fingerprint: anchor direction engine     map line 53 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 54 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 55 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 56 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 57 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 58 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 3799 4e71da9badca3ccae85b656fdc3773e8 = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added vps/press.py 1964 7591ccf4c602e859dff8d0374cd0216d = header
fingerprint: added vps/selftest.py 5707 ba0256b9e5bc7ffb5e5398f08fb32557 = header
fingerprint: added vps/manifest 12 fb827b9c7edfa2213c50bd196da6c41e = header
fingerprint: map 2777 lines md5 c9f7db98720d359e4dac59606938fd21 revision 2026-11-28-b
fingerprint: PASS revision 2026-11-28-b · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 c9f7db98
```
The three added files are measured at `main` (the baseline, `d2514f7` plus the delivery's uploads) — the header's `equal` rows — not at the branch, where §6's table gives their new bytes.

## Tokens
```
usage: transcripts 1 file(s) under /root/.claude-8j/projects/-root-crypto-auto--claude-worktrees-bridge-cse-01RF8211sK2EA5u5dYYYBH1b
usage: selector tz TZ-88 · sessions 1 · records 122 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-sonnet-5-5 calls 23 input 48 cache_creation 58146 cache_read 2320210 output 9744
usage: PASS calls 23 (main chain 23) input 48 cache_creation 58146 cache_read 2320210 output 9744 · peak context 114754 · 2026-11-28T14:42:01.705Z to 2026-11-28T14:56:01.223Z
```
