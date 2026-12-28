# TZ-104 — no press until main's vps tree is installed; an event's distance is calendar days

**Contract:** v36 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-104-press-after-deploy.md`
**Report:** `CryptoReports/TZ-104-press-after-deploy-report.md`
**Class:** branch TZ (contract §8) — it authorises four repository files besides its report.
**Branch:** `claude/tz-104-press-after-deploy`
**Host:** any checkout with Python 3.11 or later — no step reads a host machine; the deployer installs the merge.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs the
checks and judges nothing.
**Base:** `main` at `1ea5843` with this delivery's upload — the map at `2026-12-28-b`.
**Rests on:** map §10 row «An event's range came from dates the model gathered»; inv. 22; contract §4, §7 item 14, §7b
item 15, §8, §9.
**Previous TZ:** TZ-103, pull request #88, merged.
**Trigger:** `EXECUTE TZ-104`, with nothing under it.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-28-b.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-28-b.**` |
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
| `ANALYST-INSTRUCTIONS.md` | 2031 | `58288a3f8c12776ed4fedd5b06a6fbb4` | equal — section AF reads its sentences |
| `vps/common.py` | 497 | `136983df31e4f3024a6756cb20c22e8f` | equal — §6's patch is written against these bytes |
| `vps/press.py` | 2309 | `7485d398826a1a85d1367fd387d6224e` | equal — the same |
| `vps/run.py` | 626 | `c5f866bffcefb74aa9d4a86b7faeaeaf` | equal — the same |
| `vps/selftest.py` | 8118 | `969cce3ffaee0b6637635dde727717f9` | equal — the same |

The map itself: 2803 lines, MD5 `0cf996dd6f2e8581d4e4f554202195d7` — reported, not enforced.

---

## 1. Goal and scope

**The audit of the answer of 28.12.2026 at 03:27** (`2026-12-27-2`). It was pressed three minutes after pull request #88
merged: the installed press was still TZ-102's and wrote a record without `scale`, while the session's own clone carried
methodology `2026-12-28-a`, `state` and `check`. Eight events printed «ход не измерен» beside
BTC's «обычный ход ±2.9% · ±6.0%», and `check` passed over the new lines. The same answer printed «через 3 дн.» for 30.12
23:00, two days away on Tbilisi's calendar, and «шорты ликвидируют чаще» from sums in dollars.

- **`vps/run.py`** — after the tree is reset to `origin/main`, its `vps` tree is compared with the one the deployer last
  installed (`/var/lib/crypto-auto/deployed-vps-tree`, written by `deploy.sh` once `install.sh` passed). Where they differ,
  or the marker is unread: no writer, no press, no session, one notice S31, exit 75. It holds for a merge the timer has not
  reached, for an unsigned tree, and for a tree `install.sh` refused, whose code the deployer's clone already carries.
- **`vps/common.py`** — S31.
- **`vps/press.py`** — from 48 hours an event's distance is the calendar days in Tbilisi, as for a day without an hour; the
  liquidations' words compare dollars.
- **`vps/selftest.py`** — section AP, seven checks of the guard; AF, two distances that hours over 24 print wrong; AN, the two
  liquidation lines.

### Files to Create
None.

### Files to Modify
`vps/common.py`, `vps/press.py`, `vps/run.py`, `vps/selftest.py` — all by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
Nothing: no request leaves the host for this TZ, no unit is started, stopped or installed, no analysis is started and no
message is sent. The deployer installs the merge.

### Not touched
Every other file of `vps/`, the methodology, the map, the contract, the kit, `ARCHITECT-PROOF.py`, `analyst/**`, `journal/**`,
`index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline: `selftest: sections 41 checks 1439 failed 0 empty 0` | the Architect's runs of the base under Python 3.12 and 3.13 |
| G2 | After it: `selftest: sections 42 checks 1450 failed 0 empty 0`; AF reads 210 where it read 208, AN 27 where it read 25, AP 7 is new, no other line differs | the same runs of the patched tree |

---

## 3. Run order

1. **`kit open TZ-104`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **`kit stage TZ-104`**, then V1–V3 (§4), then a commit with §7's message, then V4.
4. Push: `git push -u origin claude/tz-104-press-after-deploy`.
5. A pull request titled `TZ-104: vps — no press until main's vps tree is installed`, its body naming this TZ — or
   contract §8's fallback.
6. `kit usage TZ-104` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-104`; the report
   to `main` by `git push origin HEAD:main`; `kit clean TZ-104`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-104` — PASS, the four files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax -- python3 -m py_compile vps/common.py vps/press.py vps/run.py vps/selftest.py` — exit 0; then
  `rm -rf vps/__pycache__`.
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

| Name | Value | Where it stands |
|---|---|---|
| `INSTALLED_TREE` | `/var/lib/crypto-auto/deployed-vps-tree` | `deploy.sh`'s `MARKER`; AP holds the two equal |
| exit of a refused press | 75 | the unit's `SuccessExitStatus` (TZ-56) |

**What the merge does on the host:** the deployer installs it behind the selftest within five minutes. **No press for five
minutes after this merge** — until that tick the installed `run.py` has no guard. A merge landing between a run's tree reset
and the session's own pull stays unseen (map §10). Reverting this pull request is the whole rollback.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-104-press-after-deploy.patch` | 16478 | `ea3e2bc199bda9cf37eca9050617066a274ac7c59680b6a5568a17bee252116f` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/common.py` | 501 | `1b0533c1dd2564727a17887536396146da983e2c36ff93fecba85f0c33dc7110` |
| `vps/press.py` | 2309 | `2c8a7f321a87820f5742b63f3edfda629edbb63a4344bfba67cf7177e5979c23` |
| `vps/run.py` | 648 | `056f4f48997d12336ca097e6be240416d1427b67d831bfd9bb877dd8dac66a32` |
| `vps/selftest.py` | 8216 | `0a5655f1122564f93da8a62e8e1c229439211460966f8e76f48fa2269da7186e` |

---

## 7. Commit Message

```
TZ-104: vps — no press until main's vps tree is installed; calendar days for a distance; liquidations compare dollars
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defect read:** the merge of #88 at 23:24:11Z, the press at 23:27:32Z, its record without `scale`: the installed press
  was still TZ-102's.
- **The distances:** the base's program prints 3 days where Tbilisi's calendar counts 2 (freeze 28.12 03:27, event 30.12
  23:00) and 2 where it counts 3 (freeze 28.12 23:00, event 31.12 00:30); the patched one prints the calendar's.
- **Every other output equal:** `ARCHITECT-PROOF.py replay` of the patched tree — 336 minutes, 61 263 figures, 0 wrong, its
  report identical to the base's; old and new `event_line` over 200 000 random freezes and events differ only from 48 h and
  only where the calendar's days differ from hours over 24.
- **Seven mutations, each red:** the guard removed, an unread marker passing, any marker passing, another marker path, a tree
  without `vps` refused, hours over 24, the old words.
- The selftest of the base and of the patched tree under Python 3.12 and 3.13: G1 and G2.
- `kit open TZ-104` and `kit stage TZ-104` on a fresh clone of this delivery's final tree, then V2 to V4 there; `kit caps` on
  this file; `kit grow` on the map.
