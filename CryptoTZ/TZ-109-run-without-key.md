# TZ-109 — an analysis run holds no key to `main`; a unit that stands still is told; a refused tree never stands in the clone

**Contract:** v39 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-109-run-without-key.md`
**Report:** `CryptoReports/TZ-109-run-without-key-report.md`
**Class:** branch TZ (contract §8) — it authorises eighteen repository files besides its report.
**Branch:** `claude/tz-109-run-without-key`
**Host:** the VPS — H1 to H3 exist only there.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs the
checks, one negative control and three fixed readings, and judges nothing.
**Base:** `main` after the merge of pull request #93 — `index.html` and `bench/render_bench.py` as `826c6a2` carries them,
`vps/` as `e6a2c84` left it — with this delivery's contract v39 and map.
**Rests on:** map §11 and §10 rows «The model session holds the key that writes `main`», «A board's long lines run off the
phone's screen», «What a session leaves in its home reaches the next one», «No unit says that it failed», «A refused vps tree
still runs», «Four quick presses stop the button» and «The VPS's main checkout cannot fast-forward»; inv. 7, 22, 38, 42, 51
and 72; contract §4b, §7 items 6, 10 and 14, §7b items 1, 2, 4, 12 and 15, §8, §9.
**Previous TZ:** TZ-108, pull request #93, accepted on 31.12.2026.
**Trigger:** `EXECUTE TZ-109`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-31-d.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-31-d.**` |
| direction engine | `### 3.12 Direction engine — veto cascade` |
| catalyst registry | `### 3.15 Catalyst registry` |
| exhaustion measure | `### 3.16 List exhaustion — the day-range measure` |
| analytical engine | `## 11. Analytical engine` |
| squeeze block | `### 3.17 «РИСК ВЫНОСА» — the day's own risk` |
| newest invariant | `74. **A chat is handed off only under a marker` |

| File | Lines | MD5 |
|---|---:|---|
| `index.html` | 4224 | `1803f9e425419d66db9b26861fd27593` |
| `main.py` | 518 | `0e3ead8c300d2ee6783303c4bf2fb6b5` |
| `catalysts.json` | 17 | `f9b2dd4a3594134b2b7b603de19075c3` |
| `bench/exhaustion-calibration.txt` | 175 | `3b8730b254467c9df4c0a845a0f3cfb3` |

Files this TZ's gate adds:

| Added file | Lines | MD5 | Required |
|---|---:|---|---|
| `index.html` | 4224 | `1803f9e425419d66db9b26861fd27593` | equal — §6's patch is written against these bytes |
| `bench/render_bench.py` | 1230 | `819ba89042caa9062346635f9a153c2c` | equal — the same |
| `vps/run.py` | 648 | `3958be52c122af75b7526c2254b25528` | equal — the same |
| `vps/selftest.py` | 9256 | `cbe31c2c1b92252cc887c78360cef72d` | equal — the same |
| `ANALYST-INSTRUCTIONS.md` | 2031 | `86407048d6ea5a905b98a52a58f331cc` | equal — the selftest reads it |

A difference in either of the first two means pull request #93 is not merged: BLOCKED, and the closing message says that
merge is what unblocks it.

The map itself: 2769 lines, MD5 `b2deaa4489162aac9308155ab4d6c171` — reported, not enforced.

---

## 1. Goal and scope

The rows of map §10 the header names say what each defect was and what it cost. What §6's patch makes of them:

- **The key.** `vps/run.py` and `vps/writer.py` give their files to `common.hand_over()`; `vps/push.py`, under
  `crypto-push.service` as `cryptopaper`, puts on `main` what its `TABLE` names and nothing else (map §11).
  `crypto-run.service` loads no deploy key. The session's state and new day logs are taken from its clone once the answer is
  out, committed there or not; whatever else it changed is named in the journal and stays off `main`.
