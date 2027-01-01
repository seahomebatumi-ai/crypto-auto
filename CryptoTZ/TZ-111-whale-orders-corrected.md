# TZ-111 — TZ-110's code with a selftest that writes nothing on the host, and four whales shown alike

**Contract:** v39 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-111-whale-orders-corrected.md`
**Report:** `CryptoReports/TZ-111-whale-orders-corrected-report.md`
**Class:** branch TZ (contract §8) — it authorises three repository files besides its report.
**Branch:** `claude/tz-111-whale-orders-corrected`
**Host:** the VPS — V3 and G4 are this host's.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session applies it, runs the
checks and one fixed reading, and judges nothing.
**Base:** `main` after this delivery's upload; `vps/` as `4c7a096` left it, and nothing of this upload touches it.
**Rests on:** map §10 rows «Hyperliquid's large accounts — copied by their twelve-month record; the owner's assistant's
proposal of 16.10.2026» and «Which whales to follow»; `CryptoReports/TZ-110-whale-orders-report.md`, whose finding this TZ
repairs; inv. 21, 38, 49, 51 and 73; contract §7 items 6, 10, 14 and 15, §7b items 2, 12 and 15, §8, §9.
**Previous TZ:** TZ-110 — rejected. Its branch `claude/tz-110-whale-orders` stays unmerged for good, so `NOT MERGED` in
`kit open`'s `ready` line is expected; nothing here is built on that branch.
**Trigger:** `EXECUTE TZ-111`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2027-01-02-a.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2027-01-02-a.**` |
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

The map itself: 2758 lines, MD5 `2f44d98dd9928c8564d0951b9d076a43` — reported, not enforced.

---

## 1. Goal and scope

**What was wrong with TZ-110.** The deployer runs `vps/selftest.py` as root on the live host. TZ-110's own test of the
recorder's loop left the view's path as it is there, so the run wrote a false pick over `/var/spool/crypto-auto/copy/view.json`,
and the running feed told the owner of a whale who does not exist. Two more readings of the same kind: `main`'s selftest, since
TZ-92, hands any notice waiting in `/var/spool/crypto-auto/copy/outbox` to a stand-in for Telegram and deletes it.

**What §6's patch is:** TZ-110's whole change against `main`, its `vps/paper.py` byte for byte, and on top of it:

- **The selftest writes on no host — `vps/selftest.py`.** An audit hook refuses, before it happens, every open for writing,
  rename, link, removal and new directory outside the temporary directory, notes it, and the section is red for it whatever the
  code under test did with the refusal. The loop's test and the price marks' test read and write their own directory. The new
  section AU holds the hook itself.
- **Every followed whale is shown alike — `vps/whales.py`.** The owner's word of 02.01.2027: the whales `analyst/owner.json`
  names get the same messages and the same panel as the test's two, a button each; the candidate's mark is gone.

### Files to Create
None.

### Files to Modify
`vps/paper.py`, `vps/whales.py`, `vps/selftest.py` — by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
The baseline, in its own mount namespace; V3, the deployer's own test of the tree, as root; G4's one read of the live view. Nothing under `/var/lib/cryptopaper/`,
`/var/lib/crypto-auto/` or `/var/spool/crypto-auto/` is written, no message is sent, and no unit is started, stopped, enabled or
installed (item 15): the deployer installs the merge and restarts both services.

### On GitHub
Pull request #95, TZ-110's, is closed without a merge (step 6). Its branch is left as it stands.

### Not touched
`index.html`, `main.py`, `catalysts.json`, the benches, every workflow, `analyst/**`, every other file of `vps/`, the map, the
contract, the methodology, the kit and `ARCHITECT-PROOF.py`.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| G1 | Baseline, exit 0: `selftest: sections 46 checks 1817 failed 0 empty 0` | TZ-110's G1, held on this host on 01.01.2027; its run here sees an empty spool, because `main`'s selftest is the one that deletes a waiting notice |
| G2 | The patched tree, exit 0: `selftest: sections 47 checks 1873 failed 0 empty 0`, then `install: test passed`; `section W: checks 177`, `section AK: checks 36`, `section AL: checks 83` and the new `section AU: checks 14`, each `failed 0`, and no other section's line differs | the Architect's runs of the patched tree under Python 3.11, 3.12 and 3.13, and its `install.sh --test` from `/var/tmp` as root on a likeness of this host — its users, clones, spool and records — with no file of it changed |
| G3 | On the runner, the implementation's push: `Bench gate` success, all 14 steps, every count as map §0 lists it | the Architect's run of the one step that reads `vps/`: `render_bench: 123 scenarios, 36078 checks, 0 failures`; the others read no file of this TZ |
| G4 | Read at once after V3: `view: 1 0xa5fd..15ff 2 0x8fc7..b0f7` | the two picks of `analyst/paper/selection.json`; TZ-110's run left `0xaaaa…aaaa` there for three minutes and a half |

TZ-110's R1 and R2, the probe and the restore's plan, held on 01.01.2027 on the same `vps/paper.py` and the same stream code; they
are not repeated.

---

## 3. Run order

1. **`kit open TZ-111`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **Baseline** — G1 —, in a mount namespace of its own with an empty directory in the spool's place, as written:

