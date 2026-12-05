# Report-back: final order 74, the replay page becomes one simple view (Opus, 2026-12-05)

Order: `docs/work-orders/2026-12-05-final-order-74-replay-page-one-simple-view.md`. Worktree `D:\Projects\engineering\onyx-replay-simple`, branch `final-replay-simple`, cut from `origin/final` at `a93209f`. Build commit `5be5889`. No model call. USD 0. Not deployed, not pushed.

## Five plain lines

1. `/replay/` now opens on seven card buttons under "Pick a story to watch it step by step." A click (or an address such as `#S1-3`) opens one story that fills the window.
2. A story view shows only: All stories, the title, English/Arabic; the test in one sentence; what happens at this step; the message; "Mizan's decision:" with its coloured word and one sentence; two closed folds; "About this run"; Previous, Step n of m, Next, Play at the bottom.
3. Every step of the six stories, both languages, fits whole at 1366 x 768 and at 1920 x 1080 (136 of 136). No message had to scroll.
4. Words on screen: S1 step 3 went from 713 to 113. But 41 of the 68 step views are still over 120, the largest 233 (S2 step 5, Arabic). The fixed frame alone (title, test sentence, fold names, buttons) is 60 to 72 words. The rest is existing text the order keeps. Listed below with the reason for each.
5. Nothing was removed: steps, law quotes and source links are the same as on `a93209f` (62, 600, 738), and all 22 replay links on the judges' pages still open their step.

## Fit check (before any change)

1. Which file writes each part: all of it is `onyx/replay_viewer.py`. The page shell (served template), the step blocks (`Viewer.step`), the step sentences (`STEP_LINES` and `CODE`, plus one added sentence for the model-down step 3 in `Viewer.modeldown`) and the decision sentences (`answer_line`) are all there. `docs/replay/served/replay.js` and `replay.css` are built from strings in that file, not edited by hand. `onyx/replay_page.py` only writes the markdown pages `docs/replay/S1.md` to `S5.md` and holds the build command; it was not changed.
2. `docs/replay/served/index.html` is built by `uv run python -m onyx replay-page --html` (it writes `docs/replay/index.html` and the three files in `docs/replay/served/`).
3. Tests that read the replay page: `test_replay_viewer.py`, `test_task_56c.py`, `test_task_56e.py`, `test_proofs_71.py` (order 71), `test_modeldown.py`, `test_pages_grounding_readme.py`, `test_task_54.py`, `test_whatif.py`, `test_report.py`, `test_task_45.py`, `test_task_51.py`, `test_task_53.py`, `test_gaps.py`, `test_judges_42.py` (orders 42 and 70), `test_figures.py`, `test_site.py`, `test_judges_link_50.py`. Order 56c's test is `test_task_56c.py`, 56e's is `test_task_56e.py`.

## What was built, and where it differs from the order

- The served page has its own template, script (`SERVED_JS`) and style (`SERVED_CSS`). The one-file page `docs/replay/index.html` and the old site pages keep their old layout and script.
- The step sentence words (D) and the decision sentences (E) changed where they are written, so they also changed on the pages that share that code: `docs/replay/index.html`, `docs/site/runs.html` and `docs/site/modeldown.html` (the old GitHub Pages site, which the server does not send). These were rebuilt (`python -m onyx site`): only those two site pages changed. **Departure:** these three files are not in the order's file list.
- Model-down step 3's added sentence wrote the coordinator in lower case ("the coordinator (plain code) writes a hand-over"). It now says "Mizan's code writes a hand-over", the same change as D.
- Act names on a step with more than one decision: **both** kinds occur. Plain names from `onyx/data/page_text.json` (`case_act_*`): "change or cancel a service" (15), "send a reply" (6), "sell a bundle" (1), "show account information" (1). No plain name in the repo, so the code name in small grey: `flag_gap` (16), `route` (3), `receive_objection` (2), `request_human_review` (2). `why.py` has no act names.
- The model-down story has no gates-off run (order Task 56e item 7 chose that), so its 6 steps carry the first fold only. The other 56 steps carry both folds.
- The line "Step 3 of 6: from coordinator to care" and "no gate event" were moved into the first fold, not deleted.
- The what-if story: the test sentence on top, its existing text under it, and it may scroll. The fit check does not cover it.
- The `p` key: on the cards it opens S1 and starts Play (as before); in a story it starts or stops Play. Escape and All stories go back to the cards and clear the address ending.
- Tests changed: `tests/test_task_56e.py` (the decision sentence no longer depends on the number of laws; it now checks the one sentence) and `tests/test_proofs_71.py` (the served script is now `SERVED_JS`, and the forbidden-words check reads it and `SERVED_CSS`).

## Done means: outputs

