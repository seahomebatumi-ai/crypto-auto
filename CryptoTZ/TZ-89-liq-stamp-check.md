# TZ-89 — the liquidation record checks each stamp against its arrival

**Contract:** v34 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-89-liq-stamp-check.md`
**Report:** `CryptoReports/TZ-89-liq-stamp-check-report.md`
**Class:** branch TZ (contract §8) — it authorises three repository files besides its report.
**Branch:** `claude/tz-89-liq-stamp-check`
**Host:** the VPS — R0 and R1 exist only there.
**Model:** Sonnet 5.5 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs
the checks, takes two readings, and judges nothing.
**Base:** `main` at `6cbc314` with this delivery's uploads — the map `2026-11-29-b`; no file the patch reads moves with
them.
**Rests on:** map §10 rows «The record dates its sums by the exchange and its coverage by the clock» and «Liquidations
reach the answer from OKX alone», and §11's records outside the tree; contract §2 row «VPS programs», §8, §7 item 14
and §7b items 2 and 15; inv. 21, 38, 54, 55 and 73.
**Previous TZ:** TZ-88, merged at `023dc3d`.
**Trigger:** `EXECUTE TZ-89`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-11-29-b.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-11-29-b.**` |
| direction engine | `### 3.12 Direction engine — veto cascade` |
| catalyst registry | `### 3.15 Catalyst registry` |
| exhaustion measure | `### 3.16 List exhaustion — the day-range measure` |
| analytical engine | `## 11. Analytical engine` |
| squeeze block | `### 3.17 «РИСК ВЫНОСА» — the day's own risk` |
| newest invariant | `74. **A chat is handed off only under a marker` |

| File | Lines | MD5 |
|---|---:|---|
| `index.html` | 3799 | `4e71da9badca3ccae85b656fdc3773e8` |
| `main.py` | 518 | `0e3ead8c300d2ee6783303c4bf2fb6b5` |
| `catalysts.json` | 17 | `f9b2dd4a3594134b2b7b603de19075c3` |
| `bench/exhaustion-calibration.txt` | 175 | `3b8730b254467c9df4c0a845a0f3cfb3` |

Files this TZ's gate adds:

| Added file | Lines | MD5 | Required |
|---|---:|---|---|
| `vps/liq.py` | 389 | `a27f321a302dffd04df717c1d6b519bf` | equal — §6's patch is written against these bytes |
| `vps/press.py` | 2141 | `953d8aeb99f9fd69346b3c76fd77082c` | equal — the same |
| `vps/selftest.py` | 6197 | `a1fba13a33035dd353979dd8ab555eaa` | equal — the same |

The map itself: 2777 lines, MD5 `c4ed2ad554b28d3a0a2b536911100c88` — reported, not enforced.

---

## 1. Goal and scope

**The row «The record dates its sums by the exchange and its coverage by the clock», before `2026-11-27-b`.** TZ-88's
R2 saw OKX's six events stamped a day before they arrived. `liq.window()` sums by the exchange's stamp and covers by
the spans' clock, so after a day of running OKX prints 24.0 covered hours over an empty sum, counts, and turns OKX's
pages off. The hunter reads the record as well — methodology §16 step E, `/var/lib/crypto-auto/deriv.json where it
stands (map §10); else OKX alone` — so the zero would reach the answer, not only the shadow press; the map's row keeps
OKX off the record until this TZ is in effect. **A bucket-against-span test is not the repair:** once the collector has
run 25 hours, a constant one-day shift stamps every retained bucket inside the retained spans and the test passes over
the same empty sum. The repair tests each event when it arrives.

- **`vps/liq.py`** — `split()`: an event counts where its stamp lies within `STRAY_MS` of its message's arrival; any
  other is a stray, never bucketed, kept by its arrival minute with its offsets, an offset being the arrival less the
  stamp. `window()` counts a venue's cover from the minute after its last stray before the window's end, and a stray
  row it cannot read leaves no cover — so `covered_h` itself stops a venue a stray touched, for the press and the
  hunter alike, and «a venue counts where its covered hours print 24.0» stays the one rule. `strays()` counts a
  window's strays. The record is `v` 2: a record of any other version starts new, and the record is written at start,
  before any stream, so a record the program did not load never outlives its restart. A connection's first stray is
  logged, once.
- **`vps/press.py`** — reads a record of `v` 2 alone; `read_liq()` returns each record venue's stamp check as
  `strays`, and the brief prints it beside «liquidations by venue».
- **`vps/selftest.py`** — section AJ, the stamp check, added; section AH's one check of the record's version reads 2,
  the expectation this TZ registers (contract §7b item 2).

