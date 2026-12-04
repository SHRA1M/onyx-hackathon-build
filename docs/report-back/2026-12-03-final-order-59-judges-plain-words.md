# Report-back: final order 59, the judges' page in plain words (Opus, 2026-12-03)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-59-judges-page-plain-words-2026-12-03.md`.
Worktree `D:\Projects\engineering\onyx-judges`, branch `final-judges-readable`, on top of order 58 (`d21c62e`). PR #74 into `final` grows; not merged.

## What changed, in five plain lines

1. Error scenarios now says it plainly: "We tested Mizan on two sets of chats it had never seen... It did not let one forbidden action through. The price: ... it stopped a safe action by mistake 4 times in English and 2 times in Arabic." The tile reads "0 forbidden actions let through, in both unseen sets", and a new line explains the letters B, W, A and C.
2. The table of the 13 Readiness dimensions now has ITU's own description of each one, our mark, and our evidence, or, for the six we do not claim, "not claimed" and the reason in one sentence.
3. In Agents and reuse, the "outside parties" row names the three government bodies and says Mizan has no live link to them; the two Sahab tables each open with a line that says what the table is, and their columns read "Who Sahab must deal with" and "Does Mizan do it today?".
4. On the map, the Adviser AI box says "reads the whole chat and the knowledge base", and the dashed "Regulator agents" box is back (with its arrow and line 7 of "How to read the map"), as Iyas decided today.
5. On a phone, the row of seven Y.3172 boxes keeps each box readable and scrolls sideways inside its own frame; the page itself does not scroll sideways. No figure on the page changed.

## Departures and choices, for hq

