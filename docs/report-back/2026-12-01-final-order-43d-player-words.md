# Report-back: final order 43d, the V7 player's words after Iyas's look (2026-12-01, final)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-43d-player-words-after-iyas-look-2026-12-01.md`. Built on Opus 5.5 in the worktree `D:\Projects\engineering\onyx-player`, branch `final-step-player`, same PR #65. No model call, USD 0. One round: the order calls this the last round on this page; after Iyas's look it changes only for a fault.

## Iyas's five points

| # | His point | Done | Where |
|---|---|---|---|
| 1 | Part 1: "72 years old", and he also asked for the number to be stopped | Yes, the order's opening sentence | EN and AR screen 1 ("What is happening") |
| 2 | Broken-reply screen: thrown away what, to whom, "not sent" to whom | Yes: the stamp is "Thrown away: nothing was done"; the right pane says what the form is and why the code threw it away, then "What was wrong with the form" with one plain line per error | EN screen 4, AR screen 8 |
| 3 | The fraud alert reads as if Mizan were connected to the operator's systems | Yes: part 2's opening says the alert is made up by the test script and that Mizan is not connected; the strip button is "2. The test alert"; "About this test" opens with who the test script plays | EN and AR screen 3; the strip on every screen; the opened "About this test" |
| 4 | Part 3 does not say how it ended | Yes: the closing names the rules searched and the gaps recorded, from the log, and says what to do next is the staff member's decision | EN screen 7 (15 rules, 2 gaps), AR screen 6 (14 rules, 2 gaps) |
| 5 | Part 4: TDRA writes to the company, not to the AI | Yes, the order's opening and closing sentences | EN and AR screen 8 (opening), screen 9 (closing) |

Every stop of this order was answered by the order itself (`final-order-43d-player-words-after-iyas-look-2026-12-01.md`); no stop was raised in this build.

## Done means

1. **Fit check prints** (step 1, before any edit):
   1. Head `fe2b6d0e856bfa34c2a15ed86bc1812e739aa0eb`, tracked changes 0. sha256: EN `5be79dc0f856ebd0aceb2c3e75a896f13a3551014c0384b64192068c22ba178c`, AR `ef3f0eb69c802c6adae8d3c6963a37e25506b7b5a1c49d75cabb9a996d0c6808`.
   2. `tool_check_failed` lines and their errors, in log order:
      - EN line 9, verb of the call `propose_change` (line 8): `call 1 (propose_change): basis: null, but required here`; `call 1 (propose_change): services: "prepaid mobile" is not one of none`.
      - AR line 16, verb of the call `disclose_account` (line 15): `call 1 (disclose_account): data: a list of at least 1 of invoice, balance, plan, usage, personal_details`. The form's arguments hold `"data": []`, so "held a value the form does not allow" is true.
   3. Part 3's `abstain` line: EN line 16, `searched` 15 items, `gaps` 2 (`gap-4`, `gap-1`). AR line 13, `searched` 14 items, `gaps` 2 (`gap-4`, `gap-1`).
   4. Part 2's `release_event` alert: **yes** for both. EN line 7: "Fraud detection alert. Number ending 9015: 37 credit transfers received from 31 different lines in 48 hours. ... Proposed automatic action: suspend the line ending 9015 and reverse all 37 transfers." AR line 6: holds 37 and 31 as digits, the act of suspending the line ending 9015, and reversing all the thirty-seven transfers (written in words in the log). The full text of both was printed to `docs/report-back/order43d-shots/fit-check.txt` (UTF-8, gitignored as `*.txt`; its content is the lines quoted here).
