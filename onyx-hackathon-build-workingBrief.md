# Working brief: onyx-hackathon-build

Updated 2026-12-06 (Opus, order 79 built and PR #99 opened; worktree `D:\Projects\engineering\onyx-chat-log`, branch `final-chat-log-page`).

## Objective

Order 79 ("This chat's log", the page `/log#chat=<id>` that reads a chat's own log file) is built and sits in PR #99 from `final-chat-log-page` into `final`, mergeable, not merged, not deployed. Report: `docs/report-back/2026-12-06-final-order-79-chat-log-page.md`.

## Open questions (for hq)

1. The order says "up to three detail lines" but lists five labels; a propose row can show four. Built: all that apply. Cap at three?
2. The 3-second check on a real-model 10-message chat is not measured (the stand-in chat: 19 entries, 22,873 characters, 0.11 s).

## Next moves

1. Iyas merges PR #99 by the evening of 2026-12-07 (else after Dubai).
2. After the merge: `bash deploy.sh <merge commit>` in `mizan-demo-host` (hq's Opus); Iyas tries `/log` once after demo 1.
3. hq `mizan` reads order 79's report-back.

## Notes

- Python in a worktree: `uv venv --python 3.12` then `uv pip install -e ".[dev]"`; `PYTHONIOENCODING=utf-8` for the judges build.
- Browser tests: `uv run --with playwright --with sentence-transformers==6.2.0 pytest ...`; Playwright's `networkidle` never settles after a 401: wait for a selector.
- A local `onyx serve` with the .env site passcode: Playwright `http_credentials` (any username).
- `*.log` and `*.txt` are gitignored. Bash collapses double backslashes: scripts with backslashes go through the Write tool.
