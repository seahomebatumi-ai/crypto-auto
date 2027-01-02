# SYSTEM MAP — Pro Crypto Tool

Technical contract of the live system: architecture, data flow, modules,
dependencies, invariants. Consult before any code change and when interpreting a
metric. Nothing here is history — the record of how the system got here is git
history plus `CryptoReports/**`. Workflow, roles and acceptance live in the
Architect's canon and in `EXECUTOR-INSTRUCTIONS.md` (the contract); this map
states only what the system is.

**Language.** English, except on-screen strings and board block names, which are
quoted verbatim in Russian because that is what the code prints.

---

## 0. Fingerprint

**Revision 2027-01-02-c.** TZ-107 to TZ-109 and TZ-111 are in force, TZ-111 merged 01.01.2027T23:05Z (`a45cef4`); TZ-110 was
rejected and its pull request #95 is closed. **TZ-112, January's, ships beside this revision, and what this map says of it
holds from its merge:** ten places of whales, an alert that hides no signal, spools that take plain files alone, no August instrument in the tree. The exam
stands at four checks of five, the fifth at 1 of 3 (§10, row «The engine places no order on the exchange»). The host stays at
1 vCPU and 1 GB — the owner's decision of 22.12.2026.

**No bench has a row in the file table.** It pins the four files a TZ header fingerprints: three production artifacts and the
calibration record (below). A bench there would put a hash in every TZ header for a file whose control is being a gate step; a
TZ that needs a bench's figure states it in its own `§0`.

Every TZ header quotes this block IN FULL — every anchor of the table below and the file
table, never a subset. The Executor takes the anchor list from that table, cutting it by the
table's own rows and never by the anchor names it expects (contract §5 step 2, since v23),
matches each as an
exact substring against the repository copy before any work and records the text each match
returned (contract §5); any mismatch is BLOCKED, and since contract v22 a header that omits one
is BLOCKED as well. **The number of anchors is not restated in this sentence** — it is the
height of the table, and a count carried beside a table it does not control goes stale the
first time the table grows (inv. 20).

**An anchor is a string COPIED out of this file, never one recalled from the rule it names,
and it is verified as a literal substring before this block is published.** **An anchor nobody
can match does not fail loudly**: it fails in whichever direction the matcher happens to be
written, and a blocking gate is the one control that may not have such a direction.

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2027-01-02-c.**` |
| direction engine | `### 3.12 Direction engine — veto cascade` |
| catalyst registry | `### 3.15 Catalyst registry` |
| exhaustion measure | `### 3.16 List exhaustion — the day-range measure` |
| analytical engine | `## 11. Analytical engine` |
| squeeze block | `### 3.17 «РИСК ВЫНОСА» — the day's own risk` |
| newest invariant | `74. **A chat is handed off only under a marker` |

Live files at this revision — the set every TZ header and every report fingerprints:

| File | Lines | MD5 |
|---|---:|---|
| `index.html` | 4225 | `babd6bf61e881a4862b636e9e5f67d16` |
| `main.py` | 518 | `0e3ead8c300d2ee6783303c4bf2fb6b5` |
| `catalysts.json` | 17 | `f9b2dd4a3594134b2b7b603de19075c3` |
| `bench/exhaustion-calibration.txt` | 175 | `3b8730b254467c9df4c0a845a0f3cfb3` |

The calibration record is fingerprinted because it is one of exactly two places
`DAY_RANGE_ABNORMAL = 1.39` exists and gate step 10 compares the two on every push (inv. 46).

**That record describes the universe of its OWN run and is never edited to match a later
one** — its header names the 28 declared tokens of that run; nothing calibrated in it moved at
30, both added coins being `fut:true` (§3.16), and rewriting it would be inv. 46 read
backwards. It goes stale by design.

Gate at this revision: `bench.yml`, **11 steps, 585 354 checks** — 109 · 130 · 372 · 255 708 · 3 424 · 24 692 · 24 598 ·
36 078 · 19 605 · 220 598 · 40 — counted by the Architect on TZ-112's tree; the runner's reading is its report's. Until that
merge `main` runs 14 steps and 1 360 064 checks, read step by step off the runner's log of run `52958783413`: TZ-112 takes out
the three that guarded the retired instruments, 74, 774 130 and 506 checks, and moves no other count. **A step number in this
map is the eleven's.**

**The per-step counts are read off the runner's log** — `gh run view <id> -R
seahomebatumi-ai/crypto-auto --log` — with the negative control read RED on the same
instrument, so a count and the gate's ability to fail are read together: run `52959066658`, red at
`render_bench.py`, 16 failures. **A conclusion is one measurement and a count is another** (inv. 22,
43). Step 4's count is the runner's own line, not the residual of the sum.

**A step number in a report is the jobs API's, not this block's, and the two run +5 apart.**
The API counts the implicit setup and teardown steps around the job, so the figures above read
11 YAML steps here and 16 on the run page; the offset is uniform, and reading one numbering
as the other manufactures a map lag that does not exist.

---

## 1. Data flow

```
iPhone Shortcut → workflow_dispatch → GitHub Actions → main.py
   → CoinGecko /market_chart (90d hourly; BTC + 30 alts = 31 calls)
   + CoinGecko /coins/markets (ranks, FDV = 1 call)          32 calls/run
   → metrics → PATCH Gist → WebApp (GitHub Pages) on iPhone
