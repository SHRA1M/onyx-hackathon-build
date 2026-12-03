# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, wrap of order 53, on `final-judges-page`, worktree `D:\Projects\engineering\onyx-judges`; `final` `7d1c87a` merged in). Handover for the next session.

## Objective

Order 53 is done: `final` (orders 40, 40c, 46, 47's wrap and 48) is merged into `final-judges-page`, and PR #66 (the judges' page, orders 42 v2 to 49) shows MERGEABLE at head `c6a493b`; suite 0 failed, replay 131/131. Iyas merges it with the line in `docs/report-back/2026-12-02-final-order-53-judges-page-takes-final-in.md`, then sets `final` as the default branch. The next session takes the next order hq gives.

## Open questions

1. hq: three Documents links on the judges' page (Telecom Law 3/2003, PDPL, Cabinet 56/2024, all on uaelegislation.gov.ae) answer 403 to a script; not yet opened in a person's browser.
2. GDPR Art 45(1) has no manifest row (ruling: a knowledge-base item after the final).
3. Iyas's look at `/adviser` happens at the demo run (order 47 ruling, point 4). A change he asks for after it is its own small order.
4. At 1366x768 the staff chat box shows about two messages and the adviser desk thread about one answer (both scroll). Iyas's call whether that is enough.
5. Order 40b (a paid ask through the desk's route, read by Fable): hq writes it. Until then no figure is said about the desk.
6. At the first drill: how long the presenter needs to scroll the right-hand box to the close form (order 46 read ruling, point 2.2).
7. Order 45's report-back goes to hq; hq writes the room line and the judges' page paragraph.
8. hq confirms order 40c's sixth key `desk_chats_count_one`. Fable's read of 39b's bar line 3: hq's.
9. PR #65 (step player) still waits for Iyas; it needs `final` taken in first.
10. PR #70 (order 41 v2, another session) is also open into `final`: merged before #66, it may bring a `CHANGELOG.md` clash back to #66.
11. For Iyas's look at the judges' page after order 50: its security table copies the demo-day line `--chat-usd 10 --day-usd 50 --visitor-chats 20`; the builds plan ruling set other limits for order 50 (order 53 ruling, seen not ruled).

## Next moves

1. Iyas merges PR #66, then sets `final` as the default branch (the two lines at the end of order 53's report-back).
2. Hand order 53's report-back to hq. Also order 45's: `docs/report-back/2026-12-01-final-order-45-itu-reference-run.md`.
3. Next session (fresh, Opus): the order hq gives, cut from `final`. Iyas's later look at the judges' page and the freeze stay as he set them; a change he asks for is its own order.

## Notes

- Judges' page build: `PYTHONPATH=. <repo .venv python> -X utf8 scripts/build_judges_42.py` (set `PYTHONIOENCODING=utf-8`, or the print of a link with "ó" fails on cp1256); a second build writes the same bytes. A merge that moves lines in `onyx/` stops it with "not found": move the line numbers, words unchanged; a rebuild changes only the stamp line.
- Walk: `CHROMIUM=<ms-playwright chromium-1243 chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 docs/report-back/order42d/walk_judges_42d.py`.
- `python` is not on PATH in Git Bash here; use the main folder's `.venv/Scripts/python.exe` by full path, with `PYTHONPATH` set to the worktree.
- Search index in a worktree: `kb/index-bilingual/` is gitignored and built only in the main folder; copy it into the worktree before the suite (order 53), or `test_live_failures_20.py` fails tests 4 and 6.
- Suite: one pytest process per file. On a branch with order 40c, `docs/report-back/order40c-suite/chunk.sh` (playwright on the path); the plain `order37-suite/chunk.sh` skips `test_adviser_desk_chats_40c.py`. In a worktree: `docs/report-back/order53/chunk53.sh <worktree> <out> <first> <last>` (repo Python with Playwright layered on). Run the halves one after the other: two at once were stopped for low memory on 2026-12-02.
- Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20` (Iyas, 2026-11-30 ruling). Sign in as H-01 for S2: S2's account names H-01 alone on shift.
- Before any paid part, print free memory; this PC sits near 2,400 to 4,900 MB free.
- The live server needs `uv run --with sentence-transformers==6.2.0`.
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. `*.txt` and suite logs are gitignored: `git add -f`.
- Copied words use `C(ref, line, text)`; an hq file is `"hq:<name>"`. Source lines take only repo paths; outside records only via `team=True`, `design=True` or `run=True`.
- A worktree branch cut from `origin/final` tracks it: push with an explicit refspec.
- CI `reproduce` is red from the GitHub billing block, not the code.
