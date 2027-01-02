# TZ-112 — ten places of whales, one order for every coin and no limit before a signal, plain spools, no August instrument

**Contract:** v40 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-112-whale-places-and-retirements.md`
**Report:** `CryptoReports/TZ-112-whale-places-and-retirements-report.md`
**Class:** branch TZ (contract §8).
**Branch:** `claude/tz-112-whale-places-and-retirements`
**Host:** the VPS — V3, H1 and R1 to R3 are this host's.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs the
checks and judges nothing.
**Base:** `main` after this delivery's upload; the files of §0's second table as `a45cef4` left them, and nothing of this upload
touches them.
**Rests on:** map §3.10, §3.13, §11, §12 and §10 rows «Which whales to follow», «The order of the entries», «What stands between a signal
and the owner», «The VPS's main checkout cannot fast-forward» and
«What a session leaves in its home reaches the next one»; inv. 20, 21, 22, 37, 38, 42 and 50;
contract §7 items 10 and 14, §7b items 2, 12 and 15, §8, §9.
**Previous TZ:** TZ-111, merged as #96.
**Trigger:** `EXECUTE TZ-112`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2027-01-02-d.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2027-01-02-d.**` |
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

Files this TZ's gate adds, each as §6's patch was written against it:

| Added file | Lines | MD5 | Required |
|---|---:|---|---|
| `.github/workflows/bench.yml` | 166 | `37eddd20fca9678022ee527e3dc6b94e` | equal |
| `.gitignore` | 33 | `aa1aa7c4400033198175a1eaa02113eb` | equal |
| `journal/README.md` | 40 | `3089327643267f918e7bbb8932042d12` | equal |
| `vps/bot.py` | 533 | `9ac7173de696015d9718e0018bb0da26` | equal |
| `vps/cleanup.py` | 202 | `58b45ef8c56003710079600c0c441f49` | equal |
| `vps/common.py` | 552 | `07e928f38f7433468ff7058ae2c5159e` | equal |
| `vps/health.py` | 127 | `2df6e7c6979f8270b56e3e84b0ea2d1a` | equal |
| `vps/manifest` | 20 | `33b12b958ea97d57c399b0b104973fcf` | equal |
| `vps/press.py` | 2571 | `bf5ecc86e70a504908b3388a7d351813` | equal |
| `vps/push.py` | 199 | `a89e1d3bff269e001524425c737f943d` | equal |
| `vps/radar.py` | 649 | `46974165a4258d7c2155316b620312f5` | equal |
| `vps/run.py` | 650 | `b7656fe804a47c3adeeea97f3f5202dd` | equal |
| `vps/score.py` | 957 | `9441a3240932595bdbf7dd963cb87e76` | equal |
| `vps/selftest.py` | 10327 | `d071e4056db790fad740cdeb0a2d34f3` | equal |
| `vps/stop.py` | 75 | `e06bbfc8d8c85bd00be73a11a124cdc2` | equal |
| `vps/units/crypto-run.service` | 36 | `db9efe785f65534b38e280d0ab357e96` | equal |
| `vps/units/crypto-score.service` | 20 | `ca1e8d926d9ce2d9e2f2eabb4d7db41d` | equal |
| `vps/units/crypto-whales.service` | 27 | `69b9e48a05797da19eb0a7799cbda068` | equal |
| `vps/whales.py` | 1803 | `f36755a1c6bee40d8fa3ad2ff1ec8963` | equal |

The map itself: 2156 lines, MD5 `522fcb08248528d0ee1f754cdd31ce64` — reported, not enforced.

---

## 1. Goal and scope

**Ten places of whales — `vps/whales.py`.** The owner's word of 02.01.2027: ten watched at most, ranked, the best first, the four
in front told live; one that sinks is marked by a colour and watched on. `analyst/owner.json` `places` gives the order; the test's
picks it does not name stand behind it until the test has its verdict. Places 1 to 4 tell every action; 5 to 10 have a button and
a panel. A whale 25 % under his 52-week peak gets a red button and 🔻 until he stands within 20 % of it, each change told once. A
new button, «🏆 МЕСТА», prints the table of all ten.

