# TZ-110 — a whale's TWAP orders and his whole account: read by the copy test and told by his bot

**Contract:** v39 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-110-whale-orders.md`
**Report:** `CryptoReports/TZ-110-whale-orders-report.md`
**Class:** branch TZ (contract §8) — it authorises three repository files besides its report.
**Branch:** `claude/tz-110-whale-orders`
**Host:** the VPS — R1 and R2 exist only there.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs the
checks and two fixed readings, and judges nothing.
**Base:** `main` after this delivery's uploads; `vps/` as `4c7a096` left it, and nothing of these uploads touches it.
**Rests on:** map §10 rows «Hyperliquid's large accounts — copied by their twelve-month record; the owner's assistant's
proposal of 16.10.2026» and «Which whales to follow», the standing decision «The tracked whales are the owner's»; inv. 21,
38, 49, 51 and 73; contract §7 items 6, 10 and 14, §7b items 2, 12 and 15, §8, §9.
**Previous TZ:** TZ-109, merged at `4c7a096`.
**Trigger:** `EXECUTE TZ-110`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2027-01-01-a.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2027-01-01-a.**` |
| direction engine | `### 3.12 Direction engine — veto cascade` |
| catalyst registry | `### 3.15 Catalyst registry` |
| exhaustion measure | `### 3.16 List exhaustion — the day-range measure` |
| analytical engine | `## 11. Analytical engine` |
| squeeze block | `### 3.17 «РИСК ВЫНОСА» — the day's own risk` |
| newest invariant | `74. **A chat is handed off only under a marker` |

| File | Lines | MD5 |
|---|---:|---|
| `index.html` | 4225 | `babd6bf61e881a4862b636e9e5f67d16` |
| `main.py` | 518 | `0e3ead8c300d2ee6783303c4bf2fb6b5` |
| `catalysts.json` | 17 | `f9b2dd4a3594134b2b7b603de19075c3` |
| `bench/exhaustion-calibration.txt` | 175 | `3b8730b254467c9df4c0a845a0f3cfb3` |

Files this TZ's gate adds:

| Added file | Lines | MD5 | Required |
|---|---:|---|---|
| `vps/paper.py` | 1986 | `0ac2c1550333e7e85cd799c03dce9ab1` | equal — §6's patch is written against these bytes |
| `vps/whales.py` | 1656 | `86c6687523231ca120cc0dcb685f0f84` | equal — the same |
| `vps/selftest.py` | 9783 | `d304fc930601f45c83f838430fa57427` | equal — the same |

The map itself: 2760 lines, MD5 `63437e25df5a9dd63db82c54ebb05f8a` — reported, not enforced.

---

## 1. Goal and scope

The rows of map §10 the header names say what each defect was and what it cost. What §6's patch makes of them:

- **TWAP orders — `vps/paper.py`.** Hyperliquid keeps an order executed in parts out of `userFillsByTime`, in
  `userTwapSliceFillsByTime`. `iter_fills()` reads the two side by side in the position's order; a poll reads both to
  `MERGE_LAG_S` ago; a day's head counts slices apart (`twaps`). The selection's reading stays the plain fills alone, the rule
  as T0 applied it.
- **Float noise — `position_before()`.** The API prints some `startPosition` as 1812457.8999999999; read as it stands such a
  position is never flat. It is read at the finest size step.
- **The restore — once per account, one a turn of the loop, the picks first.** An account is replayed over both answers from
  its join to its last poll and gets the closed episodes its record lacks only where the replay is whole: every plain fill the
  recorder counted, no step of a position without its fill, no TWAP order without its slices. They are written into the next
  episode file and booked as any other; nothing written is reopened. `analyst/paper/restore-twap.json` records every
  account's plan, applied or not. TZ-90's own restore, done, leaves the code.
- **The feed — `vps/whales.py`.** It follows a whale's TWAP orders from two more channels: one message an order, its plan in
  it, brought up to date once a minute. It shows his whole account: a unified account's futures state is its margin alone.
  Once an hour it reads his result and deepest fall since he is followed, shown in his panel, and reads the test's rule on a
  pick again, telling when he stops passing it or passes again. It follows the whales `analyst/owner.json` names under
  `whales`, each marked a candidate, with no word of the test or its rule.

### Files to Create
None.

