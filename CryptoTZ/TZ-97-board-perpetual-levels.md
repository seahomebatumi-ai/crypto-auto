# TZ-97 — the board's levels are the perpetual's, its funding its true interval, and a frozen price says so

**Contract:** v35 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-97-board-perpetual-levels.md`
**Report:** `CryptoReports/TZ-97-board-perpetual-levels-report.md`
**Class:** branch TZ (contract §8) — it authorises two repository files besides its report.
**Branch:** `claude/tz-97-board-perpetual-levels`
**Host:** any checkout with Python 3.11 or later, `numpy` and `requests` as `bench.yml` installs them, and Node 20 or
later — no step reads a host machine or the network.
**Model:** Sonnet 5.6 · medium, or Sonnet 5.5 where the session's CLI does not offer it — the code is §6's patch,
written and run by the Architect; the session applies it, runs the gate and judges nothing.
**Base:** `main` at `d4b694e` with this delivery's uploads — the map at `2026-12-22-a`; neither of the patch's two
files moves with them, nor with TZ-96.
**Rests on:** the owner's decision of 11.12.2026 that the board prints the perpetual and his order of 22.12.2026, as the
map records them — §3.14 with its consequence 5, §3.11, §10 row «The board's 90-day levels are hourly closes, not the
perpetual's traded extremes»; inv. 5, 9, 11, 12, 20, 40, 48; contract §7b items 1, 2, 4, 7 and 12, §8, §9.
**Previous TZ:** TZ-96, delivered with this one; neither waits for the other.
**Trigger:** `EXECUTE TZ-97`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-22-a.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-22-a.**` |
| direction engine | `### 3.12 Direction engine — veto cascade` |
| catalyst registry | `### 3.15 Catalyst registry` |
| exhaustion measure | `### 3.16 List exhaustion — the day-range measure` |
| analytical engine | `## 11. Analytical engine` |
| squeeze block | `### 3.17 «РИСК ВЫНОСА» — the day's own risk` |
| newest invariant | `74. **A chat is handed off only under a marker` |

| File | Lines | MD5 |
|---|---:|---|
| `index.html` | 3822 | `ce5480a9ffa34239af8ba38937ecaf8c` |
| `main.py` | 518 | `0e3ead8c300d2ee6783303c4bf2fb6b5` |
| `catalysts.json` | 17 | `f9b2dd4a3594134b2b7b603de19075c3` |
| `bench/exhaustion-calibration.txt` | 175 | `3b8730b254467c9df4c0a845a0f3cfb3` |

Files this TZ's gate adds:

| Added file | Lines | MD5 | Required |
|---|---:|---|---|
| `index.html` | 3822 | `ce5480a9ffa34239af8ba38937ecaf8c` | equal — §6's patch is written against these bytes |
| `bench/render_bench.py` | 523 | `bd45e60c44ffcbc5fab2d5c4c73641ec` | equal — the same |

The map itself: 2798 lines, MD5 `cd507f18a9810002cef71c04ee8f6b91` — reported, not enforced.

---

## 1. Goal and scope

**The owner asked on 22.12.2026 whether the calculator works correctly on Binance Futures data and can be trusted.** The
Architect ran the live page in a browser on the perpetuals' own bars: every price, 24-hour range and change of the
thirty coins and BTC equalled the feed, and no coin stood on both sides. Four things did not hold, and this TZ repairs
them. The measurements stand in map §3.14, consequence 5.

1. **The levels.** The 90- and 30-day minimum and maximum, which anchor every stop and every target the page prints,
   are the bot's — extremes of hourly snapshots of a cross-exchange average. The page now reads the perpetual's 90 daily
   bars itself and joins the ticker's own 24 hours. A pair it cannot read keeps the bot's four levels and is named over
   the list; the test that catches a wrong CoinGecko id keeps reading the bot's.
2. **The funding interval.** Nine coins settle every 4 hours, so a rate printed «/8h» and priced at 21 payments showed
   half of what the week costs. The page reads each pair's interval, prints it, and restates the rate per 8 hours for
   the week's cost and the break-even.
