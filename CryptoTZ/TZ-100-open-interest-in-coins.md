# TZ-100 — BTC's open interest is counted in coins, and its takers in one unit

**Contract:** v36 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-100-open-interest-in-coins.md`
**Report:** `CryptoReports/TZ-100-open-interest-in-coins-report.md`
**Class:** branch TZ (contract §8) — it authorises three repository files besides its report.
**Branch:** `claude/tz-100-open-interest-in-coins`
**Host:** the VPS — R1 and R2 are readings from that machine.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, takes two
readings, runs the checks and judges nothing.
**Base:** `main` at `3ea78d3` with this delivery's uploads — contract v36, the methodology and the map both at
`2026-12-25-a`; `vps/` as TZ-99's merge left it.
**Rests on:** map §10 rows «BTC's open interest was counted in dollars» and «The alert counts to a hundred and leaves an unread
coin unnamed»; inv. 21, inv. 38; contract §4, §7 items 6 and 14, §7b item 15, §8, §9.
**Previous TZ:** TZ-99, merged at `c036c10`.
**Trigger:** `EXECUTE TZ-100`, with nothing under it.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-25-a.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-25-a.**` |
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
| `ANALYST-INSTRUCTIONS.md` | 2151 | `735100a461bc9e6fac019df8a22ba620` | equal — section AN reads three of its sentences |
| `vps/press.py` | 2220 | `1a4172b85893c9dbb2859e1998446ad2` | equal — §6's patch is written against these bytes |
| `vps/score.py` | 957 | `de684c5f925a9ab201c2cdc56ead0b02` | equal — the same |
| `vps/selftest.py` | 7707 | `3f8c104c1cb88c857c816cc9afc5eb3d` | equal — the same |

The map itself: 2803 lines, MD5 `2650f80e4bbcaee68e3b288b9230ea5f` — reported, not enforced.

---

## 1. Goal and scope

**The audit of the answer of 24.12.2026T22:15Z** found its verdict — «BTC вырос … на закрытии шортов: открытых позиций стало
меньше» — resting on a figure that was wrong, and the figure wrong in every answer that read three venues.

**The cause is the Architect's rule and code of TZ-88,** and both halves stand in the press records on `main`:

- `read_deriv` compares open interest in **dollars**, which move with the price, and for OKX sets one contract now against
  all the venue's BTC contracts a day earlier — `deriv.venues.okx` reads −28 to −38 % in all seven records that hold it;
- it adds Binance's takers, counted in coins, to OKX's, counted in dollars — 138 725 to 4 454 372 513 on 24.12 — so the
  printed share of buyers is OKX's alone.

| Answer | Printed | The three perpetuals counted in coins | BTC's ordinary day |
|---|---|---:|---:|
| 03.12.2026 | −6.9 %, «лонги выходят» | +4.1 % | 1.6 % |
| 04.12.2026 | −13.9 %, «лонги выходят» | +1.4 % | 1.6 % |
| 10.12.2026 | −10.1 %, «лонги выходят» | −0.5 % | 1.8 % |
| 24.12.2026, 22:15Z | −2.3 %, «шорты выходят» | +1.0 % | 1.8 % |

- **`vps/press.py`** — a venue's change over 24 hours is counted in coins between two rows of its perpetual's own series, for
  OKX `open-interest-history` in place of the series of all its contracts; the block's change is the venues' laid on their
  level; the takers are summed in dollars. A change no larger than BTC's own ordinary day — the median 24-hour change of the
  180 rows the positioning read already holds — is «без изменений», one line and one white sign. Two rows that stand not 21
  to 27 hours apart name no day. Each series is asked for thirty rows: of twenty-five, the hour that turns during a press
  drops the day's own. The row names its unit. The field `openPrice`, read for this alone, goes.
- **`vps/score.py`** — the daily alert counts the closed trades and no longer «из 100 нужных для проверки»: the exam of
  24.12.2026 replaced that count. A position on a symbol the day's read missed is named on a line under the count.