```
python3 -I EXECUTOR-KIT.py log selftest-base -- unshare -m sh -c "mount -t tmpfs none /var/spool/crypto-auto && python3 vps/selftest.py"
```

3. **`kit stage TZ-111`**, then V1–V4 (§4), V4 at once after V3's first command; then a commit with §7's message; note its SHA as
   `<impl>`.
4. Push: `git push -u origin claude/tz-111-whale-orders-corrected`; the `Bench gate` it starts is watched to its end — G3. **A run
   is found by its commit, never as the newest** — an empty line means it is not registered yet and is asked again:

```
gh run list --workflow "Bench gate" --event push --commit "$(git rev-parse HEAD)" --json databaseId -q '.[0].databaseId'
python3 -I EXECUTOR-KIT.py log ci-impl -- gh run watch <id> --exit-status --interval 20
```

5. A pull request titled `TZ-111: vps — a whale's TWAP orders and his whole account; a selftest that writes nothing on the host`,
   its body naming this TZ and that it replaces #95 — or contract §8's fallback.
6. `gh pr close 95 --comment "Replaced by TZ-111: this branch's selftest writes on the live host."` — a refusal is reported with its
   words, and no other way to do it is tried: the Boss is told never to merge it.
7. `kit usage TZ-111` and `kit units`; back on step 1's checkout (contract §4a step 7); the report; `kit close TZ-111`; the
   report to `main` by `git push origin HEAD:main`; `kit clean TZ-111`; the closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-111` — PASS, the three files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax -- python3 -m py_compile vps/paper.py vps/whales.py vps/selftest.py` — exit 0, then
  `rm -rf vps/__pycache__`.
- **V3.** `kit log selftest -- bash vps/install.sh --test` — the deployer's own test of this tree — exit 0 and G2. **A line `a test
  writes on the host` is the guard's refusal: nothing was written; it is copied into the report whole and the TZ is BLOCKED.**
  After V4 this, whose exit is 1, `diff`'s own, and which prints G2's four sections and no other, and `rm -rf vps/__pycache__`:

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4.** G4, as written:

```
python3 -I -c "import json; print('view:', ' '.join('%d %s..%s' % (p['rank'], p['address'][:6], p['address'][-4:]) for p in json.load(open('/var/spool/crypto-auto/copy/view.json', encoding='utf-8'))['picks']))"
```

- **V5.** The runner — G3, the run's id, commit and conclusion under `## CI Execution`, or that it could not be read (contract
  §9). No CI step executes `vps/selftest.py`: its run is this host's.
- **V6.** `kit units` — PASS; `git status --porcelain --untracked-files=no` after the commit — no line.
- `kit close`'s `secrets` step may warn of token patterns in `vps/selftest.py`: they are built at run time and are no value.

---

## 5. Parameters

Those of TZ-110's §5, unchanged. `MAY_WRITE`, the guard's own: the temporary directory, and `/nonexistent/`, where TZ-109 sends
the push spool so that no write can succeed.

**What the merge does.** Within five minutes the deployer tests the tree, installs `vps/` and restarts both services. The feed
reads the view, drops the false third account with its button, tells once that whale 1 no longer passes the test's rule, and sends
the welcome with four whale buttons, 1 to 4, and the test's. The recorder restores the picks' lost trades in its first two turns
and the thirty others' within hours. **It must be merged before 16.01.2027 12:51 UTC, when the test's window closes:** a restore
after that is not made. **A rollback is this pull request reverted:** the state keeps the restored episodes, which the old code
reads as any other.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-111-whale-orders-corrected.patch` | 121624 | `de6d8634408492362f8a25077b25a3dcbe64485f9a7b2e6b25e10ff88d5dc26e` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/paper.py` | 2060 | `84443760dbd55d2ff8fd688018723043f47f81f5ecbfbea107e0d46bf788de6d` |
| `vps/selftest.py` | 10327 | `f2eb9c0bc94dae10e9b9a35b6a590b4703cde18b992e54592d88fe590d55fea1` |
| `vps/whales.py` | 1803 | `3138d5aaea729fbcbaa6fe3d0aaee26ce2a6e22a779582fd6998a0e77abd7a0e` |

---

## 7. Commit Message

```
TZ-111: vps — a whale's TWAP orders and his whole account; a selftest that writes nothing on the host
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **Each defect on the old text, gone on the new,** on a likeness of the host: TZ-110's tree left the view `0xaaaa…aaaa`, and both
  it and `main`'s deleted a waiting notice; this tree changed no file there, and its guard, put over TZ-110's test, turned it red
  without any of the host's directories.
- **The merge played through** on the host's state as TZ-110's run left it — the false account, the buttons 1, 2, 2 — with the four
  real accounts read live: four whales followed, the notice on whale 1, the welcome with buttons 1 to 4 and the test's, nothing
  sent twice.
- **Thirty one-line mutations** of the guard, of the two tests and of the whales' display, every one red; TZ-110's seventy-six stand
  on the same `vps/paper.py`.
- The selftest under Python 3.11, 3.12 and 3.13; twelve runs more, four at a time, none red; `pyflakes` on the three files.
- `kit open TZ-111` and `kit stage TZ-111` on a fresh clone of this delivery's final tree — its `host` block apart, which passes
  on the VPS alone — then V2 and V3's selftest there; `kit caps` on this file; `kit grow` on the map.
