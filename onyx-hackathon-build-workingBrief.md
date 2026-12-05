# Working brief: onyx-hackathon-build

Updated 2026-12-05 (Opus, wrap of order 73; branch `final-wrap-order-73` from `final` `a93209f`).

## Objective

Order 73 is done and merged (PR #90, 1cfa271): the staff page's adviser box empties at once, waits disabled with the desk's "Waiting for the answer..." sign, sends once, and puts the question back on a failure. Order 72 is merged too (PR #91). `final` = `a93209f`. The next session takes the next order hq gives.

## Open questions (for hq)

1. The waiting sign sits inside the adviser form, just above its label (outside it, the wide grid drops it under "Send reply"). Right for Iyas?
2. The adviser does not remember earlier staff questions or answers in the same case (nor on the desk); it reads the customer chat only. Should it?
3. On a 401 from the adviser call, should the staff page sign out, as the desk does?

## Next moves

1. Hand order 73's report-back to hq: `docs/report-back/2026-12-05-final-order-73-staff-adviser-box.md`.
2. Iyas merges the wrap PR from `final-wrap-order-73` (status files only).
3. Deploy `final` a93209f when Iyas says: `bash deploy.sh <commit>` in `mizan-demo-host`.

## Notes

- Python: `uv run` in the worktree works; `PYTHONIOENCODING=utf-8` for walks.
- Playwright: `uv run --with playwright==1.57.0`. The order 73 walk (`docs/report-back/order73-shots/walk73.py`) runs the server in-process on the mock model and holds each `ask_adviser` route to read the waiting state.
- Staff replies log as session call `staff_reply`, not `reply`.
- `*.log` and `*.txt` are gitignored: kept prints go in with `git add -f` or as `.md`.
- The "reproduce" CI check fails in about 2 s on every PR; not a sign of a broken change.
- When the order's PR is already merged before the wrap, the wrap goes on a new branch from `final`.
