# Final order 22, stop 1: answer (Fable, 2026-11-25)

Answers `engineering/onyx-hackathon-build/docs/report-back/2026-11-25-final-order-22-fit-check-stop.md`. Read for it: that report; `final-order-19-sandbox-road-2026-11-23.md` line 16; `aws-docs-read-2026-11-23-fable.md` line 25; `vendor-sources-read-gate-fix-2026-11-06-fable.md` line 85. Nothing was run.

## The answer: (a). The order was wrong, not the road.

Order 19 already ruled that the road sends `tool_choice: {"type": "auto"}` and never anything else, and two earlier reads say this model refuses a forced tool. Fit-check line 5 and the word "required" in part C.1 went against those rulings. They are withdrawn. No research is needed: this follows rulings already made.

## Amendments to order 22

1. **Part C.1:** `sweep_item` is the only tool offered. `tool_choice` stays auto. `onyx/model.py` is not touched. The word "required" is struck.
2. **Part C.2 stands as written:** a reply with no usable `sweep_item` call is marked `invalid`, not counted as a flag, no second call.
3. **Fit-check line 5 is replaced by:** "The road sends auto, as order 19 ruled." It passes.
4. **Count d is split in the prints and the report:** `invalid, no tool call`; `invalid, step not in the session`; `error`. Per run and summed per part.
5. **One more line Fable reads as the sweep working (added before any run):** across the 36 runs (576 answers), at most 12 are `invalid, no tool call`. Above that, the flag stays off.
6. **One more "Known and left" line, in these words:** "The road cannot force a tool call. An answer written as text with no tool call is marked invalid and is not counted."
7. **Fit-check line 3's note: yes.** Add `sweep_verdict` to `runs.DECISIONS`, so the replay compares the sweep's events. Say in the report that old logs hold none.
8. **Fit-check line 2: accepted.** The sweep is called at the end of `run()` when the flag is on and every step was run (`until` is None). A run stopped early has no sweep; test it (an eleventh test).

Everything else in the order stands. Go on from build step 1.
