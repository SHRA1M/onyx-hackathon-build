# Working brief: onyx-hackathon-build

Updated 2026-12-03 (Opus, wrap after order 55 and order 44 v2 stop 1; worktree `D:\Projects\engineering\onyx-pages`, branch `final-four-tabs` from `final` `ef42e7c`). Handover for the next session.

## Objective

Build order 44 v2 (four tabs, six account cards, the customer chat stays on a tab change) once hq answers its stop 1. Fit checks 1 to 8 are done and printed in `docs/report-back/2026-12-02-final-order-44-v2-interim-stop-1.md`; no product file is edited yet.

## Open questions

1. For hq (44 v2 stop 1): S5's card line "Took the dispute to TDRA on 19 October 2026." is not borne out by `demo.json` (TDRA submitted it to the operator on 2026-10-19). Which words?
2. For hq (44 v2 stop 1): S5's "Contacts Sahab by voice call, not signed in to the app.": keep or change?
3. For hq (found at fit check 2): `judges.css` loads fonts from `../site/fonts/`, not served under `/judges/`; served there, the page falls back to the browser's font. Add fixed font entries, or leave it?
4. Iyas does not set his site passcode until order 54 is merged (41 v2 read ruling, point 4).
5. Iyas's look at `/adviser` happens at the demo run. Order 40b (a paid ask through the desk): hq writes it. Order 45's report-back and 40c's key `desk_chats_count_one`: hq's.
6. hq: three Documents links on the judges' page (uaelegislation.gov.ae) answer 403 to a script; not yet opened in a person's browser. GDPR Art 45(1) has no manifest row.
7. PR #65 (step player) still waits for Iyas; it needs `final` taken in first.

## Next moves

1. Hand the 44 v2 interim to hq: `docs/report-back/2026-12-02-final-order-44-v2-interim-stop-1.md`.
2. With hq's ruling: a fresh Opus session in `D:\Projects\engineering\onyx-pages` builds 44 v2 from step 2 on `final-four-tabs` (`git pull` first; if `final` moved, merge it and rerun fit checks 1 and 3).
3. Order 54 (passcodes survive): its own fresh session, cut from `final`.

## Notes

- 44 v2 build: keep `#subscriber` in the page and usable by `select_option` (hidden from sight, not `display: none`): 11 walk scripts pick a customer through it. The cards follow it both ways.
- 44 v2: the `STATIC` table grows, so the judges' page quotes of `onyx/server.py` (lines 44, 130 to 133) move: run `scripts/build_judges_42.py`, move the numbers where it stops, words unchanged; `docs/judges/` then differs from `final` by the bar and the stamp only (order 55's rule).
- 44 v2: a redirect needs a `Location` header, which `_handle`'s return does not carry; one small exception caught in `__call__`, as `DoorClosed` is.
- Python: the main folder's `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` set to the worktree. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`.
- Suite: one pytest process per file, one half at a time: `docs/report-back/order55/chunk55.sh` (in `final`); copy it as `order44v2/chunk44.sh`. `onyx-pages` already has `kb/index-bilingual`, `kb/sources`, `kb/chunks-full`, `runs/local/teammate-try-2026-11-28` (5 skipped expected).
- Free memory was 913 MB on 2026-12-02 (a server on port 8799 from another session held 900 MB). Print it before the suite.
- Judges' page build: `PYTHONPATH=. <python> -X utf8 scripts/build_judges_42.py` with `PYTHONIOENCODING=utf-8`.
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. `*.txt` and logs are gitignored: `git add -f`.
- Push this branch by explicit refspec: `git push origin final-four-tabs:final-four-tabs`.
