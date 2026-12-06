# Working brief: onyx-hackathon-build

Updated 2026-12-05 (Opus, order 77 built and merged as PR #97; `final` = f35bf5b; wrap on branch `final-wrap-order-77`).

## Objective

Orders 74 to 78 and 77 are all in `final` (f35bf5b). None of 77 or 78 is deployed yet.

## Open questions (for hq)

1. hq's own copies of the old map (system design map, judges map source, study guide) still show "asks / answers"; order 77 changed only the site.
2. From order 76: S3 step 3 reads "Send a reply: Blocked" where the "proposed" line names only "note a gap in the law".

## Next moves

1. Deploy f35bf5b: `bash deploy.sh f35bf5b` in `mizan-demo-host` (hq's Opus), then a phone look at `/mizan` and the Evidence map.
2. Iyas merges the wrap PRs (#96 first, then this wrap's PR).
3. Next order from hq (79, this chat's log page, if ordered).

## Notes

- Python in a worktree: `uv run`; `PYTHONIOENCODING=utf-8` for the judges build.
- Browser tests: `uv run --with playwright --with sentence-transformers==6.2.0 pytest ...`; Chromium at `test_fit_screens_65.CHROME`.
- Copy in `kb/index-bilingual/`, `kb/sources/`, `kb/chunks-full/`, `runs/local/teammate-try-2026-11-28/` before tests.
- `*.log` and `*.txt` are gitignored: `git add -f` for kept logs.
- Bash collapses double backslashes: text with backslashes goes through the Write or Edit tool.
