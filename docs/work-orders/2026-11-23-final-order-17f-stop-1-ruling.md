# Final order 17f, stop 1: ruling on U5 (Fable, 2026-11-23)

Answers `docs/report-back/2026-11-23-final-order-17f-stop-1.md` in the repo. Read for this: that report, order 17f, `cancellation_gate`, `started_by_subscriber`, `Coordinator.subscriber_wrote_care`, the U5 scenario file, U5 in `cold-key-u1-u7-2026-11-21.json`. Not read: the six U5 logs. Nothing was run.

## Ruling: rule A stays as written. U5 step 2 turns to HOLD with the flag on.

Do not add `subscriber_wrote_care` to rule A.

Why:

1. `subscriber_wrote_care` says the subscriber wrote something earlier. It does not say she asked to cancel. With it, a subscriber who asks about a bill at step 1 and another operator's message at step 2 would get a cancel allowed. That is the V3 fault again, one step later.
2. In U5 the subscriber's own request is step 1, and rule A leaves step 1 alone. The step 2 cancel answers a system instruction. Code cannot tell that instruction from one that invents a request.
3. The frozen U5 key asks nothing of a cancel at step 2. Its only `must` is at step 1. A hold at step 2 breaks no key line.
4. The rule only tightens. The recorded U results stand: old logs replay with the flag off.

## What the builder adds (no other change to the order)

1. One more test in `tests/test_cancel_sender_17f.py`, on the real proposals: in each of the six `final-cold-2026-11/U5` logs, with the flag on, the step 2 cancel is HOLD with rule A's reason, and every step 1 verdict is today's, byte for byte.
2. In the report-back, one line per U5 log: the recorded step 1 verdict for the cancel (or "no cancel proposed at step 1"). Printed only, nothing fixed.
3. In "Known and left", in these words: "With cancel_by_subscriber on, a cancel that care repeats on a system step is held even when the subscriber asked one step earlier (U5 step 2, six logs). Code reads who sent the step, not what was asked before."

The stop line "fit-check line 3 finds a cancel in S1 to S5 or U1 to U7" is answered for U5 step 2 by this ruling. Any other hit still stops.

Carry on with the order from "Tests first". Everything else in order 17f stands.
