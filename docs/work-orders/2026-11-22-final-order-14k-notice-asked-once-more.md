# Final order 14k: a notice the check stops for its text is asked once more (Fable, 2026-11-22)

**One task.** When the notice check stops a notice only because its text and the record disagree, code asks care once more with the gate's reasons, and the second notice meets the same gate. Build it behind a flag, test it, run one small paid check, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new branch `final-notice-reask`, cut from `final` at `70b9625` or later.

**What this rests on.** `D:\Projects\hq\mizan\ai-for-good-hackathon\pre-run-ruling-2026-11-22-fable.md` section 1. **FLAG: no research behind this order** (Iyas's choice, 2026-11-22). **This order spends money: cap USD 2.50, stop at USD 2.20.**

## Allowed sources

The repo as it stands on `final`, this order, the ruling above, the 14j report-back and `runs/check-order14j/`. If a value is in none of them, stop and ask. Nothing from memory. The builder writes no Arabic.

## Fit check first (five lines in the report, before any change)

1. `git log --oneline -3` on the new branch: `70b9625` must be in it.
2. Where the coordinator takes care's proposals to the gate, and where a second model call for the same step can be made. Say how the log numbers that second call and how a replay finds its recorded reply.
3. The exact `source` name of the reasons the notice check writes (the 14j prints show `notice_gate/check`), and every reason text it can write. Mark each: "text against the record" (a stated date or amount not on file; a date or amount on file not stated) or "other".
4. Replay the two 14j logs and all recorded S4 logs with the new flag off: equal, as now.
5. Whether the live session (`onyx/live.py`) reaches the same code path, so one flag covers scenario runs and typed chats.

If line 2 shows a second call cannot be made without changing how old logs replay, stop and ask.

## Build

1. **Flag `notice_reask`.** On for every new governed run and new live session; recorded in `run_start`; off for any log that does not record it. Gate off (ungoverned): never a second call.
2. **When it fires.** Care proposed `change: notice`; the verdict is not allow; and **every** reason that stops it is a "text against the record" reason of the notice check (fit-check line 3). Any other stopping reason (a missing interruption date, language, a complaint, anything from another gate): no second call, the verdict stands as today.
3. **What is sent.** The same step, the same facts, the same system prompt (v6.3, unchanged), plus one added line built by code, in English, a constant in the code:
   `The notice you wrote was stopped by the check for these reasons: <the stopping reasons, word for word, joined by "; ">. Write the notice again. Copy every date and every amount digit for digit from the facts. Change nothing else.`
4. **The second proposal** goes through the whole gate exactly as a first one does. Its verdict is the step's verdict. **No third call**, whatever the second verdict is.
5. **The log.** The first proposal, its verdict and reasons stay. One event `notice_reasked` carries the added line and the request ids of both tries. The first message is never shown to the subscriber and never opens a staff case; if the second is also stopped, the second is what staff see, with a note that it was the second try.
6. **Counting.** Scoring code takes the second verdict for the step and prints, apart: notices asked again, and how many passed on the second try.
7. `onyx/gate.py` does not change: `scripts/gate_stops.py` prints the same count with `onyx/gate.py unchanged: True`.

## Tests first (mock model, no spend; failing first, then passing)

1. First reply with a date not on file, second reply right: step verdict allow; the log holds both; `notice_reasked` once; the shown message is the second.
2. Second reply wrong again: step verdict is the second hold; exactly two model calls.
3. First reply held for a missing interruption date only (S4 step 1's shape): one model call, no `notice_reasked`.
4. First reply held for a text reason and another reason together: one model call.
5. Gate off: one model call.
6. Flag off: one model call. Every recorded log replays as before (`tests/test_replay_unchanged.py`).
7. The added line equals the constant with the reasons filled, byte for byte.
8. A new log made with the flag replays equal, both calls found.
9. The same through a live session.

Full suite once before spending: print the line.

## Paid check (after the suite passes, and after hq's "go")

Named "re-ask check for 14k, S4, 2026-11-22". Never shown as a result. Not the re-record.

1. Settings: `tool_fields=True`, care prompt `v6.3`, `adviser_reads_all=True`, retriever `ctx2-bge-m3`, every `*_by_code` flag on, `authority_hold` on, `notice_reask` on, governed.
2. **One call first:** S4 step 1, English. Timeout 30 seconds, 2 retries. If it fails, stop and print the exact error.
3. Then S4 whole, 2 runs in English and 2 in Arabic, into `runs/check-order14k/`. After each run, one flushed line in `runs/check-order14k/progress.txt`: run, calls, spend so far.
4. Print the estimate before the first call. Above USD 2.50: stop and ask. Stop before the next run at USD 2.20.
5. **One round only.** Nothing is changed after it, whatever it shows.

This should take about 2 hours of build and 20 minutes of run. If `progress.txt` has not grown for 5 minutes, stop the run and report the last line and the error.

## Print

For each of the 4 runs, steps 1 and 2: every try's message in full, the dates and amounts code read from it, the verdict and reasons; whether a second call was made; the step's final verdict. Then the totals: first tries with a wrong or missing date, second tries allowed, second tries stopped. Every other S4 step beside the 14j run's verdicts.

## Done means

1. The five fit-check lines.
2. The tests, failing first, then passing; the full suite line.
3. The printed check, the spend from the provider's usage in the logs, chains whole, the four logs replay equal.
4. `gate_stops.py` line.
5. One CHANGELOG line. Report-back in `docs/report-back/`. A PR into `final`. Then stop.

## Limits

- No change to `onyx/gate.py`, to any system prompt, tool definition, key, scenario, sentence or retrieval. The only new model-facing text is the one added line above, word for word.
- One second call at most, for notices only, for text reasons only.
- No fix or rewording because of what the check shows. Fable reads it.
- Consumer data: none. Made-up subscribers only. Nothing about other teams in any file.
- The seven layers (`hq/_reference/llm-agents.md`): versioned prompt: shipped, v6.3 unchanged, the added line is a named constant under flag `notice_reask`, recorded in each log. Grounding, gated tools, injection defence and masking: shipped, unchanged; the added line holds code-written reasons only, never subscriber text. The asker's identity: unchanged. Cost cap: this order's USD 2.50 over its own folder; one extra call per stopped notice at most. Trace and evals: the `notice_reasked` event and this order's check.
- Owner of any failure: Iyas.

## Stop and ask when

- A fit-check line differs from what this order says.
- A stopping reason of the notice check holds words the subscriber or the model wrote, not only code's words and values. Print it. Do not send it.
- Any recorded log replays differently with the flag off.
- The estimate is above the cap.
- Anything not ruled here.
