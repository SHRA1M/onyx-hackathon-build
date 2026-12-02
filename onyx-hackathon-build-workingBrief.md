# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, wrap of order 48, branch `final-closed-cases-number`, worktree `D:\Projects\engineering\onyx-pages`, from `final` `a5bbcc0`). Handover for the next session.

## Objective

Order 48 is built: on the staff page the closed cases show as "Closed cases: N"; one case shows its line, two or more fold until a click. PR #69 into `final` waits for Iyas's look. Nothing more changes until he has looked.

## Open questions

1. Iyas's look at order 48 (the cases, the number, the click). Start line: the last lines of `docs/report-back/2026-12-02-final-order-48-closed-cases-number.md`.
2. Order 48's departure: `page.css` gives the closed cases their own row in the wide staff grid (order 46 left them out, which squeezed the chat and the case details at 1366x768). Iyas's call on its size (at most a quarter of the window, scrolling inside).
3. Fold rule: one closed case shown, two or more folded (Fable's reading). If Iyas wants it always folded, one line in `renderClosed`.
4. Still open from before: Iyas's look at `/adviser` at the demo run; order 40b (hq writes it); the presenter's scroll to the close form at the first drill; order 45's and 47's report-backs to hq; hq confirms `desk_chats_count_one`; PRs #65 and #66 wait for Iyas.

## Next moves

1. Hand order 48's report-back to hq: `D:\Projects\engineering\onyx-pages\docs\report-back\2026-12-02-final-order-48-closed-cases-number.md`.
2. Iyas looks, then merges PR #69 or asks for a change (its own small order). This wrap is committed on the PR branch, so it reaches `final` with the merge.
3. Next session (fresh, Opus): the order hq gives, cut from `final`.

## Notes

- Worktrees: use the main folder's Python by full path (`.venv\Scripts\python.exe`) with `PYTHONPATH` set to the worktree. Copy in from the main folder the gitignored `kb/index-bilingual`, `kb/sources`, `kb/chunks-full`, `runs/local/teammate-try-2026-11-28` and `.env`; without them tests skip or fail and the staff sign-in is refused. `onyx-pages` has all of them now.
- Suite in a worktree with playwright on the path: `docs/report-back/order48/chunk48.sh <worktree> <out> <first> <last>`, two halves (1-57, 58-114) in parallel, about 50 minutes. Expected: 0 failed, 5 skipped, 10 xfailed.
- Browser tests and walks: `uv run --no-project --python <main .venv python> --with playwright==1.57.0`.
- Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20` (Iyas, 2026-11-30 ruling). The live server needs `--with sentence-transformers==6.2.0`.
- Sign in as H-01 for S2: S2's account names H-01 alone on shift.
- Before any paid part, print free memory; this PC sits near 2,400 to 4,900 MB free.
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. Suite logs are gitignored: `git add -f`.
- A worktree branch cut from `origin/final` tracks it: push with an explicit refspec.
- CI `reproduce` is red from the GitHub billing block, not the code.
