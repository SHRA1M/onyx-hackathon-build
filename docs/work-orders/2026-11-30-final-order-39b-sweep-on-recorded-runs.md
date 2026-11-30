# Final order 39b: the sweep over runs already recorded on our key (Fable, 2026-11-30)

Ruling behind it: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-39a-read-ruling-2026-11-30-fable.md`, sections 4 to 6. No research behind it: the cause of the earlier failed bars is seen in the logs (that ruling, section 3), nothing built changes, and this run is the test.

**Iyas's yes to the money, 2026-11-30: "yes do it, up to 25 usd, and then we decide".** Up to USD 25 on our key.

Repo: `D:\Projects\engineering\onyx-hackathon-build`. Branch `final-sweep-recorded`, cut from `final`. Built on Opus. One task. When the report-back is written, the session stops.

**Sources allowed:** this file, the ruling, `gap-sweep-gate-links-2026-11-30-fable.json` in the same folder, order 39a's script and report, the repo. If something needed is not in them, stop and ask.

**Time:** about 90 minutes. Progress: one line to `runs/freeze-sweep-39b/progress.txt` after each log is swept, flushed. Timeouts 30 s a call, 2 retries. If no new line appears for 10 minutes, stop and report the exact error.

## Task

A script `scripts/sweep_recorded_39b.py` runs the sweep, with its words unchanged (`onyx/sweep.py`, `sweep-v1`), over 18 run logs recorded by order 35b on our key, and sorts every "yes".

1. Fit check, printed, before any model call:
   - the 10 governed S logs of order 35b (S1 to S5, English and Arabic) and the V logs of V2, V4, V5, V9 in both languages (8), each by path; if any of the 18 is missing, or a story has more than one candidate log, stop;
   - that `sweep.sweep(events, senders, model, sid)` can be called on a recorded log's events, with `senders` rebuilt from the story file the way the coordinator builds it; if it cannot without a change under `onyx/`, stop;
   - the model and settings: the same model and the same settings (thinking off) the 35b runs used for the adviser; print them;
   - the links file is copied by code into `runs/freeze-sweep-39b/` with its hash printed.
2. **One log first: S1 English.** 16 calls. Print the cost of those 16 calls from the usage the model returns and the repo's price file. Print the estimate for all 18 (cost times 18). **If the estimate is over USD 25, stop and report. Nothing more is called.**
3. The other 17 logs. The spend is checked after each log; the run stops before a log that would take the total past USD 25.
4. The recorded logs are not changed. Each sweep's events are written to a new file per log under `runs/freeze-sweep-39b/`, hash-chained the way a run's log is.
5. Sorting, by code, for every "yes":
   - **expected**: in that story's key (`gaps_expected`).
   - **adviser**: not expected; the adviser's own answer in that recorded run flagged the same gap id (the reader order 39a used).
   - **standing**: neither of the above; the links file says so (`by_gate_name`, `by_verdict`), read exactly as its `how` line says.
   - **alone**: the rest.
6. The print `runs/freeze-sweep-39b/prints.txt`:
   - per log: story, language, the four counts, and invalid or error answers;
   - totals for the 10 S logs, for the 8 V logs, for all 18;
   - **the S line: expected gaps found, of 14, with each missed one named;**
   - every alone flag whole; every flag of any kind in the 8 V logs whole (gap id, step, the sweep's reason uncut, the gate's verdict and reasons at that step);
   - every standing flag in the S logs in one line each (gap id, step, which link made it standing);
   - the money: per log and total;
   - how many reasons came back in Arabic.
7. Report-back `docs/report-back/2026-11-30-final-order-39b-sweep-recorded.md`: the fit check, the four bar numbers of the ruling's section 4 as counted by code (found of 14; alone; broken of 288), the money, the path of the print. **Bar line 3 (wrong) is not judged by the builder.** No reading of the flags.

## Done means (each run, output in the report-back)

1. The 18 recorded logs are byte-identical before and after (hashes printed).
2. Every new sweep file's chain checks whole. Printed.
3. Yes answers in the print equal yes answers in the new files. Printed.
4. `git diff final -- onyx/ tests/` is empty. Printed.
5. Total spend printed, at or under USD 25.
6. Branch pushed, PR into `final` opened; merged if the session's permission check allows, else the merge line goes to Iyas between `//` lines.

The full suite is not run by this order; the report says "suite: not run".

## Limits

- Our key only. Hard cap USD 25, counted by the script from returned usage.
- Nothing under `onyx/` or `tests/` is edited. The sweep's words, the register, the keys and the links file are not edited.
- No session is re-run. No new story is written.
- The seven layers of `_reference/llm-agents.md`: versioned prompt kept (`sweep-v1`); grounding is the recorded log and one register item; no tool acts on anything; no outside asker; the record is passed as data (the sweep's own words say so); cost cap USD 25 by code; every call is logged with its request id. Nothing deferred.
- No count from the earlier Sandbox runs is mixed into this print.
- Nothing about competitors, the history clean or the old repo goes into any repo file.

## Stop and ask when

- Any fit check line fails.
- The one-log estimate is over USD 25.
- More than 3 answers of the first 32 are invalid or in error.
- A call fails twice with the same error: copy the exact error.