- **`vps/selftest.py`** — section AN, and the three expectations that held the old arithmetic.

### Files to Create
None.

### Files to Modify
`vps/press.py`, `vps/score.py`, `vps/selftest.py` — all three by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
R1 is one request to GitHub's public API. R2 runs the patched reading once from the branch, on the exchanges' public
endpoints, and writes nothing. No unit is started, stopped or installed, no analysis is started and no message is sent: the
deployer installs the merge.

### Not touched
Every other file of `vps/`, the methodology, the map, the contract, the kit, `analyst/**`, `index.html`, `main.py`,
`catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| R1 | `200` from `api.github.com` and a list whose rows carry `tag_name` and `published_at`; **the reading:** the newest row's two fields. A refusal is reported and blocks nothing | the Architect's read of the same address on 25.12.2026: `v5.0.5-stable`, 2026-10-28T14:04:26Z; the host serves eleven rows of methodology §6a to this machine |
| R2 | the block's head names three venues, each with a `day` figure; «ordinary» above zero; **the reading:** the block and the line under it. A venue that refuses is asked once more five minutes later, then reported; it blocks nothing | all but one answered this machine in the press of 24.12.2026T22:15Z (`lanes.deriv`: `ok binance,bybit,okx`); OKX's `open-interest-history` stands on the same host and answered the Architect's on 25.12.2026T06:54Z — `200`, newest first, `[ts, contracts, coins, USD]` |
| G1 | Baseline: `selftest: sections 39 checks 1334 failed 0 empty 0` | the Architect's runs of the base with this delivery's methodology under Python 3.12 and 3.13 |
| G2 | After it: `selftest: sections 40 checks 1361 failed 0 empty 0`; AB reads 145 and AF 162 where they read 144 and 161, AN is new with 25, no other line differs | the same runs of the patched tree |
| G3 | Registers nothing; **the reading:** the next press's block against its own `positioning.BTCUSDT.oi24` | the Architect's, from the repository |

---

## 3. Run order

1. **`kit open TZ-100`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **R1:**

```
python3 -I EXECUTOR-KIT.py log algo-releases --sh -- 'curl -sS -L -m 20 -o /tmp/algo.json -w "%{http_code} %{url_effective} %{size_download}\n" "https://api.github.com/repos/algorand/go-algorand/releases?per_page=5"; python3 -c "import json; d = json.load(open(\"/tmp/algo.json\")); print(*([(r[\"tag_name\"], r[\"published_at\"]) for r in d] if isinstance(d, list) else [str(d)[:200]]), sep=\"\n\")"; rm -f /tmp/algo.json'
```

3. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
4. **`kit stage TZ-100`**, then V1–V4 (§4), then **R2**, then a commit with §7's message:

```
cat > /tmp/coins.sh <<'EOF'
cd vps && python3 -c "
import time, press
n, t, f = press.Net(), int(time.time() * 1000), press.FAPI + '/fapi/v1/'
p, k = n.json(f + 'premiumIndex?symbol=BTCUSDT'), n.json(f + 'ticker/24hr?symbol=BTCUSDT')
o = press.positioning_one('BTCUSDT', n, t)
d = press.read_deriv(n, t, float(p['markPrice']), float(p['lastFundingRate']), float(k['priceChangePercent']), o.get('oi_day'))
print(*press.deriv_block(d)[0], sep='\n')
print({v: round(x['day'], 2) for v, x in d['venues'].items()}, 'binance 4h', round(o['oi24'], 2), 'ordinary', round(o['oi_day'], 2), d['notes'])"
EOF
python3 -I EXECUTOR-KIT.py log coins-live -- bash /tmp/coins.sh; rm -f /tmp/coins.sh; rm -rf vps/__pycache__
```

5. Push: `git push -u origin claude/tz-100-open-interest-in-coins`.
6. A pull request titled `TZ-100: vps — BTC's open interest in coins, its takers in one unit`, its body naming this TZ — or
   contract §8's fallback.
