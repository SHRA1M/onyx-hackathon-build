# Order 42c: the judges' page after Iyas's second look (report-back, 2026-12-02)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-42c-judges-page-iyas-look-2-2026-12-02.md`.
Stop 1 (`docs/report-back/2026-12-02-final-order-42c-interim-stop-1.md`) answered by Fable in
`final-order-42c-stop-1-ruling-2026-12-02-fable.md` (same folder); it amends step 4 only and was built as written.
Branch `final-judges-page`, worktree `D:\Projects\engineering\onyx-judges`, PR #66. Built on Opus. USD 0, no model call.

## Summary, in plain words

The judges' page changed in the six places the order names, all through `scripts/build_judges_42.py`:

1. **Gaps in the law:** the "10 of 14" figure, the sweep line and both Figures rows holding them are off the page. The
   section opens with the order's new line and two tiles: "15 / gaps in the law" and "36 / foreign rules that cover
   them".
2. **92 of 97:** both tiles read "95%" with "of the law clauses needed reached the agent (92 of 97), on questions it had
   not seen". The library line is the order's. The fold table still keeps 26 of 97 and 92 of 97 apart.
3. **The map:** redrawn with the Coordinator in the middle and five numbered arrows (Iyas's option 1). The "How to read
   the map" fold has eight lines.
4. **Foreign rules table:** columns "Gap", "Nearest UAE clauses", "Foreign rules that cover it". Each item gives the
   country or body in bold, the source title as a link that opens in a new tab, the clause numbers, then "used in
   Mizan's code as a design basis" or "in our documents only". A cell longer than six lines shows six and a
   "show all N" button.
5. **Wording:** "Part of our design" replaces "Box in Iyas's picture". The front agents row, the other sector row and
   the regulator agents line are the order's words.

`docs/report.md`, `docs/annex.md` and `docs/site/index.html` are byte for byte unchanged.

## What changed, per step

**Step 1 (fit check).** Printed before any edit. Stop 1 is above. Map claims (a), (c), (d), (e) yes; (b) the agent's
own plain code calls the search and adds the fixed lists (`onyx/agents/base.py:304-305`), so arrow 2 lands on Care AI.
The search ranks with an embedding model (ctx2-bge-m3); no chat model is called there.

**Step 2.** Removed: Gaps list items "We found 15 gaps in the law. In our 10 test chats..." and "It finds 10 of 14 on
its own...", the gaps short line, the "10 of 14" tile, the Figures row "Gaps: 10 of 14 flagged..." and the sweep row
"14 of 14, none missed / 6 ...". Both Figures rows were gap figures only, so whole rows went; no other figure was in
them. The sweep report left the Figures source line, since no row names it now. The certainty line and the order 36
line stay. The tile count 36 is the distinct manifest rows linked from the 15 gaps' third column (ruling), listed in
`order42c/build.txt`.

**Step 3.** 95 is computed from the cell "92 of 97"; the build stops if it is not 95. The library short line is built
from the page's cells (108, 161, 77, 92 of 97) and then checked word for word against the order's line 54, so a
changed number stops the build. Tile labels for 59 of 59 and 0 of 9600 are the order's.

**Step 4, with the ruling.**
- Bold word: free-zone rows and the two standards bodies by `document_id`; ITU rows by `issuer`; the rest by
  `country` from the ruling's 13 names. An unplaced row stops the build.
- Row link in three steps: `local-sources.json` 59 items, file name 22 items, fixed table 5 items. Every item, with the
  step that found it: `docs/report-back/order42c/build.txt` (lines `[42c foreign]`).
- India's Fourth Amendment shows "notified 2026-11-02, not in force" right after its title, taken from `gaps.json`.
  The build stops if those words leave it.
- **The one item with no link:** gap-5, "European Union, GDPR, Regulation (EU) 2016/679, Art 45(1). in our documents
  only. text held on disk, not on our document list." No manifest row was added (ruling).
- The line above the table: "Every rule below is marked VERIFIED: text on disk, sha256 matches. One item says
  otherwise." The definition is copied from `kb/DATASHEET.md:16` and checked. The build stops if the count of
  unlisted items is not 1.
- UAE documents with no `url`: none.

**Step 5.** "Iyas's picture" was on the page once (the table heading); now none. Row 2: the order's words in columns 1
and 2, mark unchanged. Row 6: column 1 the order's, columns 2 and 3 unchanged (row 6 facts match line 71 of the
sectors read). The paragraph "The TDRA agent and the Data Office agent exist only..." is replaced by map line 7. Words
kept from today's map (boxes, Gates, Allow, Hold or Block, Adviser AI, Staff page, Log, the side labels) are checked to
still be in the 42b map source.