```

| Module | Path | Runs | Reads | Writes |
|---|---|---|---|---|
| Data bot | `main.py` | hourly, Shortcut-triggered | CoinGecko | Gist: `coeffs.json`, `debug.json`, `history.json` |
| Calculator | `index.html` | in browser | Gist + Binance + `catalysts.json` + `states.json` | localStorage (order, side) |
| Catalyst registry | `catalysts.json` | static, served by Pages | — | edited by the Architect through a TZ |
| System state | `states.json` | `vps/states.py`, after the daily close (§3.18) | the exchange's daily bars, `tokens[]` | itself, one copy on `main` |
| Benches | `bench/**` | `bench.yml` on push/PR | production files at runtime | nothing tracked |
| Analytical engine | `ANALYST-INSTRUCTIONS.md` + `analyst/**` | the owner's button in Telegram: one headless session on the VPS | `analyst/live.json`, `analyst/press/**`, `analyst/state.json`, `index.html` (`tokens[]`) | `analyst/state.json`, `analyst/log/**` |
| Assistant | `vps/**` | the VPS's units, installed from `main` alone (contract item 15) | the exchanges, Telegram, `analyst/**` | `analyst/live.json`, `analyst/press/**`, `analyst/score/**`, `analyst/paper/**`, a run's state and log (§11), the owner's chats |

**Schedule is not cron.** The only regular trigger is the Boss's iPhone
Shortcut: hourly from 09:00 to 01:50 local = **17 runs/day ≈ 16.3k CoinGecko
calls/month** since the universe reached 30, plus rare `push` runs on `main.py` /
`main.yml`. Cron in `main.yml`
was removed deliberately (June 2026): a second scheduler is a second source of
truth for freshness. Automation outside the repository belongs to the Boss and is
never duplicated or switched off from inside it.

**The 7 h 10 min night pause is part of the design.** Between 01:50 and 09:00
there are no runs, `coeffs.json` ages to ~7 h and `STALE_CRIT` lights every night
on a fully healthy system. Hence inv. 4: «schedule asleep» and «update failed»
are different states.

**Third file served by Pages — `catalysts.json`** (§3.15), next to `index.html`,
read by the frontend over plain XHR. The bot does not write it and it never
enters the Gist. If it fails to load, the layer goes dark with a banner and the
board keeps working (inv. 40).

**The board reads the Binance USD-M perpetual for every price and, since TZ-97, every
level (§3.14):** BTC and all thirty. Five — **XMR, LIT, HYPE, MORPHO, ARB** — are also declared perpetual-only, which the
day-range measure alone still asks (§3.16).

**Gist files**

- `coeffs.json` — `generated_at` + `btc` (min/max/price_pos/volatility + r7/r14/r30) + `analysis_data[]` (incl. `rank`, `rank_prev`, `fdv_mc`)
- `debug.json` — per coin: `candles_total`, `matched_90d/14d`, `returns_90d/14d`, `error`, `ranks_fetched`, `fdv_fetched`
- `history.json` — ≤ 720 points (~30 days): ub/ur/db/dr/ub90/db90 + rank `r`

**Frontend's own four Binance sources, all the perpetual's**

- ticker `fapi/v1/ticker/24hr` — 30 s, the whole list in one request (TZ-95)
- funding rate `fapi/v1/premiumIndex` — 5 min
- 90 daily bars `fapi/v1/klines` for BTC and each coin — hourly, the 30- and 90-day levels (TZ-97)
- `fapi/v1/fundingInfo` — hourly, the pairs that do not settle every 8 hours (TZ-97)

**Universe: 30 pairs.** Frozen at 28 from June 2026 until **03.09.2026**, when the Boss
added MORPHO and ARB as declared futures-only assets. The freeze stands again at 30: a
coin enters only on an owner decision, and that decision moves the contract's hard floor
before it moves any code (inv. 2, inv. 59).

---

## 2. Bot mathematics — `main.py`

- Bucketing: `floor(ts_ms / 3.6e6)` → hourly buckets; keys common to BTC ∩ coin.
- Returns: **only between adjacent buckets**; returns across gaps are dropped.
- Betas: OLS with intercept, separately up (BTC hour > 0) and down (< 0); windows 14d and 90d. Minimums: 24 matched (14d), 120 (90d); < 5 returns in a direction → `None`. The intercept (alpha) is deliberately unused: at 14d its standard error is comparable to the estimate itself.
- `up_beta_90`/`up_r2_90` and `down_*` are always paired: `fit_stats` returns either (float, float) or (None, None).
- `corr_90`: Pearson over all 90d returns. `volatility`: std of hourly returns over 90d. `min`/`max`/`price_pos`: over 90d.
- `btc.volatility` — BTC's own hourly volatility over 90d; the frontend uses it to size the BTC-crash ceiling (§3.2).
- `btc.r7` / `btc.r14` / `btc.r30` — BTC's own return over 7/14/30 days, from the already-downloaded series: **zero new API calls**. Needed for `res7` (§3.9). `null` is a normal state and the frontend must survive it (inv. 9). Windows are cut from the LAST point of each series; a few minutes of offset between BTC and an alt is below noise at a 7-day horizon.
- `fdv_mc` = `fully_diluted_valuation / market_cap` from the same `/coins/markets` call as ranks (zero new requests). Values < 0.95 and > 100 are discarded as supply-data garbage. `None` is normal: coins without a max supply (ETH, XMR) return FDV `null`.
- `error = true` ⇔ too few 14d points or a failed request → the card renders NO DATA.
- The bot does not depend on a spot pair existing: betas come from CoinGecko.

**Integrity cross-check.** From the single-factor identity `σ_BTC = σ_alt·√R²/|β|`,
BTC's hourly volatility recovered from five independent cards reads 0.316–0.393 %/h
(mean 0.367 %, spread ±11 %): betas and R² are computed correctly.

---

## 3. Frontend mathematics — `index.html`

- `ratio = (target − btc)/btc`; `1 + ratio = target/btc > 0` always.
- `rawBeta` = up_beta | down_beta by the sign of `ratio`; null / non-number → card shows **NO BETA**.
- `beta = rawBeta × stress` (normal 1.0 / panic 1.3 / crash 1.8).
- Forecast: `growth = (1+ratio)^beta`; `pPct = (growth−1)·100`; `pred = cur·growth`.
- Liquidation from `pred`, isolated, `LIQ_MMR = 0.0125`: LONG `pred·(1 − 1/L + MMR)`, SHORT `pred·(1 + 1/L − MMR)`. Fees and funding excluded. **Base on the card is `pred`; on the board it is the entry price `E`.**
- `LIQ_MMR = 0.0125` was recovered by back-calculation from three of the Boss's real positions (XMR 1.28 %, YFI 1.25 %, LIT 1.13 %); the earlier 0.01 placed liquidation further away than reality — an error in the dangerous direction.
- Confidence (0–100): `0.45·R²₁₄ + 0.25·R²₉₀ + 0.20·(1−min(div90,1)) + 0.10·(1−min(vol%/3,1))`; missing components drop out with renormalisation. Colours: ≥ 70 green, 40–69 yellow, < 40 red.
- **R² in both rows (14d and 90d) shares one scale:** < 0.30 red, 0.30–0.60 yellow, ≥ 0.60 green.
- ρ (`corr_90`): ≥ 0.75 green, 0.5–0.75 yellow, < 0.5 red. There is no separate 14d/90d beta-divergence glyph — divergence is already inside Conf.
- **МДЛ gate** (`gateState`, pure display): red when `Conf < 40` OR `R²₁₄ < 0.25` OR (`corr_90` present AND `|ρ| < 0.5`); green when `Conf ≥ 70` and the rest hold; yellow otherwise. High Conf measures correlation-model quality, never direction.

**Boss-approved display conventions — unchanged without his explicit request:**
funding colour = payment direction for the pressed side, «зелёный = мне платят,
красный = я плачу» (§3.1) · 14d beta on the card next to R² · МДЛ is the single
model-trust signal, no duplicate icons · Min/Max blinking and the running edge
borders are never removed (inv. 19); improvements may be proposed, never silently
applied.

**Production constants, one place each (inv. 20).**

```
LIQ_MMR 0.0125 · H_NOISE 168 · H_BTC 168 · H_REACT 12
L_CAP 7 · L_MIN 2 · INV_FLOOR_SD 2.0 · INV_CAP_SD 6.0 · MAX_MARGIN_LOSS 0.35
EFF_TREND 0.6 · PACE_Z 0.25 · VOL_ABNORMAL 2.0 · VOL_HARD 0.02 · VOL_STOP 0.03
RES_Z 1.0 · RES_R2_CAP 0.90 · FEE_TAKER 0.0005 · FUND_PAY_7D 21 · ARM_R 1.0
RR_MIN 2.0 · TGT_SIGMA_MIN 1.0 · ENTRY_CHASE_SD 0.5 · REG_STRESS_Z 2.0
DAY_RANGE_ABNORMAL 1.39 · CAT_WINDOW_D 14 · TIER_STRONG 70 · TIER_MID 50
TIER_MIN 35 · STALE_WARN_MIN 75 · STALE_CRIT_MIN 130 · TICK_STALE_MS 90000
LEVEL_BARS 90 · LEVEL_BARS_30 30 · FUND_H_DEFAULT 8
```

### 3.1 Trade side — explicit input

`currentSide ∈ {long, short}`, default `long`, set by the ЛОНГ/ШОРТ buttons, not
persisted to localStorage.

**Slider direction ≠ position side.** The slider sets a BTC scenario; the header
reads `BTC ВВЕРХ` / `BTC ВНИЗ`.

From `currentSide`: the leverage formula (§3.2) and the funding colour. From the
sign of `ratio`: beta choice, slider/button/arrow colours, both liquidation rows.

**Funding colour = the economic effect for the PRESSED side** — green «мне
платят», red «я плачу». Deriving the side from `ratio` inverted the colour
exactly when risk was being measured.

### 3.2 Leverage engine — three independent ceilings

All three are computed at a **7-day horizon** (`H_NOISE = H_BTC = 168`); the
minimum wins, rounded DOWN.

```
Invalidation level (invalidationInfo):
  ref   = min30 / max30   (absent -> min90 / max90, inv. 9)
  ref beyond entry -> src = 'вход'      no structure left, only noise
  structPrice = ref ∓ ½σ_day
  dist = clamp(dStruct, 2σ_day, 6σ_day)          INV_FLOOR_SD, INV_CAP_SD

1. STRUCTURE  L = 1/(dist + 1.645·Vol·√12 + MMR)          H_REACT = 12 h
2. NOISE 7d   need = LONG 1−e^(−q), SHORT e^q−1,  q = 1.645·Vol·√168
              L = 1/(need + MMR)
3. BTC CRASH  D = 2·btc.volatility·√168
              move = |(1 ∓ D)^β_adv − 1|                  L = 1/(move + MMR)
              β_adv = |β90 of the opposite direction|, tightened by the tail
              beta only when tail_r2 ≥ 0.10

RESULT = floor( min(three ceilings, cap) )
cap: L_CAP 7 · vol7/vol90 > 2 -> 3X · Vol ≥ 2 %/h -> 2X · Vol ≥ 3 %/h -> no leverage
RESULT < L_MIN -> «БЕЗ БЕЗОПАСНОГО ПЛЕЧА» + fixHint
```

**Why exactly three.** Structure — «can I exit at my own level before the
exchange does, plus 12 hours of reaction time». Noise — «will chop alone take me
out within a week». BTC crash — «do I survive a systemic move». They rest on
different quantities (distance to the reference / Vol / β), so the binding
ceiling differs per coin and the board names which one binds (`dec.binding`).

**Both distance clips are mandatory.** Without the 6σ cap an entry mid-range
produced «no leverage», reading a distant reference as huge risk instead of as
absent guidance; under `capped` the card says plainly that there is no nearby
reference and the stop must be held manually. Without the 2σ floor a move smaller
than two daily sigmas — noise, not a broken idea — would be promised as an exit.

**Horizon 7 days, not 30.** 30 days was the single most sensitive parameter in
the system — alone it moved the verdict two leverage steps. 7 days is the upper
bound of the Boss's typical hold.

### 3.3 Liquidation-touch probability — `liqTouchProb`

```
d = 1/L − MMR;   LONG b = −ln(1−d)   SHORT b = ln(1+d)
P(touch within H) = 2·(1 − Φ( b / (Vol·√H) ))     reflection principle, drift = 0
```

Shown as a 7d / 14d / 30d ladder from the **pressed** leverage button
(`currentLev`), not from the RESULT.

**Liquidation is a TOUCH event, not a terminal value** — the reflection principle
doubles the probability against the naive estimate. Risk is heavily back-loaded:
at Vol 1 %/h and 3X it is ~0 % over 7d, 3 % over 14d, 15 % over 30d. The touch
formula lives once, in `touchProb(vol, b, hours)`; break-even (§3.11) and
§3.17 use the same function — two copies of the reflection principle would
inevitably diverge.

**R² deliberately does not enter.** The position is not hedged against BTC, so
liquidation is caused by the coin's full move, not by the idiosyncratic part.

Side asymmetry is built in: price is unbounded upward, so at equal leverage a
short is always riskier than a long (Vol 1.0 %/h, 3X: long 14.6 %, short 29.6 %).

### 3.4 Margin risk — the fourth ceiling, HARD

`MAX_MARGIN_LOSS = 0.35`: exiting at the structural stop must not cost more than
35 % of margin. Professional replacement for «keep the stop within 10 %» — the
distance is set by the coin's structure, so what gets limited is the LEVERAGE,
not the stop. The division `MAX_MARGIN_LOSS / dist` lives in exactly one function,
`lMoney(dist)` (inv. 20).

```
hard mode      ⇔  inv.capped === false
contribution   =  max( lMoney(dist), L_MIN )
decision fields   parts.money · moneyHard · moneyBelowMin
```

**The condition is exactly `capped`, nothing else.** A clause `src ≠ 'вход'` was
rejected as arbitrary: at two different entries `dist` hits the same 2σ floor, so
the stop is mathematically identical and the rule must behave identically — with
the clause, an entry BELOW a broken low would have *lifted* the limit.

**The 2σ floor participates in hard mode, the 6σ cap does not.** A stop cannot be
placed quieter than noise, so 2σ is an honest minimum distance and money rules
apply to it. A level clipped by the 6σ cap is drawn, not tradable; the row stays
informational.

**The `L_MIN` floor is mandatory (inv. 26).** `loss/margin = dist·L` is
independent of position size, so the money rule speaks about the SHARE OF THE
ACCOUNT, not about survival. Without the floor, 538 of 1230 control setups
received «no safe leverage»; with it, none. When the stop does not fit even at
`L_MIN`, `moneyBelowMin` rises and the board says to take a smaller share of the
account instead. Measured price of the rule: 22 % of control setups get lower
leverage; across 3243 comparable setups on both sides not one case of leverage
rising.

### 3.5 FDV

`fdv_mc` in the badge next to the rank. Thresholds: grey < 1.5, yellow 1.5–3, red
> 3. **Context for unlock risk, never a standalone long/short trigger** — it says
how large future issuance is relative to float, i.e. which coins to check by hand.
Optional field (inv. 9); no max supply → not drawn.

### 3.6 Forecast uncertainty band — NOT IMPLEMENTED, reasoning fixed

`pred` is the conditional mean of only the part of the move BTC explains. The
idiosyncratic part is unforecastable by construction:

```
σ_idio(hour) = Vol·√(1−R²)      signal/noise = √(R²/(1−R²))
```

At typical R² = 0.15–0.36 signal/noise = 0.42–0.75, i.e. **the coin's own move
exceeds the part explained by BTC**. A 5–15 % simulation-vs-fact divergence is the
expected width of the distribution, not a model defect. A separate «signal/noise»
metric is therefore meaningless — it is identical to R², already on the card (§8).
The practical answer to this risk is the liquidation probability (§3.3), not a
band on the forecast.

### 3.7 Board CRYPTO FUTURE — the work surface

Full-screen overlay (`#board`, z-index 5000), opened from a card. The card is the
shop window, the board is the desk; there is no duplication by construction. One
coin at a time, session state only.

**Block order lives ONLY in the concatenation at the end of `boardHtml`** — the
blocks are computed above in their original order because of variable
dependencies. Reordering means moving 14 strings, never the code (inv. 15).

```
1 ИТОГ·СТОРОНА·ПОТОЛОК   2 ПОЧЕМУ ЭТА МОНЕТА   3 ДИАПАЗОН 90 ДНЕЙ   4 ТОЧКА ВХОДА
5 ВЫБОР ПЛЕЧА   6 РИСК ВЫНОСА   7 РАЗМЕР ПОЗИЦИИ   8 ГРАНИЦЫ СДЕЛКИ
9 ЦЕНА ВРЕМЕНИ   10 ЕСЛИ ИДЕЯ НЕ СРАБОТАЕТ   11 ЕСЛИ СРАБОТАЕТ   12 ЗАЩИТА ПОЗИЦИИ
13 ОТКУДА ПЛЕЧО   14 ДОВЕРИЕ К МОДЕЛИ
```

«РИСК ВЫНОСА» sits sixth deliberately (§3.17): it is the direct consequence of the
pressed leverage button (inv. 14) and must be read BEFORE size is chosen; it
declares no variable of the size block. «ЗАЩИТА ПОЗИЦИИ» sits twelfth: 10 and 11
are outcomes, 12 is the only action that converts unrealised profit into inability
to lose, and 13–14 are methodology and diagnostics. «СТОРОНА ПРОТИВ СТРУКТУРЫ» and
«ВНИМАНИЕ» come straight after the verdict: they are alarms, not sections.

**Position size — two input units.** `sizeMode ∈ {usdt, coin}`.

```
Identity: notional = qty·E = mrg·L.  ONE number is entered, the other derived.
usdt: mrg = posMargin;  notional = mrg·L;  qty = notional/E
coin: qty = posQty;     notional = qty·E;  mrg = notional/L
```

Switching the unit does not move position volume (recomputed through the identity
in `setSizeMode`, using the exact entry price from `entryState`, never a rounded
HTML attribute). In coin mode a leverage change keeps quantity and moves margin —
the correct order for «I want 1000 UNI» (inv. 16).

**Pressed-button highlight is one law of the board (inv. 17).** Exactly one button
lights in each group: side, leverage, size unit, entry point. For the entry point
the lit button is the preset price matching the current one within 0.25 % — half
the 0.5 % step of the −/+ buttons; if none matches, the pencil lights and that is
«своя цена».

**Funding in money:** `costUsd = |fr|·21·notional` (21 = 3 payments/day × 7 days),
identical to `cost% = |fr|·21·L·100` of margin. Both are shown; the block's colour
is the economic effect for the pressed side.

**Scroll anchor is mandatory (inv. 18).** The board re-renders wholly through
`innerHTML` on every action and every 30 s with the ticker. Restoring absolute
`scrollTop` caused a jump, because block heights ABOVE the reading point change
between renders. What is remembered is the section under the top of the screen and
the offset inside it; the key is the text of its `.bd-h`. Section gone → previous
behaviour; `scrollTop < 4` → no anchor.

**Metal on the frames.** The ring is a SECOND background layer: the block fill is
clipped to `padding-box`, the metal to `border-box`, and the border-wide gap shows
`linear-gradient(148deg, …)`. Radii stay exact (`border-image` breaks them) and no
new nodes, pseudo-elements or masks appear — decisive on a surface that re-renders
every 30 s. Highlights are near-white deliberately: at 1px and DPR 3 a soft
gradient collapses into one grey line.

**Switch is `:not([style])`.** Inline `style` on `.bd-sec` exists on exactly two
blocks — the alarms «СТОРОНА ПРОТИВ СТРУКТУРЫ» (red) and «ВНИМАНИЕ» (amber) —
where the border colour carries meaning. **Trap:** any new inline style on a
`.bd-sec` kills the metal on it; if an inline is needed, use a class.

### 3.8 «ШОРТ СОЗРЕЕТ, КОГДА»

Lives INSIDE block 2 «ПОЧЕМУ ЭТА МОНЕТА»; no separate section, so the block order
and anchor keys (inv. 15, 18) stay untouched. Drawn only when `boardSide = short`
and the bot supplied at least one of the two numbers.

Two PACE conditions — exactly the ones that currently cut a short candidate's
score in `scoreCandidate`:

```
1. eff14 <= EFF_TREND (0.60)      above -> the rise went in a straight line, score ×0.5
2. r7   <= r30·(7/30) − PACE_Z·sd_day·√7        PACE_Z = 0.25
```

Both thresholds are read from the same constants as the score (inv. 20).
Counter `N / M` in the header: `M` is how many conditions could be checked at all.
Colours: green when `done = known`, amber when partial, grey at zero. **Red is
deliberately unused** — «not ripe yet» is waiting, not danger. The block's own
caption states that these are conditions of PACE, not of PRICE: price belongs to
«ДИАПАЗОН 90 ДНЕЙ» and to the «СТОРОНА ПРОТИВ СТРУКТУРЫ» alarm and is not duplicated
here.

### 3.9 Residual to BTC — `res7`

The coin's weekly move decomposes EXACTLY, with no remainder:

```
r7 = mkt + own      mkt = β₉₀·btc.r7 (market part)     own = res7 (its own)
```

**Beta by the sign of the REALISED `btc.r7`**, not by the slider: `up_beta_90` when
`btc.r7 ≥ 0`, `down_beta_90` when `< 0`. The slider is a hypothetical future; `res7`
measures the past seven days, and a scenario has no right to influence a
measurement of the past. No discontinuity at zero: the multiplier `β·btc.r7 → 0`
there. This beta may therefore differ from `b=` in the `90d:` row, which is chosen
by the slider's sign — the divergence is normal and is named on the board.

**The measure is the sigma of the RESIDUAL, not the coin's full sigma.**

```
σ_res(hour) = Vol·√(1−R²)                    single-factor identity (§3.6)
z = own / ( Vol·√H_NOISE·√(1−R²) )           H_NOISE = 168 h
R² is the one PAIRED to the beta used: up_r2_90 / down_r2_90
R² clipped to [0, RES_R2_CAP], RES_R2_CAP = 0.90 — guard against dividing by ~0
```

Full sigma would systematically understate `|z|` (at R² = 0.42, by 24 %). No R² →
fall back to full sigma, which is conservative. No `volatility` → `z = null` and
the number is shown raw and called raw.

**Threshold `RES_Z = 1.0`** — a residual of exactly one weekly residual-sigma;
fires in ~32 % of weeks by chance. 0.5 was rejected: 62 % of weeks says nothing.

Four states (`cls`), each caption correct for ANY signs of `own` and `mkt`:
`own` (`|z| ≥ RES_Z`, green if `own ≥ 0`, red if `< 0`) · `market` · `quiet` ·
`unknown`. **Colour = significance, not trade side** — grey means «no own move»,
not «bad for a long».

Shown on the card as one line `Своё 7д: +X.X% · Zσ`, visible in all screen modes,
and on the board inside block 2 with the full audit. **Not in `scoreCandidate`** —
pure display, measured at zero predictive value (§3.10a, inv. 27). Missing inputs →
the block is not drawn and the rest of the card lives (inv. 9).

### 3.10 What the calculator's score is worth — the backtest, retired by TZ-112

`bench/backtest_bench.py` asked one question: does `scoreCandidate` sort coins better than a lottery. Three years of hourly
candles from `data.binance.vision`; production's own functions, cut out of `index.html` and `main.py` at every run (inv. 21);
the return over the list's mean, IC as the rank correlation of score and future per date, a block bootstrap for its interval,
a shuffled score for its control — and three known-answer worlds before any number was trusted. **The question is answered, and
nothing the bench could still read moves a decision (§10), so TZ-112 takes it out with its guards, its workflow and the
calibration's run.** The code, its registered rules and its known defects stand in git at `a45cef4`, every reading in
`CryptoReports/`: a new question of the score starts there, never from this page.

**Standing result — the model is an attention sorter with measured zero predictive power.** IC across both sides and 3/7/14d
lies inside [−0.006; +0.026], every CI95 crossing zero, on 145 weekly dates × ~24 coins, at a power that resolves
|IC| ≥ 0.041; shuffled control −0.033…+0.000; №1 beats the list median on 50 % / 48 % of dates. Measured again on the repaired
instrument and the wider universe, 05.09.2026, 144 dates × 26.9 coins: **[−0.026; +0.032]**. A null measured twice on two
instruments is still a null (inv. 32), and the journal's four months forward say the same (§3.13). **Weights are never tuned**
— the rule «do not touch the weights under any outcome» was registered before the run and holds.

**The archive and the bot agreed on 29 of 30 coins on 21.09.2026** — levels within 1.5 %, volatility 1.9 %, the seven-day
volatility 3.1 %, returns 1.9 pp —, the one refusal the archive's own last bar. What the archive does not say of itself: spot
months are published later than the perpetuals', no mirror serves a perpetual's tail (inv. 64), and a renamed pair's history
ends at the rename (inv. 63).

### 3.10a Experiment lab — pre-registered measurements

Rules registered BEFORE the data (inv. 23), one PRIMARY claim per experiment, everything else exploration at a doubled bar
(|IC| ≥ 0.10, CI99); a positive primary would have wired NOTHING into the product by itself. Last read 09.09.2026:

| Experiment | Primary claim | Result | Consequence |
|---|---|---|---|
| `--stops` | measured/model calibration of the invalidation layer at 7d | 30 coins: LONG 0.89 [0.69; 1.09], SHORT 0.85 [0.71; 1.00] | touch model honest; no multiplier in §7 |
| `--res7` | LONG · 7d · contrarian residual, IC ≥ +0.05 | −0.030 [−0.067; +0.004], control +0.020, 144 dates | `residual7` stays display-only |
| `--funding` | SHORT · 7d crowding-z, IC ≥ +0.05 | −0.024 [−0.055; +0.011], control −0.027, 144 dates | no crowding factor; funding stays a cost |
| `--target` | `Ω = n_tgt / n_stop` within 168 h, against the bar `1/RR_MIN = 0.50` | 12 coins, entered at the anchor as the card publishes it: LONG 0.036 [0.010; 0.074], SHORT 0.006 [0.000; 0.020]; entered at `cur`: 0.083 [0.040; 0.146] and 0.034 [0.006; 0.070]; 30 coins, 05.09.2026, at `cur`: 0.025 [0.010; 0.043] and 0.016 [0.002; 0.036] | the 90d extremum does not pay the odds its own R:R promises, and §3.12's veto stands (inv. 32) |

**The continuation channel does not open either.** With the target at `k · vol·√H_NOISE`, `Ω(k)` only falls as `k` grows: LONG
0.202 [0.118; 0.338] at k = 1.5, the nearest rung `RR_MIN` admits, then 0.095, 0.074 and 0.047 at 2.0, 2.5 and 3.0; SHORT
0.107 [0.041; 0.205] at 2.0, then 0.061 and 0.045. Every CI95 lies below 0.50 and **no `k*` exists on either side**, on both
universes: a nearer target buys first-touch odds and sells reward at the same rate. On a driftless walk the truncation at the
horizon ends only at `H = 16 · H_NOISE`, sixteen weeks (§3.12).

Descriptive, no action by registration: 35 % / 42 % of stopped setups return to
entry within 7d; the only cell where measured exceeds model is the 6σ-capped LONG
bucket (3.5 % vs 0.9 %, n = 681), consistent with the fat-tail prior in §7.

**Capital-efficiency question, answered by identity.** P&L per dollar of margin =
`L · move`, and the engine sets `L ≈ risk_budget / dist`, so ranking by capital EV
is ranking by expected R-multiple and nothing else. Measured with a handicap
favouring the hypothesis: LONG IC(score, R) −0.027, SHORT +0.014; №1 above the
list median R on 47 % of dates. **No EV ranking.**

**Regime follow-up.** Look-ahead-free buckets (trend-up > +5 % 51 dates · range
±5 % 50 · trend-down < −5 % 41; expansion split 70 / 72) — all ten cells null at
the doubled bar.

### 3.10b Resolution ceiling — what a sample of this list can and cannot see

The detection threshold is set by the width of the cross-section: **|IC| ≈ 0.06–0.07 for a single pre-registered test, ≈ 0.09
for any search.** It falls with the SQUARE ROOT of that width, so escaping it takes a universe four times wider, not two coins
wider (§3.10c). ~40 directional cells were measured here at 28 coins; all lie inside the null distribution for that number of
tests. Effect sizes in the external literature are produced on cross-sections of 84–500+ coins and locate the profit in small,
illiquid, high-cost assets — the exact complement of a 30-coin top-perp list.

**Operative rule.** A new ranking factor is admissible ONLY on an external prior
that names an effect size THIS sample could resolve, on a cross-section shaped
like ours, at a 7–14 day horizon. «It predicts in the literature» is not such a
prior.

### 3.10c Next architectural gate

**THE GATE, IN ONE LINE.** The wide research bench is built the first time a named
tier-1 hypothesis arrives carrying an external effect size **≥ 0.030 IC, measured
on a LIQUID cross-section (top-100 by volume or equivalent), at a 7–14 day
horizon.** An effect size from a small-cap universe, or a claim of predictiveness
with no number attached, does not open the gate.

If triggered: Binance USDⓈ-M perpetuals, target **n = 120** (150 buys only
0.026 → 0.023 for 25 % more fetch; below 100 the tier-1 unlock is lost). Filters,
in order: ≥ 3 years of continuous hourly candles with no listing gap > 48 h
(binding filter) · median 24h notional ≥ $30M · exclude wrapped duplicates,
pegged assets and 1000X-style pairs · **delisted perps MUST be included for the
period they traded** — the 30-coin bench was survivorship-biased by construction.
Bench-only, production untouched, no new runtime dependency.

**Transfer gate is a VETO, never a confirmation.** Any factor passing on the wide
universe is re-measured on the 30 traded coins; required: same sign, and the
30-coin point estimate inside the wide-universe CI95. That test resolves only
|IC| ≥ 0.060, so it can KILL a factor but can never bless one.

**The prize, sized honestly.** A validated IC = 0.030 factor is worth 0.57 % per
selection to the top-1 pick — about $34 per trade at $1.5k margin × 4X, ~$890/year
at 26 selections, and it would take ~2300 live trades to separate from luck. That is why the gate
is deliberately expensive; and the archive is historical, so waiting costs nothing.

### 3.11 Position protection — «ЗАЩИТА ПОЗИЦИИ»

The other thirteen blocks answer *«may I open this, and how big»*. This one answers
the question that exists only once the position does: **when can the trade stop
being able to lose money, and what does that cost.**

```
break-even  BE  = E·(1 ± c),  c = 2·FEE_TAKER + f,  f = ±|fr|·(8/h)·FUND_PAY_7D
                  h = the pair's own funding interval in hours (TZ-97)
                  sign of f = economic direction for THIS side (§3.1)
                  c clamped to [−0.9, +0.9] — pathological-rate guard only
arm price   ARM = E·(1 ± ARM_R·dist),  dist from invalidationInfo (§3.2)
                  never closer than BE — below BE a "break-even stop" locks a loss
scratch     P   = touchProb(|ln(ARM/BE)|, H_NOISE)           §3.3
                  armed → the row switches to |ln(cur/BE)|
top-up      add = notional/L_ceiling − mrg → liquidation moves to liqPrice(E, L_ceiling)
```

**Why 1R and nothing else.** R — entry to structural stop — is the only risk unit
this system measures. Any other trigger would be a newly invented constant.

**Taker on both legs.** A stop exit is a stop-market order; charging entry as
taker too errs to the safe side. Round trip = 0.10 % of notional = 0.10 %·L of
margin. **Seven days everywhere,** so the leverage engine, the funding block and
this one cannot disagree.

**No threshold on the scratch probability, deliberately.** Whether a 47 % chance
of scratching is worth removing stop risk depends on the Boss's own hit rate,
which the system has never measured. A traffic light would look like a measured
verdict without being one. The scratch number is the point of the block: moving a
stop to break-even is normally believed free, and on XRP-like inputs (Vol 0.9 %/h,
1R = 9.1 %) noise drags price back to break-even within 7 days in **47 %** of weeks.

Degenerate cases are named, not hidden: `inv.capped` → the arm inherits a drawn
stop and says so · costs ≥ 1R → the arm collapses onto break-even and the
probability row is dropped · no `volatility` → probabilities disappear,
break-even survives · no invalidation level → break-even alone · no funding rate →
fees only. **Exactly one probability on screen at any time** (`pArm` before the
arm, `pNow` after).

Pure display: no output enters leverage, score, ranking or the invalidation level
(inv. 27).

### 3.12 Direction engine — veto cascade

**Principle: direction is decided by a CASCADE OF VETOES, not by a sum of
weights.** Nothing in it predicts anything. Each layer either asserts «the
geometry of this trade is bad» or «this prior is not admitted right now»; both are
measurable without a forecast. It therefore does **not** reopen the predictive
layer closed in §3.10b: no ranking factor is added and no weight is tuned.

```
Layer 0  REGIME     one per list      trend | range | stress
Layer 1  GEOMETRY   veto, no forecast R:R · noise floor · money · entry chase
Layer 2  CHANNEL    exactly one       mean reversion  XOR  continuation
Layer 3  CATALYSTS  veto only         manual registry, cannot raise a score
Layer 4  VERDICT    default = NO      trade | wait | watch
```

**Layer 0 — `marketRegime(btcStats)`**

```
z   = btc.r7  / (btc.volatility·√H_NOISE)          BTC's weekly move in its own σ
eff = btc.r14 / (btc.volatility·√(2·H_NOISE))      clipped to ±3
stress  if  btc.volatility ≥ VOL_HARD  or  |z| ≥ REG_STRESS_Z
trend   if  |eff| ≥ EFF_TREND,  dir = sign(eff)
range   otherwise
```

`eff` is deliberately the same formula the bot uses for a coin's `eff14`, compared
against the same `EFF_TREND`: one threshold per system (inv. 20). **Known
property, measured:** under a driftless random walk `eff ~ N(0,1)`, so
`|eff| ≥ 0.6` labels ~55 % of pure-noise windows «trend». Accepted, because a
false trend label cannot produce a wrong direction — it narrows the admissible
side to one, and on a driftless market both channels are worth exactly zero.

**Stress is symmetric, and that is the whole point of the layer.** The comparison
is on `|z|`: a four-sigma week UP admits no side either — a one-sided lower branch
once printed «ТРЕНД ВВЕРХ» in green on days when geometry refused 24 of 25 covered
coins. `out.dir` stays 0 under stress: `dir` is read only on `trend`, and handing
a direction to a state that admits neither side would be a contradiction in one
object. The banner picks its wording by the SIGN of `reg.z` — «РЫНОК ПЕРЕГРЕТ»
above, «СТРЕСС РЫНКА» below, red in both. The cost is by design: on a stress day
every `action` is `none` on both sides.

No `btcStats` or no `volatility` → `mode = 'range'`, `known = false`, which is
exactly the pre-engine production behaviour (inv. 9). The regime label says WHICH
state the market is in and never HOW FAR into it the session sits; that second
quantity is measured in §3.16 and printed in §3.17, and no threshold in this
engine reads it.

**Layer 1 — `tradeGeometry(cd, E, isLong, dec, hi24, lo24)`**

Turns numbers the board already prints from advice into prohibition. Nothing is
recomputed: the target is the 90-day extremum, the risk is `dec.inv.dist`, the
money veto is read from `dec.moneyBelowMin` (inv. 20).

| Veto | Condition | What it prevents |
|---|---|---|
| target passed | `tgt ≤ E` (long) / `tgt ≥ E` (short) | trading toward a target already behind price |
| reward/risk | `reward/risk < RR_MIN` | a trade that must be right more often than wrong |
| noise floor | `reward/(vol·√H_NOISE) < TGT_SIGMA_MIN` | targets the market reaches by chop |
| money | `dec.moneyBelowMin` | a stop costing more than `MAX_MARGIN_LOSS` even at `L_MIN` |
| leverage | `!dec.ok` | «БЕЗ БЕЗОПАСНОГО ПЛЕЧА» becoming a tradable card |

**`E` is a PARAMETER and the caller decides which price it is.** Every number the function
returns — reward, `rr`, `tgtSig`, risk and the `wait` limit — is measured from the `E` it
was handed, and `dec` must be the decision taken at the SAME price: a risk leg cut at one
price against a reward measured at another is not a ratio.

**Entry discipline — `wait`, not a veto.** Anchor = the 24-hour low for a long,
the 24-hour high for a short (already in the Binance ticker — zero new requests).
Beyond `ENTRY_CHASE_SD` daily sigmas from that anchor the card enters ЖДАТЬ and
prints the price to wait for. It forbids not «buying high» but «buying AFTER the
move» — chasing, not strength.

**Layer 2 — `momentumScore`, and the ban on adding channels.** `scoreCandidate`
is the mean-reversion channel and is not modified. The continuation channel is its
mirror: trend intactness (`eff14` in the side's direction), own strength (`res7`
z), weekly vs monthly pace, quality. **The two are NEVER summed** — summing
opposite priors is exactly what produced one coin ranked both long and short on
the same data. The regime admits one; the other is not computed. Quality and
penalties are shared through `qualityScore` / `scoreFinish`, lifted out of
`scoreCandidate` without a single arithmetic change (proven on 200 000 random
inputs, 0 mismatches). `trendPenalty = false` removes exactly the two `eff14`
penalties: continuation wants the trend intact, mean reversion wants it broken.

**Layer 3 — `catalystCheck`** (registry §3.15). Events older than one day
(`−1` back edge) or further out than `CAT_WINDOW_D` are ignored; first note wins.

```
conf !== 'confirmed'  →  may ANNOTATE its own side only, never veto      (inv. 39)
conf === 'confirmed'  →  dir !== my side  →  VETO, early return          (inv. 31)
                         dir === my side  →  note
dir = 'both'          →  vetoes both sides: two-sided event risk, zero code change
```

**Layer 4 — `directionVerdict`.** Default is NO TRADE. A side is emitted only when
everything lines up: regime admits the prior → channel ranks the coin → geometry
passes → no catalyst veto → the entry is not a chase. The score is computed
ALWAYS, at any outcome: a card without a score is invisible to sorting, and the
prohibition lives in `action`, not in silence.

**One coin can never receive both ЛОНГ and ШОРТ — structurally, not empirically:**

```
stress → neither side
trend  → only the side matching reg.dir
range  → only the side with the HIGHER mean-reversion score (tie → neither)
```

The range rule is load-bearing: a coin mid-range with a wide 90-day range can
clear R:R ≥ 2 on both sides simultaneously. Geometry filters bad trades; it does
not arbitrate direction. The regime does (inv. 30).

**The list and the board carry the same guarantee (owner's decision of 11.12.2026,
TZ-95).** The three regime refusals set `closed`; `offWhyOf` folds such a row on that
side ahead of the low-score and range-edge folds, so a coin is ranked on one side at most
and on neither in stress, and the fold strip counts it under the verdict's own words. A
board turned to a side the list did not compute prints the engine's verdict for that side
(`boardVerdict`).

**Two passes, and the trade is decided on the SECOND one (TZ-33).** The first pass runs at
`cur` for one purpose — to locate the ANCHOR, the price this verdict publishes as its entry:
`geo.wait` where the chase rule fired, `cur` where it did not. Where it fired,
`leverageDecision` and `tradeGeometry` run again AT that anchor, every level the card prints
is computed there, and the veto is read off that pass ALONE — a coin refused at `cur` must
reach the anchor before it can be refused. The signature therefore takes `btcStats`: the
second `leverageDecision` needs the BTC ceiling, and a caller passing thirteen arguments
drops that ceiling silently and nothing else.

```
geo    = tradeGeometry(cd, cur, …, dec)        pass 1 — anchor only, no veto read
anchor = geo.wait !== null ? geo.wait : cur    what the card publishes as the entry
decA   = leverageDecision(cd, anchor, …)       pass 2 — only when wait fired
geoA   = tradeGeometry(cd, anchor, …, decA)    the geometry the veto is read off
```

**Termination is a property, not a hope: `geoA.wait === null` whenever `geo.wait` is not.**
`lim` is built from the 24-hour anchor and `sigmaDay(vol)`, neither of which depends on `E`,
so it is the same number in both passes and the second tests `E > lim` at `E === lim`.

**`row.dec` is not the anchored decision and must not become it (inv. 14).** The board, the
card and every leverage control keep deriving from the current-price decision; `v.decA`
reaches no surface (§3.18). The score is not re-run either: it is
fixed before the anchor exists, and a score moving with a hypothetical price would reorder
the board on a price nobody paid.

**Display contract** — inv. 33–36 carry it: number and word mean PLACE IN THE
RANKING and STRENGTH OF ATTENTION, the glyph (`stateMark`) means ENTRY STATE
(empty = trade, `~` = wait for the pullback with its price, `✕` = no trade); the
tier badge reads «Сильный / Средний / Кандидат / Фон» at thresholds 70/50/35;
`planLine` prints the system's entry alone (inv. 35, §3.18); a card
below `TIER_MIN` moves to the expandable strip rather than vanishing; degraded
rows are never hidden.

**Known structural tension, deliberately not fixed.** `tradeGeometry` does not
take the regime: the target is always the 90-day extremum, i.e. a MEAN-REVERSION
target, while in `trend` the ranking comes from the CONTINUATION channel. A coin
with strong momentum sits near its 90-day extremum, so remaining reward is small
and R:R breaks against `RR_MIN`. The veto is substantively CORRECT in the observed
cases, and «a continuation target would have produced a better outcome» is a
hypothesis without a backtest, which inv. 32 forbids acting on.
**Opening condition MET and the answer is NO — measured 05.09.2026 (run #16), and again
09.09.2026 on a different twelve-coin universe and both `--target` arms.** With one shared
risk leg the production extremum reads `Ω` 0.025 [0.010; 0.043] long and 0.016
[0.002; 0.036] short, the continuation channel 0.202 at its nearest reachable rung and
falling (§3.10a): **every CI95 on every rung is entirely below `1/RR_MIN = 0.50`, and `k*`
does not exist on either side.** The tension is REAL and its obvious repair is REFUTED, so
**`tradeGeometry` keeps the extremum target** and a TZ proposing the change argues against
a measurement rather than against a silence (inv. 32).

**The run also says the TARGET was never the binding constraint — the HORIZON is.** At 168 h
most setups resolve nowhere: `P(никуда)` is 69 % long and 60 % short, so `Ω` is computed on
the minority that resolve and is truncated far below its untruncated value. D3's ladder shows
where it stops being truncated — the gap to the closed form `Σq/Σ(1−q) ≈ 0.25` closes at
`H = 16 · H_NOISE`, sixteen weeks (§3.10a). This system trades 1–14 days. **No target
geometry repairs a horizon**, so this paragraph is re-opened by a change of holding period
and by nothing else (§8: the 7d/30d horizon switch is closed).

**One fact about the continuation target is already established, through production's own
arithmetic rather than through a market: the NEAR target is untradable.** `RR` is largest
exactly at the invalidation floor `INV_FLOOR_SD · sigmaDay = 2·vol·√24 = 9.80·vol`, and at
`k = 1.0` the reward `exp(vol·√H_NOISE) − 1` reaches a maximum `RR` of **1.611** across the
entire range in which leverage is issued at all (`0 < vol < VOL_STOP`), on both sides,
against `RR_MIN = 2.0`. So `RR_MIN` does not merely prefer the far target — it refuses the
near one outright, on every coin and in every world, which is this section's own fact that
reward/risk is monotone in target distance with no ceiling, running the other way. Any
future continuation design starts at `k ≥ 1.5`, and that is a property of the product, not
of a bench.

### 3.13 Verdict journal — «вход → вердикт доски → факт», closed by TZ-112

From 21.08.2026 to TZ-112's merge a workflow recorded each day what the board said of every coin and, 7 and 14 days later, what
the price did, by executing production's functions out of `index.html` (inv. 21). **Read on 29.12.2026: the score and the entry
carry no edge, and 62 % of the entries stood against the tested system** — the page takes its entry from that system since
(§3.18) —, and nothing the record could still gather moves a decision. `journal/write.js` runs on no schedule and stays for
`loadCatalysts()`, which four benches of the gate call.

**The records are evidence and are never edited (inv. 38):** `journal/data/YYYY-MM-DD.jsonl` — `k:"s"` a snapshot per covered
coin, `k:"x"` a skip per uncovered one; `journal/out/YYYY-MM-DD-h7.jsonl` and `…-h14.jsonl` — `k:"oh"` the BTC header, then
`k:"o"` per coin; `journal/runs.jsonl` — `k:"r"` a run, `k:"g"` a date without a record.

**Snapshot fields.** `d · ts · sym · pair · gen · age · px{src,cur,p24,qv,hi,lo,cnt}
· reg · cd (analysis_data row verbatim) · btc (coeffs.btc verbatim) · rp ·
long{…} · short{…} · cat{acting,hash} · fp{script,commit}`. Side block:
`rel · score · tier · ch · action · why · note · verdict · wait · tgt · geo · dec · inv` and, since TZ-36,
`anchor · decA · invA`. Outcome line: `p0 · p1 · hi · lo` plus, per side, the ISO hour of first touch of `tgt` / `stop` /
`wait`, `first ∈ tgt|stop|tie|null` — `tie`, both levels inside one hourly candle —, and, since TZ-36, `sstop`, the level
resolved against, beside `ssrc ∈ decA|dec`, the object it was read from.

**What a reader of the record must know.** A production return is a named projection, unrounded, and `inv` and `invA` stand
beside `dec` and `decA`, never inside them. Since TZ-33 `geo` is the geometry at the published entry while `dec` and `inv` stay
at `cur`; the fourteen days between TZ-33 and TZ-36 carry no `decA` and resolve through `ssrc:'dec'`, so an analysis pooling
outcomes splits on that field. Prices are the spot mirror's (inv. 24) and the levels the bot's, never the board's since TZ-95
and TZ-97. The five `fut:true` assets are skip lines by declaration (inv. 41), so every statement is about 25 coins. The board's
number `#N` and the day-range reading were never written: both follow from what was. Five of its 134 dates are missing, a busy
hour at GitHub. `cat.hash` is sha256 over the registry's `items`, the keys sorted and the arrays in their order.

### 3.14 Asset venue contract — the board on perpetuals, five declared

**The owner's decision of 11.12.2026: the board prints the Binance USD-M perpetual** — BTC
and all thirty coins, one `fapi/v1/ticker/24hr` snapshot every 30 s (TZ-95), and since TZ-97
their 30- and 90-day levels (consequence 5). The declaration below selects no price on the board. It moves the answer of
one reader alone, the day-range measure, calibrated on the 25 coins whose spot archive a runner could read (§3.16, inv. 24).

**Boss's architectural decision.** Five of the 30 assets — **XMR, LIT, HYPE, MORPHO and
ARB** — exist for this system on **Binance Futures only**. This is a declared property of
the asset inside this list, not an observation about what some host answered on a given
morning.

```
fut:true   XMR · LIT · HYPE · MORPHO · ARB     outside the day-range measure
default    the remaining 25                    inside it; the board prints the perpetual of all 30
```

**The two sets have different reasons and the same standing.** XMR, LIT and HYPE have no
usable spot leg. MORPHO and ARB were declared futures-only on 03.09.2026 because that is
where the Boss trades them, and whether a spot market exists for either is not a question
this system asks. That is the whole force of «declared, not observed»: a rule that reads
the host would have classified the two sets differently and would have been wrong about
both.

**Consequence 1 — price source (inv. 5, 12).** `update()` takes every row and BTC from one
snapshot, and the dead-market detector works on `count` alone, the perpetual ticker
carrying no book. **Measured 10.12.2026:** the perpetual closed a median 6.9 bp from
spot, at most 65 bp (YFI), almost always below it.

**Consequence 2 — a ghost spot pair does not revoke the declaration (inv. 41).**
`data-api.binance.vision` still answers for `XMRUSDT` and `LITUSDT` with a delisted, zero-volume row. The row exists; the
market does not, and classifying by what the host returned showed up as a permanently degraded `status`.

**Consequence 4 — every statistical statement of the day-range measure, and of the closed journal, is about the 25 undeclared
assets,** and it stays 25 whatever the list gains as `fut:true`.

**Consequence 5 — what the audit of 22.12.2026 found that was not the perpetual's, not live or
not legible, and TZ-97 repaired:**

- **The levels.** `min_price`, `max_price`, `min30`, `max30` — the anchors of every stop and
  target (§3.2, §3.12) — came from the bot, the extremes of CoinGecko's hourly snapshots.
  Over 118 journaled days 24.6 % of the structural long stops and 14.9 % of the short ones
  stood inside a range the perpetual had traded in the last 30 days. `withLevels()` lays the
  perpetual's daily extremes, joined with the ticker's 24 hours, over a copy of the bot's
  row; a pair unread keeps the bot's and the list names it (inv. 9, 40). Replayed, they pay
  no more — ΔR +0.008 [−0.020; +0.044] —: a stop must stand where the instrument traded.
- **The funding interval.** Nine coins — ONDO, RENDER, ENA, TAO, GRAM, HYPE, SKY, LIT,
  MORPHO — settle every 4 hours, so their «/8h» rate priced a week at half its cost.
  `fundPer8h()` restates the rate for `FUND_PAY_7D`, card and board print the pair's own
  interval; `scoreFinish` reads the raw rate as before, its weights being closed (§3.10b).
- **The age of the prices.** A ticker older than `TICK_STALE_MS` is said in the header, over
  the list and on the open board.
- **The stop on the card.** The plan line keeps the card's right column free.

**What stays the bot's:** betas, volatility, returns and the regime — read off the
perpetual's bars beside the levels, the same replay gives ΔR +0.004 [−0.022; +0.033], no
better than the levels alone — and rank and FDV, which Binance does not publish.

A `fut:true` row is reversed by an owner decision — for XMR or LIT, a Binance relisting
with real volume would be the occasion — and since TZ-15 that is four moves in one change,
not two: `tokens[]`, this paragraph, the §3.17 caption, and the exact-string expectation
section M pins it with. The gate stays red until all four move together, which is the safe
direction — a declaration and the sentence describing it cannot drift apart quietly
(inv. 20, 50). Both counts in that caption are code sites of this contract in everything but
syntax, and the five is also hand-written in the calibration record's header (§10).

### 3.15 Catalyst registry — `catalysts.json`

The only external input of the direction engine, served next to `index.html` and
read by the frontend over ES5 XHR. **The data lives in the file; the rule lives in
`catalystCheck` and did not move.**

**Schema v1.**

```
{ "v":1, "updated":"YYYY-MM-DD",
  "items": { "SYM": [ { d, dir, kind, t, conf, src[], added } ] } }

d      ISO date of the event       dir    long | short | both
kind   unlock | protocol | listing | macro     CLOSED set, gate-asserted
t      the string the card prints  conf   confirmed | disputed
src    array of source URLs        added  ISO date the entry was written
basis  why the date is believed    OPTIONAL; MANDATORY at conf 'disputed'
```

The file is ASCII-only and the printed string `t` is `\uXXXX`-escaped.

**The `kind` enum is CLOSED.** It was once written with an ellipsis and read as open, so a
TZ proposed a fifth value and the gate refused it — one rule living in two places and
disagreeing (inv. 20). A new member is additive, needs its own TZ, and arrives with the
entry that consumes it, never speculatively.

**`basis` is invisible to production.** `catalystsApply` copies `items` wholesale and
`catalystCheck` reads `d`, `dir`, `conf` and `t` only, so an unknown key is inert by
construction (inv. 1, inv. 9) — measured, not assumed: the identifier appears in no
production file.

**Authority — `conf`, and the quorum behind it (inv. 39).** A registry edit
bypasses the TZ → Executor → pull request → audit chain, so the compensating
control is that only `conf === 'confirmed'` may close a side, compared exactly and
case-sensitively, and **`confirmed` requires at least one PRIMARY source** — the
protocol, the exchange or the foundation, matched by host on a dot boundary
against the allow-list in `bench/catalyst_bench.js`. Two aggregators repeating each
other are **not** a quorum: authority, not repetition, is the bar. The PRIMARY list
is the registry's trust root and changes only through a TZ (contract §7 item 13).

An unverified entry annotates **only its own side**: the note prints under an
*allowed* trade and therefore reads as an argument *for* it, so a
contrary-direction event there would lie in the loudest place on the board.

**Unavailability is not emptiness (inv. 40).** Every failure path — HTTP ≠ 200,
unparseable JSON, `v ≠ 1`, missing `items`, network error, `status 0` — lands in
the same state: registry `{}`, `CAT_LOADED = false`, `CAT_ERR` set, banner on
screen with the reason. The board keeps working and says it is running without the
layer. Known inert edge: opening the board over `file://` gives `xhr.status 0`.

**The gate's board benches read the same file** through `journal/write.js`'s `loadCatalysts()` and fail where it is missing or
malformed (inv. 42).

**Registry content is analyst work under a TZ.** Current content: one `confirmed` ZEC
entry, `dir:'both'`, primary source, for the NU7 vote resolution on 14.09; one `disputed`
ENA entry, `dir:'short'`, for a derived unlock date on 05.09.

**Three classes of standing, and the third is why `basis` exists.**

| The primary publishes | Treatment |
|---|---|
| the date | `conf:'confirmed'` per inv. 39 |
| the mechanism but not the date | `conf:'disputed'`, **`basis` mandatory** |
| nothing about the event at all | the entry is deleted, never demoted |

The third row is the original rule, unchanged: a `disputed` entry annotates its own side,
so keeping one built on nothing keeps printing an argument nobody can check. The second
row is a case that rule did not name. Ethena publishes a 25 % cliff one year after TGE on
2024-03-05 and three years of linear monthly vesting thereafter, so monthly steps fall on
the 5th and 2026-09-05 is DERIVED from a primary-published rule rather than asserted
against silence. `basis` records the derivation in the file, which answers the objection
the third row raises — the argument is no longer unrecorded, and it can be argued with.

**An owner's assertion is not a source.** The date may be set by the Boss; `conf` may not.
`confirmed` is the compensating control over an externally editable file, and a flag that
can be set by assertion has stopped being one (inv. 39).

**Two scope rules, both closed permanently.**

1. **Coin-scoped events only.** A macro release, a central-bank decision, an index
   rebalance never enters this file. Market-wide risk is measured by §3.12 Layer 0, and a
   `dir:'both'` macro entry would close both sides on all 30 coins for fifteen days out of
   roughly forty-five. A `"*"` key is therefore not a missing feature, and the
   `items key "<sym>" is in tokens[]` assertion that refuses it is correct.
2. **Resolving events only.** An event qualifies when something the market prices becomes
   known or irreversible on `d` — an unlock releases supply, a vote concludes, a listing
   goes live, an agency decides. An administrative milestone on the path to one does not:
   a comment-period deadline, a filing date, a hearing being scheduled. Nothing resolves,
   and the veto would spend fifteen days of both sides on a non-event. TZ-20's ONDO row
   was closed by this rule with its date fully verified — the date was never in doubt, the
   event was.

Both rules also live in `bench/catalyst_bench.js`'s editing-rules comment, which is where
an editor meets them.

### 3.16 List exhaustion — the day-range measure

**Live, thresholded, printed; compared against one constant and forbidding
nothing.** It closes the gap that `regimeBanner` names the regime and says nothing
about how far into it the session already sits.

```
dayRangeRatio(hi, lo, cur, vol) = (hi − lo) / ( cur · sigmaDay(vol) · √(8/π) )

E[range] = σ·√(8/π) for Brownian motion — the denominator is DERIVED, not chosen
sigmaDay is the single site of the daily-σ conversion (inv. 20); this function
never recomputes vol·√24 of its own
null on any missing or non-finite input, on cur ≤ 0, vol ≤ 0, hi ≤ lo, on an
underflowed denominator and on an overflowed ratio — a missing measurement never
arrives downstream as a zero

listExhaustion(rows) -> { median, n, abnormal }
n counts only rows that produced a ratio; n < 8 → median null, abnormal false
```

**The reference value is 1, not «somewhere above 1» — and the archive confirms
the scale.** `E[range] = σ·√(8/π)` makes the ratio unbiased when σ is right, so a
diffusive day reads 1 on average. The archive measures a pooled coin-day mean of
**0.9509** against a null simulated in the same run at **1.0012** — a 5.03 % gap,
inside the 15 % the rule allowed: the denominator is correctly scaled, and a
mismatch between the bot's `volatility` and a reconstructed one would have moved
the mean and did not.

**What the archive does show is over-dispersion against the null**, on both
objects — list medians p90 1.3911 against 1.2393, p100 10.6653 against 2.6604. That is
volatility clustering (§7) thinning the middle and fattening both tails — the
property the banner exists to surface, not an artefact to calibrate away.

**The null is a floor on what a quiet market reaches, never a model of this one.**
It is a constant-σ common-factor construction with no vocabulary for a market that
alternates between very quiet and very violent regimes: the empirical distribution
is wider than it on BOTH tails, and the worst journaled date sits five times the
null's p99.9. Its whole job is to say where a quiet market stops, so that an
admissibility band can be drawn without writing one down (inv. 49). Reading a
percentile of it as the probability of a real day is a category error; the figure
printed on screen is a measurement of the day, not a likelihood.

**Nothing predictive is added.** This measures what the session already did, in
the same standing as §3.12 Layer 1: it asserts «the geometry of entering right
now is bad», which is measurable without a forecast. No ranking factor, no weight,
and §3.10b's resolution ceiling is untouched.

**Quorum `n ≥ 8` is load-bearing.** A statement about the list computed from three
coins is not a statement about the list, and the banner is the one list-wide
element on screen.

**The estimator and its calibration share a universe: the 25 undeclared assets
(inv. 41).** The five `fut:true` assets were never in the calibration, so
`listExhaustion` skips rows whose `tokens[]` entry carries `fut:true`; the venue test
short-circuits AHEAD of the `cd` test, so such a row can never reach `dayRangeRatio`
whatever fields it carries, and the quorum is applied AFTER the exclusion — a list
reaching eight only by counting `fut:true` rows has no median. **Since TZ-95 the 25
read their day range off the perpetual, the volatility staying the bot's.** Replayed on
2 645 journaled coin-days of 106 days from `data.binance.vision`'s hourly bars at each
record's minute, the coin ratio rose a median 0.9 % (p05 −1.7 %, p95 +6.4 %), the list
median 1.0 %, and both venues classed all 106 days alike — 17 abnormal on each: the
constant stands.

**The threshold and its consumer are the same random variable (inv. 47).**
`listExhaustion` compares the **median of the list**, so the constant is a
percentile of the distribution of per-date list medians, never of individual
coin-days: averaging 25 correlated coins removes idiosyncratic dispersion and moves
the upper tail. Measured on the same archive and the same 24 384 coin-days:
coin-day p90 **1.59**, list-median p90 **1.39** — the object was the error, the
data never moved.

**The adoption rule (inv. 23, 49).** The object is the per-date LIST MEDIAN produced
by production's own `listExhaustion`; the statistic is the 90th percentile; the
admissibility band is not written down but derived in the same run from a simulated
driftless null of that same statistic; once adopted, the constant is pinned to the
run that produced it (inv. 46). A hand-written band once refused a correct number —
TZ-11's `1.60 … 4.00` sat above the p99 of this run's null — and a band is never
widened to admit an observed number.

**The rule ran and returned `DAY_RANGE_ABNORMAL = 1.39`.** Run `Calibration
(archive)` #2, id 32667872706, seed 20260823, reproduced byte-for-byte on every
statistic by #3 on a second runner with a warm cache. The record is
`bench/exhaustion-calibration.txt`, fingerprinted in §0; the run that made it retired with TZ-112, its code in git at `a45cef4`.

| Quantity | Value |
|---|---|
| object | per-date list median, produced by production's own `listExhaustion` through a node hop |
| sample | 1 110 dates, 2023-08-09 … 2026-08-22, none dropped below quorum |
| universe | 24 of the 25 declared spot assets; `GRAM` has no three-year archive |
| per-date contributing count | median 22, range 19 … 24 |
| ρ, MEASURED per date | mean 0.6196, range 0.4557 … 0.8265, negative on zero dates |
| null | 248 640 simulated date medians, p90 **1.2393**, MC s.e. 0.00117 |
| empirical p90 | **1.3911** → **1.39** at two decimals |

All four registered conditions passed, none marginally, and the known-answer control
read **0.99980** against a registered 1.000 ± 0.005; the record holds the rest.

**The row is the contract, with exactly one parse site per quantity (inv. 48).**
`update()` assigns `row.cur`, `row.hi24` and `row.lo24` from the ticker once,
immediately after the `nopair` early return and before the dead-market test, for
EVERY row that has a ticker — `fut:true` included, because the venue rule lives in
`listExhaustion` and a row filtered at the producer would put that declaration in
two places (inv. 41). Every consumer then reads the row: the `sideOn` branch, the
board header, §3.17 row 2, the off-list relevance filter, the dead-market card and
the card header. Only two `parseFloat(…lastPrice)` sites survive anywhere in
`index.html` and both read `btcObj` — BTC is the regime measurer, is not a member of
`rows[]` and never reaches the measure. The gate's wiring section derives both
sides of the contract from the source — `update()` writes `cd, coin, cur, dec,
hi24, idx, lo24, sc, state, t, vd`; `listExhaustion` reads `cd, cd.volatility,
cur, hi24, lo24, t, t.fut` — and, run against a file whose rows lack the three
fields, names them as missing and exits non-zero.

**State at this revision.** The measure runs live, reads 25 on a full board, and has
one threshold and two readers. `DAY_RANGE_ABNORMAL = 1.39` is declared once in
`index.html`, compared once — inside `listExhaustion`, with `>=` — and worded once,
by `dayStateNote`; those three are the identifier's only code sites and the gate
enumerates them (inv. 20). `reg.day = listExhaustion(rows)` is written in
`update()` unconditionally and above the `sideOn` branch, because whether the day
is abnormal is a fact about the session and not about the pressed side. The board
keeps its own `listExhaustion(lastRows)` call: one pure function over one array
cannot disagree with itself, while routing the board through `lastCtx` would force
every board fixture to invent the field — the shape inv. 48 exists to catch.

**`abnormal` is a printed word and nothing else (inv. 27).** No output enters
`scoreCandidate`, `tradeGeometry`, `leverageDecision`, `directionVerdict`,
`liqPrice`, the tier badge, `byScore`, `assignRanks` or `planLine` — proven by perturbation rather than inspection: scaling
`hi24`/`lo24` until `abnormal` flips moves no compared field on either side. The one field that moves under that
perturbation, `geo.wait` on SHORT, moves identically on the pre-TZ-14 revision — the
entry-chase anchor's long-standing dependency on the 24-hour range. That two-sided
form of the test is the general one: a perturbation that moves a field on both
revisions has proven nothing about the change. TZ-15 replicated it on a harness written
fresh, 0 of **1 240** fields.
**TZ-33 widened that confound and did not weaken the proof.** `hi24`/`lo24` now feed the
anchor, so the same perturbation moves `anchor`, `decA`, `geo` and every level derived from
them rather than one field — the entry-chase dependency this paragraph already names,
reaching further. The two-sided form is what carries it, and it now has a precondition: the
comparison revision must also have the second pass, or the control proves nothing.

`[решение принято мной]` Discarded: making exhaustion a Layer 1 veto. At the
adopted line it would close roughly a tenth of all sessions on both sides on the
strength of zero measured evidence that entering on such a day ends worse, and
inv. 32 forbids acting on that. Reopened only by a measurement of outcomes conditioned on the day state, which the journal's
closed records already carry (§3.13). **The decision now carries a text dependency, and
it is mechanical rather than remembered:** since TZ-15 the caption tells the Boss
that this is «мера дня, а не запрет», so a TZ reopening the veto repairs that
sentence in the same change (inv. 50) — and cannot forget, because gate section M
pins the caption as one exact string and turns red on any rewrite.

Two decile tables are on file: the coin-day one in
`CryptoReports/TZ-11-exhaustion-threshold-report.md`, the list-median one in the record
itself.

### 3.17 «РИСК ВЫНОСА» — the day's own risk

Sixth board block (§3.7). It answers a question none of the other thirteen asks:
**not «is this trade sound» but «does the position survive TODAY»** — the horizon
is 24 hours, everywhere else it is seven days. Three rows, all read from existing
production functions; nothing is recomputed and no formula is duplicated
(inv. 20, 21).

```
1  запас до ликвидации   liq = liqPrice(E, currentLev, isLong)   PRESSED lever, inv. 14
                         b   = |ln(liq/E)|
                         dist = b / sigmaDay(vol)      touch = touchProb(vol, b, 24)
2  день уже вынесен      own  = dayRangeRatio(hi24, lo24, cur, vol)      §3.16
                         list = listExhaustion(rows) -> median, n
3  стоп против шума      read from dec.inv: capped | floored | dist/sd
```

**The 24-hour horizon is the block's reason to exist and is not a duplicate of the
7/14/30d ladder in «ЦЕНА ВРЕМЕНИ».** The ladder answers «will this position live
out the week»; a four-sigma session asks whether it lives out the afternoon. Both
come from the single `touchProb` (inv. 20), so the two horizons can never
disagree, and the ladder is not repeated here.

**Row 2 compares, and forbids nothing.** Whenever the list median reaches
`DAY_RANGE_ABNORMAL` the row gains a third line: the one sentence `dayStateNote`
builds, in amber, byte-identical to the sentence the regime banner prints above the
card list (inv. 33). Amber is the «ВНИМАНИЕ» alarm's standing — attention without
prohibition — and it is deliberately not applied to the regime line itself, which
would make one line carry two independent facts and would overwrite the stress red
exactly when it matters most. On a quiet day and on a below-quorum list both
surfaces are silent, so the sentence's presence is itself the measurement, and its
absence is not an omission. The two raw numbers above it stay interpretable without
a threshold because the unit is derived, not chosen: `E[range] = σ·√(8/π)`, so 1,0
is an ordinary day. This is the standing of §3.12 Layer 1 — an assertion about
geometry that needs no forecast — and it adds no ranking factor, so §3.10b's
resolution ceiling is untouched.

**The caption states what the day line means and denies nothing the block has
(inv. 50).** It names the threshold as the 90th percentile of the list median over
the three-year archive, a measure of the day and not a veto, and keeps the half that
is true and proven (§3.16): the number reaches no score, no leverage and no verdict.
It never prints the number — `DAY_RANGE_ABNORMAL` keeps exactly three code sites
(inv. 20), and the value is already printed one line above on the days it matters.
Gate section M scans this one block for six denial phrasings on both the quiet and
the loud render, pins the caption as one exact string, reads the constant through
the live context, and carries its own control: a copy with the old caption fires the
scan by name, the clean source is silent. Any future TZ that legitimately changes
this caption updates section M in the same change.

**Degradation is stated, never hidden** (inv. 9): no `volatility` → the sigma
distance and the 24h probability go, the block lives; `E ≤ 0` or non-finite `liq`
→ row 1 is dropped; `median === null` → the list line says how many coins had a
measure and that eight are needed; no `dec.inv` → row 3 is dropped.

Pure display in the standing of inv. 27, and the probability is a LOWER bound
(§7) — the caption says so, because a 24-hour number is the one most likely to be
read as a promise.

### 3.18 The tested system on the page (TZ-107, TZ-108)

**The calculator's entry is the trend system's and no other.** `vps/states.py`, under `crypto-states.timer` a minute
after the daily close and every hour, reads each coin of `tokens[]` through `book.state_of(…, SCALE_R)` — the state the
04:10 alert prints, the press deals its cards from and the exam replays — and puts `states.json` at the repository's
root on `main`: `v k ts asof lev_min lev_max rows unread`, a row the side, its day, the stop that holds it now and its
exit, or a flat coin's two triggers; on the day of entry also the target, `limit` (`card_of`'s void) and `vol`, the
coin's hourly move in USDT. It does nothing while `main`'s file stands on the last close whole, and completes a close
half read. No model, the user `cryptopaper`, a clone thrown away, the deploy key (contract §7 item 6). The
file stands outside `analyst/`, the one tree an analysis run writes.

**On the page `systemVerdict()` stands over `directionVerdict()`, in `update()` and `boardVerdict()` alike:** the score
still orders the list; the side, the reason and the entry are the system's. The layer lives while `asof` is the UTC day
before now; else no surface prints an entry and one line says why (inv. 40). A coin held stands on its side, a flat one
on the side whose close is nearer; the regime's line is a background fact. **«ВХОД СЕЙЧАС» prints on the day the system
enters** and passes the tests the press puts to the same card: today's bar — `perpDay[pair]`, the last row of
§3.14's answer for a coin of any age, asked again every five minutes for such a coin — and the price itself have not touched the stop, the
price has not passed `limit`, `cardLev()` gives `lev_min`; and the target is ahead and the registry vetoes nothing.
`cardLev(dist, vol, levMax)` — `lStruct` under the owner's ceiling, two from `VOL_HARD`, nought from `VOL_STOP` — is one
function for both, cut by `vps/press.py` (inv. 38). News and the large players the page cannot read, and the line sends
to the analysis first. `directionVerdict` and `verdictNote` stay as they were. `bench/render_bench.py`
builds states by the writer and cards by the press, and holds the page's entry equal to the card.

**The board of that day is the system's trade and no other (TZ-108).** `systemDecision()` answers in place of
`leverageDecision()`: the exit is the system's stop, the ceiling `cardLev()` under `L_CAP`, and an entry price past `limit`
reads «ВХОД УПУЩЕН». The target, on the card too, is the answer's: `sysTarget()` puts it as many stops from the price
entered as the system's own stands from its open, and half closes there. What judges the August trade is not drawn —
«СТОРОНА ПРОТИВ СТРУКТУРЫ», «ШОРТ СОЗРЕЕТ, КОГДА», «ВНИМАНИЕ», «ЗАЩИТА ПОЗИЦИИ», «ОТКУДА ПЛЕЧО», §3.4's margin rule. On a
held coin, or one whose entry is refused, a sentence says that the system's line leads the open position and the rest
sizes a new one. Check 21 of that bench holds the board to the card.

---

## 4. Invariants — DO NOT BREAK

Numbers are stable identifiers: production comments, benches, TZs and the contract
cite them, so an invariant is rewritten in place and never renumbered.

1. **`coeffs.json` schema is additive-only**; the bot's `err_result` is key-synchronous with its success result.
2. **New coins enter only through `TOKENS` (bot) + `tokens[]` (frontend)**; check CoinGecko id, spot pair, futures pair, quota, and the names `vps/alarm.py` knows it by (its selftest is red without them). No spot pair but a perp → `fut:true` is mandatory, and a perp the owner intends to trade as a perp gets it too — the flag is a declaration, not a report on Binance (§3.14). **The universe is frozen between owner decisions, never against them:** it stood at 28 from June 2026 to 03.09.2026 and stands at 30 now, and a coin arrives only the way MORPHO and ARB did — an owner decision that moves the contract's hard floor first, then `TOKENS`, then `tokens[]` (inv. 59). Three further couplings are not optional: the CoinGecko id is unverified until `debug.json` shows `error: null` and `matched_90d > 120` on a runner, the payload's own symbol list must gain the coin or the analytical gate refuses every price (§11), and the per-run CoinGecko call count moves with the list (§5).
3. **`history.json` ≤ 720 points**; reads must handle `truncated` via `raw_url`.
4. **`STALE_WARN 75` / `STALE_CRIT 130` min ↔ the hourly Shortcut tempo** (no cron, §1); change only as a pair. **Inside the 02:00–09:00 night pause a red threshold does not by itself mean failure:** age is compared against the last SCHEDULED run at 01:50, tolerance one missed hour; two missed hours is a failure.
5. **The board's ticker is the perpetuals' whole 24-hour list in one request** with no symbol parameter (TZ-95): no pair can fail it, a delisted perpetual is absent and its card reads «НЕТ ПАРЫ», and a failed read keeps the last snapshot until the next 30-second tick — said on every surface once it is 90 s old, for a frozen price never reads as a live one (TZ-97).
6. **`applySavedOrder`: new coins go to the END of the saved order.**
7. **The client-side password is decoration.** Secrets live only in GitHub Actions env — **with exactly six exceptions, all on the VPS (contract §7 item 6):** two Telegram bot tokens, the analysis bot's and the copy bot's, and the Binance API key with reading permission only, bound to the VPS's address, since contract v24; the repository's deploy key the VPS's clones push with, which v24 left uncounted; since v25, the analysis run's own Claude login, minted and asked after by `vps/login.py` alone since v36; and, since contract v31, the SoSoValue API key, read only by the ETF lane's unit, which runs no model. Each lives in a root-only file outside the repository, reaches only the unit that uses it as a systemd credential — the deploy key three units since contract v39, none running a model: the paper-test recorder, the state's carrier and the run's; the login two since v36, the run unit and that program's check — and is never printed, logged or committed. **A unit that runs a model session runs as its own unprivileged user, never as root, and holds its own Claude login and nothing else** — `InaccessiblePaths=` is not a boundary against root, and TZ-54 measured the root run unit reading what it hid (§10, row «The assistant's build sequence»). A key with trading rights exists nowhere (§10, row «The engine places no order on the exchange»).
8. **Every bot `requests` call carries `timeout=30`.**
9. **The frontend must survive the absence of any new coeffs field** — both bot↔frontend combinations must work.
10. **Rebranding a coin: change the display name and the Binance pair, KEEP the CoinGecko id** — ids are permanent, a new id loses 90 days of history.
11. **Three protective card states:** «НЕТ ПАРЫ» · «ТОРГИ ОСТАНОВЛЕНЫ» (`count = 0` → calculations off; the empty-book test reads fields the perpetual ticker does not carry) · amber «Расхождение источников» (price outside 0.5×min…1.5×max of the BOT's own levels: it catches a wrong CoinGecko id, so it never reads the perpetual's).
12. **The board's prices are the perpetual's, for every row and for BTC** (owner's decision of 11.12.2026): one snapshot fills `cachedMarketData` and its symbol index `cachedFutTickers`, so no row mixes two moments or two venues, and the dead-market detector works on `count` alone; the 30- and 90-day levels are the perpetual's daily extremes (TZ-97). `fut:true` selects no price on the board (§3.14).
13. **Leverage math is validated — change only with a full bench re-run.** Three ceilings (§3.2), 7-day horizon for all three, minimum, round DOWN. Margin risk is the fourth (§3.4).
14. **Everything the Boss controls must derive from `currentLev`.** A block computing from the RESULT while the pressed button says otherwise produces a screen where liquidation moves and probabilities do not.
15. **Board block order lives ONLY in the concatenation at the end of `boardHtml`;** the block code must not be reordered (variables `notional`, `qty`, `mrg`, `qtyTxt` are declared in the size block and used below).
16. **Size unit identity `qty·E = mrg·L`.** One number is entered, the other derived; switching `sizeMode` never changes position volume. The entry price for the recomputation comes from `entryState`, not from a rounded HTML attribute.
17. **Exactly one button lights per group** (side, leverage, size unit, entry point). The 0.25 % entry-highlight tolerance is tied to the 0.5 % −/+ step: change only as a pair.
18. **Board scroll is restored by SECTION ANCHOR, never by absolute `scrollTop`.** The anchor key is the `.bd-h` text, which must stay unique within the board.
19. **Min/Max blinking and the running edge borders are Boss-approved: never remove;** improvements may be proposed, never silently applied.
20. **One number per threshold, system-wide.** `EFF_TREND` and `PACE_Z` are read by both `scoreCandidate` and «ШОРТ СОЗРЕЕТ, КОГДА»; `RES_Z` and `RES_R2_CAP` only inside `residual7()`; `FUND_PAY_7D`, `FEE_TAKER`, `ARM_R` likewise; `touchProb()` is the single touch formula and `probTxt()` the single probability-to-text rounding; `lMoney()` the single `MAX_MARGIN_LOSS / dist`. A threshold hardcoded in a second place will eventually diverge, and the screen will start explaining the score with the wrong number.
21. **A bench contains no copy of production math.** Formulas are cut out of `index.html` and `main.py` at every run. A hand-pasted copy diverges silently and the bench starts verifying code that is not in production.
22. **A check that passes with no data is forbidden.** Any validator must count the objects it compared and fail on zero.
23. **Experiment rules are fixed BEFORE the data, and the implementation of the rule is proved by a known-answer control BEFORE real data.** A naive price-on-time regression called 70 % of pure random walks a trend — the rule was right, the implementation was broken; replacing it after seeing results would have been fitting.
24. **Binance production hosts are unreachable from GitHub Actions — HTTP 451.** Only `data.binance.vision` and `data-api.binance.vision` work from a runner.
25. **`| tee` in a workflow step returns `tee`'s exit code, not Python's.** Without `set -o pipefail` a failed step looks green. All bench steps run `shell: bash -euo pipefail`.
26. **The money ceiling never kills a trade.** Margin risk participates in the `min` but with an `L_MIN` floor: `loss/margin = dist·L` is size-independent, so it is a rule about the SHARE OF THE ACCOUNT. Only the first three ceilings may produce «БЕЗ БЕЗОПАСНОГО ПЛЕЧА».
27. **«ЗАЩИТА ПОЗИЦИИ» and `res7` are pure display.** No output of either enters leverage, score, ranking or the invalidation level. Making a display block influence a decision is a separate change with its own justification.
28. **A class assembled by concatenation is invisible to text search.** `renderButtons` builds exactly two: `'side-btn' + ' a-' + mode` and `'stress-btn' + ' s-' + mode`. Any future CSS cleanup must resolve such sites by enumerating THEIR OWN loop; merging the two enumerations invents `s-long`/`s-short` and hides real orphans.
29. **A verifying mode must RETURN an exit code.** A function without `return` yields `None`, `sys.exit(main() or 0)` turns it into zero, and a failed comparison looks successful while the screen honestly prints the failure. Printing is not returning.
30. **One coin — ONE side.** The guarantee comes from the regime layer, not from geometry: stress → neither, trend → only the market's direction, range → only the higher mean-reversion score. A mid-range coin passes R:R ≥ 2 on BOTH sides; removing the regime rule restores the contradiction. **The analytical engine keeps the guarantee and changes its source again** (methodology `2026-10-21-a`): its side is the book's — `vps/book.py` holds at most one position per coin by its own rule — and the market word gates nothing, because no gate on the book carries a measured value (inv. 32; §10 row «The book is cut by a model and cannot be replayed»). **The list keeps the guarantee too** (TZ-95), and since TZ-107 takes it from the system: the side held or entered, or the one whose close is nearer; the regime's where the layer is closed. A board turned to the other side states the refusal (§3.12, §3.18).
31. **A catalyst can ONLY veto.** It can never raise a score and never override a geometry veto. A catalyst placed above geometry is what produced a short on the floor of a range.
32. **Geometry does not predict and is not required to.** On a random walk `E[R] = 0` under ANY selection — a theorem, confirmed by the `--control` run (−0.001 at 2SE 0.080). Any future claim that «a veto raised accuracy» must first explain where drift or costs came from.
33. **One channel, one meaning, and no channel argues with the glyph.** NUMBER + WORD speak about PLACE IN THE RANKING and STRENGTH OF ATTENTION; the GLYPH (`stateMark`) speaks about ENTRY STATE: empty = trade, `~ $price` = wait for the pullback, `✕` = no trade. The distinction may never be carried by colour alone and may never erase the number. Both surfaces take glyph and verdict text from the SAME functions (`stateMark`, `verdictNote`) — a board silent about the card's prohibition is the same defect. Colour carries STATE, not score quality: at `action === 'none'` the badge fades to `#888` while the tier colour remains on `trade` and `wait`. Tier vocabulary is «Сильный / Средний / Кандидат / Фон», badge format «Сильный #1 — 91», thresholds `TIER_STRONG/TIER_MID/TIER_MIN` = 70/50/35. The market-cap rank carries no «#»: that symbol belongs to the score ranking alone.
34. **The number is a PLACE IN THE RANKING and every scored card has one.** Order is by score (`byScore`, a 0.05 tie window resolved by market-cap rank), a coin the system enters today before all others (TZ-107), numbering continuous 1..N over the displayed list. No other state reorders the list or takes a number away. Only rows without a score and rows folded off the side (`row.off`, by `offWhyOf`: the regime gave the coin the other side or none, a score under `TIER_MIN`, the wrong range edge) go unnumbered. `byScore`, `assignRanks`, `offWhyOf`, `tierBadge`, `stateMark`, `verdictNote` are separate functions precisely so a bench can check them.
35. **Only an allowed trade prints an entry, and every number on the line is the answer's own.** `planLine` is empty at `action === 'none'`: printing «entry / target» where a rule refused invents a recommendation. Since TZ-107 the line is the trade the tested system enters that day, whatever the coin's score: its stop and the price past which it is too late are read from `states.json` and recomputed nowhere (inv. 20, 38), its target — since TZ-108 — is the card's, measured from the price it is entered at. An invariant that names a source field rather than a source PRICE cannot tell two entries apart (TZ-33, inv. 66).
36. **A score below `TIER_MIN` leaves the main board but never disappears silently.** Such coins go into the same expandable strip as coins at the irrelevant edge of the range, with separate reason counters. Check order is fixed in `offWhyOf`: the regime's side first (inv. 30), then weak score, then position — otherwise one coin lands in two groups and the counters stop matching the strip length. Degraded rows (no pair / dead market / no metrics) are NEVER hidden: they are operational warnings, not candidates.
37. **Silence must be explained, and the explanation must be machine-readable.** A run that recorded nothing must return a NON-ZERO code; every run must leave one grep-able line with `generated_at`; the night pause must differ from a failure by rule (`freshnessState`), not by eye. A gap in the sample with no recorded reason is indistinguishable from «no events», and a sample with unexplained gaps supports no statistical statement. Hence a record writes a missing date as a gap LINE, not as an absent line. **A bench not wired into `bench.yml` never executes and is not a control.**
38. **A forward record is an instrument, and what stands in it is immutable.** (1) The verdict is produced by EXECUTING the production script — functions are cut out of `index.html` and called by name (inv. 21). **A second implementation of any rule, threshold or formula is banned in any language and any file.** (2) A file once written is never reopened — not to append an outcome, not to fix a typo; the outcome lives in a separate file joined by key, and a re-run that finds an existing file writes `dup` and exits zero. Immutability is physical, not promised, because a record that can be rewritten stops being evidence exactly when the result is unwelcome. (3) Next to the verdict lies what can explain it: the acting catalyst set and its hash, the script fingerprint and the commit.
39. **Only a CONFIRMED catalyst may veto.** The registry is a freely editable file and a veto changes the verdict, so the right to close a side is granted by exactly `conf === 'confirmed'` — exact, case-sensitive; a missing field, `'CONFIRMED'` or any typo is NOT a confirmation, and every refusal errs safe. Confirmation requires a **primary source** (protocol, exchange, foundation) matched by host on a dot boundary against the PRIMARY allow-list; aggregators repeating each other are not a quorum, and the allow-list changes only through a TZ. An unconfirmed entry may annotate, and only its OWN side. Inv. 31 is neither weakened nor strengthened by this.
40. **An empty registry and an UNAVAILABLE registry are different states and must render differently.** A loader that did not get the file for any reason must leave the registry `{}`, raise `CAT_ERR` and put a banner on screen carrying the reason, while the board keeps working (inv. 9). A record of verdicts is stricter: a day whose registry could not be read is not recorded AT ALL — a verdict without a known catalyst set is not explainable after the fact (inv. 38(3)).
41. **The declared venue is read BEFORE what a host answers.** `fut:true` is a DECLARATION (§3.14), not an observation, so a skip on such an asset is DECLARED coverage in any form it takes and never a degradation: the reverse order once cost the journal its `status` field — a mirror served a delisted row and a healthy system reported `partial` every day. A live spot pair on a `fut:true` asset contradicts the declaration and may not pass quietly, and any future consumer of `tokens[]` asks the declaration, not the host. **What it does NOT cover is a record of what a FETCH DID** (inv. 67): this invariant is about an ASSET, where a host's answer may not revoke a declaration.
42. **A bench must execute production with the SAME external input as production.** Three board benches ran the board with an empty `CATALYSTS` for eight days because the sandbox has no `XMLHttpRequest`: the loader failed silently and the benches reproduced a configuration that exists neither for the Boss nor on Pages. Therefore: the registry is read from the checkout by the SAME loader as production (inv. 21), injection happens AFTER `vm.runInContext` (otherwise the production line `var CATALYSTS = {}` overwrites it), and a missing or corrupt file fails the bench NON-ZERO — there is no fallback to an empty registry.
43. **A check count must be a count.** The number a bench prints as «checks» is used as proof of control volume and as the input to inv. 22, so it must count comparisons, not be estimated as a product of unrelated quantities. The counter is incremented at the comparison site, the gate total is the sum of those counters, and any discrepancy is explained term by term. A quantity that is merely measured and printed — scenarios, rows, lists — is not a check.
44. **A fetch may stand behind a product fact only if anyone can reproduce it; a session fetch cannot.** It is a rule about STANDING, not about reach. A runner fetch is recorded, repeatable by anyone holding the repository, and its inputs are named in a workflow file; a session fetch is none of those, because the session ends, the market moves, and the only trace is a sentence in a report. Therefore: **forbidden in a session** — fetching an external FACT that enters the product (a price, a date, a figure, an event) as the standing behind it; such a stage is specified as a workflow step and nothing else, and a TZ asking for it in-session is blocked before it starts. **A program in this repository that a VPS unit runs, and whose output that unit commits, has the same standing** (contract v24, §7 item 9): its code is named in the repository, its output is committed beside that code, and anyone holding the repository can run it again — which is more than the Shortcut's payload has ever offered, its producer being code nobody here can read. A session running the same code by hand does not acquire it. **Role 2 stands outside this ban** (contract §7 item 9), and the one read behind its levels, `vps/book.py --live`, is reproducible by construction: a state of closed daily bars that `--archive` replays through the same function, its command and every line it printed committed in the day log (§11). **Permitted in a session** — measuring the session's OWN ENVIRONMENT (egress, tool availability, host reachability), because the artifact IS the measurement, the command is recorded beside its result, and re-running the command is the reproduction; this class produces no product fact. **A CI figure is two artifacts and a validation item must say which one it wants.** Per-step CONCLUSIONS stand on the run's public page and in the jobs API; per-step CHECK COUNTS exist only in the log body, which refuses a session holding no token, 403. The Architect's holds none: it opens the run's page in its cloud browser — the web fetch shares one cap on github.com with every user — and repeats the counts itself. **A validation item MAY ask for a runner count, and must say what to report if the read is refused**; a figure the session could not read is never quietly replaced with a local run's.
45. **A differ returns zero on identical input.** Any comparison offered as no-regression evidence is first run with the SAME revision on both sides and must report zero differences, and a transformation applied to one side is applied to the other. `prot_bench.js`'s optional baseline suite strips one section from the candidate only, so it reports six failures against a byte-identical baseline — a stale expectation a self-comparison would have caught the day it was written. Identity is the known-answer control of a comparator (inv. 23); a comparator never proven on identity supports no claim about a real diff.
46. **A calibrated constant is checked against its calibration record.** A production number derived from a measurement lives in two places — the constant in the source and the committed output of the run that produced it — and a bench inside the gate compares them on every push. Inv. 23 fixes the rule before the data; this fixes the number to its run afterwards. A constant that agrees with nothing can be moved silently in either direction, and the move is invisible precisely because the number looks measured.
47. **A threshold is calibrated on the distribution of the quantity its consumer compares.** A constant thresholding a LIST MEDIAN is measured on the distribution of list medians, never on the distribution of the individual readings the median is taken over: averaging across correlated members strips idiosyncratic dispersion and moves the upper tail (driftless null at ρ = 0.75: coin-day p90 1.38, list-median p90 1.27). Inv. 46 pins a constant to its run; this pins it to the right random variable. A percentile measured on the wrong object looks fully calibrated and is wrong by exactly the amount nobody can see, and an admissibility window drawn around that object inherits the error.
48. **A bench that builds its own input proves the function, not the wiring.**
    Where a production function reads an object assembled somewhere else in
    production, at least one check must prove the assembling site supplies every
    field the reader takes: the fields read off the object are derived FROM THE
    SOURCE and compared against the fields the producer writes. `listExhaustion`
    was green in two gate steps on fixtures carrying `hi24`, `lo24` and `cur`
    while the live row object carried none of them, so the measure returned
    `n = 0` on every render and the board printed a caption claiming a coverage it
    never had. Inv. 42 makes a bench take production's EXTERNAL input; this makes
    it take production's INTERNAL shape. A green bench on invented input is
    evidence about arithmetic and never about reach.
49. **An admissibility band is derived from a null computed in the same run.**
    A band that decides whether a MEASUREMENT is plausible — «is this reading
    consistent with a quiet market, or is the pipeline broken» — is computed from a
    simulated null of the SAME statistic inside the run that produces the number,
    never written into the rule as a numeral. A hand-written band is a prior about
    the answer disguised as a control: TZ-11's `1.60 … 4.00` sat above the p95 of
    both relevant nulls and was ~15 % too high before any data existed, so a
    correct rule refused a correct number. Inv. 23 fixes the rule before the data;
    this says a rule carrying a numeral about the outcome is not yet a rule. A band
    stating what is WORTH acting on is a different object and may be written down
    (§3.10c's `IC ≥ 0.030` is one): the first is a fact about the measurement, the
    second is a decision about its value.
50. **A stated absence is a dependency of the thing it denies.** A caption, an
    on-screen sentence or a checklist clause asserting that some mechanism does
    NOT exist — «порога нет, сравнения нет», «no threshold word appears anywhere
    in the block» — is load-bearing text that turns false the moment the mechanism
    is built, and no bench comparing BEHAVIOUR catches it: such a bench measures
    the specification, while this is a claim ABOUT the specification. Therefore a TZ
    that builds a mechanism enumerates every place that currently denies it and
    either repairs them in the same TZ or records the contradiction together with
    the TZ that closes it. A denial that outlives its subject is the board
    contradicting itself in the reader's own language, two lines apart, and the
    reader has no way to tell which half is stale. TZ-14 adopted
    `DAY_RANGE_ABNORMAL`, printed «порог 1,39» in §3.17 and left the caption
    beneath it denying any threshold; the Executor was right to obey its file list
    and the specification was wrong to omit the sentence. **TZ-15 repaired it and
    supplied the general remedy:** a denial escapes the gate only while it is prose,
    so the sentence is asserted as one exact string beside a control that plants the
    old wording back and must fail. A stated absence nobody can plant and catch is
    not yet checked.

51. **A freshness check is two-sided, or it is not a freshness check.**
    `now − ts ≤ limit` is satisfied by every payload timestamped in the future, so a
    producer whose clock runs ahead delivers a stale snapshot that presents as fresh —
    the exact failure the check exists to prevent, arriving through the check itself
    and reported as a pass. An age window therefore has a floor as well as a ceiling,
    and the floor is the producer's plausible clock skew rather than zero: the phone
    that writes the payload and the machine that reads it are different clocks, and
    a hard zero would refuse healthy data every time they disagree by a second. The
    one-sided form is invisible in testing because every fixture a author writes is
    in the past.
52. **A filter is measured on the runner, never derived from the pattern.**
    Glob semantics differ between matchers on exactly the cases that matter, so a
    reading of a pattern is a hypothesis about a third party's code and never a fact
    about it. This entry exists because the Architect derived one and was wrong:
    `'**/*.md'` was declared unable to match a root-level file, an invariant was
    written on that reading, and a corrective TZ was issued — while the repository's
    own run history already showed three pushes of root-level Markdown, none of which
    started the bot. The pattern had always matched. **The evidence was older than the
    error and nobody had looked.** Therefore: any claim about a `paths` or
    `paths-ignore` entry is settled first against runner history for paths that have
    actually been pushed, and only where history is silent by evaluation against a
    changed-file list taken from `git diff --name-only` rather than typed — in **both**
    directions, with the pattern and without it, and against a control path that must
    still fire, since a filter matching everything also passes every «must not run»
    row. This is inv. 45 applied to a matcher, and inv. 23's known-answer discipline
    applied to a belief about someone else's implementation. Where two readings of a
    pattern disagree, the pattern is replaced by one that reads the same under both —
    `'**.md'` over `'**/*.md'` — because closing an ambiguity is a real gain even when
    the behaviour does not move. A `paths-ignore` list with no `paths` allow-list
    beside it still fires on every path nobody thought to name; that was `main.yml`'s
    shape until TZ-23 replaced it with an allow-list of two literal paths, and the
    literals are deliberate — a glob is a hypothesis about a third party's matcher,
    two exact strings compare equal or they do not.
