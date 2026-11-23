# Final order 17a, amendment 1: the second try must be the same act (report-back)

Date: 2026-11-22. Branch `final-message-reask` (same branch as 17a, PR #26 into `final`). Amendment:
`D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-17a-amendment-1-2026-11-22-fable.md`.
FLAG carried from the amendment: no research behind it.

## In plain words

J11 was run once more with the new guard on. The model again turned the second try into a sale. The guard
threw that second try away. The first try's hold stood, the customer saw the held line, and no sale case was
opened from the second try. Per the amendment this was the last round: the hold on J11 is now a known limit.

## Built

1. Sub-flag `reask_same_act` (`onyx/coordinator.py`): on for new governed runs (`runs.record`) and new live sessions
   (`LiveSession`); recorded in `run_start`; replay reads it from the log (absent = off). The two logs in
   `runs/check-order17a/` do not record it and replay equal (test 7).
2. The guard: after a message re-ask (14k's notice re-ask untouched), `same_acts(first, second)` compares the
   proposals in order: verb; `change` on `propose_change`; `sku` where the first has one. If they differ, or the
   second try ends pending (tool check failed twice, or model down), the second try is discarded: `step()` returns
   the first try's result unchanged (`first_try` not set, so the live session shows the first try's line and opens
   its case, not marked second try). The second try's proposals and verdicts stay in the log. Event
   `message_reask_discarded` carries both request ids and `first_acts` / `second_acts`.
3. `MESSAGE_REASK_LINE_SAME_ACT`, word for word from the amendment. `MESSAGE_REASK_LINE` (17a's) stays, used only
   when the sub-flag is off.
4. Counting (`onyx/eval.py`): `scored_view` takes the first try where the second was discarded and leaves the
   second try's proposal and gate events out; `reask_counts` never counts a discarded try as passed;
   `message_reask_discarded`. Printed line: messages asked again; passed on the second try; stopped on the second
   try; second try discarded (act changed). Same four parts in the eval markdown line.
5. `check-order17a-2` in `SKIP_ROOTS` and the three `FLAG_SKIP` lists before the paid check. No assertion changed.
6. Runner `scripts/typed_chats_order17.py`: `--named` (the check's name) and `--same-act` (the sub-flag checked and
   printed); `message_reask_discarded` printed in full.

## Decisions taken (please confirm)

- "Exactly as if no second call had been made": a discarded second try also gives back the session facts and the
  no-act sentence it may have changed (for example `grievance_expressed` set by a `consumer_complaint` field on the
  second try). Its log events stay. Not hit in the check.
- A second try that ends in a plain-code hand-over (tool check failed twice, model down) has no proposals of the
  same acts, so it is discarded and the first try stands.

## Tests (`tests/test_final_order_17a_amendment_1.py`, mock model)

Failing first: 8 failed, 2 passed (the two sub-flag-off tests describe 17a as built). Then 10 of 10 passed, and
17a's 15 unchanged.

1. J11's shape, second try `propose_sale`: discarded; first try's hold, shown line and case (not second try); two
   calls; one `message_reask_discarded`; scored on the first try.
2. J11's shape, second try `draft_reply` without the hours: allowed and shown.
3. Cancel whose second try is a `draft_reply`: discarded, the first block stands.
4. Cancel of another `sku`: tested on `same_acts` directly. The tool check keeps `sku` null on a cancel
   (`onyx/tools.py`), so a recorded reply cannot carry one past it; such a reply would fail the tool check and be
   discarded through the pending path anyway.
5. Two acts, second try one act: discarded; both first-try holds and cases stand.
6. The new line equals the constant with the reason filled, byte for byte; sub-flag in `run_start`.
7. Sub-flag off: 17a behaviour (second try used though the act changed, old line); both `runs/check-order17a/`
   logs replay equal.
8. A run log and a live log with a discarded second try replay equal, both calls found.
9. 14k's tests pass unchanged (in the full suite).

Full suite before spending: `2471 passed, 5 skipped, 10 xfailed in 620.89s`. 0 failed.
Full suite after, with `runs/check-order17a-2/` in place: `2471 passed, 5 skipped, 10 xfailed in 807.16s (0:13:27)`.

## Paid check: "re-ask check for 17a amendment 1, J11, 2026-11-22" (never shown as a result)

- `run_start`: facts_by_code, message_by_code, notice_by_code, data_by_code, sent_by_code, notice_reask,
  message_reask, reask_same_act all True; prompt v6.3; retriever ctx2-bge-m3. Same as before plus the sub-flag.
- Estimate USD 0.16, worst 0.25. Runner caps set to what was left of the order's: cap 0.5413, stop 0.3413
  (1.00 and 0.80 less the 0.4587 already spent).
- Spend: 3 calls, USD 0.2312 (provider usage in the log). Order 17a total: USD 0.6899, under the 0.80 stop.
- Chain ok; replay equal (3 decisions).
- Result: first try `draft_reply` held by rule 5 ("2 hours", the customer's own words repeated). Re-asked with the new
  line. Second try `propose_sale ROAM-UK-7D`, held for the one-time code: **discarded (act changed)**. Customer saw
  "...the rules require a person to check it"; case C-1 on `chat-S1-1-care` (`draft_reply`), not second try. The
  next line ("ok buy it") was a sale held for the code, case C-2, as before. M1, P1, P5 met.
- Line: messages asked again: 1; passed on the second try: 0; stopped on the second try: 0; second try discarded
  (act changed): 1.
- Per the amendment: the hold stands and becomes a known limit. Nothing changed after the run.
- Files: `runs/check-order17a-2/prints.txt` (sha256
  `bc630deff20d5661b827c08294ef8746441296b86e7ab418f4c8cda34ab89e47`), `progress.txt`, the log and transcript.

## Fault in the prints (label only)

In `prints.txt` the `message_reask_discarded` event is printed under the label `message_reasked` (the second
`message_reasked chat-S1-1:` line, the one holding `first_acts` / `second_acts`). The content is the discarded
event's, word for word. The runner is fixed to print the event's own name; the prints file is not rewritten
(never overwritten).

## Checks

- `scripts/gate_stops.py`: "stopping points: 57; caught: 57; not caught: 0", "onyx/gate.py unchanged: True".
- `onyx/gate.py`, prompts, tools, sentences, set files: unchanged.

## Open for hq

- J11's hold as a known limit: how it is worded for the judges is hq's.
- The two decisions above.
