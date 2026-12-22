# TZ-96 — the analysis run on Opus 5.6 and Sonnet 5.6, on the CLI that knows them

**Contract:** v35 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-96-run-models-5-6.md`
**Report:** `CryptoReports/TZ-96-run-models-5-6-report.md`
**Class:** branch TZ (contract §8) — it authorises three repository files besides its report.
**Branch:** `claude/tz-96-run-models-5-6`
**Host:** the VPS — R1 and R2 exist only there.
**Model:** Sonnet 5.6 · medium, or Sonnet 5.5 where this host's CLI does not offer it — the code is §6's patch, written
and run by the Architect; the session takes two readings, applies the patch, runs the checks and judges nothing.
**Base:** `main` at `d4b694e` with this delivery's uploads — the map and the methodology at `2026-12-22-a`; `vps/` as
TZ-94's merge left it.
**Rests on:** map §10 rows «The assistant's build sequence» and «The run spends its account on reading»; inv. 7 and 46;
contract §7 items 6, 9 and 14, §7b item 15, §8, §9.
**Previous TZ:** TZ-95, merged at `78f8c6e`.
**Trigger:** `EXECUTE TZ-96`, with nothing under it: no credential arrives and the Boss is asked for nothing.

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

`index.html` differs where TZ-97 merged first: reported, and nothing here reads it.

Files this TZ's gate adds:

| Added file | Lines | MD5 | Required |
|---|---:|---|---|
| `vps/run.py` | 547 | `178e468b1f038886a98de7b4a618f99c` | equal — §6's patch is written against these bytes |
| `vps/install.sh` | 338 | `4558171bda9444c83177d4be2bcbf13e` | equal — the same |
| `vps/selftest.py` | 7108 | `10705e448f6414e52de7af0a81fd02e2` | equal — the same |

The map itself: 2798 lines, MD5 `cd507f18a9810002cef71c04ee8f6b91` — reported, not enforced.

---

## 1. Goal and scope

**The owner's order of 22.12.2026:** the newest Opus and Sonnet wherever the system really uses them, for the highest
quality of the analysis. `vps/run.py` is the one place in the repository that names a model; the press, the book, the
scorecard, the radar and the watchers run none. Anthropic released `claude-opus-5-6` and `claude-sonnet-5-6` on
21.12.2026 at the prices of 5.5, and Claude Code knows them from 2.1.354 on.

**The ids cannot move alone.** Run by the Architect against a local stand-in for the API, the pinned 2.1.308 treats both
new ids as unknown models — a 200 000-token window and 32 000 output tokens, where 2.1.355 gives them 1 000 000 and
128 000. And 2.1.355 changes one default: a subagent whose call names no effort no longer runs at the session's level
but at its model's own, `medium`; `CLAUDE_CODE_SUBAGENT_EFFORT` holds it, and a call that names a level keeps its own.

- **`vps/run.py`** — `MODEL` `claude-opus-5-6`, the trader and the sheriff; `HUNTER_MODEL` and `HELPER_MODEL`
  `claude-sonnet-5-6`, the two hunters and the page reader; `CLI_VERSION` `2.1.355`; new `SUBAGENT_EFFORT`, one
  variable at `EFFORT`, which `claude_env()` hands to the session beside `PINS`. `EFFORT` stays `high`.
- **`vps/install.sh`** — the same version and the SHA-256 of its one file.
- **`vps/selftest.py`** — section O: the ids of its checks and fixtures, and one new check, that `SUBAGENT_EFFORT` is
  that one variable at `run.EFFORT`; the check on the stub session's environment now covers it.

### Files to Create
None.

### Files to Modify
`vps/run.py`, `vps/install.sh`, `vps/selftest.py`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
R1 reads free space. R2 fetches npm's package into one temporary directory under `/var/tmp`, hashes its file, starts it
once with `--version` and removes the directory. No unit, timer or service is started, stopped, enabled or installed,
no analysis is started and the run's login is not touched (items 6 and 15): the deployer installs the merge.

### Not touched
The methodology, the map, the contract, the kit, every other file of `vps/`, every unit, `analyst/**`, `index.html`,
`main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| R1 | at least 1 048 576 KiB available on the file system of `/usr/local/libexec/crypto-auto` and on that of `/var/tmp` | the package is 165 695 751 bytes and its file 326 361 776, both beside the version in place until the new one is; TZ-72 read 11 847 512 KiB on this host |
| R2 | exit 0; the file's SHA-256 `74c5538dddbdbacc701f55ada9b49f5b28790929678fcefe7e2e0c0331e48eb2`; the line `2.1.355 (Claude Code)` | the Architect's download of the same URL on 22.12.2026, its SHA-512 equal to the `integrity` npm publishes, and its own `--version`; that the build starts on this host's processor is what only this host can answer |
| G1 | Baseline: `selftest: sections 38 checks 1208 failed 0 empty 0`, `section O: checks 39 failed 0` | the Architect's runs of the base under Python 3.11, 3.12 and 3.13 |
| G2 | After it: `selftest: sections 38 checks 1209 failed 0 empty 0`; one section line differs from G1's, `section O: checks 40 failed 0` | the Architect's runs of the patched tree under the same three, with the methodology at `2026-12-11-a` and at `2026-12-22-a`; six mutations turned it red (§8) |
| G3 | Registers nothing; **the reading:** the first press after the merge — its `analyst/press/<stem>-usage.json` names the two new ids alone in `models`, both hunts and the sheriff complete | the Architect's, from the repository |

---

## 3. Run order

1. **`kit open TZ-96`.** Any FAIL is BLOCKED (contract §4a step 3). A `WARN` that TZ-97 exists is expected: the two
   were delivered together and neither waits for the other.
2. **R1:** `df -Pk /usr/local/libexec/crypto-auto /var/tmp`. Less than its bar on either: BLOCKED.
3. **R2,** one command; any part of its gate missing is BLOCKED, and the report quotes the log's last lines.
   `ls -d /var/tmp/tz96.*` finds nothing afterwards:

```
python3 -I EXECUTOR-KIT.py log cli --sh -- 'd=$(mktemp -d /var/tmp/tz96.XXXXXX) && trap "rm -rf $d" EXIT && curl -fsS --max-time 900 -o $d/c.tgz https://registry.npmjs.org/@anthropic-ai/claude-code-linux-x64/-/claude-code-linux-x64-2.1.355.tgz && tar --no-same-owner -xzf $d/c.tgz -C $d package/claude && sha256sum $d/package/claude && HOME=$d DISABLE_AUTOUPDATER=1 $d/package/claude --version'
```

4. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
5. **`kit stage TZ-96`**, then V1–V4 (§4), then a commit with §7's message.
6. Push: `git push -u origin claude/tz-96-run-models-5-6`.
7. A pull request titled `TZ-96: vps — the run on Opus 5.6 and Sonnet 5.6, on Claude Code 2.1.355`, its body naming
   this TZ — or contract §8's fallback.
8. `kit usage TZ-96` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-96`;
   the report to `main` by `git push origin HEAD:main`; `kit clean TZ-96`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-96` — PASS, the three files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax --sh -- "python3 -m py_compile vps/run.py vps/selftest.py && bash -n vps/install.sh"` — exit 0.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then this, which prints section O's pair and no
  other (its exit is 1, `diff`'s own):

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4.** `grep -rn "claude-opus-5-5\|claude-sonnet-5-5\|2\.1\.308" vps/run.py vps/install.sh vps/selftest.py` — two
  lines, both comments of `vps/run.py` that record what 2.1.308 did: no assignment and no fixture.
- **V5.** `git status --porcelain --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).

---

## 5. Parameters

| Role | Id | Effort | Set by |
|---|---|---|---|
| the trader | `claude-opus-5-6` | `high` | `MODEL`, `EFFORT` |
| the LIST and BOOK hunters | `claude-sonnet-5-6` | `high` | the call's `sonnet` alias and `effort`; `SUBAGENT_EFFORT` where a call names none |
| their search sub-calls and the page reader | `claude-sonnet-5-6` | the caller's | the hunter's own id; `HELPER_MODEL` |
| the sheriff | `claude-opus-5-6` | `xhigh` | the session's id, the call's `effort` |

**What the merge does on the host, by the installer as it stands:** the selftest, then the new file fetched, checked
against the pin and renamed into place, then the old version's directory removed. A fetch that fails installs nothing,
the Boss is told once and the next tick tries again; until it succeeds a press starts no session. **Reverting this pull
request is the whole rollback:** 2.1.308 is still on npm at the SHA-256 the old script carries.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-96-run-models-5-6.patch` | 14202 | `f789af52091859c51d9c9f511070f9319de11c97eb95019a08c24196e59558af` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/run.py` | 552 | `aaa992dd215244a6a9678597494763c7ac56a0602e381dc5f78c19b011037604` |
| `vps/install.sh` | 338 | `efb15fd02dc525770d243ab93e4aa92d3717edd6d703033b816ba3a407d5d0a5` |
| `vps/selftest.py` | 7113 | `a235ace391006e65a543b8a954e2970574cb37b690965fcca2f700ad97869747` |

---

## 7. Commit Message

```
TZ-96: vps — the run on Opus 5.6 and Sonnet 5.6, on Claude Code 2.1.355
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- The selftest of the base and of the patched tree under Python 3.11, 3.12 and 3.13: G1 and G2 on every one.
- Six mutations, each turning G2 red: the trader left on 5.5; the hunter left on 5.5; the page reader on another id; the
  subagents' effort not handed on; the installer left on 2.1.308; `run.py` left on 2.1.308.
- `install_cli` of the patched `vps/install.sh` against npm's real registry into an empty directory: installed, the hash
  equal to the pin. Then `run.py` itself with that file against a local stand-in for the API that answers a scripted run
  and holds no credential: exit 0, the answer delivered, `models=claude-opus-5-6,claude-sonnet-5-6 unpinned=-`; on the
  wire the trader `claude-opus-5-6` at `high`, the hunters — the call that names an effort and the one that does not —
  the search and the page reader `claude-sonnet-5-6` at `high`, the sheriff `claude-opus-5-6` at `xhigh`, 128 000 output
  tokens each. The largest resident set of the session was about 160 MB against 315 MB on 2.1.308, on the Architect's
  machine; the host's own figure is the first press's.
- `kit stage TZ-96` on a fresh clone of this delivery's tree, then V2 to V5 there; `kit caps` on this file; `kit grow` on
  the map and the methodology.
