# TZ-98 — a press starts while sessions sit in the server's memory, and the finished ones leave it

**Contract:** v35 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-98-press-starts-on-swap.md`
**Report:** `CryptoReports/TZ-98-press-starts-on-swap-report.md`
**Class:** branch TZ (contract §8) — it authorises four repository files besides its report.
**Branch:** `claude/tz-98-press-starts-on-swap`
**Host:** the VPS — R1, R2 and R3 exist only there.
**Model:** Sonnet 5.6 · medium, or Sonnet 5.5 where this host's CLI does not offer it — the code is §6's patch, written
and run by the Architect; the session takes three readings, applies the patch, runs the checks and judges nothing.
**Base:** `main` at `eb4eaf8` with this delivery's uploads — the map at `2026-12-22-c`; `vps/` as TZ-96's merge left it.
**Rests on:** map §10 rows «A press is refused while finished sessions hold the memory» and «The assistant's build
sequence»; inv. 7; contract §7 items 6 and 14, §7b item 15, §8, §9.
**Previous TZ:** TZ-97, merged at `561d8d4`; TZ-96 at `4f7f3b7`.
**Trigger:** `EXECUTE TZ-98`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-22-c.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-22-c.**` |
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
| `vps/run.py` | 552 | `e9444d2c44dffb8aa75914dccfac48ef` | equal — §6's patch is written against these bytes |
| `vps/cleanup.py` | 110 | `5772afa56f9e3432346672f692527589` | equal — §6's patch is written against these bytes |
| `vps/common.py` | 417 | `d53fca2df10c0ce386b320a8cbc4a0a5` | equal — §6's patch is written against these bytes |
| `vps/selftest.py` | 7113 | `5947410acfddf3b91666173f1be82501` | equal — §6's patch is written against these bytes |

The map itself: 2799 lines, MD5 `059ae5ad8461271a994780d79809c406` — reported, not enforced.

---

## 1. Goal and scope

**The owner's order of 22.12.2026:** his press of that day was refused — «Анализ не запущен: память сервера занята
другой сессией.» — for the first time; find what fills the server and make it work **without a larger server**.

**The refusal is the gate's, not the host's.** `admissible()` asked `MemAvailable` alone for the run's resident part, at
least 224 MiB with the reserve. That figure leaves out what an idle process holds and the kernel would move to swap, and
this host has 3.1 GB of it. What sits there: a Claude Code session opened from the phone stays a process until it is
archived, because Claude Code ends none by itself — TZ-54 read two servers and seven sessions on 01.10.2026, 652 MB
resident and 1.1 GB swapped. On 03.10.2026 a run was admitted by 5 MB.

- **`vps/run.py`** — `admissible()`: where memory falls short, free swap that covers the whole budget, both numbers of the
  unit, admits. `--limits` first ends the finished sessions, then reads the memory. `ADMISSION_MAX_S` 1 800 → 300: only a
  host whose swap is spent refuses now, and the owner learns it in five minutes.
- **`vps/cleanup.py`** — `finished_sessions()`: this project's sessions held by a remote-control server, silent for an hour
  by Claude Code's own records and with no process of theirs at work; never the server, a session in the owner's own
  terminal, another project's or one whose records are not found. `end_sessions()`: SIGTERM, then a wait. Daily, and
  before every run. The conversation stays on disk, and by Claude Code's documentation a message brings it back.
- **`vps/common.py`** — the refusal names the remedy: archive the finished sessions and press again.
- **`vps/selftest.py`** — section K gains the sessions and `--limits`; section O the new admission and a refused press.
  Two of its old expectations say what this TZ repeals — memory short, refused whatever the swap — and are rewritten.

### Files to Create
None.

### Files to Modify
`vps/run.py`, `vps/cleanup.py`, `vps/common.py`, `vps/selftest.py`, by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
R1 reads the run unit's own journal lines. R2 lists processes by name, never by command line, and counts the session
worktrees. R3 runs the patched `vps/cleanup.py --dry-run`, which ends and removes nothing. No session, unit, timer or
service is ended, started, stopped, enabled or installed, no analysis is started: the deployer installs the merge.

