# Final order 17, section 9 of the read ruling: stopped at step 3 (interim)

Date: 2026-11-22. Branch `final-judge-set`. Ruling: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-17-read-ruling-2026-11-22-fable.md`, section 9.

## Done
- Step 1: `scripts/typed_chats_order17.py` line 449 now reads `name = start.get("retriever")`. The `retrieval` fallback is gone.
- Step 2: `tests/test_task_50.py` not touched.

## Stopped at step 3: what differs
- The ruling says to compare with "the committed `runs/check-order17/prints.txt`". That file is not committed. `.gitignore` line 31 (`*.txt`) ignores it; `git ls-files` and `git log` show no copy in any commit. There is nothing committed to compare against.
- Error made in this window: `--prints` writes straight to `runs/check-order17/prints.txt`. It was run before the old file was copied, so the old file on disk was overwritten by the new prints. The old-versus-new byte check can no longer be made. No model call was made.
- The new prints are on disk at `runs/check-order17/prints.txt` (same as the scratch copy taken right after the run).

## Not run
- Step 4, full suite: not run after the one-line change. (Before it, with the four skip lines: 1 failed, 2445 passed, the Task 50 failure this change answers.)
- Step 5: nothing committed or pushed. Uncommitted: `scripts/gate_lists.py`, `tests/test_final_order_14f.py`, `14g.py`, `14h.py`, `scripts/typed_chats_order17.py`.

## Open question for hq
1. What does step 3 compare against now? Options seen: the prints quoted in order 17's own report-back (`docs/report-back/` order 17 final), or accept the new prints on the ground that the runner wrote `retriever` into all 18 logs, so the dropped fallback read nothing.