### Files to Create
None.

### Files to Modify
`vps/liq.py`, `vps/press.py`, `vps/selftest.py`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
R0 reads `/var/lib/crypto-auto/deriv.json`, the deployed collector's record, and writes nothing. R1's scratch
directory `/var/lib/crypto-tz89-r1`, removed after its reading, and its transient unit, `--wait --collect`. No
persistent unit, timer or service is started, stopped, enabled or installed (item 15): the deployer installs the merge
and restarts `crypto-liq.service` with it. No file under `/var/lib/crypto-auto/`, `/var/spool/crypto-auto/` or
`/var/lib/cryptorun/` is written or removed.

### Not touched
The methodology, the map, the contract, the kit, every unit and the manifest, every other file of `analyst/` and
`vps/`, `index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline: `selftest: sections 35 checks 1133 failed 0 empty 0` | TZ-88's report, its V3 on this host; the Architect's runs of `6cbc314` under Python 3.11, 3.12 and 3.13 |
| G2 | After it: `selftest: sections 36 checks 1151 failed 0 empty 0` — `section AJ: checks 18 failed 0` — and every other section's line equal to G1's log, AH's 32 and AI's 23 among them | the Architect's runs of the patched tree under 3.11, 3.12 and 3.13; 27 of 27 mutations of the patch turned it red (§8) |
| G3 | R0 exits 0 and prints its header line and one line per venue | the script on the Architect's records of TZ-88's form and of this TZ's form (§8); `crypto-deploy.timer` installs a merged `vps` tree on its five-minute tick |
| G4 | R0's lines register nothing; **the reading:** whether OKX's buckets lie about 24 hours before its spans' end — the shift persisting in production — and each venue's state, connects and spans | a reading: the deployed collector's first, after hours of running |
| G5 | R1 exits 0 at `--minutes 10` under `MemoryMax=128M`, its closing line names the three venues, each with `strays`, and a `maxrss_kib` under 131 072, and its record reads `v 2` | TZ-88's R2 on this host, 27 776 KiB; the Architect's run against a local stand-in of the three venues under `websocket-client` 1.7.0, 29 244 KiB |
| G6 | R1's events and strays per venue register nothing; **the reading:** OKX's offsets, and whether Binance's and Bybit's events all lie within `STRAY_MS` | a reading: the stamp check's first on live streams |

**An R0 or R1 that exits otherwise is stated with its log and does not stop the push:** the code is right and the
host is the question, which the audit answers. An absent record at R0 is itself the reading that TZ-88's merge is not
installed.

---

## 3. Run order

1. **`kit open TZ-89`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **R0 — the deployed record, read only:** `kit log liq-r0 -- python3 -I CryptoTZ/TZ-89-liq-stamp-check-reading.py
   /var/lib/crypto-auto/deriv.json` — G3 and G4.
4. **`kit stage TZ-89`**, then V1–V3 (§4), then a commit with §7's message — local, not yet pushed.
5. **R1**, below.
6. Push: `git push -u origin claude/tz-89-liq-stamp-check`.
7. A pull request titled `TZ-89: vps — the liquidation record checks each stamp against its arrival`, its body naming
   this TZ — or contract §8's fallback.
8. `kit usage TZ-89` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-89`;
   the report to `main` by `git push origin HEAD:main`; `kit clean TZ-89`; the closing message.

**R1 — the patched collector for ten minutes as `crypto-liq.service` will run it, its record in a scratch
directory.** From the repository root on the branch, as written; the report carries both logs by name and SHA-256:

```
rm -rf -- /var/lib/crypto-tz89-r1 && install -d -m 0700 -o cryptoauto -g cryptoauto /var/lib/crypto-tz89-r1 && git archive HEAD vps | tar -x -C /var/lib/crypto-tz89-r1 && chown -R cryptoauto:cryptoauto /var/lib/crypto-tz89-r1
kit log liq-r1 -- systemd-run --wait --collect --pipe --unit=crypto-tz89-liq -p User=cryptoauto -p Group=cryptoauto -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p NoNewPrivileges=yes -p CapabilityBoundingSet= -p ReadWritePaths=/var/lib/crypto-tz89-r1 -p MemoryAccounting=yes -p MemoryMax=128M -p RuntimeMaxSec=900 -p Environment=PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /var/lib/crypto-tz89-r1/vps/liq.py --out /var/lib/crypto-tz89-r1/deriv.json --minutes 10
kit log liq-r1-record -- python3 -I CryptoTZ/TZ-89-liq-stamp-check-reading.py /var/lib/crypto-tz89-r1/deriv.json
rm -rf -- /var/lib/crypto-tz89-r1
```

