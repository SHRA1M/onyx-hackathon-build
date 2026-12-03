# Working brief: onyx-hackathon-build

Updated 2026-12-03 (Opus, wrap after order 44 v2 stop 2; worktree `D:\Projects\engineering\onyx-pages`, branch `final-four-tabs` `7ba5549`, pushed; `final` still `ef42e7c`). Handover for the next session.

## Objective

Finish order 44 v2 once hq answers stop 2: fix, full suite, final report-back, PR into `final` (not merged). Everything else is built and checked: see `docs/report-back/2026-12-03-final-order-44-v2-interim-stop-2.md`.

## Open questions

1. For hq (44 v2 stop 2, question 1): with the bar, the staff closed-cases box covers "Close the case" at 1366 x 768. May the order change the staff layout (case column scrolls; layout only)?
2. For hq (44 v2 stop 2, question 2): may `scripts/walk_look_mic.py` change (A.7d told the bar's 5 words; A.9 presses "Change customer" or uses a fresh tab)?
3. For hq: do the pre-existing console messages `404 /favicon.ico` and `401 /staff/api/me` count as "an error in the console"?
4. Iyas does not set his site passcode until order 54 is merged (41 v2 read ruling, point 4). Order 54 has its stop 1 ruling; it continues in its own session in `onyx-server`.
5. Found, before this order: adviser desk overflows 90 px sideways on a phone; the judges' page does not fit a phone (15rem side menu).
6. Iyas's look at `/adviser` happens at the demo run. Order 40b: hq writes it. PR #65 (step player) still waits for Iyas.

## Next moves

1. Hand the stop 2 interim to hq.
2. With hq's ruling: a fresh Opus session in `D:\Projects\engineering\onyx-pages` on `final-four-tabs` (`git pull`; if `final` moved, merge it and rerun the 6 tests and the replay). Make the fix, rerun `shots_closed_cases_48.py` and `walk_look_mic.py` (`git checkout` their shots after), run the suite with `docs/report-back/order44v2/chunk44.sh` one half at a time, write `docs/report-back/2026-12-02-final-order-44-v2-four-tabs.md`, open the PR into `final`.

## Notes

- 44 v2: keep `#subscriber` in the page and usable by `select_option` (hidden from sight, not `display: none`): 11 walk scripts pick a customer through it. The cards follow it both ways.
- 44 v2: the `STATIC` table grows, so the judges' page quotes of `onyx/server.py` (lines 44, 130 to 133) move: run `scripts/build_judges_42.py`, move the numbers where it stops, words unchanged; `docs/judges/` then differs from `final` by the bar and the stamp only (order 55's rule).
- 44 v2: a redirect needs a `Location` header, which `_handle`'s return does not carry; one small exception caught in `__call__`, as `DoorClosed` is.
- Python: the main folder's `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` set to the worktree. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`.
- Suite: one pytest process per file, one half at a time: `docs/report-back/order55/chunk55.sh` (in `final`); copy it as `order44v2/chunk44.sh`. `onyx-pages` already has `kb/index-bilingual`, `kb/sources`, `kb/chunks-full`, `runs/local/teammate-try-2026-11-28` (5 skipped expected).
- Free memory was 913 MB on 2026-12-02 (a server on port 8799 from another session held 900 MB). Print it before the suite.
- Judges' page build: `PYTHONPATH=. <python> -X utf8 scripts/build_judges_42.py` with `PYTHONIOENCODING=utf-8`.
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. `*.txt` and logs are gitignored: `git add -f`.
- Push this branch by explicit refspec: `git push origin final-four-tabs:final-four-tabs`.
- 44 v2 walk: `scripts/walk_four_tabs_44.py` on port 8844 allows only the favicon 404 and the `/staff/api/me` 401 in the console.
