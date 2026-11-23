# Final order 17, section 6 of the read ruling: stopped at step 2 (interim)

Date: 2026-11-22. Branch `final-judge-set`. Ruling: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-17-read-ruling-2026-11-22-fable.md`, section 6.

## Done
- Step 1: `check-order17` added to `SKIP_ROOTS` in `scripts/gate_lists.py` and to `FLAG_SKIP` in `tests/test_final_order_14f.py`, `14g.py`, `14h.py`. Four one-line changes, not committed.

## Stopped
- Step 3, full suite: `1 failed, 2445 passed, 5 skipped, 10 xfailed in 601.58s`.
- The failure is not a gate-list test. It is `tests/test_task_50.py::test_no_reader_in_the_code_depends_on_the_retrieval_field_of_run_start` (line 340). It flags `scripts/typed_chats_order17.py`, the line `name = start.get("retriever") or start.get("retrieval")`. The test allows a reader of `retrieval` only on a `results[`, `cell[` or `counts[` line.
- Section 6 item 2 says: no assertion changed, stop and report. Nothing was committed or pushed.

## Open question for hq
1. Fix the order 17 script (drop the `retrieval` fallback, or reshape the line), or allow it in the test? Either is a change the ruling did not give this window.