- **The run's home.** The CLI starts with `--setting-sources project`: a hook, a memory file or a server an earlier session
  left in that home does not reach the next one.
- **A unit that stands still.** `vps/health.py`, every hour at :40, asks systemd for every unit of `vps/units`; one that stood
  still at two reads in a row is told to the owner once a day by what he loses with it, and the run's usage record carries the
  reading as `units`.
- **Quick presses.** `crypto-run.service` may start twenty times in a minute, where it could start three in ten.
- **A refused tree.** `vps/deploy.sh` tries a new tree on a copy of `main` beside the clone by `install.sh --test`, and only
  then fast-forwards and installs by `install.sh --tested`. An installer that knows no `--test` is an older tree's, put back by
  a rollback: it tests the tree itself as it installs.
- **The test of a tree.** `vps/selftest.py` lets git reach no address but a local one: the tree under test may be the broken
  one, and the host it is tested on can push.
- **The page.** The board's five long sentences wrap inside the phone's screen.

### Files to Create
`vps/push.py`, `vps/health.py`, and in `vps/units/`: `crypto-push.path`, `crypto-push.service`, `crypto-health.timer`,
`crypto-health.service` — by §6's patch.

### Files to Modify
`vps/common.py`, `vps/run.py`, `vps/writer.py`, `vps/states.py`, `vps/cleanup.py`, `vps/deploy.sh`, `vps/install.sh`,
`vps/manifest`, `vps/selftest.py`, `vps/units/crypto-run.service`, `index.html`, `bench/render_bench.py` — by §6's patch and
nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
V3's `install.sh --test`, which installs nothing; H1 and H2, which read; H3, which renames one untracked settings file of
`/root/crypto-auto`, adds its name to that clone's `.git/info/exclude` and fast-forwards its `main`. No unit is started,
enabled or installed (item 15), nothing under `/var/lib`, `/var/spool` or `/srv` is written, and no message is sent.

### Not touched
`main.py`, `catalysts.json`, `states.json`, `journal/**`, every other bench, every workflow, `analyst/**`, the map, the
contract, the methodology, the kit and `ARCHITECT-PROOF.py`. `analyst/log/2099-01-01.md`, where it still stands, is a stray
file of the Architect's test which the Boss removes: it is left alone.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline, exit 0: `render_bench: 123 scenarios, 36061 checks, 0 failures` and `selftest: sections 45 checks 1673 failed 0 empty 0` | the runner's log of TZ-108's branch (map §0) and the Architect's runs of the merged tree |
| G2 | After it, exit 0: `render_bench: 123 scenarios, 36078 checks, 0 failures`; `selftest: sections 46 checks 1817 failed 0 empty 0`, then `install: test passed`; section O reads 46 where it read 45, AT 143 is new, no other line differs | the Architect's runs of the patched tree under Python 3.11, 3.12 and 3.13, and under systemd 255 through the deployer itself |
| G3 | On the runner, the implementation's push: `Bench gate` success, all 14 steps; every count as map §0 lists it but step 10's, which is G2's | the Architect's run of the 14 commands on the patched tree |
| G4 | The negative control: locally exit 1 and `36078 checks, 16 failures`; on the runner failure at the step «Отрисовка списка целиком (render_bench.py)» and at no step before it; after the revert success | the Architect's run of the same one-line break |
| G5 | H1 exits 0 with `health: units=33`, and `still=` names `crypto-health.timer:inactive` and `crypto-push.path:inactive`, not installed before the merge | the program's own reading on the copy of the server. **Any other unit it names stands still on the host today:** it goes under `## Pre-existing Issues` with its word, and does not stop the push |
| G6 | H2 registers nothing: names, owners, sizes and days, no content | a reading for the TZ that gives each run its own home (map §10). A name there that a shell, git, Python or the CLI loads at a start — `.bashrc`, `.profile`, `.gitconfig`, `.config/git`, `.local/lib`, a settings, memory or agent file under `.claude/`, a hook that is no sample, an alias, `core.hooksPath`, an origin that is not this repository's — goes under `## Pre-existing Issues`; nobody opens or removes it |
| G7 | H3 exits 0, its two hashes equal | `kit ready`'s rule for a session on that checkout. Claude Code reads the mode that file sets from neither name, so no session starts otherwise: the Architect's reading on CLI 2.1.355 |

