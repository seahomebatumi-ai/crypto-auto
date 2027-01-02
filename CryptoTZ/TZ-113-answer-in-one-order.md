# TZ-113 — one order in the answer and on the page, and no limit before a signal there

**Contract:** v40 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-113-answer-in-one-order.md`
**Report:** `CryptoReports/TZ-113-answer-in-one-order-report.md`
**Class:** branch TZ (contract §8).
**Branch:** `claude/tz-113-answer-in-one-order`
**Host:** the VPS — V3 and G5 are this host's.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs the
checks and judges nothing.
**Base:** `main` after TZ-112's merge (#97) and this delivery's upload — the files of §0's second table as they stand there.
**Rests on:** map §3.18, §11, §12 and §10 rows «The order of the entries», «What stands between a signal and the owner», «The run
spends its account on reading» and «The day's news of a coin reached no hunt»; inv. 9, 20, 21, 22, 30, 33, 35, 38 and 42;
contract §7 items 10 and 14, §7b items 1, 2, 4, 7, 12 and 15, §8, §9.
**Previous TZ:** TZ-112, pull request #97, accepted on 02.01.2027.
**Trigger:** `EXECUTE TZ-113`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2027-01-02-e.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2027-01-02-e.**` |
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
| `ANALYST-INSTRUCTIONS.md` | 1971 | `63146594ee167fce65debb5faf0321e8` | equal |
| `ARCHITECT-PROOF.py` | 2180 | `ab20e10b168c3ba0d755c810f9b7a8db` | equal |
| `bench/render_bench.py` | 1249 | `949067dda075253c7f568122459e3d59` | equal |
| `vps/book.py` | 582 | `8209ed7c28394bfb273871eed065e3a5` | equal |
| `vps/order.py` | 182 | `cccc5a9a48d77ee59f801bcc02dabb07` | equal |
| `vps/press.py` | 2590 | `c6d66135852144bd21e1a385399df60c` | equal |
| `vps/radar.py` | 131 | `dbc69ca61cfc84d592b884ecd155a5b0` | equal |
| `vps/score.py` | 1143 | `0bd7e367700a7c658b153e566b162949` | equal |
| `vps/selftest.py` | 10613 | `bf2ae3e43ac0ca291d8a2b9ef0c058f7` | equal |
| `vps/states.py` | 166 | `548e7c45539f5037d121caec55f4ef76` | equal |

A difference in a file of `vps/` means that TZ-112 is not merged, one in the Architect's two that this delivery is not uploaded
whole: BLOCKED, and the closing message says which of the two unblocks it.

The map itself: 2158 lines, MD5 `e7d8a1cb4e6c09ba00cb3be55debc75c` — reported, not enforced.

---

## 1. Goal and scope

The owner's order of 02.01.2027 (map §10): no limit before a signal; the coins ranked, the best first; those outside his list by the
same logic, and marked. TZ-112 gave it to the morning message; this TZ gives it to the answer «Анализ рынка» and to the page.

**The answer — `vps/press.py`, `vps/book.py`.**

- **One order.** The day's entries — of the list, Bitcoin among them, and of the hundred largest coins beside it — stand by
  `vps/order.py`'s score with its stars, as in the morning message; then the triggers by their distance; the low entries last, a line
  each, without a size. Ten stand as whole cards and each after them on a line; every other trigger stands on one line, «Ещё ждут».
- **Only a met stop ends a signal.** A price past half its way to the stop, the large players against the side, a leverage under 3×,
  the crowd, a thin day, a target met, a cliff, a contract's last day, the sheriff's word: each is a ⚠️ on the card; none hides, halves
  or moves a trade. The 10 M of turnover, filter 3, three coins a side and Bitcoin left out go.
- **A trade that waits keeps its card once the price has run past its level.** The distance had no side: 48 of the list's 855 signals
  since 2020 had lost their card at 18:00 UTC of their day, the best of them all, and a passed level read «нужно ещё» the wrong way.
- **`final` prints the whole section `ЛУЧШИЕ СДЕЛКИ`,** the trader's catalyst, ⚠️ and reason in their places (`parse_final`), and
  `check` holds the answer to it line by line.
- **The hunters' prompt** names the five best outside entries, the three nearest outside triggers, their CoinGecko ids — of 250 coins
  in one request, where 100 were read — and the searches of the day that stand. The way beyond a BTC line ends no nearer to it than
  one four-hour deviation.
- **A coin named in Chinese is read** (`book.ascii_url()`): TZ-112's first run on the exchange left two of its first look unread, for
  the library and curl were given their names as they stand.

**The page — `index.html`, `vps/states.py`, `bench/render_bench.py`.** On the day the system enters a coin its card and its board stay
open until the stop is met, with the entry's stars and score — its badge too, in place of the August score —, and every doubt stands
under them as ⚠; the day's entries lead in the order of the score (map §3.18).

