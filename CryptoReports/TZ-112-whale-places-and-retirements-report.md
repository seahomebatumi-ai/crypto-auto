# Implementation Report — TZ-112

`kit ready`: `previous TZ-111 merged`; one remote branch not in `main`, `origin/claude/tz-110-whale-orders`, which this
TZ's step 7 deletes.

## Status

COMPLETED.

## Inbound Filing

None.

## Scope Executed

Branch TZ (contract §8). §6's patch applied by `kit stage`, no hand edit. Baseline, V1–V5, the push, the runner with the
negative control, the pull request, R1–R3, H1 and the deletion of `claude/tz-110-whale-orders`.

## Files Created

`vps/order.py`.

## Files Modified

`.github/workflows/bench.yml`, `.gitignore`, `journal/README.md`, `vps/bot.py`, `vps/cleanup.py`, `vps/common.py`,
`vps/health.py`, `vps/manifest`, `vps/press.py`, `vps/push.py`, `vps/radar.py`, `vps/run.py`, `vps/score.py`,
`vps/selftest.py`, `vps/stop.py`, `vps/units/crypto-run.service`, `vps/units/crypto-score.service`,
`vps/units/crypto-whales.service`, `vps/whales.py`.

## Files Renamed

None.

## Files Deleted

`.github/workflows/backtest_bench.yml`, `.github/workflows/calib.yml`, `.github/workflows/journal.yml`,
`bench/backtest_bench.py`, `bench/backtest_guard_bench.py`, `bench/badge_bench.js`, `bench/clean_bench.py`,
`bench/exhaustion_calib.py`, `bench/journal_bench.js`, `bench/verify_bench.py`, `vps/units/crypto-radar.service`,
`vps/units/crypto-radar.timer`.

## Implementation Summary

The code is the Architect's patch: 32 files, 1815 insertions, 13682 deletions.

## Validation

- `kit open TZ-112`: `ready: PASS detached HEAD 4459122 = origin/main`, `number: PASS`, `fingerprint: PASS`,
  `host: PASS the VPS`, `open: PASS CryptoTZ/TZ-112-whale-places-and-retirements.md · shipped 1 file(s)`.
- **G0, held:** `10 0xc9ac`.
- **G1, baseline, held:** log `selftest-base` exit 0 (`216926ca35984e2c9d9798542badfff90eb0b3c402b62e524ff5295511a4bac7`):
  `selftest: sections 47 checks 1873 failed 0 empty 0`.
- **V1:** `stage: PASS branch claude/tz-112-whale-places-and-retirements · 32 file(s) staged = manifest`.
- **V2:** log `syntax` exit 0 (`8222325b8f25dad0323e6ddc328cab30dac26a938e82951266ae6b7d333f210b`); the workflows
  listed: `bench.yml`, `main.yml`.
- **G5, held:** log `order` exit 0 (`7df6508cd6abe7ef0f0fb2e0c7f67eaea2dca3c0f5ef711ff797b39fa450e481`):

```
order: 100 coins of 515 trading, 2 unread, 12 s: BTCUSDT ETHUSDT ZECUSDT SOLUSDT HYPEUSDT .. ZETAUSDT
order: BTCUSDT long at today's open, its stop a tenth away: 0.5540 {'calm': 0.1, 'money': -3.1675341507728985, 'crowd': 0.00013427}
```

- **V3 / G2, held:** log `selftest` exit 0 (`b1eb36ba74df0a224e2930e65a2b3f66ae9d8d5c8ec1a1683a7ed69d5b72f7d2`):
  `selftest: sections 49 checks 1909 failed 0 empty 0`, `install: test passed`. No line `a test writes on the host`.
- Section diff: log `sections` exit 1 (`2f49b07f963c0d6c56be0c288c047124789d0f5b6a7882c8988f1438802f3ca7`), five sections
  only: AE 53 → 9, AL 83 → 93, AT 143 → 145, AV new with 12, AW new with 56, each `failed 0`.
- **V4 / G3 and G4, held:** under `## CI Execution`.
- Negative control, local: log `negative` exit 1
  (`74dcdc9e82f0149064d14f04228d61a355be51324d22f2605f749abb7bec03d4`):
  `render_bench: 123 scenarios, 36078 checks, 16 failures`. `git diff --exit-code 5363a85 HEAD` after the revert: exit 0.
- **V5:** `units: PASS 33 crypto unit(s) read · none transient`; `git status --porcelain --untracked-files=no` after the
  last commit: 0 lines.

### R1 — what the incident watch told

Log `watch` exit 0 (`6fd457d87fdec7c8ba31ae16527e2019e0b0bbfc822d73cff1e8d3752195bba4`); the whole output:

```
11 lines judged
```

### R2 — thirty days of Binance's notices under the alert rule

Log `alerts` exit 0 (`8ce052a0e717cc9faa5bbd9de3c60446e79e0c7665b3cf224e8371708f0d7daa`):

```
144 Counter({'catalogue': 70, 'non-crypto': 27, 'none': 27, 'noise': 16, 'perpetual': 4})
none | Contract Size Adjustment Completion Time of USDⓈ-Margined SNXXUSDT Perpetual Contract Will Be Postponed (2026-
none | Updates on Tick Size for Multiple USDⓈ-M Perpetual Futures Contracts (2026-12-09)
none | Binance Futures Will Adjust The Contract Size of USDⓈ-Margined CYPHUSDT Perpetual Contract (2026-12-11)
perpetual | Binance Will Resume Listing of Predict (PREDICT)
perpetual | Binance Will Add Predict (PREDICT) on Earn, Buy Crypto, Convert, VIP Loan & Margin
none | Notice of Updates on the Special Dividend Funding Amount of EWYUSDT, EWTUSDT and ARTYUSDT Perpetual Contracts
none | Notice of Updates on the Final Special Dividend Funding Amount of EWYUSDT, EWTUSDT and ARTYUSDT Perpetual Cont
none | Updates on Tick Size for Multiple USDⓈ-M Perpetual Futures Contracts (2026-12-16)
none | Binance Futures Will Delist Multiple USDⓈ-M Perpetual Contracts
none | Updates on Tick Size for Multiple USDⓈ-M Perpetual Futures Contracts (2026-12-23)
none | Update on the Margin Tiers of USDⓈ-M Perpetual Contracts (2026-12-26)
perpetual | Binance Margin Will Delist INIT on 2026-12-22
none | Binance Futures Will Apply Last Price Protected Mechanism on USDⓈ-Margined INITUSDT Perpetual Contract (2026-1
perpetual | Binance Will Extend the Monitoring Tag to Include BB, JOE, MANTRA, RVN, SAGA, STRAX, TNSR & WAXP on 2026-12-24
none | Update on the Leverage & Margin Tiers of USDⓈ-M Perpetual Contracts (2026-12-31)
```

### R3 — node as the close's user finds it

Log `node` exit 0 (`b8139b18707113247bd3eba5bff8ee50ed8f6bfd5076113805af4e414abfdf23`): `v22.23.1`.

### H1 — the main checkout on `main`

Log `main-checkout` exit 0 (`463f627f61fb8f61f694ebe4495b88562070a07eaab5de97a47d950fde85caba`):

```
4459122badc5d160e72c811421d5790ffb70397b
4459122badc5d160e72c811421d5790ffb70397b
?? .claude/settings.local.json.bak
?? .claude/worktrees/
```

### The remote branch

`git push origin --delete claude/tz-110-whale-orders`: `- [deleted]`. It stood at `35d4c060d5a6d162946386a3e87067dc2748cb16`,
the head of #95, which is closed and unmerged.

## Test Results

Selftest 1873 → 1909 checks, 0 failed (local, this host). Runner: 11 steps, success, the counts of G3.

## Deviations

1. The session started in `/root/crypto-auto`, whose `main` could not fast-forward until H1; the work ran in a new
   linked worktree `.claude/worktrees/tz-112`, detached at `origin/main` (contract §4a step 1). The worktree is left.
2. The TZ and the contract were first read from `origin/main` before `kit open`, the contract as one saved output and not
   in §4a step 2's three calls. The map parts were printed by `kit map` into a scratchpad file and read there.
3. The implementation commit carries a `Co-Authored-By` trailer after §7's message, and the pull request's body an
   attribution line. The two commits of the negative control carry the messages §3 step 5 gives and no trailer.
4. Reads beyond the run order, none writing to the host or the repository: a listing of `/root/crypto-auto/.claude/`
   before H1, the branch's head and #95's state before the deletion, and the logs of the implementation and the red run
   by `gh run view --log`.

## Pre-existing Issues

- After H1, `/root/crypto-auto` shows two untracked entries, `.claude/settings.local.json.bak` and `.claude/worktrees/`.
  The earlier settings file is kept as `.claude/settings.json.untracked`, named in `.git/info/exclude`.

## Remaining Risks

- The merge deploys on the VPS (contract §7b item 15). The session ran no bot, unit or timer of the new tree.
- G5's run left 2 of the 100 coins unread, and its output does not name them.

## Commit

Pushed on `claude/tz-112-whale-places-and-retirements`:

- `5363a85fa314299417d08d599ddfe91957334edf` — «TZ-112: ten places of whales, one order for every coin, plain spools,
  the August instruments retired», the 32 files.
- `6f90914cb67985a7785856ddb8650ec325d4ef14` — the negative control, one line of `index.html`.
- `54368e57ccacc4b7af10a91eecf5b6a4876cb97d` — its revert; the tree equals the implementation commit's.

## Pull Request

https://github.com/seahomebatumi-ai/crypto-auto/pull/97

## CI Execution

`Bench gate`, runner:

- `53298330334`, push of `5363a85`: **success**, job `bench`, 11 bench steps. Counts: 109 · 130 · 372 · 255 708 · 3 424 ·
  24 692 · 24 598 · 36 078 · 19 605 · 220 598 · 40.
- `53298511948`, push of `6f90914`: **failure** at `render_bench.py`, 16 failures; the steps after it skipped.
- `53298625949`, push of `54368e5`: **success**.

Logs: `ci-impl` (`42693c29eedd75a472649eb628d98b5d0bf4a57cc027fdf91ab4e527a9338e48`), `ci-negative`
(`d727205ed763407bb10a0c5a27ffdcf192f18f400051dccade0420a8f4d61c0a`), `ci-negative-full.log`
(`900df1209cb7b6b81b055f3bc5560f954e8d0786579d22bd1bbf356fc60f5fef`), `ci-revert`
(`aca312fe1cf6a5d8a856206c93f20f472db11e3da63e4e2b6c365c2e5ee7b4c9`). No CI step executes `vps/selftest.py`: its runs are
this host's.

## Final Repository State

Branch `claude/tz-112-whale-places-and-retirements` pushed at `54368e5`, pull request #97. **NOT IN EFFECT UNTIL MERGED.**

## Fingerprints

Measured on `origin/main` at `4459122`, before the patch.

```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2027-01-02-d.**`
fingerprint: anchor direction engine     map line 46 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 47 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 48 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 49 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 50 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 51 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 4225 babd6bf61e881a4862b636e9e5f67d16 = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added .github/workflows/bench.yml 166 37eddd20fca9678022ee527e3dc6b94e = header
fingerprint: added .gitignore 33 aa1aa7c4400033198175a1eaa02113eb = header
fingerprint: added journal/README.md 40 3089327643267f918e7bbb8932042d12 = header
fingerprint: added vps/bot.py 533 9ac7173de696015d9718e0018bb0da26 = header
fingerprint: added vps/cleanup.py 202 58b45ef8c56003710079600c0c441f49 = header
fingerprint: added vps/common.py 552 07e928f38f7433468ff7058ae2c5159e = header
fingerprint: added vps/health.py 127 2df6e7c6979f8270b56e3e84b0ea2d1a = header
fingerprint: added vps/manifest 20 33b12b958ea97d57c399b0b104973fcf = header
fingerprint: added vps/press.py 2571 bf5ecc86e70a504908b3388a7d351813 = header
fingerprint: added vps/push.py 199 a89e1d3bff269e001524425c737f943d = header
fingerprint: added vps/radar.py 649 46974165a4258d7c2155316b620312f5 = header
fingerprint: added vps/run.py 650 b7656fe804a47c3adeeea97f3f5202dd = header
fingerprint: added vps/score.py 957 9441a3240932595bdbf7dd963cb87e76 = header
fingerprint: added vps/selftest.py 10327 d071e4056db790fad740cdeb0a2d34f3 = header
fingerprint: added vps/stop.py 75 e06bbfc8d8c85bd00be73a11a124cdc2 = header
fingerprint: added vps/units/crypto-run.service 36 db9efe785f65534b38e280d0ab357e96 = header
fingerprint: added vps/units/crypto-score.service 20 ca1e8d926d9ce2d9e2f2eabb4d7db41d = header
fingerprint: added vps/units/crypto-whales.service 27 69b9e48a05797da19eb0a7799cbda068 = header
fingerprint: added vps/whales.py 1803 f36755a1c6bee40d8fa3ad2ff1ec8963 = header
fingerprint: map 2156 lines md5 522fcb08248528d0ee1f754cdd31ce64 revision 2027-01-02-d
fingerprint: PASS revision 2027-01-02-d · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 522fcb08
```

## Tokens

```
usage: selector tz TZ-112 · sessions 1 · records 899 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-sonnet-5-6 calls 32 input 64 cache_creation 103868 cache_read 3572874 output 11084
usage: PASS calls 32 (main chain 32) input 64 cache_creation 103868 cache_read 3572874 output 11084 · peak context 142267 · 2027-01-02T12:33:21.771Z to 2027-01-02T12:41:23.406Z
```
