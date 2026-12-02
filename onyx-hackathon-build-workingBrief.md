# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, wrap, worktree `onyx-close-case`, branch `final-close-case`). Handover for the next session.

## Objective

Order 46 (a person closes the case) is built and accepted by Fable (`final-order-46-read-ruling-2026-12-02-fable.md` in hq). PR #67 into `final` waits for Iyas's one look. The order's limit: merged by the end of 2026-12-04 Amman.

## Open questions

1. PR #67: Iyas looks at `docs/report-back/order46-shots/` (or the page at a drill), then merges, or asks hq for a change.
2. At the first drill: how long the presenter needs to scroll the right-hand box to the close form (Fable's read, point 2.2). A separate small order only if it costs more than a few seconds.

## Next moves

1. Iyas: `gh pr merge 67 --merge` after his look.
2. Next session (fresh, Opus): the 40c branch takes `final` in and fixes the overlap in `onyx/server.py` and `onyx/pages/staff.js` (its own small task), then Iyas's look at `/adviser`.

## Notes

- Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20` (Iyas, 2026-11-30 ruling).
- Sign in as H-01 for S2: S2's account names H-01 alone on shift.
- Before any paid part, print free memory; this PC sits near 4,900 MB with everything closed.
- The live server needs `uv run --with sentence-transformers==6.2.0`.
- Suite in a worktree: `docs/report-back/order46/chunk46.sh <worktree> <out> <first> <last>`, two halves in parallel, about 50 minutes; `test_live_failures_20.py` fails 2 in any worktree (the bge-m3 index lives only in the main folder).
- A worktree branch cut from `origin/final` tracks it: push with an explicit refspec.
- CI `reproduce` is red from the GitHub billing block, not the code.
