# Report-back: final order 70, the Standards section of the Evidence page in first-grade words

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-70-evidence-page-first-grade-words-2026-12-04.md` (amended in place by the stops ruling, lines 40, 191, 283).
Built on Opus 5.5, 2026-12-04, worktree `D:\Projects\engineering\onyx-judges`, branch `final-evidence-first-grade` cut from `origin/final` (0f67444, order 69 merged).

## What changed, in five plain lines

1. The Standards section of the Evidence page now uses the order's 54 texts, in first-grade words.
2. The big Y.3172 table says what each step is ("SRC, short for source ...") and why the 13 dimensions sit inside it.
3. The four extra ITU texts are called standards, not laws, and the reference code fold answers "Did we use it?" first.
4. The last fold, "Two things we ask ITU to add", is four short lines; it points to `docs/gaps.md` for the full wording.
5. No number, link, fold order, short line, tile or drawing changed anywhere on the page.

## Who answered each stop

- Stop A (W31 held the forbidden "works in") and stop B (W54 sent the judge to a section that does not hold the wording): answered by Fable in `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-70-stops-ruling-2026-12-04-fable.md`. W31 is now "Yes. You can see it in the running Mizan."; W54 names `docs/gaps.md`; fit check item 4 reworded.
- The stops were found in `docs/report-back/2026-12-04-final-order-70-evidence-first-grade-interim.md` (first pass, no edit made).

## Done means, each with its output

**1. Fit check, items 1 to 5** (rerun after the ruling; full output `docs/report-back/order70/fit70-out.md`, script `fit70.py`):

- [1.1] `origin/final` 0f67444; branch cut from it; `git status` clean.
- [1.2] 54 texts found, none missing; W31 on line 191 and W54 on line 283 with the ruling's words.
- [1.3] forbidden hits: [] (0).
- [1.4] gap 8: `docs/gaps.md` line 529, heading above it line 492 (`## gap-8`); gap 12: line 774, heading line 697 (`## gap-12`); the fold's source line names `['docs/gaps.md', 'onyx/data/gaps.json']`.
- [1.5] hq `mizan-background.md` line 110 still holds "demo day starts the server with `--chat-usd 10 --day-usd 50 --visitor-chats 20`".

**2. `git diff origin/final --stat`** (build commit bb2967c): `CHANGELOG.md`, `docs/judges/data.js`, `scripts/build_judges_42.py`, `tests/test_judges_42.py`, the report-backs, `docs/report-back/order70/` (scripts and outputs), `docs/report-back/order70-shots/` (10 shots). No file under `onyx/`. `docs/report.md`, `docs/gaps.md`, `docs/annex.md` not changed.

**3. Copy check:** `[check] copied texts: 638, not found: 0`; `[check] paths named: missing 0` (`order70/build70.md`).

**4. Tests** (`order70/tests70.md`):

- `tests/test_judges_42.py`: 56 passed, 0 failed (includes the four new order 70 tests).
- `tests/test_four_tabs_44.py`: 6 passed, 0 failed.
- New tests: `test_70_the_page_before_the_order_is_todays_page_with_its_words_undone` (undoing order 70 on today's page gives the page at 0f67444, every section; short, tiles, drawing, lead, menu equal; fold sizes equal but "Addressed to ITU", 8 lines to 4), `test_70_every_word_is_on_the_page_and_the_replaced_words_are_gone_from_the_standards_section`, `test_70_addressed_to_itu_holds_four_short_lines_and_its_source_line`, `test_70_the_order_words_hold_no_forbidden_phrase`.
- Test edits, each printed old and new in `order70/pin-edits70.md`: 11 lines that pinned a word, heading or column name this order changes (`_itu_part`'s heading, the reference code table's third row, the readiness table's intro, columns and three status words in tests 59 and 64, the mapping table's intro, columns and cells in test 64, test 64's word list, test 67's word list, test 49's column name). The undo layer `_undo_70` sits under `_undo_67`, the way order 67 added its own.
- The full suite: **not run** (the order does not run it; no file under `onyx/` changed).

**5. `data.js` diff by script** (`order70/diff70-out.md`, script `diff70.py`): top-level change only the stamp line ("from commit 02b1497" to the build's commit). Sections errors, law, foreign, gaps, limits, figures, security, kb, agents: identical. Standards: short, tiles, drawing, lead, menu unchanged; 4 tables, rows 8, 13, 4, 3 as before, links and notes the same; **no table cell number changed**; blocks 32 to 28 (the last fold 10 to 6: heading, four lines, source line); fold names follow the new headings.

**6. Shots** (`order70/shots70.md`, script `shots70.py`; mock `/judges/#standards`, each fold opened in turn): ten shots in `docs/report-back/order70-shots/` (`1-mapping`, `2-dimensions`, `3-four-standards`, `4-reference-code`, `5-ask-itu`, each at `1920x1080` and `390x844`). Sideways overflow: page 0 px, body 0 px, pane 0 px for all ten. Tables scroll inside their own frame (1541 px in 1571 px; 337 px in 363 px). W54's "docs/gaps.md" is plain text (no link or code inside the line). Console errors and warnings: 0.

**7. Key scan:** run last, after the last commit, before the push. Result in the section "Key scan and PR" below.

**8. PR:** against `final`, not merged; it waits for Iyas's look. Link in the section "Key scan and PR" below.

**9. This file.**

## Where the build differs from the order, and why

- The shots used the mock on port 8070, not 8000, so no other window's server was touched. The start line below is the order's, on 8000.
- The mock ran with the start line of order 58 (`onyx-hackathon-build`'s Python, for `sentence-transformers`). The build and the tests ran on this repo's own Python, `D:\Projects\engineering\onyx-judges\.venv\Scripts\python.exe`.
- Order 67's W67 texts that order 70 replaced stay in the generator's `_W67` table (the copy check still confirms them in order 67); they are no longer placed on the page.

## Limits, as built

Touched: `scripts/build_judges_42.py`, `docs/judges/data.js` (rebuilt), `tests/test_judges_42.py`, `CHANGELOG.md`, report files. No model call, USD 0. No style on an element, no inline script, no new colour, font or logo. A failure stops the build before it writes (copy check, forbidden words); nothing outward. Merge danger: two-way door (words only; revert the PR to undo).

## Open for hq

1. Owed by the order, not this build: the checks-on and checks-off figures (Jiaying's point ii, `c-sources.md` item 6 (ii)) wait for the 7-minute plan session.
2. The order marks as **inferred, for Iyas's eye**: the short meanings of the dimensions in W20 to W27 and "choosing the right desk" in W17.
3. Order 70b (the replay links) waits until this PR is merged.

## Key scan and PR

- PR #88, `final-evidence-first-grade` into `final`: https://github.com/SHRA1M/onyx-hackathon-build/pull/88 . Not merged; it waits for Iyas's look. One round.
- Key scan (`tests/test_pipeline_security.py`): run after this file's last commit, before the last push. Its output is in `docs/report-back/order70/keyscan70.md`, committed beside this file, so the scanned commit is the one before it.
- Pushed once before the scan: the build and this report's first version went up to open the PR (commit 77e04c1). The scan runs over every branch and all history, so it covers that push too.

## Iyas's look

Start the mock in PowerShell, then open http://127.0.0.1:8000/judges/ (if another server already holds port 8000, close that window first):

//
cd D:\Projects\engineering\onyx-judges; $env:PYTHONPATH="D:\Projects\engineering\onyx-judges"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//
