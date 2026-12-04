# Working brief: onyx-hackathon-build

Updated 2026-12-03 (Opus, wrap after order 64; worktree `D:\Projects\engineering\onyx-judges`, branch `wrap-2026-12-03-order-64` cut from `final` `6b95eda`). Handover for the next session.

## Objective

Orders 58, 59 and 64 (the judges' page) are merged into `final` (PR #74, `6b95eda`, after Iyas's look). No build is open in this worktree. The wrap PR (status files only) waits for Iyas's merge.

## Open questions

1. hq (order 64): on a 390 px phone the four-column mapping table breaks words mid-word (no page overflow). Leave it, or one small order?
2. hq (order 59): the Readiness table's source line names gitignored `kb/sources/itu-readiness-dimensions.json`.
3. hq (44 v2 stop 4 ruling): add "the key scan runs last" to a build-window rule list.
4. hq, after 2026-12-09: one small order on `walk_look_mic` A.7d's comparison point.
5. Other worktrees: PR #75 (57, 61, 63), #65 (step player) wait for Iyas.

## Next moves

1. Iyas merges the wrap PR.
2. Hand order 64's report-back to hq: `docs/report-back/2026-12-03-final-order-64-judges-tables.md`.
3. After orders 59 to 62 are in `final`: one session on `final` runs the full suite and the freeze-log replay (order 60's rule).

## Notes

- Python: the main folder's `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` set to the worktree, `PYTHONIOENCODING=utf-8` for the generator. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`.
- The generator copies every new word from an order by line number (`C(ref, line, text)`); a word not found on its line stops the build. The Y.3172 drawing reads the report's table through `report_rows()`.
- The key scan reads committed files: run `tests/test_pipeline_security.py` after the last commit, before the push.
- Text with backslashes goes through the Write or Edit tool, never a Bash heredoc.
- `*.txt` and logs are gitignored: `git add -f`.
- A wrap on a merged branch never reaches `final`: cut a new branch from `origin/final` for it. Push by explicit refspec.
