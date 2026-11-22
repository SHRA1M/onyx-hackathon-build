# Report-back (interim): final order 14k, a notice asked once more (Opus, 2026-11-22)

Order: `docs/work-orders/2026-11-22-final-order-14k-notice-asked-once-more.md`. Branch `final-notice-reask`, cut from `final` at `70b9625`. **Interim:** built and tested; stopped before the paid check, as Iyas asked, waiting for the go. Spend so far USD 0.

## First: what is built

When the notice check stops care's notice only because its text and the record disagree, code now asks care once more. The second call is the same step, the same facts and the same v6.3 prompt, plus the order's one line holding the check's reasons word for word. The second notice meets the whole gate. Its verdict is the step's. There is never a third call. `onyx/gate.py` is not changed.

## Fit check (five lines)

1. `git log --oneline -3` on the new branch: `70b9625 Merge pull request #23`, `234337b`, `5541bd5`. 70b9625 is in it.
2. Where care's proposals go to the gate: `Coordinator.step` (`onyx/coordinator.py`) calls `agent.run`, then sends each proposal to `_gate`. A second call for the same step can be made there. How a call is numbered: by request id, `<inject>-<agent>` (e.g. `S4-2-care`); the tool-check retry is `<id>-retry`. Replay (`RecordedModel`) finds a reply only by its `model_request_id`. The second try is numbered `S4-2-care-reask` (its own tool-check retry `S4-2-care-reask-retry`). No old log has such an id, so old logs replay as before.
3. The notice check's reasons: gate `notice_gate`, kind `check` (printed `notice_gate/check`), clause `cpr-22-2`. Every reason text it can write (`onyx/gate.py`, `notice_gate`):
   - "the warning states {w}; no such date is on file" ({w}: a digit date as written, digits and `-` `/` `.` only): **text against the record** (a stated date not on file).
   - "the warning's text does not state {key} {date} (22.2)" ({key}: a file key; {date}: the date on file): **text against the record** (a date on file not stated).
   - "the warning states AED {figure}; the amount on file is {amounts or none}" ({figure}: digits as written): **text against the record** (a stated amount not on file).
   - "the warning states {w}; write the date in digits" ({w}: a date in words, or a month name): **other**.
   - "the warning's text states no due date and no interruption date code can read (22.2)": **other**.
   - There is no reason for "an amount on file not stated": the check has no such rule.
4. Replay with the flag off: before the change, 54 recorded S4 logs (the two 14j logs among them): 53 equal, 0 differ, 1 cannot replay (`runs/_failed/S4/run1.jsonl`, a failed run: "S4-1-care: not in the recorded run"). After the change: see "Checks" below.
5. The live session (`onyx/live.py`) calls the same `Coordinator.step` for every typed message. One flag covers scenario runs and typed chats.

**On the stop line "a reason holds words the model wrote":** the "other" reason "the warning states {w}; write the date in digits" can hold a date the model wrote in words. It is never sent: it is "other", so it never triggers a second call. The three "text" reasons hold only code's words, file keys, and digits read from the message. Code checks this: a reason is treated as "text" only when it matches one of three exact patterns whose value slots take digits and file keys only (`TEXT_REASONS`). Any other reason, whoever wrote its words, matches none and stops the second call.

## How "every stopping reason" is decided

The gate merges every gate's reasons into one list, and many are not stopping reasons ("written in ar, en", "age flag: adult"). So code asks the same gate once more on the same state with `notice_by_code` off. If that allows the proposal, only the notice check stopped it. Then every `notice_gate` reason must be a "text" reason. That extra gate call is not logged and changes nothing.

## Built