## Checks (step 6)

1. **Tests:** `tests/test_judges_42.py` 32 passed (6 new for 42c; 42b's tests now compare against the 42b page less
   the changes 42c names). Full suite, one file per process (`docs/report-back/order42c/suite.log`, 111 files):
   **3,242 passed, 2 failed, 34 skipped**. The 2 failures are `tests/test_live_failures_20.py` tests 4 and 6, the
   known worktree gap: the bge-m3 index (`data/chromadb`, `kb/index-bilingual`, gitignored) lives only in the main
   folder. Not the page; no file they read was changed.
2. **Script print** (`docs/report-back/order42c/build.txt`): copied texts 374, not found 0; paths named, missing 0.
   No "10 of 14", "14 times", "all 14", "Iyas's picture" left in `docs/judges/` (test
   `test_42c_no_gap_spotting_figure_and_no_old_heading_is_left`). Tiles:
   - Error scenarios: 0 | barred acts allowed, both unseen sets
   - The law followed: 36 | UAE instruments verified; 154 | clauses; 77 | with Arabic
   - Gaps in the law: 15 | gaps in the law; 36 | foreign rules that cover them
   - Figures: 59 of 59 | places where the gate can stop a step: all tested, all caught; 0 of 9600 | random made-up
     steps let through; 95% | of the law clauses needed reached the agent (92 of 97), on questions it had not seen
   - Security: 11 | controls in place; 3 | not built, listed below
   - Knowledge base and search: 108 | documents; 161 | clauses; 95% | (as in Figures)
   Links: 69 distinct, each with its target in `build.txt` (lines `[42c link]`); with no target: 1 (gap-5, GDPR Art
   45(1)).
3. **Browser** (`docs/report-back/order42c/walk_judges_42c.py`, Chromium, from the file on disk, English): 0 console
   errors or warnings, 0 requests off disk; 134 links in the table, all open in a new tab; gap-1 has two long cells
   ("show all 9", "show all 7"), and after both buttons no line is hidden. Shots in `docs/report-back/order42c/`:
   `1920-agents-map.png`, `1366-agents-map.png`, `1920-foreign-gap-1.png`, `1920-foreign-gap-1-all.png`,
   `1920-gaps-top.png`, `1920-kb-top.png`; the walk's print: `walk.txt`.
4. **sha256, before and after:** identical.
   - `72d5faf09d7ea5f4e38b922ceb064e3ecf98cd3a2a58a67a105355896a41dbf6` `docs/report.md`
   - `ebe215dbed7728c51b35686fd128544f587314a86f9e52b1025662404c1cf3f4` `docs/annex.md`
   - `4f8cc694a0b2c7937ce1524a52f236bc12ef22c377f3f82cbfc30411bb119e96` `docs/site/index.html`
5. **Fit check 5:** as printed in the interim stop file.

## Decisions taken while building

- The order and the ruling's words are copied with their line and checked word for word, like the earlier orders'
  copies. The build checks copies after the short lines are made, so step 3's filled line is checked too.
- The empty foreign cell (`candidate-arabic-records`) still reads "none", as before.
- The two candidates stay in the foreign table, as before. The "36" tile counts the 15 gaps only (ruling).
- The map was drawn new in the script, in the 42b map's colours, fonts and markers. The 42b map source still gives the
  caption and lines 5, 6 and 8.

## Left open, for hq or Iyas

- GDPR Art 45(1) has no manifest row (ruling: a knowledge-base item for after the final).
- Iyas's one look is the order's check.

## Limits, repeated

Touches only `scripts/build_judges_42.py`, `docs/judges/` (written by the script), `tests/test_judges_42.py`,
`CHANGELOG.md`, the wrap files and this report with its folder. Never `runs/`, the keys, report, annex or site. Fails
closed: USD 0, no model call, nothing recorded; pushed to the order branch only, not merged. Owner of any failure: Iyas.