**H1 to H3 stand apart from the patch:** one that fails, or that the session's own harness refuses, is reported with its log
and stops nothing else; no other way to do it is tried.

---

## 3. Run order

1. **`kit open TZ-109`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log bench-base -- python3 bench/render_bench.py` and `kit log selftest-base -- python3 vps/selftest.py`
   — G1.
3. **`kit stage TZ-109`**, then V1–V4 (§4), then a commit with §7's message; note its SHA as `<impl>`.
4. Push: `git push -u origin claude/tz-109-run-without-key`; the `Bench gate` it starts is watched to its end — G3. **A run is
   found by its commit, never as the newest** — an empty line means it is not registered yet and is asked again — and then
   watched by its id:

```
gh run list --workflow "Bench gate" --event push --commit "$(git rev-parse HEAD)" --json databaseId -q '.[0].databaseId'
python3 -I EXECUTOR-KIT.py log ci-impl -- gh run watch <id> --exit-status --interval 20
```

5. **The negative control** — G4: the first line breaks one line of the page and exits 1; the second pushes the break, whose
   run is found and watched the same way to its red end, as `ci-negative`; the third reverts it, pushes and prints nothing,
   and that run is watched to its green end, as `ci-revert`:

```
sed -i 's/bd-v bd-txt"/bd-v"/' index.html; python3 -I EXECUTOR-KIT.py log negative -- python3 bench/render_bench.py
git commit -qam "TZ-109: negative control for the gate, reverted by the next commit" && git push -q
git revert --no-edit HEAD >/dev/null && git push -q && git diff --exit-code <impl> HEAD
```

6. A pull request titled `TZ-109: an analysis run holds no key to main, and a unit that stands still is told`, its body naming
   this TZ — or contract §8's fallback.
7. **H1, H2, H3**, below, from the branch's tree.
8. `kit usage TZ-109` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-109`; the
   report to `main` by `git push origin HEAD:main`; `kit clean TZ-109`; the closing message.

**H1 — the units as they stand · H2 — the run's home by its names · H3 — the main checkout on `main`.** Each one line, run as
written; the report carries H1's and H3's logs in full and of H2's the names G6 asks for:

```
python3 -I EXECUTOR-KIT.py log health -- python3 -B vps/health.py --dry-run
python3 -I EXECUTOR-KIT.py log run-home --sh -- "cd /var/lib/cryptorun && find . -mindepth 1 -maxdepth 2 -not -path './crypto-auto/*' -printf '%M %u %s %TF %P\n' | sort -k5; ls -A crypto-auto/.git/hooks | grep -v '[.]sample$'; git config --file crypto-auto/.git/config --name-only --list | sort -u; git config --file crypto-auto/.git/config --get-regexp '^remote[.]origin[.]'"
python3 -I EXECUTOR-KIT.py log main-checkout --sh -- "cd /root/crypto-auto && mv -n .claude/settings.json .claude/settings.local.json && { grep -qxF .claude/settings.local.json .git/info/exclude || echo .claude/settings.local.json >> .git/info/exclude; } && git merge -q --ff-only origin/main && git rev-parse main origin/main && git status --porcelain"
```

---

## 4. Validation

- **V1.** `kit stage TZ-109` — PASS, the eighteen files of §6's second table at their lines and SHA-256.
- **V2.** Syntax — exit 0, then `rm -rf bench/__pycache__ vps/__pycache__ __pycache__`:

```
python3 -I EXECUTOR-KIT.py log syntax --sh -- "python3 -m py_compile main.py bench/render_bench.py vps/*.py && bash -n vps/deploy.sh && bash -n vps/install.sh && python3 -c \"s=open('index.html',encoding='utf-8').read(); a=s.index('<script>')+8; open('/tmp/kit/page.js','w',encoding='utf-8').write(s[a:s.index('</script>',a)])\" && node --check /tmp/kit/page.js"
```

- **V3.** `kit log bench -- python3 bench/render_bench.py` and `kit log selftest -- bash vps/install.sh --test` — the
  deployer's own test of this tree, units included, on the host it will run on — exit 0 and G2; then this, which prints the
  lines G2 names and no other (its exit is 1, `diff`'s own), and `rm -rf vps/__pycache__`:

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4, the closed functions** — run before the commit: exit 0, 13 lines, each counting 2:

```
python3 -I EXECUTOR-KIT.py log closed --sh -- 'for f in scoreCandidate momentumScore qualityScore scoreFinish tradeGeometry marketRegime directionVerdict leverageDecision invalidationInfo protectionPlan liqPrice liqTouchProb residual7; do for t in origin/main:index.html :index.html; do git show $t | awk -v f="$f" "\$0 ~ \"^function \" f \"[(]\" {p=1} p {print; n++} p && /^}/ {p=0} END {exit !n}" | sha256sum | cut -c1-16; done | sort | uniq -c | sed "s/\$/ $f/"; done'
```

- **V5.** The runner — G3 and G4, each run's id, commit and conclusion under `## CI Execution`, or that it could not be read
  (contract §9). No CI step executes `vps/selftest.py`: its run is this host's.
- **V6.** `kit units` — PASS; `git status --porcelain --untracked-files=no` after the last commit — no line.
- `kit close`'s `secrets` step may warn of token patterns in `vps/selftest.py`: they are built at run time and are no value.

---

## 5. Parameters

| Name | Value | Derived from |
|---|---|---|
| `PUSH_TAKEN_S` · `PUSH_WAIT_S` | 30 · 240 s | on the copy of the server a hand-over took 1.1 s; GitHub refusing every try, 38 s; nobody serving the spool, three hand-overs given up in 93 s, the answer already out |
| `TRIES` · `PAUSE_S` · `GIT_S` | 3 · 5 s · 60 s | a push `main` refused is made again on `main` as it then stands; the shallow clone is 10 MB |
| `MAX_BYTES` | 4 MiB a file | the largest file of `TABLE` on `main` is the payload, 0.3 MB |
| `LOOP` | 6 restarts between two reads | a source's bad minute makes one or two |
| start limit | 20 in 60 s | no hand reaches it, and a program that cannot start still does |
| `WIDE` | 24 characters | on the bench's boards a figure takes up to 21, a sentence from 48 |

**What the merge does.** Pages serves the page at once. Within five minutes the deployer installs `vps/` behind the selftest:
the push spool, `crypto-push.path` and `crypto-health.timer`, the run's unit without the key. The next press proves the way:
its log, state and usage reach `main` from the carrier. **A rollback is this pull request reverted,**
done once on the copy of the server: the four units gone, the run's unit with its key again, the button active; contract §4b
step 8 pushes from the session again where `vps/push.py` is absent.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-109-run-without-key.patch` | 108019 | `a163caf58dddc2286c78c07eb477defbec04e962c26845a4fc6508562926cf52` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `bench/render_bench.py` | 1249 | `81dce30b928f8077dfc639a71c1f4679e307cd015440ea8431733fdddb871c67` |
| `index.html` | 4225 | `79c819436fc6d75f7894488d83d5118b8554c1b146cc6cde16ce3e4717f01cda` |
| `vps/cleanup.py` | 202 | `04d2974b45bab1f4fb35774c5a58856f13067bc89dbfc79b58231216f0f69017` |
| `vps/common.py` | 552 | `2251ca81fd7c1cd7d1c7ed250272007ab22111e5958a02de6cf5684abcfb86cc` |
| `vps/deploy.sh` | 165 | `6ddc063dd47a245a6e374539e347a80a76baa0b1ea75ea933d0b0b2d9f48f88e` |
| `vps/health.py` | 127 | `85a3c14539f55148e645fcd3b1546fb8e2ac5cfff6aa13e6192ba3ac09d9b104` |
| `vps/install.sh` | 349 | `6cf74b04e3cf2780a6e690a8e1acc682c7e55ee0da0b63276efc40a6a75d43f9` |
| `vps/manifest` | 20 | `cc72cb9988ac8353b29b161223e63c52696443f4cb0bcfdcba850b9221eafd3c` |
| `vps/push.py` | 199 | `e442b53c58a12fb31826c130c355a2ff69b6a1c470f3aa2f6c15a3a10bec4e43` |
| `vps/run.py` | 650 | `4722e74233adfd426a19dd9507e8ceb6b195d50774b9681800f14d77cfc362a6` |
| `vps/selftest.py` | 9783 | `878ac8999f07d608ced0f4a2449dc14bac4379dc8814fc4fdda69ee3466383ca` |
| `vps/states.py` | 166 | `4a7e72177a835f8dfaa16e0c00e9c6afb4ed6c970219f340faec1f4fc548e4fc` |
| `vps/units/crypto-health.service` | 18 | `8142e7887c96dd90836781d38bcb0c65f49f7b40b0cced9a2f07e03938e30d4e` |
| `vps/units/crypto-health.timer` | 9 | `9188a091c97ebba64067b936076bdb33905d0150f97258ca1f9c399ee844941c` |
| `vps/units/crypto-push.path` | 9 | `e242b284042c852101eb3dbce749911b03cd34b46d871d62038bf4af846289d3` |
| `vps/units/crypto-push.service` | 26 | `1f82b62fb16364602db2d2f7fc11597fa14aabe4d6b0b35d56c87064176f9f57` |
| `vps/units/crypto-run.service` | 36 | `1d060b78e938e10e82f0ef0672c9355b32a03e90634394ec9b52d7e5bc9ac24d` |
| `vps/writer.py` | 154 | `d89594a1e723d58a230ce6a21105c7933dd3cf3b8beaa954e0a5f643b16cc812` |

---

## 7. Commit Message

```
TZ-109: an analysis run holds no key to main — a carrier without a model takes its files there; units that stand still are told; a new tree is tried beside the clone; the board's long lines wrap
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defects on the old tree, on a copy of the server under systemd 255 with a stand-in for GitHub:** a session read the
  deploy key and put a line into the page on `main`; the fourth quick press failed `crypto-run.path`; a red tree stood in the
  clone. **On the new, installed by the old deployer:** the key out of the session's reach, the page intact, the log, the
  state and the usage on `main`; eight quick presses served; the red tree refused and the clone unmoved.
- **The pinned CLI itself through that whole press,** a stand-in answering for the API: a hook and a memory file planted in the
  run's home reached the model under the old arguments and not under the new; every request from a clean home byte for byte
  the same.
- **Forty-seven one-line mutations, each red,** run without a network and with every git process traced. An earlier round
  had a network, and a carrier broken on purpose put the test's own file on `main` (`168af36`). Hence the selftest's rule of
  §1: under it no variant asked for a far address but the one the rule itself was cut from.
- **Every other output equal:** the board's 180 real scenarios at 360, 375, 390 and 430 px — 756 lines past the edge before,
  none after, no other row moved; the thirteen closed functions unchanged.
- The 14 commands of the gate, and the selftest under Python 3.11, 3.12 and 3.13.
- `kit open TZ-109` and `kit stage TZ-109` on a fresh clone of this delivery's final tree — its `host` block apart, which
  passes on the VPS alone — then V2 to V4 and G4 there; `kit caps` on this file; `kit grow` on the map and the contract.