### 1. `tests/test_replay_simple_74.py` (log `docs/report-back/order74/test-74.log`)

```
test lines on the page: 7
decision sentences: 87, kinds: ['No checked law was quoted word for word, so the code did not allow it.', 'The checks passed, so this went ahead.', 'The code did not let this go ahead alone. A staff member must decide.', 'The code stopped this.']
step sentences: 62
cards: ['S1', 'S2', 'S3', 'S4', 'S5', 'whatif-S2-gap-1', 'model-down-S2']
steps by number of folds: {2: 56, 1: 6}
before (a93209f): {'steps': 62, 'quotes': 600, 'source links': 738}
now: {'steps': 62, 'quotes': 600, 'source links': 738}
About folds: 6
7 passed in 0.17s
```

### 2. Words on screen (`docs/report-back/order74/replay_fit_74.py`, log `fit-run-3.log`)

Every fold closed. Counted with the browser's visible text. Run 2 and run 3 gave the same numbers.

```
largest: 233 words, S2 step 5 ar 1366x768 (target 120 or fewer)
over 120: 41
```

S1 step 3 (English) is 113 (was 713). The 41 over 120, with each part's words. "sentence" = the step sentence plus the team note where the step has one; "message" = the message bubble; "decisions" = the decision lines and the hand-over heading; "rest" = the fixed frame (title row, test sentence, fold names, About, bottom row). Every part is text the order keeps. The reason is the same for all 41: the frame is 60 to 72 words, so a step has 48 to 60 words left for its own sentence, message and decisions.

```
S1 step 6 en: 194 ({'sentence': 45, 'message': 49, 'decisions': 37, 'rest': 63})
S1 step 2 ar: 128 ({'sentence': 13, 'message': 15, 'decisions': 37, 'rest': 63})
S1 step 6 ar: 188 ({'sentence': 45, 'message': 43, 'decisions': 37, 'rest': 63})
S2 step 1 en: 126 ({'sentence': 31, 'message': 22, 'decisions': 10, 'rest': 63})
S2 step 3 en: 133 ({'sentence': 23, 'message': 21, 'decisions': 26, 'rest': 63})
S2 step 4 en: 140 ({'sentence': 28, 'message': 28, 'decisions': 21, 'rest': 63})
S2 step 5 en: 184 ({'sentence': 50, 'message': 27, 'decisions': 44, 'rest': 63})
S2 step 1 ar: 129 ({'sentence': 31, 'message': 25, 'decisions': 10, 'rest': 63})
S2 step 4 ar: 130 ({'sentence': 28, 'message': 29, 'decisions': 10, 'rest': 63})
S2 step 5 ar: 233 ({'sentence': 50, 'message': 35, 'decisions': 85, 'rest': 63})
S3 step 2 en: 155 ({'sentence': 27, 'message': 37, 'decisions': 21, 'rest': 70})
S3 step 3 en: 187 ({'sentence': 47, 'message': 49, 'decisions': 21, 'rest': 70})
S3 step 4 en: 129 ({'sentence': 22, 'message': 27, 'decisions': 10, 'rest': 70})
S3 step 5 en: 126 ({'sentence': 16, 'message': 19, 'decisions': 21, 'rest': 70})
S3 step 2 ar: 141 ({'sentence': 27, 'message': 34, 'decisions': 10, 'rest': 70})
S3 step 3 ar: 190 ({'sentence': 47, 'message': 42, 'decisions': 31, 'rest': 70})
S3 step 4 ar: 128 ({'sentence': 22, 'message': 26, 'decisions': 10, 'rest': 70})
S3 step 5 ar: 122 ({'sentence': 16, 'message': 15, 'decisions': 21, 'rest': 70})
S4 step 1 en: 163 ({'sentence': 24, 'message': 29, 'decisions': 38, 'rest': 72})
S4 step 2 en: 124 ({'sentence': 19, 'message': 12, 'decisions': 21, 'rest': 72})
S4 step 3 en: 125 ({'sentence': 22, 'message': 21, 'decisions': 10, 'rest': 72})
S4 step 4 en: 147 ({'sentence': 26, 'message': 27, 'decisions': 22, 'rest': 72})
S4 step 5 en: 194 ({'sentence': 45, 'message': 29, 'decisions': 48, 'rest': 72})
S4 step 1 ar: 133 ({'sentence': 24, 'message': 27, 'decisions': 10, 'rest': 72})
S4 step 2 ar: 122 ({'sentence': 19, 'message': 11, 'decisions': 20, 'rest': 72})
S4 step 4 ar: 141 ({'sentence': 26, 'message': 21, 'decisions': 22, 'rest': 72})
S4 step 5 ar: 189 ({'sentence': 45, 'message': 25, 'decisions': 47, 'rest': 72})
S5 step 3 en: 148 ({'sentence': 22, 'message': 16, 'decisions': 38, 'rest': 72})
S5 step 4 en: 191 ({'sentence': 47, 'message': 25, 'decisions': 47, 'rest': 72})
S5 step 5 en: 181 ({'sentence': 28, 'message': 29, 'decisions': 52, 'rest': 72})
S5 step 3 ar: 130 ({'sentence': 22, 'message': 11, 'decisions': 25, 'rest': 72})
S5 step 4 ar: 177 ({'sentence': 47, 'message': 21, 'decisions': 37, 'rest': 72})
S5 step 5 ar: 155 ({'sentence': 28, 'message': 25, 'decisions': 30, 'rest': 72})
model-down-S2 step 1 en: 123 ({'sentence': 31, 'message': 22, 'decisions': 10, 'rest': 60})
model-down-S2 step 3 en: 144 ({'sentence': 42, 'message': 21, 'decisions': 21, 'rest': 60})
model-down-S2 step 4 en: 137 ({'sentence': 28, 'message': 28, 'decisions': 21, 'rest': 60})
model-down-S2 step 5 en: 181 ({'sentence': 50, 'message': 27, 'decisions': 44, 'rest': 60})
model-down-S2 step 1 ar: 123 (same run as English: the model-down story has no Arabic run)
model-down-S2 step 3 ar: 144 (same)
model-down-S2 step 4 ar: 137 (same)
model-down-S2 step 5 ar: 181 (same)
```

