# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, wrap after order 62; worktree `D:\Projects\engineering\onyx-pages`, branch `final-mizan-page`, PR #79 into `final` `92d55a9`). Handover for the next session.

## Objective

Order 62 as changed by 62b (the page `/mizan` and the bar's two names, Mizan and Evidence) is done in PR #79. It waits for hq's read of the report-back and Iyas's one look and merge. No build is open in this worktree.

## Open questions

1. hq (order 62): on a phone (390 px) the drawing is scaled to the width and its labels are about 5 px, not readable. A phone layout for the drawing needs a new order.
2. hq (order 62): `scripts/walk_look_mic.py:39` (`BAR_WORDS`) and `scripts/walk_four_tabs_44.py` (lines 120, 203) still say "Judges". No test runs them; next run, 44's walk stops at the click and A.7d counts the bar's words. A one-line order fixes both, before the full-suite session.
3. hq (44 v2 stop 4 ruling): add "the key scan runs last" to a build-window rule list.
4. hq, after 2026-12-09: one small order on `walk_look_mic` A.7d's comparison point.
5. Other worktrees: PR #65 (step player) waits for Iyas.

## Next moves

1. Hand the report-back to hq: `docs/report-back/2026-12-03-final-order-62-mizan-page.md`.
2. Iyas looks at http://127.0.0.1:8000/mizan (start line at the end of that file), then merges PR #79.
3. With orders 59 to 62 in `final`: one session on `final` runs the full suite and the freeze-log replay (order 60's rule).

## Notes

- Python: the main folder's `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` set to the worktree. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`; its default browser (chromium-1200) is not installed, so walks launch `walk_words_buttons.CHROME` (chromium-1243).
- `scripts/walk_mizan_page_62.py --base <url> [--bar]` reads a server already running and rewrites `docs/report-back/order62-shots/`.
- An entry added to `onyx/server.py` above line 140 moves the judges' generator's line quotes: move the numbers, rebuild on the commit, only the stamp line of `data.js` changes (order 55).
- The key scan reads committed files: run `tests/test_pipeline_security.py` after the last commit, before the push.
- Push by explicit refspec: `git push origin final-mizan-page:final-mizan-page`.