**One order for every coin, and no limit before a signal — `vps/order.py`, `vps/score.py`, `press.size_by_grade()`.** The owner's
order of 02.01.2027. The morning message tells every entry the rule makes on his list and on the hundred largest coins beside it, the
best first by one proven score (map §10), a coin off the list marked «вне списка»: entry, stop, target, and a size whose loss at the
stop follows the grade; a low one has none. Its target, exit and close follow. No ceiling stands in a message; the book under them
goes on in `score-held/` alone, the exam's control. A coin that does not answer is asked twice, named, and its entry told within three
opens — until now it never was. The evening look keeps to the list. The close runs the page's leverage under node, hence its memory;
`push.py` carries the entries told and their ledgers to the repository.

**A spool gives plain files and nothing else — `vps/common.py` and the programs that read one.** A directory, a link, a pipe or a giant
under a request's name failed the button, «СТОП», «ВХОД», the bot and the carrier; now the first program that meets it sets it aside
and the daily cleaning removes it. The run's unit writes its own four spools alone. A carrier's one failure is told once.

**The August instruments retire.** The backtest, its guards, the calibration's run, the journal, two benches no step ever ran and
the radar answered what they were built for (map §3.10, §3.13, §10). Their three workflows go with them, and the three gate steps
that guarded them; **every other step stays, its checks unchanged.** The journal's records stay, and `journal/write.js`, whose
registry reader four benches take.

### Files to Create
`vps/order.py`.

### Files to Modify
`.github/workflows/bench.yml`, `.gitignore`, `journal/README.md`, `vps/bot.py`, `vps/cleanup.py`, `vps/common.py`,
`vps/health.py`, `vps/manifest`, `vps/press.py`, `vps/push.py`, `vps/radar.py`, `vps/run.py`, `vps/score.py`, `vps/selftest.py`,
`vps/stop.py`, `vps/units/crypto-run.service`, `vps/units/crypto-score.service`, `vps/units/crypto-whales.service`,
`vps/whales.py` — by §6's patch and nothing else.

### Files to Delete
`.github/workflows/backtest_bench.yml`, `.github/workflows/calib.yml`, `.github/workflows/journal.yml`,
`bench/backtest_bench.py`, `bench/backtest_guard_bench.py`, `bench/badge_bench.js`, `bench/clean_bench.py`,
`bench/exhaustion_calib.py`, `bench/journal_bench.js`, `bench/verify_bench.py`, `vps/units/crypto-radar.service`,
`vps/units/crypto-radar.timer` — by the same patch.

### On the VPS — authorised, and nothing else
The baseline and V3, the deployer's own test of a tree, as root; R1's to R3's reads; H1's line in `/root/crypto-auto`. No unit is
started, stopped, enabled or installed (item 15): the deployer installs the merge.

### On GitHub
The remote branch `claude/tz-110-whale-orders` is deleted (step 7): rejected, #95 closed, its patch in `CryptoTZ/`. No other branch is
touched.

### Not touched
`index.html`, `main.py`, `catalysts.json`, every bench that stays, `main.yml`, `journal/write.js` and the journal's records,
`analyst/**`, `vps/paper.py`, `vps/book.py` and every other file of `vps/`, the map, the contract, the methodology,
the kit and `ARCHITECT-PROOF.py`.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G0 | `10 0xc9ac` | `analyst/owner.json` on `main`; without `places` the merge would leave the bot two whales: anything else is BLOCKED |
| G1 | Baseline, exit 0: `selftest: sections 47 checks 1873 failed 0 empty 0` | TZ-111's G2, held on this host on 01.01.2027 |
| G2 | The patched tree, exit 0: `selftest: sections 49 checks 1909 failed 0 empty 0`, then `install: test passed`; `section AE: checks 9`, `section AL: checks 93`, `section AT: checks 145`, the new `section AV: checks 12` and `section AW: checks 56`, each `failed 0`, and no other section's line differs | the Architect's runs of the patched tree under Python 3.11, 3.12 and 3.13; AE lost the radar's own 44 checks |
| G3 | On the runner, the implementation's push: `Bench gate` success, **11 steps**, the counts 109 · 130 · 372 · 255 708 · 3 424 · 24 692 · 24 598 · 36 078 · 19 605 · 220 598 · 40, in this order | the Architect's run of the eleven commands, `numpy` alone installed; each count is map §0's |
| G4 | The negative control: `Bench gate` red at `render_bench.py`, 16 failures, and green again after the revert | TZ-109's run `52959066658` on the same break; the Architect's local run of it on this tree |
| G5 | `vps/order.py` against the exchange itself, exit 0: `order: 100 coins of`, then a score with no `None`; else BLOCKED | the program's own exit rule |