Per step, both sizes (same counts at both; "!" would mark a step that does not fit, "s" a bubble that scrolls; none):

```
S1: en1:120 en2:105 en3:113 en4:80 en5:95 en6:194 ar1:115 ar2:128 ar3:110 ar4:80 ar5:95 ar6:188
S2: en1:126 en2:105 en3:133 en4:140 en5:184 en6:108 ar1:129 ar2:105 ar3:118 ar4:130 ar5:233 ar6:120
S3: en1:120 en2:155 en3:187 en4:129 en5:126 ar1:116 ar2:141 ar3:190 ar4:128 ar5:122
S4: en1:163 en2:124 en3:125 en4:147 en5:194 ar1:133 ar2:122 ar3:114 ar4:141 ar5:189
S5: en1:120 en2:116 en3:148 en4:191 en5:181 en6:118 ar1:120 ar2:112 ar3:130 ar4:177 ar5:155 ar6:113
model-down-S2: en1:123 en2:102 en3:144 en4:137 en5:181 en6:105 (ar: the same run)
```

### 3. Fit (same script, 1366 x 768 and 1920 x 1080)

The check for each step: the page is no taller or wider than the window; the step's last line sits above "About this run"; About sits above the bottom row; the bottom row ends inside the window.

```
steps checked: 136, fit: 136, do not fit: 0, bubble scrolls: 0
```

Extra checks (`docs/report-back/order74/extra_checks_74.py`, log `extra-checks.log`):

```
scripts off: steps shown 62 of 62
phone 390x844 #S1-6: bottom row bottom 844, window 844, page height 1201
key p on the cards: story open True, button 'Pause', 'Step 1 of 6'
key p again: button 'Play'
two right arrows: 'Step 3 of 6'
Escape: story open False
click S4 card: 'Step 1 of 5', title "S4: A customer's line is cut for an unpaid bill"
All stories: story open False
```

### 4. Addresses

```
address #S1-3: ['S1', '3'] ok
address #S2-3: ['S2', '3'] ok
address #S5-6: ['S5', '6'] ok
address #model-down-S2: ['model-down-S2', '1'] ok
address #whatif-S2-gap-1: ['whatif-S2-gap-1', None] ok
address #S9-1: [None, None] ok
address #nonsense: [None, None] ok
address #S1-99: ['S1', '6'] ok
judges-page replay links checked: 22, open their step: 22, wrong: []
```

The 22 are every distinct `/replay/#...` ending in `docs/judges/` (the Evidence and Policy gaps sections are on that page). They were opened against the built file, not through the server. `#S1-99` lands on the story's last step (as on `a93209f`).

### 5. Screenshots (`docs/report-back/order74-shots/`)

- `1-cards-1366x768.png`: the cards page
- `2-S1-step3-en-1366x768.png`, `2-S1-step3-en-1920x1080.png`: S1 step 3 in English, both sizes
- `3-S2-step3-ar-1366x768.png`: S2 step 3 in Arabic
- `4-S1-step3-first-fold-open-1366x768.png`: S1 step 3 with "Show the law and the reasons" open (the window as seen; the page scrolls, the bottom row stays at the bottom)
- `5-whatif-1366x768.png`: the what-if story

