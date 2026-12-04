# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, wrap at the 35% rule, mid order 65; worktree `D:\Projects\engineering\onyx-pages`, branch `final-fit-screens`, head `4457638`).

## Objective

Finish final order 65 (`D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-65-pages-fit-their-screens-2026-12-04.md`). Build, tests (9 new, 210 affected) and the PC pixel check are done; see the interim report-back `docs/report-back/2026-12-04-final-order-65-pages-fit-their-screens.md`.

## Next moves (one session)

1. Step 6 shots: `scripts/shots_fit_screens_65.py --mode phone --out docs/report-back/order65-shots --logs <scratch>` (Playwright command as in Notes).
2. `git fetch`; if `origin/final` moved, merge it in, rerun the affected files.
3. Key scan `tests/test_pipeline_security.py` after the last commit.
4. Push `git push origin final-fit-screens:final-fit-screens`; PR into `final`, first line says it is cut from `final-mizan-page` (PR #79 not merged). Not merged.
5. Turn the report-back from interim to final (shots paths, key scan, PR number).

## Open questions

1. hq: PR #79 (order 62) waits for Iyas's look and merge; 65 sits on it.
2. iPhone look: `--public` needs `ONYX_SITE_PASSCODE`, not in this worktree's `.env`; Iyas sets it with `scripts/set-site-passcode.ps1`.
3. hq: "the key scan runs last" in a build-window rule list; one A.7d order after 2026-12-09. PR #65 (step player) waits for Iyas.

## Notes

- Python: `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` the worktree. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`; browser `walk_words_buttons.CHROME` (chromium-1243).
- Before shots (PC) for order 65 were in the session scratch folder; the compare result is kept in `docs/report-back/order65/pc-compare.md`.
- Backslashes: Bash collapses them in heredocs; edit such text with the Edit tool.
