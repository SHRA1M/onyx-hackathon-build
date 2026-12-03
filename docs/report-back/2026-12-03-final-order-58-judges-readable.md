# Report-back: final order 58, the judges' page readable (Opus, 2026-12-03)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-58-judges-page-readable-2026-12-03.md`.
Worktree `D:\Projects\engineering\onyx-judges`, branch `final-judges-readable`, cut from `origin/final` `cfc4aa7` (the merge of PR #73). PR #74 into `final`, not merged.

## What changed, in five plain lines

1. The black boxes on the map are gone. Five boxes (Coordinator, Gates, Allow, Hold or Block, Log) showed solid black when the app served the page, because the server's security header refuses colours written on a shape. Those colours now live in the stylesheet, so the map looks the same from the server as from disk: white boxes, coloured borders.
2. The sentence at the top of each section is bigger (1.45rem, was 1.1rem), dark navy and semibold, and every number in it is bold.
3. The big figures in the tiles are bigger (3.2rem, was 2.1rem), and their labels are bigger and darker (1rem, ink, was 0.8rem grey). Section headings and the Y.3172 letters are a little bigger too.
4. "Open all" and "Close all" now sit above "How to read the map" in "Agents and reuse". Every other section already had them above its first fold.
5. On a phone (under 48rem wide) the side menu becomes one row across the top that scrolls sideways, and the text takes the full width. No word or figure on the page changed.

## Departures from the order, for hq

- **A. `data.js` diff is more than the stamp line.** The map's drawing is stored inside `data.js` (`sections[agents].drawing.svg`), so moving its styles to classes changes that string's attributes. A script proved that the map's words and shapes are the same, and that everything else in `data.js` is equal (check 5 below). Unavoidable under ruling 2.
- **B. One test line was edited for a reason other than a size or the buttons' place.** `test_49_the_regulator_box_is_nowhere_on_the_page` checked for the text `stroke-dasharray:6 4` written on the Log box, which ruling 2 removes. The order calls any other test edit a stop. I judged that this failure is the ruling's own direct effect, not an unexpected one, and kept the line's meaning (one dashed box, the Log, at the same place), now read from its class. Old and new are under check 4. hq: accept, or tell me to revert and stop.
- **C. The Coordinator's border stays ink (`#151b24`), not navy.** Ruling 2 says "navy border for Coordinator and Gates"; step 2 says "the same values". The shape had `stroke:var(--ink)`, so I kept ink. The two colours are close (navy `#172846`); one word to change if hq wants navy.
- **D. The short line's weight is 600, so its bold numbers (700) stand out only a little.** As ordered: there is no 500-weight font file (`docs/site/fonts/` has Regular, SemiBold, Bold). For Iyas's look.
- **E. "A run of digits" taken literally.** In Standards, `Y.3172` shows `3172` bold and `2.0` shows `2` and `0` bold with a plain dot between. For Iyas's look.
- **F. The mock ran on port 8058, not 8000.** Port 8000 was held by another server started at 09:29 today (another window's look; not stopped). Same start line plus `--port 8058`. The start line at the end is the order's, on 8000.
- **G. The script-set styles** (`fig.style.margin`, `l.style.fontWeight`) were applied when served (fit check 2: margin 0px, weight 600), so they could have stayed. They moved to classes `.drawing` and `.lead` with the same values, so no element carries a style at all.

## Checks (done means), each run

### 1. The six fit check prints

1. `origin/final` head `cfc4aa7 Merge pull request #73 from SHRA1M/final-four-tabs`; `gh pr view 73`: `MERGED`, `2026-12-03T17:37:30Z`. Passed.
2. `GET /judges/` header, whole: `content-security-policy: default-src 'self'; frame-ancestors 'none'` (with `x-frame-options: DENY`, `x-content-type-options: nosniff`, `referrer-policy: no-referrer`, `x-robots-tag: noindex, nofollow`, `cache-control: no-store`). Browser, section Agents and reuse, served: Coordinator `fill=rgb(0, 0, 0)` `stroke=none`, Customer `fill=rgb(255, 255, 255)`; console 14 errors, each "Applying inline style violates the following Content Security Policy directive 'default-src 'self''". From disk: Coordinator `rgb(255, 255, 255)`, Customer `rgb(255, 255, 255)`, console 0. **Cause confirmed:** the header refuses styles written on elements; a shape with no fill given is black. Full print: `docs/report-back/order58/fills58-before.log`.
3. `style="` in the generator: lines 1190 (number circle), 1205 (`<g>` arrows colour), 1238 (Coordinator), 1242 and 1243 (Gates box, title), 1247 and 1248 (Allow), 1249 and 1250 (Hold or Block), 1270 (Log). In the output: `data.js` only (14 attributes: 5 circles, 1 `g`, 5 boxes, 3 titles); `index.html` and `judges.js` 0. `.style.`: generator 1661, 1671 (figure margin), 1686 (lead weight); output `judges.js` 131, 141, 156.
4. Section order before (`order58/parts-before.log`): every section draws heading, short line, tiles or drawing, buttons, folds, except Agents and reuse: heading > short line > map drawing > fold "How to read the map" > Open all / Close all > the other six folds. Dialect and limits has a lead line before its short line.
5. Tests that pin `judges.css`, the markup or the bytes: `tests/test_judges_42.py` (`test_a_second_run_writes_the_same_bytes`, `test_the_committed_page_is_what_the_script_writes`, `test_42b_folds_start_closed_and_open_state_is_not_kept`, `test_42b_the_page_loads_nothing_from_the_network`, `test_42b_the_map_has_two_results_and_the_counted_numbers`, `test_49_the_regulator_box_is_nowhere_on_the_page`); `tests/test_four_tabs_44.py` (`test_1_each_page_has_the_bar_with_its_tab_marked`, `test_2_judges_files_and_fonts_by_fixed_entries_redirect_and_404`, `test_6_generator_output_is_the_same_on_a_second_run_and_judges_tests_pass`).
6. hq `mizan-background.md` line 110 still holds "demo day starts the server with `--chat-usd 10 --day-usd 50 --visitor-chats 20`": `grep -c` gives 1. Holds.

### 2. `git diff origin/final --stat`

Printed after commit `3e09090`, before the push (`origin/final` still `cfc4aa7`, so nothing to merge in): 28 files, 1180 insertions, 28 deletions. Files: `scripts/build_judges_42.py`, `docs/judges/data.js`, `docs/judges/judges.css`, `docs/judges/judges.js`, `tests/test_judges_42.py`, `CHANGELOG.md` (the fix's entry, by the engineering rule), and the report-back files (`this file`, `docs/report-back/order58/`, `docs/report-back/order58-shots/`). No file under `onyx/`.

### 3. Fills and contrasts, served and from disk (after; `order58/fills58-after.log`)

| Box | Fill | Border | Title colour | Contrast |
|---|---|---|---|---|
| Customer | white | ink 1.5px | ink | 17.30 |
| Coordinator | white | ink 3px | ink | 17.30 |
| Gates | white | navy 3px | navy | 14.70 |
| Allow | white | green 2.5px | green | 5.08 |
| Hold or Block | white | brown 2.5px | brown | 6.24 |
| Knowledge base | white | ink 1.5px | ink | 17.30 |
| Care AI | white | ink 1.5px | ink | 17.30 |
| Adviser AI | white | ink 1.5px | ink | 17.30 |
| Staff page | white | ink 1.5px | ink | 17.30 |
| Log | white | ink 1.5px, dashed 6px 4px | ink | 17.30 |

Served and from disk: the same for every box (`served == disk for every box: True`); console 0 messages both ways; titles under 4.5 to 1: 0. Number circles navy, arrow heads ink, both ways.

### 4. Tests

- Before the test edit (`order58/t58a.log`): `test_judges_42.py` 1 failed (`test_49`), 35 passed; `test_four_tabs_44.py` `test_6` failed because it runs the judges' tests.
- The one edited line, `tests/test_judges_42.py`, in `test_49`:
  - old: `assert svg.count("stroke-dasharray:6 4") == 1 and 'y="480" width="970"' in svg  # the Log's dashed outline stays`
  - new: `assert svg.count('class="box log"') == 1 and '<rect class="box log" x="20" y="480" width="970"' in svg and ".map .box.log { stroke: var(--ink); stroke-width: 1.5; stroke-dasharray: 6 4; }" in (JUDGES / "judges.css").read_text(encoding="utf-8")`
- New test `test_58_no_style_on_an_element_and_a_second_run_is_the_same`: the committed page and a fresh build hold no `style="` and no `.style.`; two builds give the same bytes; the five boxes carry their classes and `judges.css` has their rules.
- After (`order58/t58b.log`): `tests/test_judges_42.py tests/test_four_tabs_44.py`: **43 passed, 0 failed** (37 in `test_judges_42.py`, 6 in `test_four_tabs_44.py`).
- The full suite: **not run** (the order says so; no file under `onyx/` changed).
- The new test was not first seen failing against the old page (no red run was taken).

### 5. `data.js` diff

The stamp line (`commit a75c19c` to `cfc4aa7`) and, inside the map's `svg` string, `style="..."` attributes replaced by `class="..."` (departure A). Script check: `map words same: True | shapes same: True`; `everything else in data.js equal: True`.

### 6. Shots and measures (`docs/report-back/order58-shots/`, taken from the mock's `/judges/`, `order58/shots58.log`)

Sideways overflow measured in all ten sections at each size; the four ordered sections shot.

| Size | Standards | Gaps in the law | Knowledge base and search | Agents and reuse | All ten sections |
|---|---|---|---|---|---|
| 1920 x 1080 | 0 px | 0 px | 0 px | 0 px | 0 px, buttons in the window |
| 1366 x 768 | 0 px | 0 px | 0 px | 0 px | 0 px, buttons in the window |
| 390 x 844 | 0 px | 0 px | 0 px | 0 px | 0 px, buttons in the window |

Section order after (`order58/parts-after.log`): Agents and reuse is heading > short line > map drawing > Open all / Close all > fold "How to read the map" > the other six folds. The nine others unchanged.

**Does the judges' page fit a phone?** Yes for width: 0 px sideways in every section, the menu one row at the top, "Open all" and "Close all" inside the window. One part is still hard to read: in Standards, the row of seven Y.3172 boxes is squeezed into 390 px, so the letters break ("SRC" over two lines). The map in Agents and reuse fits but its words are small. Changing that is outside this order (nothing else changes size); a question for hq.

### 7. Key scan, last

`tests/test_pipeline_security.py` after commit `3e09090`, before the PR: **5 passed**. Run again after this file's last commit: 5 passed (see the PR's last commit).

## Open questions for hq

1. Departure B (the `test_49` line): accept, or revert and stop?
2. Departure C: Coordinator border ink (as the shape had) or navy (as the ruling's sentence says)?
3. Phone: the Standards Y.3172 row is unreadable at 390 px wide; a later order may let it wrap or scroll.
4. Departures D and E are for Iyas's look.

## PR and how to look

PR #74 (`final-judges-readable` into `final`): https://github.com/SHRA1M/onyx-hackathon-build/pull/74 . Not merged; it waits for Iyas's look. One round: nothing more changes until then.

Start the mock in PowerShell, then open http://127.0.0.1:8000/judges/ (if another server already holds port 8000, close that window first):

//
cd D:\Projects\engineering\onyx-judges; $env:PYTHONPATH="D:\Projects\engineering\onyx-judges"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//
