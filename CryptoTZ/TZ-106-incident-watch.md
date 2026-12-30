# TZ-106 — the incident watch: a hack, a stopped network or a robbed exchange is told within seconds; the futures' table keeps its lines

**Contract:** v36 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-106-incident-watch.md`
**Report:** `CryptoReports/TZ-106-incident-watch-report.md`
**Class:** branch TZ (contract §8) — it authorises five repository files besides its report.
**Branch:** `claude/tz-106-incident-watch`
**Host:** the VPS — R1 exists only there.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs the
checks and takes one reading, and judges nothing.
**Base:** `main` at `89723dc` with this delivery's uploads — the map `2026-12-30-c`, the methodology `2026-12-30-b` and
`ARCHITECT-PROOF.py`; `vps/` as TZ-105's merge left it.
**Rests on:** map §10 rows «A shock on a coin reaches the owner only when he presses» and «What the next TZ that opens
`vps/press.py` carries»; inv. 21, 22 and 38; contract §7 items 6, 9 and 15, §7b item 15, §8, §9.
**Previous TZ:** TZ-105, pull request #90, merged at `e8ca12c`.
**Trigger:** `EXECUTE TZ-106`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-30-c.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-30-c.**` |
| direction engine | `### 3.12 Direction engine — veto cascade` |
| catalyst registry | `### 3.15 Catalyst registry` |
| exhaustion measure | `### 3.16 List exhaustion — the day-range measure` |
| analytical engine | `## 11. Analytical engine` |
| squeeze block | `### 3.17 «РИСК ВЫНОСА» — the day's own risk` |
| newest invariant | `74. **A chat is handed off only under a marker` |

| File | Lines | MD5 |
|---|---:|---|
| `index.html` | 4018 | `6af774367ca4cb8db1ed90bf10746aae` |
| `main.py` | 518 | `0e3ead8c300d2ee6783303c4bf2fb6b5` |
| `catalysts.json` | 17 | `f9b2dd4a3594134b2b7b603de19075c3` |
| `bench/exhaustion-calibration.txt` | 175 | `3b8730b254467c9df4c0a845a0f3cfb3` |

Files this TZ's gate adds:

| Added file | Lines | MD5 | Required |
|---|---:|---|---|
| `ANALYST-INSTRUCTIONS.md` | 2029 | `678a3b11c98f68e95f436a4d13aaa74d` | equal — it prints the answer's separators and blocks as §6's patch checks them |
| `vps/press.py` | 2536 | `2d9cd242da99f8f4872703ce8e0b3253` | equal — §6's patch is written against these bytes |
| `vps/selftest.py` | 8459 | `3f6fefd519b3acb3d701b60109079882` | equal — the same |
| `vps/manifest` | 16 | `1b0454e2e3d606c9f28238fc4ae8edff` | equal — the same |

The map itself: 2780 lines, MD5 `244367de983b9d12c3d84f2db520ef78` — reported, not enforced.

---

## 1. Goal and scope

**The owner's two orders of 30.12.2026.** TAO's wallets were robbed and Bittensor's chain was halted, and he read both
elsewhere first: no program of this system reads the news between two presses. And the answer's table «ДЕРИВАТИВЫ BTC» breaks
its lines on his phone.

- **`vps/alarm.py`, under `crypto-alarm.service`** — no model, no credential, no run requested. *It reads* the public stream
  `wss://news.treeofalpha.com/ws` — accounts of X, the crypto press, Upbit's and Bithumb's notices — and, on a thread of its
  own every 30 s, the public page of ZachXBT's channel; after a reconnect it asks the stream's history once for the gap.
  *It tells at once* an unscheduled closure of deposits, a warning or a delisting at either Korean exchange; one of 24
  exchanges robbed, or its withdrawals closed; a list coin's network or service stopped, the coin the subject of the
  sentence; a hack of 50 M USD or more anywhere. *It tells when the price confirms* a hack named beside a list coin: once
  the coin has fallen against BTC, from its high of the hour before the line, by three of its own hourly moves and by 1.5 %
  within twenty minutes. *The alert*, through the outbox, carries the line, its author and link, the price and the book's view
  of the coin by `radar.heat`; one a coin and kind a day, one a robbed exchange a week. *The record*,
  `/var/lib/crypto-auto/alarm.json`, keeps every judged line 45 days with what became of it. A stream silent for an hour is
  told once, and its return once.
