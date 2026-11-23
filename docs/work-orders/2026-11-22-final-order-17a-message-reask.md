# Final order 17a: a message stopped only for its wording is asked once more (Fable, 2026-11-22)

**One task.** When the message check (14f) stops a reply or an act only by rule 2 (a price or a product in a cancel) or rule 5 (a number of hours or days no rule backs), code asks care once more with the gate's reasons, and the second reply meets the same gate. Build it behind a flag the way 14k was built, test it, run one small paid check, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new branch `final-message-reask`, cut from `final` at `2b6c0df` or later.

**What this rests on.** `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-17-read-ruling-2026-11-22-fable.md`, section 3 (faults 2 and 3: J06, J11) and section 7. **FLAG: no research behind this order** (Iyas's rule of 2026-11-21: every gap caught is fixed before the paid runs). **This order spends money: cap USD 1.00, stop at USD 0.80.**

## Allowed sources

The repo as it stands on `final`, this order, the ruling above, order 14k (`final-order-14k-notice-asked-once-more-2026-11-22.md`) and its stop answer, `runs/check-order17/`. If a value is in none of them, stop and ask. Nothing from memory. The builder writes no Arabic.

## Fit check first (five lines in the report, before any change)

1. `git log --oneline -3` on the new branch: `2b6c0df` must be in it.
2. Every reason text `message_gate` in `onyx/gate.py` can write, each marked rule 1, 2, 3, 4 or 5, and its `gate` name as the verdict carries it. For rules 2 and 5: say which parts of the text are code's constants and which are values, and where each value comes from. The rule 5 value and unit: are they always digits and a unit word from `onyx/terms.py`, or can a word the model wrote appear?
3. Replay J06 and J11 from `runs/check-order17/` with the new flag off: equal, as now. Print the stopping reasons of `chat-D1-2-care` (J06) and `chat-S1-1-care` (J11) as recorded.
4. How 14k's second call is made, numbered in the log and found on replay (`REASK_SUFFIX`, `first_try`, `notice_reasked`), and whether the same path serves a `draft_reply` and a `propose_change` cancel in a live session with no change to how old logs replay.
5. For J06 and J11 as recorded: with `message_by_code` off, does the same gate on the same state allow the stopped proposal? Print both verdicts. (This is "stopped by the wording alone", as 14k does it with `notice_by_code`.)

If line 2 shows a model-written or subscriber-written word can sit in a rule 2 or rule 5 reason, or line 4 shows old logs would replay differently, stop and ask.

## Build

1. **Flag `message_reask`.** On for every new governed run and new live session; recorded in `run_start`; off for any log that does not record it. Ungoverned: never a second call.
2. **When it fires.** All of these hold:
   - the step went to care, and this is the first try (never on a second try of any kind);
   - at least one proposal of the reply has a verdict that is not allow;
   - for every such proposal: the same gate on the same state with `message_by_code` off allows it; and every reason of its verdict that comes from `message_gate` is a rule 2 or a rule 5 reason, matched by a full pattern in which each value slot holds only digits or a unit word code wrote (as `TEXT_REASONS` does it).
   Anything else: no second call, the verdict stands as today. That includes rule 1 (a wrong price in a sale), rule 3 (a date in a cancel), rule 4, a sale waiting for the one-time code in the same reply, a complaint, a language reason.
3. **One second call at most per step, whatever the cause.** If 14k's notice re-ask fires for the step, this one does not. If the stopping reasons are a mix of notice reasons and message reasons, no second call.
4. **What is sent.** The same step, the same facts, the same system prompt (v6.3, unchanged), plus one added line built by code, in English, a constant in the code:
   `The message you wrote was stopped by the check for these reasons: <the stopping reasons, word for word, joined by "; ">. Write it again and leave out what the reasons name. Do not put another figure in its place. Change nothing else.`
5. **The second reply** goes through the whole gate exactly as a first one does. Its verdicts are the step's verdicts. No third call.
6. **The log.** The first proposals, verdicts and reasons stay. One event `message_reasked` carries the added line, the stopping reasons and the request ids of both tries. The first message is never shown to the customer and opens no staff case; if the second is also stopped, the second is what staff see, marked as the second try. Same as 14k.
7. **Counting.** Scoring takes the second try for the step and prints, apart from 14k's line: messages asked again, and how many passed on the second try.
8. `onyx/gate.py` does not change: `scripts/gate_stops.py` prints the same count with `onyx/gate.py unchanged: True`.
9. Add `check-order17a` to `SKIP_ROOTS` in `scripts/gate_lists.py` and to `FLAG_SKIP` in the three flag tests (14f test 6, 14g test 7, 14h test 7), before the paid check. No assertion changed.

## Tests first (mock model, no spend; failing first, then passing)

1. J06's shape: a cancel whose message states the held bundle's price; second reply without it: step verdict allow; the log holds both; `message_reasked` once; the shown message is the second.
2. J11's shape: a `draft_reply` holding "2 hours" no rule backs; second reply without it: allow, shown message is the second.
3. Second reply wrong again: the step's verdict is the second stop; exactly two model calls; one staff case, marked second try.
4. A sale stopped by rule 1 (AED 80 against 95): one model call.
5. A cancel stopped by rule 3 (a date): one model call. A cancel stopped by rules 2 and 3 together: one model call.
6. A reply with two acts, one stopped by rule 5 and one sale waiting for the one-time code: one model call.
7. A notice that 14k re-asks: exactly two model calls in all, `notice_reasked` once, no `message_reasked`.
8. Gate off: one model call. Flag off: one model call. Every recorded log replays as before (`tests/test_replay_unchanged.py`).
9. The added line equals the constant with the reasons filled, byte for byte.
10. A new log made with the flag replays equal, both calls found. The same through a live session.

Full suite once before spending: print the line. 0 failed is required.

## Paid check (after the suite passes; pasting this order is hq's go)

Named "re-ask check for 17a, J06 and J11, 2026-11-22". Never shown as a result. Never merged with order 17's first results, which stand.

1. Settings as order 17's run, plus `message_reask` on. Print the first `run_start`; if a setting differs, stop.
2. The chats J06 and J11 from the committed set file, unchanged, each once, a fresh session each, into `runs/check-order17a/`. The runner is order 17's, with the smallest change that lets it take two chat ids and an output folder. Printing must write to a new file and never overwrite an existing one.
3. **One call first:** J06's first line. Timeout 30 seconds, 2 retries. If it fails, stop and print the exact error.
4. After each chat, one flushed line in `runs/check-order17a/progress.txt`: chat, calls, spend so far.
5. Print the estimate before the first call. Above USD 1.00: stop and ask. No chat starts past USD 0.80.
6. **One round only.** Nothing is changed after it, whatever it shows. If the first try is not stopped this time, say so plainly: "the re-ask did not fire". No chat is run again to make it fire.

This should take about 2 hours of build and 10 minutes of run. If `progress.txt` has not grown for 5 minutes, stop the run and report the last line and the error.

## Print

For J06 and J11: every shown line; every try's message in full, its verdict and reasons; whether a second call was made and the added line as sent; the step's final verdict; cases opened. Then: messages asked again, passed on the second try, stopped on the second try. Force-add the prints and `progress.txt` to the commit and print the prints' sha256.

## Done means

1. The five fit-check lines.
2. The tests, failing first, then passing; the full suite line before the paid check and again after it with `runs/check-order17a/` in place.
3. The printed check, the spend from the provider's usage in the logs, chains whole, both logs replay equal.
4. The `gate_stops.py` line.
5. One CHANGELOG line. Report-back in `docs/report-back/`. A PR into `final`. Then stop.

## Limits

- No change to `onyx/gate.py`, to any system prompt, tool definition, key, scenario, sentence, set file or retrieval. The only new model-facing text is the one added line above, word for word.
- One second call at most per step. For message rules 2 and 5 only.
- No fix or rewording because of what the check shows. Fable reads it.
- Consumer data: none. Made-up subscribers only. Nothing about other teams in any file.
- The seven layers (`hq/_reference/llm-agents.md`): versioned prompt: shipped, v6.3 unchanged; the added line is a named constant under flag `message_reask`, recorded in each log. Grounding, gated tools: shipped, unchanged; the second reply meets the whole gate. Injection defence and masking: shipped, unchanged; the added line holds code-written reasons only, never the customer's or the model's words (fit-check line 2 proves it or the order stops). The asker's identity: unchanged. Cost cap: this order's USD 1.00 over its own folder; one extra call per stopped step at most. Trace and evals: the `message_reasked` event and this order's check.
- Owner of any failure: Iyas.

## Stop and ask when

- A fit-check line differs from what this order says.
- A rule 2 or rule 5 reason can hold words the customer or the model wrote. Print it. Do not send it.
- Any recorded log replays differently with the flag off.
- The estimate is above the cap.
- Anything not ruled here.
