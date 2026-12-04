# Final order 67, interim 2: built, stopped at one test (Opus, 2026-12-04)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-67-evidence-page-plain-words-2026-12-04.md` (filed copy `docs/work-orders/2026-12-04-final-order-67-evidence-page-plain-words.md`, copied again as the ruling says).
Answer to both stops of interim 1: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-67-stops-ruling-2026-12-04-fable.md` (Fable).
Branch `final-evidence-plain`. **No PR opened**: one test fails for a reason the order calls a stop (below).

## In plain words

1. Every table on the Evidence page now says what it is: a plain line above it, plain column names, a key for its code words.
2. The ITU texts table, "ITU's reference code", "Addressed to ITU" and the search lines are rewritten in the order's words.
3. A script proves nothing else moved: no number in any table cell changed; all ten short lines, tiles and drawings are the same.
4. One older test now fails: order 64's test says the word "planned" may not appear anywhere in Standards. Order 67's own W11 says ITU's text F.AIAP is "planned for 2027".
5. The order says a test failing for a reason other than a word it replaces is a stop. So the test is not edited and the PR is not opened. One question for Fable below.

## The question for hq

**Q1. "planned" in Standards.** `tests/test_judges_42.py`, `test_64_every_word_is_on_the_page_and_the_old_names_and_planned_are_gone`, line `assert "planned" not in std_text and "Planned" not in std_text  # note 16: no row is shown as planned`. Order 64 line 3 gives the rule: "Note 16: the six unclaimed rows stay "not claimed". No row is shown as planned." (a rule about Mizan's own Readiness rows). The test checks the whole Standards section. Order 67's W11 (line 159), placed in the ITU texts table: "A text ITU is still writing, about platforms for AI agents (under study, planned for 2027)." The word there is about ITU's work, not a Mizan row.

Suggested answer, one of:
- (a) The test is narrowed to the Readiness table ("All 13 Readiness 2.0 dimensions"), which is what note 16 says. One line changes.
- (b) W11 gets other words for "planned for 2027" (for example "due in 2027"), and the test stays. Fable writes the words.

Fable rules; the build session then does that one change, runs the two test files, the key scan, pushes and opens the PR.

## Departure for hq to see (not a stop)