- **`vps/press.py`** — the futures' table is 34 columns wide, one column of figures in three groups with a blank line between
  them, no figure changed; where fewer than three venues' liquidations count, a line under the table names them, the row's label
  no longer. The digest's separator is the methodology's sixteen signs. `check` wants each block of the press whole and in order, where it
  wanted its lines anywhere.
- **`vps/selftest.py`** — section AR, 110 checks; AF and AI two more each.

### Files to Create
`vps/alarm.py` and `vps/units/crypto-alarm.service`, by §6's patch.

### Files to Modify
`vps/manifest` — `crypto-alarm.service` —, `vps/press.py` and `vps/selftest.py`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
A copy of the staged `vps/` at `/run/tz106-vps`, removed after R1, and R1's one transient unit, `--wait --collect`. No
persistent unit, timer or service is started, enabled or installed (item 15): the deployer installs the merge. No file under
`/var/lib/crypto-auto/` or `/var/spool/crypto-auto/` is written or removed, and no message is sent.

### Not touched
The methodology, the map, the contract, the kit, `ARCHITECT-PROOF.py`, `analyst/**`, `journal/**`, every other file of `vps/`,
`index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline, exit 0: `selftest: sections 43 checks 1513 failed 0 empty 0` | the Architect's run of the base beside this delivery's documents |
| G2 | After it, exit 0: `selftest: sections 44 checks 1627 failed 0 empty 0`; AF reads 215 where it read 213, AI 25 where it read 23, AR 110 is new, no other line differs | the same runs of the patched tree under Python 3.11, 3.12 and 3.13 |
| G3 | R1 exits 0 under `MemoryMax=128M` and prints one line `alarm-probe: open=1 … history=N … TAO price and hourly move P S%`, N above 0 | the Architect's session ran this probe on 30.12.2026: `open=1`, `history=292`, the channel `HTTP 200, post 380`; the price unread there alone, the exchange's futures host answering that machine 451 and the VPS at every press. That day's builds ran beside it for two hours, their resident set 44 MiB at the most |
| G4 | How many lines a minute brings, and whether the channel answers the VPS, registers nothing | a reading: the watch stands on the stream, and a channel that refuses is logged and asked again |

**An R1 that exits otherwise is stated with its log and does not stop the push:** the code is right and the host is the
question, which the audit answers before any merge.

---

## 3. Run order

1. **`kit open TZ-106`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **`kit stage TZ-106`**, then V1–V4 (§4), then a commit with §7's message — local, not yet pushed.
4. **R1**, below.
5. Push: `git push -u origin claude/tz-106-incident-watch`; a pull request titled `TZ-106: vps — hacks and stopped networks
   told within seconds, the futures' table keeps its lines`, its body naming this TZ — or contract §8's fallback.
