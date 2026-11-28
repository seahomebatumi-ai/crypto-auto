# TZ-88 — the press through curl, every positioning coin, the picks' positions, and the liquidation collector

**Contract:** v34 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-88-press-whales-liquidations.md`
**Report:** `CryptoReports/TZ-88-press-whales-liquidations-report.md`
**Class:** branch TZ (contract §8) — it authorises five repository files besides its report.
**Branch:** `claude/tz-88-press-whales-liquidations`
**Host:** the VPS — R1 and R2 exist only there.
**Model:** Sonnet 5.5 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs
the checks, takes two readings with transient units, and judges nothing.
**Base:** `main` at `d2514f7` with this delivery's uploads — the map `2026-11-28-b`; no file the patch reads moves with
them.
**Rests on:** map §10 rows «Liquidations reach the answer from OKX alone», «The positions block names no coin», «The
tracked whales do not reach the answer», «The run spends its account on reading» and «Hyperliquid's large accounts»,
and §11's records outside the tree; contract §2 row «VPS programs», §8, §7 items 6 and 14 and §7b item 15; inv. 21,
38, 54, 55 and 73.
**Previous TZ:** TZ-87, merged at `ace1d03`.
**Trigger:** `EXECUTE TZ-88`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-11-28-b.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-11-28-b.**` |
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
| `vps/press.py` | 1964 | `7591ccf4c602e859dff8d0374cd0216d` | equal — §6's patch is written against these bytes |
| `vps/selftest.py` | 5707 | `ba0256b9e5bc7ffb5e5398f08fb32557` | equal — the same |
| `vps/manifest` | 12 | `fb827b9c7edfa2213c50bd196da6c41e` | equal — the same |

The map itself: 2777 lines, MD5 `c9f7db98720d359e4dac59606938fd21` — reported, not enforced.

---

## 1. Goal and scope

**Step (2) of the build order in map §10, the half the audit of 27.11.2026 held `2026-11-27-a` on:** the press's
derivatives block read no OKX and its positions block named no coin; the copy-trading test's accounts reached no
answer; Binance's and Bybit's liquidations have no keyless history to read. This TZ ships the code; the methodology
that prints it is `2026-11-27-b`, written after this TZ's audit and the first press after its merge. **Shadow mode
holds: nothing the session runs calls the press.**

- **`vps/press.py`** — every read through the host's `curl -sS -L -m 20`, the client every channel was measured in
  (methodology §6a), a POST adding only the one header a JSON API needs. `ПОЗИЦИИ` names each crowd side's coins in
  brackets and every coin a side the large players build, by turnover. A new lane, `whales`: each pick of the
  copy-trading test — the selection's and every rescan's added ones, read from `analyst/paper/`; never a null account —
  asked for its `clearinghouseState`, its positions on the list's and the book's coins printed as `КИТЫ` lines: coin,
  side, entry, the leverage where the answer carries it (`paper.leverage_in`), value, share and the frozen price's
  distance from the entry. The liquidations: the record of `vps/liq.py` first, summed over the 24 hours before the
  freeze with `liq.window()`, and OKX's pages where the record does not cover OKX; a venue counts where its covered
  hours print 24.0, and the row names the counted venues when fewer than three. Every lane short of its whole is
  named on the brief's second line — the deriv lane of 27.11.2026 read «binance,bybit» and the line said «none».
- **`vps/liq.py`**, new — the BTC perpetual's liquidation streams of Binance, Bybit and OKX through Ubuntu's
  `python3-websocket`, as `vps/announce.py` uses it: one-minute buckets and the spans each stream was live, 25 hours,
  written `0640` to `/var/lib/crypto-auto/deriv.json` each minute and carried over a restart. No model, no
  credential, no message. A handshake answered 403, 418, 429 or 451, or a subscription refused, ends that venue until
  the next restart; anything else reconnects at 5 s doubling to 300 s.
- **`vps/units/crypto-liq.service`**, new, and its line in **`vps/manifest`**: the deployer installs and starts it with
  the merge (item 15).
