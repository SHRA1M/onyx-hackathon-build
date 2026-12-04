# Report-back: final order 64, the two Standards tables explain themselves (Opus, 2026-12-03)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-64-judges-page-tables-explain-themselves-2026-12-03.md`. Worktree `D:\Projects\engineering\onyx-judges`, branch `final-judges-readable`, PR #74 into `final` (grows; not merged).

## What changed, in five plain lines

1. The mapping table on the judges' page now says what each Y.3172 step is and what Mizan does there, in plain words (W1 to W31).
2. Its last column is called "Rules and standards that apply at this step"; it keeps the report's own cells and links, except the PP row, which now points to the "Knowledge base and search" section.
3. The Readiness table's "mark" column is now "where Mizan stands today": Shown in the running system (6, 7, 8, 10, 11), Shown in documents only (1, 13), Not claimed (2, 3, 4, 5, 9, 12). No row says planned.
4. All 13 evidence cells are in plain words (W45 to W57), and rows 1, 4, 7, 9, 10, 11 and 12 carry a small line "Who ITU's report names:" with ITU's exact words and page.
5. No figure, section, fold, link or drawing changed. `docs/report.md`, `docs/gaps.md` and every file under `onyx/` are untouched.

## Done means

1. **Fit check, 8 prints** (`docs/report-back/order64/fit64.log`, script `fit64.py`):
   1. Branch head `97ba90c`, `origin/final` `e029271`, PR #74 OPEN, `git status` clean.
   2. W1 to W57 on lines 76 to 300 of the order, every 4th line; the generator's copy check found all 57, 0 misses.
   3. Forbidden phrases in the words: none.
   4. Quotes: 11 fragments in W38 to W44, each found word for word in ITU's text, each page the one `readiness-actor-sentences-2026-12-03-opus.md` gives. 0 misses. (The fragment "AI experts, domain experts, and general users" sits in two quotes of that file, pages 26 and 27; the order's page 26 is one of them.)
   5. Menu holds "Knowledge base and search", "Gaps in the law", "Dialect and limits"; `docs/report.md` line 31 opens "**What is different.**" (a bold lead line, not a `#` heading; it is the report's own name for that paragraph).
   6. "Injects": `onyx/data/scenarios/README.md` line 9 ("the steps the coordinator releases ... They hold facts, never answers") and line 17 (each step: `text_en`, `text_ar`, `facts`); `onyx/coordinator.py` line 181 (`Release.inject`). W14 holds.
   7. Tests pinning replaced words: `tests/test_judges_42.py` lines 392 to 401 (`test_42b_every_block_before...`), 511 to 512 (drawing nodes against the table), 519 (drawings word pool), 682 and 695 (`test_49`, "Documents" and the PP cell), 742 (`test_59_every_new_text...`), 767 to 786 (`test_59_the_readiness_table...`). None in `test_four_tabs_44.py`.
   8. hq `mizan-background.md` line 110 still holds its sentence.
2. **`git diff origin/final --stat`**: 92 files, no file under `onyx/`, `docs/report.md` and `docs/gaps.md` not changed. Outside `docs/report-back/order58`, `order59`, `order64` and their shot folders: `CHANGELOG.md`, `docs/judges/` (data.js, judges.css, judges.js), the two earlier report-backs, `scripts/build_judges_42.py`, `tests/test_judges_42.py`, and the three status files (`onyx-hackathon-build-*.md`, already in this PR from order 59's wrap; touched again only to settle the merge of `final`).
3. **Copy check**: 477 copied texts, 0 not found (before and after the merge, `build64.log`, `build64-after-merge.log`). Quote check run again on the built page in the browser: 7 lines drawn, 11 fragments, 11 found, 0 missed (`shots64.log`).
4. **Tests**: `tests/test_judges_42.py` and `tests/test_four_tabs_44.py` with the new tests: 50 passed, 0 failed, before and after the merge (`t64.log`, `t64-after-merge.log`). New: `test_64_every_word_is_on_the_page_and_the_old_names_and_planned_are_gone`, `test_64_the_mapping_table_is_in_plain_words_and_keeps_the_reports_documents`, `test_64_the_readiness_rows_say_where_mizan_stands_and_seven_name_who_itu_names`. They were written after the build, so they were not seen red first. Full suite: not run (the order says so).
5. **`data.js` diff by script** (`diff64.py`, `diff64.log`, against this order's base): top level only `fixed` (the stamp); one section changed, Standards: `blocks` and `folds` (fold names the same; the indexes moved by the two new lines); drawing the same; short line the same. Standards blocks: 3 new or changed around the mapping table (W1, the table, W31), 2 around the Readiness table (W32, the table), the other 20 the same. After the merge of `final` the page was rebuilt: only the stamp line changed.
6. **Shots** (`docs/report-back/order64-shots/`, from the mock's `/judges/` on port 8058): `standards-mapping`, `standards-mapping-table`, `standards-13-rows-top`, `standards-13-rows-bottom`, each at 1920 x 1080, 1366 x 768 and 390 x 844. Sideways overflow of the page: 0 px in all 12. Console errors: 0. The seven note lines are `display: block`, 17 px, no style attribute.
7. **Key scan**: 5 passed (see "Key scan" below).
8. **`origin/final` merged in**: it had moved to `e029271` (PR #76). Conflicts only in `CHANGELOG.md` and the three status files; both sides kept. PR #74 updated by the push. Not merged.

## Test lines edited (old and new in `docs/report-back/order64/test-edits64.log`)

- `test_42b_every_block_before...`: lifts out W1, W31 and W32 and puts back the old mapping table after checking its new columns; the Readiness columns line reads W33 and W34.
- Drawing check and drawings word pool: read the report's rows (`GEN.report_rows()`), not the page's table.
- `test_49`: the column is found by its new name (W5); the PP cell is W30.
- `test_59_every_new_text...`: leaves out order 59's W4, W6, W7, W8, W9, which this order replaced.
- `test_59_the_readiness_table...`: W32, W33, W34, W35, W36, W37 and W45 to W57 in place of the old line, column names and marks.

## Departures and decisions

- **The drawing**: the Y.3172 drawing took its node words from the mapping table's second column. To keep it unchanged (the order: not touched), it now reads the report's own rows through a new `report_rows()` in the generator. Same words, same drawing.
- **The note line** is a `span` with class `who` (block, 0.85rem, the page's existing muted colour) in `judges.css`; carried as `notes` beside the rows, as `links` is.

## For Iyas's look, not changed

- On a phone (390 px), the four-column mapping table squeezes every column narrow and long words break mid-word (shot `standards-mapping-table-390x844.png`). The page does not overflow sideways. The tables were drawn this way before; a change of layout needs a new order.

## Open questions for hq

1. The phone layout above: leave it, or one small order?
2. Still open from order 59: the Readiness source line names gitignored `kb/sources/itu-readiness-dimensions.json`; and the edit to `test_42b_every_block_before...` (edited again here).

## Key scan

`tests/test_pipeline_security.py`, run after commit `7215828` (the report-back), before the push: 5 passed in 38.78s. Run again after the commit that adds this line, before the push; that result is in the PR's description.

## Start the mock and look

In PowerShell, then open http://127.0.0.1:8000/judges/ (if another server already holds port 8000, close that window first):

//
cd D:\Projects\engineering\onyx-judges; $env:PYTHONPATH="D:\Projects\engineering\onyx-judges"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//
