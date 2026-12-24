# TZ-99 — a press no session answered names its cause, and the run's login is renewed from the owner's chat

**Contract:** v36 — `EXECUTOR-INSTRUCTIONS.md` at the repository root, read in full before the sections below.
**Canonical filename:** `CryptoTZ/TZ-99-run-login-from-chat.md`
**Report:** `CryptoReports/TZ-99-run-login-from-chat-report.md`
**Class:** branch TZ (contract §8) — it authorises thirteen repository files besides its report.
**Branch:** `claude/tz-99-run-login-from-chat`
**Host:** the VPS — R1 and R2 exist only there.
**Model:** Sonnet 5.6 · medium — the code is §6's patch, written and run by the Architect; the session takes two readings,
applies the patch, runs the checks and judges nothing.
**Base:** `main` at `04140c5` with this delivery's uploads — contract v36, the map at `2026-12-24-a`; `vps/` as TZ-98's
merge left it.
**Rests on:** map §10 rows «The run's Claude login dies between presses», «Two `press.py` defects reach the trader» and «The
bot splits an answer by length, not by section»; inv. 7; contract §4, §7 items 6 and 14, §7b item 15, §8, §9.
**Previous TZ:** TZ-98, merged at `351f916`.
**Trigger:** `EXECUTE TZ-99`, with nothing under it: no credential arrives and the Boss is asked for nothing.

---

## 0. Fingerprint required

Revision string: `**Revision 2026-12-24-a.**`

| Anchor | Exact string that must be present |
|---|---|
| revision | `**Revision 2026-12-24-a.**` |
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
| `vps/run.py` | 567 | `e5de7e016349361efcb978ee5517cd92` | equal — §6's patch is written against these bytes |
| `vps/common.py` | 421 | `31fe2a2233fdec72f4acce191d30931c` | equal — the same |
| `vps/bot.py` | 496 | `2bf99362c01bf0fc638c7352c64aea91` | equal — the same |
| `vps/press.py` | 2166 | `23208d9d74c3fb15f6d1790de766c24a` | equal — the same |
| `vps/cleanup.py` | 201 | `36721fa33b5a6332c6adbb617b195207` | equal — the same |
| `vps/install.sh` | 338 | `9f7d51d646f957bd62622b1bd4e10b8e` | equal — the same |
| `vps/manifest` | 14 | `d7a50424730f1a0337f6de0aad7e3c23` | equal — the same |
| `vps/selftest.py` | 7229 | `b4c91af36ce5b62d5ec68e4670c475e7` | equal — the same |

The map itself: 2796 lines, MD5 `b876fcfd1a3c60c5972b8ae50c4a46e4` — reported, not enforced.

---

## 1. Goal and scope

**The owner's order of 24.12.2026:** two taps that day, 14:39 and 14:40 in Tbilisi, brought «Анализ не завершён.» and no
word why; find the cause, end it, and improve what is proven to improve.

**The cause is on `main`.** `analyst/press/2026-12-24-usage.json` and `…-2-usage.json`: `api_error_status` 401, one turn,
2.4 and 2.2 s, no token — the API refused the run's login. TZ-98's gate had admitted both presses and their numbers stood
on `main`. It is the fourth login to die since 02.10.2026 (map §10), and every cause read as the same sentence.

- **`vps/login.py`**, new — a new login from the owner's chat, on «ВХОД» or after a refused run: the pinned CLI's
  `setup-token` on a pseudo-terminal as `cryptorun`, its link to him, his code to it, the token to the credential file
  undisplayed once the API has not refused it; the login that stood stands until then. `--check`, twice a day: a request
  for a model that does not exist, which a dead login answers 401 and a live one 404, at no token; a refusal is told once.
- **`vps/run.py`** — a session that gave no answer: the notice names the cause (401, 403 with the subscription's sentence,
  429, 5xx), a refused login asks `vps/login.py` for a new one, and the press's own numbers follow. The usage record gains
  `why` and `login`.
