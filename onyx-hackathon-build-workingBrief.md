# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, order 55, worktree `D:\Projects\engineering\onyx-server`, branch `final-site-passcode`; `final` `e6e2d4d` merged in). Handover for the next session.

## Objective

Order 55 merged `final` (the judges' page, PR #66) into `final-site-passcode`, so PR #70 (order 41 v2, the site door) merges into `final` with no conflict and the judges' page still builds. Iyas merges it with the line in `docs/report-back/2026-12-02-final-order-55-site-door-takes-final-in.md`. The next session takes the next order hq gives.

## Open questions

1. Iyas does not set his site passcode until order 54 is merged (41 v2 read ruling, point 4): `set-model-key.ps1` drops both passcodes from `.env`; `test_chat_cap_flag_37.py` reads the real site passcode. Order 54 fixes both.
2. The site passcode window (`set-site-passcode.ps1`) was tested only with `-Value` on a throwaway `.env`; the window itself needs Iyas.
3. hq: three Documents links on the judges' page (Telecom Law 3/2003, PDPL, Cabinet 56/2024, all on uaelegislation.gov.ae) answer 403 to a script; not yet opened in a person's browser.
4. GDPR Art 45(1) has no manifest row (ruling: a knowledge-base item after the final).
5. Iyas's look at `/adviser` happens at the demo run (order 47 ruling, point 4).
6. At 1366x768 the staff chat box shows about two messages and the adviser desk thread about one answer (both scroll). Iyas's call.
7. Order 40b (a paid ask through the desk): hq writes it. Until then no figure is said about the desk.
8. At the first drill: how long the presenter needs to scroll to the close form (order 46 read ruling, point 2.2).
9. Order 45's report-back goes to hq; hq writes the room line and the judges' page paragraph. hq confirms 40c's key `desk_chats_count_one`; Fable's read of 39b's bar line 3: hq's.
10. PR #65 (step player) still waits for Iyas; it needs `final` taken in first.

## Next moves

1. Iyas merges PR #70 (orders 41 v2 and 55).
2. Hand order 55's report-back to hq.
3. Next sessions (fresh, Opus, cut from `final`): order 54 (passcodes survive), then order 44 v2 (tabs and cards), one suite half at a time each.

## Notes

- Worktrees: the main folder's Python by full path (`D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe`) with `PYTHONPATH` set to the worktree. Before the suite copy in from the main folder `kb/index-bilingual/`, `kb/sources/`, `kb/chunks-full/`, `runs/local/teammate-try-2026-11-28/` (none in git); then 5 skipped.
- Suite: one pytest process per file, one half at a time (two halves at once ran out of memory twice on 2026-12-02). Script: `docs/report-back/order55/chunk55.sh <out> <first> <last>`.
- Judges' page build: `PYTHONPATH=. <repo .venv python> -X utf8 scripts/build_judges_42.py` with `PYTHONIOENCODING=utf-8`; a second build writes the same bytes. An order that adds or removes lines in `onyx/server.py` or `onyx/live.py` reruns it and moves the numbers where it stops (order 55).
- Walk: `CHROMIUM=<ms-playwright chromium-1243 chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 <walk script>`.
- Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20` (Iyas, 2026-11-30 ruling); the builds plan ruling's demo-day values go in with order 50/52. With `ONYX_SITE_PASSCODE` in `.env`, the door is on.
- Sign in as H-01 for S2: S2's account names H-01 alone on shift.
- Before any paid part, print free memory; this PC sits near 2,400 to 4,900 MB free.
- The live server needs `uv run --with sentence-transformers==6.2.0`.
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. `*.txt` and suite logs are gitignored: `git add -f`.
- Copied words use `C(ref, line, text)`; an hq file is `"hq:<name>"`.
- A worktree branch cut from `origin/final` tracks it: push with an explicit refspec.
- CI `reproduce` is red from the GitHub billing block, not the code.
