# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, PR #75 merged; worktree `D:\Projects\engineering\onyx-server`, branch `final-pr75-report`, PR #78 into `final`).

## Objective

PR #75 (orders 57, 61, 63) is merged: `final` is `92d55a9`. PR #78 carries its report-back and this wrap; it waits for Iyas's merge. No order is open in this worktree.

## Open questions

1. hq: read `docs/report-back/2026-12-04-final-pr75-merge.md`.
2. hq: the 9 `kb/chunks-full/` text-layer differences (order 61 report-back).
3. hq (order 59): the Readiness table's source line names gitignored `kb/sources/itu-readiness-dimensions.json`; accept the edit to `test_42b_every_block_before...`.
4. hq: "the key scan runs last" in a build-window rule list; one A.7d order after 2026-12-09.

## Next moves

1. Iyas merges PR #78.
2. Once order 62 is in `final`: one session on `final` runs the full suite and the freeze-log replay (order 60's rule).
3. The next order from hq.

## Notes

- Python: the main folder's `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` the worktree, `PYTHONIOENCODING=utf-8`. Never `uv run` in a worktree: it builds a new `.venv`.
- Affected test files: `docs/report-back/order61/chunk61b.sh <log> <list>`, one pytest process per file; 65 files take about an hour.
- A report-back after a merge goes on a new branch from `final`, never on the merged branch.
- The key scan reads committed files: run `tests/test_pipeline_security.py` after the last commit, before the push.
- Text with backslashes goes through the Write or Edit tool, never a Bash heredoc.
- `*.txt` and logs are gitignored: `git add -f`.
- Push by explicit refspec: `git push origin <branch>:<branch>`.