- **`vps/press.py`** — `digest()`, those numbers from the press's record, no order among them. The BTC map's next resistance
  and support are the first zones past the cancel prices. A call that names no mode presses nothing.
- **`vps/bot.py`** — the word and the code; a reply Telegram did not take goes to the outbox; a message ends at the answer's
  break line, and a longer one is cut at a blank line, never inside a card.
- **`vps/common.py`**, **`vps/cleanup.py`**, **`vps/install.sh`**, **`vps/manifest`** — the texts, the login's spool, its age,
  its directory, its path and timer.
- **`vps/selftest.py`** — section AM.

### Files to Create
`vps/login.py`, `vps/units/crypto-login.service`, `vps/units/crypto-login.path`, `vps/units/crypto-login-check.service`,
`vps/units/crypto-login-check.timer`.

### Files to Modify
`vps/run.py`, `vps/common.py`, `vps/bot.py`, `vps/press.py`, `vps/cleanup.py`, `vps/install.sh`, `vps/manifest`,
`vps/selftest.py` — all thirteen by §6's patch and nothing else.

### Files to Delete
None.

### On the VPS — authorised, and nothing else
R1 reads the run unit's own journal lines. R2 reads the credential file's date, mode, owner and size, never its content. **No
login is minted, tried, read or replaced in this session, `vps/login.py` is not run outside the selftest's own stand-in, and
no message is sent to the Boss:** the renewal is his, in his chat, after the merge. No unit, timer or service is started,
stopped, enabled or installed, and no analysis is started: the deployer installs the merge.

### Not touched
Every other unit, `vps/memory-record.txt`, `vps/deploy.sh`, every other file of `vps/`, the methodology, the map, the
contract, the kit, `analyst/**`, `index.html`, `main.py`, `catalysts.json`, the benches and every workflow.

---

## 2. Gates fixed before the data

| # | Expectation | Derived from |
|---|---|---|
| R1 | two runs, each `admitted=yes`, `is_error=true num_turns=1` and `api_error_status=401`; **the reading:** `waited_s`, `mem_available` and `swap_free` of each, and the `sessions finished= ended= kept=` line before each | the two usage records on `main`, which only an admitted run writes |
| R2 | mode `600`, `root:root`; **the reading:** the file's date — the birth of the login that was refused, or a later one where the Boss has renewed it since | contract §7 item 6 |
| G1 | Baseline: `selftest: sections 38 checks 1221 failed 0 empty 0` | the Architect's runs of the base under Python 3.12 and 3.13 |
| G2 | After it: `selftest: sections 39 checks 1334 failed 0 empty 0`; one section line is new, `section AM: checks 113 failed 0`, and no other differs | the same runs of the patched tree; fifty-six mutations turned section AM red (§8) |
| G3 | Registers nothing; **the reading:** the first press after the merge and the renewal — its `analyst/press/<stem>-usage.json` with `login`, and an answer or a named cause | the Architect's, from the repository |

---

## 3. Run order

1. **`kit open TZ-99`.** Any FAIL is BLOCKED (contract §4a step 3).
2. **R1:**

```
python3 -I EXECUTOR-KIT.py log refused --sh -- 'journalctl -u crypto-run.service --since "2026-12-24 10:30:00 UTC" --until "2026-12-24 10:50:00 UTC" -o short-iso --no-pager | grep "crypto-run: "'
```

3. **R2:**

```
python3 -I EXECUTOR-KIT.py log login-file -- stat -c '%y %a %U:%G %s' /etc/crypto-auto/credentials/claude-oauth-token
```

4. **Baseline:** `kit log selftest-base -- python3 vps/selftest.py` — G1.
5. **`kit stage TZ-99`**, then V1–V5 (§4), then a commit with §7's message.
6. Push: `git push -u origin claude/tz-99-run-login-from-chat`.
7. A pull request titled `TZ-99: vps — a refused press names its cause, and the run's login is renewed from the chat`, its
   body naming this TZ — or contract §8's fallback.
