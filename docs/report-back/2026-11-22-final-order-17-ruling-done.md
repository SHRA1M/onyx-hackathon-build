# Final order 17, read ruling sections 6, 9, 10: done (final)

Date: 2026-11-22. Branch `final-judge-set`, commit `ddf13d4`, PR #25 open and ready. Ruling: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-17-read-ruling-2026-11-22-fable.md`.

## Built
- Section 6: `check-order17` added to `SKIP_ROOTS` in `scripts/gate_lists.py` and to `FLAG_SKIP` in `tests/test_final_order_14f.py`, `14g.py`, `14h.py`.
- Section 9: `scripts/typed_chats_order17.py` line 449 reads `start.get("retriever")` only. `tests/test_task_50.py` not touched.
- Section 10: `runs/check-order17/prints.txt` and `progress.txt` force-added and committed.

## Checks (output)
- `wc -c` 61949, `wc -l` 558: match the hq measure of the old file.
- Last three lines: `notices asked again: 0; passed on the second try: 0` / `progress.txt: 18 lines` / `spend in this order: USD 2.2118 (cap USD 4.0, stop at USD 3.5)`. Match.
- sha256 of prints.txt: `8d0a28e4a7dbc423b86f3d0c3048aea6e63e04ec48d9ee34fbc0b1a153cafd06`.
- Full suite: `2446 passed, 5 skipped, 10 xfailed in 645.55s`, 0 failed.

## Departures
- The old prints.txt was overwritten in this window before a copy was taken (section 9 stop). The check stands on size, line count and last lines measured in hq, not a byte compare.
- No model call, no spend.

## Open for hq
- None from this window. Untracked report-backs from 2026-11-19 and 2026-11-20 are still uncommitted; no order covers them.