- `onyx/coordinator.py`: flag `notice_reask`, recorded in `run_start`; `REASK_LINE` (the order's line, word for word), `reask_line`, `TEXT_REASONS`, `is_text_reason`; `step` now calls `_ask` (one model call up to the verdicts) and, when `_reask_reasons` finds the case, logs `notice_reasked` (the added line, both request ids, the stopping reasons) and asks again. `StepResult.first_try` keeps the first try. `outgoing` (14i) reads the step from a `-reask` id.
- `onyx/agents/base.py`: `Agent.run(..., added=None)`: the line goes as one last user message after the step's own messages, which are unchanged.
- `onyx/runs.py`: `record(notice_reask=True)`; replay reads the flag from the log's `run_start` (absent: off).
- `onyx/live.py`: `notice_reask=True` for new sessions; replay reads it from the log. The first try is never shown and opens no case. The second try's case carries `second_try: true` and its own request id.
- `onyx/eval.py`: `scored_view` (scores read the second try as the step's) and `reask_counts`; `run_metrics` gives `notices_reasked` and `reask_passed`; `results.md` prints them apart, only when there are any.
- `scripts/reask_check_order14k.py`: the paid check, `--estimate`, `--run`, `--prints`. Not run.

## Decisions taken (not ruled in the order)

1. If care's reply had other acts beside the notice, the second reply replaces the whole first reply for that step. A second answer to the same step is a full answer; keeping parts of both could do an act twice. In S4 care proposes one act a step.
2. If the second reply fails the tool check twice, or the model is down, the step is handed to a person as for any first reply. The hand-over case in a live chat is also marked `second_try`.
3. `sent_by_code` stays off in the paid check. hq's settings line (`pre-run-amendments-2026-11-22-fable.md`, line 9) names each flag, and not that one; 14i made it the live session's only.

## Tests

The new tests failed first (all 10: `TypeError: Coordinator.__init__() got an unexpected keyword argument 'notice_reask'`), then passed: `10 passed in 6.20s`. Order's tests 1 to 9, plus test 6 split in two (flag off; flag on recorded). Test 8 also checks the scoring counts.

- Model replies are the 14j logs' own. The "right" reply is the 14j S4-2 reply with the year's digits changed (2025 to 2026). No Arabic written.
- Test 9 (live) uses D1, not S4: S4's demo record lists no services, so the S4 notice fails the tool check in a chat. On D1's one service the notice is stopped by the notice check alone ("the warning states AED 180; the amount on file is none"), a text reason.

Full suite: see "Checks".

## Pre-existing failures found (not from this order)

Five tests fail on clean `final` at `70b9625` (run in a separate worktree, no change of this order: `5 failed in 1.08s`). All five trip on 14j's check logs, `runs/check-order14j/`, committed after 14j's suite ran:

1. `tests/test_check_run.py::test_list_builder_skips_the_check_runs_and_matches_the_committed_lists` and 2. `tests/test_gate_fail_closed.py::test_gate_lists_match_the_logs`: `scripts/gate_lists.py` reads every log under `runs/` except the folders in `SKIP_ROOTS`; `check-order14j` is not in it, and its logs carry an argument key the committed lists lack ("automated").
3. `tests/test_final_order_14f.py::test_6_without_the_flag_recorded_logs_replay_equal`, 4. `tests/test_final_order_14g.py::test_7_no_recorded_log_carries_the_flag`, 5. `tests/test_final_order_14h.py::test_7_no_recorded_log_carries_the_flag`: they assert no recorded log carries their flag; the 14j logs carry `message_by_code`, `notice_by_code`, `data_by_code`.

This order's check folder `runs/check-order14k/` will trip all five the same way. Not changed here (not in the order). See question 1.

## Checks

1. New tests: failed first (10, `TypeError` on `notice_reask`), then `10 passed in 6.20s`.
2. Full suite, on the final code: `5 failed, 2439 passed, 5 skipped, 10 xfailed in 600.35s (0:10:00)`. The 5 failures are the pre-existing ones above, the same 5 on clean `final`.
3. Replay with the flag off, after the change: 54 S4 logs, 53 equal, 0 not equal, 1 cannot replay (the same `runs/_failed/S4/run1.jsonl`); the output is line for line the same as before the change. `tests/test_replay_unchanged.py` is in the full suite and passed.
4. `onyx/gate.py`: `git diff` empty. **`scripts/gate_stops.py` could not print its count:** its baseline (the unchanged gate against its four gate test files) fails on pre-existing failure 2: "baseline (unchanged copy): FAILED, stopping: 1 failed, 734 passed, 9 xfailed". Not run: the mutation count.
5. A dry run of the paid-check prints on four mock logs (the 14j replies, no call): written, chains ok, replays equal, second try shown at S4-2.
6. During the build one change of mine moved the hand-over path (a model-down or failed reply would have reached the adviser's abstention code). Found in review and fixed before the suite run above.

## Paid check: not run

Estimate (no call): USD 2.08 expected (per language: the 14j run, its adviser call priced as order 9's v7 run, plus a second try at S4-2; twice; plus 10 percent). Worst case USD 2.94 (second tries at S4-1 and S4-2 and a tool-check retry in every run). The worst case passes the USD 2.50 cap, but no call is made once the spend reaches USD 2.50, and no run starts past USD 2.20.

## Open questions for hq

1. The five pre-existing failures (14j's check logs): a fix before the paid check? Without it `gate_stops.py` cannot print its line (done-means 4), and `runs/check-order14k/` will trip the same five. One way: add the check folders to `scripts/gate_lists.py` `SKIP_ROOTS` (as 14b and 14c were) and to the three flag tests' skip lists. Not done here: not in the order.
2. Go for the paid check at the estimate above?