- **`vps/selftest.py`** — section AF's press calls read no host file and its fixture knows the crowd's short side;
  sections AH, the collector, and AI, the press's new lanes, added.

### Files to Create
`vps/liq.py`, `vps/units/crypto-liq.service`, by §6's patch.

### Files to Modify
`vps/press.py`, `vps/selftest.py`, `vps/manifest`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
R1's scratch tree `/var/lib/cryptorun/tz88-r1` and R2's `/var/lib/crypto-tz88-r2`, each removed after its reading,
and their two transient units, `--wait --collect`. No persistent unit, timer or service is started, enabled or
installed (item 15): the deployer installs the merge. No file under `/var/lib/crypto-auto/`, `/var/spool/crypto-auto/`
or the run's clone `/var/lib/cryptorun/crypto-auto` is written or removed.

### Not touched
The methodology, the map, the contract, the kit, every other file of `analyst/` and `vps/` — `paper.py`, `run.py`,
`book.py`, `common.py`, `install.sh` and the other units among them —, `index.html`, `main.py`, `catalysts.json`, the
benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline: `selftest: sections 33 checks 1078 failed 0 empty 0` | TZ-87's report, its V3 on this host; the Architect's run of `d2514f7` |
| G2 | After it: `selftest: sections 35 checks 1133 failed 0 empty 0` — `section AH: checks 32 failed 0`, `section AI: checks 23 failed 0` — and every other section's line equal to G1's log, AF's 153 among them | the Architect's runs of the patched tree under Python 3.11, 3.12 and 3.13 with the methodology at `main`'s `2026-11-26-c`; 36 of 37 mutations of the patched code turned it red, the 37th equivalent (§8) |
| G3 | R1 exits 0 under the run unit's own `MemoryMax` and `MemorySwapMax`, inside 600 s, and prints one `press:` line | TZ-87's R1 on this host — exit 0 in 14.4 s, 183 reads — and the patch adding one POST a pick and one file read |
| G4 | R1's lanes register nothing; **the reading this TZ is for:** whether `deriv=` and `liq=` name `okx`, and `whales=` reads `ok_2/2` | 27.11.2026: OKX refused the press's Python client and answered the hunter's `curl` from this host minutes later (map §10) |
| G5 | R2 exits 0 at `--minutes 10` under `MemoryMax=128M`, its closing line names the three venues and a `maxrss_kib` under 131 072, and its record parses | the Architect's runs under `websocket-client` 1.7.0 — the version of Ubuntu 24.04's `python3-websocket` — and Python 3.12: 22 388 to 23 016 KiB resident with three live streams, 25 820 KiB at a full 25-hour record of 162 616 bytes |
| G6 | R2's venue states — live, refused with its status, down with its error —, connects, events and spans register nothing | a reading: the streams' first measurement from this host |

**An R1 or R2 that exits otherwise is stated with its log and does not stop the push:** the code is right and the
host is the question, which the audit answers.

---

## 3. Run order

1. **`kit open TZ-88`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **`kit stage TZ-88`**, then V1–V4 (§4), then a commit with §7's message — local, not yet pushed.
4. **R1, then R2**, below, when `systemctl is-active crypto-run.service` prints `inactive`: a run in progress is
   waited for, a minute at a time and at most thirty, and R1 skipped and said after that; R2 needs no wait.
5. Push: `git push -u origin claude/tz-88-press-whales-liquidations`.
6. A pull request titled `TZ-88: vps — the press through curl, every positioning coin, the picks' positions and the
   liquidation collector`, its body naming this TZ — or contract §8's fallback.