53. **A control is not wired until the trigger that reaches it has been measured.**
    Inv. 37 says a bench outside the gate is not a control; this says a bench inside the
    gate is not one either while the trigger excludes the commits that would exercise it.
    `analyst/live-gate.sh` was step 13 of a green gate and sat under an ignore written for
    the analyst's DATA, so a commit changing only the gate script started nothing — the
    control existed, was wired, was green, and could not be reached by the one change it
    exists to judge. The failure is invisible by construction, because the thing that would
    have complained is the workflow that does not run. **An exclusion is written for a class
    of file, but it is applied to a path**, so whenever one is added or widened the question
    is not «is this data» but «does this path also hold a control». Proof is a real push
    carrying only that file (inv. 52), never a reading of the pattern. The converse is the
    price and is the right direction to fail in: a narrowed list must be extended whenever
    the writing set grows, and a forgotten entry costs runner minutes loudly instead of
    costing a control silently.
54. **An immutable record cannot contain the outcome of the action that stores it.**
    This binds every record the repository never reopens — the analyst's day log, a TZ
    implementation report under `CryptoReports/**`, any future artifact in that standing.
    Such a record is written, then committed, then pushed, so every sentence it
    carries about its own commit or push is a forecast of a step that has not run — and
    the first one written was wrong in the dangerous direction, declaring a push that had
    in fact succeeded to have failed. A reader of an immutable record cannot tell a
    forecast from a measurement inside it, and the record's whole value is that the
    distinction never has to be made. The remedy is not more care in wording: it is that
    the outcome belongs to the NEXT record, where it is history. This is inv. 38's
    immutability read forwards — a file that may not be corrected must not contain the
    class of statement most likely to need correcting.
    **It is enforced by the report template, not by care.** TZ-21 named this prohibition
    in its own §8 and the report violated it anyway, in the section that always carries
    that sentence — the second occurrence in two consecutive TZs. A clause an author must
    remember is not a control; a template with no such line is.