### Not touched
Every unit file, the budget and `vps/memory-record.txt`, every other file of `vps/`, the methodology, the map, the
contract, the kit, `analyst/**`, `index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| R1 | at least one line `crypto-run: requests=1 admitted=no waited_s=1800`; **the reading:** its start's `limits` line and its `mem_available`, `swap_free`, `memory_max` and `memory_swap_max`. No such line is reported and blocks nothing | the refusal the owner received is written on that path alone |
| R2, R3 | Register nothing; **the reading:** what holds memory, swap and disk, and how many sessions of this project are finished. R3's `sessions_kept` counts this session | the Architect's |
| G1 | Baseline: `selftest: sections 38 checks 1209 failed 0 empty 0`, `section K: checks 2 failed 0`, `section O: checks 40 failed 0` | the Architect's runs of the base under Python 3.12 and 3.13 |
| G2 | After it: `selftest: sections 38 checks 1221 failed 0 empty 0`; two section lines differ from G1's, `section K: checks 9 failed 0` and `section O: checks 45 failed 0` | the same runs of the patched tree; twenty mutations turned it red (§8) |
| G3 | Registers nothing; **the reading:** the first press after the merge — its `analyst/press/<stem>.json` on `main` within five minutes of the press | the Architect's, from the repository |

---

## 3. Run order

1. **`kit open TZ-98`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **R1:**

```
python3 -I EXECUTOR-KIT.py log refused --sh -- 'journalctl -u crypto-run.service --since "2026-12-22 12:00:00 UTC" -o short-iso --no-pager | grep "crypto-run: "'
```

3. **R2:**

```
python3 -I EXECUTOR-KIT.py log memory --sh -- 'grep -E "^(MemTotal|MemAvailable|SwapTotal|SwapFree):" /proc/meminfo; echo "KiB: both, resident, swapped, pid, ppid, name"; awk "/^Name:/{n=\$2} /^Pid:/{p=\$2} /^PPid:/{q=\$2} /^VmRSS:/{r=\$2} /^VmSwap:/{print r+\$2,r,\$2,p,q,n}" /proc/[0-9]*/status 2>/dev/null | sort -rn | head -22; ps -eo pid,etimes,unit --sort=-rss | head -23; df -Pk / | tail -1; ls /root/crypto-auto/.claude/worktrees | wc -l; du -sm /root/crypto-auto/.claude/worktrees | cut -f1'
```

4. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
5. **`kit stage TZ-98`**, then V1–V4 (§4) and R3, `kit log sessions -- python3 vps/cleanup.py --dry-run`, then a commit
   with §7's message.
6. Push: `git push -u origin claude/tz-98-press-starts-on-swap`.
7. A pull request titled `TZ-98: vps — a press starts on swap, and finished sessions leave the memory`, its body naming
   this TZ — or contract §8's fallback.
8. `kit usage TZ-98` and `kit units`; back on step 1's checkout (contract §4a step 7); the report, which copies R1's and
   R3's last lines and R2's log whole; `kit close TZ-98`; the report to `main` by `git push origin HEAD:main`;
   `kit clean TZ-98`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-98` — PASS, the four files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax -- python3 -m py_compile vps/run.py vps/cleanup.py vps/common.py vps/selftest.py` — exit 0.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then this, which prints the pairs of sections K
  and O and no other (its exit is 1, `diff`'s own):

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4.** `git status --porcelain --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).

---

## 5. Parameters

| Name | Value | Why |
|---|---|---|
| `SESSION_IDLE_S` | 3 600 s | a session at work writes a record at every step, and no foreground command of it runs longer than ten minutes |
| `SESSION_WAIT_S` | 10 s | the unit's start allows 90 s; in the rehearsal every session left at once |
| `ADMISSION_MAX_S` | 300 s | waiting does not empty a spent swap; the short-lived units beside the run end within it |
| the unit's floor and budget | 160 MiB and 672 MiB, unchanged | TZ-58's run completed at that floor |

**What the merge does on the host:** the deployer installs it behind the selftest within minutes. The next press, or
03:17 UTC, ends every session of this project silent for an hour — TZ-96's and TZ-97's among them. **Reverting this
pull request is the whole rollback.**

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-98-press-starts-on-swap.patch` | 23768 | `c4fdfa35f1a51bb87a32c9b595fea68b45e3f5cb2db512e0b11ebe290541b7a1` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/run.py` | 567 | `5b04d1e0bf6a031442e9cab62623314a7c9ec16c244cb4f705a0a75d02b2af47` |
| `vps/cleanup.py` | 201 | `6919b0ecc8dd5923c3025a0fd1093e5206e84cb5462685dc2ccb60f80957bc85` |
| `vps/common.py` | 421 | `bf844278a490c61ed0b62e21b0df261ba6f7f37c3e7d42c90ca908312865aad3` |
| `vps/selftest.py` | 7229 | `545ad0bae1aaea713bd6eb93a19e29e1c134da7e6c4b1bace234eed00badb9df` |

---

## 7. Commit Message

```
TZ-98: vps — a press starts on swap, and finished sessions leave the memory
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The host rebuilt in an emulator:** Ubuntu 24.04, kernel 6.8, systemd 255, 1 vCPU, 961 MiB of memory, 3 099 MiB of swap,
  the run and clean-up units as installed, other services holding 330 MiB, a remote-control server with four sessions of
  230 MiB each, and a stand-in for the run's CLI that needs 317 MiB and answers:

| Case | Code | Memory available at the press | Outcome |
|---|---|---|---|
| four sessions silent for 5 h | base | 10 MiB, swap free 2 295 MiB | the owner's refusal, word for word, after 1 801 s |
| the same | patched | 16 MiB | `finished=4 ended=4`, admitted at once, the answer delivered, the server alive |
| four sessions at work | base | 8 MiB | the same refusal after 1 805 s |
| the same | patched | 13 MiB | `kept=4`, admitted at once, the answer delivered, all four alive |
| the swap spent | patched | 24 MiB, swap free 284 MiB | the new refusal after 303 s |
| no session | patched | 490 MiB | admitted at once, no session named |
| the daily clean-up, four silent | patched | 14 MiB, 459 MiB after it | `sessions_finished=4 sessions_ended=4`; run again: 0 |

  No process was killed for memory in any case.
- The selftest of the base and of the patched tree under Python 3.12 and 3.13: G1 and G2 on both.
- Twenty mutations, each turning G2 red — the old refusal, a swap that covers its own part alone, a limit one byte off,
  the server or the owner's terminal taken for a session, another project's, a command at work ignored, missing records
  read as silence, a reused pid, SIGKILL for SIGTERM and the notice without its remedy among them.
- `kit stage TZ-98` on a fresh clone of this delivery's tree, then V2 to V4 there; `kit caps` on this file; `kit grow` on
  the map.