### Files to Modify
`vps/paper.py`, `vps/whales.py`, `vps/selftest.py` — by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
R1 and R2, which read: R1 the exchange's public stream as `cryptoauto`, R2 the recorder's state and records as `cryptopaper`.
Scratch directory `/var/lib/crypto-tz110`, removed after R2; transient units only, `--wait --collect`. No persistent unit is
started, stopped, enabled or installed (item 15): the deployer installs the merge and restarts both services. Nothing under
`/var/lib/cryptopaper/`, `/var/lib/crypto-auto/` or `/var/spool/crypto-auto/` is written, and no message is sent.

### Not touched
`index.html`, `main.py`, `catalysts.json`, the benches, every workflow, `analyst/**`, every other file of `vps/`, the map, the
contract, the methodology, the kit and `ARCHITECT-PROOF.py`.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline, exit 0: `selftest: sections 46 checks 1817 failed 0 empty 0` | TZ-109's G2; the Architect's run of `4c7a096`'s `vps/` |
| G2 | After it, exit 0: `selftest: sections 46 checks 1857 failed 0 empty 0`, then `install: test passed`; `section W: checks 177`, `section AK: checks 35`, `section AL: checks 82`, each `failed 0`, and no other section's line differs | the Architect's runs of the patched tree under Python 3.11, 3.12 and 3.13 |
| G3 | On the runner, the implementation's push: `Bench gate` success, all 14 steps, every count as map §0 lists it | the Architect's run of the one step that reads `vps/`: `render_bench: 123 scenarios, 36078 checks, 0 failures`; the others read no file of this TZ |
| G4 | R1 exits 0: a line per whale, `answered=5` with `states` at least 1 — four whales, two if the upload of `analyst/owner.json` has not reached the deployer's clone — and `PASS` | the same probe run by the Architect on the live stream, 01.01.2027: four whales, `answered=5` each, `PASS` |
| G5 | R2 exits 0, two lines: `0xa5fd…15ff` and `0x8fc7…b0f7`, each `complete=yes gaps=0 unread=0 differ=0`; `closed=0` for the first and at least 17 for the second | the Architect's replay of both accounts' public fills from 17.10.2026 to 01.01.2027: 2 066 plain fills and 4 014 slices of the second, no step of a position unexplained; the record holds 23 of his 40 closed trades |

**R1 and R2 stand apart from the patch:** one that exits otherwise, or that the session's own harness refuses, is reported with
its log and does not stop the push; no other way to do it is tried. A whale who trades between the reading and the run moves
R2's counts of closed and open, never `complete`.

---

## 3. Run order

1. **`kit open TZ-110`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **`kit stage TZ-110`**, then V1–V3 (§4), then a commit with §7's message; note its SHA as `<impl>`.
4. **R1 and R2** from a copy of the branch's `vps/`, from the repository root, as written:

```
rm -rf -- /var/lib/crypto-tz110 && install -d -m 0755 /var/lib/crypto-tz110 && git archive HEAD vps | tar -x -C /var/lib/crypto-tz110 && chmod -R a+rX /var/lib/crypto-tz110
python3 -I EXECUTOR-KIT.py log whales-probe -- systemd-run --wait --collect --pipe --unit=crypto-tz110-probe -p User=cryptoauto -p Group=cryptoauto -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p NoNewPrivileges=yes -p CapabilityBoundingSet= -p MemoryAccounting=yes -p MemoryMax=128M -p RuntimeMaxSec=300 -p Environment=PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /var/lib/crypto-tz110/vps/whales.py --probe 60
python3 -I EXECUTOR-KIT.py log restore-plan -- systemd-run --wait --collect --pipe --unit=crypto-tz110-plan -p User=cryptopaper -p Group=cryptopaper -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p NoNewPrivileges=yes -p CapabilityBoundingSet= -p MemoryAccounting=yes -p MemoryMax=128M -p RuntimeMaxSec=1800 -p Environment=PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /var/lib/crypto-tz110/vps/paper.py --restore-plan --state-dir /var/lib/cryptopaper --tree /var/lib/cryptopaper/crypto-auto
rm -rf -- /var/lib/crypto-tz110
```

5. Push: `git push -u origin claude/tz-110-whale-orders`; the `Bench gate` it starts is watched to its end — G3. **A run is
   found by its commit, never as the newest** — an empty line means it is not registered yet and is asked again:

```
gh run list --workflow "Bench gate" --event push --commit "$(git rev-parse HEAD)" --json databaseId -q '.[0].databaseId'
python3 -I EXECUTOR-KIT.py log ci-impl -- gh run watch <id> --exit-status --interval 20
```

