# TZ-107 — the calculator shows what the tested system does and takes its entry from it alone; two press repairs; the gate and the bot on current runtimes

**Contract:** v38 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-107-system-state.md`
**Report:** `CryptoReports/TZ-107-system-state-report.md`
**Class:** branch TZ (contract §8) — it authorises ten repository files besides its report.
**Branch:** `claude/tz-107-system-state`
**Host:** the VPS — R1 exists only there.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs the
checks, takes one reading and one negative control, and judges nothing.
**Base:** `main` at `de6bb1c` with this delivery's uploads — contract v38, the map and the methodology `2026-12-31-a` and
`ARCHITECT-PROOF.py`; `index.html`, `bench/`, `vps/` and the workflows as TZ-106's merge left them.
**Rests on:** map §3.12, §3.14, §3.18 and §10 rows «The calculator's entry contradicts the tested system», «The workflows
stand on retired runtimes», «Outside-list entries have no archive» and «The day's news of a coin reached no hunt»; inv. 21,
22, 30, 34, 35, 38, 40, 42 and 53; contract §7 items 6, 10 and 14, §7b items 1, 2, 4, 7, 12 and 15, §8, §9.
**Previous TZ:** TZ-106, pull request #91, merged at `fd82280`.
**Trigger:** `EXECUTE TZ-107`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-31-a.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-31-a.**` |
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
| `ANALYST-INSTRUCTIONS.md` | 2031 | `86407048d6ea5a905b98a52a58f331cc` | equal — it states filter 4 and the coin news as §6's patch computes them |
| `vps/press.py` | 2541 | `01555aa12752b5db85ef6e43a799520d` | equal — §6's patch is written against these bytes |
| `vps/selftest.py` | 8993 | `382625d84c9d5dce9ec9345b188d9d5f` | equal — the same |
| `bench/render_bench.py` | 851 | `10b18808b60e8ad17145e1edffb212dd` | equal — the same |

The map itself: 2788 lines, MD5 `ed1f6031aa4cc117a81b8b965d6eedbc` — reported, not enforced.

---

## 1. Goal and scope

**Three independent scopes, one branch.**

- **A. The calculator (map §3.18).** Its «ВХОД СЕЙЧАС» came from the August engine, whose score has no edge, and stood
  against the tested system's open position in 62 % of the journal's cases. *`vps/states.py`*, under a timer of its own, a
  minute after the daily close and every hour, writes `states.json` — what `book.state_of()` says of every coin — to `main`
  from a throwaway clone: no model, the user `cryptopaper`, the deploy key. *`index.html`* prints on every card and board
  what the system does, takes side and reason from it, and prints an entry only on the day the system enters and where the
  press's own tests pass; a file older than the last close closes the layer and the page says so. `cardLev()` is the one
  leverage test of the page and of `vps/press.py`. Leverage, size and every risk block stay; the thirteen functions of
  contract §7b item 1 are untouched.
- **B. The workflows.** `bench.yml` and `main.yml` go to `checkout@v7`, `setup-python@v7` and `setup-node@v7`, native to the
  runners' Node 24, the benches to Node 26; `bench.yml` ignores `states.json`. No step, input or trigger else moves.
  `journal.yml`, `backtest_bench.yml` and `calib.yml` leave with the August instruments and are not opened.
- **C. The press — two repairs of a false answer.** The answer of 30.12.2026 23:53 offered MAGMA's long on one day's
  turnover and said the coin had no catalyst, 37 hours after its listing on Upbit. Filter 4 now asks its 10 M USDT of the
  coin's usual day too, the median of the thirty closed days before its signal's; the coin news reaches 72 hours for a coin
  that moved or can carry a card, reads PANews's articles as a third feed and stays inside 20 000 bytes.

### Files to Create
`vps/states.py`, `vps/units/crypto-states.service` and `vps/units/crypto-states.timer`, by §6's patch.

