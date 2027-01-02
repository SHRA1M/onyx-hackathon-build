# Working brief: onyx-hackathon-build

Updated 2026-12-06 (Opus, order 80 merged into final 21ad7f3 as PR #101; worktree `D:\Projects\engineering\onyx-replay-verify`; wrap on branch `final-wrap-order-80`).

## Objective

Orders 77, 78, 79 and 80 are all in `final` (21ad7f3). None is deployed. The cut-off for going live is the evening of 2026-12-07; after that it waits until after Dubai.

## Open questions (for hq)

1. Order 80 fallback: the served replay says only "Every law quote here is checked word for word against the official text." Fable's second sentence needs a chain line on the model-down part first (a new order).
2. Order 79: cap the log page's detail lines at three? The 3-second check on a real-model 10-message chat is still owed, online.
3. Order 77: hq's own copies of the old map still say "asks / answers".
4. Order 76: S3 step 3 reads "Send a reply: Blocked" where the "proposed" line names only "note a gap in the law".

## Next moves

1. Deploy: `bash deploy.sh 21ad7f3` in `mizan-demo-host` (hq's Opus), then a phone look at `/mizan`, `/replay/#S1` and `/log` once.
2. Iyas merges this wrap PR and closes wrap PRs #96, #98, #100 (folded into this one).
3. hq `mizan` reads the report-backs of orders 77 to 80.

## Notes

- Python in a worktree: `uv run`; `PYTHONIOENCODING=utf-8` for the judges and replay builds.
- Browser tests: `uv run --with playwright --with sentence-transformers==6.2.0 pytest ...`; Chromium at `test_fit_screens_65.CHROME`; `networkidle` never settles after a 401; text inside a closed `<details>` reads empty.
- Copy in `kb/index-bilingual/`, `kb/sources/`, `kb/chunks-full/`, `runs/local/teammate-try-2026-11-28/`, `data/chromadb/` before tests.
- `*.log` and `*.txt` are gitignored: `git add -f` for kept logs.
- Bash collapses double backslashes: text with backslashes goes through the Write or Edit tool.
