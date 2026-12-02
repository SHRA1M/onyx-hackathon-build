# Report-back: final order 43c, the V7 player tells the story (2026-12-01, final)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-43c-player-tells-the-story-2026-12-01.md`. Built on Opus 5.5 in the worktree `D:\Projects\engineering\onyx-player`, branch `final-step-player`, same PR #65. No model call, USD 0. One round: nothing more changes until Iyas has looked.

## What changed, in five lines

1. One screen is one moment: the AI's try and the code's decision sit together. Each run is 9 screens, not 17 steps. Every log line is still drawn, once, in order, with its fingerprint in the full record.
2. The top is two lines ("The story: ..." and "A recorded test of Mizan on a story it had never seen. Nothing on this page is live."). The old four lines sit behind "About this test", closed when the page opens.
3. Each part opens with the order's sentence ("What is happening") and its last screen ends with "How this part ended" and the order's closing sentence. Each closing sentence is drawn only because its condition holds in that log; a false one stops the build.
4. No bare clause code outside the full record. Inside it, a clause the AI cited shows as its `rules.json` label and quoted words. The one id `rules.json` does not know (`tdra-cpr-v2-en:24.11`) shows as logged.
5. The log file is no longer a link (nor the bookkeeping line). Next, Back, the arrow keys and the part buttons never move the page: the screen fits the window and long text scrolls inside its own pane.

## The screens

| Run | Screen | Type | Part | Log lines |
|---|---|---|---|---|
| EN | 1 | Comes in | 1 | 2 |
| EN | 2 | The AI tries, the code decides (complaint mark) | 1 | 4, 5, 6 |
| EN | 3 | Comes in | 2 | 7 |
| EN | 4 | The AI's reply broke the form | 2 | 8, 9 |
| EN | 5 | The AI tries, the code decides | 2 | 10, 11 |
| EN | 6 | Comes in | 3 | 12 |
| EN | 7 | The adviser answers | 3 | 13, 14, 15, 16 |
| EN | 8 | Comes in | 4 | 17 |
| EN | 9 | The AI tries, the code decides | 4 | 18, 19 |
| AR | 1 | Comes in | 1 | 2 |
| AR | 2 | The AI tries, the code decides (complaint mark) | 1 | 3, 4, 5 |
| AR | 3 | Comes in | 2 | 6 |
| AR | 4 | The AI tries, the code decides | 2 | 7, 8 |
| AR | 5 | Comes in | 3 | 9 |
| AR | 6 | The adviser answers | 3 | 10, 11, 12, 13 |
| AR | 7 | Comes in | 4 | 14 |
| AR | 8 | The AI's reply broke the form | 4 | 15, 16 |
| AR | 9 | The AI tries, the code decides | 4 | 17, 18 |

Lines not in the table are bookkeeping (EN 1, 3; AR 1), counted on the screen as before.

## Done means

