# Final order 22, interim: fit check stop (Opus, 2026-11-25)

Order: `docs/work-orders/2026-11-25-final-order-22-gap-sweep.md` (copied unchanged from `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-22-gap-sweep-2026-11-25.md`). Branch `final-gap-sweep`, cut from `origin/final`.

**Stopped at fit-check line 5.** The Sandbox road cannot force one tool. Nothing is built. No model call, no code change, no test written. The order's "Stop and ask when" names line 5.

## The five fit-check lines

1. **Passes.** `git log --oneline -3` on `final-gap-sweep`: `40d5192 Merge pull request #37 from SHRA1M/final-done-acts`, `2567306 Wrap 2026-11-25`, `0652f0f Final order 21`. `40d5192` is in it.
2. **Where a run ends.** `Coordinator.run()` (`onyx/coordinator.py` line 463) runs the steps and returns. No event closes a run: the last event is whatever the last step wrote. `runs.record` (line 181) and `runs._replayed` (line 345) both call `run.run()`, then nothing. Planned place for the sweep: a new call at the end of `run()` when the flag is on and every step was run (`until` is None), so its sixteen `sweep_verdict` events are the last lines of the log.
3. **Passes.** Replay feeds a response back by request id, not by position: `RecordedModel` builds a dict from `audit.iter_model_responses` (`onyx/model.py` line 278) and looks up `request_id`. Sixteen calls made in parallel, with ids `<sid>-sweep-<gap id>`, written in register order, replay equal. One note: replay compares only `runs.DECISIONS` (gate, abstain, override events). To prove the sweep events replay equal, `sweep_verdict` must be added to that set or compared on its own. Adding it changes nothing for old logs, which hold none.
4. **Passes.** From `runs/final-2026-11/S1/run1.jsonl`, no model call: the user message for gap-6 is written to `runs/check-order22/s1-en-gap-6-message.txt`, 8,459 characters. It holds "an automated system is selling". The register has 16 items (gap-1 to gap-15 and `candidate-4-4-fixed-term-bundle`).
5. **Fails.** The Sandbox road cannot force one tool.
   - Our code: `BedrockMessagesModel.complete` (`onyx/model.py` line 188) always sends `tool_choice: {"type": "auto"}`. Final order 19 ruled "Never anything else" (`final-order-19-sandbox-road-2026-11-23.md` line 16).
   - The model card, as quoted in `aws-docs-read-2026-11-23-fable.md` line 25: "Client-side tool calling (`tool_choice` types `auto` and `none` only)".
   - Claude docs, as quoted in `vendor-sources-read-gate-fix-2026-11-06-fable.md` line 85: on Claude Sonnet 5.5, `tool_choice` `any` and `tool` return a 400 error. The Sandbox model is `eu.anthropic.claude-sonnet-5-5` (`scripts/check_order21.py`).
   - Not tested live: that needs a Sandbox key from Iyas, and the order stops here before any run. Both limits come from earlier Fable reads; I did not reopen the pages.

## Also checked (build step 4, read only)

- `gap-sweep-check-set-2026-11-25-fable.json` sha256 `b6ef308c8f6cc0048c73183f9eb9b0d9a1505ba1c92a08a748c9c603e3c11aa0`: matches.
- `gap-sweep-check-key-2026-11-25-fable.json` sha256 `d474ec69bca98508436af9c9d360b755055a9b4152018c88477c5d95ace9a1b8`: matches.
- Neither is copied into the repo yet.

## The question for Fable

Part C.1 says the tool is "required", and fit-check line 5 says stop if the road cannot force it. It cannot. Which way?

- (a) Keep `tool_choice` auto with `sweep_item` as the only tool. A reply with no `sweep_item` call is marked `invalid`, as part C.2 already says ("the call returned no usable sweep_item"). No change to `onyx/model.py`. Part D's count d shows how often it happens.
- (b) Something else Fable rules.

What I would pick: (a). It needs no change to the road. Order 21's check runs used auto, and the replies there carried a tool call. But it is Fable's call, since the order names this as a stop.

## What was and was not run

- Run: `git fetch`, the new branch, the fit-check script for line 4 (reads one log, writes one text file), sha256 of the two files.
- Not run: any build step, any test, the full suite, any Sandbox call, `gate_stops.py`.
- Nothing changed in `onyx/`, `tests/` or `runs/` beyond the one fit-check file.
