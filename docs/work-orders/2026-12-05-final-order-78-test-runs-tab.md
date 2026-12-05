# Final order 78: a "Test runs" tab on the site (Fable, 2026-12-05)

Iyas (2026-12-05): a judge may say "show me a test run with the TDRA agent". The recorded test stories are on the site at `/replay/`, but no tab leads there and the replay page has no tab bar to come back by. Slide 12 of the deck already says "Site: the Test runs tab".

**Read for it (Fable):** `test-runs-tab-read-2026-12-05-opus.md` (how the bar, the door and `/replay/` are built, on `origin/final` at `42b0945`); orders 74 to 76 by title; the background. **Not read:** the code itself. Nothing was run. No research round: nothing failed; this adds a link and a bar to pages that work.

What the best web builder would refuse: a tab that leads to a page with no way back.

## The task (Opus, one task)

Repo `D:\Projects\engineering\onyx-hackathon-build`, a work branch `final-test-runs-tab` cut from `origin/final`. Copy in what every build window copies (background, "Standing rules for builds").

1. **The bar gains one link, on every page.** New bar, left to right: Mizan (the name link), Customer, Staff, Adviser desk, **Test runs**, Evidence. "Test runs" goes to `/replay/`. Change the fixed bar in `onyx/pages/mizan.html`, `customer.html`, `staff.html`, `adviser.html`, and the bar text inside `scripts/build_judges_42.py` (the helper names line 2257), then rebuild `docs/judges/`.
2. **The replay page gets the same bar,** at the very top, above its own header, with "Test runs" marked as the open page (`aria-current="page"`). The served template already has a `{nav}` slot and is rendered with `nav=""` (`onyx/replay_viewer.py`, the helper names lines 740, 799, 874): pass the bar there. The bar's style rules are copied into `docs/replay/served/replay.css` the way they are copied into `docs/judges/judges.css`. Rebuild the served replay files with the repo's own command (`python -m onyx replay-page --html`). The offline copy of the replay page (not the served one) is not given the bar.
3. **No new server address.** `/replay/` is already served. If the build finds it must add or move lines in `onyx/server.py` or `onyx/live.py` after all, order 55's line-number rule applies: move the generator's line numbers, words unchanged, rebuild `docs/judges/`, stamp line only.
4. **The bar stays English and left to right** in both languages, as it is today. No Arabic is added.
5. **Tests.** Update the tests that pin the bar to the six links (`tests/test_four_tabs_44.py`, `tests/test_mizan_page_62.py`, `tests/test_icon_landing_69.py`, and any other that fails for this reason only). Add `tests/test_test_runs_tab_78.py`: (a) each of the five pages and `/replay/` carries one bar with the six links in order; (b) on `/replay/` the "Test runs" link is the one marked open; (c) the bar rules in `replay.css` equal those in `page.css`; (d) `/replay/` still answers 401 without the door; (e) `/replay/#S5` and `/replay/#S3` still open their stories (reuse the way order 71's or 74's tests check it).
6. **Phone width.** The six links must fit a 360-pixel-wide screen without a sideways scroll bar on the page. If they do not fit on one row, the bar wraps to two rows; the labels are not shortened and the font is not made smaller than it is today.

## Done means (each one runs and shows output in the report-back)

1. The bar line printed from each of the six pages: identical but for the open mark.
2. The tests of the files touched, and the new test file: passed counts.
3. `python scripts/build_judges_42.py` twice: same bytes; the committed `docs/judges/` equals the output but for the stamp line.
4. A local server start and two pictures saved in `docs/report-back/`: `/replay/` at 1280 wide and at 360 wide, showing the bar. One picture of `/customer` at 360 wide.
5. Clicked, in a browser, on the local server: Test runs from `/mizan`; then Customer from `/replay/`; then Evidence, and one "Watch test story" link there. Result of each, one line.
6. Key scan last (`tests/test_pipeline_security.py`), after the last commit, before the PR.
7. PR opened into `final`. Iyas merges. The deploy is not part of this task.

## Limits

- Words: the label is exactly "Test runs". No other text on any page changes.
- The replay page's stories, steps and wording are not touched.
- No full suite (Iyas, 2026-12-03): the tests of the files touched and the key scan.
- Seven layers (`_reference/llm-agents.md`): this order sends no text to a model and changes no prompt, tool, gate, identity, masking, cap or trace. All seven: unchanged, nothing shipped or deferred here.
- Nothing about competitors, the history or the old repo in any repo file.
- Time limit: this should take about 45 minutes. Progress: one line per numbered step in the report-back file as it goes.

## Stop and ask when

- The replay page cannot take the bar without changing how its own story picker or language switch look or work.
- A test fails for a reason other than the bar's list of links.
- The Evidence page's build stops on a copied line that this order did not move.

## After this order

Opus deploys (`bash deploy.sh <merge commit>` in `engineering/mizan-demo-host`), then one look on the phone. Then slide 12's line "Site: the Test runs tab" is true.
