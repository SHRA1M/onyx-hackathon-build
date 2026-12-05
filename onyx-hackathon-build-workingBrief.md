# Working brief: onyx-hackathon-build

Updated 2026-12-05 (Opus, order 76 built and PR #94 opened; worktree `D:\Projects\engineering\onyx-replay-steps`, branch `final-replay-steps`).

## Objective

Orders 74, 75 and 76 (the replay at `/replay/` told step by step) are built, seen by Iyas, and sit in one PR: #94 from `final-replay-steps` into `final`, mergeable, not merged. Reports: `docs/report-back/2026-12-05-final-order-74-replay-simple.md`, `...-75-replay-chain.md`, `...-76-replay-chain-fixes.md`.

## Open questions (for hq)

1. S3 step 3 now reads "Send a reply: Blocked. The data holds details that name the customer, for an AI provider outside the country." True to the log (the gate event is on `draft_reply`), but the "proposed" line names only "note a gap in the law", because the move was written into the test by the team. A viewer may ask why a reply was blocked.

## Next moves

1. Iyas merges PR #94.
2. After the merge: `bash deploy.sh <merge commit>` in `mizan-demo-host` (hq's Opus).
3. hq `mizan` reads order 76's report-back.

## Notes

- Python in a worktree: `uv run` works here (the worktree has its own `.venv`); `python` alone is not on the path; `PYTHONIOENCODING=utf-8` for the judges build.
- Rebuild the replay page: `uv run python -c "from onyx import replay_viewer as rv; rv.write()"`.
- Playwright: `uv run --no-project --with playwright==1.57.0 python <script>`.
- `*.log` and `*.txt` are gitignored: `git add -f` for kept logs.
- Bash collapses double backslashes: scripts with backslashes go through the Write tool.
- `test_judges_42` fails in any worktree (`kb/sources/itu-readiness-dimensions.json` is missing).
