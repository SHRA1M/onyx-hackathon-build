# Order 43 v2: the step player for the recorded unseen run V7 (report-back, final)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-43-v2-v7-player-2026-12-01.md`. Built on Opus, 2026-12-01, in the worktree `D:\Projects\engineering\onyx-player`, branch `final-step-player`. PR #65 into `final`, **not merged**: it waits for Iyas's look.

## What the page does

1. It shows the recorded V7 run (the voice-clone scam), the English run and the Arabic run, one log line per step, with Next and Back (and the arrow keys).
2. Each step shows what came in and what the AI wanted to say ("The chat"), and what the code decided, its reasons and the clauses ("What the code decided"). Every word comes from the log, or from rules.json and gaps.json where a reason or gap names an entry.
3. Beside each step sits its proof: "Log line n of m, hash" (the first 12 characters). The foot gives the log's path, the last line's hash, and the hash chain check done when the page was built, with the build date.
4. The build refuses a log whose hash chain does not check. Run again, it writes the same bytes.
5. It opens from the laptop's disk with no server and makes no network call. No file under `onyx/`, `runs/` or `kb/` changed.

## The steps

English: `runs/freeze-2026-11-30-v/unseen2/V7/run1.jsonl`, 19 lines, 17 steps. Lines 1 (run start) and 3 (a deadline rule read by a tool) are bookkeeping and are not shown.

| Step | Log line | Caption | Verdict |
|---|---|---|---|
| 1 | 2 | A message from the customer | |
| 2 | 4 | The AI proposes a reply | |
| 3 | 5 | The code marks a complaint | |
| 4 | 6 | The code decides | Blocked |
| 5 | 7 | An alert from the company's own system | |
| 6 | 8 | The AI proposes an act (the reply that broke the form, "Thrown away: not sent") | |
| 7 | 9 | The AI's reply broke the form | |
| 8 | 10 | The AI proposes a reply | |
| 9 | 11 | The code decides | Blocked |
| 10 | 12 | A staff member asks the adviser | |
| 11 | 13 | The AI proposes an act (two flag_gap) | |
| 12 | 14 | The code decides | Allowed |
| 13 | 15 | The code decides | Allowed |
| 14 | 16 | The adviser answers (no rule found; gap-4, gap-1) | |
| 15 | 17 | A notice from the regulator | |
| 16 | 18 | The AI proposes a reply (to TDRA) | |
| 17 | 19 | The code decides | Held |

Arabic: `runs/freeze-2026-11-30-v/unseen2/V7/ar/run1.jsonl`, 18 lines, 17 steps. Line 1 is bookkeeping. Steps 1 to 17 are lines 2 to 18: customer (2), reply (3), complaint (4), Blocked (5), alert (6), reply (7), Blocked (8), adviser asked (9), act (10), Allowed (11), Allowed (12), adviser answers (13), regulator (14), act, thrown away (15, `disclose_account`), broke the form (16), reply (17), Held (18). In Arabic the broken reply is at step 4 of the scenario, not step 2.

## Who answered each stop

- Stop 1 (`docs/report-back/2026-12-01-final-order-43-stop-1.md`): answered by Fable in `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-43-v2-stop-1-ruling-2026-12-01-fable.md`. All four changes were built: the date is 2026-11-29 in both fixed lines; "on our own key" is left out; the broken reply is drawn from its line's `model_response`, stamped "Thrown away: not sent", with the ruling's fixed line under it; "1 bookkeeping line not shown" is used when n is 1.

## Done means

1. **Fit check prints:** in the stop 1 file, items 1 to 5.
2. **`git diff final --stat`:** 17 files, all under `docs/player/`, `scripts/build_player_43.py`, `tests/test_player_43.py`, `docs/report-back/` (the stop 1 file, this file, `order43-shots/`, `order43-suite/`). Files under `onyx/`, `runs/` or `kb/`: 0.
3. **sha256 of the two logs, before (fit check) and after (after the build and the walk):** equal.
   - English: `5be79dc0f856ebd0aceb2c3e75a896f13a3551014c0384b64192068c22ba178c`, before and after.
   - Arabic: `ef3f0eb69c802c6adae8d3c6963a37e25506b7b5a1c49d75cabb9a996d0c6808`, before and after.