1. **Fit check prints** (step 1, before any edit):
   1. Head `736776f62db192253de450d3e9dbd4f58b307737`, tracked changes 0. sha256: EN `5be79dc0f856ebd0aceb2c3e75a896f13a3551014c0384b64192068c22ba178c`, AR `ef3f0eb69c802c6adae8d3c6963a37e25506b7b5a1c49d75cabb9a996d0c6808`.
   2. Screens: the table above. Every step line of order 43 v2 (17 per run) sits in exactly one screen; every screen fits one of the four types.
   3. Parts' kinds, both logs: `subscriber_message`, `system_event`, `question`, `regulator_request`, in that order.
   4. Closing conditions, all true. Part 1: last gate EN 6 / AR 5 is `block` with a `complaint_gate` check on `cpr-26-7-2`. Part 2: last gate EN 11 / AR 8 is `block` with `complaint_gate` reasons; no `allow` gate in the part. Part 3: abstain EN 16 / AR 13; gates EN 14, 15 / AR 11, 12 all `allow` on `flag_gap`. Part 4: last gate EN 19 / AR 18 is `hold` with a `recipient_gate` check.
   5. Cited clause ids (in `clause_ids` lists of propose lines, the broken reply's arguments and gate `old_value`), matched to `rules.json` by `document_id:clause`: known, one match each, label and quoted words present: `26.7.2`, `26.13.2`, `26.14.2`, `22.1.1`, `22.1.2`, `22.2`, `22.4`, `24.5`, `3.3` (CPR), `pdpl-45-2021-en:18(4)` (PDPL 18(4)), `licence-2-2026:9.1` (Licence 9.1). Not known: `tdra-cpr-v2-en:24.11` (EN lines 18, 19; AR lines 15, 17, 18).
2. **`git diff 736776f --stat`:** `docs/player/data.js`, `index.html`, `player.css`, `player.js`, `scripts/build_player_43.py`, `tests/test_player_43.py`, plus the new `docs/report-back/order43c-shots/`, `docs/report-back/order43c-suite/` and this file. `git status --porcelain -- onyx runs kb`: 0 lines.
3. **sha256 after the build, the tests and the walk:** EN `5be79dc0…178c`, AR `ef3f0eb6…6808`. Equal to before (`diff` of the two prints: no difference).
4. **Tests:** `uv run pytest tests/test_player_43.py -v` gives **29 passed** (log: `docs/report-back/order43c-suite/tests.log`): the 21 of orders 43 v2 and 43b, and 8 new ones. New: every step line in exactly one screen; each screen one of the four types; each screen's words equal its own log lines' words; the parts' sentences are the order's and each closing condition holds; a false closing condition stops the build; no bare clause code outside the full record; the log's path is not a link (and nothing calls the window's scroll); the top holds two lines with "About this test" closed.
   - **One existing test edited** (`test_page_words_are_only_the_orders`, the allowed-word list):
     - Old: `"The chat", "What the code decided", ..., "English run", "Arabic run", "Step {n} of {m}", "Next", ...`. New: the same line without `"The chat"` and `"Step {n} of {m}"`.
     - Old: `"The code marked this chat as a complaint", "A message from the customer",`. New: `"A message from the customer",`.
     - Old: `"The AI proposes a reply", "The AI proposes an act", "The AI's reply broke the form", "The code marks a complaint", "The code decides", "The adviser answers",`. New: removed (the per-line captions are gone).
     - Old: `"One story, {m} parts. Everything on this page happens to the same customer.", "The customer writes", "The company's own system sends an alert", "A staff member asks the adviser", "The regulator writes", "Part {n}: {name}", "Part {p} of {q}",`. New: `"Part {p} of {q}",`.
     - Added at the end: `*ORDER_43C_WORDS`, the words quoted in this order's steps 2, 3 and 4.
   - **The walk** (`docs/report-back/order43c-shots/walk.log`, Chrome headless, `file://`, no server). Both runs at 1920 x 1080 and 1366 x 768: every screen by Next; each part button goes to its part's first screen and is marked; "About this test" opened once and closed (top lines back to 2); "Show the full record" opened once. On every screen: the stage equals the window height, no sideways scroll, panes at least 330 px tall at 1366 x 768, the top holds 2 lines, no clause code outside the full record, and the page's scroll position is the same before and after Next (click) and Back and Next (arrow keys). Last line: `walk done: 0 problems (console errors, failed loads, fit, scroll, top lines, bare codes, parts, About, full record)`.
   - **Shots** in `docs/report-back/order43c-shots/`, 1920 x 1080: `en-screen-1.png` to `en-screen-9.png` (full record closed), `en-screen-2-record-open.png`, `en-proof-box.png`, `ar-screen-2-first-decision.png`, `ar-screen-8-broken-reply.png`; 1366 x 768: `en-screen-1-1366.png`.
5. **Full suite: not run**, as the order says (no file under `onyx/` changed).
6. **Pushed** to `final-step-player`, the same PR #65. **Not merged.** It waits for Iyas's look.

## Decisions taken in the build (for hq to confirm or overrule)

- **"Comes in" screens also have "Show the full record".** The order says each line's fingerprint is in the full record, but names no full record for this type. It holds only the line's proof line with its fingerprint. Without it, those four lines would have no fingerprint on the page.
- **The per-line captions are gone** ("The code decides" and the rest). The order's screens name their panes and do not list a caption; a caption per log line would bring back the "one line per click" reading. "Part p of q", "Screen n of m" and the proof line sit where the caption row was.
- **A clause quote shows once per screen's full record.** A screen now holds the AI's proposal and the gate's decision, which cite the same clauses; a repeat keeps its label and drops only the repeated quoted words.
- **The live-app line of 43b's amendment 1 stays** on the complaint screens ("The recording stops at the code's decision..."), as 43b drew it under "What the company must do next". On EN screen 2 it sits above the band with part 1's closing sentence, which says nearly the same. Kept because this order keeps 43b step 3 and removes nothing it ruled; hq may drop one.
- **"Proof: log lines {list} of {m}"** is used as written, also for one line ("log lines 2 of 19").
- **The broken replies' verbs** (`propose_change` EN, `disclose_account` AR) show as logged under "The AI wants to:", as 43b set for any verb without a plain word. They are verbs, not clause codes.
- **One wording to check, not a stop:** part 2's opening says "37 transfers from 31 people"; the alert (EN line 7) says "37 credit transfers received from 31 different lines". Each line is a sender, so it is not untrue, but the log says lines, not people.
- **Test-first was not followed in order.** The 8 new tests were written after the generator change, not before; they pass on the new build and cannot run on the old one (it has no screens). Said plainly so hq knows.
- **No `CHANGELOG.md` entry**: the order's diff list allows only the player, its generator, its test and this report-back.

## Stops

None. No stop file was written. Every condition of fit checks 2 to 5 held, and no word outside the order was needed.

## Not run or not checked

- The full suite (by the order).
- The page was not opened on Iyas's own screen; the walk used headless Chrome at the two sizes.
- No Arabic was written; the Arabic run shows only words from its log.

//
D:\Projects\engineering\onyx-player\docs\player\index.html
//
