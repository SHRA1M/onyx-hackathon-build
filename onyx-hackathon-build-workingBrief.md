# Working brief: onyx-hackathon-build

Updated 2026-12-26 (Opus, order 82 built and merged with order 81 as PR #103; wrap on branch `final-wrap-order-81`, PR #104; worktree `D:/Projects/engineering/onyx-github-fix`).

## Objective

Done: the `reproduce` check passes on `final` (run 51938752089, commit 0f00a8e). No order is waiting to be built here.

## Open questions (for hq)

1. The judges' page names `kb/sources/itu-readiness-dimensions.json`, which is not in the public repo.
2. Were orders 77 to 80 deployed? Not recorded in this repo.
3. Still open from before: order 80's second sentence; order 79's detail-line cap and its 3-second check online; order 77, hq's old map copies; order 76, S3 step 3's wording.

## Next moves

1. Iyas merges the wrap PR #104, then closes wrap PRs #102, #100, #98, #96 (all held in it).
2. hq `mizan` reads order 82's report-back and rules on the open questions.
3. The next build here starts from a new order.

## Notes

- Report-backs, not committed: `D:/Projects/engineering/onyx-hackathon-build/docs/report-back/2026-12-26-final-order-81-github-page-and-badge.md` and `D:/Projects/engineering/onyx-hackathon-build/docs/report-back/2026-12-26-final-order-82-verify-log-step.md`.
- The worktree `onyx-github-fix` has `kb/sources`, `kb/index-bilingual`, `kb/chunks-full` and the teammate run copied in: it does not imitate GitHub. For the hq side of the judges' tests, set `ONYX_HQ` to a folder that does not exist.
- Python in a worktree: `uv run`; `PYTHONIOENCODING=utf-8` for the judges and replay builds.
- Browser tests: `uv run --with playwright --with sentence-transformers==6.2.0 pytest ...`; Chromium at `test_fit_screens_65.CHROME`.
- `*.log` and `*.txt` are gitignored: `git add -f` for kept logs.
- Text with backslashes goes through the Write or Edit tool, never a Bash heredoc.
