# Final order 21, done acts record and prompt v6.6: interim report-back (2026-11-25, Opus)

Interim. The session stopped at the context ceiling (380k) before the check runs. Branch `final-done-acts`, cut from `final` at `b80721a` (`100c230` in it). Order filed at `docs/work-orders/2026-11-24-final-order-21-done-acts-record-and-prompt-v6-6.md` (commit `0291d6f`). Nothing spent; no Sandbox call made.

## Fit check (five lines, before any change): passed, no stop

1. `final-done-acts` cut from `final` at `b80721a`; `100c230` is in it.
2. v6.5 is special in: `onyx/agents/base.py` (`PROMPT_V6_5`), `onyx/agents/care.py` (line lists), `onyx/tools.py` `PERSON_PROMPTS`, `onyx/runs.py` `CARE_PROMPTS` and `record` default, `onyx/live.py` `LiveSession` default (the `onyx chat` start-up). After: v6.6 joins each list; the two defaults move to v6.6, with `acts_record` following the prompt when not named. Scripts and tests that name v6.5 keep it.
3. Scenario run: a `gate` event with `verdict: allow`, proposal in `old_value`; a released hold is an `override_release` on the same entity id. Live: `act_carried_out` for an allow and for a person's release. Readable from the log in both.
4. `draft_reply` runs its own four gates (`GATES`), then `_decide`'s shared list, which already holds `message_gate`. Rule 7 sits in that shared list (`recorded_act_gate`), so it runs on every care verb with a message.
5. U5 step 2's user message rebuilt from `runs/check-order18/U5/run1.jsonl` (73,859 bytes): no record block today. The "after" print comes with the check runs.

## Built (uncommitted on the branch at stop)

- Part A: `coordinator.acts_done(events)`, `record_lines`, `check_acts_pair`; block `ACTS_HEADING` in care's user message (`base.messages_v6`), source lines on care's `release_event` (`acts_record`); `State.acts_record` from the same release (`Coordinator._acts_of`); live `_withdrawn_cancel` logs `act_carried_out` with `scope` and `withdrawn` (flag on only).
- Part B: `PROMPT_V6_6`, `V6_6_LINE` word for word; v6.6 wherever v6.5 is special.
- Part C: `tools.DENIES`, `DENIES_PROMPTS`, `DENIES_SCHEMA` (description word for word), check and definitions; the agent puts the field in `args`; `gate.recorded_act_gate` (rule 7, reason labelled `message_gate`, no clause), `recorded_act_reason`, `denies_field`; re-ask path accepts rule 7's reason (`without` state uses an empty record).
- Flag `acts_record` in `run_start`, coordinator, `runs.record` and replay, `LiveSession` and `replay_session`.
- X1 to X4 written beside U5, each equal to the set file's object (set file sha256 70f3dc9a... checked first).
- `check-order21` in `SKIP_ROOTS` and the 14f/14g/14h `FLAG_SKIP`. `tests/gate_checks.json`: lines moved by one (one `State` line), row `recorded-act` added. `docs/intent.json` regenerated. CHANGELOG entry written.
- `scripts/check_order21.py`: dry run on the mock (scratchpad, not `runs/`) worked: ten runs, settings check passed, prints with the counted table beside the key.

## Tests

- New: `tests/test_prompt_v6_6.py`, `tests/test_done_acts_21.py`. Before the code: 68 failed, 3 passed (the 3 pin today's behaviour). After: 71 passed. Care's messages at 476 steps in 189 recorded logs, pinned before any change (`tests/care_messages_order21.json`), are byte for byte equal; the 44 live logs send the same bytes (sha256) and replay equal.
- Full suite at stop: **31 failed, 2780 passed, 5 skipped, 10 xfailed**. 30 failures: tests that start a live session or a record without naming a prompt, now v6.6 by default, whose recorded replies lack `denies_recorded_act` (14k, 17a, 17a amendment 1, 17c, 17e, `test_live_failures_20` test 9, `test_prompt_v6_5` test 8). Fix as 17e did: pin `prompt="v6.5"` in their helpers. 1 failure: `test_gate_proof.py::test_six_cases[recorded-act:met_en]`, the new row's met case, not yet looked at.

## Not done

1. Fix the 31 failures; full suite to 0 failed.
2. `scripts/gate_stops.py` (old 58, new 59).
3. The ten Sandbox runs (needs a fresh short-term key from Iyas), prints, sha256, replays, table beside the key.
4. The full report-back with the "Known and left" list, and the PR into `final`.

## Notes for the full report

- Rule 7's reason joins the record lines as written in the block, each starting "- ", so it reads "the record shows: - step 1: ...". Literal reading of the order.
- The re-ask line reads "...no clause.. Call the same tool..." (the reason ends in a full stop, the line adds one): both word for word.
- The `message_reasked` event's reason text still says "(rule 2 or rule 5)" for a rule 7 re-ask, unchanged.
- Check-run timeout: 120 s per call (order 19's Sandbox batch value), 2 retries.

No stop question for hq.
