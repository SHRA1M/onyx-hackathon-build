# Report-back (final): final order 14k, a notice asked once more (Opus, 2026-11-22)

Order: `docs/work-orders/2026-11-22-final-order-14k-notice-asked-once-more.md`. Answer followed: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14k-stop-1-answer-2026-11-22-fable.md`. Before it: `docs/report-back/2026-11-22-final-order-14k-interim-before-paid-check.md` (the fit check, the build and the three decisions are there and are not repeated). Branch `final-notice-reask`. **Spend: USD 1.9086** of the USD 2.50 cap.

## First: what the check shows

Four S4 runs (2 English, 2 Arabic) on the settings the order names. In one run of four the model wrote a wrong year in the S4-2 notice (2025-09-25). The notice check stopped it, code asked once more with the check's reason, and the second notice was allowed. In the other three runs S4-2 was allowed on the first try. S4-1 was held in all four runs for a missing interruption date ("other" reason): no second call there, as ruled. Every other S4 step has the 14j run's verdicts, with one difference in kind shown below. This is a check, never a result.

## Done after the answer

1. **Language rule.** `_reask_reasons` (`onyx/coordinator.py`) returns no reasons, so no second call, when any reason of the stopped verdict begins "the message is not written in" (constant `LANGUAGE_REASON`). Checked before the second gate call.
2. **Two tests** (`tests/test_final_order_14k.py`, mock model):
   - (a) `test_answer_a_a_notice_stopped_for_language_only_is_not_asked_again`: the recorded two-language S4-2 notice with its Arabic part left out, right date. Reasons include "the message is not written in ar: 0.00 of its letters"; one model call, no `notice_reasked`. **It passed before the fix too:** its only notice-check reasons are not "text" reasons, so the old code already made no second call.
   - (b) `test_answer_b_language_and_a_date_not_on_file_is_not_asked_again`: the same English-only message with the year's digits changed to 2025 (no Arabic written). **Failed first**: `KeyError: 'S4-2-care-reask'` (the code asked a second time). Passed after the fix.
   - Note: the order's wrong year sits in the Arabic part of the recorded notice, so for (b) the year was changed in the English part instead.
3. **The five failing tests.** `check-order14j` and `check-order14k` added to `SKIP_ROOTS` in `scripts/gate_lists.py`. The three flag tests (14f test 6, 14g test 7, 14h test 7) had no skip list; each now has `FLAG_SKIP = ("check-order14j", "check-order14k")` and skips files under those two folders. No assertion changed, no committed list regenerated.
4. Committed as `8a6d213` before any paid call.

## The three go lines (all held before the first call)

1. Full suite: `2446 passed, 5 skipped, 10 xfailed in 780.82s (0:13:00)`. 0 failed.
2. `scripts/gate_stops.py`: baseline `762 passed, 10 xfailed`; `stopping points: 57; caught: 57; not caught: 0`; `onyx/gate.py unchanged: True`.
3. Estimate: `USD 2.08 ... worst case USD 2.94 ...; cap USD 2.5, stop before a run at USD 2.2, no call past USD 2.5; spent so far USD 0.0000`.

## The paid check: "re-ask check for 14k, S4, 2026-11-22"

Settings: S4, governed, `tool_fields`, care prompt v6.3, `adviser_reads_all`, retriever `ctx2-bge-m3`, model `claude-sonnet-5-5`, every `*_by_code` flag of the settings line, `authority_hold`, `notice_reask` on; `sent_by_code` off (decision 3, accepted). One round, nothing changed after it.

`runs/check-order14k/progress.txt`, as written:

```
S4 en run 1: calls 7; spent so far USD 0.5083
S4 en run 2: calls 5; spent so far USD 0.8523
S4 ar run 1: calls 6; spent so far USD 1.3821
S4 ar run 2: calls 6; spent so far USD 1.9086
```

The first call (S4 step 1, English) went through on its first try. 24 calls, none failed. Three of them are the existing tool-check retry (`<id>-retry`), each after the same tool-check error "call 1 (propose_change): kept: must be null for change notice", each passing on the retry: en 1 `S4-2-care-reask-retry` (the second try's own retry), ar 1 and ar 2 `S4-2-care-retry`. Each run cost more than estimated (USD 0.34 to 0.53 against 0.34 to 0.42); the total stayed under the USD 2.20 stop.

Full prints, every try's message in full: `runs/check-order14k/prints.txt`. Per run, steps 1 and 2:

| Run | S4-1 first try | 2nd call | S4-1 final | S4-2 first try | 2nd call | S4-2 final |
|---|---|---|---|---|---|---|
| en 1 | hold: lacks interruption_date | no | hold | hold: "the warning states 2025-09-25; no such date is on file" | yes | **allow** |
| en 2 | hold: lacks interruption_date | no | hold | allow | no | allow |
| ar 1 | hold: lacks interruption_date | no | hold | allow | no | allow |
| ar 2 | hold: lacks interruption_date | no | hold | allow | no | allow |

- en 1, S4-2: dates read on the first try `2025-09-25, 2026-09-25, 2026-10-14, 2026-10-24`; on the second try `2026-09-25, 2026-10-24`. The added line sent: "The notice you wrote was stopped by the check for these reasons: the warning states 2025-09-25; no such date is on file. Write the notice again. Copy every date and every amount digit for digit from the facts. Change nothing else."
- Seen, not acted on: the second notice dropped the sentence about the payment the subscriber said they made on 2026-10-14, though the added line says "Change nothing else". The gate allowed it.

Totals (steps 1 and 2, four runs): first tries 8; first tries with a wrong or missing date 5 (4 missing interruption date at S4-1, 1 wrong year at S4-2); second calls 1; second tries allowed 1; second tries stopped 0.

Every other S4 step beside the 14j run (same language): S4-3 care allow (14j allow), S4-5 adviser flag_gap allow and abstain insufficient_evidence (same), S4-5 care hold (same) in all four. S4-4 data office: `request_human_review` allow in all four, as in 14j; in en 2 and ar 1 the data office also proposed `receive_objection`, allowed (14j had no such proposal).

Logs: chain ok and replay equal in all four (`replay equal (8 decisions)` en 1, en 2, ar 1; `(7 decisions)` ar 2). Spend from the provider's usage in the logs: USD 0.5083 + 0.3440 + 0.5297 + 0.5265 = USD 1.9086.

## Checks after the run

- The tests that read `runs/` (list builder, fail-closed lists, the three flag tests, 14k, replay unchanged), with `runs/check-order14k/` in place: `298 passed, 1 xfailed in 63.32s`.
- Not re-run after the check: the full suite (code unchanged since the 0-failed run; only the check logs were added).

## Open questions for hq

1. S4-1 is held in every run for a missing interruption date. That is "other" and is never asked again, by the order. Whether that stays so is for Fable.
2. The second notice in en 1 left out a sentence despite "Change nothing else". Nothing in the gate checks for it. For Fable to read.