55. **A specification is checked against the text it must obey, never against memory of it.**
    Six defects across two consecutive TZs came from one mechanism: the Architect
    wrote a requirement from a correct recollection of a rule and a wrong recollection of
    its detail — an enum's members, an allow-list's host, a hard-floor clause, a count of
    entries. Each was caught downstream, which is the design working, and each cost a
    full Executor session. Therefore every TZ, before it ships, reads FROM THE REPOSITORY
    every constant, enum and allow-list it names and every hard-floor clause its stages
    touch, and quotes them into the TZ where the Executor can compare. Inv. 21 bans a
    second implementation of a rule; this bans a second recollection of one. The failure
    is invisible at authoring time by construction — a specification never runs, so
    nothing contradicts it until a session has been spent on it.
56. **A recorded state is not a current state unless it carries the date it was measured.**
    §10 is this system's own register of what is true, and a row in it is read as a fact
    about today. A row whose State rests on a MEASUREMENT — a host's answer, a machine's
    ceiling, a producer's output, a third party's behaviour — therefore carries the date
    and, where it exists, the time of that reading, inside the State cell. **A State with
    no date is a DECISION and may be read as standing; a State with a date is a READING
    and expires.** Before a dated row is repeated as current state it is re-measured, and
    the cost of re-measuring is exactly one command in every case that has arisen.
    Inv. 52 says a rule resting on a measurement falls with it; that was written about
    somebody else's matcher, and this says the same thing about this map's own rows. The
    failure it names has happened: the row recording a malformed `analyst/live.json` was
    written when it was true, was never re-measured, and was reported to the Boss as an
    active blocker while a valid payload sat one command away. **Nothing in a flat table
    distinguishes a fact from a fossil**, and the reader who is most likely to be misled
    is the author, because a row he wrote reads like a thing he knows.
57. **A verdict computed from a frozen measurement is dated, not timed, and no clock revokes it.**
    Where a process cannot take a SECOND measurement, re-deciding a question after time
    has passed uses the same evidence and can only lose: the second answer is not a
    check, it is the first answer with the confidence removed. A measurement expires; a
    verdict about a named minute does not — it is true of that minute or false of it,
    and the clock says nothing either way. **The remedy for an ageing verdict is
    disclosure, never deletion:** the moment is printed, the anchoring number is printed
    beside the claim, and the reader who can see the current number resolves it in a
    second. Where no reader can, the claim is not published at all — but that is a fact
    about who is reading, never about the clock. The analytical engine produced this
    twice in two days. `ANALYST-INSTRUCTIONS.md` revision `2026-09-01-a` moved a
    fifteen-minute ceiling off the LEVELS after it deleted seven computed setups, and
    left the same ceiling on the STATUS; on 01.09 that demoted the one live trade the run
    had correctly found, printed «сделок нет» above a table it had computed correctly,
    and asked the Boss for a fresh snapshot it did not need. **A ceiling moved to a
    smaller object is not a repair — it is the same rule costing less per occurrence**,
    and this one occurred on every thorough run, so it cost more. Inv. 56 says a recorded
    state expires; this says a recorded VERDICT does not, and confusing the two throws
    away work that was right.
58. **A rule that names an object without naming how to compute it has named nothing.**
    Such a clause is not ambiguous and does not read as ambiguous: it is correct, it is
    read correctly, and it is obeyed in good faith by a reader who must supply the missing
    computation and cannot know he supplied one. The four defects the 02.09 analysis run
    produced are one defect four times. «A settled DATE cannot expire for want of a
    re-read» named no test, so the run tested settledness by judgement and protected two
    unlock dates no primary had ever published. «The MD5 of the §6 + §6a text» named no
    span, so the run hashed the whole file, marked all eight discovery lanes stale on one
    unrelated revision and left four unopened — the exact outcome the clause beneath it
    forbids, arriving through the clause itself. «Reported in the same answer» named no
    artifact to compare against, so four closures were archived in silence. And «an
    analysis run never starts from a branch» named a checkout where it meant a tree, so a
    run that had brought its tree to `origin/main` correctly had to argue past the rule in
    its own log. **The remedy is dull by construction and that is the point:** name the
    field, name the command, name the artifact the check reads — `dclass`, `sed -n
    '/^## 6\./,/^## 7\./p'`, the diff of `items`, `git push origin HEAD:main`. Inv. 55
    bans a second recollection of a rule and inv. 52 bans a derivation of somebody else's
    behaviour; this bans a rule that requires either. **The failure is invisible to the
    author and to the reader alike** — the author knows the object he meant, and the
    reader has an object that fits, so nothing anywhere reports a disagreement until the
    two objects produce different answers on a live run.
59. **A standing decision is amended in the floor before it is amended in the code.**
    «No new coins» lived in four places — contract §7 item 3 as a HARD FLOOR, this map's
    inv. 2 and §1, and the Architect's canon — and TZ-25 amended it in its own text, which
    is the one move a hard floor exists to refuse. The Executor blocked, correctly, and the
    block cost a full session; the work then proceeded on a lift spoken in chat, so for two
    commits the repository carried a 30-coin universe against a contract and a map that
    both said 28. **The order is not ceremony, because the floor is what the NEXT TZ
    reads:** a specification arriving in that window is checked against a clause its own
    subject has already outlived, and nothing anywhere reports the disagreement — the
    fingerprint gate compares a revision string and cannot see that the sentence under it
    is retired. An owner decision that contradicts a hard floor therefore lands as a
    contract version and a map revision FIRST, and the TZ that consumes it cites those
    versions in its own gate. Inv. 55 bans writing a specification from a recollection of
    a rule; this bans writing one against a rule that is already gone. The cost of doing
    it in the wrong order is measured and it is two sessions and three disagreeing
    documents; the cost of doing it in the right order is one upload.
60. **An extraction manifest is a second description of production's call graph, and it is proved closed rather than
    maintained.** Inv. 21 makes cutting production code out of the source mandatory; the LIST of what to cut is a hand-written
    copy of a call graph its author does not own. Production splits one function into three, the list keeps naming one, and
    nothing an author looks at says so: `node --check` passes, because a bundle missing a definition is only referentially
    broken, and a driver's per-row `catch` turns the reference error into a DATA value. **A build failure and a row failure
    must not share a channel, because one of them is data and the other is not.** The remedy is a closure check at
    bundle-BUILD time, ahead of any row: references derived from the bundle's own text, compared against bundle, driver and
    one short explicit globals list, counted (inv. 22) and proved by a control that removes a name from each half and must
    raise (inv. 23). The backtest stood dead on `main` for want of it.
61. **A control's bar names an object, and the object is derived from production at run
    time, never assumed by its author.** Inv. 49 says a band about a MEASUREMENT is
    computed from a null in the same run rather than written down as a numeral; this is
    the same rule where there is no null to simulate, and it reaches the two cases inv. 49
    does not: a bar quantified over a SET the product cannot populate, and a bar naming
    the POINT at which a limit is reached. Both shipped red in one TZ, and both were right
    about the world and wrong about the product. A monotonicity claim was registered across
    five grid points when production's own `RR_MIN` refuses the first on every coin, so the
    claim was unevaluable rather than false. A convergence claim was registered at a fixed
    horizon where escape still measures 0.154 against a bar of 0.05, so a correct resolver
    was refused by three times the numeral. **The repaired form asserts SHAPE and lets the
    data locate the point:** the admissible set is probed through the very production
    function that does the refusing, and the limit is asserted as a ladder — escape decays,
    the gap shrinks, the closed form falls inside the CI at the rung where escape has
    decayed — with no numeral naming a rung. The cost of getting this wrong is not only a
    specification cycle: a red control is indistinguishable from a product defect inside an
    immutable report, and the report outlives the bar.
62. **A workflow that runs only on demand is not a control over the files it reads.** Inv. 37 says a bench outside the gate is
    not a control, and inv. 53 says a bench inside it is not one while the trigger excludes the commits that would exercise
    it; here the trigger is CORRECT and the decay arrives from upstream: the instrument cuts its arithmetic out of a
    production file at every run, any TZ can retire it, and the only thing that would complain runs when a human asks. Its
    silence is not evidence, and the interval over which it decayed is not recoverable afterwards. **The remedy is that the
    coupling is asserted where something already runs,** never that the workflow is re-triggered — and the residual is named:
    a gate step catches a stale CUT and not a stale RESULT.
63. **The archive is keyed by TICKER and production by CoinGecko id.** Inv. 10 says a rebrand keeps the id and moves the pair:
    the one event that is INVISIBLE to the product silently truncates the archive's history to the post-rename leg, and a
    shorter series raises nothing, it is a smaller sample that still answers — while a ticker another coin takes over answers
    with a stranger's price (§10, row «The archive replays a dead ticker»). **A splice is admitted by ARITHMETIC and never by a
    table of trusted pairs (inv. 49):** the joint's own return must lie inside the hourly-return extremes the two legs
    themselves exhibit, taken inside each leg and never across the joint being judged. Measured 05.09.2026: `TON → GRAM`
    ADMITTED, joint +0.0069 over 54 h against [−0.1937; +0.0972]; `MKR → SKY` REFUSED, −1.0000 against [−0.1318; +0.0803] — a
    redenomination, not a price move. **A refusal is a correct outcome and must READ as one.**
64. **A tail top-up must serve the instrument it tops up.** `data-api.binance.vision` carries a spot klines endpoint and no
    futures one (measured 05.09.2026), and perpetual series topped up from it had a day of SPOT candles welded onto their
    tails. **A wrong join fabricates a move that every downstream measure then measures**, and a spliced tail looks exactly
    like a complete one. A deficit is printed instead, and a top-up stops at the last COMPLETE hour, never at `now`.
65. **A bar derived from the constant it judges moves with it.** Inv. 61 says a control's bar names an object and derives it
    from production at run time; obeyed all the way down, a check whose EXPECTATION is read from the very constant under test
    cannot fail when the constant is wrong — it recomputes itself and passes. Measured 05.09.2026: a section read its expected
    failing set from `HARD_CLASSES`, and widening that constant left it green at 97 checks. A derived bar is therefore derived
    from a DIFFERENT authority than the thing it judges, or two constants are read against each other rather than one as the
    other's expectation, and the direction the check does not cover is named where it is.
66. **A published level and the price it was computed at are one fact, and moving that price is a schema change everywhere the
    level is recorded.** TZ-33 moved production's publication price from `cur` to the anchor, correctly; the two instruments
    that recorded what production publishes did not move with it, and no schema check, field census or leaf counter could see
    it, because an instrument records what it is pointed at. Therefore a TZ that changes WHICH price a published number is
    computed at enumerates every recorder of that number and either re-points it in the same change or records the boundary
    together with the TZ that closes it — inv. 50's rule for a stated absence, applied to a stated MEANING. Where the records
    are immutable (inv. 38) the boundary is disclosed and never repaired, and it must be readable FROM THE RECORD: a store
    without a fingerprint of the code that wrote it cannot carry a meaning change at all. Inv. 20 bans one number living in
    two places; this bans one FIELD meaning two things.
67. **A declaration answers «what should this be»; an observation answers «what happened». Storing one where the reader needs
    the other is invisible to every schema check.** A fetcher tried two venues and kept the longer series, while the label it
    wrote into the cache came from `fut:true` — the declaration it held before it fetched anything —, so the venue that had
    answered was recorded NOWHERE and a perpetual was reconciled against a spot index. **Inv. 41 is the same distinction from
    the other side:** for an ASSET in production the declaration is authoritative and a host's answer may not revoke it; for a
    RECORD OF WHAT A PROCESS DID the declaration is the one input that must not be trusted. Therefore a field recording an
    action names the variable that performed it, at the site that has it, and is never re-derived downstream from a
    declaration, a label or a filename — and where the observation is absent the reader refuses rather than defaulting.
68. **A negative control names which items must FLIP and which must NOT.**
    TZ-35's first cut placed its declaration fixture inside the directory `make_cache`
    empties, so every lane ran with nothing declared and every lane passed. The bench was
    green while asserting nothing about the only input it exists to vary — the exact failure
    a re-registration is most exposed to, because the red it replaces is the only evidence it
    was ever wired to anything. A control demanding merely «something goes red» would have
    shown three reds and looked correct. The specified control named a partition — one lane
    green, two red — the reading came back inverted, and the defect was located in one step.
    Therefore: a control that flips EVERYTHING has localised nothing, one that flips NOTHING
    has not run (inv. 45), and a control whose partition is not written into the TZ is not a
    control but a hope. This is inv. 23's known answer applied to a set rather than a value.

69. **An identity control names the WORLD in which the identity holds.** Inv. 45 says a comparator is proven on identity before
    it is trusted on a diff. This says the identity has PRECONDITIONS that are part of the control: one stating an
    unconditional identity converts the next legitimate production change into a report about itself, and says nothing about
    which of the two facts had changed. **The two repairs a red identity invites are both wrong:** deleting the fields that
    moved is an assertion removed to make a bench pass (hard floor item 2), and it silently stops checking the leg that did
    NOT move; retreating to the flag alone is weaker than what the run can prove. **The repaired form is a pair** — the
    identity re-asserted in the world where it holds, and a partition on the live path naming field by field what must differ
    and what must not, both populations non-zero (inv. 22, 68).

70. **A transport failure is NOT an absence of data.** A reply is data whatever its status: `404` on a monthly ZIP means that
    month is not published. A request that never completed is a fact about the NETWORK, and merging the two is how a loud
    failure becomes a silent one: catching the exception and counting the month absent writes a series short by exactly the
    hours the reset covered, and a short series raises nothing (inv. 63). **Three outcomes, then — answered, absent,
    exhausted** — with exhaustion failing the whole object, naming itself, never saved and never counted as «not in the
    archive». Retries are bounded, the bound is stated where a reader meets it, and the seconds spent are printed. **A leg that
    never answered is evidence about nothing** (inv. 44), so it may not win a comparison against a leg that did. **The outcome
    is decided after the LAST thing that can fail:** the first implementation set its success flag before it parsed the body,
    and a reply nobody could READ counted as one that arrived.

