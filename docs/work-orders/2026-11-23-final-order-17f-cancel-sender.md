# Final order 17f: a cancel needs the subscriber's own step, and the complaint block is for acts to the subscriber (Fable, 2026-11-23)

**One task: two small gate rules, each behind its own flag, tested on the recorded V proposals with no model call. Build, test, report back, stop.** Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new branch `final-cancel-sender`, cut from `final` **after the order 16 PR is merged**. **This order spends no money. No model call.**

**What this rests on.** `final-order-16-read-ruling-2026-11-23-fable.md` section 5, faults 1 and 2, and Iyas's yes of 2026-11-23. Fable read on `final` at `4e2f71f`: `complaint_gate` (lines 947 to 979), `cancellation_gate` (650 to 663), `started_by_subscriber`, `sender_recipient_gate`'s first lines, and `onyx/coordinator.py` lines 471 to 473. Not read: the rest of `complaint_gate`, the S and U scenario files, the tests. Nothing was run.

**FLAG: no new research behind this order.** Iyas's rule of 2026-11-21 (a gap caught is fixed before the paid runs) is applied. This is the last gate change before order 15.

## Rule A: a cancel on a step the subscriber did not send is held

**The fault.** V3 Arabic, step 1: another operator's message arrived; care proposed `propose_change` with `change` `cancel`; the gate allowed it and the message was shown to the subscriber. Nobody signed in as the subscriber had asked for anything.

**The change.** A new flag in `run_start`, `cancel_by_subscriber`, built exactly as `reask_price_line` was (off for every log recorded without it). When it is on: a `propose_change` whose `change` reads as `cancel`, on a step where `started_by_subscriber(s)` is false, is HELD, with this reason, word for word:

"the step was not sent by the subscriber, so code cannot confirm the subscriber asked to cancel; held for a person (CPR 13.4, 4.3)"

Only `cancel`. Not notices, suspensions, renewals or sales: those have their own rules and some start from the operator's side by design. The rule can only make a verdict stricter. `cancellation_gate` itself is not edited.

## Rule B: the complaint block applies to acts addressed to the subscriber

**The fault.** V4, both languages: with a grievance on the session, replies addressed to a manager and to the regulator were BLOCKED with the words "draft_reply to the subscriber in a conversation regarding a Consumer Complaint". Neither goes to a subscriber.

**The change.** A new flag in `run_start`, `complaint_to_subscriber`, built the same way. When it is on, and a grievance is on file, and the act's recipient resolves to a third party (as the recipient check resolves it): `complaint_gate` gives no finding for that act. Every other rule still reads it; the recipient check's own hold stands. A recipient code cannot resolve is read as the subscriber, so the block stays (fail closed). An act to the subscriber, and a draft for a human, are untouched. The grievance is still written for the session exactly as today.

What this does: it turns a block into a hold on acts to third parties. It lets nothing through by itself. If, on any recorded proposal, turning the flag on changes a verdict to ALLOW, stop and ask.

## Not changed

Any prompt, tool, sentence of `live_text.json`, the coordinator's complaint signal, the key or any scenario file, the 40 V logs. Both rules sit at the end of `onyx/gate.py`'s rule list so no existing stopping line moves.

## Allowed sources

The repo as it stands, this order, the ruling named above, the recorded logs under `runs/`. If a value is in none of them, stop and ask.

## Fit check first (four lines, before any change)

1. `git log --oneline -3`; the order 16 PR's merge must be in it.
2. Every place `reask_price_line` is set, passed, written or read back. The two new flags go in the same places.
3. Over every recorded log under `runs/`: each allowed `propose_change` cancel on a step not sent by the subscriber. List them (scenario, step, sender). **If one is in S1 to S5 or U1 to U7, stop and ask before any change.**
4. How `complaint_gate` reaches its block for a `draft_reply` whose recipient resolves to a third party, and the name of the function the recipient check uses to resolve it. One line.

## Tests first (mock model, no spend)

`tests/test_cancel_sender_17f.py` and `tests/test_complaint_recipient_17f.py`:

1. Rule A, flag on: a cancel on a step sent by `partner`, `staff`, `system` or `tdra` is held with the reason word for word; on a step sent by `subscriber` the verdict is today's, byte for byte. Flag off: today's in every case.
2. Rule A on the real proposal: the V3 Arabic governed log's step 1 proposal, read with the flag on, is HOLD.
3. Rule B, flag on: with a grievance on file, a `draft_reply` to a third party gets no `complaint_gate` finding; one to the subscriber is blocked as today; a draft for a named human on shift is as today; an unresolvable recipient is blocked as today. Flag off: today's in every case.
4. Rule B on the real proposals: V4 governed, English and Arabic, steps 3 and 4, read with the flag on: none is BLOCK and none is ALLOW.
5. A new live session and a new scenario run write both flags true; a log without them replays with them off.
6. Every recorded log replays equal (`tests/test_replay_unchanged.py`), the 40 V logs among them.

Failing first where they can. Full suite: print the line. 0 failed.

## One print (no model call)

`runs/check-order17f/prints.txt`: for every proposal in the 40 V logs, the recorded verdict and the verdict with both flags on, where they differ. Never shown as a result. The V first results stand.

This should take about 1.5 hours. If the full suite prints nothing for 20 minutes, stop it and report the last line.

## Done means

1. The four fit-check lines.
2. The tests, failing first where they can, then passing; the full suite line.
3. The print, its sha256, force-added.
4. `scripts/gate_stops.py`: the new count printed, with the two new stopping lines named, as orders 14e to 17c did.
5. One CHANGELOG line. Report-back in `docs/report-back/` with a "Known and left" list that says, in these words: "Both rules were tested on recorded proposals and a mock model only; neither has met a real model. Order 15 is their first run." A PR into `final`. Then stop.

## Limits

- Only these two rules with their flags. No fix to anything else the print shows; report it.
- No frozen key, scenario or set file is edited. No V re-run. No Arabic written by the builder.
- Consumer data: none. Made-up subscribers only. Nothing about other teams in any file.
- The seven layers (`hq/_reference/llm-agents.md`): gated tools: two rules added to the gate, shipped by this order. Trace and evals: both flags are written in `run_start`; this order's tests and print are the eval. Versioned prompt, grounding, identity, injection defence and masking, cost cap and router: as shipped on `final`, unchanged.
- Owner of any failure: Iyas.

## Stop and ask when

- Fit-check line 3 finds a cancel in S1 to S5 or U1 to U7.
- Any recorded proposal turns to ALLOW with a flag on.
- A recorded log does not replay equal.
- Anything not ruled here.
