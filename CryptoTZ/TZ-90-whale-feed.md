# TZ-90 — the whale feed in its own bot, and the paper test's fills in position order

**Contract:** v35 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-90-whale-feed.md`
**Report:** `CryptoReports/TZ-90-whale-feed-report.md`
**Class:** branch TZ (contract §8) — it authorises eight repository files besides its report.
**Branch:** `claude/tz-90-whale-feed`
**Host:** the VPS — C1, R1, R2 and R3 exist only there.
**Model:** Opus 5.5 · xhigh — a credential, a live service and a one-time repair of the paper test's record; the code
is §6's patch, written and run by the Architect, and the session judges each reading against §2.
**Base:** `main` at `517edf4` with this delivery's uploads — the map `2026-12-02-a` and the contract v35; no file the
patch reads moves with them.
**Rests on:** map §10 row «Hyperliquid's large accounts — copied by their twelve-month record; the owner's assistant's
proposal of 16.10.2026» and the standing decision «The tracked whales are the owner's»; contract §2 row «VPS
programs», §7 item 6, §7b items 2 and 15, §8; inv. 21, 38, 54, 55 and 73.
**Previous TZ:** TZ-89, merged at `68efe41`.
**Trigger:** `EXECUTE TZ-90`, and under it the one line `COPY_BOT_TOKEN=<value>`, the copy bot's token — the only
credential this TZ names (item 6). Owner precondition, stated in the report as held or not: the Boss sent `/start` to
his copy bot before the trigger.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-02-a.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-02-a.**` |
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
| `vps/paper.py` | 1967 | `f6970999e177fae27bfa78ef9d252b17` | equal — §6's patch is written against these bytes |
| `vps/common.py` | 413 | `e76a3c821ba192b9af7f179e67953784` | equal — the same |
| `vps/selftest.py` | 6351 | `fb9cf649b8e52ea0f117131b89c116bf` | equal — the same |
| `vps/install.sh` | 336 | `6abc43fb0ba6620a123cf732ef761466` | equal — the same |
| `vps/manifest` | 13 | `222de583ad681146ae84ea16223f44a5` | equal — the same |
| `vps/units/crypto-paper.service` | 30 | `082a64f8f3a11ca4d4fab6a3974a97e8` | equal — the same |

The map itself: 2781 lines, MD5 `97024afa68de1be42020e4e83ebf8f2f` — reported, not enforced.

---

## 1. Goal and scope

**The owner's decision of 02.12.2026** (the map's row and standing decision above): every action of the tracked
whales reaches him within seconds through his second bot, with a panel per whale and one for the test, and the paper
test's record is repaired. Three parts, one patch:

- **The fill order — `vps/paper.py`.** Hyperliquid lists the fills of one sweep, one millisecond, by trade id, not in
  the order the position moved; read so, a sweep through zero writes `lost` and drops its episode — 2 pick and 357
  null episodes in 46 days, whale 2's BTC flip of 23.11.2026 among them (map §10, measured 02.12.2026).
  `in_position_order()` chains one coin's fills of one millisecond by `startPosition`, the position before the group
  choosing the head where it is known; `iter_fills()` yields that order and holds a full page's last millisecond back
  for the next page. The selection's reading keeps trade-id order (`position_order=False`), the rule as T0 applied it.
- **The restore — `vps/paper.py`, once.** On the recorder's first loop after the merge, every account with a `lost`
  count and at most `RESTORE_FILLS_MAX` counted fills is replayed in position order from its join to its last poll.
  An account whose replay reads every fill the recorder counted gets the closed episodes the record lacks into
  `state["closed"]` — written into the next episode file and booked as any other, `restored: true`, no
  `seen_open_ms` — and its open ones followed; an account replayed in part is left as recorded, so no account is
  copied two ways. `analyst/paper/restore.json` records every account's plan, applied or not; nothing written is
  reopened, and the polls resume from their cursors. `--restore-plan` prints the same plan and writes nothing. The
  verdict gains `null_values`, deciding nothing.
- **The feed — `vps/whales.py` and `crypto-whales.service`.** No model, no exchange key: Hyperliquid's stream
  (`userFills`, `clearinghouseState`, `userNonFundingLedgerUpdates`) for the picks the recorder's view names, and each
  action on a coin `perpetuals.json` lists sent through the copy bot — open, add, trim, close, flip, liquidation, an
  isolated margin moved, the account's money moved — one message an action, growing while its fills follow; the
  owner's buttons answer with a panel per whale and one for the test; the test's notices delivered. The recorder no
  longer alerts: `alert_open`, `alert_close`, `copy_text`, `read_whale` and their texts leave `paper.py` (TZ-78's
  exit reading moves to `whales.exits()` with its fixture); its notices go to the copy spool's outbox and its picks'
  view beside them.