8. `kit usage TZ-99` and `kit units`; back on step 1's checkout (contract §4a step 7); the report, which copies R1's and
   R2's lines whole; `kit close TZ-99`; the report to `main` by `git push origin HEAD:main`; `kit clean TZ-99`; the
   closing message.

---

## 4. Validation

- **V1.** `kit stage TZ-99` — PASS, the thirteen files of §6's second table at their lines and SHA-256.
- **V2.** `kit log syntax --sh -- 'python3 -m py_compile vps/login.py vps/run.py vps/common.py vps/bot.py vps/press.py vps/cleanup.py vps/selftest.py && bash -n vps/install.sh'` — exit 0.
- **V3.** `kit log selftest -- python3 vps/selftest.py` — exit 0 and G2; then this, which prints section AM's line and no
  other (its exit is 1, `diff`'s own):

```
python3 -I EXECUTOR-KIT.py log sections --sh -- "diff <(grep '^section ' /tmp/kit/selftest-base.log) <(grep '^section ' /tmp/kit/selftest.log)"
```

- **V4.** `kit log units-verify --sh -- 'systemd-analyze verify vps/units/*'` — exit 0.
- **V5.** `git status --porcelain --untracked-files=no` after the commit — no line.
- No CI step executes `vps/selftest.py`: `## CI Execution` states what ran on a runner and its conclusion (contract §9).
- `kit close`'s `secrets` step may warn of token patterns in `vps/selftest.py`: they are built at run time from repeated
  letters and are no value.

---

## 5. Parameters

| Name | Value | Why |
|---|---|---|
| `LINK_S`, `TOKEN_S` | 90 s, 60 s | the pinned CLI drew its link in 3.6 s and the token 2.8 s after the code; 19 and 22 s on an emulated CPU |
| `CODE_S` | 900 s | the owner opens a link, signs in and copies one line; his texts name the same fifteen minutes |
| `ASK_S` | 180 s | one request of the CLI: 0.6 s; its own retries of a busy API stay inside it |
| the check | 04:40 and 12:40 UTC | 08:40 and 16:40 in Tbilisi, off the scorecard's two moments |
| both units' `MemoryMax` | 384 MiB | measured peaks: 112 MB for `setup-token`, 144 MB for the check |
| `COLUMNS` | 1 000 | at a phone's width the CLI breaks the link across lines |

**What the merge does on the host:** the deployer installs it behind the selftest within minutes, makes
`/var/spool/crypto-auto/login` and starts one path unit and one timer. The Boss then sends «ВХОД» to the analysis bot and
follows its three lines. **Reverting this pull request is the whole rollback:** the deployer removes the four units, and the
login that stands stays.

---

## 6. Shipped

| File | Bytes | SHA-256 | Use |
|---|---:|---|---|
| `CryptoTZ/TZ-99-run-login-from-chat.patch` | 89623 | `593b151a4ce8f4b9ac1fe1a8bc465e75abafc2d80c47c854b32a0ddade305dd2` | apply |

| Path | Lines | SHA-256 |
|---|---:|---|
| `vps/login.py` | 285 | `31ccf11e77b2c20dc47a368ec638fb6d90b3d26d5a77fa94a93c3e734dd3c648` |
| `vps/run.py` | 626 | `b3494ff7f1553fce2d0c571b5f5682b4def0e63bee489245dfce0ed26616db65` |
| `vps/common.py` | 497 | `6755eee1b49c06d3e1d2d8689fbeb8222fb0ac80a9a4c45593af27369fc078a4` |
| `vps/bot.py` | 533 | `c43b4f4c5447fd0371aa988e08639daa6a6db89b9ca5f10e332c13ce938a5e31` |
| `vps/press.py` | 2220 | `ee73e54ea32fd0c980fdb058265e512272270d6b200f45f02fd46662f60a746b` |
| `vps/cleanup.py` | 202 | `f3645c7e098488140dc58eb126eaf8fc72c394ff4cff02430fc11c9f7712330e` |
| `vps/install.sh` | 339 | `6f0373d04b5dab0c3f58a9bd4b28dae7f0a55dc2962c51c9bd5271670517ade5` |
| `vps/manifest` | 16 | `2766dd096e9589454a6d38b0c4a96bc1e42f5df8a0510f65ced4869f59133668` |
| `vps/selftest.py` | 7707 | `e966b40e65f4a4336c3993ba2eb56dc1d04dec5cd922d7e05065bbf507ac2ff1` |
| `vps/units/crypto-login.service` | 19 | `c6b6003e30dcd24e5c13f73281998de18e234312a7b4690de61ef89a2c218eb2` |
| `vps/units/crypto-login.path` | 9 | `b1cf8d64de64ee3b2230545f6ff85d9dc4ddd1283d4f49a3405637fbe21b9a44` |
| `vps/units/crypto-login-check.service` | 20 | `ff55b36f70cbd26cf4a424350ef7b31e1f2528f86514a5459fff92efd81b0b3d` |
| `vps/units/crypto-login-check.timer` | 10 | `6dc5b69187d138e633853f11d7b915b3b19ddab5327bb5e59a567a4fc1199269` |

---

## 7. Commit Message

```
TZ-99: vps — a press no session answered names its cause, and the run's login is renewed from the owner's chat
```

---

## 8. Pre-send checks

Run by the Architect before this file was sent:

- **The defect reproduced and gone, on the host rebuilt in an emulator:** Ubuntu 24.04, systemd 255, 1 vCPU, 960 MiB of
  memory, 3 GiB of swap, the users and directories made by `vps/install.sh`'s own functions, the units as shipped, the
  pinned CLI 2.1.355 itself, and stand-ins for Telegram and for the API's and the sign-in's hosts:

| Case | Code | What the owner's chat received |
|---|---|---|
| a tap with a dead login | base | «Анализ запущен…», then «Анализ не завершён.» — his two messages, word for word |
| the same | patched | the cause by name, the numbers of the real press of 24.12.2026 10:39Z, the sign-in link; his code; «Вход обновлён»; the next tap's session took the new login |
| «ВХОД» in the chat | patched | the link, then «Вход обновлён»; the credential file `0600`, root's, equal to the minted token; the token and the code in no journal line and no message |
| the check: a live login, a dead one, the same again, a new one | patched | nothing · one alert · nothing · nothing |
| a reply while Telegram answers 500 | patched | the same line once Telegram answers again |

- **The same program against the pinned CLI, case by case:** half a code, another link's code, a refused code, no code in
  time, a second «ВХОД», a minted login the API refuses, a write that fails and no CLI in place — each told, and in each
  the login that stood was left as it was.
- **On the eight press records since 27.11.2026:** `digest()` prints each in one message of 1 503 to 1 761 characters; the
  next resistance and support stood on the wrong side of the cancel in four of them and in none after the patch. **On the
  five answers of 26.11 to 10.12.2026:** each was cut inside a section by the base; the patched bot sends four of them as
  their own three messages and the longest as four, every card whole.
- **§3 rehearsed whole on the emulated host:** `kit open` PASS, G1, `kit stage`, V2 to V5 with G2, the push and `kit units`;
  then `vps/install.sh` over the merged tree, its selftest line and the CLI's pin set aside: the spool's directory made, the
  path unit and the timer enabled, and at 12:40 UTC the check ran by itself.
- The selftest of the base and of the patched tree under Python 3.12 and 3.13: G1 and G2; section AM six times on one loaded
  core, no check red.
- Fifty-six mutations, each turning section AM red — among them a refusal read as another, the token's neighbour word joined
  to it, a code of another link taken, a refused login placed, the old one lost to a failed write, a login file others can
  read, the CLI left as root, the alert sent twice, a card refused by the book in the numbers, the numbers lost with a
  record git did not take, and each unit's paths.
- `kit stage TZ-99` on a fresh clone of this delivery's final tree, then V2, V3 and V5 there; `kit caps` on this file;
  `kit grow` on the contract and the map.
