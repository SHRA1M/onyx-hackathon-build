# Working brief: onyx-hackathon-build

Updated 2026-12-03 (Opus, order 64 built in worktree `D:\Projects\engineering\onyx-judges`, branch `final-judges-readable`, `origin/final` `e029271` merged in; PR #74 into `final`). Handover for the next session.

## Objective

Orders 58, 59 and 64 (the judges' page readable, in plain words, and its two Standards tables explained) are done in one PR, #74. They wait for hq's read of order 64's report-back and Iyas's one look. No build is open in this worktree.

## Open questions

1. Iyas's look (order 64): on a phone (390 px) the four-column mapping table squeezes its words until they break mid-word; overflow is 0 px, but it is hard to read. A layout change needs a new order.
2. hq (order 59): the Readiness table's source line names `kb/sources/itu-readiness-dimensions.json`, which is gitignored. Keep it, or name it another way?
3. hq (order 59): accept the edit to `test_42b_every_block_before...`, edited again by order 64.
4. hq (44 v2 stop 4 ruling): add "the key scan runs last" to a build-window rule list.
5. hq, after 2026-12-09: one small order on `walk_look_mic` A.7d's comparison point.
6. Other worktrees: PR #75 (57), #65 (step player) wait for Iyas.

## Next moves

1. Hand the report-back to hq: `docs/report-back/2026-12-03-final-order-64-judges-tables.md`.
2. Iyas looks at http://127.0.0.1:8000/judges/ (mock start line at the end of that file), then merges PR #74.
3. After orders 59 to 62 are merged: one session on `final` runs the full suite and the freeze-log replay (order 60's rule).

## Notes

- Python: the main folder's `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` set to the worktree, `PYTHONIOENCODING=utf-8` for the generator. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`.
- The generator copies every new word from an order by line number (`C(ref, line, text)`); a word not found on its line stops the build. Order 64's words are `_W64`/`W64`.
- The Y.3172 drawing reads the report's own table through `report_rows()`, not the page's table (order 64).
- The key scan reads committed files: run `tests/test_pipeline_security.py` after the last commit, before the push.
- Text with backslashes goes through the Write or Edit tool, never a Bash heredoc (the shell turns a double backslash into one).
- `*.txt` and logs are gitignored: `git add -f`.
- Push by explicit refspec: `git push origin final-judges-readable:final-judges-readable`.