7. `kit usage TZ-88` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-88`;
   the report to `main` by `git push origin HEAD:main`; `kit clean TZ-88`; the closing message.

**R1 — one press as the run unit's user, in its sandbox and under its ceilings, on a scratch tree of the branch with
the newest payload `main` holds.** From the repository root on the branch, as written — the brief read is the newest
file of the scratch tree's `analyst/press/`, the one R1 wrote; the report carries both logs by name and SHA-256:

```
rm -rf -- /var/lib/cryptorun/tz88-r1 && install -d -m 0700 -o cryptorun -g cryptorun /var/lib/cryptorun/tz88-r1
git fetch -q origin main && git archive HEAD analyst journal/data vps index.html main.py catalysts.json ANALYST-INSTRUCTIONS.md | tar -x -C /var/lib/cryptorun/tz88-r1 && git show origin/main:analyst/live.json > /var/lib/cryptorun/tz88-r1/analyst/live.json && chown -R cryptorun:cryptorun /var/lib/cryptorun/tz88-r1
kit log press-r1 -- systemd-run --wait --collect --pipe --unit=crypto-tz88-press -p User=cryptorun -p Group=cryptorun -p SupplementaryGroups=cryptoauto -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p NoNewPrivileges=yes -p ReadWritePaths=/var/lib/cryptorun -p MemoryAccounting=yes -p MemoryMax=$(systemctl show -P MemoryMax crypto-run.service) -p MemorySwapMax=$(systemctl show -P MemorySwapMax crypto-run.service) -p RuntimeMaxSec=600 -p Environment=HOME=/var/lib/cryptorun -p Environment=PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /var/lib/cryptorun/tz88-r1/vps/press.py --tree /var/lib/cryptorun/tz88-r1
kit log press-r1-brief --tail 60 --sh -- "sed -n '1,2p;/^## ДЕРИВАТИВЫ/,/^## CARDS/p' \$(ls -t /var/lib/cryptorun/tz88-r1/analyst/press/*.md | head -n 1)"
rm -rf -- /var/lib/cryptorun/tz88-r1
```

**R2 — the collector for ten minutes as `crypto-liq.service` will run it, its record in a scratch directory.**

```
rm -rf -- /var/lib/crypto-tz88-r2 && install -d -m 0700 -o cryptoauto -g cryptoauto /var/lib/crypto-tz88-r2 && git archive HEAD vps | tar -x -C /var/lib/crypto-tz88-r2 && chown -R cryptoauto:cryptoauto /var/lib/crypto-tz88-r2
kit log liq-r2 -- systemd-run --wait --collect --pipe --unit=crypto-tz88-liq -p User=cryptoauto -p Group=cryptoauto -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p NoNewPrivileges=yes -p CapabilityBoundingSet= -p ReadWritePaths=/var/lib/crypto-tz88-r2 -p MemoryAccounting=yes -p MemoryMax=128M -p RuntimeMaxSec=900 -p Environment=PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /var/lib/crypto-tz88-r2/vps/liq.py --out /var/lib/crypto-tz88-r2/deriv.json --minutes 10
kit log liq-r2-record -- python3 -m json.tool /var/lib/crypto-tz88-r2/deriv.json
rm -rf -- /var/lib/crypto-tz88-r2
```

---

## 4. Validation

- **V1.** `kit stage TZ-88` — PASS, the five files of §6's second table at their lines and SHA-256.
- **V2.** `kit log pycompile -- python3 -m py_compile vps/liq.py vps/press.py vps/selftest.py` — exit 0.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then `kit log sections --sh -- "diff <(grep
  '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log | grep -v '^section A[HI]:')"` —
  exit 0, no line.
- **V4.** `kit log unit --sh -- "systemd-analyze verify vps/units/crypto-liq.service && git diff --cached --numstat --
  vps/manifest && git diff --cached -U0 -- vps/manifest | grep -c '^+crypto-liq.service$'"` — exit 0, `1 0` and `1`.
- **V5.** R1 — G3 and G4.
- **V6.** R2 — G5 and G6.
- **V7.** `kit units` — PASS: no transient unit left; `git status --porcelain --untracked-files=no` after the commit —
  no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).

---

## 5. Parameters