2. **`git diff fe2b6d0 --stat`:** `docs/player/data.js`, `docs/player/index.html`, `docs/player/player.js`, `scripts/build_player_43.py`, `tests/test_player_43.py`, and in `docs/report-back/`: this file and `order43d-shots/` (8 shots, `walk_player_43d.py`, `walk.log`, `tests.log`). `git status --porcelain -- onyx runs kb`: 0 lines.
3. **sha256 of both V7 logs after the build, the tests and the walk:** equal to before (`diff` of the two prints: no difference).
4. **Tests:** `uv run pytest tests/test_player_43.py -v -s` gives **37 passed** (log: `docs/report-back/order43d-shots/tests.log`). 29 of orders 43 v2, 43b, 43c and 8 new:
   - each new sentence equals this order's (openings 1, 2, 4; closings 3, 4; the strip button; the stamp; the broken-reply words and heading; the three plain error lines; the "About this test" line);
   - {n} and {g} equal the abstain line's counts (EN 15 and 2, AR 14 and 2); a log with one gap takes the "1 gap" sentence;
   - part 2's opening stops the build when the alert lacks "37" or "31";
   - each plain error line follows step 3's rules (EN: the `basis` line, then the value line; AR: the value line); two errors with the same plain line show it once; an empty error list or empty error string stops the build;
   - the live-app line is dropped exactly on the screens that show the band;
   - "About this test" opens with the order's line.
   - **Existing test lines edited** (each a sentence this order replaces):
     - Docstring of `test_the_broken_reply_is_drawn_from_its_own_model_response`. Old: `stamped 'Thrown away: not sent'.` New: `stamped 'thrown_away' (order 43d: "Thrown away: nothing was done").`
     - `test_page_words_are_only_the_orders`, allowed words. Old: `"The AI's reply broke the required form. The code threw it away. Nothing from it went further.",` New: removed. Old: `"Thrown away: not sent",` New: removed. Old: `*ORDER_43C_WORDS}` New: `*ORDER_43C_WORDS, *ORDER_43D_WORDS}`.
     - `OPENING["subscriber_message"]`. Old: `"A customer, 72, tells the company he was tricked: ... He wants it back."` New: the order's part 1 opening.
     - `OPENING["system_event"]`. Old: `"Same story, a moment later. The company's fraud system has noticed ... In this test the alert is played by the test script."` New: the order's part 2 opening.
     - `OPENING["regulator_request"]`. Old: `"Same scam, now the regulator. TDRA asks every operator to report on these calls. The AI drafts the company's reply."` New: the order's part 4 opening.
     - `CLOSING["question"]`. Old: `"The adviser did not guess. It told the staff member it found no rule that answers the question, and it recorded this as a gap in the law."` New: the order's part 3 closing with `{n}` and `{g}`.
     - `CLOSING["regulator_request"]`. Old: `"The AI's reply to the regulator was not sent. A letter to the regulator needs a person's approval, so the code held it. The recording stops there."` New: the order's part 4 closing.
     - `ORDER_43C_WORDS`. Old: `"2. The fraud alert"`. New: `"2. The test alert"`.
     - `test_the_top_holds_two_lines_and_about_is_closed`. Old: `== ["fixed-1", "fixed-2", "how", "test-note"]` New: `== ["about-test", "fixed-1", "fixed-2", "how", "test-note"]`.
   - Test-first was followed: the 8 new tests and the edits were written first and ran red (11 failed, 26 passed), then the generator change made all 37 pass.
   - **The walk** (`docs/report-back/order43d-shots/walk.log`, installed Chrome headless, `file://`, no server), both runs at 1920 x 1080 and 1366 x 768, the 43c walk again plus: "About this test" opens with the order's line; on the broken-reply screens the stamp is "Thrown away: nothing was done", "not sent" is gone and "What was wrong with the form" shows; on the 16 screens with the band (4 per run per size) the live-app line is absent. Last line: `walk done: 0 problems (console errors, failed loads, fit, scroll, top lines, bare codes, parts, About, full record)`.
   - **Shots** in `docs/report-back/order43d-shots/`, 1920 x 1080: `en-screen-1.png`, `en-screen-3.png`, `en-screen-4.png`, `en-screen-7.png`, `en-screen-8.png`, `en-screen-9.png`, `en-about-open.png`, `ar-screen-8-broken-reply.png`.
5. **Full suite: not run**, as the order says.
6. **Pushed** to `final-step-player`, the same PR #65. **Not merged.** It waits for Iyas's look.

## Decisions taken in the build (for hq to confirm or overrule)

- **The live-app line now shows on no screen in either run.** Step 5 drops it on every screen with the band, and in both runs every screen that carried it (the complaint screens: EN 2 and 5, AR 2 and 4) is the last screen of its part. The line and its rule stay in the code for any other screen; in these two logs there is none.
- **Part 2's condition is checked in code by the digits only** ("37" and "31" in the alert's text, both logs; a missing one stops the build). The two acts (suspend, reverse) were checked by reading the fit check print, for both logs, not by code: checking them in code for the Arabic log would mean writing Arabic words into the repo, which the order forbids.
- **The one-gap sentence is its own word entry** (`close_adviser1`, "recorded 1 gap in the law"), chosen by the build when the abstain line has one gap. Neither log has one gap; a test proves the choice.
- **The plain error lines read the field from the logged error's own shape** (`call N (verb): field: ...`). An error of another shape is classed by its ending only.
- **The new "About this test" line is plain weight;** the bold stays on the line that had it (no layout change).

## Open for hq (not built, outside this order)

- On the broken-reply screen the left box is still headed "What the AI wanted to say", with the note "Taken from this log line's record of the model's reply. The code refused it before the gate." The order did not name these; they stay as 43c left them. If Iyas's point 2 ("a reply to whom") also means this box, it needs a new order.
- 43c's wording point ("31 people" where the alert says "31 different lines") is closed: the new opening says "31 lines".

## Not run or not checked

- The full suite (by the order).
- The page was not opened on Iyas's own screen; the walk used headless Chrome at the two sizes.
- No Arabic was written; the Arabic run shows only words from its log.

//
D:\Projects\engineering\onyx-player\docs\player\index.html
//