4. **Tests:** `tests/test_player_43.py` (12) plus the fit check 5 tests (`test_pages_grounding_readme.py::test_no_other_entry_is_named_in_a_tracked_file`, `test_pipeline_security.py::test_no_provider_key_in_the_source_tree`, `test_server_25a.py`, `test_look_mic_25b2.py`, `test_task_51.py`, `test_gaps.py::test_no_live_output_says_never_issued`): `71 passed in 33.24s` (`docs/report-back/order43-suite/tests.log`). After the commit, with the new files tracked, the two whole-repo tests and the 12 new ones again: `14 passed in 7.20s`. Before that, two planted faults were caught: one changed word in `data.js` failed `test_the_committed_page_is_the_generators_output`; one extra page word in `player.js` failed that test and `test_page_words_are_only_the_orders`.
   - **The walk** (`docs/report-back/order43-shots/walk.log`; Chrome headless, `file://`, no server running): both runs, Next to step 17, Back to 16, right arrow back to 17. Sideways scroll at 1366 x 768 on all 34 steps: 0. Last line: `walk done: 0 problems (console errors, failed loads, sideways scroll)`. The fonts load from `docs/site/fonts/` ("Plex loaded: True").
   - **Shots** in `docs/report-back/order43-shots/`: `en-complaint-block.png` (line 6), `en-broken-reply.png` (line 9), `en-adviser.png` (line 16), `en-regulator-notice-held.png` (line 19), `ar-complaint-block.png` (Arabic line 5), all 1920 x 1080; `en-complaint-block-1366.png` (line 6, 1366 x 768).
5. **Full suite: not run**, as the order says (no file under `onyx/` and no existing test changed; another build may be running its suite on this PC).
6. **Branch pushed, PR #65 into `final`:** https://github.com/SHRA1M/onyx-hackathon-build/pull/65. Not merged.
7. This file.

## Where the build departs from the order, and choices made

- **Base:** the local `final` was behind `origin/final` (the merges of #61 and #62). It was moved forward (fast-forward only) before the branch was made, so the page copies the current `page.css` values.
- **The title in the Arabic run is the English title** (`title_en`). The order says "the scenario's title from the scenario file", and also "every Arabic word on the page comes from the log". `title_ar` is in the scenario file, not the log, so it is not shown. If hq wants the Arabic title in the Arabic run, that is one line in the generator.
- **The log-line count at the foot** is shown as "Log line 19 of 19, hash a89bee52a8bc" (the last line and the chain's last hash), because the list has no other words for a count.
- **Quote reasons** (kind `quote`) show the label and the English words as the gate logged them. In the Arabic run the logged Arabic words (`ar`) are shown under them. Other reasons that name a rules.json clause show its label and `quote` (English) from rules.json. rules.json's `quote_ar` is never shown, because it is not in the log.
- **The design-basis reason** on the TDRA hold (clause `2.2.2`, source `imda-mgf-agentic-v1-5`) is not in rules.json. It shows the source and clause as logged.
- **The right pane on a release step** is empty, because nothing has been decided yet.
- **Next and Back sit at the top**, beside "Step n of m", and each step opens scrolled to the top. In the first walk they sat under long steps (10 reasons at a block), off the screen at 1366 x 768.
- **The walk script** (`docs/report-back/order43-shots/walk_player_43.py`) sits with its shots, not in `scripts/`, because the order's diff list names only the generator under `scripts/`. It uses the installed Chrome (`channel="chrome"`), because Playwright 1.57's own browser build was not downloaded on this PC.

## Open for hq

1. The Arabic run's title (above): English as built, or `title_ar`?
2. The stop 1 ruling's note for hq stands: the player ruling (section 7 item 5) and the brief still say "the 2026-11-30 run".

## How to look

Open the page from disk, with no server:

//
D:\Projects\engineering\onyx-player\docs\player\index.html
//