### Files to Create
`vps/whales.py`, `vps/units/crypto-whales.service`.

### Files to Modify
`vps/paper.py`, `vps/common.py`, `vps/selftest.py`, `vps/install.sh`, `vps/manifest`,
`vps/units/crypto-paper.service` — by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
C1 writes `/etc/crypto-auto/credentials/copy-bot-token` from the trigger's line (item 6). R1 writes
`/etc/crypto-auto/credentials/copy-owner-chat-id` through `whales.py --bind`, which sends the owner one confirmation.
R2 and R3 read; R3 reads the recorder's state and records as `cryptopaper` and writes nothing. Scratch directory
`/var/lib/crypto-tz90`, removed after R3; transient units only, `--wait --collect`. No persistent unit, timer or
service is started, stopped, enabled or installed (item 15): the deployer installs the merge — `install.sh` makes the
copy spool, enables `crypto-whales.service` and restarts the recorder, whose first loop runs the restore. Nothing under
`/var/lib/cryptopaper/`, `/var/lib/crypto-auto/` or `/var/spool/crypto-auto/` is written.

### Not touched
The map, the contract, the methodology, the kit, `index.html`, `main.py`, `catalysts.json`, the benches, every
workflow, `vps/bot.py` and every other file of `vps/` and `analyst/`.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline: `selftest: sections 36 checks 1151 failed 0 empty 0` | TZ-89's G2; the Architect's run of `517edf4` |
| G2 | After it: `selftest: sections 38 checks 1185 failed 0 empty 0` — `section W: checks 173`, `section AB: checks 144`, `section AK: checks 22`, `section AL: checks 44`, each `failed 0`, and every other section's line equal to G1's log | the Architect's runs of the patched tree under Python 3.11, 3.12 and 3.13 (§8): W loses TZ-78's 32 alert checks and gains one on `null_values`, AB loses the one on the copy line |
| G3 | C1: the file `600 root root`, no newline, `format_ok=yes` against `^[0-9]{8,10}:[A-Za-z0-9_-]{35}$` | Telegram's token form; TZ-54's C2 on the first bot's token, length 46 |
| G4 | R1 exits 0: `bind: getme=ok username=<bot> updates=<n> start_chats=1 bound=yes confirm_sent=yes`, the binding `600 root root` | TZ-54's C4, the same steps on the first bot |
| G5 | R2 exits 0: a line per pick `answered=3 snapshot_fills=<n> states=<n>` with `states` at least 1, and `whales=2 … maxrss_kib=<under 131 072> PASS` | the Architect's session 02.12.2026: the three subscriptions answered for both picks, a state every 5 s; the patched feed for 75 s on the live stream, 32 states and no message but the welcome |
| G6 | R3 exits 0; its line `restore-plan 0x8fc7…b0f7 role=pick lost=2 complete=yes` with `closed=1 open=1 differ=0` — `closed=2 open=0` if whale 2 has closed that BTC short since — and no line for `0xa5fd…15ff` | the Architect's replay of both picks' public fills from 17.10.2026 in position order: 3 914 and 1 177 fills, day by day equal to the recorder's `fills` of 46 written days, no episode lost; whale 2's BTC long of 23.11.2026 14:04:49Z closed by the 19:18:13Z sweep and its short opened; the recorder's record of 23.11.2026 counts that pick 2 `lost` |
| G7 | R3's other lines register nothing; **the reading:** which null accounts the replay reads whole, and what it would restore | a reading: the plan's first run on the recorder's own state |

**An R1 that exits 3 is PARTIAL:** the one unblocking act is the owner's `/start` to his copy bot, said in the first
line of the closing message, and R2 and R3 still run; the deployer cannot start the feed without the binding. **An R2 or
R3 that exits otherwise is stated with its log and does not stop the push:** the code is right and the host is the
question, which the audit answers.

---

## 3. Run order

1. **`kit open TZ-90`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **C1 — the credential (item 6):** one command writes the trigger's value to
   `/etc/crypto-auto/credentials/copy-bot-token`, `0600 root:root`, no trailing newline, printing nothing; then one
   printing counts only — `stat -c '%a %U %G %s'` and the format check's `format_ok=… length=…` — G3.
4. **`kit stage TZ-90`**, then V1–V4 (§4), then a commit with §7's message — local, not yet pushed.
5. **R1–R3** from a copy of the branch's `vps/`, from the repository root, as written:

```
rm -rf -- /var/lib/crypto-tz90 && install -d -m 0755 /var/lib/crypto-tz90 && git archive HEAD vps | tar -x -C /var/lib/crypto-tz90 && chmod -R a+rX /var/lib/crypto-tz90
kit log whales-bind -- systemd-run --wait --collect --pipe --unit=crypto-tz90-bind -p LoadCredential=copy-bot-token:/etc/crypto-auto/credentials/copy-bot-token -p Environment=PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /var/lib/crypto-tz90/vps/whales.py --bind
stat -c '%a %U %G %n' /etc/crypto-auto/credentials/copy-owner-chat-id
kit log whales-probe -- systemd-run --wait --collect --pipe --unit=crypto-tz90-probe -p User=cryptoauto -p Group=cryptoauto -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p NoNewPrivileges=yes -p CapabilityBoundingSet= -p MemoryAccounting=yes -p MemoryMax=128M -p RuntimeMaxSec=300 -p Environment=PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /var/lib/crypto-tz90/vps/whales.py --probe 60
kit log restore-plan -- systemd-run --wait --collect --pipe --unit=crypto-tz90-plan -p User=cryptopaper -p Group=cryptopaper -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p NoNewPrivileges=yes -p CapabilityBoundingSet= -p MemoryAccounting=yes -p MemoryMax=128M -p RuntimeMaxSec=2700 -p Environment=PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /var/lib/crypto-tz90/vps/paper.py --restore-plan --state-dir /var/lib/cryptopaper --tree /var/lib/cryptopaper/crypto-auto
rm -rf -- /var/lib/crypto-tz90
```

6. Push: `git push -u origin claude/tz-90-whale-feed`.
7. A pull request titled `TZ-90: vps — the whale feed in its own bot, and the paper test's fills in position order`,
   its body naming this TZ — or contract §8's fallback.
8. `kit usage TZ-90` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-90`;
   the report to `main` by `git push origin HEAD:main`; `kit clean TZ-90`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-90` — PASS, the eight files of §6's second table at their lines and SHA-256.
- **V2.** `kit log pycompile -- python3 -m py_compile vps/paper.py vps/common.py vps/whales.py vps/selftest.py` — exit 0.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then `kit log sections --sh -- "diff <(grep
  '^section ' /tmp/kit/selftest-base.log | grep -v -E '^section (W|AB):') <(grep '^section ' /tmp/kit/selftest.log |
  grep -v -E '^section (W|AB|AK|AL):')"` — exit 0, no line.
- **V4.** `kit log units -- systemd-analyze verify vps/units/crypto-whales.service vps/units/crypto-paper.service` and
  `bash -n vps/install.sh` — exit 0 each.
