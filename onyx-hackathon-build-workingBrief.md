# Working brief: onyx-hackathon-build

Updated 2026-12-05 (Opus, order 78 built and PR #95 opened; worktree `D:\Projects\engineering\onyx-test-runs-tab`, branch `final-test-runs-tab`).

## Objective

Order 78 (a "Test runs" tab on every page, leading to `/replay/`, and the same bar on `/replay/`) is built and sits in PR #95 from `final-test-runs-tab` into `final`, mergeable, not merged. Report: `docs/report-back/2026-12-05-final-order-78-test-runs-tab.md`.

## Open questions (for hq)

1. `tests/test_proofs_71.py` test 7 fails on `final` at 42b0945, with or without order 78: it finds the `.run-tech` side column on `/replay/#S1` empty. Which of orders 74 to 76 changed it was not traced. A small order could move that check.
2. (From order 76) S3 step 3 reads "Send a reply: Blocked" where no reply was proposed (the move was written into the test by the team).

## Next moves

1. Iyas merges PR #95.
2. After the merge: `bash deploy.sh <merge commit>` in `mizan-demo-host`, then one look on the phone.
3. hq `mizan` reads order 78's report-back. Site orders next: 77 (adviser arrow), then 79.

## Notes

- Python in a worktree: `uv run` works here (the worktree has its own `.venv`); `python` alone is not on the path; `PYTHONIOENCODING=utf-8` for the judges build.
- Rebuild the replay page: `uv run python -m onyx replay-page --html` (or `rv.write()`).
- Playwright: `uv run --no-project --with playwright==1.57.0 python <script>`; Chromium at `~/AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe`.
- Local server: `uv run --with sentence-transformers==6.2.0 python -m onyx serve --port <n> --out <folder outside the repo>`.
- `*.log` and `*.txt` are gitignored: `git add -f` for kept logs.
- Bash collapses double backslashes: scripts with backslashes go through the Write tool.
- `test_judges_42` passes in a worktree once `kb/sources` is copied in (it needs `kb/sources/itu-readiness-dimensions.json`).
