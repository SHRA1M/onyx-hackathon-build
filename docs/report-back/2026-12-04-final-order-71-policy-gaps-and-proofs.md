# Report-back: final order 71, one "Policy gaps" section and every proof one click away (2026-12-04)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-71-policy-gaps-page-and-clickable-proofs-2026-12-04.md`. Built on Opus, worktree `D:\Projects\engineering\onyx-judges`, branch `final-policy-gaps-and-proofs` cut from `origin/final` = `fc6ba66`. No model call, USD 0.

## What changed, in five plain lines

1. The Evidence page has 9 sections, not 10: "Foreign rules" and "Gaps in the law" are one section, "Policy gaps and foreign rules", with three folds (the gaps, the foreign rules, Singapore's framework and two EU laws).
2. Each gap now says in plain words what is missing, who it touches, who can close it, and where our tests show it; that last cell is a link that opens the recorded test chat at that step.
3. Every "Where to see it" in the frameworks table, the S1 to S5 story names, the Readiness rows and the four ITU standards now carry a link or a "See the code" button; the long reading notes sit behind small buttons.
4. The recorded test chats are served by Mizan itself at `/replay/` (no GitHub), and a link like `/replay/#S2-3` opens story S2 at step 3, on a PC and on a phone. A new fold shows what happens when the AI stops answering.
5. The fingerprint line no longer says "matches" for files nobody checks: it says what the fingerprint is of, and links the standard on ITU's site.

## Who answered each stop

- One question in the build window, answered by Iyas (2026-12-04): on a phone, the replay's pinned header (title, notes, five story cards, about 800 px tall) covered the whole window, so `/replay/#S2-3` showed only the cards. This was already so before this order (same style in `docs/site/runs.html`). Iyas: "Fix it now". Done in the served copy only: on a phone the header is not pinned (`SERVED_CSS`, `onyx/replay_viewer.py`), and on every screen the named step lands just under the header (shared script, `place()`).
- No other stop. Fit check item 4: line 110 of hq's `mizan-background.md` still holds the sentence the generator copies from it ("demo day starts the server with `--chat-usd 10 ...`"); order 55's build rule itself now sits on line 115. Not a stop, because the copy the build checks did not move.

## Done means, with output

**1. Fit check (printed before any edit).**
1. `origin/final` = `fc6ba66`. `git status`: one untracked file, `.tmpd.js`, 0 bytes, left from an earlier session; not touched, not committed.
2. 96 texts read from "The words" by line (M1 line 115 to `where:candidate-arabic-records` line 353); none holds a `FORBIDDEN` phrase.
3. `CSS` (2809 chars), `CHAT_CSS` (4743), `JS` (3820): no `url(`, no `@import`, no `fetch(`; the script does not read `events`.
4. See "Who answered each stop".
5. Sections today with ids: standards, errors, law, foreign, gaps, limits, figures, security, kb, agents; fold "Unseen stories" in errors; pages `/customer`, `/staff`, `/adviser`, `/mizan` in `STATIC`. The replay holds S1 (6 steps), S2 (6), S3 (5), S4 (5), S5 (6), `model-down-S2`, `whatif-S2-gap-1`: every step the words name exists.

**2. Step 2 and 3.** The rebuild changed exactly `docs/replay/index.html`, `docs/site/runs.html`, `docs/site/modeldown.html`, and wrote the three new files `docs/replay/served/index.html` (531,458 bytes; the one-file page is 1,490,708), `replay.css`, `replay.js`. The served page: 0 `<style>`, 0 inline `<script>`, 0 `style="`, 0 `on...=`, no events block, no `.md` link, no verify link, no `../` link; flagged gaps link `/judges/#gap-N`. On the mock: `/replay/`, `/replay/replay.css`, `/replay/replay.js` answer 200 with `text/html`, `text/css`, `text/javascript` (each `; charset=utf-8`) and every security header; header line `content-security-policy: default-src 'self'; frame-ancestors 'none'` (unchanged); `/replay` answers 301 to `/replay/`; with a site passcode all four answer 401 without the door (`tests/test_proofs_71.py`, test 1). `RUNS_LINK = "/replay/"`. Order 55's rule: `onyx/server.py` moved four quoted lines from 173-176 to 179-182; the generator now cites 179-182; `docs/judges/` rebuilt.

**3. `git diff origin/final --stat`** (commit `79d4097`): `CHANGELOG.md`, `docs/judges/` (data.js, judges.css, judges.js), `docs/replay/index.html`, `docs/replay/served/` (3 new), `docs/site/runs.html`, `docs/site/modeldown.html`, `onyx/replay_viewer.py`, `onyx/server.py`, `scripts/build_judges_42.py`, `tests/test_judges_42.py`, `tests/test_fit_screens_65.py`, `tests/test_proofs_71.py`, `docs/report-back/order71/` (scripts and outputs), `docs/report-back/order71-shots/` (14 shots), this report-back. Not changed: `docs/report.md`, `docs/gaps.md`, `docs/annex.md`, `README.md`, `onyx/data/gaps.json`.

**4. Copy check:** `[check] copied texts: 733, not found: 0`; `[check] paths named: missing 0`; 9 of 9 order 68 quotes found. Step 5 B, renamed places (one only): Standards, dimension 10, last cell (order 64's W64[54]): `... See the section "Gaps in the law". (PP-1, SINK-1)` becomes `... See the section "Policy gaps and foreign rules". (PP-1, SINK-1)`. Order 70's W54 (it names `docs/gaps.md`) not touched. The build's targets line: 64 links, 33 distinct: `#agents, #figures, #fold-errors-0, #gaps, #law, #limits, #security, /adviser, /customer, /replay/, /replay/#S1` ... `/replay/#model-down-S2, /staff`, plus the manifest web addresses.

**5. Tests** (`docs/report-back/order71/tests-71.md`, each file alone on `79d4097`): test_judges_42 56 passed; test_four_tabs_44 6; test_fit_screens_65 9; test_replay_viewer 11; test_task_56e 7; test_task_56c 12; test_site 22; test_modeldown 9; test_report 75; test_gaps 98 passed, 2 skipped; test_server_25a 24; test_look_mic_25b2 5; test_site_passcode_41 15; test_icon_landing_69 14; test_cli 15; test_proofs_71 10. **0 failed.** The full suite was not run (the order does not ask it).
- Browser test lines: `1920x1080: more, code, fold, gap row, replay S2-3 Prev/Next, model-down Next: shown; replay sideways 0 px; console errors and warnings: 0` and the same for `390x844`. It also checks the named step sits in the window under the header.
- Step 5 E: the count is **22** (expected 22), list in `docs/report-back/order71/tables-22.md` (Standards 3, Error scenarios 3 with the AI-off table, The law followed 4, Policy gaps 4 with the Kind table, Figures 1, Security 1, Knowledge base 2, Agents 4). `tests/test_fit_screens_65.py:404` now says 22.
- Test edits (each old and new in `docs/report-back/order71/test-edits-71.md`): the menu and break (5); the section list (`SECTIONS["foreign"]` read from the merged section, 9 places; the fit-screens view count 9 + 10 becomes 9 + 9); the old two sections' short lines; block order and fold names of the merged section (orders 42b, 68); column names (G2, F2, H3); rows 7 and 8's mark (D1); W64[54]'s section name; W67's Gaps lines and W70's W42 left out of the "every word" lists; the frameworks table's `links` as a list; and the fold-size line of test 70 (E1 and the AI-off fold). `_undo_71` sits under `_undo_70`; both history tests (67, 70) pass with the old `foreign` and `gaps` sections and the new section left out of both sides. No other test line was edited. Order 49's script pin (`b.links.rows[ri].forEach`) holds without an edit: the old line is kept for the one-column form.

**6.** The AI-off part steps with Prev and Next in the served copy (the step-by-step part from `Viewer.modeldown()`): **no fallback taken.** Row 13 got its link: the served replay shows "model `claude-sonnet-5-5`" in the S1 run's first lines (side panel; seen in shot 6 at 1920).

**7. Shots** (`docs/report-back/order71-shots/`, script `docs/report-back/order71/shots71.py`, prints `shots71-out.md`; mock on a free port, not 8000): `1-gaps-fold1-more`, `2-gaps-fold2`, `3-gaps-fold3`, `4-ai-off` (with its "more" open), `5-dimensions`, `6-replay-S2-3`, `7-replay-model-down`, each at `1920x1080` and `390x844`. Sideways overflow: page 0 px, body 0 px, pane 0 px for all 14; console errors and warnings 0.

**8. Key scan:** see the end of this file (run after the last commit, before the push).

**9. PR:** see the end of this file. Not merged; it waits for Iyas's look.

## Decisions taken in the build (the order left them open)

- Fold 3, column 5: the words stay whole. The phrase is the link; "File:" or "Files:" stays as words, and each named file is a button "See the code: <path>" after it.
- Two links in one cell (D3, D6, gap-4) sit on two lines; the words and the links of a cell are split by a line break, no new words.
- A code button shows the path (with `:line` when a line is named) and the copied lines, each with its line number.
- The served replay keeps its picker button for model-down; the section behind it is the step-by-step one.
- The served replay's side line "to check a run's log chain yourself: verify" loses its link and those words (the line ends after "where the file is on disk").

## Open questions for hq

1. The replay's top line still says "To check a run yourself, use Verify." (`replay_viewer.TOP`), but the served copy has no Verify button (the order: "no verify link"). On `/replay/` the line points to nothing. Word change for hq.
2. Owed by ruling 12: "text" in the other sections (the law section's column "How sure we are of the text" and about ten more).
3. Inferred by Fable, for Iyas's eye: "Who it touches" for gap-8 and candidate-arabic-records.
4. The phone fix is in the served copy only; `docs/site/runs.html` (no longer served by Mizan) keeps the pinned header.

## Key scan and PR

- Key scan `tests/test_pipeline_security.py` after the last build commit (`78c57fc`), before the push: `5 passed in 17.20s`. Run again after this line's commit, before its push (see the PR's last commit).
- PR #89 into `final`: https://github.com/SHRA1M/onyx-hackathon-build/pull/89. Not merged; it waits for Iyas's look.

## Start the mock and look

Start the mock in PowerShell, then open http://127.0.0.1:8000/judges/ (if another server already holds port 8000, close that window first):

//
cd D:\Projects\engineering\onyx-judges; $env:PYTHONPATH="D:\Projects\engineering\onyx-judges"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//
