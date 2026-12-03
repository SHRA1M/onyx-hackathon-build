# Working brief: onyx-hackathon-build

Updated 2026-12-03 (Opus, order 54, worktree `D:\Projects\engineering\onyx-server`, branch `final-passcodes-survive`, cut from `final` `ef42e7c`). Handover for the next session.

## Objective

Order 54 is done: the key script keeps every `.env` line (both passcodes survive), and the chat-cap test no longer reads the real site passcode. PR #72 into `final` waits for Iyas; the merge line is in `docs/report-back/2026-12-02-final-order-54-passcodes-survive.md`. The next session takes the next order hq gives.

## Open questions

1. After PR #72 and order 44 v2 are both in `final`: `tests/test_judges_42.py` should give 36 passed (order 54 stop 1 ruling; check in `mizan`). Until then it gives 3 errors: hq's `mizan-background.md` moved the quoted sentence from line 112 to 110.
2. Owed (stop 1 ruling): a small order that quotes the demo-day values from a repo file, not an hq file by line number; the judges' security table still quotes the old `--visitor-chats 20`.
3. Iyas sets his site passcode only after #72 is merged. The site passcode window (`set-site-passcode.ps1`) was tested only with `-Value` on a throwaway `.env`; the window itself needs Iyas.
4. Eight walk scripts start `serve` with no site stub: with a site passcode in `.env` a rerun meets the door (named in `docs/report-back/order54/fit-checks.txt`).
5. hq: three Documents links on the judges' page (uaelegislation.gov.ae) answer 403 to a script; not yet opened in a person's browser.
6. GDPR Art 45(1) has no manifest row (ruling: a knowledge-base item after the final).
7. Iyas's look at `/adviser` happens at the demo run. At 1366x768 the staff chat box shows about two messages and the desk thread about one answer (both scroll). Iyas's call.
8. Order 40b (a paid ask through the desk): hq writes it. Until then no figure is said about the desk.
9. PR #65 (step player) still waits for Iyas; it needs `final` taken in first.

## Next moves

1. Iyas merges PR #72 (order 54).
2. Hand order 54's report-back to hq.
3. Order 44 v2 continues in its own session in `D:\Projects\engineering\onyx-pages` with its stop 2 ruling (`final-order-44-v2-stop-2-ruling-2026-12-03-fable.md` in hq).

## Notes

- Worktrees: the main folder's Python by full path (`D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe`) with `PYTHONPATH` set to the worktree. No `python` on the Git Bash path. Before the suite, copy in from the main folder `kb/index-bilingual/`, `kb/sources/`, `kb/chunks-full/`, `runs/local/teammate-try-2026-11-28/` (none in git); then 5 skipped.
- Suite: one pytest process per file, one half at a time. Script: `docs/report-back/order55/chunk55.sh <out> <first> <last>`. A watch filter on "failed" also matches `xfailed` and file names with "fail".
- Replay check: `docs/report-back/order37-suite/replay_check.py` (131 logs).
- Judges' page build: `PYTHONPATH=. <repo .venv python> -X utf8 scripts/build_judges_42.py` with `PYTHONIOENCODING=utf-8`. It quotes `onyx/server.py`, `onyx/live.py` and hq's `mizan-background.md` by line number.
- Before any paid part, print free memory; on 2026-12-03 this PC had 438 to 645 MB free with another Claude session running.
- The live server needs `uv run --with sentence-transformers==6.2.0`. Demo day start: `serve --live --chat-usd 10 --day-usd 50 --visitor-chats 20`.
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. `*.txt` and suite logs are gitignored: `git add -f`.
- A worktree branch cut from `origin/final` tracks it: push with an explicit refspec.
- CI `reproduce` is red from the GitHub billing block (since 2026-11-25), not the code.
- Python heredocs in Git Bash can turn `\a`, `\f` in a Windows path into control bytes: check generated text with `tr -cd '\000-\010\013\014\016-\037' | wc -c`.