---

## 3. Run order

1. **`kit open TZ-112`.** Any FAIL is BLOCKED (contract §4a step 3). Then G0, before anything else:

```
python3 -I -c "import json; p = json.load(open('analyst/owner.json', encoding='utf-8')).get('places') or [{'address': '-'}]; print(len(p), p[0]['address'][:6])"
```

2. **Baseline** — G1: `kit log selftest-base -- python3 vps/selftest.py`, then `rm -rf vps/__pycache__`.
3. **`kit stage TZ-112`**, then V1–V3 (§4), then a commit with §7's message; note its SHA as `<impl>`.
4. Push: `git push -u origin claude/tz-112-whale-places-and-retirements`; the `Bench gate` it starts is watched to its end — G3.
   **A run is found by its commit, never as the newest** — an empty line means it is not registered yet and is asked again:

```
gh run list --workflow "Bench gate" --event push --commit "$(git rev-parse HEAD)" --json databaseId -q '.[0].databaseId'
python3 -I EXECUTOR-KIT.py log ci-impl -- gh run watch <id> --exit-status --interval 20
```

5. **The negative control** — G4: the first line breaks one line of the page and exits 1; the second pushes the break, its run found
   and watched to its red end as `ci-negative`; the third reverts it and prints nothing, its run watched to its green end as `ci-revert`:

```
sed -i 's/bd-v bd-txt"/bd-v"/' index.html; python3 -I EXECUTOR-KIT.py log negative -- python3 bench/render_bench.py
git commit -qam "TZ-112: negative control for the gate, reverted by the next commit" && git push -q
git revert --no-edit HEAD >/dev/null && git push -q && git diff --exit-code <impl> HEAD
```

6. A pull request titled `TZ-112: ten places of whales, one order for every coin, plain spools, the August instruments retired`, its body naming this
   TZ — or contract §8's fallback.
7. **R1 to R3, H1**, below, then `git push origin --delete claude/tz-110-whale-orders`; a refusal is reported with its words, no other way
   tried.
