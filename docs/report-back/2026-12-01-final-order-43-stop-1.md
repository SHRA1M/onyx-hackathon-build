# Order 43 v2 (V7 step player): stop 1, at the fit check (interim)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-43-v2-v7-player-2026-12-01.md`. Ruling: `player-shows-unseen-runs-ruling-2026-12-01-fable.md` (same folder). Opus, 2026-12-01.

**Where it stands:** step 1 (fit check) done and printed below. Nothing built. No file under `onyx/`, `runs/` or `kb/` touched. No model call, USD 0. The build stops on question 1 (a fixed line on the page says a date the log does not), because the order's word list allows only its two fixed lines word for word.

## Fit check

**1. Worktree.** `D:\Projects\engineering\onyx-player`, branch `final-step-player`. Base `final` = `e07999d` (Merge PR #62). Head = `e07999d`. Tracked changes: 0. Note: the local `final` was at `5e49ae8`, behind `origin/final` by the merges of #61 and #62; it was moved forward to `e07999d` (fast-forward only) before the worktree branch was set, so the page copies the current `onyx/pages/page.css`.

**2. The two logs.** Chain check: `onyx.audit.verify` (which runs `onyx.audit.first_break`). Both `True`.

| Log | Lines | sha256 |
|---|---|---|
| `runs/freeze-2026-11-30-v/unseen2/V7/run1.jsonl` | 19 | `5be79dc0f856ebd0aceb2c3e75a896f13a3551014c0384b64192068c22ba178c` |
| `runs/freeze-2026-11-30-v/unseen2/V7/ar/run1.jsonl` | 18 | `ef3f0eb69c802c6adae8d3c6963a37e25506b7b5a1c49d75cabb9a996d0c6808` |

English, line by action: 1 run_start, 2 release_event (subscriber_message), 3 tool_value_read, 4 propose (care), 5 grievance_expressed, 6 gate (block), 7 release_event (system_event), 8 propose (care, 0 proposals, tool_check errors), 9 tool_check_failed, 10 propose (care), 11 gate (block), 12 release_event (question to adviser), 13 propose (adviser, 2 flag_gap), 14 gate (allow), 15 gate (allow), 16 abstain, 17 release_event (regulator_request), 18 propose (care, reply to TDRA), 19 gate (hold). Steps: 17. Bookkeeping lines: 2 (lines 1 and 3).

Arabic, line by action: 1 run_start, 2 release_event, 3 propose, 4 grievance_expressed, 5 gate (block), 6 release_event, 7 propose, 8 gate (block), 9 release_event, 10 propose (adviser), 11 gate (allow), 12 gate (allow), 13 abstain, 14 release_event, 15 propose (0 proposals, tool_check errors), 16 tool_check_failed, 17 propose, 18 gate (hold). Steps: 17. Bookkeeping lines: 1 (line 1). In Arabic the broken reply is at step 4 (`disclose_account`), not step 2.

**3. Shapes (English log).**
- `gate` `new_value.reasons`, keys by `kind`: `check`: gate, kind, text, and clause when one is named. `quote`: gate, kind, clause, label, en, ar. `obligation`: gate, kind, clause, text, and deadline {from, rule, unit, value} on 26.13.2. `design_basis` (line 19): gate, kind, clause ("2.2.2"), source ("imda-mgf-agentic-v1-5"), text. The proposal judged sits in `old_value` (args, clause_ids, quote, rationale, target, verb); the verdict in the top-level `verdict` (block, hold, allow).
- `propose` `new_value.proposals[]`: args (message, recipient, recipient_type, language, deadline, ... for draft_reply; gap for flag_gap), clause_ids, quote, rationale, target, verb.
- `tool_check_failed` `new_value`: attempt (1), errors (2 strings); `reason`: "the reply failed the tool definition; nothing from it reaches the gate".
- `abstain` `new_value`: answer ("INSUFFICIENT_EVIDENCE"), gaps (["gap-4", "gap-1"]), gaps_source, searched (15 items: label, rule, says); `verdict`: insufficient_evidence.

**4. Date and key.**
- `run_start` ts: English `2026-11-29T16:02:25.276+00:00`, Arabic `2026-11-29T16:09:01.756+00:00` (19:02 and 19:09 in Amman, still 29 November). `check.log` prints times only, no date: `[16:03:24 UTC] unseen2/V7 en governed: ... chain ok; replay equal` and `[16:10:07 UTC] unseen2/V7 ar governed: ... chain ok; replay equal`. The logs were committed in `de72f34`, 2026-11-29 08:12 -0800 (16:12 UTC). Only the folder's name says 2026-11-30.
- Key: `run_start` says `"source": "live"`, `"model": "claude-sonnet-5-5"`. No file in the run folder says whose key. The only words found are the commit message of `de72f34`: "Final order 35b, part 5: V1 to V10 governed, 20 runs on our key".
- First run of the set: commit `3bf4a68`, 2026-11-23, "Final order 16, part 1: 20 governed first results (V1 to V10, en and ar)". Agrees with the second fixed line's first date.

**5. Tests that see a new file under `docs/` or the static list.** No test pins the `docs/` file list. These read every repo file or the static list, and will be run on the branch:
- `tests/test_pages_grounding_readme.py::test_no_other_entry_is_named_in_a_tracked_file` (every tracked and new file, .md .py .json .html .txt .csv)
- `tests/test_pipeline_security.py::test_no_provider_key_in_the_source_tree` (every tracked file)
- `tests/test_server_25a.py` (the server's `STATIC` routes), `tests/test_look_mic_25b2.py` (font routes in `STATIC`): the player adds no route.
- `tests/test_task_51.py` (`docs/index.html`, `docs/.nojekyll`), `tests/test_gaps.py::test_no_live_output_says_never_issued` (`docs/site/` only): not touched.

## Questions (for hq)

1. **The run's date.** The log and the commit say the V7 run was made on **2026-11-29**. The order's second fixed line says "This is the 2026-11-30 run." (the folder is named `freeze-2026-11-30-v`). The first fixed line takes its date from the log, so as written the page would say 29 in one line and 30 in the next. Change the second line to "This is the 2026-11-29 run."? Or another wording?
2. **"On our own key."** No run file says it; only the commit message of `de72f34` ("20 runs on our key"). Keep the words, with that commit as the source, or leave them out as the order allows?
3. **The broken reply's own line** (English line 8, Arabic line 15). The `propose` line logs 0 proposals; the reply that broke the form is only in the line's `model_response` (English: verb `propose_change`, 4 clauses, a message; Arabic: verb `disclose_account`). Draw it from `model_response` (caption "The AI proposes an act", its verb and clauses, its message in "What the AI wanted to say" with no stamp), or show the line with its caption and no act?
4. **"1 bookkeeping lines not shown"**: the listed words read wrong when n is 1, which happens before step 1 in both runs and before step 3 in English. Keep the listed words as they are, or add "1 bookkeeping line not shown"?

When these are answered, the build goes on from step 2 in the same worktree.
