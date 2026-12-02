# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, order 47, on `final-adviser-desk-chats`). Handover for the next session.

## Objective

Order 47: `final` (with order 46, PR #67) is merged into the adviser desk branches, so PR #63 (order 40) and PR #64 (order 40c) merge into `final` with no conflict.

## Open questions

1. Iyas merges #63, sets #64's base to `final`, merges #64, after order 47's report. His look at `/adviser` happens at the demo run.
2. At 1366x768 the staff chat box shows about two messages and the adviser desk thread about one answer (both scroll). Iyas's call whether that is enough.
3. Order 40b (a paid ask through the desk's route, read by Fable): hq writes it. Until then no figure is said about the desk.
4. At the first drill: how long the presenter needs to scroll the right-hand box to the close form (order 46 read ruling, point 2.2).
5. Order 45's report-back goes to hq; hq writes the room line and the judges' page paragraph.
6. Order 40c: hq confirms the sixth key `desk_chats_count_one`. Fable's read of 39b's bar line 3: hq's.

## Next moves

1. Order 47's report-back to hq; Iyas runs the three merge lines at its end.
2. Next session (fresh, Opus): the order hq gives.
3. Hand order 45's report-back to hq: `docs/report-back/2026-12-01-final-order-45-itu-reference-run.md`.

## Notes

- Worktrees: use the main folder's Python by full path (`.venv\Scripts\python.exe`) with `PYTHONPATH` set to the worktree. `test_live_failures_20.py` fails twice in any worktree (bge-m3 index only in the main folder).
- Suite: one pytest process per file, two halves in parallel, about 50 minutes (`docs/report-back/order46/chunk46.sh` in the worktree).
- Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20` (Iyas, 2026-11-30 ruling).
- Sign in as H-01 for S2: S2's account names H-01 alone on shift.
- Before any paid part, print free memory; this PC sits near 2,400 to 4,900 MB free.
- The live server needs `uv run --with sentence-transformers==6.2.0`.
- The full suite runs one file per process: `docs/report-back/order37-suite/chunk.sh <log> <first> <last>`, four chunks of about 28 files (111 files now).
- On a branch with order 40c, the suite runs through `docs/report-back/order40c-suite/chunk.sh` (playwright on the path); the plain one skips `test_adviser_desk_chats_40c.py`.
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. Suite logs are gitignored: `git add -f`.
- Suite in a worktree: `docs/report-back/order46/chunk46.sh <worktree> <out> <first> <last>`, two halves in parallel, about 50 minutes; `test_live_failures_20.py` fails 2 in any worktree (the bge-m3 index lives only in the main folder).
- A worktree branch cut from `origin/final` tracks it: push with an explicit refspec.
- CI `reproduce` is red from the GitHub billing block, not the code.