- **V5.** C1 — G3. **V6.** R1 — G4. **V7.** R2 — G5. **V8.** R3 — G6 and G7.
- **V9.** `kit units` — PASS: no transient unit left; the scratch directory absent; `git status --porcelain
  --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).

---

## 5. Parameters

**`vps/whales.py`:** `BURST_GAP_S` 60 and `BURST_MAX_S` 900 — one coin's executions no further apart join one message,
sent at once and edited (measured 02.12.2026: whale 1's 870 orders of 30 days fall into 123 such messages, whale 2's
58 into 36), an execution being one coin's fills of one millisecond in `paper.in_position_order`; a close, a flip and
a liquidation always open a message of their own · `EDIT_EVERY_S` 3, a growing message's position frozen at the first
state after its last fill · `WEIGHT_PER_MIN` 120, the recorder holding 600 of the documented 1 200 · `PING_S` 30,
`STALE_S` 90 · `LATE_S` 120 and `CATCHUP_MAX_S` 21 600: after a restart or a reconnect the fills after the persisted
cursor and its trade ids, each told late · `MARGIN_MIN_USD` 100 and `MARGIN_MIN_SHARE` 0.02: an isolated position's
margin moved is its `rawUsd` change plus its `cumFunding.sinceOpen` change between two states of one size with no fill
(measured 02.12.2026 at 18:00Z: funding moved the two by one amount, opposite) · `MONEY_MIN_USD` 1 000 over `deposit`,
`withdraw`, `accountClassTransfer`, `subAccountTransfer`, `vaultDeposit` and `vaultWithdraw` (the ledger's types read
02.12.2026 on 32 accounts) · `TOP_ROWS` 5, `REST_ROWS` 40, `TEXT_SAFE` 4 000, `LIQ_SHOWN` 0.5 · `VIEW_EVERY_S` 30,
`MAX_AGE_S` 600 · `/var/lib/crypto-auto/whales.json` and `whales-offset`; symbols from `perpetuals.json`, else the
selection's · credentials `copy-bot-token` and `copy-owner-chat-id` · every text in the texts block as `\uXXXX`
escapes, the file ASCII.
**`vps/paper.py`:** `RESTORE_FILLS_MAX` 9 000, under the info API's documented 10 000 latest fills ·
`PLAN_WEIGHT_PER_MIN` 200 · `restore.json` `{v, k, at, at_ms, fp, accounts: {addr: {role, lost, complete, applied,
differ, first, closed: [[coin, t_open, t_close]], open: [[coin, t_open]]}}}` · the view `{v, follow_from_ms,
window_end_ms, cap_ms, episodes_min, window, cut, verdict, picks: [{address, rank, join_ms, booked, open: [[coin, side,
t_open]]}], written_ms}`, written `0640` on change and every 300 s · `verdict.json`'s `null_values`
`{"1800/stop": {addr: net}, "7200/stop": {addr: net}}`.
**`vps/common.py`:** `COPY_DIR` `/var/spool/crypto-auto/copy`, `COPY_OUTBOX` its `outbox`, `COPY_VIEW` its
`view.json`, `COPY_OWNER_BINDING` `/etc/crypto-auto/credentials/copy-owner-chat-id`.
**Units:** `crypto-whales.service` as `cryptoauto`, both copy credentials, `ReadWritePaths=/var/spool/crypto-auto/copy
/var/lib/crypto-auto`, `MemoryMax=128M`; `crypto-paper.service` writes `/var/lib/cryptopaper
/var/spool/crypto-auto/copy` and no longer the first bot's outbox; `install.sh` makes the copy spool and its outbox
`2770 cryptoauto:cryptoauto`; the manifest lists `crypto-whales.service`.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-90-whale-feed.patch` | 195395 | `226d00574fe16761c169525366a0c54b7970ec264787c73f12df8e3cb09038c6` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/common.py` | 417 | `6736eb96006fdcd8047a4792cad63293cd2354aad7876e7fe4f547c7af77073b` |
| `vps/install.sh` | 338 | `d7ad8bc706b4521d66e1491dc23cdb8c604632d55e9e8af49030f4d3e9592696` |
| `vps/manifest` | 14 | `5cbe6b84a4e01663f6372896367b368ec292922d38a411ebfc0bdda75647e22e` |
| `vps/paper.py` | 1986 | `05a258297671f3af6ba68d12b088e7d00fc2ca115a84f33291ea254776e04317` |
| `vps/selftest.py` | 6724 | `7986fb2e6f2a0cdbd98c85cf1d4967ede80f8dbdd91976abe4d147fc3998f23c` |
| `vps/units/crypto-paper.service` | 30 | `03d62bdf97c8b760e278d5dd939d5bbc35b2dfbedf8953634c41c6fdbea17f93` |
| `vps/units/crypto-whales.service` | 27 | `1644db62f3010638ec59751f52e043f5957cd65ebf0b701cc31db52973c35e18` |
| `vps/whales.py` | 1401 | `679cd2df3c20c8bfe7389b8903a5a77f8baa20264b18cd0464f781311e959ac6` |

---

## 7. Commit Message

```
TZ-90: vps — the whale feed in its own bot, and the paper test's fills in position order
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- The selftest of `517edf4`: G1. Of the patched tree under Python 3.11, 3.12 and 3.13: G2, each section's line as G2
  states it; `pyflakes` on the four Python files: no line.
- `kit stage TZ-90` on a fresh clone of `517edf4` with this delivery committed to a local origin: PASS, the eight
  result files equal to §6; V2–V4 there.
- `kit caps` on this file: within 20 000 bytes; `kit grow` on the map (344 695 → 336 003 bytes) and the contract
  (52 020 → 51 992): PASS.
- The live stream from the Architect's session: the three subscriptions answered for both picks, a state every 5 s,
  the funding of 18:00Z moving `rawUsd` and `cumFunding.sinceOpen` by one amount; the patched feed for 75 s against
  it — the welcome, 32 states, no other message, the panel rendered from live positions.
- The replay behind G6, and four null accounts' days with `lost` replayed in position order: `lost` 3, 7, 2 and 6 by
  trade id, 0 in position order.
- An independent review of the patch: one blocker — a fill at the catch-up's cursor told again after a restart — and
  four should-fix findings — an incomplete replay applied, the polls' clock after the restore, a partial
  liquidation's result, an edit per state — each repaired and held by a check of AK or AL.