### Files to Modify
`index.html`, `bench/render_bench.py`, `.github/workflows/bench.yml`, `.github/workflows/main.yml`, `vps/manifest` —
`crypto-states.timer` —, `vps/press.py` and `vps/selftest.py`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
A copy of the staged `vps/` at `/run/tz107-vps`, removed after R1, and R1's one transient unit, `--wait --collect`, which
loads no credential and pushes nothing. No persistent unit, timer or service is started, enabled or installed (item 15): the
deployer installs the merge.

### Not touched
`states.json`, which only its carrier writes; the methodology, the map, the contract, the kit, `ARCHITECT-PROOF.py`,
`analyst/**`, `journal/**`, `main.py`, `catalysts.json`, `vps/book.py`, `vps/score.py`, every other file of `vps/` and
`bench/`, and the three workflows above.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline, exit 0: `selftest: sections 44 checks 1627 failed 0 empty 0` and `render_bench: 123 scenarios, 20414 checks, 0 failures` | the Architect's runs of the base beside this delivery's documents |
| G2 | After it, exit 0: `selftest: sections 45 checks 1673 failed 0 empty 0`; AF reads 225 where it read 215, AQ 63 where it read 59, AS 32 is new, no other line differs | the same runs of the patched tree under Python 3.11, 3.12 and 3.13 |
| G3 | `render_bench: 123 scenarios, 31540 checks, 0 failures` and `the system's layer -- 8 books, 85 entries compared` | the same tree under Node 22 and 26. Check 16 reads the plan line's class where it read its inline style, and 17 to 20 are new: a page's entry is right where it equals the card `vps/press.py` deals on the same bars, prices and `states.json` row, and wrong anywhere else (inv. 42) |
| G4 | On the runner, the implementation's push: `Bench gate` success, all 14 steps; every count as map §0 lists it but step 10's, which is G3's | the Architect's run of the 14 commands on the patched tree |
| G5 | The negative control: locally exit 1 and `31540 checks, 63 failures`; on the runner failure at the step «Отрисовка списка целиком (render_bench.py)» and at no step before it; after the revert success | the Architect's run of the same one-line break: the other thirteen commands stay green |
| G6 | R1 exits 0 under `MemoryMax=128M` and prints `states: <the UTC day before> rows=30 unread=0 entering=… dry run: {…}` | the Architect ran the program whole on 31.12.2026, a real clone and the archive's bars: 1.9 s, git's peak 18 MB, all 29 comparable rows equal to that day's press |
| G7 | Which coins `entering` names registers nothing | a reading of the market |

**An R1 that exits otherwise is stated with its log and does not stop the push:** the code is right and the host is the
question, which the audit answers before any merge.

---

## 3. Run order

1. **`kit open TZ-107`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` and `kit log bench-base -- python3 bench/render_bench.py`
   — G1.
3. **`kit stage TZ-107`**, then V1–V5 (§4), then a commit with §7's message; note its SHA as `<impl>`.
4. **R1**, below.
5. Push: `git push -u origin claude/tz-107-system-state`; the `Bench gate` it starts is watched to its end — G4. **A run is
   found by its commit, never as the newest** — an empty line means it is not registered yet and is asked again — and then
   watched by its id:

```
gh run list --workflow "Bench gate" --event push --commit "$(git rev-parse HEAD)" --json databaseId -q '.[0].databaseId'
python3 -I EXECUTOR-KIT.py log ci-impl -- gh run watch <id> --exit-status --interval 20
```

6. **The negative control** — G5: the first line breaks one line of the page and exits 1; the second pushes the break, whose run
   is found and watched the same way to its red end, as `ci-negative`; the third reverts it, pushes and prints nothing, and
   that run is watched to its green end, as `ci-revert`:

```
sed -i "s/out.kind = st.entry_due ? 'enter' : 'hold';/out.kind = 'enter';/" index.html; python3 -I EXECUTOR-KIT.py log negative -- python3 bench/render_bench.py
git commit -qam "TZ-107: negative control for the gate, reverted by the next commit" && git push -q
git revert --no-edit HEAD >/dev/null && git push -q && git diff --exit-code <impl> HEAD
```

7. A pull request titled `TZ-107: the calculator shows what the tested system does and takes its entry from it alone`, its
   body naming this TZ — or contract §8's fallback.
8. `kit usage TZ-107` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-107`; the
   report to `main` by `git push origin HEAD:main`; `kit clean TZ-107`; the closing message.

