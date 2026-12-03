# Order 42d: the judges' page says ITU's code was run (report-back, 2026-12-02)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-42d-judges-page-itu-run-2026-12-02.md`.
Stop 1 (`docs/report-back/2026-12-02-final-order-42d-interim-stop-1.md`) answered by Fable in
`final-order-42d-stop-1-ruling-2026-12-02-fable.md` (same hq folder): way (b), one new fixed sentence. Built as written.
Branch `final-judges-page`, worktree `D:\Projects\engineering\onyx-judges`, PR #66. Built on Opus. USD 0, no model call.

## Summary, in plain words

The part "ITU's reference code" (Standards section, its fourth fold) now says the run happened:

| | |
|---|---|
| ITU's reference code on our export | Run once, unchanged, on 2026-12-02. It took 95 of our 100 files and stored 2,591 pieces. |
| Files it did not take | 5: one data file its reader does not take, and four PDFs its PDF reader got no text from. |
| a measured side-by-side with ITU's reference code | not run |

Its source line now reads: "Source: `docs/annex.md`, `kb/export/InputDocs/Inputs.md`. The read is the team's own and
its file is kept outside the repository. The run's record is the team's own and is kept outside the repository."

The three paragraphs above the table and every other part of the page are unchanged.

## What was changed

- `scripts/build_judges_42.py`: new constant `RUN_RECORD` (the ruling's sentence) next to `TEAM_FILE`, added to
  `OWN_WORDS`; `src()` takes `run=False` and returns the sentence under the key `run` (empty when off); the ITU table
  gets the two rows on top, each copied by `C(...)` from order 42d lines 20, 23, 26, 29; the ITU source line uses
  `run=True`; the page's script shows `b.run` after `b.team`, a space between.
- `docs/judges/data.js`, `docs/judges/judges.js`: rebuilt by the script. A second build writes the same bytes. Every
  source block now carries `"run": ""`; only the ITU line has the sentence.
- `tests/test_judges_42.py`: two new tests (the three rows in order; the run sentence on the ITU line and on no other).
  The 42b test that compares sections with the page before 42c now allows exactly the 42d change (the empty `run` key
  and the two new rows) and nothing else.
- `CHANGELOG.md`: one entry.

## Checks

1. **Fit check** (done in the interim, repeated at start): head `c32826e`, `git status` clean, up to date with
   `origin/final-judges-page`; 42c's commit `551a0b3` is on the branch (`merge-base --is-ancestor`: yes). The table had
   one row; the source line showed the team sentence (interim file, check 1). No Arabic version of either older fixed
   sentence is on the page (`data.js`, `judges.js`: no Arabic in them).
2. **Tests and copy check:** `tests/test_judges_42.py`: 34 passed (`docs/report-back/order42d/test-judges-42.txt`).
   The new tests failed first (`KeyError: 'run'`), then passed. The build's copy check: "copied texts: 378, not found:
   0"; "paths named: missing 0" (`docs/report-back/order42d/build-42d.txt`, lines 321 and 322).
   Full suite: 3244 passed, 2 failed, 34 skipped, 10 xfailed in 19 min 20 s. The 2 failures are `tests/test_live_failures_20.py` tests 4 and 6, which need the bge-m3 index (`kb/index-bilingual`, gitignored) that exists only in the main folder, not in this worktree ("RetrieverRefused: ctx2-bge-m3: index not built"); the working brief already lists these two as failing in this worktree. They touch no file 42d changed (`docs/report-back/order42d/suite.txt`).
3. **Numbers by script** (`docs/report-back/order42d/check3_numbers.py`, print `check3-numbers.txt`):
   row 1 page `['2026', '12', '02', '95', '100', '2,591']` = order line 23; row 2 page `['5']` = order line 29.
   Both equal: True.
4. **sha256 before and after** (`sha-before.txt`, `sha-after.txt` in `docs/report-back/order42d/`): equal.
   - `docs/report.md` `72d5faf09d7ea5f4e38b922ceb064e3ecf98cd3a2a58a67a105355896a41dbf6`
   - `docs/annex.md` `ebe215dbed7728c51b35686fd128544f587314a86f9e52b1025662404c1cf3f4`
   - `docs/site/index.html` `4f8cc694a0b2c7937ce1524a52f236bc12ef22c377f3f82cbfc30411bb119e96`
5. **Screenshot, English** (`docs/report-back/order42d/1920-itu-part.png`, walk `walk_judges_42d.py`, print
   `walk-42d.txt`): page lang `en`, the fold opened, the three rows and the full source line shown. Console errors or
   warnings: 0. Requests that are not a file on disk: 0.

## Differs from the order

Nothing in what the page says. One test written before 42d (the 42b "every block still there" test) had to learn the
42d change; it still fails on any other change.

## Open questions for hq

None. Iyas looks once at 42c and 42d together, then merges PR #66 or asks hq for a new order.
