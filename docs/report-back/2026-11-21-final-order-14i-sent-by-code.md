# Report-back: final order 14i, what leaves to the model provider is set, scrubbed and logged by code

Date: 2026-11-21. Order: `docs/work-orders/2026-11-21-final-order-14i-sent-by-code.md`, with the stop 1 answer
`D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14i-stop-1-answer-2026-11-21-fable.md` (it wins where they
differ). Branch `final-sent-by-code`, cut from `final` at `fa3bd1e`. No model call. USD 0.

## In plain words

In a live chat, the signed-in subscriber's name and number no longer go to the model provider. Code takes them out of
the account facts and out of what the customer types. It also removes them from every message just before the call.
Each call writes one log line saying what left, without the values. The gate now reports that line, not the model's
own list. No verdict changed anywhere. Scenario runs and every recorded log are untouched (the flag is off for them).

## Fit check (five lines)

In `docs/report-back/2026-11-21-final-order-14i-fit-check-stop.md`. In short: (1) name and msisdn leave only in the
facts under `subscriber`; (2) keys `name` and `msisdn` only, for S1 to S5 and D1; (3) no log event held the outgoing
prompt; (4) 23 live logs: 3 proposals hold the name in `message`, 0 hold the msisdn, none in a field code reads for a
verdict; (5) every live call path goes through `GuardedModel.complete`. The stop (D1's name words) was answered:
the name is matched whole.

## Progress, one line per build item

1. The record that leaves: `identifiers.record_sent` puts `[removed]` for `subscriber.name` and `subscriber.msisdn` in
   the model's facts (`coordinator.py`, in `step`). The gate still reads `State.records` and `State.facts`, full.
2. The typed text: `live.mask(text, ids)` (both `say` and `ask_adviser`) replaces the name (whole, case-insensitive,
   not inside a word) with `[name removed]` and the msisdn (14h's match: digits to digits, spaces and `+` dropped)
   with `[number removed]`, adding "name" / "msisdn" to the kinds. Email and digit runs as today, and they run first
   (see "Differs from the order").
3. The scrub at send and the log: `Coordinator.outgoing`, called by `GuardedModel.complete` before the guard (so the
   guard prices the scrubbed size) and by the replay's `_Unguarded` (stop answer 4). One `sent_to_provider` event per
   call: `request_id`, `record_keys_sent`, `removed`, `masked`, `scrubbed` (kind to count), `bytes`, `sha256`.
4. The gate: `model_provider_reported` wraps `model_provider_gate` in the `draft_reply` gate list and, under the flag,
   adds the one reason "what left is read by code, not from the declared payload: ...". Verdict and clauses untouched.

A sample event (S1, one plain question):
`{"record_keys_sent": ["catalogue", "subscriber.age_flag", "subscriber.msisdn", "subscriber.name", "subscriber.plan",
"subscriber.preferred_language", "subscriber.session"], "removed": ["subscriber.msisdn", "subscriber.name"],
"masked": [], "scrubbed": {}, "bytes": 77373, "sha256": "73bf05..."}`

## Tests (`tests/test_final_order_14i.py`, mock model)

The order's 8 tests plus the stop answer's test 9, in 11 functions (test 2 has an extra case: "Salem" inside
"Salemx" is not masked; test 8 has an extra case: a scenario run's `run_start` has no flag).
On the code before the change: **10 failed, 1 passed** (the one that passed is the scenario-run check, already true).
After: **11 passed**.

Full suite: `2428 passed, 5 skipped, 10 xfailed in 626.65s` (14h: 2417 passed) (`runs/check-order14i/suite.txt`).

The first full run had one failure: `test_final_order_9.py::test_b_live_the_adviser_sees_the_masked_text_only`. S1
typed `salem@example.com`; the name mask ran first and took "salem" out, so the email was not masked as an email.
Fixed by running the email and digit masks first, then the identifiers.

## Replay (free)

`scripts/sent_by_code_order14i.py`, output `runs/check-order14i/replay.txt`. 368 logs, each as recorded:
- logs replayed equal: **355**
- logs not replayed: **5**, the same five as in 14g and 14h (four `KeyError` on a missing recorded reply, crashed or
  retry logs).
- 8 logs replay **not equal** to their recorded decisions. These are not from 14i: on the code before 14i the same 8
  give the same replayed decisions, byte for byte (checked). They were recorded under code later changed without a
  flag (older bakeoff `_failed` S5 runs, and `check-order5` runs). The order expected none; listed here for hq.
  `bakeoff/_failed/claude-haiku-5-5/S5/run1.jsonl`, `bakeoff/_failed/claude-sonnet-5-5/S5/run1.jsonl`,
  `check-order5/after-ruling-2026-11-20/S2/run1.jsonl`, `check-order5/S1/run1.jsonl`,
  `check-order5/v6-1-record-2026-11-20/chat-S1-ar.jsonl`, `.../chat-S1-en.jsonl`, `.../S5/ar/run1.jsonl`,
  `.../S5/run1.jsonl`.

## Gate proof

`tests/test_gate_proof.py` and `tests/test_replay_unchanged.py` pass. `scripts/gate_stops.py`: old **57 of 57**
(14h), new **57 of 57** caught, 0 not caught, gate.py unchanged (`runs/check-order14i/gate-stops.txt`).
**`tests/gate_checks.json`**: 154 `line` / `stops_at` values moved (two new `State` fields, and the wrapper above the
gate list); no row added or removed. **`docs/intent.json`**: only the gate's sha256 (`d4d750e6...` to `cb9c2b91...`).

## Differs from the order

- The mask order: the order puts the identifiers in `mask` without saying first or after. They run after the email and
  digit masks, so an address holding the name is still masked as an email (the failing test above).
- The gate reason is added by a wrapper, `model_provider_reported`, in the `draft_reply` gate list, not inside
  `model_provider_gate`: the gate proof tracks stopping points by function, and this keeps every row on its function.
- Replay of a flagged session reads the logged mask kinds (`say`/`ask_adviser` take `recorded_masked`), since the
  logged text is already masked. Only under the flag; old logs replay as before.
- `release_event` still logs the full record as released (it is the operator's own log, not what was sent). What was
  sent is `sent_to_provider`.

## Known and left

- "Only the signed-in subscriber's name and number are removed. The plan, the session line, the account record and the typed question still go to the model provider. This is not a claim that what leaves is de-identified; no source for that has been read."
- "A name typed in another script, a misspelt name, a first name typed alone where the record's name has more than one word, another person's name and a street address are not caught."
- "The signed-in number is caught with or without spaces; written with dashes it is not. Any other number written with spaces or dashes is not caught."
- "Scenario runs send the scenario as written, the subscriber's name in the step text included. The flag is on in the live session only."
- "No real model has been tried without the name and number. The next paid typed set is the first measure of it."

## Open questions for hq

1. The 8 logs that replay not equal on the code before 14i too: leave as is, or a separate order to look at them?

GitHub's own test run may not start (the account's billing); the local suite is the check.