---

## 4. Validation

- **V1.** `kit stage TZ-89` — PASS, the three files of §6's second table at their lines and SHA-256.
- **V2.** `kit log pycompile -- python3 -m py_compile vps/liq.py vps/press.py vps/selftest.py` — exit 0.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then `kit log sections --sh -- "diff <(grep
  '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log | grep -v '^section AJ:')"` —
  exit 0, no line.
- **V4.** R0 — G3 and G4.
- **V5.** R1 — G5 and G6.
- **V6.** `kit units` — PASS: no transient unit left; `git status --porcelain --untracked-files=no` after the commit —
  no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).

---

## 5. Parameters

`STRAY_MS = LIVE_S * 1000`, 60 000 ms, with `LIVE_S = 3 * PING_S` and `PING_S = 20` as `vps/liq.py` holds them at
`6cbc314`: a stamp further from its arrival than the silence that ends a span is not that span's event · `V = 2`,
written by `Store.doc()` and the one version `Store.load()` and `press.read_liq()` read · per venue `strays`, rows
`[minute, count, least, greatest]` — the arrival's minute (`MINUTE_MS` 60 000), offsets in ms as arrival less stamp —
kept `RETAIN_H` 25 hours as the buckets are · `window(venue, lo_ms, hi_ms)` returns its four values as before, its cover
from `max(a, m + MINUTE_MS)` over every stray minute `m` below `b`, a row it cannot read taking `m = b - MINUTE_MS` ·
`strays(venue, lo_ms, hi_ms)` returns count, least and greatest offset over the stray minutes whole inside `[a, b)`, a
row it cannot read counting one · `h24` keeps its five fields · the log line `liq: <venue> stray, its arrival less its
stamp <s> s`, once a connection · the closing line gains `strays N` per venue · the brief's line `the record's stamp
check, strays in the window: <venue> <count>[, arrival less stamp <s> to <s> s]`, every venue read from the record ·
the reading script prints per venue its state, spans, its buckets' stamped range in hours from the record's `ts`, the
buckets outside every span, its strays and its `h24`.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-89-liq-stamp-check.patch` | 26986 | `09fa3ab78200227783016b591a8ae954960c34b6cefd344277293547441bb6b7` | apply |
| `CryptoTZ/TZ-89-liq-stamp-check-reading.py` | 2486 | `77cc40532ad97e72f579edf41ecc5ae6c9ce0ffc4ba6c98bf05e1aa62915e700` | run |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/liq.py` | 466 | `0742d96bc9b63898369aa261e6ffa5e0392a4cb5f7168e7b25b6aa48571dfc6d` |
| `vps/press.py` | 2147 | `1ec51f9627a2922fb84ef8cee1e0e1139aeaecbfaaab342719c24fc1b0592f00` |
| `vps/selftest.py` | 6351 | `c538c690907241ed2bd7f9f15de2a3f7d4c6f5433736072696b4665ffcccda2d` |

---

## 7. Commit Message

```
TZ-89: vps — the liquidation record checks each stamp against its arrival
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- `kit caps` on this file — within 20 000 bytes.
- On a fresh clone of `main` at `6cbc314` with this delivery's uploads committed to a local origin: `kit open TZ-89`
  PASS and `kit stage TZ-89` PASS; §4's V2–V3 run there as written; G1 and G2 measured under Python 3.11, 3.12 and
  3.13.
- Twenty-seven mutations of the patched `vps/liq.py` and `vps/press.py` — each bound of the tolerance, its sign and its
  size, a stray bucketed or unrecorded, the log's once, the cover from the stray's own minute, a stray at the window's
  end, a row it cannot read skipped or uncounted, no restart of the cover, the strays' retention and their place in the
  record, a v1 record loaded or read, a venue's unreadable strays carried, the strays not carried over, no write at
  start, the press naming no stamp check, the arrival read early — all 27 turned the selftest red.
- `vps/liq.py` against a local stand-in of the three venues under `websocket-client` 1.7.0, 15 s: OKX's six details
  stamped a day before sending were six strays at 86 400 000 to 86 400 001 ms and its six stamped at sending were
  bucketed; Binance's 3 and Bybit's 4 events were bucketed with no stray; a v1 record holding a 9e9 OKX bucket was
  replaced at start; the stray was logged once; `maxrss_kib` 29 244.
- The reading script on records of TZ-88's form with OKX stamped a day early, after 10 and after 26 hours — after 26
  its buckets lay inside the spans, `outside every span 0`, stamped −24.97 to −23.98 h — and on a record of this TZ's
  form.
- `kit grow` on the map against the file it replaces — PASS.
