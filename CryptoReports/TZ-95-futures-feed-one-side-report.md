# Implementation Report — TZ-95

## Status

COMPLETED.

## Inbound Filing

None. `CryptoTZ/TZ-95-futures-feed-one-side.md` and its patch arrived under their canonical names (`number: PASS`).

## Scope Executed

Branch TZ (contract §8): four repository files besides this report. §6's patch was applied by `kit stage TZ-95` to
`index.html`, `bench/render_bench.py`, `bench/direction_bench.py` and `bench/exhaustion_bench.js`, and nothing else
was written outside this report. Nothing was done on the VPS.

## Files Created

None.

## Files Modified

- `index.html` — 3822 lines, SHA-256 `9c9d186b0d2416a5dae1e88c26003c4bedf5da271c417d1029ada2528c0ffdd2`.
- `bench/render_bench.py` — 523 lines, SHA-256 `8ce1e7c78cd3517f50685003abdc6e6802426cae57122d224b49b981654779d3`.
- `bench/direction_bench.py` — 967 lines, SHA-256 `8cafdffad738365c19aa892cc7420885f6d41df563f6d431af1af57218c18b6d`.
- `bench/exhaustion_bench.js` — 1810 lines, SHA-256 `17bc243ddd54976c6893d1e3dc3513e99676b1a9dbbe112509acb0fc8d8d4bb7`.

## Files Renamed

None.

## Files Deleted

None.

## Implementation Summary

The shipped patch was applied as written, with no hand edit. `kit stage` confirmed all four result files at the
manifest's line counts and SHA-256. The commit diff is 4 files, 211 insertions and 95 deletions.

## Validation

- `open: PASS CryptoTZ/TZ-95-futures-feed-one-side.md · shipped 1 file(s)`
- **V1.** `stage: PASS branch claude/tz-95-futures-feed-one-side · 4 file(s) staged = manifest`
- **V2.** `pycompile` exit 0 (log sha256 `e3b0c44298fc1c14`, empty); `nodecheck` exit 0 (log sha256
  `e3b0c44298fc1c14`, empty).
- **G1, baseline on `b1d3c57`:** 109 · 130 · 372 · 74 · 255 708 · 3 424 · 774 130 · 24 692 · 24 598 · 16 171 ·
  15 629 · 220 598 · 40 · 506 = **1 336 181**, every exit 0. This matches G1. Logs `base-01`…`base-14`, sha256
  prefixes: e31c4b2e, fe534587, 044e3474, 87350270, 0b8084e5, fddab508, adb6628e, 19cf52d3, b1ef4dbb, d8b03b2c,
  a9832a30, 544dbe17, cd97bf61, c8ca8acc. Step 5's first attempt was an out-of-memory exit; see Deviations.
- **V3 / G2, patched tree:** steps 1–9 and 12–14 are unchanged from G1. Step 10 is **19 651** and step 11 is
  **19 605**, for a total of **1 343 637**, every exit 0. This matches G2. Step 10 prints
  `render_bench: one coin, one list -- 61 book pairs compared`. Step 11 prints `монет с номером с обеих сторон 0
  (инв. 30)`, where Base printed 3976 «разрешено». Logs `after-01`…`after-14`, sha256 prefixes: e31c4b2e, fe534587,
  044e3474, 87350270, 0b8084e5, fddab508, a971ce1e, 19cf52d3, b1ef4dbb, b9a63030, 961707be, 6b0aefbe, 963d3055,
  c8ca8acc.
- **V4.** `log: pairs lines match one coin, one list -- 61 book pairs compared: 1`, exit 0 (sha256 `b9a630308519feb8`).
- **V5.** `git status --porcelain --untracked-files=no` after the commit printed 0 lines.
- G3 and G4 are the Architect's pre-send runs (§8). §4 does not list them, and this session did not re-run them.

## Test Results

28 bench runs (14 baseline, 14 patched), every exit 0. Patched-tree checks: 1 343 637, 0 failures. Bench gate on
GitHub: success twice (see CI Execution).

## Deviations

- **Node heap on this host.** The machine has 955 MB of RAM, which gives V8 a default heap limit of 490 MB. The first
  baseline run of step 5 (`direction_bench.py --props --fixtures --control --sim`) exited 1 with `FATAL ERROR:
  Reached heap limit … JavaScript heap out of memory`. That run was repeated with `NODE_OPTIONS=--max-old-space-size=3072`
  in the environment, and it exited 0 with 255 708 checks. All 14 V3 runs used the same environment variable. No
  command, file or assertion changed. The hosted Bench gate ran without the variable and succeeded.
- **Model.** The header names Sonnet 5.5 · medium. `kit usage` shows this session ran on `claude-opus-5-5`.
- **Base.** The header names `c199619`. Work started from `origin/main` at `b1d3c57`, where the fingerprint found the
  four files of the map's table equal and the three added files equal to the header. `kit stage` matched every result
  file.

## Pre-existing Issues

None.

## Remaining Risks

None.

## Commit

- Implementation commit `cdc21d7fe739922c5675a56b57fdf51ede217261` on `claude/tz-95-futures-feed-one-side`. Message:
  `TZ-95: the board reads Binance Futures only, and one coin is ranked on one side`. Contents: the four files under
  Files Modified.
- Report commit: `CryptoReports/TZ-95-futures-feed-one-side-report.md` alone, message
  `TZ-95: report`.

## Pull Request

https://github.com/seahomebatumi-ai/crypto-auto/pull/80 — titled `TZ-95: the board reads Binance Futures only, and one
coin is ranked on one side`, base `main`, head `claude/tz-95-futures-feed-one-side`.

## CI Execution

`gh run list` read two `Bench gate` runs on head `cdc21d7`: run 48782900420 (`push`) concluded success, and run
48782927134 (`pull_request`) concluded success. No other workflow ran. `main.yml`'s `paths` allow-list is `main.py`
and `.github/workflows/main.yml`, and this branch touches neither.

## Final Repository State

Branch `claude/tz-95-futures-feed-one-side` is pushed at `cdc21d7`, with PR #80 open. The Bench gate concluded success
on that commit. **NOT IN EFFECT UNTIL MERGED.** The fingerprints were taken against `b1d3c57` (detached, =
`origin/main` at the time). `kit units`: `units: PASS 22 crypto unit(s) read · none transient`.

## Fingerprints

```
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-11-b.**`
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
fingerprint: added bench/render_bench.py 443 22a2c790487215ebfa713d072d580668 = header
fingerprint: added bench/direction_bench.py 961 b176cea7b1ba1d62294a50d255d6057c = header
fingerprint: added bench/exhaustion_bench.js 1803 c2d3dc7f22f8fdfc074139b2483c1f8a = header
fingerprint: map 2763 lines md5 2bdeeea80f26e26d4ff99e2d0a48372b revision 2026-12-11-b
fingerprint: PASS revision 2026-12-11-b · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 2bdeeea8
```

## Tokens

```
usage: selector tz TZ-95 · sessions 1 · records 156 · unreadable lines 0 · subagent calls of no trigger 0
usage: claude-opus-5-5 calls 23 input 46 cache_creation 62229 cache_read 1948917 output 7521
usage: PASS calls 23 (main chain 23) input 46 cache_creation 62229 cache_read 1948917 output 7521 · peak context 101693 · 2026-12-11T12:25:59.508Z to 2026-12-11T12:31:12.758Z
```
