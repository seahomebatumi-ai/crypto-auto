# journal — the calculator's forward record, closed

Retired by TZ-112 in January 2027. Each day it recorded what the board said of every coin and, 7 and 14 days later,
what the price did. Four months of it agree with three years of archive: the calculator's score and entry do not earn,
and nothing the record could still gather moves a decision (system map §10).

**The records stay as they were written and are never edited (inv. 38);** map §3.13 holds their schema.

| Path | Written | Content |
|---|---|---|
| `data/YYYY-MM-DD.jsonl` | once per date | `k:"s"` per covered coin, `k:"x"` per uncovered one |
| `out/YYYY-MM-DD-h7.jsonl`, `…-h14.jsonl` | once per date and horizon | `k:"oh"`, the BTC header, then `k:"o"` per coin |
| `runs.jsonl` | one line per run | `k:"r"` a run, `k:"g"` a date without a record |

**`write.js` runs on no schedule.** It stays for its `loadCatalysts()`: four benches of the gate — `verify_board.js`,
`board2_bench.js`, `prot_bench.js` and `exhaustion_bench.js` — read `catalysts.json` through it and fail where the
file is missing or malformed. Nothing else in it is called.