8. `kit usage TZ-112` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-112`; the report
   to `main` by `git push origin HEAD:main`; `kit clean TZ-112`; the closing message.

**R1 — what the incident watch told · R2 — thirty days of Binance's notices under the alert rule · R3 — node as the close's user finds
it: without it a message carries no size · H1 — the main checkout on `main`.** One line each, as written; the report carries what each
prints and judges none:

```
python3 -I EXECUTOR-KIT.py log watch -- python3 -I -c "import json; r = json.load(open('/var/lib/crypto-auto/alarm.json', encoding='utf-8'))['rows']; print(len(r), 'lines judged'); [print(x['ms'], x['sym'], x['kind'], x['fall'], x['who'], '|', x['text'][:110].replace(chr(10), ' ')) for x in r if x['told']]"
python3 -I EXECUTOR-KIT.py log alerts --tail 45 -- python3 -B -c "import sys, json, time, collections; sys.path.insert(0, 'vps'); import announce as a; D = '/var/lib/crypto-auto'; L, P = a.list_pairs(), a.perpetual_pairs(D); R = [x for x in map(json.loads, open(D + '/announcements.jsonl', encoding='utf-8')) if x['received_ms'] > (time.time() - 30 * 86400) * 1000]; W = [(a.alert_rule(x, a.match_title(str(x['title']), L, P)[0], L)[0], str(x['title'])) for x in R]; print(len(R), collections.Counter(w for w, _ in W)); [print(w, '|', t[:110]) for w, t in W if w in a.ALERT_REASONS or a.CONTRACT.search(t) and w == 'none']"
python3 -I EXECUTOR-KIT.py log node -- runuser -u cryptoauto -- env -i PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin node --version
python3 -I EXECUTOR-KIT.py log main-checkout --sh -- "cd /root/crypto-auto && mv -n .claude/settings.json .claude/settings.json.untracked && { grep -qxF .claude/settings.json.untracked .git/info/exclude || echo .claude/settings.json.untracked >> .git/info/exclude; } && git merge -q --ff-only origin/main && git rev-parse main origin/main && git status --porcelain"
```

---

## 4. Validation

- **V1.** `kit stage TZ-112` — PASS, the thirty-two files of §6's second table.
- **V2.** Syntax and the two workflows that stay, `bench.yml` and `main.yml`; then G5 — exit 0 both, then
  `rm -rf bench/__pycache__ vps/__pycache__ __pycache__`:

```
python3 -I EXECUTOR-KIT.py log syntax --sh -- "python3 -m py_compile main.py bench/*.py vps/*.py && bash -n vps/deploy.sh && bash -n vps/install.sh && ls .github/workflows"
python3 -I EXECUTOR-KIT.py log order -- python3 vps/order.py
```

- **V3.** `kit log selftest -- bash vps/install.sh --test` — the deployer's own test of this tree — exit 0 and G2.
  **A line `a test writes on the host` is the guard's refusal: nothing was written; it is copied into the report whole and the TZ
  is BLOCKED.** Then this, whose exit is 1, `diff`'s own, and which prints G2's five sections and no other, and
  `rm -rf vps/__pycache__`:

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4.** The runner — G3 and G4, each run's id, commit and conclusion under `## CI Execution`, or that it could not be read
  (contract §9).
- **V5.** `kit units` — PASS; `git status --porcelain --untracked-files=no` after the last commit — no line.
- `kit close`'s `secrets` step may warn of token patterns in `vps/selftest.py`: they are built at run time and are no value.

---

## 5. Parameters

| Name | Value | Derived from |
|---|---|---|
| `PLACES` | 4 | the owner's word: the best four in front |
| `USERS_MAX` | 10 | the owner's word; Hyperliquid's stream takes ten accounts an address |
| `DOWN_IN` | 0.25 under the 52-week peak | `paper.DRAWDOWN_MAX`, the copy test's own bar for a fall, cut from it and not copied |
| `DOWN_OUT` | 0.20 | the bar a recovery is read by (map §10); under the first, so a whale at the edge does not blink |
| `PLAIN_MAX` | 16 MiB | the largest file handed between two programs is the payload's 0.3 MB |

