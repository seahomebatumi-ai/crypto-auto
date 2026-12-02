# Implementation Report — TZ-90

## Status
PARTIAL. R1 exited 3 (`start_chats=0`). Owner precondition (`/start` sent to the copy bot before the trigger): **not
held**. Unblocked by: the Boss sending `/start` to the copy bot, then `whales.py --bind` (R1). Until the binding exists
the deployer cannot start the feed. Everything else ran: the code is staged, validated and pushed, and PR #75 is open.
This is the re-run of the BLOCKED `CryptoReports/TZ-90-whale-feed-report.md`, now that a credential arrived.

## Inbound Filing
None.

## Scope Executed
Branch TZ (contract §8). §3 steps 1–8 in order: open, baseline, C1, stage and V1–V4, commit, R1–R3, push, pull request.

## Files Created
`vps/whales.py` (1401 lines), `vps/units/crypto-whales.service` (27 lines). Both come from §6's patch.

## Files Modified
`vps/common.py`, `vps/install.sh`, `vps/manifest`, `vps/paper.py`, `vps/selftest.py`,
`vps/units/crypto-paper.service`. All come from §6's patch, with nothing else changed. On the VPS:
`/etc/crypto-auto/credentials/copy-bot-token` was created (C1).

## Files Renamed
None.

## Files Deleted
None.

## Implementation Summary
`kit stage TZ-90` applied the shipped patch to `claude/tz-90-whale-feed` from `origin/main`, and no hand edit was made.
C1 wrote the copy bot's token, 0600 root:root, with no newline and nothing printed. R1–R3 ran as transient units from
a `git archive` copy under `/var/lib/crypto-tz90`, and that directory was removed after R3.

## Validation
- **G1** (baseline): `selftest: sections 36 checks 1151 failed 0 empty 0`; log `selftest-base` sha256
  `95b7103a28b999f8e294c9e0e0e85f4fea163f6632d773ec2543e1581f38364d`.
- **V1**: `stage: PASS branch claude/tz-90-whale-feed · 8 file(s) staged = manifest`. All eight results match §6's
  lines and SHA-256 (e.g. `vps/whales.py 1401 lines sha256 679cd2df3c20c8bf = manifest`).
- **V2**: `log: pycompile exit 0 lines 0`.
- **V3** (G2): `log: selftest exit 0 lines 41`, sha256 `3b0993deb6a6db3c1d691b00fb326e6cf0847787dac99dbc8b09b488bec44b45`;
  `selftest: sections 38 checks 1185 failed 0 empty 0`; `section W: checks 173 failed 0`,
  `section AB: checks 144 failed 0`, `section AK: checks 22 failed 0`, `section AL: checks 44 failed 0`.
  `log: sections exit 0 lines 0`: every other section's line is equal to the baseline.
- **V4**: `log: units exit 0 lines 0` (`systemd-analyze verify` on both units); `bash -n vps/install.sh` exit 0.
- **V5** (C1, G3): `600 root root 46`; `format_ok=yes length=46`.
- **V6** (R1, G4): **failed**. Exit 3:
  `bind: getme=ok username=dexcopytrader_bot updates=0 start_chats=0 bound=no confirm_sent=no`. The binding file is
  absent (`stat`: No such file or directory). Log `whales-bind` sha256
  `2123b8f70bef0dec52434834e66fbb5c807ab328d7d708da4e33b33b5cc8168b`.
- **V7** (R2, G5): exit 0. `probe: whale 0x8fc7…b0f7 answered=3 snapshot_fills=30 states=13 ledger_snapshot=100`;
  `probe: whale 0xa5fd…15ff answered=3 snapshot_fills=30 states=13 ledger_snapshot=58`;
  `probe: whales=2 connect_s=0.52 seconds=60 maxrss_kib=35724 PASS`. Log sha256
  `bfc5df9382bd56efc3b176f3626397920e38efb64d2e272673998c480c3a56c2`.
- **V8** (R3, G6): exit 0.
  `paper: restore-plan 0x8fc7…b0f7 role=pick lost=2 complete=yes first=2026-10-18T22:02:57Z closed=1 open=1 differ=0`,
  and there is no `0xa5fd…15ff` line. Log sha256 `b753d40c0be741a097f04277848ba552e362155a35e9b588e1e80fdba080fbca`.