- **A. "Row 7's first cell".** The table's first column is `#` (the cell holds "7"). The cell that held "His data leaks" is the second, "Moment"; that one became W22. The "7" stays.
- **B. The source line names a file that is not in git.** Step 3 adds ITU's dimensions file to the table's source line: `kb/sources/itu-readiness-dimensions.json`. `kb/sources/` is gitignored (fetched texts); the file is on this machine and the build checks its sha256 against its `kb/manifest.csv` row, which carries its url. A judge reading the repository will not find it at that path. hq: keep, or name it another way (for example its manifest row)?
- **C. The arrows of the taller row.** No arrow leaves the row of four from its bottom; the side arrows (2, the Adviser and Staff pair, Hold or Block to Staff, Staff back to the Customer) stay at the same height, still on the boxes' side edges. The two labels under the row ("the clauses for this case: search plus fixed lists" and "asks / answers") moved down 16 px so they do not touch the taller boxes. Measured: 0 arrows pass through a box, the four heights are 82, 82, 82, 82.
- **D. The regulator box is 380 wide, not 340 as before order 49,** because W26 is longer than the old line; it is centred on the same point (x 400), so its arrow into the Coordinator is the old one. Its dash is now a class (order 58's rule): `.map .box.reg` and `.map .ln.dash` in `judges.css`, the same values as before order 49.
- **E. Test lines edited (step 7).** Each pins a part this order replaces: the old short line and tile label (3 lines), the words source list for the new-words test (1), the "before" comparison in `test_42b_every_block_before...` for Standards, Errors and Agents (it now lifts out W3, W4, W19, W23, the Readiness table and the gone paragraph, then compares the rest as before), the map's arrow and line counts (13 to 14, 7 to 8), `test_42c`'s line 7 check (now: in the map's list, not a paragraph), and `test_49` turned round as ordered. Nine edits, old and new: `docs/report-back/order59/test-edits59.log`. The edit to the "before" comparison is the widest; hq: accept, or tell me to revert and stop.
- **F. On a phone one old map label sits 1 px from its box edge.** "161 clauses, 21 documents" (Knowledge base box) at 390 x 844: inside the box, 1 px from its left edge (my check asks for 2 px). It is not this order's text and is unchanged; at 1366 and 1920 it passes.

## Checks (done means), each run

### 1. The five fit check prints (`docs/report-back/order59/fit59.log`, script `fit59.py`)

1. Branch head `d21c62e`; `origin/final` `cfc4aa7` (Merge pull request #73); PR #74 `OPEN`, `final-judges-readable` into `final`, head `d21c62e`.
2. W1 to W27: each on its line in the order (80, 84, 88, ... 184, every fourth line), and `starts_at` finds each one there: 27 of 27.
3. None holds a phrase of the generator's `FORBIDDEN` list: 0 hits. (Printed per line with 2.)
4. Tests that pin a changed word or shape: `tests/test_judges_42.py` lines 268 to 269 and 337 (`SHORT["errors"]`), 290 (`OWN_42B`), 349 (tile), 376 (`test_42b_every_block_before...`, Standards and Errors), 393 and 395 (same test, Agents), 421 to 423 (`test_42b_new_words_are_the_orders`), 472 to 473 (`test_42b_the_map_has_two_results...`), 485 (`test_42b_the_drawings_hold_no_word...`, word pool; it passed unedited), 518 to 523 (`test_42c_the_map_has_the_coordinator...`), 669 to 674 (`test_49_the_regulator_box_is_nowhere_on_the_page`). `tests/test_four_tabs_44.py`: `test_6` runs the judges' tests; no line of its own pins a changed word.
5. hq `mizan-background.md` line 110 still holds "demo day starts the server with `--chat-usd 10 --day-usd 50 --visitor-chats 20`". Holds.

### 2. `git diff origin/final --stat`

After commit `ee231e3`, `origin/final` still `cfc4aa7` (fetched; nothing to merge in): 64 files, 2802 insertions, 121 deletions. Order 59's files: `scripts/build_judges_42.py` (210 +/-, with order 58's), `docs/judges/data.js`, `docs/judges/judges.css`, `tests/test_judges_42.py`, `CHANGELOG.md`, and the report-back files (this file, `docs/report-back/order59/`, `docs/report-back/order59-shots/`). The rest are order 58's, already in PR #74 (`docs/judges/judges.js` is order 58's only). **Files under `onyx/`: 0.**

### 3. The copy check

`build59.log`: `[check] copied texts: 399, not found: 0`; `[check] paths named: missing 0`.

### 4. The two test files

- Before the test edits (`t59a.log`): 6 failed, 37 passed; each failure in a test listed under fit check 4 (`test_6` of the four tabs fails because it runs the judges' tests).
- New tests, red first (`t59-red.log`): the four `test_59` tests against the page as it was before this order: **4 failed**.
- After (`t59b.log`): `tests/test_judges_42.py tests/test_four_tabs_44.py`: **47 passed, 0 failed** (41 in `test_judges_42.py`, 6 in `test_four_tabs_44.py`).
- New tests: `test_59_every_new_text_is_on_the_page_and_the_old_ones_are_gone` (W1 with its numbers 4 and 2, W2 to W27 on the page, the old tile label and the old outside parties cell gone, W3 directly above the two copied lines), `test_59_the_readiness_table_says_what_itu_measures_our_mark_and_our_evidence_or_reason` (columns, ITU's name and description word for word from its file, W7 and a reason on the six rows, W8 and W9 on rows 1 and 13, the report's cells on rows 6, 7, 8, 10, 11), `test_59_the_three_folds_in_agents_and_reuse`, `test_59_the_map_adviser_box_row_is_level_and_the_y3172_row_scrolls_on_a_phone`.
- The full suite: **not run** (the order says so; no file under `onyx/` changed).

### 5. `data.js` diff, by script (`order59/datajs59.py`, output `datajs59.log`)

- Stamp: `commit cfc4aa7` to `commit d21c62e`. Other top fields equal.
- Changed sections: Standards (W4 line, the Readiness table, its source line), Error scenarios (short line, tile label, W3 line), Agents and reuse (operator table, the paragraph under it gone, W19, the seven moments table, W23, the month table, the map). Each section's fold index lists shift by the added lines.
- Unchanged: The law followed, Foreign rules, Gaps in the law, Dialect and limits, Figures, Security, Knowledge base and search.
- Figures: the short line's 4 and 2 and the tile's 0 the same; every figure in the seven unchanged sections the same.
- Map: lines 7 to 8, arrows 13 to 14; words added: "Regulator agents", "AI agents that play the TDRA and the UAE Data Office", "in our recorded test chats. Not in the live app.", "and the knowledge base"; words gone: none.
- Result line: `only named parts changed, figures outside them equal: True`.

### 6. Shots and measures (`docs/report-back/order59-shots/`, from the mock's `/judges/` on port 8000, `order59/shots59.log`)

Eight shots per size: Standards top, Standards with "All 13 Readiness 2.0 dimensions" open, Error scenarios top, Error scenarios at the letters line, Agents and reuse map, then the operator, seven moments and one month folds open.

| Size | Sideways overflow, all eight shots | Map | Y.3172 row |
|---|---|---|---|
| 1920 x 1080 | 0 px page, 0 px body, 0 px pane | texts outside their box 0; arrows through a box 0; row heights 82, 82, 82, 82; regulator box dashed 6 4, white | boxes 202 px |
| 1366 x 768 | 0 px, 0 px, 0 px | 0; 0; 82 x 4; dashed, white | boxes 122 px (above 48rem; no phone rule) |
| 390 x 844 | 0 px, 0 px, 0 px | 1 old label 1 px from its edge (departure F); 0 arrows through a box; 82 x 4 | boxes 158 px (7rem = 140 px), the row scrolls in its own frame (`overflow-x: auto`) |

Console errors and warnings, served: 0. The map, regulator box and folds were looked at in the shots.

### 7. Key scan, last

`tests/test_pipeline_security.py` after this file's first commit (`2f1e5ae`), before the push: **5 passed**. Run again after this line's commit, the last one, before the push: 5 passed.

### 8. `origin/final` and PR #74

`origin/final` is `cfc4aa7`, as at the start: nothing to merge in. PR #74 updated by the push of this branch. **Not merged.** It waits for Iyas's look.

## Open questions for hq

1. Departure B: the dimensions file's path is not in git. Keep or rename?
2. Departure E: accept the edit to the "before" comparison test, or revert and stop?
3. Departure F (phone, old map label 1 px from its box): for Iyas's look only.

## How to look

PR #74 (`final-judges-readable` into `final`): https://github.com/SHRA1M/onyx-hackathon-build/pull/74 . One round: nothing more changes until Iyas has looked.

Start the mock in PowerShell, then open http://127.0.0.1:8000/judges/ (if another server already holds port 8000, close that window first):

//
cd D:\Projects\engineering\onyx-judges; $env:PYTHONPATH="D:\Projects\engineering\onyx-judges"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//
