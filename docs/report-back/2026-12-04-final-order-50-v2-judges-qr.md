# Final order 50 v2, the judges' QR link: report-back (Opus, 2026-12-04)

**Done.** This finishes the interim report `docs/report-back/2026-12-04-final-order-50-v2-judges-qr-interim.md`. That file holds the build, the decisions and done-means 1 to 4 and 7; they are not repeated here. This session ran what it left open.

## What it means for Iyas, in plain words

1. A judge scans the QR on a phone and lands on the Mizan page, signed in as staff ("Judge 1", "Judge 2", ...), with no passcode.
2. The link works only when the server starts with `--judges N`. Without it the link does not exist.
3. PR #82 into `final` is open and mergeable. It is not merged: that is Iyas's click.

Worktree `D:\Projects\engineering\onyx-server`, branch `final-judges-link`, head `d55f591`.

## Done means 5, 6, 8, 9, run this session

| # | Check | Result | Print |
|---|---|---|---|
| 5 | The 6 page-test files the interim run skipped (no Playwright), run with Playwright 1.57.0, one process each | 41 passed, 0 failed: 40c 6, 63 7, 48 4, 65 9, 57 4, 61 11 | `order50/pages-6.log` (runner `order50/run_pages.sh`) |
| 6 | Freeze replay after the edit (`order37-suite/replay_check.py`) | `ALL: 131 logs, 131 whole and equal, 0 not` | `order50/replay-after.log` |
| 9 | Merge of `origin/final` (it had moved to `e0fe136`, order 66, PR #81) | merge commit `8c842f7`; conflicts only in the four wrap files (CHANGELOG, archive, background, brief), each kept both sides | git log |
| 9 | Tests the merge touched, with Playwright | `test_judges_link_50.py` 14 passed; `test_mizan_page_62.py` 7 passed; `test_fit_screens_65.py` 9 passed | `order50/after-merge.log` |
| 2 | `docs/judges/` rebuilt on `8c842f7` | `copied texts: 478, not found: 0`; `paths named: missing 0`; diff `data.js` 1 line, the stamp: "from commit 6091fd1" to "from commit 8c842f7"; committed as `d55f591` | `order50/rebuild.log` |
| 8 | Key scan (`tests/test_pipeline_security.py`) after the last code commit | 5 passed | `order50/key-scan.log` |
| 9 | Push and PR | pushed `434dc97..d55f591`; PR #82 into `final`, OPEN, MERGEABLE, not merged | https://github.com/SHRA1M/onyx-hackathon-build/pull/82 |

Every `.log` above is in `docs/report-back/order50/` and gitignored; the lines that matter are copied word for word in this table.

## Differs from the order

Nothing. One note: the judges build stopped once on the console's encoding (`UnicodeEncodeError` printing a link title); rerun with `PYTHONIOENCODING=utf-8` it ran whole. No code changed for it.

## For hq (unchanged from the interim)

1. The complaint sentence the customer sees still names the account's own person ("Human agent H-01 (synthetic) handles your complaint"), even when a judge is the one who replies.
2. `/favicon.ico` 404 shows as a console error on every page. A fix needs a page or server change this order did not allow.
3. The QR command reads and writes `ONYX_JUDGE_KEY` in the `.env` of the folder it runs in. It must run in the same folder the public server starts from, or the QR and the server hold different keys. Which folder serves `https://mizan.dp-technologies.net` on the day is not in the files; the line below assumes `onyx-server` after PR #82 is merged.

## The two lines for Iyas (after PR #82 is merged and this folder is on `final`)

Make the key and the QR picture, outside the repo:

//
! cd /d/Projects/engineering/onyx-server && uv run --no-project --with segno==1.6.6 python scripts/make_judge_qr.py --url https://mizan.dp-technologies.net --out C:/Users/SUPER/Documents/mizan-judge-qr
//

Start the server with twelve judge names (added to the usual start line):

//
--judges 12
//