6. `kit usage TZ-106` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-106`; the
   report to `main` by `git push origin HEAD:main`; `kit clean TZ-106`; the closing message.

**R1 — both sources and the price once, as the service's user in its sandbox.** Three shell lines, run from the repository root
as written; the report carries the log in full:

```
rm -rf /run/tz106-vps && cp -r vps /run/tz106-vps && chmod -R a+rX /run/tz106-vps
python3 -I EXECUTOR-KIT.py log alarm-probe -- systemd-run --wait --collect --pipe --unit=crypto-tz106-probe -p User=cryptoauto -p Group=cryptoauto -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p NoNewPrivileges=yes -p MemoryMax=128M -p Environment=PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /run/tz106-vps/alarm.py --probe 60
rm -rf /run/tz106-vps
```

---

## 4. Validation

- **V1.** `kit stage TZ-106` — PASS, the five files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax -- python3 -m py_compile vps/alarm.py vps/press.py vps/selftest.py` — exit 0; then
  `rm -rf vps/__pycache__`.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then this, which prints the lines G2 names and no
  other (its exit is 1, `diff`'s own):

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4.** `kit log unit-verify -- systemd-analyze verify vps/units/crypto-alarm.service` — exit 0.
- **V5.** R1 — G3.
- **V6.** `kit units` — PASS: no transient unit left; `git status --porcelain --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).
- `kit close`'s `secrets` step may warn of token patterns in `vps/selftest.py`: they are built at run time and are no value.

---

## 5. Parameters

Every constant of the watch was read on one replay: the stream's 505 000 lines from 21.12.2023 to 28.12.2026 and the channel's
posts, priced by Binance's minutes from 04.2025 — 99 alerts in 21 months, 77 true by the Architect's marking.

| Name | Value | Derived from |
|---|---|---|
| `SIGMAS` · `FALL_MIN` | 3.0 · 1.5 % | they tell all eleven true falls of the replay; 2 % tells nine, 3.5 moves ten, and 1 % adds false ones alone |
| `SIGMA_H` · `WAIT_MIN` · `CHECK_S` | 720 h · 20 min · 20 s | thirty days of hourly moves; the slowest true fall came 15 minutes after its line, and 30 or 60 minutes add false ones alone; at most five lines ever waited at once, 300 of the 2 400 an address may spend a minute |
| `HUGE_USD` | 50 M USD | from 50 to 100 M five true incidents in 21 months for one false; from 20 to 50 M twenty lines, smaller protocols and regional exchanges |
| `HUGE_CHARS` · `TAIL_CHARS` · `HEAD_CHARS` | 200 · 60 · 260 | the opening holds the news; the words after a sum tell a story retold |
| `NEAR_CHARS` · `COINS_MAX` | 60 · 3 | a farther or a crowded name stands beside another's hack |
| `QUIET_H` · `RAID_H` | 24 h · 168 h | an incident's second day is told again; no exchange was robbed twice in a week, and the press retells one for days |
| `CHANNEL_S` | 30 s | ZachXBT named Bybit's theft 17 minutes before the stream and NEAR Intents' 25 |
| `PING_S` · `LIVE_S` · `FIRST_S` · `MAX_S` | 20 · 60 · 5 · 300 s | `vps/liq.py`'s heartbeat and `vps/announce.py`'s reconnects |
| `SILENT_S` · `LATE_MIN` · `KEEP_D` | 1 h · 6 h · 45 days | the owner is told of a blind hour, never of an old line; the monthly audit reads a whole month |
| `SEPARATOR` · `TABLE_COLS` | 16 signs · 34 | his phone's screenshot of 30.12.2026: 19 such signs, 38 columns |

**What the merge does on the host:** within five minutes the deployer installs it behind the selftest and starts
`crypto-alarm.service`; the first alert comes with the first incident. A change of the token list then changes `NAMES` in the
same TZ, or the selftest is red. **A rollback is this pull request reverted:** the installer removes a unit the tree no longer
carries, and the base's selftest is green beside the new methodology (G1).

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-106-incident-watch.patch` | 89155 | `afc1ae359cfdd4b2e8634e7a3aebcbb9b02b47002403ea2000656b7d1389b4c7` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/alarm.py` | 678 | `05bfd543a6ed60ede93e266ca3bde6ece76716fdac72dbec082cfb1337fe36d4` |
| `vps/manifest` | 17 | `ab7adcb8849fb9fb1f8b6387040cecb2ef88e72a3563b00e0a7abf48304173a7` |
| `vps/press.py` | 2541 | `e137afbdc9aec852ee5dd3d6c1b340dd6e934be71060a60b4d1cccc3253e57e1` |
| `vps/selftest.py` | 8993 | `d67c94e53096009bf8841cdc670aa122f5cb7c7fc54d24c88bb484139fded793` |
| `vps/units/crypto-alarm.service` | 24 | `4d08fd1fe89339a8daebd53e4ab67ac6ef70bb00ae5eec7f68d0c49d1390d4ea` |

---

## 7. Commit Message

```
TZ-106: vps — the incident watch: hacks, stopped networks and robbed exchanges told within seconds; the futures' table keeps its lines
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defects read:** the table was wider than his phone's 38 columns in 12 of the 18 presses since 03.12.2026, 42 on the
  screenshot; and the radar's 34 days hold seven alerts, none an incident.
- **Every other output equal:** old and new block on 20 000 random inputs — equal figures, circles and sentences; the new
  `check` gives December's nine answers the old one's verdicts.
- **The day itself through the program:** every line of 30.12.2026 at its own second, the exchange's prices of that minute —
  TAO told at 05:33:10Z, 40 s after the first public word; and `ARCHITECT-PROOF.py watch` on three months equals the replay
  alert for alert.
- **1 776 lines of dashes, dots and signs, none holding the loop:** two patterns of the first draft did.
- **Eighty-seven mutations, each red.**
- The selftest of the base and of the patched tree under Python 3.11, 3.12 and 3.13: G1 and G2.
- `kit open TZ-106` and `kit stage TZ-106` on a fresh clone of this delivery's final tree, then V2 to V4 there; `kit caps` on
  this file; `kit grow` on the map and the methodology.
