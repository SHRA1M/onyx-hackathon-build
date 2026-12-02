# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, wrap, on `final-adviser-desk-chats`). Handover for the next session.

## Objective

Order 46 (a person closes a hand-over or complaint case) is built and at its report-back by 2026-12-04 12:00 Amman, or it is dropped with no PR. It builds in the worktree `D:\Projects\engineering\onyx-close-case` (branch `final-close-case`, from `final` `e07999d`). Step 1 is done; the plan is in that worktree's `docs/report-back/2026-12-02-final-order-46-close-the-case-interim.md`.

## Open questions

1. PRs #63 and #64 (the adviser desk) still wait for Iyas's look; #61 and #62 are merged into `final`.
2. Whichever of #64 and order 46 merges second takes `final` in and fixes the overlap in `onyx/server.py` and `onyx/pages/staff.js` (order 46, ruling 7).
3. Order 46: a refused close uses the label "The gate refused this:" as the order says; the close is not gated. hq's call whether it wants other words.
4. Order 45's report-back goes to hq; hq writes the room line and the judges' page paragraph.
5. Order 40c: hq confirms the sixth key `desk_chats_count_one`. Fable's read of 39b's bar line 3: hq's.

## Next moves

1. Fresh Opus session in `D:\Projects\engineering\onyx-close-case`: replay baseline first (not run), then order 46 steps 2 to 6 from the interim, the full report-back, PR against `final`, not merged.
2. Iyas: look at `/`, `/staff`, `/adviser` on the mock (line at the end of order 40c's report-back), then merge #63 and #64.
3. Hand order 45's report-back to hq: `docs/report-back/2026-12-01-final-order-45-itu-reference-run.md`.

## Notes

- Worktrees: use the main folder's Python by full path (`.venv\Scripts\python.exe`) with `PYTHONPATH` set to the worktree. `test_live_failures_20.py` fails twice in any worktree (bge-m3 index only in the main folder).
- Suite: one pytest process per file, two halves in parallel, about 50 minutes (`docs/report-back/order46/chunk46.sh` in the worktree).
- Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20` (Iyas, 2026-11-30 ruling).
- Before any paid part, print free memory; this PC sits near 2,400 to 4,900 MB free.
- CI `reproduce` is red from the GitHub billing block, not the code.