**R1 — the carrier once, as the service's user in its sandbox, without the key.** Three shell lines, run from the repository
root as written; the report carries the log's last line cut at `dry run:`:

```
rm -rf /run/tz107-vps && cp -r vps /run/tz107-vps && chmod -R a+rX /run/tz107-vps
python3 -I EXECUTOR-KIT.py log states-dry -- systemd-run --wait --collect --pipe --unit=crypto-tz107-states -p User=cryptopaper -p Group=cryptopaper -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p NoNewPrivileges=yes -p MemoryMax=128M -p Environment=HOME=/var/lib/cryptopaper -p Environment=PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /run/tz107-vps/states.py --dry-run
rm -rf /run/tz107-vps
```

---

## 4. Validation

- **V1.** `kit stage TZ-107` — PASS, the ten files of §6's second table at their lines and SHA-256.
- **V2.** Syntax — exit 0, then `rm -rf vps/__pycache__ bench/__pycache__ __pycache__`:

```
python3 -I EXECUTOR-KIT.py log syntax --sh -- "python3 -m py_compile main.py bench/render_bench.py vps/states.py vps/press.py vps/selftest.py && python3 -c \"s=open('index.html',encoding='utf-8').read(); a=s.index('<script>')+8; open('/tmp/kit/page.js','w',encoding='utf-8').write(s[a:s.index('</script>',a)])\" && node --check /tmp/kit/page.js"
```

- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then this, which prints the lines G2 names and no
  other (its exit is 1, `diff`'s own); and `kit log bench -- python3 bench/render_bench.py` — G3:

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4.** `kit log unit-verify -- systemd-analyze verify vps/units/crypto-states.service vps/units/crypto-states.timer` —
  exit 0.
- **V5, the closed functions** — run before the commit, 13 lines, each counting 2:

```
python3 -I EXECUTOR-KIT.py log closed --sh -- 'for f in scoreCandidate momentumScore qualityScore scoreFinish tradeGeometry marketRegime directionVerdict leverageDecision invalidationInfo protectionPlan liqPrice liqTouchProb residual7; do for t in origin/main:index.html :index.html; do git show $t | awk -v f="$f" "\$0 ~ \"^function \" f \"[(]\" {p=1} p {print; n++} p && /^}/ {exit} END {exit !n}" | sha256sum | cut -c1-16; done | sort | uniq -c | sed "s/\$/ $f/"; done'
```

- **V6.** R1 — G6. **V7.** The runner — G4 and G5, each run's id, commit and conclusion under `## CI Execution`, or that it
  could not be read (contract §9): the other thirteen commands of the gate are the runner's and not this host's.
- **V8.** `kit units` — PASS; `git status --porcelain --untracked-files=no` after the last commit — no line.
- `kit close`'s `secrets` step may warn of token patterns in `vps/selftest.py`: they are built at run time and are no value.

---

## 5. Parameters

| Name | Value | Derived from |
|---|---|---|
| `USUAL_DAYS` × `TURNOVER_MIN` | 30 days × 10 M USDT | the protocol fixed before the reading of 31.12.2026: from 2023 731 archive trades outside the list whose signal's day passed 10 M and whose usual one did not lost 0.30 R each [−0.42; −0.17]; the 1 272 others −0.03 [−0.24; +0.21]. Of the 29 outside rows the presses dealt since 27.11 it refuses MAGMA's and CC's alone |
| `NEWS_FIRST_H` · `NEWS_BYTES` | 72 h · 20 000 | methodology §8's own window for a listing; the prompt around the lines takes 1.5 KB of the 30 000 bytes a tool hands back |
| `OnActiveSec` · `OnCalendar` | 30 s · 00:01 and every hour at :11 UTC | the first file two minutes after the installation; the close is final at 00:00, and an hour is the longest a failed read stays |
| `LEVEL_TTL_IN_MS` | 4 min | the page's five-minute pass then asks every time for a coin the system enters, whose stop is an intraday one |
| `node-version` | 26 | the newest LTS, supported to 04.2029; the 14 commands read the same counts under it |

**What the merge does.** Pages serves the page at once: until the carrier's first run it prints «СОСТОЯНИЕ СИСТЕМЫ
НЕДОСТУПНО — HTTP 404» and no entry, which is the layer closed as designed. Within five minutes the deployer installs the
tree behind the selftest; half a minute later the timer's first run puts `states.json` on `main`. That push is the proof
inv. 53 demands of the new `paths-ignore` line and is the audit's reading. `main.yml`'s own push starts the bot once.
**A rollback is this pull request reverted:** the installer removes a unit the tree no longer carries.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-107-system-state.patch` | 114470 | `6e466b07aefa5257d7a160e1c0405b2d7ecd0bdfc5450a56c4c39cdea5f4d18b` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `.github/workflows/bench.yml` | 166 | `7016a5a2fa56ee9a3ffd425ba9b4e33eafbccd275527a2ec99a9adfed227ea75` |
| `.github/workflows/main.yml` | 57 | `e4bf761b8ae57837f2d32df3f69eff0c059544c200c1cc930c27c193851b9294` |
| `bench/render_bench.py` | 1174 | `3fe50710ac2c62715df7b4585bea8ec479d1fcafce99925bf1e517b3556a5634` |
| `index.html` | 4190 | `701be689c397ae0147c0f68b19af0d96c08307ed16e39596cd320ae63ff9e194` |
| `vps/manifest` | 18 | `3db97c6230a503e6bbd3c7878f213c4814c7d0ad7a22c17130358c7352f901b4` |
| `vps/press.py` | 2571 | `2fbf849aafe6c747a9a6ef40ff3739e90527bc8a55fbb6121388e28688d3aaa3` |
| `vps/selftest.py` | 9256 | `3ee354aef4f52a21e04718e363ceb499920c30e5e2af587ed6dd6322ed782eb3` |
| `vps/states.py` | 166 | `86314da3d70fe8473dca3e54dc0ba0086720c2850369fb57b41acf8c5b570858` |
| `vps/units/crypto-states.service` | 22 | `11e8bf620ec1a3a29b015207f614d9971e1e891ea414d9c55f3e91c960ebf014` |
| `vps/units/crypto-states.timer` | 13 | `ae56b8f11ed16dfab7fa4de0ae9650b7bab95fa5d126cfcd728057c236ab0f56` |

---

## 7. Commit Message

```
TZ-107: the calculator shows what the tested system does and takes its entry from it alone; filter 4 on the usual day, three days of coin news; the gate and the bot on current runtimes
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defects read on the old text:** the page of 30.12.2026 23:53 prints «ВХОД СЕЙЧАС» on BNB and XMR and a waiting entry
  on NEAR and ETH, three of the four held short by the system; the old press deals MAGMA's long, and on that day's saved
  feeds finds no line of it. On the new text no entry prints that day, MAGMA is refused and both lines of it stand.
- **Every other output equal:** old and new press on 112 replayed minutes — 363 of 363 list cards, and the final text
  wherever the outside cards are the same; `ARCHITECT-PROOF.py replay` on the patched tree — 336 minutes, 60 638 figures,
  none wrong.
- **Sixty mutations** of the page, the carrier and the press, each red in the bench or the selftest.
- The page rendered at 390 px on the day's real states and on a day with two entries: no line runs under the right column.
- The selftest under Python 3.11, 3.12 and 3.13; the 14 commands of the gate under Node 22 and 26.
- `kit open TZ-107` and `kit stage TZ-107` on a fresh clone of this delivery's final tree, then V2 to V5 and G5 there; `kit
  caps` on this file; `kit grow` on the contract, the map and the methodology.
