# Implementation Report — TZ-98

## Status
COMPLETED. NOT IN EFFECT UNTIL MERGED.

## Inbound Filing
None.

## Scope Executed
Branch TZ. §6's patch applied by `kit stage`; R1, R2, R3; V1–V4; pull request.

## Files Created
None.

## Files Modified
`vps/run.py`, `vps/cleanup.py`, `vps/common.py`, `vps/selftest.py`.

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
The code is the Architect's patch, byte for byte as the manifest states; nothing was hand-edited.

## Validation
Block lines:

- `open: PASS CryptoTZ/TZ-98-press-starts-on-swap.md · shipped 1 file(s)`; `ready`, `number`, `fingerprint`, `host` PASS inside it (`host: PASS the VPS`).
- V1: `stage: PASS branch claude/tz-98-press-starts-on-swap · 4 file(s) staged = manifest` (run.py 567, cleanup.py 201, common.py 421, selftest.py 7229 lines, SHA-256 = manifest).
- V2: `syntax` exit 0, 0 lines, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- V3: `selftest` exit 0, SHA-256 `b6b85b4ffc4ef8bbccfc501fb827fc379d1f3bd5ed5f5dba3c7b39782299f9c1`; `sections` exit 1 (`diff`'s own), SHA-256 `4b85a708defeb0a967012d37d287794641235e35238d9a8723d04195a71bdca6`.
- V4: `git status --porcelain --untracked-files=no` after the commit: 0 lines.
- `units: PASS 22 crypto unit(s) read · none transient`

- `close`: the `secrets` step warns of 7 anthropic key patterns in `vps/selftest.py` on the branch, with 0 value hits; `origin/main`'s copy of the file has the same number of `sk-ant-` lines, so the patch added none.

## Test Results
G1 (`selftest-base`, SHA-256 `84465081280f98ff0972fb8773115c80a502ef9e6f4f7c6649a9c1f223cd9aa6`): `selftest: sections 38 checks 1209 failed 0 empty 0`, `section K: checks 2 failed 0`, `section O: checks 40 failed 0` — as registered.

G2: `selftest: sections 38 checks 1221 failed 0 empty 0`; the only differing section lines are `section K: checks 9 failed 0` and `section O: checks 45 failed 0` — as registered.

G3: not read; it is the first press after the merge.

**R1** (`refused`, 5 lines, SHA-256 `830f6e7c2bcbdb7804975547e7f4832fa0d9abc9e6f92cab3d4c8f41542012ea`). The expected line is present. Lines:

```
2026-12-22T15:28:31+00:00 vultr python3[3046247]: crypto-run: limits unit=crypto-run.service mem_available=202444800 swap_free=2601259008 budget=704643072 memory_max=167772160 memory_swap_max=536870912 set=0
2026-12-22T15:58:32+00:00 vultr python3[3046251]: crypto-run: requests=1 admitted=no waited_s=1800 writer_exit=- claude_exit=- is_error=true num_turns=0 duration_ms=0 denials=0 answer_chars=0 log=-
2026-12-22T15:58:32+00:00 vultr python3[3046251]: crypto-run: models=- unpinned=- denied_tools=- subtype=- api_error_status=- terminal_reason=- stop_reason=-
2026-12-22T15:58:32+00:00 vultr python3[3046251]: crypto-run: memory_max=167772160 memory_swap_max=536870912 mem_available=208310272 swap_free=2606776320 memory_peak=17002496 memory_swap_peak=0 input_tokens=- output_tokens=- cache_read_tokens=- cache_creation_tokens=- cost_usd=-
2026-12-22T15:58:32+00:00 vultr python3[3046251]: crypto-run: press_exit=- press_pushed=- record=-
```

Reading: at the start `mem_available=202444800 swap_free=2601259008 memory_max=167772160 memory_swap_max=536870912`; the refusal followed after 1800 s.

**R2** (`memory`, SHA-256 `f0822b16455792c3915337ced19d7bccdef642742fc1b66cd0a469322a227826`), whole:

```
MemTotal:         978640 kB
MemAvailable:     306260 kB
SwapTotal:       3174396 kB
SwapFree:        2484080 kB
KiB: both, resident, swapped, pid, ppid, name
248064 236384 11680 2952038 2952019 claude.exe
173524 88568 84956 2952064 2952029 claude.exe
106424 71576 34848 2952019 2952018 claude
99604 63480 36124 2952029 2952018 claude
61228 6088 55140 2495523 1 python
38608 13752 24856 2495552 1 python
37212 19976 17236 2953409 1 python
33188 16820 16368 3038535 1 python3
31920 9484 22436 3038495 1 python3
30548 16112 14436 3038512 1 python3
26616 2724 23892 1184 1 dockerd
23976 9964 14012 3038530 1 python3
22260 8208 14052 3038506 1 python3
20804 12580 8224 3038500 1 python3
20416 20416 0 3073604 3073598 python3
20056 13884 6172 1301389 1 containerd
11244 916 10328 2495516 1 python3
10680 4056 6624 1737 1646 amneziawg-go
10396 9512 884 1301408 1 systemd-journal
9464 4 9460 925 1 unattended-upgr
8632 7048 1584 1 0 systemd
7876 2596 5280 2237257 2237254 nginx
    PID ELAPSED UNIT
2952038   86390 user@0.service
2952064   86388 user@0.service
2952019   86393 user@0.service
2952029   86391 user@0.service
3073604       0 user@0.service
2953409   85915 wx1-paper.service
3038535   27656 crypto-whales.service
3038512   27657 crypto-paper.service
1301389 1176915 containerd.service
2495552  399964 liq-guard.service
3038500   27658 crypto-bot.service
3038530   27656 crypto-liq.service
1301408 1176914 systemd-journald.service
3038495   27658 crypto-exchange.service
3038506   27658 crypto-announce.service
      1 12319567 init.scope
   1621 12319551 containerd.service
2495523  399965 adv3-bot.service
3073611       0 user@0.service
   1737 12319551 docker-17feded3da6ffc739e311e9a4f5b2364b60f3256588d7b3d8bde23bbfad81cc4.scope
2952018   86393 session-25166.scope
3073598       0 user@0.service
/dev/vda2         30871292 21417848   8051228      73% /
20
487
```

Reading: 978640 kB of memory, 306260 available; 2484080 of 3174396 kB swap free. The largest holders are four Claude Code processes (two `claude`, two `claude.exe`). Disk 73 % used; 20 session worktrees, 487 MB.

**R3** (`sessions`, SHA-256 `a83ef04a79ba43fae44f7e32c01ec2e5543cd21b4f375d6ea5830993c96b2b04`):

```
cleanup: run_records kept=3 removed=0 outbox_removed=0 requests_removed=0 announcements_removed=0 sessions_finished=0 sessions_ended=0 sessions_kept=1 dry_run=yes
```

Reading: no finished session at this moment; one kept (TZ §2: the kept count includes this session). R2 shows two `claude.exe` processes with a `claude` parent; R3 counts one session. The readings do not establish why.

## Deviations
- The work ran in a linked worktree under the session's scratchpad, detached at `origin/main`: `/root/crypto-auto` holds `main`, and a fast-forward there would have to overwrite its untracked `.claude/settings.json`. That checkout was not touched.
- The implementation commit message is the TZ's line, followed by a `Co-Authored-By: Claude Code` trailer from the session's attribution setting; §8 asks for the message verbatim. The branch was not rewritten.
- Beyond R1–R3, on this session's own environment (contract §7 item 9): `echo $CLAUDE_CONFIG_DIR` gave `/root/.claude-diva`; `readlink -f /root/.claude-diva/projects /root/.claude/projects` gave `/root/.claude-diva/projects` twice; the newest file time of this project's record directory under each was read (both 2026-12-22T21:31).
- `kit usage` FAIL, see Tokens.

## Pre-existing Issues
- The checkout `/root/crypto-auto` was 977 commits behind `origin/main` at the session's start, and its untracked `.claude/settings.json` holds `permissions.defaultMode`, not the `"autoMemoryEnabled": false` of contract §2; this session was offered auto memory and wrote none.

## Remaining Risks
- `SESSION_RECORDS` is `/root/.claude/projects`; on this host that resolves to `/root/.claude-diva/projects`, the directory this session's profile writes. The clean-up's view of these sessions depends on that link.

## Commit
`7e23ef06ad1da65443916455a6a9291fd657a21c` — `TZ-98: vps — a press starts on swap, and finished sessions leave the memory` (the four `vps/` files), pushed on `claude/tz-98-press-starts-on-swap`.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/83

## CI Execution
On GitHub runners, `Bench gate` for `7e23ef0`: run 51175111752 (push) success; run 51175142311 (pull_request) success. No CI step executes `vps/selftest.py`; its runs above are local, on the VPS.

## Final Repository State
Branch `claude/tz-98-press-starts-on-swap` pushed at `7e23ef0`, pull request open. **NOT IN EFFECT UNTIL MERGED.** Fingerprints were taken on a detached checkout at `493574e`. No unit, timer or session was started, stopped or ended.

## Fingerprints
```
self: PASS kit sha256 3716dc4b6b98de30 = pin of contract v35
fingerprint: anchor revision             map line 17 · quoted yes · matched `**Revision 2026-12-22-c.**`
fingerprint: anchor direction engine     map line 54 · quoted yes · matched `### 3.12 Direction engine — veto cascade`
fingerprint: anchor catalyst registry    map line 55 · quoted yes · matched `### 3.15 Catalyst registry`
fingerprint: anchor exhaustion measure   map line 56 · quoted yes · matched `### 3.16 List exhaustion — the day-range measure`
fingerprint: anchor analytical engine    map line 57 · quoted yes · matched `## 11. Analytical engine`
fingerprint: anchor squeeze block        map line 58 · quoted yes · matched `### 3.17 «РИСК ВЫНОСА» — the day's own risk`
fingerprint: anchor newest invariant     map line 59 · quoted yes · matched `74. **A chat is handed off only under a marker`
fingerprint: map table rows 7 · header rows 7 · compared 7
fingerprint: file index.html 4018 6af774367ca4cb8db1ed90bf10746aae = map
fingerprint: file main.py 518 0e3ead8c300d2ee6783303c4bf2fb6b5 = map
fingerprint: file catalysts.json 17 f9b2dd4a3594134b2b7b603de19075c3 = map
fingerprint: file bench/exhaustion-calibration.txt 175 3b8730b254467c9df4c0a845a0f3cfb3 = map
fingerprint: added vps/run.py 552 e9444d2c44dffb8aa75914dccfac48ef = header
fingerprint: added vps/cleanup.py 110 5772afa56f9e3432346672f692527589 = header
fingerprint: added vps/common.py 417 d53fca2df10c0ce386b320a8cbc4a0a5 = header
fingerprint: added vps/selftest.py 7113 5947410acfddf3b91666173f1be82501 = header
fingerprint: map 2799 lines md5 059ae5ad8461271a994780d79809c406 revision 2026-12-22-c
fingerprint: PASS revision 2026-12-22-c · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 059ae5ad
```

## Tokens
The measurement is absent:
```
self: PASS kit sha256 3716dc4b6b98de30 = pin of contract v35
usage: transcripts 0 file(s) under no project directory
usage: selector tz TZ-98 · sessions 0 · records 0 · unreadable lines 0 · subagent calls of no trigger 0
usage: FAIL no assistant usage matches -- the measurement is absent, and the report says so
```
