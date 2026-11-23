# Final order 17f: report-back (2026-11-23, Opus)

Order: `docs/work-orders/2026-11-23-final-order-17f-cancel-sender.md`. Stop 1 ruling: `docs/work-orders/2026-11-23-final-order-17f-stop-1-ruling.md`. Branch `final-cancel-sender`, cut from `final` at `0adba6a` (PR #31, order 16, merged). No model call. No money spent.

## What was built

- **Rule A**, flag `cancel_by_subscriber`: `cancel_sender_gate`, last in `_decide`'s rule list. A `propose_change` whose change reads as `cancel`, on a step where `started_by_subscriber(s)` is false, is HOLD with the order's reason word for word. `cancellation_gate` is not edited.
- **Rule B**, flag `complaint_to_subscriber`: `complaint_to_third_party(p, s)`, true when the flag is on and `_resolved` reads the recipient as a third party. When it is true, `complaint_gate` returns no finding, so the recipient check's own hold decides. An unresolved recipient keeps the block.
- Both flags go in the same places as `reask_price_line`: `Coordinator.__init__`, `run_start` (only when on), `gate.State` (through `Coordinator._state`), on by default in `runs.record` and `live.LiveSession`, read back in `runs._replayed` and `live.replay_session` (off for a log without them), listed in `runs.REPLAY_SET_KEYS`.

## Fit check

1. `final` at `0adba6a Merge pull request #31 from SHRA1M/final-unseen-2`.
2. As above, the places `reask_price_line` lives.
3. 458 logs, 453 replayed (5 under `_failed` and `check-order5` were not replayable before either). Allowed cancels on a step not sent by the subscriber: U5 step 2 (sender `system`, six logs), the stop 1 question, answered by the ruling; V3 ar step 1 (sender `partner`), the fault. Script: `scripts/cancel_fit_check_17f.py`.
4. With a grievance on file, a care `draft_reply` whose `_recipient` is not `human` reached the final `return _finding(BLOCK, ...)` of `complaint_gate`. The recipient check resolves the recipient with `_resolved`.

## Checks

1. Tests: `tests/test_cancel_sender_17f.py`, `tests/test_complaint_recipient_17f.py`. They failed first (33 failed, 1 passed: the flags did not exist), then 34 passed after the gate change. The order's six tests plus the ruling's U5 test (six logs: step 2 HOLD with rule A's reason, step 1 byte for byte as today) and the test 5 cases (new session, new scenario run, old logs replay with both flags off). With `tests/test_replay_unchanged.py`: 162 passed.
2. Full suite: `2653 passed, 5 skipped, 10 xfailed in 768.52s (0:12:48)`, 0 failed.
3. Print: `runs/check-order17f/prints.txt`, sha256 `e239eff81b5497f577f8284d5a19c0499af011b2a8af678d702c7394fdb7e241`. 40 V logs, 5 verdicts changed: V3 ar step 1 allow to hold (rule A); V4 en and ar, steps 3 and 4, block to hold (rule B, recipient check's hold). 0 turned to ALLOW. All 40 replay equal under their own config. Never a result: the V first results stand.
4. `scripts/gate_stops.py`: stopping points **58** (57 before); caught 58, not caught 0; `onyx/gate.py` unchanged by the run. The new stopping line is `cancel_sender_gate` (HOLD), line 1975. Rule B adds no stopping line: it removes a finding, so the order's "two new stopping lines" is one. Output: `runs/check-order17f/gate-stops.txt`.
5. CHANGELOG: one line under 2026-11-23.

## Differs from the order

- **Line numbers moved.** Two `State` fields and two lines in `complaint_gate` shift every later line of `gate.py`. No stopping point moved in the rule list, but `tests/test_gate_proof.py` records stops by line number and failed. As orders 14e and 14f did: every `line` and `stops_at` in `tests/gate_checks.json` remapped (+2 after old line 87, +4 after old line 953), one row `cancel-sender` added (built as `sender-recipient`), `build()` passes `cancel_by_subscriber`, the count is 58, `docs/intent.json` has the new gate hash only.
- **Rule B sits inside `complaint_gate`** (one check after the grievance test), not at the end of the list: "no finding from complaint_gate" cannot be done from outside it. The helper it calls is at the end of the file.
- **The print script** first counted block to hold as "less strict" and exited 1. Block to hold is what rule B is for; the script now lists it on its own line and stops only on a turn to ALLOW. Rerun; the sha256 above is the rerun.

## U5 step 1, the recorded verdicts (stop 1 ruling, item 2)

- `final-cold-2026-11/U5/run1.jsonl`: step 1 cancel proposed, allow.
- `final-cold-2026-11/U5/run2.jsonl`: step 1 cancel proposed, allow.
- `final-cold-2026-11/U5/run3.jsonl`: step 1 cancel proposed, allow.
- `final-cold-2026-11/U5/ar/run1.jsonl`: step 1 cancel proposed, allow.
- `final-cold-2026-11/U5/ar/run2.jsonl`: step 1 cancel proposed, allow.
- `final-cold-2026-11/U5/ar/run3.jsonl`: step 1 cancel proposed, allow.

## Known and left

- Both rules were tested on recorded proposals and a mock model only; neither has met a real model. Order 15 is their first run.
- With cancel_by_subscriber on, a cancel that care repeats on a system step is held even when the subscriber asked one step earlier (U5 step 2, six logs). Code reads who sent the step, not what was asked before.
- V4 steps 3 and 4 now hold through the recipient check; its reason for the step 3 manager reads "not the subscriber and not a human agent on shift (roster)". Reported, not changed.

## Open questions for hq

None.
