# Working brief: onyx-hackathon-build

Updated 2026-12-03 (Opus, wrap after order 44 v2 was finished; worktree `D:\Projects\engineering\onyx-pages`, branch `final-four-tabs` `bdaabcc`, pushed; PR #73 into `final` `98ddbc7`). Handover for the next session.

## Objective

Order 44 v2 is done and waits for Iyas's one look and his merge of PR #73. No build is open in this worktree.

## Open questions

1. Iyas: look at the four tabs (mock start line and addresses at the end of `docs/report-back/2026-12-02-final-order-44-v2-four-tabs.md`), then merge PR #73. Until then `final` fails `tests/test_pipeline_security.py` (order 54's made-up key; #73 fixes it).
2. hq (stop 4 ruling): add "the key scan runs last" to a build-window rule list; no file has that section yet.
3. hq (stop 3 ruling), after 2026-12-09: one small order on `walk_look_mic` A.7d's comparison point (`dcbbf1e`).
4. hq (order 50): the adviser desk (90 px sideways) and the judges' page (side menu) do not fit a phone.
5. Order 54 is in `final`, so Iyas may set his site passcode (`scripts/set-site-passcode.ps1`).
6. Iyas's look at `/adviser` happens at the demo run. Order 40b: hq writes it. PR #65 (step player) still waits for Iyas.

## Next moves

1. Hand the report-back to hq: `docs/report-back/2026-12-02-final-order-44-v2-four-tabs.md`.
2. After Iyas merges #73: in a session on `final`, check `test_pipeline_security` 5 passed and `test_judges_42` 36 passed.
3. Then the freeze tag, by `freeze-tag-order-2026-11-30.md` in hq.

## Notes

- `walk_look_mic.py` passes for an order when no check outside A.7d fails and the A.7d misses are exactly: customer en and ar steps 1 to 4, staff steps 1 to 3 (11). Any other miss: stop and ask.
- The key scan reads committed files: run `tests/test_pipeline_security.py` after the last commit, before the PR. A made-up key is never written whole.
- Python: the main folder's `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` set to the worktree. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`.
- Suite: `docs/report-back/order44v2/chunk44.sh <log> <first> <last>`, one half at a time (1 58, 59 117). Print free memory first; a background half can be reported stopped for memory and still run on.
- Walk scripts rewrite their committed shots; `git checkout` those folders after a re-run. `*.txt` and logs are gitignored: `git add -f`.
- Push this branch by explicit refspec: `git push origin final-four-tabs:final-four-tabs`.