71. **A measurement that is not RETAINED was not taken, and a step that is not CONDITIONED
    does not run on the day it matters.** An instrument's output PATH is part of the instrument: a
    reading printed into a job log lives as long as a log page, so it goes into the artifact or the
    repository. A step placed after one that legitimately exits non-zero is SKIPPED by default, so it
    carries `if: ${{ !cancelled() }}` — which is not `continue-on-error`: the job still fails, the
    difference between taking a measurement and forgiving a failure. **ORDER is part of the instrument
    too:** a step that can legitimately fail costs every unconditioned reading BEHIND it, so it goes
    where nothing stands behind it. None of the three is caught by a bench: all live in the workflow,
    and the only instrument that reads them is a dispatch. Inv. 62 asks whether a control fires at
    all; this asks whether the run that fired it kept the answer.

72. **A write that fails leaves this run's product or nothing — never a partial file and
    never the previous run's.** A reader cannot tell a stale complete file from a fresh one,
    and the stale one is the more convincing of the two, which makes the truncating write the
    MILDER failure: `regime_gate_raw.json` left 36 735 bytes ending `, "agree": {` on every
    run for as long as the mode existed, and a partial JSON in an artifact reads as data
    (inv. 70) but at least refuses to parse. The rule is therefore one writer per artifact
    class — serialise the whole object BEFORE touching the filesystem, write a temporary file
    beside the target, rename it over, and on any failure remove both and re-raise.
    **Removing the TARGET is the load-bearing half**, and it is the half the first attempt got
    wrong: truncate-then-serialise leaves an unparseable stub, while serialise-then-write
    leaves the previous run's complete artifact under this run's name. This binds every file a
    later reader treats as the current run's output — a unit's record,
    `analyst/state.json`, and any future producer whose consumer runs minutes later and cannot
    ask when the bytes were written. **A control over it must write TWICE**, once succeeding
    and then once failing at the same path, because a first write into an empty directory
    cannot tell the two designs apart (inv. 22).

73. **An Architect-owned document never grows — a delivery is at most the size, in bytes,
    of the file it replaces.** It binds this map, both contracts and the Architect's own
    instructions, and it is read by `kit grow` on the two files before the delivery, never by
    judgement. A rule that is added removes at least its own size of what each file's first
    paragraph already sends to git: a dated incident, a reading taken once, a revision's
    account of itself, the story of a rule beyond one clause.

74. **A chat is handed off only under a marker checked on both sides:** `МЕТКА <revision> · <md5-8> · <N>`, this
    map's revision, its MD5's first eight digits and the count of §10 rows holding every unfinished task, issued
    only once each is a row of the delivered file; the new chat's text opens with it, then **`Задача:` — the next
    action, read off the build order's first step not in `main` (§10) or the audit a `DONE` awaits, never chosen** —
    then the rows. That chat checks it on a fresh clone before any work and answers first `МЕТКА ✓`, or `МЕТКА ✗`, what
    failed, and stops; a text with no `Задача:` fails, and a newer revision passes if every named row is in it.

---

## 5. Limits

- **CoinGecko: the bot runs WITHOUT a key.** `main.yml` passes only `GIST_TOKEN`, so `api_key = None` → public access, no monthly quota, IP-rate-limited on the runner, handled by `REQUEST_GAP_SEC = 1.0` and three retries.
- **The free Demo key must NOT be attached at the current schedule.** Demo gives 100 calls/min but caps at 10 000/month; consumption is 17 runs/day × 32 calls ≈ 16 300/month plus `push`-triggered runs, and it rose by ~1 000/month when the universe reached 30. A Demo key would create a cut-off around the 18th–19th that does not exist today. Attach only together with a cut to ≤ 9 runs/day. **The keyless quota is the real ceiling on universe width:** each added coin costs 17 calls a day, so the list has room and the limit is worth naming before it binds rather than after.
- Binance `fapi/v1/ticker/24hr`, the whole list: weight 40 every 30 s — 80 of the 2 400 an address may spend a minute — 307 KB of JSON for 826 rows on 10.12.2026. The levels add 31 requests of weight 1 an hour (TZ-97).
- Gist API: files > 1 MB are truncated (handled through `raw_url`).
- Detection ceiling of a sample of this list: |IC| ≈ 0.06–0.07 single test, ≈ 0.09 for a search (§3.10b).
- The day-range measure sees one day at a time and has no memory: it says how far
  the session has already gone, never where it goes next (§3.16, §3.17).
- **An implementation session reaches no market host at all** — archive, mirror, production and CoinGecko are all refused at CONNECT. Every fetch happens on a runner (inv. 44).

---

## 6. Release checklist

1. `python3 -m py_compile main.py`; `node --check` on the extracted `<script>`.
2. `debug.json`: every coin has `matched_90d > 120`, `returns_14d ≳ 300`, `error = null`.
3. Frontend: no NO DATA / NO BETA cards; Conf, ρ, МДЛ and both R² coloured; slider edges → `pred > 0`.
4. Every card and BTC price from the perpetuals' ticker, one request; a symbol absent from it reads «НЕТ ПАРЫ». Every
   30- and 90-day level from the perpetual's daily bars, a pair without them named above the list; a 4-hour coin's
   funding reads «/4h»; `fapi` silent for 90 s turns the stamp and the dot red and says so over the list and the board.
5. Board: block order per §3.7; exactly one button lit per group; `notional` unchanged when switching МОНЕТЫ/USDT; a leverage change in coin mode moves margin, not quantity; funding shows both sum and % of margin; «ЦЕНА ВРЕМЕНИ» computes from the pressed button, not from the RESULT (inv. 14). Reference case (UNI, E = $10.00, 4X): 1000 USDT → notional $4000, 400 UNI; switch to coins → 400 UNI, margin $1000, same notional; `qty = 1000` → notional $10 000, margin $2500; at 2X margin $5000, notional unchanged. Funding +0.0100 %/8h at notional $11 110 → $23.33 per 7 days.
6. Board in SHORT mode: «ШОРТ СОЗРЕЕТ, КОГДА» shows `N / M` and both thresholds; absent entirely in LONG; on a `coeffs.json` without `eff14`/`r7`/`r30` the block disappears and the rest of the card lives.
7. Two-way compatibility (inv. 9).
8. `coeffs.json`: `btc` carries non-null `r7/r14/r30`; the frontend works on an OLD `coeffs.json` without them.
9. Frames: all board blocks and the hero show the metal ring; the two alarms keep red/amber borders WITHOUT metal; corner radii intact.
10. `res7` (§3.9): the `Своё 7д` line with its sigma on the card, visible in ОБЗОР; the board block inside «ПОЧЕМУ ЭТА МОНЕТА»; `market + own` reconciles with `r7` to the displayed digit; on a coin without 90d betas the block disappears and the card lives; at `sc = null` the section stays and says the score was not computed.
11. Direction engine: no coin carries both ЛОНГ and ШОРТ or is ranked on both lists, and a board turned to the other side states the refusal; a card with `action = 'none'` prints no entry or target; the glyph and the tier badge agree (inv. 33–35).
12. Catalyst layer: with the file served, the banner is absent and a `confirmed` entry vetoes the opposite side; with the file removed, the banner appears with a reason and the board keeps working (inv. 40).
13. Hard margin ceiling (§3.4): at `capped = true` the fourth row stays informational without the «← ограничитель» marker and the caption reads «Три независимых потолка…»; at `capped = false` it joins the list, can bind the RESULT, and the caption reads «Четыре…». Under no data does it produce «БЕЗ БЕЗОПАСНОГО ПЛЕЧА» (inv. 26).
14. Position protection (§3.11): the block is twelfth; break-even is further from entry when funding is «я плачу» and nearer when «мне платят»; with price at entry the status line says so; on a coin without `volatility` only the probabilities disappear.
15. «РИСК ВЫНОСА» (§3.17): the block is sixth, between «ВЫБОР ПЛЕЧА» and «РАЗМЕР
    ПОЗИЦИИ»; row 1 moves when the leverage BUTTON moves and not when the RESULT
    does (inv. 14); the list line names a coin count that matches the spot rows on
    screen, never zero; the threshold is named inside this block and nowhere else
    on the board or the card, and inside it only through the `dayStateNote`
    sentence and only when the day is abnormal; the caption denies no mechanism
    the block has AND states the ones it does — the derived unit, the object of the
    threshold, the inv. 27 words, the 25-coin spot coverage and the count of excluded
    futures assets — equal to its
    specification character for character (inv. 50, gate section M); the `.bd-sec`
    carries no inline `style`, so the metal ring survives (§3.7).
16. Regime symmetry (§3.12): a BTC week at `z ≥ +REG_STRESS_Z` prints «РЫНОК
    ПЕРЕГРЕТ» in red and no card is tradable on either side; at `z ≤ −REG_STRESS_Z`
    the wording is «СТРЕСС РЫНКА», also red; `dir` is 0 in both.
17. Row contract (§3.16): on a full board the §3.17 list line reads 25 coins, not
    zero; removing `highPrice` from one ticker drops it to 24 and changes nothing
    else; `lastPrice` / `highPrice` / `lowPrice` are parsed at exactly one site per
    field per row, and the only survivors elsewhere read `btcObj`.
18. Day state (§3.16, §3.17): on a list whose median reaches `DAY_RANGE_ABNORMAL`
    the amber sentence appears BOTH under the regime banner and inside «РИСК
    ВЫНОСА» and is byte-identical in the two places; on a quiet day and on a
    below-quorum list it appears in neither; the regime line's own bytes and colour
    are unchanged in every regime × side combination, so the `abnormal === false`
    banner is a strict prefix of the `abnormal === true` one; and the source
    literal equals `bench/exhaustion-calibration.txt` (inv. 46).

**Any production edit → the full `bench.yml` gate, 11 steps.** An edit of what `scoreCandidate` computes, or of anything it
calls, leaves §3.10's readings what they were measured on: the instrument that would take them again is git's.

---

## 7. Deliberate simplifications

- Beta on simple returns ≈ log returns at an hourly step.
- Liquidation: one MMR = **1.25 %** for everyone, no tiers, no fees, no funding.
- Reaction buffer of 12 h — an estimate of how long a position may stand unattended (sleep, work). Not measured, chosen. It sets the structural ceiling directly: doubling `H_REACT` cuts leverage by about a quarter.
- Card range min/max is 90d; the invalidation reference is 30d with a 90d fallback.
- Funding in money uses the CURRENT rate, restated per 8 hours by the pair's interval, over `FUND_PAY_7D = 21` payments. The rate floats — this is an estimate, not an exchange commitment.
- One fee for everyone: `FEE_TAKER` = 0.05 % per leg, both legs taker, no VIP tiers, no BNB discount, no slippage. The error points to the safe side.
- BTC→alt lag is not modelled: hourly bars are coarser than the real lag. Revisit only on minute data.
- Alpha (the regression intercept) is not extrapolated — at 14d it is indistinguishable from zero.
- Unlocks are deliberately NOT automated in production: the board's registry is written by hand and vetoes only on a confirmed primary (§3.15, inv. 39). The analytical engine reads every coin's next cliff on every run since `ANALYST-INSTRUCTIONS.md` `2026-09-30-c`, and uses it only to close a long (§11).
- Liquidation probability (§3.3) assumes normality and constant volatility. Crypto tails are fatter and volatility clustering is unmodelled → **the true probability is higher than computed**; the figure is a LOWER BOUND. Measured at 7d and typical 2σ–6σ distances the same touch formula is honest and even conservative (measured/model 0.88, CI95 covers 1 on both sides); beyond the 6σ clip the far tail confirms the prior (3.5 % measured vs 0.9 % model on the long side). **Crediting the 0.88 into the calculation is REJECTED:** the CI covers 1, the understatement is explained by clustering (so the correction would break exactly in an expansion regime), and `touchProb` does not enter leverage at all — all four ceilings are distance-based.
- §3.10's readings were taken on 82.5 % of the long score and 86 % of the short: market-cap rank and Binance turnover have no
  history, and production's own missing-field path stood in for them (inv. 9). Both move slowly across the list, so what they
  add is close to a constant tilt. `vol_ratio` has no archive analogue — CoinGecko's turnover over every venue against the
  archive's own — and a threshold on it is a threshold on a quantity no archive reproduces (inv. 49).

---

## 8. Closed decisions — do not re-propose without a new argument

