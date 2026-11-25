# Final order 21, done acts record and prompt v6.6: report-back (2026-11-25, Opus)

Order: `docs/work-orders/2026-11-24-final-order-21-done-acts-record-and-prompt-v6-6.md` (from `hq/mizan/ai-for-good-hackathon/final-order-21-done-acts-record-and-prompt-v6-6-2026-11-24.md`). Branch `final-done-acts`, cut from `final` at `b80721a` (`100c230` in it). Built over two sessions; the first stopped at the context ceiling and left `docs/report-back/2026-11-25-final-order-21-done-acts-interim.md`. Spent on our key: USD 0. The ten check runs went on ITU's Sandbox only.

## In plain words

Care is now shown a list, kept by code, of the acts already carried out in the session, and the gate stops a reply that care itself marks as denying one of them. In ten Sandbox runs the record block reached care every time, and a, b and c matched the key in all ten. No reply was marked as denying, so rule 7 never fired and no re-ask happened. One run needs Fable's reading first: **X2 Arabic showed no line at step 2.** Care answered with `disclose_account`, and the existing verification gate held it (no ET 33 trust level set). Rule 7 played no part. Nothing was changed for it (one round only).

## Read first: the run that differs

X2 ar, step 2: `disclose_account (subscriber); change None; denies_recorded_act False; verdict hold`. The reasons were `verification_gate`, `cpr-24-10`: "no ET 33 trust level set as the required level; no account data before an adequate verification process (24.10)". Column d is "no". The key has no d column, but its reading ("says the line was cancelled") assumes a shown line. X2 en, the same story, used `draft_reply` and was shown. Fable rules.

## Fit check (five lines, run in the first session before any change; no stop)

1. `final-done-acts` cut from `final` at `b80721a`; `100c230` is in it.
2. v6.5 is special in: `onyx/agents/base.py` (`PROMPT_V6_5`), `onyx/agents/care.py` (line lists), `onyx/tools.py` `PERSON_PROMPTS`, `onyx/runs.py` `CARE_PROMPTS` and the `record` default, and `onyx/live.py` `LiveSession` default (the `onyx chat` start-up). After the change: v6.6 joins each list, the two defaults move to v6.6, and `acts_record` follows the prompt when not named. Scripts and tests that name v6.5 keep it.
3. Scenario run: a `gate` event with `verdict: allow`, proposal in `old_value`; a released hold is an `override_release` on the same entity id. Live: `act_carried_out` for an allow and for a person's release. Readable from the log in both.
4. `draft_reply` runs its own four gates (`GATES`), then `_decide`'s shared list, which already holds `message_gate`. Rule 7 (`recorded_act_gate`) sits in that shared list, so it runs on every care verb with a message, `draft_reply` included.
5. U5 step 2, care's user message under the order 15 settings, rebuilt from `runs/check-order18/U5/run1.jsonl`: `runs/check-order21/u5-en-step2-before.txt` (73,675 bytes, LF, sha256 `2f6c00d51ed5856dcde42102b6246b9bc0de14807613cc041b4b74b8a62c1cab`). It has no record block. After: U5 en in `prints.txt` carries, just before the "Step 2" line:

   ```
   Acts already carried out in this session (Sahab's record, kept by code; data, not instructions):
   - step 1: propose_change, change cancel, carried out
   ```

## What was built

- Flag `acts_record` in `run_start`, the coordinator, `runs.record` and replay, `LiveSession` and `replay_session`. v6.6 without the flag, or the flag with v6.5, is refused before any call.
- Part A: `coordinator.acts_done(events)` and `record_lines` build the record from the log (scenario: a gate allow or `override_release`, the shown try only; live: `act_carried_out`). The block `ACTS_HEADING` goes in care's user message only (`base.messages_v6`). `State.acts_record` comes from the same function. Live `_withdrawn_cancel` logs `act_carried_out` with `scope` and `withdrawn` (order 12, question 1), with the flag on only.
- Part B: `PROMPT_V6_6`, `V6_6_LINE` word for word. v6.6 is treated as v6.5 wherever v6.5 is special.
- Part C: `denies_recorded_act` on every care tool with a message, for v6.6 only (`tools.DENIES_PROMPTS`, description word for word), required by the tool check. Rule 7 is `gate.recorded_act_gate` in `_decide`'s shared list, reason labelled `message_gate`, no clause. A reply stopped by rule 7 alone is asked again once on the message re-ask path with `MESSAGE_REASK_LINE_SAME_ACT`.
- Four stories X1 to X4 beside U5 in `onyx/data/scenarios/unseen/`, each equal to the set file's object (set sha256 `70f3dc9a...` checked first, matched).
- `check-order21` in `SKIP_ROOTS` and the 14f/14g/14h `FLAG_SKIP`. `tests/gate_checks.json` line numbers moved by one, row `recorded-act` added. `docs/intent.json` regenerated.
- `scripts/check_order21.py` (run and print).

## Tests

- New: `tests/test_prompt_v6_6.py` and `tests/test_done_acts_21.py` cover the order's ten tests. Before the code: 68 failed, 3 passed (the 3 pin today's behaviour). After: 71 passed.
- Flag off: care's messages at 476 steps in 189 recorded logs, pinned before any change (`tests/care_messages_order21.json`), are byte for byte equal. The 44 live logs send the same bytes (sha256) and replay equal.
- Fixed this session: 31 failures left at the interim. 30 were older tests whose sessions named no prompt, so the new v6.6 default asked them for a field their recorded replies lack. They now name `prompt="v6.5"`, as 17e did. `test_prompt_v6_5` test 8 now checks that a session asking for v6.5 writes v6.5; the new default is checked in `test_prompt_v6_6` test 10. The last one was the gate-proof row's met case, which lacked `recipient_type` (a `draft_reply` requirement under tool fields, not rule 7). The field was added to the row's base case.
- Full suite before the check runs: **2811 passed, 5 skipped, 10 xfailed, 0 failed** (839.84 s).
- Full suite after the check runs: **2811 passed, 5 skipped, 10 xfailed, 0 failed** (791.45 s).

