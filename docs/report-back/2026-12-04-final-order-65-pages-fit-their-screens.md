# Report-back: final order 65, every page fits its screen (2026-12-04)

**Final.** Built in two sessions on 2026-12-04. The first did steps 1 to 5 and the PC pixel check, then stopped at the 35% context rule. The second did step 6 (shots), the key scan, the merge of `origin/final`, the push and PR #80.

## What changed, in five plain lines

1. `/mizan` on a PC: the drawing grows to fill the first view (1640 px wide at 1920 x 1080, was 1100). The text under it is in three columns at 1600 px and wider, and two at 1280 to 1599 px.
2. `/mizan` on a phone: a second, upright drawing with the same 23 labels and five arrows. Its smallest label is 14.2 px at 390 wide (was about 5 px).
3. Every page on a phone: text is 17 px (was 20). The bar and every button are at least 40 px tall. "Start the chat" stays at the foot of the window. The chat's conversation gets 460 px of 844.
4. Evidence on a phone: each table row is one block, with each cell under its column's name. The map is 900 px wide in a box you slide sideways, with one new line above it: "Swipe sideways to see the whole drawing."
5. PC pages: the 10 before and after shots are equal pixel for pixel, except the Evidence stamp line.

## Branch

`final-fit-screens`. PR #79 was **not** merged into `final` when the build started, so the branch was cut from `origin/final-mizan-page` (a731c5a), as the order says. Commits: 5002fcf (step 2), 7074602 (step 3), 2cd75a9 (step 4), 3aaa431 (Evidence page rebuilt once), 4457638 (interim report-back), 51b2881 (merge of `origin/final`), 670d9ad (step 6 shots), then this report-back.

**PR #80** into `final`: https://github.com/SHRA1M/onyx-hackathon-build/pull/80. Its first line says it was cut from `final-mizan-page`. **Not merged.**

## Done means: what was run

1. **Fit check:**
   - (1) `origin/final` is 92d55a9. PR #79 is OPEN and not in it. The start is a731c5a.
   - (2) Seven test files read the changed files: `test_four_tabs_44`, `test_judges_42`, `test_look_mic_25b2`, `test_mizan_page_62`, `test_server_25a`, `test_site_passcode_41`, `test_staff_adviser_layout_57`. Ten more drive the pages in a browser (listed under point 4). The pins:
     - `test_mizan_page_62.py:80`: the arrowhead ids.
     - `test_mizan_page_62.py:101-104`: one drawing, 23 labels.
     - `test_four_tabs_44.py:153-155`: the bar's rules are copied word for word into the Evidence stylesheet. They were kept identical.
   - (3) Ten before shots: at 1920 x 1080 and 1366 x 768, the cards, Maryam's chat, staff with a case open, the adviser desk after one answer and Evidence top. They are saved outside the repo. Two runs gave equal pixels after the chat's scroll was pinned to its end.
   - (4) The tables come from `table()` at `scripts/build_judges_42.py:392` and the renderer's table branch (`rules()` for Foreign rules). The map comes from `map_svg()` and the renderer's `drawing()`. There are 23 tables; 19 have three columns or more.
   - (5) In `chat.js:193-194`, a click with a mouse count only marks the card. Enter or Space (a click with no mouse count) and a double click start the chat. A tap is a click with a mouse count, so it marks; "Start the chat" starts. No script was changed.
2. **Diff and hashes.** `git diff a731c5a --stat`, 11 files:
   - Under `onyx/`, only `pages/page.css` and `pages/mizan.html` changed.
   - The rest: the generator and `docs/judges/`, the two walk scripts, the new shot script, the new test and the order 62 test.
   - First 16 sha256 characters, start against now, all equal: `server.py` 3dfb1443faa37ee3, `live.py` c66a94b307908b57, `gate.py` 46eb0da7a08d695a. For `onyx/data` and `onyx/agents` the git tree listing hashes are equal (65b2adbd251807fd, 8afd669fa452fed3).