7. `kit usage TZ-100` and `kit units`; back on step 1's checkout (contract §4a step 7); the report, which copies R1's and
   R2's lines whole; `kit close TZ-100`; the report to `main` by `git push origin HEAD:main`; `kit clean TZ-100`; the
   closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-100` — PASS, the three files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax -- python3 -m py_compile vps/press.py vps/score.py vps/selftest.py` — exit 0.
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
| the ordinary day | the median 24-hour change of BTC's own 180 four-hour rows | no number is typed: methodology §4a's `ordinary` for the price is the same rule |
| a day's two rows | 21 to 27 hours apart | the venues post hourly and stood level in all seven records that hold three; a series that stopped would read its own silence as a change |
| rows asked | 30 | twenty-six reach a day back once the hour has turned |

**What the merge does on the host:** the deployer installs it behind the selftest within minutes; the next press prints the
corrected block. **Reverting this pull request is the whole rollback.**

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-100-open-interest-in-coins.patch` | 38565 | `c32a12424ccd1423bb7346bf71e31ff908cc9ee1e72978ad1a1bc4a1fcac74f7` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/press.py` | 2229 | `f531dae8c7266cdf21ae5ccedf93a202d25f23b85580830135c5ce6a6d7d8f74` |
| `vps/score.py` | 957 | `db4c77fd8aac32c8727778905461d8f5007bd50c2fef02e7ab732338bd3985bb` |
| `vps/selftest.py` | 7826 | `5460e05ad7a3fddfcbf9e33c6fa3502e58a9aea79bcba3e80892d1b88c82051c` |

---

## 7. Commit Message

```
TZ-100: vps — BTC's open interest is counted in coins, its takers in one unit
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defect reproduced and gone, on all nine press records that hold the block** (27.11 to 24.12.2026), rebuilt from the
  records, Binance's metrics archive and OKX's own series: the base's `read_deriv` returns each record's figure and class to
  the decimal; the patched one returns §1's third column, and −0.8, −1.8, −0.3, +2.5 and +2.5 % for the other five. On
  03.12.2026 it reads «новых шортов», with which the count of ten is МЕДВЕЖИЙ 5/10; BTC fell 22.6 % in the next forty-eight hours.
- **Why coins:** on Binance's archive, 55 142 hours from 09.2020 to 23.12.2026, dollars gave the day's change the opposite sign
  in 17 % of hours and in 29 % of those BTC moved 3 % or more; the day's change correlates with the price at 0.67 in dollars
  and 0.18 in coins. **Why the perpetual alone:** OKX's every contract against its perpetual, both in coins, 696 hours to
  25.12.2026 — the opposite sign in 18 %, a median gap of 1.6 points, 4.2 in every tenth hour.
- **Every other output equal:** the replay of the market word on the archive keeps its record — bearish less bullish −4.2 % of
  BTC's next week, 95 % [−7.4; −0.8] — and no card, level, size or refusal reads either figure.
- The selftest of the base and of the patched tree under Python 3.12 and 3.13: G1 and G2. The base's code passes its own
  selftest with this delivery's methodology, so the uploads break nothing before the merge.
- Thirty-two mutations, each turning a section red — the old dollar field, OKX's contracts or dollars for its coins, the takers
  unscaled on either side, the wrong row of a series, a stopped series read, twenty-five rows on any venue, the ordinary day
  read as another statistic or left out, the class at its edge, a venue's change dropped, the missed coin unnamed.
- R2's command against a stand-in for the three exchanges: the block, three `day` figures, nothing written; and
  `read_deriv` against OKX itself, the one venue the Architect's machine reaches.
- `kit stage TZ-100` on a fresh clone of this delivery's final tree, then V2 to V4 there; `kit caps` on this file; `kit grow` on
  the methodology and the map.