**What the merge does.** Within five minutes the deployer tests the tree, installs `vps/`, stops and removes the radar's timer and
restarts what changed. The whales' bot sends one greeting — the table of ten and the new buttons, the fourth red — and nothing of
the past; the running copy test is not touched. The next daily close, 04:10 in Tbilisi, is the first in the new order. **A rollback is
this pull request reverted:** `analyst/owner.json` keeps `whales`, which the old bot reads, and the old code reads the new state.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-112-whale-places-and-retirements.patch` | 973997 | `87338e2583b31172acfbd6a3565482167849c2765d1a30d8ed09db12f3744e8d` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `.github/workflows/backtest_bench.yml` | deleted | — |
| `.github/workflows/bench.yml` | 131 | `b4a45e0e2958396508cade7cc4bb1968bd9f1ad5adf8a39475e2eba636dfc66a` |
| `.github/workflows/calib.yml` | deleted | — |
| `.github/workflows/journal.yml` | deleted | — |
| `.gitignore` | 24 | `a380c0692a0212262cc7dc62c9c05d2b4030bcd9918b94405c47045184811bcb` |
| `bench/backtest_bench.py` | deleted | — |
| `bench/backtest_guard_bench.py` | deleted | — |
| `bench/badge_bench.js` | deleted | — |
| `bench/clean_bench.py` | deleted | — |
| `bench/exhaustion_calib.py` | deleted | — |
| `bench/journal_bench.js` | deleted | — |
| `bench/verify_bench.py` | deleted | — |
| `journal/README.md` | 17 | `406d7bac9d075e5bd74501401161f5394b2f69c1c60be1e64dad497c40924e19` |
| `vps/bot.py` | 538 | `6ac27628a3562015cc69fea7fee499ce37427e7f00443600734b6ab6c9d06aa8` |
| `vps/cleanup.py` | 209 | `e71dfbebe01bead0c91c69dd862cf715d3767f85cfdf7f001f778e5ddc964bd4` |
| `vps/common.py` | 598 | `6e34ab63bbefba8e607b2521bd27760a0e9476029fc133c4e5b05890b8177e81` |
| `vps/health.py` | 129 | `19c6928a2c4eb10b005d727762381571d43297641b40d9eafc634d2b1a23f2a9` |
| `vps/manifest` | 19 | `e87cc1d7a8f218f0310c963f08e5fad9c8290e34a19ed9fb9eab4bd08c5b7f58` |
| `vps/order.py` | 182 | `5470c2d9c7964d49bc5a619461ea4e8eb0ad997d0a765f12568d2ef74b00fac4` |
| `vps/press.py` | 2590 | `d5eee5444e97fb55474dcfad01ffe72234a6adfd155e673e6a3fb161d6ae054d` |
| `vps/push.py` | 197 | `3822229a66b699d17395d391ba1d0aff893340c08c5ca7cbe6354fb309eca077` |
| `vps/radar.py` | 131 | `0ddb844cb783a82a0dc0e35c358f57606bce39a53ec64258b7de527cc872c8ff` |
| `vps/run.py` | 633 | `147a65a049e1f534640c6d7e9c4efd32cca7597865bd510ab469117ee4e8de51` |
| `vps/score.py` | 1143 | `4c23e110aadf40336a1f17934b96dfdea019dd0b3cc5570d042b826f2b4806e8` |
| `vps/selftest.py` | 10613 | `bc2950802fe4f947b8761ad1991a7f4cd698dc0f494920d69c95aefa5aa30472` |
| `vps/stop.py` | 57 | `c55b4455e18e012a950700e7985b30e66a6c9215c2442f0761c205b79c5df588` |
| `vps/units/crypto-radar.service` | deleted | — |
| `vps/units/crypto-radar.timer` | deleted | — |
| `vps/units/crypto-run.service` | 36 | `8d3a11b57de9670058b9156f1f390f0b4bdec761417e8aa91abc203596a6cdd5` |
| `vps/units/crypto-score.service` | 20 | `af25bb2bcdf9c85703e9cdd97b793cd7a3a6714396405a62c28bdd09ab36f811` |
| `vps/units/crypto-whales.service` | 27 | `74aa896e8a1344a1e0f8a84565fa2a72831a0db719a50957ff8b277e3b919236` |
| `vps/whales.py` | 1923 | `71ca8ba53f272dfcdf9ca33b6549272825b4d4656a49cf83e6fb35634468c385` |

---

## 7. Commit Message

```
TZ-112: ten places of whales, one order for every coin, plain spools, the August instruments retired
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **Each defect on the old text, gone on the new:** the five programs stopped by a directory, a link, a pipe and a giant under a
  request's name; the whale 44 % under his peak shown like any other.
- **The new bot's first start against the real exchange,** its Telegram a list: ten accounts, one message, the fourth button red;
  then the old bot started on the state it left.
- **The new message on Binance's own archive, each day from 12.11.2026 to 01.01.2027,** the hundred coins of each day included: 38
  messages, 71 entries, every score and stop the archive's own by `ARCHITECT-PROOF.py order`, none of the hundred's left out.
- **One hundred and sixty-seven one-line mutations** of the changed programs, every one red.
- The selftest under Python 3.11, 3.12 and 3.13; the gate's eleven steps in a clean environment with `numpy` alone, and red on §3's
  break; `systemd-analyze verify` on every unit that stays; the press of both trees at 36 random past minutes, every field equal but its seconds, and its ladder
  on 200 000 random cards.
- `kit open TZ-112` and `kit stage TZ-112` on a fresh clone of this delivery's final tree — its `host` block apart, which passes on
  the VPS alone — then V2 and V3's selftest there; `kit caps` on this file; `kit grow` on the map and the contract.
