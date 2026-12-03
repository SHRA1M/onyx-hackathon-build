# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, wrap of order 41 v2, worktree `D:\Projects\engineering\onyx-server`, branch `final-site-passcode` from `final` `7d1c87a`). Handover for the next session.

## Objective

Order 41 v2 is built: one site passcode at the door of the whole site, and a 30-day door pass after one right entry. PR #70 into `final` waits for Iyas. The next session takes the next order hq gives.

## Open questions

1. For hq (order 41 v2 report-back): `scripts/set-model-key.ps1` rewrites `.env` with three lines and would drop both passcodes; `tests/test_chat_cap_flag_37.py` does not stub `site_passcode`, so it fails in a folder whose `.env` holds `ONYX_SITE_PASSCODE`. Each needs its own small order.
2. The site passcode window (`set-site-passcode.ps1`) was tested only with `-Value` on a throwaway `.env`; the window itself needs Iyas.
3. Iyas's look at `/adviser` happens at the demo run (order 47 ruling, point 4).
4. At 1366x768 the staff chat box shows about two messages and the adviser desk thread about one answer (both scroll). Iyas's call.
5. Order 40b (a paid ask through the desk): hq writes it. Until then no figure is said about the desk.
6. At the first drill: how long the presenter needs to scroll to the close form (order 46 read ruling, point 2.2).
7. Order 45's report-back goes to hq; hq writes the room line and the judges' page paragraph. hq confirms 40c's key `desk_chats_count_one`; Fable's read of 39b's bar line 3: hq's.
8. PRs #65 (step player) and #66 (judges' page) still wait for Iyas; each needs `final` taken in first.

## Next moves

1. Iyas merges PR #70 (it holds order 41 v2 and this wrap).
2. Iyas runs `! powershell -ExecutionPolicy Bypass -File D:\Projects\engineering\onyx-server\scripts\set-site-passcode.ps1 -EnvPath D:\Projects\engineering\onyx-hackathon-build\.env`, then pulls `final` in the main folder.
3. Hand order 41 v2's report-back to hq: `docs/report-back/2026-12-02-final-order-41-v2-site-door.md`.
4. Next session (fresh, Opus): the order hq gives, cut from `final`.

## Notes

- Worktrees: use the main folder's Python by full path (`.venv\Scripts\python.exe`) with `PYTHONPATH` set to the worktree. Copy `kb/index-bilingual` in from the main folder first; then `test_live_failures_20.py` passes too.
- Suite in a worktree, playwright included: `docs/report-back/order41v2/chunk41.sh <out> <first> <last>`, two halves in parallel (1-58, 59-115), about 40 minutes.
- Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20` (Iyas, 2026-11-30 ruling). With `ONYX_SITE_PASSCODE` in `.env`, the door is on.
- Sign in as H-01 for S2: S2's account names H-01 alone on shift.
- Before any paid part, print free memory; this PC sits near 2,400 to 4,900 MB free.
- The live server needs `uv run --with sentence-transformers==6.2.0`.
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. Suite logs are gitignored: `git add -f`.
- A worktree branch cut from `origin/final` tracks it: push with an explicit refspec.
- CI `reproduce` is red from the GitHub billing block, not the code.
