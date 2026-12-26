# Working brief: onyx-hackathon-build

Updated 2026-12-26 (Opus, order 81 built, PR #103 open; worktree `D:/Projects/engineering/onyx-github-fix`, branch `final-github-page-badge`; wrap on branch `final-wrap-order-81`).

## Objective

Make the `reproduce` badge green. Order 81 made the tests pass on GitHub (3,385 passed, 0 failed); the next step, "verify-log on every committed run log", fails on 26 files that are not chained logs.

## Open questions (for hq)

1. How should the verify-log step treat the 26 `asks.jsonl`, `chats.jsonl` and `http.jsonl` files? Smallest change seen: leave them out on lines 28 and 31 of `reproduce.yml`. Order 81 forbids touching that file.
2. The judges' page names `kb/sources/itu-readiness-dimensions.json`, which is not in the public repo.
3. Were orders 77 to 80 deployed? Not recorded in this repo.
4. Still open from before: order 80's second sentence; order 79's detail-line cap and its 3-second check online; order 77, hq's old map copies; order 76, S3 step 3's wording.

## Next moves

1. hq `mizan` reads the report-back and writes the second fix order.
2. A fresh session here builds it on branch `final-github-page-badge`, so PR #103 carries both. Then GitHub's run is watched to the end: the steps after verify-log have never run there.
3. Iyas merges #103 when it is green, then the order 81 wrap PR, and closes wrap PRs #102, #100, #98, #96 (all held in it).

## Notes

- Report-back: `D:/Projects/engineering/onyx-hackathon-build/docs/report-back/2026-12-26-final-order-81-github-page-and-badge.md` (not committed).
- The worktree `onyx-github-fix` now has `kb/sources`, `kb/index-bilingual`, `kb/chunks-full` and the teammate run copied in: it no longer imitates GitHub. For the hq side of the judges' tests, set `ONYX_HQ` to a folder that does not exist.
- Python in a worktree: `uv run`; `PYTHONIOENCODING=utf-8` for the judges and replay builds.
- Browser tests: `uv run --with playwright --with sentence-transformers==6.2.0 pytest ...`; Chromium at `test_fit_screens_65.CHROME`.
- `*.log` and `*.txt` are gitignored: `git add -f` for kept logs.
- Text with backslashes goes through the Write or Edit tool, never a Bash heredoc.
