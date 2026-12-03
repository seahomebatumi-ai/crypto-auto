# TZ-91 — the hunt searches where a card can stand, and every score line counts toward the gate

**Contract:** v35 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-91-hunt-where-a-card-stands.md`
**Report:** `CryptoReports/TZ-91-hunt-where-a-card-stands-report.md`
**Class:** branch TZ (contract §8) — it authorises three repository files besides its report.
**Branch:** `claude/tz-91-hunt-where-a-card-stands`
**Host:** any checkout with Python 3.11 or later — no step reads a host machine; the deployer installs the merge.
**Model:** Sonnet 5.5 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs
the checks and judges nothing.
**Base:** `main` at `07016ee` with this delivery's uploads — the map and the methodology at `2026-12-03-b`; none of the
patch's three files moves with them, and the selftest, which reads the methodology, passes on both revisions (§8).
**Rests on:** map §10 rows «The run spends its account on reading» and «The engine places no order on the exchange»;
methodology `2026-12-03-b` §4, §7 items 63, 72, 90, 91 and 98, and §16; contract §8, §7 item 14 and §7b item 2;
inv. 21, 38, 54, 55 and 73.
**Previous TZ:** TZ-90, merged at `eb059ff`.
**Trigger:** `EXECUTE TZ-91`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-03-b.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-03-b.**` |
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
| `vps/press.py` | 2147 | `3dfe97d25d2257d3f0f49eb68ee0b16d` | equal — §6's patch is written against these bytes |
| `vps/score.py` | 953 | `d3f415cea41bb0526673ca9522500730` | equal — the same |
| `vps/selftest.py` | 6724 | `b0111a220e81bda3d6e3d56997cbc826` | equal — the same |

The map itself: 2781 lines, MD5 `464c2616c95e3ad23f7285c2f411ad52` — reported, not enforced.

---

## 1. Goal and scope

**The row «The run spends its account on reading».** The first press of the new run, 03.12.2026, cost 10.49 USD in
18 turns, 8.53 of it the two hunters' 86 searches. The book held 30 of the 31 list coins; a held coin's event moves no
card (methodology §4), and the 33 list searches moved none. The same answer missed the one systemic story of the day —
the NSA's post-quantum statement of 02.12, on crypto outlets from 18:30Z, eleven hours before the 05:30Z freeze —
because `sys|world`'s query names no crypto. Methodology `2026-12-03-b` cuts the hunt to the list coins whose book state
can carry a card, adds `sys|crypto`, and scopes items 63, 72, 90, 91 and 98 to them; this TZ gives the press the same
scope. On the 03.12 record the prompt's «Turnover order» would have named one coin, LIT, in place of thirty-one.

**The owner's order of 03.12.2026:** he is told how far the scorecard stands from the real-money gate of 100 closed
trades. The count joins the score line of every answer and of every daily alert, from one constant.

- **`vps/press.py`** — `can_card(state)`: true for a flat state or one whose entry is due, false for a hold, an exit,
  `short-history`, `unread` and no state. `hunter_prompt()`: «Turnover order» and «Movers, list» take only the list
  rows `can_card` admits, the movers still measured from the whole list's median; every other line unchanged.
  `state_view(…, search=None)`: with `search`, a `coins` lane is named unread only for a coin in it. `state_items(…,
  search_bases=None)`: item 91's discovery shortfall and its `coins` lanes read under another text count only
  `search_bases`, labelled «Turnover order coins without this run's discovery search»; item 104 and item 99 unchanged.
  `main()`'s `state` mode passes both, from the record's `states`, BTC left out as before. `score_block()`'s «Итог»
  line reads «закрыто N из 100 нужных для проверки (… USDT)», the 100 being `score.GATE_N`.
- **`vps/score.py`** — `GATE_N = 100`, and `T_SCORE` reads «закрыто **N** из 100 нужных для проверки».
- **`vps/selftest.py`** — section AF: the fixture's «Turnover order» without CCC, the hold; a unit world where the
  hold and the exit move most; `can_card`'s cases; item 91 and the view scoped; the `state` command end to end; the
  alert's count; and the score line's registered text (contract §7b item 2).

### Files to Create
None.

### Files to Modify
`vps/press.py`, `vps/score.py`, `vps/selftest.py`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
Nothing. No unit, timer or service is started, stopped, enabled or installed (item 15): the deployer installs the
merge, and the next press runs it.