The press: `curl -sS -L -m 20 -o - -w "\n%{http_code}"`, a POST adding `-H "Content-Type: application/json"
--data-binary @-`; curl's own failure raises and is never an answer · `HOLD_CODES = (403, 418, 429, 451)`, now
`liq.py`'s and read by the press · the liquidations' record `/var/lib/crypto-auto/deriv.json`; OKX's pages behind it
as before · `https://api.hyperliquid.xyz/info`, `clearinghouseState`, one POST a pick · lanes `deriv`, `liq` and
`whales` begin `ok` only with every venue or pick read · the record gains `whales` and `blocks.whales`, and `deriv.liq`
reads `venues`, `counted`, `long`, `short`. The collector: Binance `wss://fstream.binance.com/market/ws/btcusdt@forceOrder`
— the routed endpoint since the legacy URLs closed 23.04.2026 —, Bybit `wss://stream.bybit.com/v5/public/linear` topic
`allLiquidation.BTCUSDT`, OKX `wss://ws.okx.com:8443/ws/v5/public` channel `liquidation-orders` of SWAP, instrument
`BTC-USDT-SWAP` · `RETAIN_H = 25`, `WRITE_S = 60`, `PING_S = 20`, `LIVE_S = 60`, `FIRST_S = 5`, `MAX_S = 300`,
`REFRESH_S` 23.5 h for Binance's 24-hour connections, `OKX_CT = 0.01` · the record: `v` 1, `k` `deriv`, `ts`,
`symbol`, `venues` — per venue `url`, `state`, `status`, `error`, `connects`, `spans`, `buckets` of `[minute, long,
short, n]` and `h24` · the unit: `Type=exec`, `cryptoauto`, `Restart=always`, `RestartSec=60`, the sandbox of the
host's small services, `ReadWritePaths=/var/lib/crypto-auto`, `MemoryMax=128M` — `crypto-announce.service`'s, the
host's other websocket service —, `Nice=5`, `WantedBy=multi-user.target`.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-88-press-whales-liquidations.patch` | 88500 | `f655d09461dfa9b52b6d1cb315deaa017c1be2e941ab382667d51d6bd48dcaf4` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/liq.py` | 389 | `af9871c7806fd1fc08f20b2c8d9f85e0244ecff89fbd3f33cacfa0b477f35f30` |
| `vps/press.py` | 2141 | `0a7866e3430b2b2016a15bfee5efae2a35344bb8e1c64cc565c9f5df4c8329b1` |
| `vps/selftest.py` | 6197 | `13814136044d5f97fc453eb7f010e3ca1abb6c37d1105e825e134f080fecf26c` |
| `vps/units/crypto-liq.service` | 25 | `455e098f1a630a430ac1ead31a7270bfc61b92223ef7fffdf6b4d4d68a89869e` |
| `vps/manifest` | 13 | `d9de7e5ea291b70491458fcd46d38043d950131b0eafc9d98d1c5ad915a100c1` |

---

## 7. Commit Message

```
TZ-88: vps — the press through curl, every positioning coin, the picks' positions and the liquidation collector
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- `kit caps` on this file — within 20 000 bytes.
- On a fresh clone of `main` at `d2514f7` with this delivery's uploads committed to a local origin: `kit open TZ-88`
  PASS and `kit stage TZ-88` PASS; §4's V2–V4 run there as written; G1 and G2 measured under Python 3.11, 3.12 and
  3.13.
- Thirty-seven mutations of the patched `vps/liq.py` and `vps/press.py` — among them each venue's side, OKX's contract
  size and instrument, the window's clipping and retention, a span ending at the silence, a refusal retried, the
  delays, the heartbeat, the carried record, the record's mode, curl's form and failure, the 24.0 hours, OKX's pages
  behind the record, the cap of three coins, the crowd's brackets, a null account read, a coin outside the list and
  the book, the lanes — 36 turned the selftest red; the 37th, the window's last minute, is equivalent on
  minute-aligned bounds.
- `vps/liq.py` against a local stand-in of the three venues under `websocket-client` 1.7.0: subscribed and bucketed on
  each, a 451 handshake asked nothing more, a silent stream dead at `LIVE_S` and reconnected, a venue closing every two
  seconds reconnected, the record carried over a restart.
- `kit grow` on the map against the file it replaces — PASS.
