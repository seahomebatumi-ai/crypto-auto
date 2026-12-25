# TZ-101 — the press reads the plan in force, and every figure of it at the freeze's own moment

**Contract:** v36 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-101-press-at-the-freeze.md`
**Report:** `CryptoReports/TZ-101-press-at-the-freeze-report.md`
**Class:** branch TZ (contract §8) — it authorises two repository files besides its report.
**Branch:** `claude/tz-101-press-at-the-freeze`
**Host:** the VPS — R1 is a reading from that machine.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, takes one
reading, runs the checks and judges nothing.
**Base:** `main` at `4e1c9e1` with this delivery's uploads — contract v36, the methodology and the map both at
`2026-12-25-b`, `ARCHITECT-PROOF.py` with its `replay`; `vps/` as TZ-100's merge left it.
**Rests on:** map §10 rows «The press was audited one figure a day» and «The journal lands four to seven hours after its
schedule»; inv. 21, inv. 38; contract §4, §7 items 6 and 14, §7b item 15, §8, §9.
**Previous TZ:** TZ-100, merged at `b8843ae`.
**Trigger:** `EXECUTE TZ-101`, with nothing under it.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-25-b.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-25-b.**` |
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
| `ANALYST-INSTRUCTIONS.md` | 2134 | `0fc9b2e247d417f838f5a4ed6b32e6a4` | equal — section AO reads three of its sentences |
| `vps/press.py` | 2229 | `69cf2f9594e21ab777e0a98a5142f2a4` | equal — §6's patch is written against these bytes |
| `vps/selftest.py` | 7826 | `e5ac5ae4a08ab41d15a05bec7cca9fc8` | equal — the same |

The map itself: 2805 lines, MD5 `b127041882be2b4df4d0126244ea6774` — reported, not enforced.

---

## 1. Goal and scope

**The audit of the answer of 25.12.2026T07:35Z** found its «no entry» right and these figures of it wrong, every one by the
Architect's own rules and code:

| Figure | Printed | True | Cause |
|---|---:|---:|---|
| list coins the system is short of | 27 | 25 | the rule without the plan's half, and no look at today: SKY's half was taken on 19.11 and its rest stopped at the entry on 27.11; TRX's exit was due, and done, at 00:00Z |
| BTC's week and two weeks | +7.4 %, +4.6 % | +10.5 %, +6.3 % | counted from the snapshot of the daily file, 24.12, and re-expressed at the frozen price |
| the week of QQQ, SPY, Brent, gold | +0.0, +1.5, +0.0, −0.6 % | +2.5, +3.4, +0.9, −1.0 % | counted from the first of eight daily closes |
| the fall line of BTC | 49 580.0, the price 49 580.1 | 48 146.9 | no distance asked of a line |

**`ARCHITECT-PROOF.py replay`, the same delivery's, then ran the whole press** at 336 random minutes of 29.10 to 23.12.2026 on
the exchange's archive, every figure against code that shares none of its own: **3 669 of 37 473 figures wrong in the press in
force, 0 of 38 431 in §6's.** Every level, stop, target and size it did print was right; 107 waiting cards of 1 267 it did not.

- **`vps/press.py`** — `read_book` reads `book.state_of(…, book.SCALE_R)`, the plan the alert, the ledger and the exam read; a
  position today's open or today's bar has closed is flat, `left` naming its side and why, and an entry its own day has
  stopped leaves the trend system's count. `structural()` goes: BTC's volatility is `main.py`'s formula on the 90 days of hours
  the exchange itself returns, and a week, BTC's or the world's, is counted from the same minute seven or fourteen days
  before; a missing hour or minute is `unread`, never another moment's. The map's week and month hold the payload's own day;
  a scenario line stands a quarter of a four-hour deviation from the price or more, else the next level outward is the line;
  the way beyond it is read on the whole map. The record's `v` is 2.
- **`vps/selftest.py`** — section AO, the made-up market of AF with its hours and minutes, and the expectations that held the
  daily file.

### Files to Create
None.

### Files to Modify
`vps/press.py`, `vps/selftest.py` — both by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
R1 runs the patched reading once from the branch, on the exchange's public endpoints, and writes nothing. No unit is started,
stopped or installed, no analysis is started and no message is sent: the deployer installs the merge.