- **The order 42b test compares the page before order 67.** `test_42b_every_block_before_the_order_is_still_there_in_order_inside_a_fold` compares every block with its old baseline. Instead of loosening it, a helper `_undo_67` puts back what order 67 changed (added lines dropped; replaced lines, column names and cells restored, taken from `origin/final`'s page). The 42b test runs on that, as strict as before. A new test proves `_undo_67(today's page)` equals the page at `e8759a8` block for block, and that the short lines, tiles, drawings, lead and menu are equal. So the helper cannot hide a change.

## Fit check (as the ruling says)

- **Item 1.** `origin/final` head `e8759a8` ("Merge pull request #82 from SHRA1M/final-judges-link"); PR #82 merged 2026-12-04T14:58:44Z; `git status` clean (3 local wrap commits ahead). Holds.
- **Ruling step 1.** hq order copied over the filed copy; `git diff` shows lines 291, 343, 427 only; 0 CR bytes.
- **Ruling step 2.** W43 line 291: copy check found, forbidden none. W56 line 343: found, none. W77 line 427: found, none.
- **Ruling step 3.**
  - a. Built page names the Y.3172 steps by the letters in the cells: `docs/judges/data.js` line 145 "SRC (source): where the data comes from", 163 "M (model): the AI model", 169 "P (policy): the rules applied to what the model produced", 175 "D (distributor): sends the result where it must go" (generator lines 201, 204, 205, 206). Holds.
  - b. `docs/report.md` line 105: "**Results**, English / Arabic `[C5, governed, two runs per scenario per language, mean over S1 to S5, en / ar]`". C5 is the scoring given apart for English and Arabic. Holds.
  - c. Every story of the four check sets names a `-fable.json` source (line 7 of each file): R1 to R10 "hq reach-set-2026-11-25-fable.json"; X1 to X4 "hq final order 21, done-acts-check-set-2026-11-24-fable.json"; Y1 to Y6 "hq final order 22, gap-sweep-check-set-2026-11-25-fable.json"; Z1 to Z6 "hq final order 23, gap-sweep-recheck-set-2026-11-25-fable.json". Holds.
- Items 2 to 6: as printed in interim 1, not re-run (the ruling's step 4).

## Done means

1. Fit check: above and in interim 1.
2. `git diff origin/final --stat`: `scripts/build_judges_42.py`, `docs/judges/data.js`, `tests/test_judges_42.py`, `CHANGELOG.md`, the work order, the two report-backs and their folders, and the three wrap files of the earlier session. No file under `onyx/`. `docs/report.md`, `docs/gaps.md`, `docs/annex.md` not changed.
3. Copy check: build log line "[check] copied texts: 530, not found: 0"; "[check] paths named: missing 0".
4. Tests: `tests/test_judges_42.py` and `tests/test_four_tabs_44.py`: **2 failed, 50 passed**. The two failures are one cause: `test_64_..._planned_are_gone` (Q1), and `test_four_tabs_44.py::test_6_...` which runs the judges tests again and fails on the same test. Both new tests pass. `tests/test_judges_link_50.py` and `tests/test_customer_cards_56.py`: 17 passed. Full suite: not run (the order does not ask it).
5. `data.js` diff by script (`docs/report-back/order67/diff67.py`, against `origin/final`): top-level keys that differ: `fixed` only (the stamp line). Every section: short line, tiles, drawing, lead and menu the same. Last lines: "short lines, tiles and drawings of all ten sections unchanged: True" and "no table cell number changed". Cells whose words changed: ITU texts table 6, reference code table 2 (row 3), law count table 1 ("all" to "All"); all others 0. Fold names changed only where a heading changed: "Four more ITU texts, and why they are here", "What is in the knowledge base", "How a document is cut into clause pieces".
6. Shots: `docs/report-back/order67-shots/`, each of the ten sections at 1920 x 1080 and 390 x 844 with all folds open (20 shots, from the mock's `/judges/` on port 8058). Sideways overflow of the page: 0 px in all 20; every table fits its frame (1541 px in 1571 px; 337 px in 363 px). Console errors and warnings: 0. The page scrolls inside its own pane, so each shot is the section's first screen.
7. Key scan: run after the last commit of this interim (output in the closing chat); the final run waits for the PR.
8. PR: **not opened** (Q1).
9. This file is interim; the final report-back waits for Q1.

## Test edits (each a line that pins a word this order replaces)

- law counts: row label `"all"` to W41; columns to W40; the three list tables' columns to W42.
- gaps table columns to W47; agents table columns to W68; error scenarios table columns to W36, and the line after it is now W38 then the old key line.
- kb table columns to W58; folders table columns to W75; reuse table columns to W72.
- annex correction: W48 now sits right after the heading, the copied line one below.
- reference code table: row 3 to W20; the part holds four lines before the table (W15 first).
- order 59's letters test: the removed line "A allowed key step, ..." is checked gone; the wrong-stops line follows W3.
- Readiness table columns: `"id", "name"` to W1, W2 (order 59's test).
- order 42b's test: runs on `_undo_67` (departure above).

## Not run

The full suite; the final key scan and push of a PR; the change Q1 asks for. No model call, USD 0.

## To restart

When Fable has answered Q1 (a ruling file in `D:\Projects\hq\mizan\ai-for-good-hackathon\`), a fresh Opus session in `D:\Projects\engineering\onyx-judges` on branch `final-evidence-plain` makes that one change, runs the two test files, rebuilds if W11 changed, runs the key scan, pushes and opens the PR against `final`, and writes the final report-back `docs/report-back/2026-12-04-final-order-67-evidence-plain-words.md`.