3. **New test file:** 9 passed. The nine prints are in `docs/report-back/order65/test65-prints.md`.
4. **Affected test files** (all run with Playwright, none skipped): **210 passed, 0 failed, 0 skipped**.
   - Part A, 113 passed: 44, 42, 25b2, 62, 25a, 41, 57 and 65.
   - Part B, 97 passed: 40, 40c, 63, 48, 56, 34, `test_site`, 61, 56e, 25b1.
   - Test edits: only `test_mizan_page_62.py` tests 2 and 4. Old and new are in `docs/report-back/order65/test-edits-62.diff`.
5. **Evidence page rebuilt once,** on 2cd75a9: `[check] copied texts: 478, not found: 0` (477 before, plus the hint line); `paths named: missing 0`. The `docs/judges/` diff holds `judges.css` (the bar rule and the phone block), `judges.js` (the renderer: column names on the cells, the "cols" class, the map's frame and hint), and `data.js` (the stamp line and `map_hint`). No figure or source text changed.
6. **PC pixel check** (`docs/report-back/order65/pc-compare.md`): 8 of 10 shots are equal. The 2 Evidence shots differ in one 71 x 12 px strip, the stamp line. A first after-run showed 34 px at the chat bubbles' corners, off by 1 colour level in 255. A second run was equal: this is smoothing noise, not layout.
7. **Shots** (step 6), 18 in `docs/report-back/order65-shots/`, taken on the mock (no model call, no spend) by `scripts/shots_fit_screens_65.py --mode phone`, logs outside the repo. Each line gives the window, sideways scroll and page height. **None scrolls sideways** (0 px in all 18). Console errors: 2, both the known ones (favicon 404, `/staff/api/me` 401); other 0.
   - `/mizan` top and bottom at 1920 x 1080, 1920 x 945, 1366 x 768, 390 x 844, 360 x 740: `mizan-top-<size>.png`, `mizan-bottom-<size>.png`.
   - At 390 x 844: `cards-top`, `cards-end`, `chat-en`, `chat-ar`, `staff-case-open`, `adviser-answer`, `evidence-table`, `evidence-map` (each `-390x844.png`).
   - One script fix: the first run stopped at the Arabic chat. A tab keeps its open chat, so a second chat in the same tab found the cards hidden. The Arabic chat now gets its own tab (`scripts/shots_fit_screens_65.py`, in 670d9ad). No page file changed.
8. **Key scan** `tests/test_pipeline_security.py` on 670d9ad, after the last code commit, before the PR: **5 passed in 28.01s**. This report-back commit adds only this file.
9. **Merge of `origin/final`:** it had moved to b1a4bd8 (the merge of PR #79). Merged in as 51b2881. The file tree before and after is the same (d774baed), so no test was rerun. Pushed with `git push origin final-fit-screens:final-fit-screens`. **PR #80** into `final`, not merged. The CHANGELOG line was written in the first session.
10. **This file:** final.

## Departures and decisions (no stop was needed)

1. **Start strip:** two rows, the language on one and "Start the chat" across the full width under it. The three items cannot share one row at 390 px. The strip measures 96 px, exactly the limit.
2. **Buttons:** to reach 40 px, every button on a phone has a 40 px floor. On the Evidence page, the fold buttons and "Open all" / "Close all" have it too. This is the smallest rule that passes 4F and test 9; the staff page needed nothing else.
3. **Upright drawing:**
   - Lines of a two-line label are 26 apart (22 on the wide drawing). At 22 apart their text boxes touched.
   - The "4" on arrow 4's second leg sits beside the leg's last stretch near the customers. On the leg itself, it was 1.9 px from the line.
   - Arrow 3 runs in the lane right of the Sahab box, and its "3" sits by its start.
4. **The base size** is set by the `html` rule: 106.25%, which is 17 px.

## Stops

None asked. No word was added except the swipe line. No Arabic was written.

## For Iyas's look

PC start line (mock, no spend):

//
cd D:\Projects\engineering\onyx-pages; $env:PYTHONPATH="D:\Projects\engineering\onyx-pages"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//

Then open http://127.0.0.1:8000/mizan.

**iPhone:** this cannot be done from this worktree as it stands. The server listens to other devices only with `--public`, and `--public` refuses to start without `ONYX_SITE_PASSCODE`, which this worktree's `.env` does not hold. Once he adds it, the iPhone address on the same Wi-Fi is http://192.168.100.18:8000/mizan, with `--public` added to the line above.
