# Order 68: three global AI frameworks, one table (report-back, 2026-12-04)

Order: `hq:final-order-68-global-frameworks-table-2026-12-04.md`, as amended by the stop 1 ruling. Worktree `D:\Projects\engineering\onyx-judges`, branch `final-frameworks-table`, cut from `origin/final` 06fa4f0. Built on Opus.

**Merged.** PR #84 merged into `final` on Iyas's go, 2026-12-04T18:41:48Z, after he looked at the Foreign rules section. `origin/final` head `8b5b652` ("Merge pull request #84 from SHRA1M/final-frameworks-table"). The "reproduce" check failed in 2 s, as it did on PR #83.

## What changed, in five plain lines

1. The Evidence page, section "Foreign rules", has a new last fold: "Three global AI frameworks: what each asks, and what Mizan does".
2. In it, one table of nine rows: Singapore's IMDA agentic AI framework (four rows), the EU AI Act (three rows), GDPR (one row).
3. Each row shows the framework's own words in double quotes, a blank line, our plain reading, what Mizan does, where our claim stops, and where a judge can see it.
4. The first table of the same section now has one plain line above it (P0): what the 86 foreign rules mean, and that none closes the UAE gap.
5. Nothing else on the page changed: other sections, short lines, tiles, drawings and the menu are the same (checked by script).

## Who answered each stop

- Stop 1 (L8 and the storage period): `hq:final-order-68-stop-1-ruling-2026-12-04-fable.md` (Fable). L8 now says "no storage period for its log"; fit check 5i was narrowed to the log. Interim report: `docs/report-back/2026-12-04-final-order-68-frameworks-table-interim.md`.
- No other stop in this build.

## Done means, each with its output

1. **Fit check, items 1 to 7, re-run against the amended order.** Script `docs/report-back/order68/fit68.py`, output `docs/report-back/order68/fit68-out.md`. 60 word lines found on their lines (L8 on line 287 with the new words); forbidden phrases: none; quotes 9 of 9; every fact of item 5 with file and line. Item 5i, as the ruling asks:
   - the chain: `onyx/audit.py:3`, `:16`, `:83`; a keeping period for the log in `onyx/audit.py`: none;
   - code under `onyx/` that deletes files or acts on file dates, judged one by one: `coordinator.py:1008` (a local scripted run deletes its own old output before rewriting it; not by date); `live.py:199` `keep_old_log` (an old chat log is renamed with its time stamp and never deleted; not a keeping period); `kb.py:418`, `retrieval.py:256`, `retrieval.py:603`, `live.py:180` (clause files, the search index, a lock file; not the log); `server.py:33` (`timedelta` imported only). Nothing keeps or deletes the log by date;
   - the `records` check, `onyx/gate.py` 1057 to 1081: printed and marked "not a miss, by this ruling".
2. **`git diff origin/final --stat`**: `scripts/build_judges_42.py`, `docs/judges/` (data.js, judges.js, judges.css), `tests/test_judges_42.py`, `CHANGELOG.md`, this report-back and its folders `docs/report-back/order68/` and `docs/report-back/order68-shots/`. No file under `onyx/` or `kb/`.
3. **Copy check: 590 copied texts, 0 not found; paths named: 0 missing.** Quote check on the built page: 9 of 9 (`docs/report-back/order68/build68.md`, lines `[68 quote]`). The build now stops if a quote is not word for word in its text file.
4. **Tests.** `tests/test_judges_42.py` and `tests/test_four_tabs_44.py`: **58 passed, 0 failed** (`tests68.md`), with the six new tests `test_68_...`. The other three files that read the page (`test_customer_cards_56.py`, `test_fit_screens_65.py`, `test_judges_link_50.py`): 17 passed, 1 skipped (a screen test that needs Playwright in the venv; it is not installed there), 0 failed. **Full suite: not run** (the order does not ask it).
5. **`data.js` diff by script** (`diff68.py`, `diff68-out.md`): the stamp line; in Foreign rules, seven blocks added (P0 and the new fold); the section without them equals the old one; the first fold's block list grows by one (P0 sits in it) and a second fold is added; other sections changed: 0.
6. **Shots** (`docs/report-back/order68-shots/`, from the mock's `/judges/#foreign` on port 8058; log `order68/shots68.md`): `table-top`, `table-bottom`, `quote-close`, `p0`, each at 1920 x 1080 and 390 x 844. Sideways overflow of the page: **0 px** in both. Table 1541 px in a 1571 px frame (PC); 337 px in 363 px (phone). In all nine rows: the plain line follows the quote in the same cell, in its own block, gap 31 px (PC) and 26 px (phone), no style attribute; the framework link opens in a new tab. Console errors and warnings: 0. Right above the first table: P0.
7. **Key scan** (`tests/test_pipeline_security.py`): runs after the commit of this file, before the push. Its output is in the PR description.
8. **PR** against `final`, not merged; it waits for Iyas's look.

## Test lines edited (step 3), old and new

- `tests/test_judges_42.py:560`. Old: `assert [b["t"] for b in fn] == ["h", "p", "rules", "src", "ul"] and ...`. New: a line before it, `fn = _without_68(fn)`, then the same assertion.
- `:733`. Old: `[lead] = [b["text"] for b in SECTIONS["foreign"]["blocks"] if b["t"] == "p"]`. New: the same over `_without_68(SECTIONS["foreign"]["blocks"])`.
- `:1022`. Old: `assert UNDONE[sid] == before[sid]["blocks"], sid`. New: `now = _without_68(UNDONE[sid]) if sid == "foreign" else UNDONE[sid]`, then `assert now == before[sid]["blocks"], sid`.
- `_without_68` (new, at the end of the file with the new tests) takes off P0 and every block from H1 on. No other test line changed.

## Decisions taken in the build

- The framework name that links in column 1 is the part of the F line before ", section" or ", Article" (for example "Singapore IMDA, Agentic AI framework v1.5"); the rest is plain text. Rows 7 and 8 link to `eu-ai-act-2026-07-27-art14-26`, row 6 to `eu-ai-act-2026-07-27`; both rows have the same EUR-Lex url.
- The quote marks are straight double quotes (`"`), added by the page script around the quote. The gap is a stylesheet class (`.plain { display: block; margin-top: 1.55em; }`), one line of the page's line height. No new colour.

## Open questions for hq

None.

## Start line (order 58)

//
cd D:\Projects\engineering\onyx-judges; $env:PYTHONPATH="D:\Projects\engineering\onyx-judges"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//

Then open `http://127.0.0.1:8000/judges/`, section "Foreign rules".