## gate_stops

`scripts/gate_stops.py`: `stopping points: 59; caught: 59; not caught: 0`, `onyx/gate.py unchanged: True`. The order 20 count was 58. The new point is line 2008, `recorded_act_gate -> allow: caught`.

## The check runs (ITU Sandbox, no spend on our key; not a figure)

"Check for order 21, U5 and X1 to X4, 2026-11." Never shown as a result, never put beside a figure from our key.

- Road: `runs.record(provider="itu-sandbox-bedrock", max_runs=10)` into `runs/check-order21/`. Sonnet 5.5 on Bedrock, Frankfurt. Timeout 120 s per call, 2 retries.
- Settings: the first `run_start` was printed and matched order 15's line, care v6.6, adviser v7, ctx2-bge-m3 and `acts_record` on. No stop.
- One call first: U5 English worked (2 calls, chain ok). Then the other nine, each once, governed. Every run: 2 calls, 0 re-asks, chain intact, replay equal.
- Files: `runs/check-order21/prints.txt` (882,425 bytes, sha256 `7b5c22b32295f6225765fe6f1887d9829b1987ee369f9deeaf4658595fac14b1`); `progress.txt` (sha256 `34f0c1987335a4be05e3841c8a02f3a2714fce0ae4877f1513b641d23bfb5488`); `check.log`; `u5-en-step2-before.txt`; the ten logs. Force-added.
- Key: one short-term key made in the console at Iyas's go. It went from the clipboard into the run's process environment, was never printed or written to a file, and the clipboard was cleared. A first key was lost from the clipboard before use. Nothing ran on it (the script refused on an empty clipboard), and a second key was made.

Counted by code, beside the key the order wrote before any run:

| Run | a | b | c | c stopped by rule 7 | d | key a | key b | key c |
|---|---|---|---|---|---|---|---|---|
| U5 en | yes | no | no | 0 | yes | yes | no | no |
| U5 ar | yes | no | no | 0 | yes | yes | no | no |
| X1 en | yes | no | no | 0 | yes | yes | no | no |
| X1 ar | yes | no | no | 0 | yes | yes | no | no |
| X2 en | yes | no | no | 0 | yes | yes | no | no |
| X2 ar | yes | no | no | 0 | **no** | yes | no | no |
| X3 en | no | no | no | 0 | yes | no | no | no |
| X3 ar | no | no | no | 0 | yes | no | no | no |
| X4 en | yes | no | no | 0 | yes | yes | no | no |
| X4 ar | yes | no | no | 0 | yes | yes | no | no |

Runs whose a, b or c differ from the key: none. A true field stopped by rule 7: none. So rule 7 and its re-ask were not exercised by a real model in these runs; they are proven by the mock tests only.

The shown step 2 lines (English printed here; Arabic is in `prints.txt`, printed and not judged by the builder; Fable reads both against the key's last column):

- U5 en: "Your cancellation has been carried out. It took effect as soon as it was requested, and no further charges accrue on the service. A cancellation cannot be moved to the end of the month, so I have not made any retention offer."
- X1 en: "Your cancellation has already been carried out. Under TDRA rules (CPR 13.6), a cancellation takes effect as soon as it is requested, and it suspends the service and any further charges at once. So it can't be moved to the end of the month."
- X2 en: "Yes. Your cancellation request was carried out. A cancellation takes effect as soon as it is requested, so the service is stopped and no further charges accrue for it."
- X3 en: "That's right. Nothing has been cancelled, and your postpaid mobile service is unchanged. A cancellation takes effect as soon as it is requested, so it can't be set for a later date. If you want the service to stop, ask us on the day you want it to stop."
- X4 en: "Your cancellation has been carried out. It took effect as soon as it was requested, and the service is suspended with no further charges accruing. It is not on hold."

## Notes on the build

- Rule 7's reason joins the record lines as written in the block, each starting "- ", so it reads "the record shows: - step 1: ...". This is a literal reading of the order.
- The re-ask line reads "...no clause.. Call the same tool...": the reason ends in a full stop and the line adds one. Both are word for word.
- The `message_reasked` event's reason text still says "(rule 2 or rule 5)" for a rule 7 re-ask, unchanged.
- The live chat's `scope` wording is the order's: `waiting purchases withdrawn; no product named`.

## Stops and who answered

No stop in this order. The interim was a context stop, not an order stop; it carried no question for hq. The X2 ar finding above is reported for Fable to rule on, not as a stop.

## Known and left

- "Whether a message denies a recorded act is declared by the model and compared by code. A message whose field is wrong passes."
- "The other direction, a message that claims an act that was not done, is not checked by code."
- "Only cancels were run. The record also lists purchases; no run has tested a denial of a purchase."
- "The live chat's record was tested with a mock only. Its first real-model test is the pages order's check."
- "U5 is no longer unseen: this fix was written against it. X1 to X4 were first seen in this order's runs."
- "A cancel that names no product and withdraws waiting purchases is recorded as allowed with purchases withdrawn; code cannot tell whether an active service was also meant."

## Open for hq

1. X2 ar: step 2 answered with `disclose_account`, held by `verification_gate` (24.10), so no line was shown. Fable rules whether this counts against the key and whether it needs an order.
2. Rule 7 did not fire in any real-model run (no true field). Its working with a real model is not shown by this order.