6. A pull request titled `TZ-110: vps — a whale's TWAP orders and his whole account, in the copy test and in his bot`, its body
   naming this TZ — or contract §8's fallback.
7. `kit usage TZ-110` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-110`; the
   report to `main` by `git push origin HEAD:main`; `kit clean TZ-110`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-110` — PASS, the three files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax -- python3 -m py_compile vps/paper.py vps/whales.py vps/selftest.py` — exit 0, then
  `rm -rf vps/__pycache__`.
- **V3.** `kit log selftest -- bash vps/install.sh --test` — the deployer's own test of this tree — exit 0 and G2; then this,
  whose exit is 1, `diff`'s own, and which prints G2's three sections and no other, and `rm -rf vps/__pycache__`:

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4.** R1 — G4. **V5.** R2 — G5.
- **V6.** The runner — G3, the run's id, commit and conclusion under `## CI Execution`, or that it could not be read (contract
  §9). No CI step executes `vps/selftest.py`: its run is this host's.
- **V7.** `kit units` — PASS; the scratch directory absent; `git status --porcelain --untracked-files=no` after the commit — no
  line.
- `kit close`'s `secrets` step may warn of token patterns in `vps/selftest.py`: they are built at run time and are no value.

---

## 5. Parameters

| Name | Value | Derived from |
|---|---|---|
| `MERGE_LAG_S` | 10 s | of the 21 slices timed live 20 stood in the API's answer within 1.4 s, one within 6.2 s |
| `SIZE_STEP` | 0.00001 | the finest size step on Hyperliquid |
| `RESTORE_FILLS_MAX` | 50 000 copyable fills | 25 pages at 120 weight are five minutes of the recorder's budget |
| `TWAP_GAP_S` · `TWAP_MAX_S` · `TWAP_EDIT_S` | 300 s · 3 days · 60 s | a slice every 30 s; the longest order seen ran 48.5 h |
| `STAND_EVERY_S` | 3 600 s | one request of weight 20 a whale |
| `USERS_MAX` | 10 | the accounts one address may follow on the exchange's stream |
| `whales` of `analyst/owner.json` | `[{address, rank, since}]` | the owner's decision of 01.01.2027 (map, the standing decision) |

**What the merge does.** Within five minutes the deployer installs `vps/` behind the selftest and restarts both services. The
recorder restores the picks in its first two turns and the thirty others within hours, polling between them; the feed tells
once, at its first reading, each pick that no longer passes the rule — whale 1 today — and sends the welcome with the two
candidates' buttons. **It must be merged before 16.01.2027 12:51 UTC, when the test's window closes:** a restore after that is
not made. **A rollback is this pull request reverted:** the state keeps the restored episodes,
which the old code reads as any other.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-110-whale-orders.patch` | 113562 | `07bbb24a4dcc2c1477a48e7210a67dcef7e18a8c4e660341ebfd59fbd8958247` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/paper.py` | 2060 | `84443760dbd55d2ff8fd688018723043f47f81f5ecbfbea107e0d46bf788de6d` |
| `vps/selftest.py` | 10234 | `a8d947ed40f5569d49881c6334f8bd425655ce99c62b26a10d19698b0f9eeaeb` |
| `vps/whales.py` | 1807 | `fc5eb2998b4e5f7f78bd175e8381d29f8d2127535fe2740c4e6e78180cbf604e` |

---

## 7. Commit Message

```
TZ-110: vps — a whale's TWAP orders and his whole account, in the copy test and in his bot
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **Each defect on the old code, gone on the new,** on the recorder's own state rebuilt from `analyst/paper/`: whale 2's
  17 closed trades nowhere, then restored; of the 32 accounts 27 replayed from their public fills, 17 whole, 10 left as
  recorded, no written episode changed; whale 1's panel showing 531 098 USDT, then 1 428 472, as the exchange's own.
- The patched feed on the live exchange: R1's probe, the four whales' accounts read, the panels and the one notice rendered.
- **Seventy-six one-line mutations of the new code, every one red** but the one this patch did not write (a second guard over a fill
  already taken).
- The selftest under Python 3.11, 3.12 and 3.13, and with this delivery's `analyst/owner.json`; `pyflakes` on both programs.
- `kit open TZ-110` and `kit stage TZ-110` on a fresh clone of this delivery's final tree — its `host` block apart, which
  passes on the VPS alone — then V2 and V3 there; `kit caps` on this file; `kit grow` on the map.