**The ledger and the alert's words — `vps/score.py`, `vps/radar.py`, `vps/order.py`.** A `now` card lapses at or past its stop or its
target and at no line before; the stars and their legend have one home.

### Files to Create
None.

### Files to Modify
`bench/render_bench.py`, `index.html`, `vps/book.py`, `vps/order.py`, `vps/press.py`, `vps/radar.py`, `vps/score.py`,
`vps/selftest.py`, `vps/states.py` — by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
The baseline and V3, the deployer's own test of a tree, and G5's trial press, as root, the last in `/tmp/trial` alone. No unit is
started, stopped, enabled or installed (item 15): the deployer installs the merge.

### Not touched
`main.py`, `catalysts.json`, every workflow, every other bench and every other file of `vps/`, `analyst/**`, the map, the contract,
the methodology, the kit and `ARCHITECT-PROOF.py`.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline, exit 1: `selftest: sections 49 checks 1909 failed 2 empty 0`, its two `FAIL` lines AF's on `per_page=100` and AQ's on «signals refused today» | the Architect's run of TZ-112's tree beside this delivery's methodology: each is a sentence these programs no longer answer |
| G2 | The patched tree, exit 0: `selftest: sections 49 checks 1998 failed 0 empty 0`, then `install: test passed`; the lines `section AC: checks 32`, `section AF: checks 300`, `section AQ: checks 73`, `section AS: checks 33`, `section AW: checks 57`, each `failed 0`, and no other section's line differs | the Architect's runs of the patched tree under Python 3.11, 3.12 and 3.13 |
| G3 | On the runner, the implementation's push: `Bench gate` success, **11 steps**, the counts 109 · 130 · 372 · 255 708 · 3 424 · 24 692 · 24 598 · 37 800 · 19 605 · 220 598 · 40, in this order | the Architect's run of the eleven commands, `numpy` alone installed; map §0 |
| G4 | The negative control: `Bench gate` red at `render_bench.py`, 16 failures, and green again after the revert | the Architect's local run of it on this tree |
| G5 | The new press against the exchange itself, exit 0: its line carries `gate=0`, `coingecko=ok`, `hundred=ok`, `production=ok` and `book=list_31/31`, and the last line reads `final 0`; else the same command once more, then BLOCKED — but for `hundred=short_…`, whose coins are reported and block nothing | the program's own exit rules and lanes |

---

## 3. Run order

1. **`kit open TZ-113`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline** — G1: `kit log selftest-base -- python3 vps/selftest.py`, then `rm -rf vps/__pycache__`.
3. **`kit stage TZ-113`**, then V1–V3 (§4), then a commit with §7's message; note its SHA as `<impl>`.
4. Push: `git push -u origin claude/tz-113-answer-in-one-order`; the `Bench gate` it starts is watched to its end — G3.
   **A run is found by its commit, never as the newest** — an empty line means it is not registered yet and is asked again:

```
gh run list --workflow "Bench gate" --event push --commit "$(git rev-parse HEAD)" --json databaseId -q '.[0].databaseId'
python3 -I EXECUTOR-KIT.py log ci-impl -- gh run watch <id> --exit-status --interval 20
```

5. **The negative control** — G4: the first line breaks one line of the page and exits 1; the second pushes the break, its run found
   and watched to its red end as `ci-negative`; the third reverts it and prints nothing, its run watched to its green end as `ci-revert`:

```
sed -i 's/bd-v bd-txt"/bd-v"/' index.html; python3 -I EXECUTOR-KIT.py log negative -- python3 bench/render_bench.py
git commit -qam "TZ-113: negative control for the gate, reverted by the next commit" && git push -q
git revert --no-edit HEAD >/dev/null && git push -q && git diff --exit-code <impl> HEAD
```

6. A pull request titled `TZ-113: the answer and the page in one proven order, no limit before a signal`, its body naming this TZ — or
   contract §8's fallback.
7. `kit usage TZ-113` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-113`; the report
   to `main` by `git push origin HEAD:main`; `kit clean TZ-113`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-113` — PASS, the nine files of §6's second table.
- **V2.** Syntax, then G5's trial in a copy of the staged tree — a payload read from the exchange and handed to nobody, the press, and
  `final` with nothing added —, then `rm -rf /tmp/trial bench/__pycache__ vps/__pycache__ __pycache__`. **The report carries the line
  `press:` and the line `final` alone:** the trades they stand for are the market's of that minute, and an implementation run
  publishes none (contract §1):

