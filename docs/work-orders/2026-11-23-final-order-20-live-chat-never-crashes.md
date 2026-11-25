# Final order 20: the live chat never crashes, hangs or loses its record (Fable, 2026-11-23)

**One task: in the live chat, every failure ends in the fixed hand-over sentence and a log line, never a traceback, a long silence or a lost log. Build, test, report back, stop.** Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new branch `final-live-failures`, cut from `final` (`a5613b4` must be in it). **No model call. No spend. Mock tests only.**

**What this rests on.** `audit-2026-11-23/audit-list-2026-11-23-fable.md` items 1, 2, 4, 7, 8 and Iyas's picks at its end (1 fix, 2 fix, 4 fix, 7 fix after the mentor recording, 8 fix). The facts, with file and line: `audit-2026-11-23/ai-failure-facts.md`. Fable read `onyx/model.py` whole on `final`. Nothing was run. Every crash below is inferred from the code: the first test of each part proves it is real.

**No research behind this order, and none is owed:** nothing here was tried and failed. These are uncaught errors read in the code.

## The five parts

**A. A bad reply is a model failure (audit 1).** In both model classes in `onyx/model.py`: a 200 reply whose body is not JSON, is not an object, or (after the Sandbox class's translation) has no `choices[0].message`, raises a new error `BadReply`, a subclass of `urllib.error.URLError`. It is retried like a 503 and counted by `attempts_made` like one. So it takes the road a dead API already takes: `model_unavailable` in the log, hand-over, the `no_reply` sentence.

**B. A cut-off reply is a failed reply (audit 4).** In `_run_tools` (`onyx/agents/base.py`): a reply whose `finish_reason` is `length` or `max_tokens` fails the check with the error "the reply was cut off at the token limit", whatever its tool calls hold. It then takes the existing road: asked once more, then handed over.

**C. The live chat has a short clock (audit 2).** For the live session only (`onyx/live.py`, where it calls `from_env`): timeout **30 seconds** per attempt, **2 attempts**. Worst case about one minute before the hand-over sentence. Basis: order 15's recorded latency on our key, median 9.0 s, max 17.1 s (audit item 2); Iyas suggested about 30 s. Scenario and batch runs keep their own timeouts. `ATTEMPTS` stays 4 for them: the live figure is passed in, the constant is not changed.

**D. Anything else that goes wrong in a turn ends the same way (audit 1, 8).**
- In `live.py`, where a typed line is answered: any exception not already handled is caught. One log event `turn_failed` (`error`: the class name; `where`: the last frame's file and line; never the message text of the error, which may carry subscriber words). A hand-over case is opened the way the model-down path opens one. The subscriber sees `no_reply`. The session goes on.
- If the log itself cannot be written: the subscriber sees `no_reply`, the operator sees one line ("the log could not be written; this chat is closed"), the program ends with a non-zero code and no traceback. Nothing more is sent to the model.
- `MissingModelKey` at start: one line to the operator, non-zero code, no traceback.
- `onyx/coordinator.py` lines 519 and 546 (line numbers as in the audit; find them by the bare `except`): each keeps its behaviour and adds one log event `reask_skipped` with the error's class name.
- The catch is in the live chat only. A scenario or batch run still dies loudly on an unexpected error: that is wanted.

**E. A restart keeps the old log (audit 7).** `live.py` 626 to 628: when the session's log file exists at start, it is renamed with its last-modified time in the name (`<name>.<YYYYMMDD-HHMMSS>.jsonl`), never deleted or overwritten. One line to the operator names the kept file. Open cases in the kept log are not reloaded: say so in the same line.

## Allowed sources

The repo as it stands, this order, the two audit files named above. If a value is in none of them, stop and ask.

## Fit check first (before any change)

1. `git log --oneline -3` on `final`.
2. Part B and replay: count, over every recorded log under `runs/`, the model replies whose `finish_reason` is `length` or `max_tokens`. Print the count and the files. **If it is not 0, stop and ask**: those logs would replay differently.
3. Part D: can a hand-over case be opened from `live.py` after an exception inside the coordinator, without changing `onyx/gate.py` and without a gate decision being skipped for an act? One line. If not, stop and ask.
4. Every reader of the live log's file name (the `/cases` command, the replay viewer, the site build, the tests). One line each: does a renamed old log beside the new one change what it reads? If yes, stop and ask.
5. The two bare `except` places in `coordinator.py`: quote each line as found.

## Tests first (mock only)

`tests/test_live_failures_20.py`. For each of 1 to 6, first show the crash on today's code (the failing test's own traceback line goes in the report), then the fix:

1. Live session, model returns 200 with a body that is not JSON: `no_reply` shown, `model_unavailable` logged, a hand-over case open, the next typed line is answered.
2. The same for a body with no `choices`, and for the Sandbox class given a body with no `content`.
3. Live session, the retriever raises: `no_reply`, `turn_failed` logged with the class name, a case open, the session goes on.
4. Live session, the log write raises: `no_reply`, the one operator line, non-zero exit, no traceback text in the output.
5. A reply with `finish_reason: length` and one complete, valid tool call: not used; asked once more; a second cut-off hands over. The same with `max_tokens`.
6. Start with an existing log: the old file is still on disk under the new name, byte for byte; the new log starts empty.
7. The live model is built with timeout 30 and 2 attempts; `from_env()` called anywhere else still gives 600 and 4.
8. A hanging call in the live session (a mock that raises `TimeoutError`): two attempts, then `no_reply`.
9. Each of the two re-ask places, made to raise: `reask_skipped` is in the log; what the step shows is what it showed before.
10. `turn_failed` never holds the error's message text: raise an error whose message carries a made-up phone number; the number is not in the log.
11. Every recorded log replays equal (`tests/test_replay_unchanged.py`).

Full suite once at the end: print the line. 0 failed, or stop.

## Done means

1. The five fit-check lines.
2. For tests 1 to 6: the crash line on today's code, then passing. All eleven pass. The full suite line (0 failed).
3. `scripts/gate_stops.py` reprinted with `onyx/gate.py unchanged: True`. `scripts/gate_lists.py --check` True.
4. One CHANGELOG line. Report-back in `docs/report-back/`, opening with one line per part, A to E: the crash was real or not, fixed or not. A PR into `final`. **Do not merge.** Then stop.

## Limits

- Only these five parts. No prompt, register, tool definition, gate rule, key, scenario, sentence or page change. No new sentence: `no_reply` as it is in `live_text.json`, both languages.
- `onyx/gate.py` is not touched. No frozen key or scenario file is edited. No Arabic written by the builder. Made-up subscribers only. Nothing about other teams in any file.
- No model call of any kind, on our key or the Sandbox.
- If a part cannot be done inside these limits, stop and ask; the other parts are still finished and reported.
- The seven layers (`hq/_reference/llm-agents.md`): versioned prompt, grounding, gated tools, identity, injection defence and masking: unchanged, as shipped. Cost cap and router: unchanged; the live clock is shorter. Trace and evals: three new log events (`turn_failed`, `reask_skipped`, and `model_unavailable` now also for a bad reply); `turn_failed` carries no error text, so no subscriber words reach the log by this road; this order's tests are the eval.