### Not touched
The methodology, the map, the contract, the kit, every unit and the manifest, `analyst/**`, every other file of `vps/`,
`index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline: `selftest: sections 38 checks 1185 failed 0 empty 0`, `section AF: checks 153 failed 0` | TZ-90's report-2, its V3; the Architect's runs of `07016ee` under Python 3.11, 3.12 and 3.13 |
| G2 | After it: `selftest: sections 38 checks 1193 failed 0 empty 0` — `section AF: checks 161 failed 0` — and every other section's line equal to G1's log | the Architect's runs of the patched tree under 3.11, 3.12 and 3.13, with the methodology at `2026-12-03-a` and at `2026-12-03-b`; 10 of 10 mutations of the patch turned it red (§8) |
| G3 | Registers nothing; **the reading:** the first press after the merge — its prompt's «Turnover order», each hunt record's searches, and its `usage.json`'s turns and `cost_usd` | a reading: the row's three presses, read by the Architect from the repository, never by this session |

**Every derived figure was read on the Architect's own runs, never assumed:** G2's eight new checks are its
`section AF` delta, and each check's expected text is the output the patched code printed on its fixture.

---

## 3. Run order

1. **`kit open TZ-91`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
3. **`kit stage TZ-91`**, then V1–V3 (§4), then a commit with §7's message.
4. Push: `git push -u origin claude/tz-91-hunt-where-a-card-stands`.
5. A pull request titled `TZ-91: vps — the hunt searches where a card can stand; the gate's count in every score
   line`, its body naming this TZ — or contract §8's fallback.
6. `kit usage TZ-91`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-91`; the report to
   `main` by `git push origin HEAD:main`; `kit clean TZ-91`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-91` — PASS, the three files of §6's second table at their lines and SHA-256.
- **V2.** `kit log pycompile -- python3 -m py_compile vps/press.py vps/score.py vps/selftest.py` — exit 0.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then `kit log sections --sh -- "diff <(grep
  '^section ' /tmp/kit/selftest-base.log | grep -v '^section AF:') <(grep '^section ' /tmp/kit/selftest.log | grep
  -v '^section AF:')"` — exit 0, no line.
- **V4.** `git status --porcelain --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).

---

## 5. Parameters

`can_card(st)` — `isinstance(st, dict) and (st.get("state") == "flat" or bool(st.get("entry_due")))`, the press's
reading of methodology §4: an entry due or a flat state's triggers are the only states that print a card, and a
dated event makes a flat coin a forward card, never a held one · «Turnover order» — those rows by 24-hour turnover,
descending · «Movers, list» — the `MOVERS` (3) of those rows furthest from the median 24-hour change of all of `c`,
in `c`'s order on a tie · the `state` mode's search bases — the payload's list rows but BTC that `can_card` admits on
`rec["states"]` · `GATE_N = 100` — map §10's gate, closed trades of the book held after costs · the score line —
«Итог с DD.MM (на DD.MM): закрыто N из 100 нужных для проверки (±X USDT) · открыто M (±Y USDT по закрытию дня)» · the
alert — «📊 Счёт с DD.MM.YYYY: закрыто **N** из 100 нужных для проверки · **±R R** · в плюсе W».

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-91-hunt-where-a-card-stands.patch` | 16352 | `60de4e09cb7d8183f3b28585fa60c132781d6487709cb1bded6c90c74bd450bb` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/press.py` | 2163 | `858a43704e9899fd8ef4f040fa95adffc4790d66f5fac50add1732e387750aef` |
| `vps/score.py` | 957 | `359af9e9c6415d97aac811af9ef7b33893e2c678231c50251da1f2bac77537bd` |
| `vps/selftest.py` | 6757 | `0dd8d0f509c739726ac44d388abed86b800226ec3b53cc0a557f3d38c99b322a` |

---

## 7. Commit Message

```
TZ-91: vps — the hunt searches where a card can stand; the gate's count in every score line
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- The selftest of `07016ee` and of the patched tree under Python 3.11, 3.12 and 3.13, with the methodology at
  `2026-12-03-a` and at `2026-12-03-b`: G1 and G2 on every one.
- Ten mutations, each turning G2 red: «Turnover order» or «Movers, list» back to the whole list; `can_card` admitting
  a hold, or refusing an entry due; item 91 or the view unscoped; the `state` mode's search bases unfiltered; the
  score line's or the alert's count changed.
- `kit stage TZ-91` on a fresh clone of this delivery's tree at `07016ee` with the map, the methodology, this file and
  its patch committed, then V2 and V3 there; `kit caps` on this file.
- The methodology's `sec6_md5` unchanged, `d924d29faa3a2c7c0b5519d8e1f5fc45`, and its hunters' item command prints
  sixteen items; `kit grow` passes on the methodology and on the map.
- On the 03.12.2026 press record, `can_card` over the list's states admits LIT alone.