- **V8** (G7, the reading): `paper: restore-plan accounts=16 applied=4 closed=28 open=2 differ=0`. The replay read
  four accounts whole: pick `0x8fc7…b0f7` (1 closed, 1 open), and null accounts `0x5a73…a8c7` (lost 2: 2 closed),
  `0x5db2…b157` (lost 3: 3 closed) and `0xd6e1…f256` (lost 23: 22 closed, 1 open). It read 12 null accounts in part,
  and those stay as recorded: lost 184, 7, 19, 8, 6, 8, 22, 1, 62, 3, 9 and 4. Of these, `0x6859…7e1e` shows
  `open=1 complete=no`. `differ=0` on all 16 accounts.
- **V9**: `units: PASS 21 crypto unit(s) read · none transient`; `/var/lib/crypto-tz90` absent;
  `git status --porcelain --untracked-files=no` after the commit returned 0 lines.

- `kit close`: `secrets: PASS files 43 scanned · values 11 · 0 value hits · 1 pattern warning(s)`. The warning
  covers 7 `sk-ant-` fixture patterns in `vps/selftest.py`, a count equal on `origin/main` (7) and on the branch (7).

## Test Results
Selftest 1185 checks, 0 failed (local, Python 3.12.3). The hosted Bench gate passed on the branch (see CI Execution).

## Deviations
- The trigger's credential line arrived as a bare value, without the `COPY_BOT_TOKEN=` prefix. The TZ names one
  credential, so the line was read as that credential.
- One TZ per conversation was not kept: this conversation also holds the BLOCKED first run of TZ-90, and its tokens
  are counted in `## Tokens`.
- The implementation commit was first made with an attribution trailer. Before the push it was amended to §7's
  message verbatim.
- C1's command ran `install -d -m 0700` on `/etc/crypto-auto/credentials`. That directory was already 0700 root:root,
  the mode `vps/install.sh` line 92 sets, so its mode did not change.

## Pre-existing Issues
None.

## Remaining Risks
- At merge, the deployer enables `crypto-whales.service`. Its credential `copy-owner-chat-id` does not exist until R1
  succeeds, so the feed cannot start until then.
- At merge, the recorder's first loop applies the restore to the four complete accounts of G7.

## Commit
`5e2053c49fe65c695a15ecad64b92b353cf8d59d` on `claude/tz-90-whale-feed`, pushed. Message
`TZ-90: vps — the whale feed in its own bot, and the paper test's fills in position order`. Contents: the eight files
above.

## Pull Request
https://github.com/seahomebatumi-ai/crypto-auto/pull/75

## CI Execution
On a runner: `Bench gate`, run 46979941386 (push) and run 46979952823 (pull_request), both concluded `success`, read
with `gh run list`. No CI step runs `vps/selftest.py`.

## Final Repository State
Branch `claude/tz-90-whale-feed` pushed at `5e2053c` and equal to its remote. PR #75 is open.
**NOT IN EFFECT UNTIL MERGED.** Fingerprints were taken at detached `HEAD` `c8c0102` = `origin/main`.

## Fingerprints
- `self: PASS kit sha256 3716dc4b6b98de30 = pin of contract v35`
- `ready: PASS detached HEAD c8c0102 = origin/main · tracked tree clean · clone complete · previous TZ-89 merged · 0 branch(es) ahead`
- `number: PASS CryptoTZ/TZ-90-whale-feed.md · the report to write CryptoReports/TZ-90-whale-feed-report-2.md`
- `fingerprint: map 2781 lines md5 97024afa68de1be42020e4e83ebf8f2f revision 2026-12-02-a`
- Anchors 7 of 7 matched verbatim (map lines 17, 52–57): revision, direction engine, catalyst registry, exhaustion
  measure, analytical engine, squeeze block, newest invariant.
- Map-table files `= map`: `index.html` 3799 `4e71da9b…`, `main.py` 518 `0e3ead8c…`, `catalysts.json` 17 `f9b2dd4a…`,
  `bench/exhaustion-calibration.txt` 175 `3b8730b2…`. All six added `vps/` files `= header`.
- `fingerprint: PASS revision 2026-12-02-a · anchors 7 of 7 rows · files 4 measured, 0 differ · map md5 97024afa`
- `host: PASS the VPS`

## Tokens
usage: claude-opus-5-5 calls 32 input 68 cache_creation 67045 cache_read 3167331 output 12564
usage: PASS calls 32 (main chain 32) input 68 cache_creation 67045 cache_read 3167331 output 12564 · peak context 115255 · 2026-12-02T21:36:55.745Z to 2026-12-02T21:57:44.314Z
units: PASS 21 crypto unit(s) read · none transient
