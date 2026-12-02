# Working brief: onyx-hackathon-build

Updated 2026-12-01 (Opus, wrap, on `final-step-player` in the worktree `D:\Projects\engineering\onyx-player`). Handover for the next session. The main folder's session on `final-adviser-desk-chats` keeps its own brief for orders 40 and 40c; the two meet when both merge into `final`.

## Objective

Order 43 v2 (the V7 step player, PR #65) is built and waits for Iyas's look. PRs #63 and #64 (orders 40 and 40c) wait too. Then the freeze tag.

## Open questions

1. PR #65: Iyas opens `D:\Projects\engineering\onyx-player\docs\player\index.html` from disk and looks, then merges, or asks hq for a second round (a new order naming one change).
2. For hq: the Arabic run shows the English scenario title (the Arabic title is not in the log). Keep, or show `title_ar`?
3. For hq: the player ruling (section 7 item 5) and the brief in hq still say "the 2026-11-30 run"; the run was 2026-11-29.

## Next moves

1. Iyas: look at the page, then `gh pr merge 65 --merge`, and hand `docs/report-back/2026-12-01-final-order-43-v7-player.md` to hq.
2. When #65 is merged: `git worktree remove D:\Projects\engineering\onyx-player` from the main folder.
3. Next session (fresh, Opus): the order hq gives (40b or the freeze tag, `freeze-tag-order-2026-11-30.md` in hq).

## Notes

- Rebuild the page: `uv run python scripts/build_player_43.py --date YYYY-MM-DD` (the date is the only input that is not a file).
- Walk: `uv run --with playwright==1.57.0 python docs/report-back/order43-shots/walk_player_43.py` (installed Chrome; rewrites the shots).
- Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20` (Iyas, 2026-11-30 ruling).
- Before any paid part, print free memory; this PC sits near 4,900 MB with everything closed.
- CI `reproduce` is red from the GitHub billing block, not the code.
