# Implementation Report — TZ-97

## Status

COMPLETED

**The previous TZ is not merged:** `kit ready` reports `previous TZ-96 NOT MERGED: origin/claude/tz-96-run-models-5-6`.
TZ-97's header states that neither waits for the other.

## Inbound Filing

None.

## Scope Executed

Branch TZ. The shipped patch on `index.html` and `bench/render_bench.py`, and nothing else. Nothing on the VPS was
authorised or changed.

## Files Created

None besides this report.

## Files Modified

`index.html`, `bench/render_bench.py` — by the patch, applied by `kit stage`, no hand edit. 2 files, 542 insertions,
18 deletions.

## Files Renamed

None.

## Files Deleted

None.

## Implementation Summary

The Architect's patch, applied as shipped: the 30- and 90-day levels from the perpetual's daily bars with the bot's kept
for an unread pair, the per-pair funding interval, the stale-price notices and the plan line clear of the card's right
column. `stage: PASS branch claude/tz-97-board-perpetual-levels · 2 file(s) staged = manifest`.

## Validation

- **V1** — `stage: result index.html 4018 lines sha256 f7003e7fddf6fdd1 = manifest` · `stage: result
  bench/render_bench.py 851 lines sha256 e97705774bfeb527 = manifest` · PASS.
- **V2** — `py_compile` and `node --check`: exit 0, log `syntax`, sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- **V3** — the 14 commands exit 0 on the patched tree; table below. G2 met: every count as registered.
- **V4** — the new bench on `main`'s page: exit 1, `render_bench: 123 scenarios, 19695 checks, 44 failures`, the first
  failure naming the functions the page lacks (`levelsUrl` … `tickBanner`). G3 met. Log `old-page`, sha256
  `c8ad883c9497f1d79665112e274b10335f16aa0f15af6cc6b88989192eef5366`.
- **V5** — 13 lines, each counting 2, so each closed function is byte-identical on both pages; no hash is that of empty
  input. G4 met. Log `closed`, sha256 `f1dff0e561f255ba1fe5ec48eef0f707b394af0707825acda996390e7b8cc32f`. The logged exit is 141, see Deviations.
- **V6** — `git status --porcelain --untracked-files=no` after the commit: no line.

## Test Results

G1 (base, `9785d79`) and G2 (patched). Each cell: check count · first 16 characters of the log's SHA-256. Logs are
`base-NN` and `gate-NN`; base step 05 is `base-05-heap`.

| Step | Base | Patched |
|---|---|---|
| 01 `verify_board.js` | 109 · `e31c4b2ee293a8bf` | 109 · `e31c4b2ee293a8bf` |
| 02 `board2_bench.js` | 130 · `fe5345872498784e` | 130 · `fe5345872498784e` |
| 03 `prot_bench.js` | 372 · `044e3474db4949aa` | 372 · `044e3474db4949aa` |
| 04 `verify_bench.py` | 74 · `87350270b7b6fe92` | 74 · `87350270b7b6fe92` |
| 05 `direction_bench.py` | 255 708 · `0b8084e54041e49a` | 255 708 · `0b8084e54041e49a` |
| 06 `fresh_bench.js` | 3 424 · `fddab508a6646b93` | 3 424 · `fddab508a6646b93` |
| 07 `journal_bench.js` | 774 130 · `a971ce1e9892564c` | 774 130 · `f2864c03258b2bf7` |
| 08 `catalyst_bench.js` | 24 692 · `19cf52d3a665f053` | 24 692 · `19cf52d3a665f053` |
| 09 `display_bench.py` | 24 598 · `b1ef4dbba0f92414` | 24 598 · `b1ef4dbba0f92414` |
| 10 `render_bench.py` | 19651 · `b9a630308519feb8` | 20414 · `d1796883ff5e36af` |
| 11 `direction_bench.py --display` | 19 605 · `961707beb1b9d8b5` | 19 605 · `961707beb1b9d8b5` |
| 12 `exhaustion_bench.js` | 220 598 · `6b0aefbe3eb567d0` | 220 598 · `dd28d5b5688fafe1` |
| 13 `live-gate.sh --selftest` | 40 · `0b741cb26d79bb3b` | 40 · `10151914724ca5ed` |
| 14 `backtest_guard_bench.py` | 506 · `c8ca8accdc127318` | 506 · `c8ca8accdc127318` |