3. **A frozen price.** With Binance silent the last price stood on screen under a green dot. A ticker older than 90
   seconds is now said in the header, over the list and on the open board.
4. **The stop on the card.** The plan line ran under the card's right column: at 390 CSS pixels the forecast's price or
   «Vol» was printed over the stop on 15 of 15 cards that carried a plan. The line now keeps the column free.

**No closed function of contract §7b item 1 is edited:** the levels reach them through the metrics object they already
read, and the replay the item asks for is in the map — 285 paired setups over 118 days, six stop-outs avoided, none
added, ΔR +0.008 [−0.020; +0.044], an action changed on 90 of 5 884 verdicts. Ranking, weights, betas, volatility and
the regime do not move.

### Files to Create
None.

### Files to Modify
`index.html`, `bench/render_bench.py`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
Nothing.

### Not touched
`main.py` and the Gist's schema, `tokens[]`, `journal/**` — it runs where `fapi` answers 451 and keeps the bot's levels
(map §3.13) —, `catalysts.json`, every other bench, every workflow, `vps/**`, `analyst/**`, the map, the contract, the
methodology and the kit.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline: the 14 commands of `bench.yml` exit 0; `render_bench: 123 scenarios, 19651 checks, 0 failures` | the Architect's run of the base, equal to the runner's log of TZ-95's merge (map §0) |
| G2 | After it: the 14 exit 0; `render_bench: 123 scenarios, 20414 checks, 0 failures`; every other step's count unchanged — 109 · 130 · 372 · 74 · 255 708 · 3 424 · 774 130 · 24 692 · 24 598 · 19 605 · 220 598 · 40 · 506 | the Architect's runs of the patched tree under Python 3.12 and 3.13; 763 new checks, none removed |
| G3 | The new bench on `main`'s page: exit 1, `123 scenarios, 19695 checks, 44 failures`, the first naming the functions the page lacks | the Architect's run; 22 mutations of the patched page each turned the bench red (§8) |
| G4 | The thirteen closed functions are byte-identical on both pages | V5's count on the Architect's machine |

**The bench's references are the fixture's:** a level is the least low or the greatest high of the bars its stub served,
twice the payments cost twice the money, and the plan line reserves at least what `.reason-line` reserves in the page's
own CSS. Checks 11 to 15 run production's own fetchers on a stub network, so the wiring is what is proved (inv. 48).

---

## 3. Run order

1. **`kit open TZ-97`.** Any FAIL is BLOCKED (contract §4a step 3). An unmerged TZ-96 is reported, not waited for.
2. **Baseline:** the 14 commands of `.github/workflows/bench.yml` in its order, each under `kit log base-NN` — G1.
3. **`kit stage TZ-97`**, then V1–V5 (§4), then a commit with §7's message.
4. Push: `git push -u origin claude/tz-97-board-perpetual-levels`.
5. A pull request titled `TZ-97: the board's levels, funding interval and price age are the perpetual's own`, its body
   naming this TZ — or contract §8's fallback.
6. `kit usage TZ-97`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-97`; the report to
   `main` by `git push origin HEAD:main`; `kit clean TZ-97`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-97` — PASS, the two files of §6's second table at their lines and SHA-256.
- **V2.** Syntax — exit 0:

```
python3 -I EXECUTOR-KIT.py log syntax --sh -- "python3 -m py_compile main.py bench/render_bench.py && python3 -c \"s=open('index.html',encoding='utf-8').read(); a=s.index('<script>')+8; open('/tmp/kit/page.js','w',encoding='utf-8').write(s[a:s.index('</script>',a)])\" && node --check /tmp/kit/page.js"
```

- **V3.** The 14 commands of `bench.yml` in its order, each under `kit log gate-NN` — G2, every count beside its own of G1.
- **V4, the negative control** — the new bench on `main`'s page, G3:

```
python3 -I EXECUTOR-KIT.py log old-page --sh -- "rm -rf /tmp/kit/old && mkdir -p /tmp/kit/old && cp -r bench catalysts.json /tmp/kit/old/ && git show origin/main:index.html > /tmp/kit/old/index.html && cd /tmp/kit/old && python3 bench/render_bench.py"
```

- **V5, the closed functions** — run before the commit, 13 lines, each counting 2:

```
python3 -I EXECUTOR-KIT.py log closed --sh -- 'for f in scoreCandidate momentumScore qualityScore scoreFinish tradeGeometry marketRegime directionVerdict leverageDecision invalidationInfo protectionPlan liqPrice liqTouchProb residual7; do for t in origin/main:index.html :index.html; do git show $t | awk -v f="$f" "\$0 ~ \"^function \" f \"[(]\" {p=1} p {print; n++} p && /^}/ {exit} END {exit !n}" | sha256sum | cut -c1-16; done | sort | uniq -c | sed "s/\$/ $f/"; done'
```

- **V6.** `git status --porcelain --untracked-files=no` after the commit — no line.
- **On the runner:** the push starts `Bench gate`; `## CI Execution` states its conclusion or that it could not be read
  (contract §9).

---

## 5. Parameters

`TICK_STALE_MS` 90 000 — three missed 30-second reads · `LEVEL_BARS` 90 and `LEVEL_BARS_30` 30, daily bars with the day
still forming · `LEVEL_TTL_MS` 1 hour, and `fetchLevels` every 5 minutes asks only the pairs older than that or unread ·
`LEVEL_MAX_AGE_MS` 24 hours, the span the ticker's own range covers — past it a pair falls back to the bot's levels ·
`FUND_H_DEFAULT` 8, for every pair `fundingInfo` does not name; the label reads «8?» until that request has answered.
New requests, all `fapi.binance.com`: `/fapi/v1/klines` 31 an hour at weight 1, `/fapi/v1/fundingInfo` one an hour.
`FUND_PAY_7D` stays 21 and is read by the same two consumers; `scoreFinish` reads the raw rate as before.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-97-board-perpetual-levels.patch` | 37889 | `79bd94d9856aa6d06bd2dbcb81cdcc24edc30bbd659830cbeedde425c13cb2bc` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `index.html` | 4018 | `f7003e7fddf6fdd1828ca63798ff09aeef9d3b8d3f3479dd2b9e727d6d5c97d1` |
| `bench/render_bench.py` | 851 | `e97705774bfeb5274613b39978e5ee76a5d334077b98f96e09c8ebce469083f9` |

---

## 7. Commit Message

```
TZ-97: the board's levels, funding interval and price age are the perpetual's own
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- The 14-step gate on the base and on the patched tree under Python 3.13, and on the patched tree under 3.12: G1 and G2.
- G3, and 22 mutations of the patched page, one at a time, every one red: the bot's low kept; a 31-bar month; the
  ticker's day not joined; the bot's object overwritten; an error answer read as levels; an expired set used; fresh sets
  asked again; an unread pair not named; the mismatch test on the perpetual's levels; 4-hour funding priced at 8, in the
  helper, in the money and in the break-even; either label fixed at 8; the list, the board, the header or the dot silent
  on a frozen price; the threshold moved; BTC's line from the bot; the plan line under the right column; a spot host.
- The page in Chromium at 375, 390 and 430 CSS pixels on the perpetual archive's bars to 21.12.2026 and the live Gist: the
  four levels of all thirty coins and BTC equal the archive's own extremes; hosts asked — `fapi.binance.com`, the Gist
  and the page's own files; no plan line overprinted, against 15 of 15 before at 390; with `fapi` refused or answering
  451 the stamp, the dot, the list and the board say so within two minutes and recover on the first answer; two pairs or
  all refused are named; no page error.
- The VPS programs' selftest on the patched page, with `vps/` at the base and at TZ-96: green, 1208 and 1209 checks —
  the functions and constants they cut from `index.html` by name do not move.
- `kit stage TZ-97` on a fresh clone of this delivery's tree, before and after TZ-96's merge, then V2 to V6 there;
  `kit caps` on this file.