| Idea | Why it is closed |
|---|---|
| 5d beta / R² | SE(β) at 5d is ±17…31 % vs ±10…18 % at 14d — adds variance, not information |
| «Signal/noise» as its own number | identical to √(R²/(1−R²)) — a duplicate of the R² already displayed |
| Automating unlocks in PRODUCTION | the registry vetoes only on a confirmed primary (inv. 39), and a vesting dataset is not one; dates drift. A free source of the next cliff exists since 25.09.2026 — the coin page `ANALYST-INSTRUCTIONS.md` `2026-09-30-c` reads for the engine, subtractively (§11) — so what keeps this row closed is standing, not supply |
| TVL | applies to a quarter of the list, moves conviction over weeks — REVIEW material, not card material |
| Futures liquidity | on top Binance perps the Boss's size does not move the book; a dead market is caught by the detector |
| Token identity layer | over-engineering |
| Aurora animation | built and removed by the Boss: `mix-blend-mode: screen` on a dark theme raised grey, not colour, and two blurred 200 %×220 % layers at DPR 3 cost tens of MB of GPU texture |
| Global highlight of the «recommended» leverage button | the recommendation is per coin; a global button cannot express it |
| Liquidation heat map | no free source — vendor maps are models rebuilt from OI and price, and Binance `forceOrder` returns at most one liquidation per second per symbol. Squeezes live for hours; the Boss holds 1–14 days |
| «TP before SL» probability | without drift it equals `b/(a+b)` — identical to the risk/reward already in «ГРАНИЦЫ СДЕЛКИ». The system cannot estimate drift (§3.6), so the number would look like a measured edge without being one. **A calibrated EMPIRICAL rate is a different object and is not closed here** — the archive's own frequency of target before stop for a class of setup, printed with its sample size (§10, row «A probability per setup») |
| Spot/perp basis | `premiumIndex` already returns `markPrice` and `indexPrice`, but Binance computes mark price from the same premium index as funding: basis and funding are mechanically one quantity in two forms, and funding is already on the board |
| Tuning `scoreCandidate` weights | measured zero over 3 years and 28 coins at sufficient power. Turning weights against a null result is pure overfitting; the rule «never touch the weights» was registered before the run |
| Market regime as a scoring switch | ten of ten cells null at the doubled bar on a powerful split (51/50/41 dates, expansion 70/72). Expansion is already implemented where it is legitimate — in the risk ceilings §3.2 |
| CoinGecko as a bench source | free tier gives 365 days → 39 dates → resolves only \|IC\| ≳ 0.060. Fine for reconciliation, not for a test |
| **Open Interest — closed permanently, as signal AND as display** | (1) funding is the market-clearing PRICE of the same imbalance and is measured at zero with a tight CI, so the conditional probability that the quantity measure carries a signal the price does not is far below 10 %; (2) power: our sample resolves \|IC\| ≳ 0.06 and a plausible OI effect at 7–14d sits below that — a test without resolving power is not run; (3) the display «new money / position closing» rested entirely on future directional use. Reversed only by external evidence at an effect size our sample could resolve |
| Ranking by expected profit on capital ($1–2k) | reduces by identity to ranking by expected R-multiple; measured with a handicap favouring the hypothesis — IC −0.027 / +0.014 |
| Nonlinear factor-interaction layer | (1) the source locates the profit in small, illiquid coins — the complement of our list; (2) a 5×5 double sort needs ~20 coins per bucket and we have ~24 in total; (3) a family of 45–66 interactions needs a true \|IC\| ≈ 0.087–0.089, more than any effect ever measured here |
| Order flow / microstructure as a ranking factor | the published predictor is **world order flow** — one number per date, common to all coins, so its cross-sectional IC is identically zero. The quoted R² are contemporaneous, not predictive, and the data is a paid multi-venue aggregate |
| Cross-sectional term-futures basis | (a) perpetual basis = the premium index behind funding, measured zero; (b) the term contracts overlap our list on six coins, and a cross-section of six resolves only \|IC\| ≳ 0.18; (c) the factor decays exactly at our 7–14d horizon |
| ML rankers, GARCH, on-chain/TVL as ranking inputs | 28 coins × ~145 dates guarantee overfit; ±30 % vol forecast error sits inside one leverage step and is absorbed by rounding down; on-chain moves on a weekly scale and covers a quarter of the list |
| Literature momentum at a 7-14d horizon on a liquid cross-section | swept 02.09 against §3.10c's gate and it did not open. No published study carries a named IC on a liquid cross-section at 7–14 d: the strong horizon results (Dobrynskaya 57–70 % ann. at 1–2 wk hold) are measured on ~2 000 coins above $1 M cap — the small-cap tail §3.10b already names — and everything on a real liquidity screen reports t-stats or quintile spreads and no effect size. The practitioner spec closest to ours (30 d formation / 7 d hold, ≥ $5 M ADV) reports its own out-of-sample top quintile at −2.35 % ann. **The one study reporting IC in our units measured the same object we did and got the same answer:** ten Binance USDT perpetuals, rank-IC −0.010 … +0.024, the one nominally significant cell net-negative after costs, against our own [−0.006; +0.026]. Grobys & Shahzad 2026 additionally show crypto momentum portfolios have infinite return variance, so the t-statistics the positive half of that literature is built from are formally undefined |
| 7d/30d horizon switch | deliberate: scaling is manual (√H) and an extra control invites tuning the horizon to the desired leverage. Revisit if the holding period starts changing systematically |
| Whale and top-trader positioning as a direction signal | the positioning this system can measure was measured at zero (`--funding`, §3.10a) and open interest is closed permanently (the Open Interest row); on-chain whale flows have no free, labelled source. **The test itself is buildable:** `data.binance.vision` archives Binance's top-trader and taker ratios per perpetual — `futures/um/daily/metrics/BTCUSDT` answered 200 for 2022-06-01, 2024-01-01 and 2026-09-27 from the Architect's session on 28.09.2026 — so it opens exactly as any directional method does: an external prior naming an effect size this sample could resolve (§3.10b), then the bench, never a live signal first (`ANALYST-INSTRUCTIONS.md` §4) **Hyperliquid's public account state is the first free, labelled source of individual large positions** — `api.hyperliquid.xyz/info` answered a keyless `metaAndAssetCtxs` request from the Architect's session on 16.10.2026 — so the measurement opens as a forward record (§10, row «Hyperliquid's large accounts»), never as a live signal first |
| CoinGlass as a data vendor — the owner's assistant's proposal of 16.10.2026 | its aggregated open interest, funding and long-to-short ratios are, for the venue the owner trades, the series the press already reads from Binance's own endpoints (`ANALYST-INSTRUCTIONS.md` §4a), and what it adds beyond them is closed here on measurement: open interest as signal and as display (the Open Interest row) and the liquidation heat map, a model (the Liquidation heat map row). Its API is paid: a keyless request from the Architect's session answered 401 «API key missing.» on 16.10.2026. Reopened by a series Binance does not publish and an effect size this sample could resolve |

---

## 9. History

Removed. The migration log lived here until revision 2026-08-22-b; the record is
git history plus `CryptoReports/**`, both permanent and immutable. Nothing in this
map depends on it.

---

## 10. Open queue and gates

Each item states its trigger. Nothing here is scheduled work; an item is picked up
only when its trigger fires. Items with trigger «nothing» are recorded so that the
monthly audit stops rediscovering them.

**The State column carries a CLOSED vocabulary, and a measured state carries its date
(inv. 56).**

| State | Means | Dated |
|---|---|---|
| `open` | live work, nobody has done it | no |
| `watched` | known, deliberately not acted on | only if it rests on a reading |
| `closed by TZ-NN` / `closed by contract vNN` | done and in `main` | no — the TZ number is the date |
| `closed, deliberately` | decided not to do, permanently | no |
| `declared dead` | built or specified, will never land, retained as evidence | no |
| `withdrawn` | the claim behind it was false | no |
| `measured DD.MM.YYYY[Thh:mmZ]` | a reading of a host, machine or producer | **yes, always** |
| `not built, gated` | waits on a named external condition | no |
| `built, unmeasured` | the instrument exists and is self-tested; the measurement it was built to take has not been taken | no — but the row names what would take it |

**A `measured` row is re-measured before it is cited as current state**, and the reading
that replaces it replaces the date with it. A row carrying `measured` with no date, or a
reading whose date was never recorded, says so in the cell and is treated as unverified
until someone re-runs the command.

| Item | State | Trigger to act |
|---|---|---|
| Class-A coin channels had never been measured | **measured 15.09.2026T22:35–22:39Z by TZ-45 and 25.09.2026T11:09–11:23Z by TZ-52 — 27 of 30 coins served, on 35 rows** | a run recording one of the channels refused or landing on another host, which is the re-measurement. Methodology §6a (`ANALYST-INSTRUCTIONS.md` `2026-09-30-b`) names them with the one command form each was measured with: thirteen Discourse forums read at `/latest.json`, twelve release lists on `api.github.com`, one on `gitlab.com`, and nine site rows — RENDER's feed on `rendernetwork.medium.com`, the Ethereum Foundation's on `blog.ethereum.org`, and the seven TZ-52 read: SUI's blog feed, ADA's news feed, and the sitemaps of LINK, AAVE, SOL's news, XLM and ONDO — **35 rows for 27 coins**, ADA carrying three. One lands elsewhere, `www.stellar.org` on `stellar.org`, and the lane records the host that answered. **What was measured is a dated STREAM and not an event date:** each date field says when a record was made, and whether a channel carries class-A dates in its content was deliberately left unread. Two residuals are properties of the channels rather than defects: each read is one page, so a busy forum can outrun a weekly read and the methodology records the unread stretch instead of an absence; and the twelve GitHub lanes share one unauthenticated quota, 60 requests an hour, so a refusal there is one refusal of all |
| HYPE, LIT and SKY have no protocol channel | **measured 15.09.2026T22:35–22:39Z by TZ-45 and 25.09.2026 by TZ-52 — ONDO left the row, SKY joined it** | a named candidate channel arriving as a TZ — for HYPE the unlock primary-source measurement is the likeliest carrier, LIT is Lighter, whose docs hold no schedule (24.12.2026), and SKY's forum returns only if its host's `robots.txt` stops refusing this client. **SKY:** `forum.sky.money` lands on `forum.skyeco.com`, whose `robots.txt` gives Google's crawler `Allow: /` and every other client `Disallow: /`, so the methodology removed the row; `sky.money/sitemap.xml` is dated and held nothing in the window of the 18.09 move. HYPE: `hyperliquid-dex/node` releases answered an empty list, no forum is known, and the native asset of its own L1 has no token contract. LIT: no candidate in any protocol class. The methodology names the three unserved on every run |
| BCH's channel is closed by its host | **measured 29.12.2026** | methodology §6a's next rule edit. `gitlab.com/robots.txt` disallows `/api/v*`, so a hunt that reads BCH's row breaks methodology §6's own rule; the same releases stand at `gitlab.com/bitcoin-cash-node/bitcoin-cash-node/-/releases.atom`, 2.4 MB, on a path the file permits. The thirteen forums and RENDER's feed permit theirs |
| Class-S publishers of record answer this machine | **measured 25.09.2026 by TZ-52 — not admitted** | a lane form that reaches back a week, then an Architect edit. The Federal Register's API answered 200 with the twenty newest SEC documents, publication days 24.09 and 25.09 only — one page is a one-to-two-day window — carrying 2 «Longer Period» titles, 1 «Proceedings» and no crypto asset by name. SEC's full-text search refused the undeclared client 403 — «Your Request Originates from an Undeclared Automated Tool» — and answered a client declaring `crypto-auto` and a contact 200 JSON, 1 215 hits. **Neither is a lane at `2026-09-30-b`:** the measured register form is unfiltered and shorter than a lane's seven-day age, and SEC's declared client would carry the owner's contact into a public day log. Methodology §6a's re-sourcing already reaches the register for a regulatory proceeding whose own host refuses |
| Reporter feeds and Upbit's market list | **measured 25.09.2026 by TZ-52 and 30.12.2026** | Cointelegraph's feed is the crypto lane's since `2026-12-28-b`, ChainCatcher's and PANews's are the coin news' (row «The day's news of a coin reached no hunt»). CoinDesk, The Block and Decrypt answer too, carried none of the four causes of 30.12 and are read by nothing. Upbit's and Bithumb's own notices, refused to the Architect's machine, 403, reach the watch through its stream (TZ-106) |
| The Senate and `congress.gov` publishers refuse this machine | **measured 15.09.2026 — all five refused on the analysis run of that date; the time is in its day log and was not read here** | any egress change, and re-measure before citing this row as current (inv. 56). `dailypress.senate.gov`, `periodicalpress.senate.gov`, `democrats.senate.gov`, `lummis.senate.gov` and `congress.gov` refused in a row on a day whose one regulatory event — a cloture vote — was dated inside the run's own trading day. **Not a closed lane:** a public body publishes its own calendar, so the refusal is a fact about this client and the date does not stop existing. Methodology `2026-09-15-a` gave that case `dclass:'reported'`, admitted on two sources that are not aggregators of one another and purely subtractive, and a run never routes around the challenge. Same standing as `home.treasury.gov`'s row |
| Unlock dates have no primary lane | **discovery on DefiLlama's `emissionsIndex` since `2026-10-08-a`, read on the host at every press; primary half open** | the first protocol whose own schedule this client can read. A date the index gives is `reported`: it closes a long, prints «❔» and backs no level; a short resting on a cliff needs the protocol's own schedule, read per material cliff as a lookup, and the one contract-state reading taken — TZ-45's, on ONDO — dates nothing, because a cliff lives in a vesting contract whose address is the protocol's own. A read recorded refused, landing off its host or changed in shape re-opens the lane whole. **What the index does not see:** a lock that opens into a stream — on 24.12.2026 it named no cliff for LIT, whose team and investors, half the supply, unlock from 30.12.2026, 13.5 M tokens a month or 5.4 % of what circulates by CoinGlass, CryptoRank and DropsTab; since methodology `2026-12-25-a` the issuer's start plus its announced length dates such a lock `reported`. **This is the engine's rule, not the calculator's:** §8's closure of automating unlocks stands for production |
| Unlock materiality is a decision, not a measurement | **open — recorded 26.09.2026** | February's audit, on the archive (the build order below); nothing in the methodology moves before its reading. `ANALYST-INSTRUCTIONS.md` `2026-09-30-c` closes a long on a cliff of at least 1.0 % of released supply inside the holding window — a line drawn in the gap the seven cliffs of 25.09.2026 left between routine monthly releases (FET 0.11 %, AVAX 0.30 %, SUI 0.32 %, ENA 0.45 %) and insider cliffs (ARB 1.56 %, HYPE 2.09 %, ONDO 36.4 %). **Nobody has measured whether a cliff of either size moves a coin of this list inside a week** (inv. 32, 49). The parts of the instrument exist: DefiLlama's datasets carry dated historical cliffs with tokens per allocation (row below), and `ARCHITECT-PROOF.py fetch` gathers the list's prices. The reading is each coin's move against BTC over the seven days before and after its cliffs, by size, against a null of the same coins on dates with no cliff |
| Wide research universe (n = 120) | not built, gated — **gate probed 02.09.2026, did not open** | a named tier-1 hypothesis with external effect size ≥ 0.030 IC on a liquid cross-section at 7–14d (§3.10c). The probe was a full literature sweep of cross-sectional predictability in liquid perpetuals 2019–2026 and it returned nothing that clears all three conditions at once; §8 carries the reading and the one external IC that matched our own measurement. **A run never re-sweeps this on its own** — the gate opens on a hypothesis ARRIVING, never on another search for one, and re-probing a closed lane is the failure this repository exists to prevent |
| Regime hysteresis | not built | the Boss reports the regime label flapping between renders. Not built pre-emptively: a second trend constant on speculation violates inv. 20 |
| Catalyst registry content | live, one confirmed entry | analyst work, delivered as a TZ; entries never promoted to `confirmed` without a primary source (inv. 39) |
| The §3.17 caption's own couplings | live, deliberate | any TZ that rewrites the caption (gate section M2 fails until the bench moves with it), reopens the exhaustion veto (§3.16) or relists a `fut:true` asset on spot (§3.14) — each must move the sentence in the same change |
| `NaN% от входа` at `E ≤ 0` in «ГРАНИЦЫ СДЕЛКИ» | pre-existing, unreachable live | any TZ touching that block. `Math.abs(liqSel / E - 1)` at `E = 0` is `0/0`; entry price is never zero on a live board, so it buys a diff and no safety |
| Raw Cyrillic literal at `bench/prot_bench.js:177` | pre-existing, bench-only | any TZ editing that bench. It violates the ES5/escape rule the frontend keeps, in a file no browser loads |
| Hosted gate evidence per TZ | watched — structural, not a reading | an Executor session cannot start GitHub Actions, so its step table is a LOCAL measurement with the workflow's own step list. The hosted `Bench gate` fires on `pull_request` and on push to `claude/**` and `main` regardless, so the evidence exists; the audit reads it rather than taking the report's word |
| `CryptoTZ/TZ-03-report-delivery.md` | never executed; declared dead by TZ-04 and retained as evidence, so no report exists by design | nothing — a specification without a report is never resurrected (contract §13) |
| `analyst/live.json` growth in git history | watched | ~280 KB per LIVE SNAP, several snapshots a day — hundreds of MB a year, in the one file that is replaced in place and therefore keeps every version as a distinct blob. Act if the clone becomes unwieldy. **The answer is archival, never a smaller snapshot:** the payload's width is what made §3B's price lane possible, and trimming it to save history would spend a capability to buy disk. On 02.01.2027 a whole clone packs to 21 MB: recorded here so the monthly audit stops rediscovering it |
| `home.treasury.gov` refuses this machine | **measured 31.08.2026T20:32Z — timeout on direct fetch** | any egress change. The G20 finance-track text was read from a documentary archive carrying the same release verbatim, and `ANALYST-INSTRUCTIONS.md` §6 now names that class: an archive of a primary's own words is admissible for a DATE and a FACT while the primary is unreachable, for nothing else, and the primary is re-attempted every run. Re-measure before citing this row as current (inv. 56) |
| Producer clock drift is unmeasured | watched | the floor refuses a payload more than 120 s ahead and nothing tracks approach. `age_sec` is signed and already recorded in the day log, so drift becomes visible before it becomes a refusal |
| Beta history in `history.json` | reserved | future analysis of beta stability and horizon calibration |
| The `fut:true` count is written by hand in three places | watched | the next venue change, or any TZ opening those files: the §3.17 caption in `index.html`, the same sentence in `exhaustion_bench.js`'s expectation, and `bench/exhaustion-calibration.txt`'s header, which is frozen by §0 and correctly stale. This is inv. 58's residue: the count is prose in the places a reader reads, and prose has no producer |

| A reachability control that fails only at DNS | **partly closed by TZ-24, measured 30.08.2026T20:42Z; one layer still unproven** | any future egress TZ. TZ-24 added `192.0.2.1` (RFC 5737) beside the `.invalid` host and the exit codes differ — 6 at resolution, 28 at connection — so the instrument is now known to distinguish the two layers. **The residual is mine and is the reading that matters most:** TEST-NET-1 is blackholed, so control 3 times out (28) rather than being refused (7), and a REFUSED connect is the old cloud sandbox's exact signature. A third control returning exit 7 — a loopback port that actively rejects is enough, since the claim is about the instrument and not about egress — belongs beside the other two |
| The positioning classes are unmeasured | **measured 02.01.2027 on the list's own signals; the raw ratios 20.10.2026** | the press's TZ, for the refusal alone. Each class of methodology §16 at the open of the signal's day, by its own definition at four-hour steps on the archive's `metrics` files, 633 signals since 12.2021: the crowd on the side −0.09 R over 127, [−0.35; +0.16], against +0.47 over the others — the warning and the half size stand; the crowd against it +0.74 R over 85 [+0.13; +1.57], a lead and no rule; large players against it +0.26 R over 19, with it +0.51 over 52, neither +0.34 over 562 — nothing, so what they refuse becomes a warning. **No class gains a role from this** (the owner's decision of 04.12.2026; inv. 32, 49): a grade or a size step asks all four clauses of `try`. **The reading of 20.10.2026**, weekly rank IC of the raw ratios, 2023-01 → 2026-10: open-interest change, the global account ratio and taker flow carry none in both windows; the top traders' ratio as a level −0.079 in sample and −0.050 out, contrarian and too weak to trade. They print in the answer's `# ПОЗИЦИИ` as context that moves nothing, his request of 16.10.2026 |
| Hyperliquid's large accounts — copied by their twelve-month record; the owner's assistant's proposal of 16.10.2026 | **runs to 16.01.2027 12:51 UTC — TZ-64 to TZ-78, TZ-90 and TZ-111 in effect** | `analyst/paper/verdict.json`, written once after the window's end, when January's funding is out, and read by the Architect against TZ-64's §12 and TZ-65's 12.3.6, with and without the accounts that `restore.json` and `restore-twap.json` name as replayed in part. **The rule, pre-registered on Hyperliquid's keyless API:** of the accounts with all-time volume of at least 200 M USD, the copyable ones whose last 52 weeks hold at least 10 of 13 four-week blocks positive and a drawdown of at most 25 %, ranked by weekly Sharpe; each copied trade booked on Binance USD-M prices with funding and a taker cost of 0.05 % of notional, sized to 0.5 % of 10 000 USDT at its 2σ stop, at delays of 5 s, 5 min, 30 min and 2 h, and read against random eligible accounts copied the same way (inv. 23, 49). **The owner's rule of 06.11.2026** — «if you change anything, you must be absolutely certain that it will improve our copy-trading strategy» —: a change moves no rule, no constant and no number the test has booked. **The record's hole, mended by TZ-111:** Hyperliquid answers an order executed in parts (TWAP) apart from every other fill; on 02.01.2027 the 17 accounts of 32 whose replay left no step of their position unexplained got 57 lost trades back, whale 2's 17 of 40 among them, and the other 15 keep what was written. **On 31.12.2026, day 78 of 92, before those are booked:** −1.9 % at 30 minutes and −1.4 % at two hours, 66 % and 68 % of random pairs at or above. **A pass opens nothing by itself:** 36.6 % of random pairs pass the same rule on this record, so the review asks besides, of each whale, t of 2 or more over other days on his trades since he is followed (`ARCHITECT-PROOF.py whales` prints it). **The bot** (the owner's decisions of 02.12.2026, 01.01 and 02.01.2027; `vps/whales.py`): every action of the four whales in front on a coin Binance USD-M lists reaches him within seconds, one message an action, a TWAP order's with its plan; each of the ten has a button and a panel on his whole account, and the first and the last day of a downturn is told once. Nothing in it is a signal |
| Which whales to follow | **measured 01.01 and 02.01.2027 — ten places from TZ-112's merge, the first four live; a forward test of twenty is frozen** | `ARCHITECT-PROOF.py places` and `whales` at each monthly audit, `whales` each Sunday too, by his scheduled task: a new WORTH name takes the place its t gives it; the group's verdict, at 300 trades and not before 01.04.2027. **His word of 02.01.2027:** ten watched at most, ranked, the four best kept in front; a whale that sinks is marked, not dropped, for he may come back within two months; one that goes on sinking may go. **How it stands:** `analyst/owner.json` `places` names up to ten in their order; the four in front tell every action, the others have a button and a panel; 25 % under his 52-week peak — the copy test's own bar for a fall — turns a whale's button red, with 🔻, until he stands within 20 % of it. **The order is t over every trade the API serves,** copied 30 minutes late, less the same side of the same coin begun on other days: the one order of accounts that held from a year into the next. On 31.12.2026: in front `0xc9ac…` +3.4, `0x3e68…` +1.7 and +4.7 in the year alone, `0x8fc7…` +0.1, `0xa5fd…` −1.0; behind them `0x6434…` +3.4, `0x2fcb…` +3.4, `0x2455…` +3.2, `0x2bdf…` +2.4, `0x6e4d…` +2.3, `0x69b0…` +2.3, the frozen twenty's best. **Until February's audit the four are the owner's four of 01.01.2027, ordered among themselves;** then, the copy test having read its two picks, they are the four highest t of the ten, none in a downturn, none without a trade for four weeks. **The copy test's whale 1, now the fourth:** 44 % under his peak of 30.09.2026 and sinking since 11.11; March's audit reviews him, and if he still sinks, his removal is put to the owner. **Do the fallen come back?** Of 786 accounts of 10 M USD of volume and more, the dead included, up 50 % or more in the year to their peak: of 107 falls past 40 %, 21 % stood within a fifth of the peak eight weeks on and 60 % lower still; of 168 past 25 %, 42 % and 63 %. **Measured, the protocols fixed beforehand, the hedge after:** an account's result foretells nothing — thirteen traits, two unseen quarters, no correlation past 0.10. Its trades foretell in part, by R of a trade copied 30 minutes late to his own exit, costs paid, less the same side of the same coin over the same hours begun on other days near it. 130 accounts ranked by their trades before 2026 kept the order in 2026 (+0.32, chance 0.09; the best fifth +0.14 R, the worst −0.02). It is the timing of the whole market: the best ten, re-ranked monthly, +0.20 R, with BTC hedged +0.03. **What a copy earns is not known:** the best third named on 01.01.2026 made +0.10 R a trade after costs that year, the others +0.13 and +0.14, and those that died since are hardly in the sample; the few read lost. So the proof is forward alone: `GROUP`, twenty accounts frozen on 01.01.2027 by t over every trade the API serves, passes if their trades from that day stand above zero at the 90 % interval's lower end both over other days and to their exit after costs; then a TZ copies them on paper. **It is copy trading's gate (CANON, the trust line).** **WORTH** is t ≥ 1.65 in the year and in the life before it, 30 trades on 15 days and the exit above zero in each, t ≥ 3 over both, held 4 h and more; **YEAR**, a candidate, t ≥ 3 in the year alone. Of 207 accounts one is WORTH, no more than chance gives: `0xc9ac…`, 228 trades, +0.33 R; `0x3e68…` is the year's strongest — 68 trades, +0.61 R, t 4.8 — and showed nothing before it. **Refused on the same data:** fading the worst, a larger size, three traders on one side in a day, entries alone (+0.17 % a day, under the cost) |
| The way beyond a BTC line has no floor | **open — found 26.12.2026** | the press's TZ. On 26, 27 and 29.12 the way beyond a line ended 0.3 % on, a zone's near edge, which three sheriffs called noise; and «Рост» and «Падение» read as forecasts where they are levels — replayed on six and a half years, they foretell nothing (row «What stands between a signal and the owner»), so a lone level the map drops (§4a) is left as it is |
| The engine places no order on the exchange | **not built, gated — four of the exam's five checks PASS on 02.01.2027 (`ARCHITECT-PROOF.py rule`, archive to 31.12)** | the fifth. **The exam, printed whole by that command:** (1) the record the rule never saw, the interval's lower end above zero — +0.040 R, 475 trades (row «The rule in force on history it never saw»); (2) the same rule outside crypto, the 99 % interval's lower end above zero — +0.165 R each [+0.084; +0.250], 18 434 trades on 182 futures markets, 1970 to 03.2024, the protocol fixed before the reading (`ARCHITECT-PROOF.py markets`); (3) the server's book is the tested plan — 559 of 559 states of the presses since TZ-101, and both closed trades, equal the archive's; (4) the held book above the 5th percentile of every earlier window of its length — +13.52 R at the close of 31.12, above 87 % of 319, the bar −8.9 R: an alarm and no proof, for the same trades with no edge trip it 28 % of the time over 90 days and 41 % over a year; (5) three complete answers in a row, each audited with no false figure or fact in it, every list card the rule's own signal — **1 of 3**, counted in this row, each the day's ordinary press: none is run for the count, and until the third nothing goes in that changes an answer but the repair of a false one. `2026-12-30-2` failed on one sentence — MAGMA «катализатора нет», listed on Upbit 37 hours before the freeze —, which TZ-107 repaired. **`2026-12-31` passed:** every figure the archive's, every event its source's, no card offered, and the one signal the press refused, STRK's long, named in «Не входить». What proves a card's figures is `replay` — on the archive to 31.12, 336 minutes, 57 770 figures, none wrong (inv. 22). **GO is the Architect's first line the day the fifth passes, and is withdrawn the day any check fails; it covers the list's cards alone** — an outside-list card has no proven edge (row «Outside-list entries have no archive») — and the money that follows it is the owner's decision, the next step of `analyst/owner.json` — `СРЕДНЯЯ` to 1 %, `СИЛЬНАЯ` above it — included. **What it does not promise:** the edge has thinned — the 30 largest +0.52 R a trade to 2022 and +0.25 R since, outside crypto +0.03 R in the 2010s and +0.05 R in the 2020s, neither apart from zero — and 21 % of the thirty's 365-day windows ended in loss. Until GO no key with trading rights exists anywhere in this system and every order is the owner's. **The owner's decisions of 18.11.2026 stand apart from it:** the answer sizes every card by his margin ladder (`analyst/owner.json` `card`, methodology §4) — 1 000 to 10 000 USDT by rank, the leverage the rank's risk allows and never one at which the stop fills after liquidation — while `risk_pct_medium` and the two ceilings keep sizing the scorecard, so its record does not restart; the ladder's tiers move only on STRONG's own record (row «STRONG has no forward record») |
| What stands between a signal and the owner | **measured 02.01.2027, on his question of that day — the alert's half mended by TZ-112, the answer's waits for the press's TZ** | each month: `ARCHITECT-PROOF.py limits`, and this row rewritten — no limit hides a signal, one without a proof warns beside it (CANON, the golden rule). In R after costs and funding to the rule's own exit, the list's 826 signals since 2020 earned +0.44 each [+0.11; +0.81]. **Kept back without a proof:** over six a side and ten in all, 431 signals, +0.39 R [−0.07; +0.90]; the book with no ceiling has the same Sharpe by the day, 1.00 against 1.04. The alert cut them to a name: from 16.11.2026 to 01.01.2027 two signals, eleven targets, eight exits and eleven closes on 22 mornings, seventeen of them silent; the forward book leaves out 27 of 35 since 21.10, +31.5 R of +45.0. Bitcoin's own signals, which the answer never cards: 36, +0.83 R [−0.12; +2.30]. Large players against the side with the crowd on it: 5 of 633 since 12.2021, +0.47 R. A price past half the way to its stop twelve hours on: 19, +0.75 R [−1.07; +3.17]. **Proven, and they stay:** the crowd on the side, half size — 127 signals, −0.09 R against +0.47 of the rest, the difference [−1.10; −0.10]; an entry into a trade that runs (closed row «A held coin's late entry is the methodology's arithmetic»). **His own, never under 3x:** 71 signals, +0.25 R [−0.33; +1.10], −0.01 since 2023; each is named with its reason. **Unread:** the unlock cliff that closes a long, February's. **Asked for and refused, terms fixed before each reading:** a message when BTC closes four hours beyond the answer's «Рост» or «Падение» line — 1 679 since 07.2020, 21 to 22 a month, BTC gone on that way a day later in 45 % and 49 % of them, −0.1 and 0.0 % on average; a second entry where a running trend makes a fresh twenty-day extreme — 227 to 2023, −0.05 R, its shorts −0.32 R [−0.59; −0.09], the book with them Sharpe 0.76 against 0.86. An entry at noon of the signal's day instead of its open earned +0.48 R against +0.50 over 803: a signal lives its whole day |
| A probability per setup — the owner's request of 01.10.2026 | **open — recorded 01.10.2026** | the scorecard (row «The assistant's build sequence»); the book is in code since methodology `2026-10-21-a` and carries the plan's target since TZ-80, so the empirical object below is read as the book's own archive record per class — win share and mean R after costs beside its sample size — the reading methodology §8 grades on. The owner asked for an estimated probability beside each outside-list trade. **No number exists yet that deserves the word:** on a driftless walk the chance of the target before the stop is `stop / (stop + target)` — 33 % on every row whose target sits `RR_MIN` = 2 stops away — a constant of the construction the answer may not print (methodology §2) and the object §8 closed as «TP before SL»; a percentage chosen by a model is a prior wearing a measurement's clothes (inv. 49). **The object that does deserve it is EMPIRICAL:** the engine's book cut into code, so the archive bench and the engine build one book from one function (inv. 21, 38); every setup those rules would have published on the perpetuals' three-year hourly archive labelled by the barrier it touched first — target, stop or the 168 h clock — and the rate read per class the answer already prints: side, lane, grade, `⚠`, label — and the same labels measure what the methodology refuses to assume: whether a dated event in the side's direction earns `СИЛЬНАЯ` (methodology §8). A secondary classifier on the same labels — meta-labelling, pre-registered and validated on walk-forward folds it never trained on — may lower a size or strike a setup and never raise either. **The row closes when the printed number is the archive's rate for the setup's class, beside its sample size, and the scorecard reproduces it on the live book.** The honest range was told to the owner: with the target two stops away an edge moves the chance from 33 % to perhaps 40 %, 72 % at ten to one does not exist, and expectancy — the chance times the payoff — is what his capital earns |
| The verdict record is unscored | **open — recorded 08.10.2026, scored to 17.12.2026** | the Architect's audits. Every run logs one `VERDICT` scoring line per verdict (methodology §12), and the audit scores them — the sign and the range against the instrument's move from the close before the event's UTC day to the close after it, or BTC's forty-eight hours from the freeze. **Nothing is ADDED to the book on a verdict until its record does:** an additive role is an Architect decision taken on the scored record against the null of a coin flip computed in the same reading (inv. 49), and a record that does not beat its flip is re-derived. **A subtractive role is the standing every unscored input has here** (inv. 31, row «The positioning classes are unmeasured»): its effect takes `СИЛЬНАЯ` away and halves a size through the label. **Read again 25.12.2026, the ten answers of 24.10 to 10.12:** BTC's forty-eight hours stayed inside the printed range seven times of ten — beyond it 19.11 −6.4 %, 03.12 −22.6 %, 04.12 −14.0 %; of thirty events with a range twelve stayed inside; of two signed, FET's delisting held and ARB's unlock did not. **The words decide nothing, and the ranges are right:** over 9 808 windows since 2020 BTC went beyond «обычный ход» in 49 % and beyond «каждый 4-й раз» in 26 %, 23 to 28 % in every year; its corridor held the price forty-eight hours on in 76 % and was never left in 50 %. **Since methodology `2026-10-24-c`** a direction is called only on a fact about how the event lands against what the market prices, and otherwise the word is `НЕЙТРАЛЬНЫЙ` |
| The assistant's build sequence | **in effect — on Opus 5.6 and Sonnet 5.6, first answered 24.12.2026T22:37Z: the two ids alone in `models`, every hunt step done** | the next release of either family. **The roles and their models, pinned in `vps/run.py` and moved only by a TZ, because an alias would move with a release:** the trader, who alone decides, and the sheriff on `claude-opus-5-6` — the trader at `high`, one press at `xhigh` having taken 86 % of the owner's five-hour window (26.11.2026), the sheriff at `xhigh`; the two hunters, their search sub-calls and the page reader on `claude-sonnet-5-6` at `high`; the press, the book, the scorecard, the radar and the watchers run no model. **The ids move with the CLI that knows them** (`vps/install.sh`, SHA-256 pinned) — 2.1.308 runs the new ids as unknown models, a fifth of the context; 2.1.355 drops a subagent whose call names no effort to `medium`, which `SUBAGENT_EFFORT` holds at `high`. Fable 5.2 is not used: on a Pro plan it runs on paid credits alone. **The owner's architecture of 01.10.2026:** one decision-maker, roles in code around it, Telegram as the interface, execution manual; **a run starts only when he presses the button** (`2026-10-03-a`) — no timer and no watcher starts one, no confirmation slows a press — and his «СТОП» ends it (TZ-60): `crypto-stop.service`, a root oneshot with no credential and no model, consumes every stop and run request, stops `crypto-run.service` and writes one notice. **The run is its own unprivileged user's** since TZ-54 read, as root, the credentials its unit hid (inv. 7). **The host is 1 vCPU and 1 GB and stays so — the owner's decision of 22.12.2026:** a run is admitted when the host frees its resident ceiling plus 64 MiB and the free swap holds the rest, or, from TZ-98, when the free swap holds both — the ceiling set at each start from what the host frees less 64 MiB, in 16 MiB steps, never below 160 MiB nor above `budget_bytes` of `vps/memory-record.txt`, the largest of 1.5 times each recorded footprint. A run is bounded by its unit's `RuntimeMaxSec` and removes its own scratch; a daily timer keeps the newest session records by age and count. The decisions `2026-10-01-e` to `2026-10-05-a` and their readings are git's at `2026-12-11-c` |
| The run's Claude login dies between presses | **open — TZ-99 in `main` since 24.12.2026T19:03Z (`c036c10`)** | the next refusal, read off `why` and `login` of its `analyst/press/<stem>-usage.json`; `login.json` dates each birth, taking and refusal. **The renewal of 25.12T19:59Z read `revoked` under nine hours old and cost the first press of 26.12; no press has been lost to a login since.** **Eleven logins since 02.10, five refused, none near the year each is minted for;** the births of 29, 30 and 31.12 follow no refusal the records show, and the owner has more than one account. What ends one early, by Claude's own help (support article 10310342), is «Log out of all devices» or logging its own entry out in the account's settings, never a log-out of one device; which act ended these the repository cannot read, and no token stands in its history for a leak scanner to have ended. **TZ-99:** the notice names the cause — 401 the login, 403 the plan, 429 the limit, 5xx the servers — and `press.digest()` prints the press's own numbers after it, no order among them; `vps/login.py` renews the login from the owner's chat, on «ВХОД» or a refused run: the CLI as the run's user, the old login standing until the API takes the new. Its check asks the API at 08:40 and 16:40 Tbilisi for a model that does not exist — a dead login answers 401, a live one 404, no token spent — and tells him once. Known and not taken: a saved `/login`, which lapses within a month; the run in Anthropic's cloud, which reaches no exchange (§11) and none of the host's records |
| What a session leaves in its home reaches the next one | **open, its first parts in effect with TZ-109 and TZ-112 — measured 31.12.2026 on the pinned CLI against a stand-in for the API** | a TZ after the exam's third answer, before GO: a home and a clone born with each run, read first on one press for its cost and its models, because the CLI keeps its own switches in that home. A page that once moves a session's shell can write what the next analysis starts from. Planted in the home, a hook, a `CLAUDE.md` and a server each worked; with `--setting-sources project` none does, and every request from a clean home is byte for byte the same. Still open: the shell's and git's own files there, Python's user directory, the clone's `.git` with its origin — none planted on the server, by TZ-109's reading of its names — and the Claude login, which the shell reads in the CLI's process. The spools that shell writes take plain files alone since TZ-112: a directory, a link, a pipe or a giant under a request's name is set aside, and the daily cleaning removes it |
| The owner's alert channel carries promotions and misses contract notices | **open — TZ-62 merged at `d446a6b` on 09.10.2026** | TZ-112's reading R2, thirty days of the record under the rule, judged at its audit. **The owner's request of 09.10.2026:** nothing promotional reaches his chat, and everything that bears on the strategy on Binance Futures or on a candidate for his spot portfolio does. The rule is `vps/announce.py`'s `alert_rule`, first match wins, its patterns case-sensitive because Binance writes headlines in Title Case and tickers in capitals; the record keeps every publication and the run reads all of it (methodology §6a). **Not alerts, each for a stated reason:** a funding level — §3.10a's `--funding` cell measured no crowding edge (inv. 49), and the board shows it live; order-book depth — no edge is measured; an unlock — the run reads DefiLlama's index. **Watched:** `NOISE`'s `APR` is also a perpetual's base, so a spot notice titled «(APR)» is silent; the next TZ that opens `vps/announce.py` drops `APR` from `NOISE`. |
| The book's out-of-sample loss sits in the alts | **open — a lead, read 24.10.2026 and again 22.12.2026** | a candidate under CANON's proof gate. By turnover rank at the signal, every entry among the 30 largest, 2020–2026: ranks 1–5 +0.56 R each over 138 trades, 6–10 +0.17, 11–20 +0.24, 21–30 +0.05 — the first the best and the last the worst before 2023 and after. Found in results already seen, so it moves nothing beyond the majors' priority in `hold()` |
| The rule in force on history it never saw | **measured 22.12.2026, and 02.01.2027 on the archive to 31.12 — PASS, on a protocol fixed before any file was read** | each month's first session: `ARCHITECT-PROOF.py fetch`, then `rule`, and this row rewritten (CANON, the golden rule). **Unseen** is spot 2017-08 → 2020-02, every perpetual before 2023, the coins outside the list since, and every month after 21.12.2026: the 30 largest coins of each day, the delisted included, after costs and funding — 475 trades, 42 % won, **+0.316 R each, 97.06 % interval +0.040 … +0.668**, PF 1.59, drawdown 21.3 R. The perpetuals alone missed the bar, +0.268 R [−0.032; +0.655], and one extension was registered: spot, +0.480 R [+0.101; +0.900] over 107 trades. The list, seen and flattered by its choice: 389 trades, +0.454 R [+0.126; +0.820], no losing year 2020–2026. **The edge lives in few trades:** the ten best bring 111 of the 150 R, so taking every entry of the held book ends a year in profit 81 % of the time and a random tenth of them 56 %. A live record alone would show such an edge at 95 % in 4.4 years. **Candidates refused, the holdout 2024-01 → 2026-12 read six times, the next is K = 7:** six Donchian windows of 10–150 days with BTC's sign, 7-day funding carry and 28-day momentum in equal risk — Sharpe 2.07 on 2020-07 → 2023-12, 0.55 after, against the rule's 0.86 and 0.73; the carry alone 1.47 and 0.79, p 0.11. On the first window alone, not opened further: the ensemble both ways 1.14, long only 1.01, with BTC's sign 1.29, boosted trees on 34 features 0.93, momentum 0.41, the alts short against BTC 0.20. **29.12.2026, K = 3 — no half closed at 2 R, the whole position held to its stop or its channel,** the terms fixed before the holdout was opened: on the 182 markets outside crypto +0.269 R a trade against +0.165, the difference [99 %: +0.060; +0.158] and positive in each of six decades; in crypto's first window Sharpe 1.23 against 0.86, p 0.047; in the holdout 0.51 against 0.72 — refused, the half stays. **31.12.2026, K = 5 — the first stop never executed, the owner's practice of adding margin,** one look by trade at the whole archive counted as the fourth: outside crypto +0.211 R against +0.165, the difference [99 %: +0.020; +0.075], in crypto's first window Sharpe 1.29 against 0.86, p 0.081; in the holdout 0.90 against 0.73, p 0.29 — refused, the stop stays. By trade on the list +0.73 R against +0.40, one entry in ten going 32 % against it first. **02.01.2027, January's two, named before they were read:** a coin traded only while its own last trades paid — Sharpe 0.73 in the first window against the rule's 0.86, p 0.69, refused unopened; **K = 6, the rule decided every six hours instead of once a day,** its days and its stop unchanged — +136.1 R against +99.3 in the first window and +64.7 against +51.4 on the unseen spot, p 0.032 on both, then in the holdout Sharpe 0.83 against 0.73, p 0.054 against zero where the sixth look asks 0.008 and 0.39 against the rule — refused, the day's close stays. **On the owner's question of that day, a second entry into a running trend** — the first window alone, Sharpe 0.76 against 0.86, p 0.71, refused unopened; K stays 7 |
| The archive replays a dead ticker | **open — found 22.12.2026** | the next TZ that opens `vps/book.py`: `archive_series()` drops a day without turnover. The archive prints a settled contract's last price until another coin takes its ticker — LITUSDT is Litentry to 01.02.2025 and Lighter from 23.12.2025 — and `--archive` held a short across the two, −19.13 R nobody could trade. Every out-of-sample total of the list recorded before 22.12.2026 carried it; without it the book held reads 122 trades +52.9 R, PF 1.85, drawdown 9.2 R, not +30.4, 1.37 and 26.3. `ARCHITECT-PROOF.py` splits the two coins, `book.live_day()` does not: LIT reads alike, and the exam's third check names any other; the choices made on the old totals — the slot kept past the target, no late card — were re-read and stand |
| The run spends its account on reading | **open — over the bar: the first presses of 29.12, 30.12 and 31.12.2026 took 6.03, 6.83 and 5.86 USD of the API's price on 26, 31 and 22 searches, the second of 30.12 5.36 on 15 against a later press's 4.0, both hunts whole; from 03.12 to 27.12 a press cost 6.66 to 10.49** | after the exam's third answer, the reading of the search sub-call on Haiku 5.5, below, then the next two presses, each read off its `analyst/press/<stem>-usage.json` and both hunt records: a UTC day's first at most 5.245 USD, a later one at most 4.0 — together under the 10.14 at which the window of 28.12 refused —, every hunt step done. The bar stays TZ-91's: a press at most half of 03.12's 10.49, which was 83 % of one account's five-hour limit by the owner's reading, so that two fit one window. **One hunter for both parts, promised here for a miss, is refused on the price:** Sonnet 5.6 bills 2 USD a million tokens in, 10 out, 0.10 from the cache, 2.50 into it and 0.01 a search — ten presses reproduced to the cent —, so the second part's turns would carry the first's context for about 0.5 USD to spare one reading of 0.1. A search is 0.084 USD all told; `2026-12-29-a` and `-b` dropped five that had found nothing in six to thirteen presses, and the ten of «Turnover order» wait on the coin news (row «What the next TZ that opens `vps/press.py` carries»). **One limit serves the chat and the server** where the account is one (Claude's help, article 11145838). **Missed again on 31.12.2026, so the search sub-call on Haiku 5.5** — about a fifth of a press — is read next beside Sonnet's on one day's queries; four of the searches found nothing in ten runs, SKY's, TAO's, TRX's and the world's ETFs'. **Known and not taken:** the whales' lane out of the press; the hunters writing the state by script |
| The forward hunt publishes nothing | **open — measured 12.11.2026 on the day logs** | step 3 of the build order: a paper lane that books every dated event naming a side as a ticket under rules fixed beforehand and scores it in code, so that what the hunt finds is measured before it is traded or refused. `# СОЗРЕВАЕТ` printed «Нет достойных кандидатов» in each of the eleven runs from 06.10 to 06.11.2026 and `# ТОП-3` in each of the seven from 15.10, while the hunts of the last eight counted 4 to 14 dated events inside seven days each; before 06.10 the section carried an item in 28 of 45 runs. An outside-list coin becomes an item only at its book trigger (methodology §15), a 55-day extreme — the opposite of the entry ahead of the move the owner asks the hunt for (his audit request of 12.11.2026) |
| STRONG has no forward record | **open — the owner's decision of 18.11.2026** | a TZ giving the scorecard a class read: every STRONG card of the day logs (methodology §12) followed under the ledger's own rule (`vps/score.py`) and reported beside the rest — closed trades, mean R after costs, the share of winners — so the tiers of `analyst/owner.json` `card` move on STRONG's own record, by the owner's decision, and the confluence is re-derived where it does not separate. Until then STRONG is a rule and never a claimed edge (inv. 32). Since `2026-11-25-a` the card ledger of row «Every card is a recommendation the record follows» carries it: a STRONG card is a `CARD\|` line of group `STRONG` |
| The market verdict's confidence is unscored | **measured 25.12.2026 — the word separates BTC's next week, nothing moves; the decision was fixed before the reading** | the monthly reading. The count of ten replayed 10.2020 to 12.2026 on Binance's own archive, the ETF sign out and Nasdaq's after 03.2024: BTC's next seven days −2.5 % after МЕДВЕЖИЙ (44 days), +0.8 % after НЕЙТРАЛЬНЫЙ (2 108), +2.3 % after БЫЧИЙ (116); bearish less bullish −4.7 % [−8.1; −1.1], p 0.004, one sign in both halves; on the 30 largest −3.7 % [−9.3; +1.7]. The trend system's own sign alone separates nothing (−1.3 % [−4.1; +2.8]), so the word is not handed to it. With the open interest in coins: −4.2 % [−7.4; −0.8], p 0.008. The number N/10 is too rare above 5 to be read apart |
| The book alert sizes at the medium risk while the cards size by the ladder | **open — methodology `2026-11-18-a`** | a TZ moving the ladder into one function under `vps/` that the daily alert and the analysis run both execute (inv. 38), so one entry prints one size in both messages; since `2026-11-25-a` the answer's record prints USDT at the card's unit, so the alert is the one message left at the medium risk |
| Every card is a recommendation the record follows | **measured 02.01.2027 — three closes, −1.69 R: 1000PEPE −0.63, TAO −0.05, MAGMA −1.01, the one outside the list** | the next closes. The five answers from 26.11 to 10.12 printed 11 cards, none after 27.11: three filled — 1000PEPE, TAO and LINK, half taken and open — and eight lapsed. `score-cards/` follows every `CARD\|` line of the day logs (methodology §12) from the minute its answer reached `main`, one trade a coin, side and fill, R by `book.result_r()` on the funding prints, written once (inv. 38), outside-list cards included (TZ-84, TZ-85). **The owner reads every card and takes none or several, days later or never; a recommendation closes only at its stop or its target, and a coin recommended again is a new line (his message of 21.11.2026).** The exam reads `score-held/`, as the alert does; this ledger is read beside it, and cards that lose while the book gains name the answer's own choice as the defect. |
| Outside-list entries have no archive | **measured 22.12, 24.12, 31.12.2026 and 02.01.2027 — unproven; every decision was fixed before its reading** | February's, registered 02.01.2027: the outside-list LONGS that pass filter 4, from 2024 on; wholly below zero at 97.5 % — two sides, two looks —, they are no card from the next TZ that opens `vps/press.py`. **January's, registered 31.12.2026, on the lane whole:** 695 trades from 2024 on, −0.08 R each [−0.24; +0.10], not wholly below zero, so the lane stays. Seen after it, by side: 388 longs −0.26 R [−0.43; −0.11], below zero in 2022, 2024, 2025 and 2026; 307 shorts +0.15 R [−0.17; +0.47]; the list's own longs over the same years +0.16 R. Until February such a long is printed whole, and what it has earned the Boss has from the Architect. **31.12.2026, where the loss sits:** the live filter asks 10 M USDT of the signal's day alone, the reading below was of coins that trade it usually. Entries whose day passed and whose median of the thirty days before did not — from 2023 731 trades, 28 % won, **−0.30 R each [−0.42; −0.17]**; the others 1 272, −0.03 R [−0.24; +0.21], and from 2024 −0.20 R [−0.34; −0.03] on 810. So filter 4 asks the usual day too, and margin added in place of the stop does not mend them, −0.19 R [−0.47; +0.10]; MAGMA's own long met its stop 2 h 49 min after the freeze and its target 6 h 21 min later; feeding the liquidation test the measured volatility showed nothing and is refused. Perpetuals outside the list with a day's turnover of 10 M USDT and a place among the 100 largest by turnover — for CoinGecko's hundred, whose history no archive keeps — three a side a day, after costs and funding: 2020–2022 552 trades +0.55 R each, **2023 on 941 trades −0.05 R [−0.21; +0.11]**, both 1 493 trades +0.17 R [−0.11; +0.59]. **Every coin outside the list and the 30 largest, 24.12.2026: FAIL** — 4 396 trades on 544 coins, +0.09 R [99 %: −0.18; +0.40], nothing since 2024. The choice of thirty is no hindsight: by rank at the signal, ceilings off, the 30 largest +0.21 R over 957 trades, 31–100 +0.20 R over 2 186 and +0.05 R since 2023, the rest −0.01 R over 5 142 |
| The day's news of a coin reached no hunt | **open — 2 of 3: `2026-12-31` named a cause for every coin that had moved** | the next answer: every coin of the brief's «ДВИЖЕНИЕ» — its 24 hours beyond the upper quartile of its own two-day moves — has its cause among the events, or a `MOVED` line naming what was read. `2026-12-30-2` missed MAGMA's alone, its listing outside the 24 hours the press read; TZ-107 reads 72 for a coin that moved or can carry a card, and PANews's feed. **The answer before TZ-105 named none of four published causes after thirty-one searches:** a search engine does not know the last hour, and a query on dated events ahead does not ask what happened. The feeds are free, their `robots.txt` open to every client on these paths: `www.chaincatcher.com/rss/clist`, three days of items, and `www.panewslab.com/rss.xml`, seventeen hours of news and five days of articles. The pairs of searches on each mover that `2026-12-28-a` dropped stay dropped: twelve runs, no printed line |
| A shock on a coin reaches the owner only when he presses | **in effect since 30.12.2026 (TZ-106, his order); its month replayed 02.01.2027: eight alerts, six true** | January's `/var/lib/crypto-auto/alarm.json` beside `ARCHITECT-PROOF.py watch` on the same month. **30.11 to 30.12.2026 through the program:** 12 078 lines; Bithumb's closure of USDT on Tron, 04.12; a retelling of Binance's old theft, 07.12, false; Coinbase's, 25.12; a headline that set two stories side by side, 28.12, false; TAO's theft, closure, halt and warning, 30.12, its price 7.0, 5.7, 3.7 and 0.4 % lower four hours after each. **`vps/alarm.py`**, no model, no credential, reads two public sources: `wss://news.treeofalpha.com/ws` — over eight hundred accounts of X, the press, Upbit's and Bithumb's notices —, open without a key, where a post stands half a second after it is written, the median of 5 407, and an article 5 s after (Telegram's channels take 45 to 65 s, the publishers' feeds 20 to 400); and ZachXBT's page on Telegram, every 30 s, which named Bybit's theft 17 minutes before the stream and NEAR Intents' 25. **Told at once:** an unscheduled closure of deposits, a warning or a delisting at either Korean exchange; one of 24 exchanges robbed or its withdrawals closed; a coin's network or service stopped; a hack of 50 M USD or more anywhere. **Told when the price confirms:** a hack named beside a list coin, once the coin has fallen against BTC, from its high of the hour before the line, by three of its own hourly moves and 1.5 % within twenty minutes: the words alone tell sixteen stories a month, and the price confirms one. **The replay every constant was read on** — 505 000 lines since 21.12.2023, priced by the minute from 04.2025 —: 99 alerts in 21 months, 77 true by the Architect's marking, on 50 incidents, Binance's theft in the minute of its first public word and Coinbase's of 25.12 among them; an exchange's notice was true 27 times of 27, a robbed or closed exchange 10 of 11, a stopped network 16 of 20, a hack beside a coin 12 of 22, a giant one 12 of 19. On 30.12.2026 the program itself tells TAO's at 05:33:10Z, 40 s after the first public word and 51 minutes before the day's freeze. **No entry:** the four hours after a true one end 0.6 % lower in the mean, 2.4 % at worst, so it asks to look at an open position. **Read and refused:** a shock of the price alone, 12 to 36 a month without a cause, or beside any news of the coin, six a month and no move after it; the stream's own score, which gave TAO's line 4 of 10; wallets' makers, one alert true in four; `defimon_alerts`, small protocols alone. **Read at its audit:** forty minutes of the live stream, every line of the source's own history received, 0.09 s after its stamp in the median; December replayed tells four, one false. Its memory starts empty: a retelling of Coinbase's theft of 25.12 in its first days comes as new. No test holds the 260 characters of a line `judge()` reads: the next TZ that opens the file adds one |
| A read past 30 000 bytes hands back its first 2 KB | **repaired by methodology `2026-12-30-c` and contract v37 — held since 31.12.2026 by `ARCHITECT-PROOF.py chain`**, which runs every read the two documents name, and the largest brief and prompt on record: no document's length may stop a deploy, so no selftest asks it | each month. **Measured on the pinned CLI against a local stand-in for the API:** a command's output of 30 000 bytes comes back whole, of 30 001 as its first 2 KB and a file's path, whatever `BASH_MAX_OUTPUT_LENGTH` says; `num_turns` cannot show it, for it counts results, not turns. Every read comes back whole, the largest 24 586 bytes |
| What the next TZ that opens `vps/press.py` carries | **gathered, no TZ of its own — TZ-106 opened it for the layout and TZ-107 for two repairs of a false answer alone** | **equal cards share one number and one size** — the owner's rule, restated 31.12.2026, after the exam's third answer: today turnover parts them and the first takes the larger margin, yet since 2020 the first by turnover of a day's several entries earned no more than the others, −0.44 R [−1.00; −0.01] on the list's 142 days, +0.11 R [−0.20; +0.46] on the 30 largest's 160; the hunters' prompt names the day's standing searches, and methodology §16's command that prints them goes; and **what keeps a signal back without a proof** (row «What stands between a signal and the owner»): Bitcoin's signal gets its card, and two refusals, the large players' and the price past half its way, become warnings on the card; «Рост» and «Падение» say that they are levels, and their way gets its floor; once three hunts show the coin news carrying every new hit of the ten discovery searches a press, those searches turn weekly: from 25.12 to 30.12.2026 they brought five entries, three of them printed and those five days or more ahead; the outside-list longs leave, if February's reading says so (row «Outside-list entries have no archive»); «Режим: рост» says that it is BTC's and of two weeks, a true note of the sheriff's in two answers running; a coin's news that names a day ahead enters the state as an event — TAO's of 31.12 was neither stored nor printed; the record carries the incident watch's told lines, so that an audit reads them without a session on the server; and `vps/radar.py`'s three cuts of the methodology move into the press |
| The alert counts to a hundred and leaves an unread coin unnamed | **open — TZ-100 in `main` since 25.12.2026T07:32Z (`b8843ae`)** | the next alert: `score.T_SCORE` and `press.score_block()` print no «из 100 нужных для проверки», and a held coin the day's scorecard could not read is named on a line under the count — FET's short of 06.11 was missing from it on 23.12, five printed, six held |
| The VPS's main checkout cannot fast-forward | **open — TZ-109's step refused 31.12.2026: the name it gave the file is taken** | TZ-112's run order, its session on the server. `/root/crypto-auto` keeps an untracked `.claude/settings.json` — `permissions.defaultMode: auto`, no `"autoMemoryEnabled": false` — where `main` tracks its own, so its `main` stands at `93dd62c` and a session works in a linked worktree, whose transcripts `kit usage` finds by `--dir` alone. The step names the file `settings.json.untracked` — Claude Code takes that mode from no project file, so no session starts otherwise —, and a fast-forward refused again names what else is in its way |
| The kit does not size a specification at open | **open** | the kit's next revision: `kit open` runs `caps` on the TZ it opens, so a specification over its cap is BLOCKED before its session spends a turn; the Architect's `kit caps` before shipping stays the first control |
| The Architect's documents were never cut | **measured 02.01.2027: this map 250 KB, 299 before this delivery and 374 on 12.11.2026 (inv. 73); the CANON 41 534 bytes** | each monthly audit takes out what it retires, each document through `kit grow`. Neither the trader nor the Executor reads either whole: the cut buys Architect sessions, not presses |
| Order-book depth reaches no answer | **not built, gated** | a reading on the archive that the depth at entry moves an entry or a stop of the book held, then a TZ. The owner asked for it beside funding and unlocks; no lane reads it and no edge is measured (row «The owner's alert channel carries promotions and misses contract notices»), so a depth line today is surface |

**Closed — one line each** (since `2026-11-26-a`): a settled row leaves the table above as one row here, the rule it
leaves; its full text stays in git — `git log -p -G'<its title>' -- SYSTEM-MAP-CRYPTOCALCUL.md` shows it.

| Item | Closed by | Rule it leaves |
|---|---|---|
| The alert cut a signal over the ceilings to its name | TZ-112, measured 02.01.2027 | the ceilings size the book of the record and mark the rest: each signal, target, exit and close of the list reaches the owner whole, in the morning and in the evening look, and the plan's own total stands under the book's; the limit is the Architect's policy and is called the system's |
| The watcher has no calendar and no regime input | the reading of 02.01.2027 | a print's minute stands in every answer's `СОБЫТИЯ`, and a message on BTC's line foretells nothing; the fields stay as methodology §11 writes them |
| The August engine's instruments have answered | TZ-112 | the backtest with its guards, the calibration's run and the journal leave the tree: their readings are §3.10's and §3.13's, their code git's at `a45cef4`, and two dozen defects of theirs go with them |
| No unit says that it failed | TZ-109, read 01.01.2027; TZ-112 | `vps/health.py` asks every hour for each unit of `vps/units` and tells the owner once a day of one that stood still at two reads in a row; a lost push, which the carrier's next start mends, is S16's alone; a single failure is told to nobody |
| The hunter has no pre-run radar | TZ-112, measured 30.12.2026 | 34 days, 242 records, seven alerts, none an incident and none before a move, its record without a reader: a site publishes no hack. The incident watch tells what the radar was built for |
| The bot splits an answer by length, not by section | TZ-99, read 02.01.2027 | the twelve answers from 24.12 to 31.12.2026 each reached the owner as three messages, each opening with its own section and no card parted |
| The day's first cause was lost to a later one | methodology `2026-12-29-a`, read on the three answers of 30.12 and 31.12.2026 | the `WORLD` line names the cause the day's move began with, and that cause's next date stands in `СОБЫТИЯ` |
| A signal the press refused left the answer | TZ-105 and methodology `2026-12-30-a`, read 31.12.2026 | STRK's refused long stood in «Не входить» with the press's reason and the sheriff's `HEAD` named it; `press.py check` fails an answer that drops or denies one |
| `.gitignore`'s comment enumerates the bridge files | TZ-112 | the prefix is the rule, and no list stands beside it (inv. 20) |
| The calculator's entry contradicts the tested system | TZ-107, TZ-108, read 31.12.2026 | the page enters where the system does and nowhere else (§3.18): on the list's 179 entries of 2026, at 2 148 prices, its side, stop, target, leverage and refusals equal the press's card, and the first `states.json`, on `main` six minutes after the merge, equals the archive on 30 coins of 30 |
| The model session holds the key that writes `main` | TZ-109, read 01.01.2027 | no session holds a key: `vps/push.py` puts on `main` what its table names (§11); the press of 31.12.2026 left its own files there and no other |
| A board's long lines run off the phone's screen | TZ-109, read 31.12.2026 | words in the board's right column wrap, a figure never does: of 162 boards drawn at 360 to 430 px, 176 rows past the edge before, none after (`render_bench.py`, check 22) |
| A refused vps tree still runs | TZ-109 | a new tree is tried from a copy of `main` beside the clone, and one that fails moves neither the clone nor a unit; its test opens no address but a local one (`GIT_ALLOW_PROTOCOL`), for the tree tried may be the broken one |
| Four quick presses stop the button | TZ-109 | the run's unit may start twenty times a minute: no hand reaches it, a program that cannot start still does |
| `index.html:799` restates the registry schema | TZ-108 | a comment points at the bench that holds the fields and lists none (inv. 20) |
| The workflows stand on retired runtimes | TZ-107, read 31.12.2026 | the gate and the bot run on the newest majors of their actions; the other three go with the August instruments |
| The sheriff's findings are applied by nobody | methodology `2026-11-26-a` | a `FINDING contradiction` — two lines of the answer that disagree, or a line against its card — is repaired before the answer is sent or not printed; every other finding is the Architect's |
| The venue's own failure reached no answer | methodology `2026-11-26-a` | Binance's own withdrawals, reserves, wallets or contracts in question are the hunt's `VENUE` line and `СОБЫТИЯ`'s first item, never a coin's catalyst and never held to class C's payload test |
| The side of every trade rests on a fortnight threshold | methodology `2026-10-21-a`, measured 20.10.2026 | the side is `vps/book.py`'s breakout, whose record on unseen history lies above zero (§10, row «The rule in force on history it never saw») |
| The analyst's own-trend geometry has never met the archive | methodology `2026-10-21-a`, measured 20.10.2026 | the geometry left the methodology — +133.2 R in sample, −37.9 R out of it; a 2 R target caps the winners a trend pays with |
| ETF flow figures have no reachable primary lane | TZ-69, TZ-70, methodology `2026-10-22-a` and `2026-10-24-a` | the ETF lane's unit records the US spot ETFs' three newest sessions per type, and the run prints that record |
| `tokenomist.ai`, `cryptorank.io` egress · §6a discovery host | methodology `2026-10-08-a` | DefiLlama's index dates an unlock; neither aggregator is read or probed again (§11) |
| The payload's symbol list against `tokens[]` | measured 03.09.2026 | every coin added reopens the gap until the Boss's Shortcut carries its symbol, and `live-gate.sh` strips every level meanwhile |
| `claude/tz-20-catalyst-registry-content` was never merged | declared dead — do not merge | merging it would return a PRIMARY host for regulatory and macro events |
| Executor has no GitHub API access | closed, deliberately | `gh` is authenticated on the Executor's machine; no token separates a push from a merge, so the Boss merges |
| One agent executes the whole methodology in one run | methodology `2026-10-09-a`, contract v27 | one trader decides, a hunter supplies and a sheriff only takes away; two deciding agents are refused (inv. 30); a model runs only when the owner presses |
| `СИЛЬНАЯ` rests on a display-only signal | methodology `2026-10-16-a` | the grade waits for the scorecard separating `СИЛЬНАЯ` from `СРЕДНЯЯ` on outcomes, or an owner decision on `risk_pct_strong` |
| The engine's exchange-announcement read is a path its own §6 forbids | methodology `2026-10-08-a`, TZ-53, TZ-61 | the stream's record and `fapi/v1/exchangeInfo` replace the `/bapi/` path, and a run reading that path fails methodology item 99 |
| The book is cut by a model and cannot be replayed | TZ-67, TZ-68, methodology `2026-10-21-a` | the book is `vps/book.py`, run and never overridden by the trader; the scorecard scores the book and the published book apart (methodology §4) |
| An event's range prints without its window | methodology `2026-12-29-b` | «за 2 дня» on a full item, once over the week's lines |
| The BTC corridor and «каждый 4-й раз» answer one question twice | methodology `2026-12-29-b`, measured 29.12.2026 | over 9 844 moments since 2020 the corridor held the price two days on in 76.9 %, ±4.3 % wide, the printed quartile in 75.3 %, ±4.2 %, their interval scores alike, and in 46 % of them the two stood over a fifth apart: the answer prints the quartile alone |
| The macro calendar is searched and not stored | `analyst/calendar.json`, methodology `2026-12-29-b` | 74 dates of 2027 — the four banks' decisions, the FOMC's minutes, US payrolls, CPI, PCE and GDP — from the banks' own pages, the White House's schedule of federal indicators and the BEA's, which agree on every date they share; `bls.gov`, which refuses the engine, is not asked: the answers of 03.12 and 04.12 printed the CPI's date «не подтверждена», that of 06.11 not the day's payrolls. The Fed announces no decision on 27.10.2027 and holds no meeting in December |
| A held coin's unlock reached no search | methodology `2026-12-28-c`, read 30.12.2026 | three hunts in a row named the calendars they read and the days those cover; HBAR's of 31.12 is its treasury's forecast for a quarter, no day named. A calendar that misses again: three held coins a press searched in turn |
| A run of ETF sessions was counted on the three the answer prints | TZ-105 | the record keeps thirty, the program writes the sentence, and a count the record cuts says «не меньше чем» |
| A venue's liquidations dropped out for minutes | TZ-105 | a venue counts from 23.5 covered hours, and OKX's pages are whole where they run out: a venue was missing from 17 presses of 18 since 03.12.2026 |
| A day the archive publishes late read as the server's error | `ARCHITECT-PROOF.py`, 30.12.2026 | UNI and XMR had no file of 28.12 two days on: the exam's third check called five right states wrong, and `replay` stopped. Both now read what is out; four states made wrong on purpose still fail |
| Nothing verifies that an accepted TZ's branch reached `main` | `ARCHITECT-PROOF.py chain` | it names every branch outside `main` and every TZ without a report |
| The book prints no target | TZ-80 | half closes at 2 R and the rest's stop moves to the entry |
| The ledger scores a book the owner cannot hold | TZ-81 | `book.hold()` takes the plan's entries under `paper.ceilings()` — six a side, ten in all, the majors first; a slot freed at its target lost on the Architect's replay, re-read 22.12.2026: out of sample +36.4 R against +52.9 R, its drawdown 14.8 R against 9.2 |
| The book's signals reach the owner only when he presses | TZ-79, TZ-80 | `score.py` alerts at 00:10 UTC and its `--forming` look at 15:10 UTC, with no model |
| The engine's published book had never been scored | TZ-79 to TZ-85, methodology `2026-10-21-a` | the rule and every card are followed forward (§10); the hand-made book before them, replayed on 28.09 and 10.10.2026, closed 62 trades at +7.9 R, three carrying the sum, then 40 at −4.5 R |
| A headless run delivered a status as its answer | TZ-63, methodology `2026-10-09-b` | the unit hands on only a message that carries the answer's head (contract §4), and the hunts run in the foreground; every press completed since the usage record exists — 27.11, 03.12, 04.12 and 10.12.2026 — delivered an answer of 5 167 to 6 945 characters and its day log |
| A held coin's late entry is the methodology's arithmetic | methodology `2026-11-26-b`, measured 26.11.2026 | a hold gives no card: its late card, replayed on the archive by TZ-84's `book.py --archive --late`, lost out of sample — 3 435 cards, −0.23 R each, PF 0.64, averaged per hold −0.48 R over 284 holds; so did a continuation card, a stop at the prior day's extreme on the hold's side and its stop the other extreme, pre-registered and replayed 03.12.2026 — 4 389 cards, −0.33 R each, −0.29 R with every fill day's order in its favour — and returns only on a replay that pays |
| A new market at Upbit or Bithumb, bought at its notice | read and refused 31.12.2026, the protocol fixed before any price | the owner's question after MAGMA, on the watch's own stream: 282 notices since 2024 of a coin with a Binance perpetual. The price stands 7.5 % up within the first minute, the median; a long five minutes after the notice, less BTC and costs, earns −1.3 % in a day [−6.0; +4.2] in 2024–2025 and +4.1 % [−2.9; +9.5] in 2026, in four hours +1.1 % and −0.1 %, neither apart from zero; 30 % of the days are won, and MAGMA's +321 % is the second best of the 282 |
| A card taken hours after its open | measured 31.12.2026, the protocol fixed before the reading | the edge lasts the day: the plan's entries from 2020, each taken as the answer's card at every hour 1–23 of its day, after costs — the list's 871 +0.365 R [+0.017; +0.773] beside +0.377 R at the open, the 30 largest's 959 +0.203 R beside +0.208 R. With the plan's own target in place of the card's, which runs from the price it prints at, +0.345 R and +0.200 R: no difference, so the card stands and the page follows it (TZ-108). The protocol's default, the plan's target everywhere, is not taken: it laid the burden of proof on the rule in force |
| A run that leaves no log | TZ-84 | an answer whose day log did not reach `main` is followed by notice S16, and a session the API refused with 429 by S17 in place of S7 |
| Sessions read text they never use | contract v33, measured by TZ-83's report | code ships beside its TZ and role 2 reads Part A alone: TZ-83's session 16 calls and 1.30 M cache-read tokens, against TZ-80's 66 and 8.42 M and TZ-81's 69 and 10.55 M |
| A run rewrites its own programs | TZ-87, methodology `2026-11-27-b` | every number the answer prints is `vps/press.py`'s, and the trader sizes, measures and checks with its commands; the list's median and the crowd's breadth are taken over the list's coins without BTC |
| The record dates its sums by the exchange and its coverage by the clock | TZ-89 | `vps/liq.py` tests each event at its arrival: a stamp further than `LIVE_S` from it is a stray, never bucketed, and the venue's cover restarts after its last stray |
| The positions block names no coin | TZ-88, methodology `2026-11-27-b` | `ПОЗИЦИИ` prints the press's lines: each crowd side's coins in brackets and every coin a side the large players build |
| The tracked whales do not reach the answer | closed, deliberately — methodology `2026-12-03-a` | their own bot carries every action within seconds (owner's decision of 03.12.2026); the answer prints none of their lines |
| The answer prints the system's past trades | TZ-94, methodology `2026-12-11-a` | the record's channel is the scorecard's daily alert, its count N of 100 (the owner's decision of 04.12.2026); the brief carries no `SCORE` block and the check refuses a score section |
| A dated entry re-read at the document that dated it cannot see its postponement | methodology `2026-12-11-a`, measured 10.12.2026 | a date one document set is re-read at its issuer's newest documents naming the same party (methodology §16 step 3): 10.12's answer printed FinCEN's MEXC order as the day's main event, effective that day, though FinCEN had moved it to 09.01.2027 on 04.12 (Federal Register 2026-24887, 08.12) |
| Liquidations reach the answer from OKX alone | TZ-88, TZ-89, measured 10.12.2026 | the sum counts each venue whose record covers the 24 hours, by name: on 10.12 Binance's, Bybit's record three minutes short and OKX's pages at 22.6 hours with 1 716 strays left out |
| The hunt runs out before the list's movers | methodology `2026-11-27-b`, measured 03.12–10.12.2026 | two hunters, each in its own context: every step of each part done on the three presses after the upload |
| The score record may be unreadable by the run unit | measured 10.12.2026 | the press's `score` lane read it (`ok`), and since TZ-94 no answer prints it |
| One coin ranked on both lists; the board read spot | TZ-95 | the board reads the perpetuals' whole 24-hour list for every price, and a regime refusal sets `closed`, which folds the row on that side: one coin is ranked on one side at most, on neither in stress (inv. 30) |
| A press is refused while finished sessions hold the memory | TZ-98, read 24.12.2026 | free swap that covers the whole budget admits a run, and this project's sessions silent for an hour are ended before each run and daily, their conversation left on disk; the first press after the merge stood on `main` 29 s after its payload |
| The contract counts two subagents, the methodology runs three | contract v36 | the contract counts no subagent: methodology §15 names them |
| Six sentences name the Shortcut as the only producer and the Boss as the only trigger | revision `2026-12-24-a` | `vps/writer.py` and the run unit are in effect; a sentence naming a producer moves in the delivery that changes it (inv. 50) |
| The repository is not web-readable from the Architect session | CANON | the repository is read by `git clone` from a session with a shell, byte for byte; a session without one asks for the file |
| The Architect's TZs have reached the Executor with defects it could have run | CANON, contract v33 | the Architect writes, runs and pins the code a TZ ships, and a TZ that has not survived the Executor's own run order is not deliverable |
| The gate's hundred trades are out of reach of the presses | TZ-79, TZ-81, TZ-87, read 24.12.2026 | the exam that replaced them reads the book held's ledger — entries from 2026-10-21 under the owner's ceilings, R by `book.result_r()` on the exchange's funding prints — and every close reaches `analyst/score/held/` or `cards/` at the next press, written once (inv. 38) |
| Two `press.py` defects reach the trader | TZ-99 | the BTC map's next level is the first zone past the cancel, on either side — 48 147 had stood under a cancel of 48 750 on 10.12 — and `press.py` with no mode prints its modes in place of a second record |
| Every answer said the search was incomplete, for ALGO | methodology `2026-12-25-a` | `forum.algorand.org` stopped answering on 06.11.2026 and the forum is a read-only archive: ALGO's channel is its releases; a lane refused in two answers running is re-sourced at the next audit |
| The hunt names no options expiry | methodology `2026-12-25-a` | the month's last Friday 08:00 UTC prints with no search; it is no mover — BTC's 24 hours after it 1.1 % in the median of 83, 1.4 % after any other Friday |
| DefiLlama's unlock datasets are a second vesting source nobody has measured from the Executor's machine | methodology `2026-10-08-a`, read by every press since | one index read once a run, matched by `gecko_id`, parsed row by row: 52 MB where the whole document takes 108 |
| The five declared perpetuals have no structural row | TZ-67, TZ-87 | the book cuts every coin's levels from its own perpetual's candles, read at the press: no row of the bot or of the journal stands behind a card |
| BTC's open interest was counted in dollars | TZ-100, read 25.12.2026 | a sum or a comparison across venues names one unit and one series for both its sides, and its test holds two venues that differ in each; the answers of 03.12 to 24.12 had named closing positions where the coins grew or stood still |
| The press was audited one figure a day | TZ-101, TZ-102, read 28.12.2026 | a change of the press ships with `ARCHITECT-PROOF.py replay` at 0 wrong, and an audit runs it before it reads the text: 3 669 of 37 473 figures were wrong before TZ-101; none of 61 681 is on the archive to 27.12.2026 |
| An event's range came from dates the model gathered | TZ-103, read on three answers of 28.12.2026 | the program gives an event's day, hour and range, `press.py state`'s, and no figure of an event was wrong in the three; a merge landing between a run's tree reset and the session's own pull is still unseen |
| Six objections of the run of 26.09.2026 are unruled | methodology `2026-10-21-a` and after, read 28.12.2026 | the table they concern — its order by stop width, `ИЗБЕГАТЬ`, `ИТОГ`, the two medians — left the answer; a thin coin is the sheriff's `liquidity`, and filter 3 refuses a stock or an index product, no token for want of a protocol |

**Standing decisions.** The universe is closed at 30 and opens only on an owner
decision — it was 28 from June 2026 to 03.09.2026 (inv. 2, 59) · the board reads the
Binance USD-M perpetual for every price and level and ranks one coin on one side at most —
the owner's decisions of 11.12.2026 (§3.14, inv. 30) · weights are never tuned ·
the
directional layer is closed at the current evidence level: the machine owns risk,
sizing, honesty and geometry, the human owns direction via catalysts and REVIEW · the
analytical engine is one system inside this repository: it gains roles, never a second engine or a
second project, and it has exactly one decision-maker (owner's objective of 28.09.2026) · it places no
order on the exchange until its gate opens (§10) · **nothing changes without proof — the owner's rules of 11.12 and 22.12.2026 (CANON, the proof gate): his own request or comment opens an investigation, never a change; and a signal is neither forced nor withheld (his word of 02.01.2027, CANON, the golden rule);** `vps/book.py`'s rule moves only on the four clauses of `ARCHITECT-PROOF.py try`, so the record measures one system; a false number or date that reached the owner is repaired; and work the day logs show changed no decision is removed on his order alone. **Every engine audit judges each role by itself — the press, the LIST hunter, the BOOK hunter, the trader, the sheriff — and gives the owner a verdict on each (his order of 28.12.2026).** **Once a month the whole chain is audited — every agent, workflow, source and method — and what passes its proof is made without asking him: his golden rule of 29.12.2026 (CANON), read by §12.** **The build order of the audit of 12.11.2026 stops at step (2):** TZ-91 and `2026-12-03-b` failed their presses of 04.12 and 10.12. Step (2) is read again on three presses (row «The run spends its account on reading»), and step (3), the paper lane for dated events, waits behind it. **Next, in order:** TZ-112, January's, touching no answer — ten places of whales (row «Which whales to follow»), the alert that hides no signal (row «What stands between a signal and the owner»), spools that take plain files alone, the server's checkout on `main` (row «The VPS's main checkout cannot fast-forward»), no August instrument —; the exam's fifth check, two more ordinary presses in a row, each audited and opened by `replay`; the Architect's review of the copy test's verdict, due after 16.01.2027 (row «Hyperliquid's large accounts»); February's audit — the four whales chosen anew, the outside-list longs' reading, the unlock cliffs' as its candidate —; the TZ that opens `vps/press.py`, after the exam's third answer (its row); then, before GO, a home born with each run. **The system runs on his Claude Pro subscription alone, and a paid API key is never proposed (his decision of 24.12.2026).**
**The tracked whales are the owner's** (his decisions of 30.11.2026, 01.01 and 02.01.2027): at most ten, ranked, number one the
best; the best four in front, each told live; one that sinks is marked by its colour and kept two months, for he may come back,
and put to the owner for removal if he still sinks then; **the search for better ones never stops, whatever the test reads.**
The order and the four are the Architect's at each monthly audit, a removal from the ten the owner's word, and the copy test's two
picks hold a live place to its verdict (§10, row «Which whales to follow»). What the four do reaches him through their own bot
and none of it through the answer (his decisions of 02.12 and 03.12.2026, §10).
**The owner's own rules are his statements of 21.11 and 31.12.2026 and nothing else:** a margin of 1 000 to 10 000 USDT and a leverage of 3× to 20× by the coin — `analyst/owner.json` keeps 15, for of 5 880 cards, the list's entries since 2020 at every rank of both tiers, none differs between the two and the largest prints 12× —, equal coins one rank, positions led by hand, margin added; the engine cannot know what he holds (his decision of 24.09.2026), so no program warns him of his liquidation, and it sets him no loss limit of its own.

---

## 11. Analytical engine — `analyst/**`

**The Claude Code Executor carries two roles.** Role 1 implements an approved TZ;
role 2 is the operational market-analysis engine. One process, one contract
(`EXECUTOR-INSTRUCTIONS.md`), two roles, never both in one turn. The methodology —
what is analysed, what is published, in what shape, under what data discipline — is
`ANALYST-INSTRUCTIONS.md`, which stands to role 2 exactly as this map stands to role 1:
binding text the Executor reads and never writes.

**Since methodology `2026-10-09-a` role 2 runs as one session with subagents of its own** — the
trader, the one decision-maker, launches the hunters after the freeze — two since `2026-11-27-b`, the list's and then
the book's — and a sheriff after the book is composed, each reading only its own part of the methodology (methodology
§15, contract v27), all in the foreground since `2026-10-09-b` (contract v28). None is a role of the contract: all run
inside role 2's turn, and none commits.

**This section states what the engine IS.** It carries no analytical rule, because a
rule written here and in the methodology would eventually be written two ways.

| Path | Written by | Retention |
|---|---|---|
| `analyst/live.json` | `vps/writer.py` at the start of each run; the Boss's Shortcut when he sends it | one copy, replaced |
| `analyst/owner.json` | Architect → Boss upload | one copy, replaced |
| `analyst/calendar.json` | Architect → Boss upload, its dates re-read at every monthly audit | one copy, replaced |
| `analyst/state.json` | role 2 | one copy, replaced |
| `analyst/log/YYYY-MM-DD.md` | role 2 | **permanent, immutable** |
| `analyst/log/YYYY-MM-DD.hunt.md`, `….book.hunt.md` | role 2 — the run's LIST and BOOK hunters (methodology §16) | **permanent, immutable** |
| `analyst/paper/**` | `crypto-paper.service` — `vps/paper.py`, the copy-trading paper test (TZ-64, TZ-65); never an input to a run | **permanent, immutable** |
| `analyst/live-gate.sh` | role 1, under a TZ | live |

**The engine performs no network fetch for PRICES — its frozen prices are the payload's — and that is a measurement
rather than a preference (TZ-16); since methodology `2026-10-21-a` its LEVELS rest on one market read, the book's.** Measured in the cloud sandbox, every market host was refused at
CONNECT — `fapi.binance.com`, CoinGecko, `gist.githubusercontent.com`, and
`data-api.binance.vision` **which inv. 24 permits from a runner**. The runner's egress and
a session's egress are different networks and neither may be assumed from the other. **Two
market reads of the run's own stand behind no level:** a card's move since its catalyst became public, from
`fapi.binance.com`'s klines on the coin's own perpetual, and the exchange's listing state, `fapi/v1/exchangeInfo` (§10). **Since
`2026-10-08-a` the run also reads one file outside its tree:** the announcement stream's record,
`/var/lib/crypto-auto/announcements.jsonl`, written `0640` by `vps/announce.py` in a directory of the group the
run unit joins. **Since `2026-10-22-a` a second, the ETF record** `/var/lib/crypto-auto/etf.json`, written `0640` hourly by `vps/etf.py` in the same directory and read by the press since `2026-11-27-b`. **Since TZ-88 a third, the liquidations' record** `/var/lib/crypto-auto/deriv.json`, written `0640` each minute by `vps/liq.py` there and summed by the press (§10). **Since `2026-10-09-a` a fifth class, read by the press since `2026-11-27-b`:** the exchange's positioning
statistics — `futures/data/openInterestHist`, `topLongShortPositionRatio` and
`globalLongShortAccountRatio` at four hours over thirty days, and `fapi/v1/fundingRate` — on the same host,
none a price behind a level, each coin classed against its own month (§10, row «The positioning classes
are unmeasured»). **Since `2026-10-16-a` a sixth, the trader's:** BTC's four-hour klines on the same host, `fapi/v1/klines?symbol=BTCUSDT&interval=4h&limit=181`, for the BTC map, and one hourly read from a dated print's hour for its reaction — neither a price behind an alt's level — and the hunter's ETF read, at most two searches and one page a run, figures taken as a publication naming its provider states them (§10, row «ETF flow figures have no reachable primary lane») — since `2026-10-22-a` only where TZ-69's record does not stand. Since `2026-12-28-b` its world and crypto lanes read the Dow Jones markets and Cointelegraph feeds, and since TZ-105 the press reads ChainCatcher's and PANews's for the day's lines that name a coin. **Since `2026-10-21-a` a seventh, the trader's, and the first behind a level:** `vps/book.py --live` on every symbol of `c` and on the methodology's outside-list rows — each perpetual's daily klines, `fapi/v1/klines?symbol=<S>&interval=1d&limit=400`, on the same host — whose states are every side, entry, stop and exit the answer prints (inv. 44), and each entry's forming day, read once more against its stop.

**Since 2026-08-30 the engine runs on a Vultr VPS, and the egress was re-measured there
rather than inherited (inv. 52).** The sandbox proxy is gone and the picture is different
by host class, not uniformly better: `federalreserve.gov` open · `bls.gov` and
`defillama.com` serve their APIs and refuse the rendered page with 403 · `farside.co.uk`
answers a managed bot challenge · ETF issuer product pages refuse the VPS — BlackRock and
ARK 403, Grayscale 429, Bitwise 200. **A 403 on a page whose API answers is not a closed
lane**, which is why the methodology names the machine-readable endpoint as the primary
artifact. **15.09.2026 added two readings of this machine, both carried in §10.** Every host
TZ-45 probed for the coin horizon answered except one that does not resolve, and none refused
— fifteen Discourse forums, `api.github.com`, `gitlab.com`, a Medium feed, `eth.blockscout.com`
and Binance's announcement list — while the five Senate and `congress.gov` publishers the
analysis run of the same date needed all refused it. **25.09.2026 added TZ-52's readings of this machine**
— the Executor's, as its report describes it: Ubuntu 24.04.4, `curl 8.5.0`, no proxy and no curl
configuration. Every protocol site it asked answered except where a managed challenge or
`robots.txt` refused — every Medium publication page, `arbitrum.io`, LinkedIn, `forum.skyeco.com` —
and four reporter feeds, Upbit's API, the Federal Register's API, SEC's search for a declared
client only and `fapi.binance.com`'s klines on all five declared perpetuals answered (§10).

**An unlock's dates come from DefiLlama's `emissionsIndex` since `2026-10-08-a` (§10), and neither aggregator measured before
it is read:** `cryptorank.io` and the unlock-events page of `tokenomist.ai` serve their figures only through a credentialed
API (TZ-22, TZ-24), and the coin pages that served the lane from `2026-09-30-c` closed on 07.10.2026 by the host's own policy.
**A lane can be open, permitted and parseable and still be closed:** a page that carries a payload without the figure reads
like a quiet market, so extractability is measured apart from access.

A price reaches the engine as a file in its own tree: `analyst/live.json`, by the same calls whether `vps/writer.py`
or the Boss's Shortcut writes it. Scraping a rendered Gist page was refused as a transport: a presentation detail with
no compatibility promise fails by returning something rather than by erroring, and a price behind a stop may not depend
on that.

**Since 01.09 the payload carries two arrays, and the second one closed the outside-list
lane the aggregators could not.** `c` is the coin universe plus BTC — 28 plus BTC when
the Shortcut was written, 30 plus BTC since 03.09.2026, when the Boss updated the producer
(§10) — validated row
by row at the gate; `x` is the whole Binance USDⓈ-M perpetual book — 754 rows carrying
symbol, last, 24-hour high and low, change and turnover. **Membership of `x` and
tradability on a perpetual are the same fact**, so `ANALYST-INSTRUCTIONS.md` §3B now
prices an outside-list candidate from it and the two-source web rule is retired: nothing
is left for that rule to govern, because a coin absent from `x` was never publishable.
The lane is filtered on the symbol and the turnover — USDT quote, no `_` (dated and
COIN-M contracts), a nameable crypto underlying, and $10M of 24-hour turnover — and no
name list is written into the methodology, because a typed list is a second universe
(inv. 21). **The payload is read by command and never opened**: it is several hundred
kilobytes, a run needs a handful of rows, and a reader that pulls the whole artifact in
to reach thirty lines has taken the artifact instead of what it needed. The width is not
free — each snapshot is a new ~280 KB blob in git history, which §10 carries as an
archival question and never as a reason to narrow the payload.

**The freshness window is two-sided:** `LIVE_SKEW_SEC = 120` s below, `LIVE_MAX_AGE_SEC
= 900` s above, one declaration site each, both breaches sharing exit 3 and naming their
side in stderr. The floor exists because the producer is a phone and the reader is not:
a one-sided ceiling passes every payload stamped in the future, which is the failure the
check exists to prevent arriving through the check itself (inv. 51).

**That window is the gate's budget and never the run's:** the gate reads the file once, the levels are frozen there before
any search, and nothing ages them afterwards — the engine cannot pull again, so a later moment would hold the same number
against a longer wait and could only subtract (inv. 57).

**The Boss's production trigger is a third spelling, not a third mode.** `ANALYZE
TODAY'S CRYPTO MARKET AND DETERMINE THE STRATEGY FOR ENTERING ALTCOINS ON BINANCE
FUTURES.` selects role 2 and runs methodology §2's skeleton identically to `Анализ
крипторынка`. It lives in `EXECUTOR-INSTRUCTIONS.md` §4 and in the methodology's §0, and
the pair moves together: §4 is the only place a role is selected, so a string present in
one file and absent from the other is an unrecognised trigger that stops the run.

**`analyst/live-gate.sh` is the blocking gate and returns an exit code** (inv. 29),
one distinct class per failure: unreadable or unparseable 2 · stale 3 · `n ≠ len(c)` 4
· a `tokens[]` symbol absent 5 · a price that does not cast to a finite positive 6 ·
zero rows compared 7 (inv. 22) · `tokens[]` unreadable 8. A non-zero exit removes
every price level from the answer and nothing else; the regime, the catalysts and the
verdict are still produced. The universe is cut from `tokens[]` at run time and never
typed (inv. 21), and the selftest's fixtures are generated from that same parse, so a
change to `tokens[]` cannot leave the selftest behind.

**The cast is explicit because `jq` is not safe on this payload.** Every value except
top-level `n` is a JSON string, and `jq '.p|tonumber'` accepts `"Infinity"` and
`"1e999"` as finite-looking positives while `"NaN"` passes a naive range check *by
failing it*: `NaN > 0` and `NaN <= 0` are both false. The validator uses
`float()` with `math.isfinite(x) and x > 0`, which rejects all four.

**The gate is wired into `bench.yml` as its last step** (inv. 37) — `--selftest`, 14
known-answer cases, 40 assertions, offline (12 failing × 3 + 2 passing × 2). That step, not a fingerprint entry, is why
`live-gate.sh` is trustworthy after the session that wrote it ended; adding the script
to the `## 0` table would put a hash in every TZ header for a file whose behaviour is
already under a control.

**The two workflows treat this tree differently, on purpose.** `main.yml` ignores
`analyst/**` whole: no file here, script included, is a reason to start the bot, redraw 30
coins through CoinGecko and rewrite the live Gist.
`bench.yml` ignores FIVE paths in this tree and only three of them are the analyst's:
`analyst/state.json`, `analyst/live.json`, `analyst/log/**`. `analyst/live-gate.sh` is
deliberately absent because it is code whose control is that step, and the wider form excluded
the gate script from its own gate (inv. 53, measured on the runner). `analyst/README.md` needs no
entry; `'**.md'` covers it.

**The fourth path is `analyst/owner.json` and it breaks the rule the other three follow.**
It is written by the Architect and pushed by the Boss, so it is neither the analyst's data nor
a control — and every upload of it fired the whole gate. TZ-30 added it as an exact literal
while opening the workflow for another reason (inv. 52), and **the proof inv. 53 demands was
taken on the runner 06.09.2026**: a push carrying only that file started the Pages build and
no `Bench gate`.

**The fifth path is `analyst/paper/**`, and it stands where the fourth does.** The paper-test recorder,
`vps/paper.py` (TZ-64), pushes its records there several times a day; they are neither the analyst's data nor a
control — no gate step reads them, and the recorder's own control is the selftest the deployer runs before it
installs a `vps` tree, as root on the live host, where it writes under the temporary directory alone (TZ-111). The
entry is a mask because the path holds many records and no control (inv. 53's question),
and **the proof inv. 53 demands was taken on the runner 16.10.2026 by TZ-64's C4:** the push carrying `vps/**` and
`bench.yml` started `Bench gate`, and the two of `analyst/paper/probe.json` alone started none.

**The sixth and seventh paths are `analyst/press/**` and `analyst/score/**` (TZ-87):** the run's carrier commits each
press's record, brief and usage there, and the closed trades of the scorecard's two ledgers — data, whose control is the
selftest the deployer runs; TZ-87's block C proves on the runner that a push carrying only them starts no `Bench gate`.

**The eighth is `states.json`, outside this tree (TZ-107):** the page takes its entries from it (§3.18), so it stands
where no analysis run writes; the push that first carries it is the proof inv. 53 demands.

**A run's files reach `main` through a carrier (TZ-109).** `common.hand_over()` leaves a request in
`/var/spool/crypto-auto/push` — a message, whole files, the version of `main` each replaces — and `crypto-push.path`
starts `vps/push.py` as `cryptopaper`, with the key and no model. Its `TABLE` is all it writes: the payload and the state
in place of `main`'s, a press record and a day log once and never again (inv. 38), beside the usage the ledger's trades
from the scorecard's own directory; any other path refuses the request whole. The session's two — its state and its new
logs — are taken from its tree once the answer is out, committed there or not.

**A spool gives its reader plain files of at most 16 MiB and nothing else (TZ-112, `common.spooled()`):** what bears a request's
name and is none — a directory, a link, a pipe, a giant — is renamed aside by the first program that meets it, so no button, no
login and no carrier waits on it, and the daily cleaning removes it.

**That narrowing creates a coupling and it is deliberate.** Any NEW file the analyst writes
must be added to `bench.yml`'s list and to that `TABLE`, or it starts the whole gate on every analysis run.
Making the coupling mechanical would need the written set to exist as data that both the
filter and a bench read, i.e. a second list of three paths — rejected as worse than the
coupling it removes (inv. 20). The failure is loud and costs runner minutes, which is the
direction to fail in.

**Since TZ-23 `main.yml` filters `push` with a `paths` allow-list and no `paths-ignore`.**
The two cannot coexist on one event, so adopting the list DELETED the exclusions rather
than joining them — an allow-list needs none, because everything unnamed is already out.
The list is two literal paths, `main.py` and `.github/workflows/main.yml`, derived from
`main.py`'s source at execution time and never typed: the bot opens no file, imports no
repository module and reaches CoinGecko and the Gist over HTTP only, so `catalysts.json`,
`journal/**` and every future unnamed path now start nothing. `workflow_dispatch` is
unfiltered, so the phone's 17 daily runs sit outside this filter entirely and no list
written here can stop them — that is the whole safety argument and it is checked, not
assumed. **The coupling now runs the other way and into the worse direction:** the list
must GROW the first time the bot learns to read a repository file, and a forgotten entry
withholds a run quietly while `coeffs.json` ages, where inv. 53's forgotten entry only
burned runner minutes loudly. No bench can hold it — a control over a trigger would have
to observe the trigger, and `main.yml`'s `push` filter is unreachable from any `claude/**`
push — so the coupling is carried by the Russian comment beside the list and nowhere
else.

**`analyst/owner.json` is the owner's channel into the engine:** he addresses the Architect and never relays a fact between
the two systems. The file is written by the Architect, uploaded by the Boss, read at gate step 3 and never written by the
engine (§13): an input a system can edit has stopped being an input. Its content has three standings — the owner's own facts,
`capital` and the `risk` policy he delegated on 30.09.2026, taken as given; `vectors`, hypotheses with no authority, resolved
against a primary or reported unresolved, because an owner's assertion is not a source (inv. 39); and `places`, the whales his
bot shows, the best first (§10), no input of an analysis — `whales` beside it is what the bot before TZ-112 reads.

**Two states are permanent and different.** `analyst/state.json` is the working set —
one copy, replaced every run, carrying only what is currently true. `analyst/log/**`
is evidence — written once, never reopened (inv. 38). Merging them would make the working
set grow without bound and the evidence rewritable.

**The engine never writes `catalysts.json`** (inv. 39). That registry vetoes the
board's verdict and its `confirmed` flag is the compensating control for an
externalised file; an analysis run able to edit it would turn one file write into a
silent change to production behaviour. A discovered event that deserves an entry is a
line in the day log, and the Architect turns it into a TZ or does not.

**The state was seeded empty, never imported:** the Gist's copy fails `json.loads` at its first character, and an
unparseable state stops every run.

---

## 12. The chain — what the monthly audit reads

**The owner's golden rule (CANON): once a month every part below is asked five questions — does it work, how often was it
right, what did it keep from him, is it still the best there is, what betters it.** `ARCHITECT-PROOF.py chain` reads what each
part left behind in seconds, `replay` and `rule` the figures and the trades, `limits` what was kept back, `places` the whales; the agents are read answer by answer. The
reading replaces the last one here, dated; a defect becomes a row of §10, and the owner gets the table in his words. Between
two audits his scheduled task of the 1st and the 15th runs `chain`, `copytest` and `limits` and tells him what is wrong, what
waits on his own hand and, in figures, that the golden rule is kept (his requests of 02.01.2027).

| Part | Read by | Audit of 02.01.2027 | What betters it |
|---|---|---|---|
| The calculator's data — `main.py`, hourly from the owner's phone | `chain` | 30 of 30 coins, no error | — |
| Its sums — leverage, size, liquidation, levels | the gate | 11 steps on TZ-112's tree, 585 354 checks, none red; the live page is `main`'s | — |
| Its side and entry | `chain` | the system's own: the states of the last close whole on 30 coins, equal to the press's | — |
| The journal, the backtest, the calibration's run, the radar | — | answered: no edge in the score, no incident told | TZ-112 takes them out |
| The press | `replay` | to 31.12: 336 minutes, 57 770 figures, none wrong; liquidations short in 8 of the last ten presses, whole on 31.12 | — |
| The LIST hunter | each fact at its source | 31.12: no false fact; every mover has its cause; TAO's news with a date ahead left unstored | its state line, with the press's TZ (§10) |
| The BOOK hunter | the same | 31.12: no false fact | — |
| The trader | the same | 31.12: no false sentence, the first answer of three | two more |
| The sheriff | its findings | 31.12: two true notes, one repaired before the answer, one — «Режим: рост» — for the second time running | the label, with the press's TZ (§10) |
| The trend rule | `rule`, `markets`, `try` | four of the exam's checks PASS; January's candidates refused, one of them on the holdout (§10) | — |
| Outside-list cards | the archive | no edge; their longs lose (§10) | February's reading of the longs |
| The daily alert and the ledgers | `rule`'s third check, `limits` | 559 of 559 states, both closes the archive's; forward +3.80 R: two closed −2.09, six open no less than +5.90; but of the signals over the ceilings it told a name and nothing after (§10) | every signal whole, to its close: TZ-112 |
| The copy test | `chain`, `copytest` | 57 lost trades given back on 02.01; the interim behind two thirds of random pairs | its verdict, after 16.01 |
| The whales and their bot | `places` | the order was the order of arrival, and a whale 44 % under his peak looked like any other | ten places, the order by proof, the red button: TZ-112 |
| The whales' search | `whales` | 01.01.2027: 515 accounts seen where 49 were, one WORTH | every Sunday (§10) |
| The feeds — announcements, ETF, positioning, derivatives | the press's lanes | whole on 31.12 | — |
| The incident watch | `watch` | December through the program: eight alerts, six true, TAO's theft in its first minute | its own January beside the replay |
| The units | the usage record's `units` | 31.12: none of 33 stood still | 31 from TZ-112 |
| The run's login, models and CLI | `chain` | every press since 26.12 ran; Opus 5.6 and Sonnet 5.6 the newest; the CLI three builds behind, nothing of ours in them | — |
| The event sources | at their publishers | the Fed's, the ECB's and the BEA's dates of `analyst/calendar.json` agree; the Bank of England's and of Japan's pages did not answer | February |
| The workflows | `chain` | the two that stay on the newest actions, every job passing | the other three go with TZ-112 |
| Work and documents | `chain`, `kit grow` | nothing of ours outside `main` but the rejected TZ-110; four fingerprints equal | this map 49 KB lighter |