### Not touched
Every other file of `vps/`, the methodology, the map, the contract, the kit, `ARCHITECT-PROOF.py`, `analyst/**`, `journal/**`,
`index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| R1 | three lines and no exception: BTC's price, week, two weeks and deviation, all numbers; four rows with a week each; the list's coins short, long and flat, 31 together; **the reading:** the three lines whole. A refusal is asked once more five minutes later, then reported; it blocks nothing | the same command against the archive in the exchange's place at 21.12.2026T09:41Z — week −2.96, two weeks −5.8, 27 short, 0 long, 4 flat — each figure equal to `replay`'s own; every endpoint it asks answered this machine in the press of 25.12.2026T07:35Z |
| G1 | Baseline: `selftest: sections 40 checks 1361 failed 0 empty 0` | the Architect's runs of the base with this delivery's documents under Python 3.12 and 3.13 |
| G2 | After it: `selftest: sections 41 checks 1396 failed 0 empty 0`; AF reads 165 where it read 162, AO is new with 32, no other line differs | the same runs of the patched tree |
| G3 | Registers nothing; **the reading:** the next press's record, `v` 2, its states against the plan on the archive, its weeks against the exchange's minutes | the Architect's, from the repository |

---

## 3. Run order

1. **`kit open TZ-101`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **`kit stage TZ-101`**, then V1–V4 (§4), then **R1**, then a commit with §7's message:

```
cat > /tmp/stands.sh <<'EOF'
cd vps && python3 -c "
import time, press, writer
n, t, f = press.Net(), int(time.time() * 1000), press.FAPI + '/fapi/v1/'
k = {r['symbol']: dict(p=float(r['lastPrice']), chg=float(r['priceChangePercent'])) for r in n.json(f + 'ticker/24hr')}
r = press.regime_of(press.btc_hours(n, t), k['BTCUSDT']['p'], open('../index.html', encoding='utf-8').read())
print(t, 'BTC', k['BTCUSDT']['p'], 'week', round(r['r7'] * 100, 2), 'two weeks', round(r['r14'] * 100, 2), 'vol', round(r['vol'], 7), r['word'])
print(*((w['sym'], w['price'], round(w['week'], 2)) for w in press.world_rows(k, n, t)))
names = writer.payload_symbols('..')
b = press.read_book(names, {s: k[s]['p'] for s in names}, t, press.book.live_day)
v = {s: press.stands(*b[s][:2]) for s in names}
print({x: sum(y == x for y in v.values()) for x in ('short', 'long', 'flat')}, 'of', len(names), 'flat', *(s for s in names if v[s] == 'flat'), 'left', {s: b[s][0]['left'] for s in names if b[s][0].get('left')})"
EOF
python3 -I EXECUTOR-KIT.py log stands-live -- bash /tmp/stands.sh; rm -f /tmp/stands.sh; rm -rf vps/__pycache__
```

4. Push: `git push -u origin claude/tz-101-press-at-the-freeze`.
5. A pull request titled `TZ-101: vps — the press reads the plan in force at the freeze's own moment`, its body naming this
   TZ — or contract §8's fallback.
6. `kit usage TZ-101` and `kit units`; back on step 1's checkout (contract §4a step 7); the report, which copies R1's lines
   whole; `kit close TZ-101`; the report to `main` by `git push origin HEAD:main`; `kit clean TZ-101`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-101` — PASS, the two files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax -- python3 -m py_compile vps/press.py vps/selftest.py` — exit 0.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then this, which prints the lines G2 names and no
  other (its exit is 1, `diff`'s own):

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4.** `git status --porcelain --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).
- `kit close`'s `secrets` step may warn of token patterns in `vps/selftest.py`: they are built at run time and are no value.

---

## 5. Parameters

| Name | Value | Why |
|---|---|---|
| `HOURS_D` | 90 days | `main.py`'s own window: over 121 days the two deviations differ by 0.33 % in the median, 2.24 % at most |
| a week | the open of the same minute | an hour's price stood 0.8 points off in the two weeks of 25.12.2026 |
| `TRIGGER_SD` | 0.25 of a four-hour deviation | 4 536 lines at random hours of 2020–2026, the protocol fixed before the reading: a nearer line fires falsely 11.3 points oftener [+6.4; +16.1], and 0.25 is the smallest of 0.25, 0.5 and 1 for which it holds |

**What the merge does on the host:** the deployer installs it behind the selftest within minutes; the next press writes a
record of `v` 2. **Reverting this pull request is the whole rollback.**

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-101-press-at-the-freeze.patch` | 41302 | `bf788a5dbdffde8c9c76960228e0e4e1860ad8c9f4bbf7b360772daee4b62530` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/press.py` | 2250 | `fe26b3127e87f2efced8fdd9bad216bc46f69729e972eb7ebbe516677cbefe5c` |
| `vps/selftest.py` | 8007 | `cb1a55e4b5a0927ef657d529ea268a3cf4f363ab0c4f7143683aa95d4eca9c53` |

---

## 7. Commit Message

```
TZ-101: vps — the press reads the plan in force, and every figure at the freeze's own moment
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defect reproduced and gone** — `ARCHITECT-PROOF.py replay` on both programs at the same 336 minutes. In the press in force:
  BTC's week in 317 of them, its two weeks in 320, nine of the world's weeks in ten, the trend system's count in 206, the
  regime word in 53, the market word in 32, the map undrawn in 27 — the days without a daily file; in §6's, none.
- **Every other output equal:** the kinds of figure wrong in neither run — the head, the day's moves, the futures, the positions,
  the ETF table, an event's range, every card's level, stop, target, refusal, size, loss, gain and liquidation — read 0 wrong in
  both.
- **The plan against the rule, 2020 to 2026:** the list's 826 entries hold 15 the answer would never have shown, four of them
  winners, the last ETH's short of 30.10.2026; over every asset of the archive 294 of 8 688, +0.04 R each. The two forms earn
  alike: the answer must name the one the owner trades.
- The selftest of the base and of the patched tree under Python 3.12 and 3.13: G1 and G2. The base's code passes its own
  selftest with this delivery's documents, so the uploads break nothing before the merge.
- Forty-seven mutations, each turning a section red — among them the hour for the minute, the next minute taken, a hole bridged, the
  forming hour counted, the rule without its half, an exit or a touch unseen, the first stop kept, a week without its day, no
  distance or twice it, the way read in two zones, an entry gone still counted, the hours' failure unsaid.
- R1's command against the archive in the exchange's place.
- `kit stage TZ-101` on a fresh clone of this delivery's final tree, then V2 to V4 there; `kit caps` on this file; `kit grow` on
  the methodology and the map.