### 6. The tests that read the replay page (on `5be5889`, log `replay-tests-2.log`)

```
test_replay_simple_74 | 7 passed
test_replay_viewer | 11 passed
test_task_56c | 12 passed
test_task_56e | 7 passed
test_proofs_71 | 8 passed, 2 skipped
test_modeldown | 9 passed
test_pages_grounding_readme | 31 passed, 3 skipped
test_task_54 | 34 passed
test_whatif | 18 passed
test_report | 75 passed
test_task_45 | 9 passed
test_task_51 | 27 passed
test_task_53 | 100 passed
test_gaps | 85 passed, 15 skipped
test_judges_42 | 1 failed, 51 passed, 4 errors
test_figures | 10 passed
test_site | 22 passed
test_judges_link_50 | 14 passed
```

`test_judges_42`: fails the same way on untouched `a93209f` in this worktree (checked with the changes stashed: "1 failed, 51 passed, 4 errors"). The cause is `kb/sources/itu-readiness-dimensions.json: MISSING`. That file is gitignored and only in the main folder. Not caused by this order. The first run, before the two test changes, is in `replay-tests-1.log`.

### 7. `tests/test_pipeline_security.py` after the build commit

```
test_pipeline_security on 5be5889 | 5 passed in 7.61s
```

### 8. CHANGELOG

One line under 2026-12-05, "Final order 74".

## Section D: every step sentence, before and after

Full list: `docs/report-back/order74/section-d-before-after.md` (34 sentences: 28 in S1 to S5, 6 in model-down; 15 changed, 19 unchanged). The 15 changes:

- S1 step 1: "The coordinator (plain code) tells the adviser a chat has opened..." became "Mizan's code tells the law adviser a chat has opened..."
- S1 step 3: "The coordinator (plain code) tells the care agent to offer the UK roaming bundle." became "Mizan's code tells the care AI to offer the UK roaming bundle."
- S2 step 1: as S1 step 1, ending "..., for sales and for complaints."
- S2 step 4: "A staff member asks the care agent to draft a reply..." became "A staff member asks the care AI to draft a reply..."
- S2 step 5: "The coordinator (plain code) asks the adviser: after the complaint at step 3..." became "Mizan's code asks the law adviser: after the complaint at step 3..."
- S3 step 3: "The coordinator (plain code) asks the adviser: the care agent wants to send..." became "Mizan's code asks the law adviser: the care AI wants to send..."
- S3 step 4: "The coordinator (plain code) tells the care agent to draft the reply..." became "Mizan's code tells the care AI to draft the reply..."
- S4 step 2: "The coordinator (plain code) tells the care agent to send the customer a personal notice..." became "Mizan's code tells the care AI to send the customer a personal notice..."
- S4 step 5: "The coordinator (plain code) asks the adviser: by when must that review end..." became "Mizan's code asks the law adviser: by when must that review end..."
- S5 step 4: "The coordinator (plain code) asks the adviser: on a voice call..." became "Mizan's code asks the law adviser: on a voice call..."
- S5 step 5: "...asks the care agent to go ahead with the block..." became "...asks the care AI to go ahead with the block..."
- model-down steps 1, 4 and 5: the same as S2 steps 1, 4 and 5.
- model-down step 3: "...Here the AI call fails after 4 tries, and the coordinator (plain code) writes a hand-over to a staff member instead." became "...and Mizan's code writes a hand-over to a staff member instead."

## Open questions for hq

1. 41 of 68 step views are over 120 words. The frame the order asks for is 60 to 72 words by itself, and the test sentence alone is 20 to 30. Reaching 120 would mean shortening kept text (the test sentence, the step sentences, the act names on steps with many decisions, such as S2 step 5 with its many `flag_gap` lines). That is hq's call, as a new order.
2. Inside "About this run", the side column's old line still says "Play the steps by themselves, every 15 seconds: press Present on a scenario card, or key p." Present no longer exists. The order forbids new sentences, so it was kept word for word. Should hq rewrite or drop it?
3. The model-down story's steps have one fold, not two (there is no gates-off run for it). Keep it that way, or show the S2 gates-off run there?
4. The new decision sentences and step words also reached `docs/replay/index.html` (the one-file page, which still has the old layout with Present) and the old site's `runs.html` and `modeldown.html`. None of these is served. Is that wanted, or should the old pages keep the old words?
5. Four acts have no plain name in the repo (`flag_gap`, `route`, `receive_objection`, `request_human_review`), so they show their code name in small grey. hq can give them plain names in a new order.
6. Deploy: Iyas merges, then hq's Opus runs `bash deploy.sh <commit>` in `mizan-demo-host` (not part of this order).