All 14 exit 0 in both columns, step 05 with the larger heap (Deviations).

## Deviations

- **Step 05 ran with `NODE_OPTIONS=--max-old-space-size=2048`, at base and after.** Without it, on the unmodified base,
  `direction_bench.py --props --fixtures --control --sim` exits 1: `JavaScript heap out of memory` / `node failed`
  (log `base-05`, sha256 `2659ec3b30b614c44aaff3fbb4b595043695287f5d1f5cd4f41574f68bfed94a`). This host has 955 MB of RAM and Node's default heap limit
  here is 490 MB. The command and the bench are unchanged, and the runner passed the step without the setting.
- **V5's log records exit 141.** `awk` exits at the function's closing brace and `git show` takes SIGPIPE under `log
  --sh`. A rerun of the same loop without `pipefail` gave `PIPESTATUS` `141 0 0 0` on all 26 extractions and output
  with the SHA-256 of the log.
- **Effort:** the session record reads `high`, the header names `medium`. The model is the header's.
- **The model identifier is replaced in Tokens** by `header model`: the session's environment forbids writing it into
  anything pushed to the repository. The counts are `kit usage`'s, unchanged.
- The commit message is §7's line verbatim as its subject, followed by a `Co-Authored-By: Claude Code` trailer the
  session's environment requires.
- Outside `kit map`, the map was touched once, by `grep -c` for lines opening `1.`–`5.` and `11.`; counts only.

## Pre-existing Issues

- **`kit map` cannot cut two invariants the header rests on:** `map: FAIL inv.5 is not in the map`, and the same for
  `inv.11`. The map holds lines opening `5. ` (2) and `11. ` (2), and `kit map inv.9` printed invariant 11 inside its
  own part. The same FAIL came for `inv.1`–`inv.4`. Invariant 5 was therefore not read. Invariants 9, 11, 12, 20, 40,
  48 and the other cited parts were.
- **The map's `## 0` table now differs from the implementation commit for `index.html`:** table 3822 lines,
  `ce5480a9ffa34239af8ba38937ecaf8c`; commit `7ec2817` 4018 lines, `6af774367ca4cb8db1ed90bf10746aae`. `main.py`,
  `catalysts.json` and `bench/exhaustion-calibration.txt` equal the table.
- Base step 05's out-of-memory exit on this host (Deviations).

## Remaining Risks

- This session ran no browser and no live Binance read: the page's behaviour against `fapi` rests on the bench's stub
  network and on the Architect's runs in TZ §8.
- TZ §8's VPS selftest on the patched page was not repeated here; §4 does not list it.
- A branch or main run of `direction_bench.py` on this host needs the larger heap until the host or the bench changes.

## Commit

`TZ-97: the board's levels, funding interval and price age are the perpetual's own` —
`7ec28171403724de13169d575beb9b4700bd80fe`, pushed on `claude/tz-97-board-perpetual-levels`; `index.html` and
`bench/render_bench.py`.

## Pull Request

https://github.com/seahomebatumi-ai/crypto-auto/pull/82

## CI Execution

Read with `gh`, both on `7ec2817`:

- `Bench gate`, push, run 51036829816 — success. Its log carries the same counts as the Patched column.
- `Bench gate`, pull_request, run 51036866192 — success.

## Final Repository State

Branch `claude/tz-97-board-perpetual-levels` pushed, with pull request 82. **NOT IN EFFECT UNTIL MERGED.** The session's
checkout is back on a detached `HEAD` at `9785d79`, where the fingerprints below were taken. `kit units`:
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
fingerprint: added index.html 3822 ce5480a9ffa34239af8ba38937ecaf8c = header
fingerprint: added bench/render_bench.py 523 bd45e60c44ffcbc5fab2d5c4c73641ec = header
fingerprint: map 2798 lines md5 cd507f18a9810002cef71c04ee8f6b91 revision 2026-12-22-a
fingerprint: PASS revision 2026-12-22-a · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 cd507f18
```

## Tokens

```
usage: selector tz TZ-97 · sessions 1 · records 430 · unreadable lines 0 · subagent calls of no trigger 0
usage: header model calls 27 input 54 cache_creation 83018 cache_read 2876431 output 14306
usage: PASS calls 27 (main chain 27) input 54 cache_creation 83018 cache_read 2876431 output 14306 · peak context 131387 · 2026-12-22T10:37:40.331Z to 2026-12-22T10:43:18.646Z
```