```
python3 -I EXECUTOR-KIT.py log syntax --sh -- "python3 -m py_compile main.py bench/*.py vps/*.py && bash -n vps/deploy.sh && bash -n vps/install.sh"
rm -rf /tmp/trial && git checkout-index -a --prefix=/tmp/trial/
python3 -I EXECUTOR-KIT.py log trial -- python3 -B -c "import sys, io, contextlib; sys.path.insert(0, '/tmp/trial/vps'); import writer as w, press as p; t = '/tmp/trial'; s = w.payload_symbols(t); a, b, o, ts = w.read_sources(s); w.write_payload(t, w.build_payload(a, b, o, s, ts)); code = p.main(['press', '--tree', t]); code and sys.exit(code); sys.stdin, out = io.StringIO(''), io.StringIO(); contextlib.redirect_stdout(out).__enter__(); done = p.main(['final', '--tree', t, p.newest_press(t, p.datetime.now(p.timezone.utc))]); print('final', done, 'lines', out.getvalue().count(chr(10)), file=sys.__stdout__); sys.exit(done)"
```

- **V3.** `kit log selftest -- bash vps/install.sh --test` — the deployer's own test of this tree — exit 0 and G2.
  **A line `a test writes on the host` is the guard's refusal: nothing was written; it is copied into the report whole and the TZ
  is BLOCKED.** Then this, whose exit is 1, `diff`'s own, and which prints G2's sections and no other, and `rm -rf vps/__pycache__`:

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
| `FULL` | 10 | the whole cards an answer held before, his screen's three messages; every trade past them keeps a line of its own |
| `HUNTED`, `FORWARD_MAX` | 5, 3 | the hunt's price, a search each (map §10, row «The run spends its account on reading»); what it does not reach prints all the same |
| `CG_ROWS` | 250 | the most one request gives |
| the way's floor | `vol × √4 × P` | one four-hour deviation, methodology §4a: nearer than the noise of the candle that decides is no way |

**What the merge does.** Within five minutes the deployer tests the tree and installs `vps/`, and Pages serves the page; its entries
carry their stars from the next daily close, 04:01 in Tbilisi, when `states.json` is written anew. **The first «Анализ рынка» after
it is the first in the new order,** and the exam's count begins from it (map §10). Between this delivery's upload and the merge no
run is started: the methodology on `main` names what only these programs print. **A rollback is this pull request reverted and the
methodology's earlier text uploaded again.**

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-113-answer-in-one-order.patch` | 244348 | `f05698a620d7dfe3e95a45a06b53790e9d5177071bd5977d590310c97c337ba0` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `bench/render_bench.py` | 1285 | `10b15cf79aba93884f3e69c3493b9cba4bdc28efd61a21f79c53c8e2a3f22060` |
| `index.html` | 4250 | `3e403c7ffd24541dee088e223dd69ed5c3a5bf7db3e8460c1b7766ba1df795e2` |
| `vps/book.py` | 595 | `8a3f44d3aae8fa968d05f2bef95027bf92503bf53368e1eddffd74d3303e333b` |
| `vps/order.py` | 201 | `cc96aecd31196cb2572344bf3fcc446381487296f7a06d81785afe66aa249856` |
| `vps/press.py` | 2737 | `06430a135e4432ec339028a86a9533cf32abff3e6978906dfe23a012384dc9b4` |
| `vps/radar.py` | 126 | `62b0a471fc7674492368b013e2b6c4678199bcaf9c617d4931ac3a8eb24a0f63` |
| `vps/score.py` | 1118 | `31a64f7cfc58ace3159b2ee200ee094481c52e31084a2e67dfb3e487581e741f` |
| `vps/selftest.py` | 10847 | `e72960a6fa88df165e4f567c97f5185db919994d077892391876ee69bc96f810` |
| `vps/states.py` | 175 | `89483914e24464402fdfbcacece68f516f54f7e01b04fde68cc9b050f0fc79c6` |

---

## 7. Commit Message

```
TZ-113: the answer and the page in one proven order, no limit before a signal
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defect on the old text, gone on the new:** a list coin whose price has run past its level keeps its card and says which side of
  it the price stands on — on the archive, and on the press of 03.12.2026 where the old text read the wrong way.
- **The two coins of TZ-112's reading:** the old client raises `UnicodeEncodeError` on such a name, the new one is answered.
- **`ARCHITECT-PROOF.py replay`, the press of this tree at random past minutes of the last eight weeks:** 672 minutes, 151 716 figures, none
  wrong — every level, stop, target, score, grade, place, warning and size against code that shares none of the press's own.
- **144 one-line mutations** of the changed programs and the page, every one red.
- **The page against the press** in `render_bench.py`: 146 entries, their side, stop, target, leverage, stars and ⚠ equal to the card's.
- The selftest under Python 3.11, 3.12 and 3.13; the gate's eleven steps in a clean environment with `numpy` alone, and red on §3's
  break; methodology §15's and §16's reading commands on this delivery's text, each under 30 000 bytes.
- `kit open TZ-113` and `kit stage TZ-113` on a fresh clone of this delivery's final tree over TZ-112's merge — its `host` block apart,
  which passes on the VPS alone — then V2's syntax and V3's selftest there, V2's trial on the archive in the exchange's place;
  `kit caps` on this file; `kit grow` on the map and the methodology.
