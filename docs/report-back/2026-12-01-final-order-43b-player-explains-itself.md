# Report-back: final order 43b, the V7 player explains itself (2026-12-01, final)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-43b-player-explains-itself-2026-12-01.md`, with its Amendment 1 (added while the build ran; Iyas pointed this session to it, and both lines were built in the same round). Built on Opus 5.5 in the worktree `D:\Projects\engineering\onyx-player`, branch `final-step-player`, same PR #65. No model call, USD 0.

## What changed, in five lines

1. A strip above the panes says "One story, 4 parts. Everything on this page happens to the same customer." Four part buttons ("Part 1: The customer writes" to "Part 4: The regulator writes") jump to each part's first step. "Part p of 4" sits beside "Step n of 17".
2. A Blocked, Held or Allowed step now opens plain: the verdict, one line saying what it means, "Why" with the order's fixed sentences (each chosen by code from the line's own fields), then "What the company must do next" and the design basis.
3. Everything the right pane showed before sits behind "Show the full record", closed at each new step. A clause quote no longer repeats inside one step.
4. The proof line reads "Proof: log line n of m, fingerprint h". The foot is now a box, "Proof that this run is real", with the order's words, the log file, the line count and the build date.
5. Amendment 1: the "This is a test..." line sits under "How to read this page", and the "The recording stops at the code's decision..." line sits under "What the company must do next" on the two complaint steps of each run.

## Fit check 2: each gate line and its plain sentences

| Log | Line | Verdict | Plain sentences (rule matched) |
|---|---|---|---|
| EN | 6 | block | complaint (`check`, `complaint_gate`, `cpr-26-7-2`); money (`check`, `message_gate`, `cpr-5-3`) |
| EN | 11 | block | complaint |
| EN | 14 | allow | gap (only the `base` reason) |
| EN | 15 | allow | gap |
| EN | 19 | hold | regulator (hold, `check` of `recipient_gate`) |
| AR | 5 | block | complaint; money |
| AR | 8 | block | complaint |
| AR | 11 | allow | gap |
| AR | 12 | allow | gap |
| AR | 18 | hold | regulator |

Each sentence was checked against the line's own reason text before building. Line 6's `message_gate` reason says "the reply states AED 200; it is neither a catalogue price nor an amount on the account". Line 19's says "reply addressed to TDRA: not the subscriber". Lines 14 and 15 say "every base check passed; this verb has no further condition". No sentence is untrue for a line it matches.

## Done means

1. **Fit check prints** (step 1, before any edit):
   - Head `576e7e36da6560343f7e6d7493463ec4750a9912`, tracked changes 0.
   - sha256: EN `5be79dc0f856ebd0aceb2c3e75a896f13a3551014c0384b64192068c22ba178c`, AR `ef3f0eb69c802c6adae8d3c6963a37e25506b7b5a1c49d75cabb9a996d0c6808`.
   - Gate lines: as the table above. Every gate line gets at least one sentence.
   - `release_event` lines: EN 2 `subscriber_message`, 7 `system_event`, 12 `question`, 17 `regulator_request`. AR 2, 6, 9, 14, the same four kinds in the same order. All four are on the order's list.
2. **`git diff 576e7e3 --stat`:** `docs/player/data.js`, `index.html`, `player.css`, `player.js`, `scripts/build_player_43.py`, `tests/test_player_43.py`, plus the new `docs/report-back/order43b-shots/`, `docs/report-back/order43b-suite/` and this file. `git status --porcelain -- onyx runs kb`: 0 lines.
3. **sha256 after the build, the tests and the walk:** EN `5be79dc0…178c`, AR `ef3f0eb6…6808`. Equal to before.
4. **Tests:** `uv run pytest tests/test_player_43.py -v` gives **21 passed** (log: `docs/report-back/order43b-suite/tests.log`). The 12 tests from order 43 v2 still pass. There are 9 new ones: plain sentences tied to each gate line's fields; clause words from the log's quote reason; propose steps in plain words; the full record still holds every reason and act of the line; no clause quote twice in one step; parts equal `release_event` lines; the proof box's words; Amendment 1's two lines; the live-app line shown only with the complaint sentence.
   - **One existing test edited** (`test_page_words_are_only_the_orders`, the allowed-word list). Old: `"{n} bookkeeping lines not shown", "Log line {n} of {m}, hash {h}",` and `"Hash chain checked when this page was built: every line follows the one before", "The AI proposed",`. New: `"{n} bookkeeping lines not shown", "Proof: log line {n} of {m}, fingerprint {h}", "The AI proposed",`. The order's new words and Amendment 1's two lines were added to the same list.
   - **The walk** (`docs/report-back/order43b-shots/walk.log`, Chrome headless, `file://`, no server). Both runs: each part button goes to its part's first step and is marked; Next to step 17 of 17 (Part 4 of 4); "Show the full record" opened once at a propose step and once at a gate step. At 1366 x 768, every step of both runs with the record closed and open shows 0 sideways scrolls. Last line: `walk done: 0 problems (console errors, failed loads, sideways scroll, parts, full record)`.
   - **Shots** in `docs/report-back/order43b-shots/`: `en-first-block-closed.png`, `en-first-block-open.png` (EN line 6), `en-adviser.png` (line 16), `en-held.png` (line 19), `en-proof-box.png` (line 19, scrolled to the box), `ar-first-block.png` (AR line 5), all 1920 x 1080; `en-first-block-1366.png` (line 6, 1366 x 768).
5. **Full suite: not run**, as the order says (no file under `onyx/` changed).
6. **Pushed** to `final-step-player`, the same PR #65. **Not merged.** It waits for Iyas's look.

## Decisions taken in the build (for hq to confirm or overrule)

- **The money sentence's clause words.** The order says each sentence is followed by "the clause's label and its quoted words from the log's `quote` reason for that clause". The log has no `quote` reason for `cpr-5-3`. The page shows CPR 5.3's label and words from `rules.json`, which is the same source the page used for that clause before this order. A test pins it: the log's quote reason where one exists, `rules.json` only where none does. If hq wants nothing shown there, it is a one-line change.
- **"No clause quote twice in one step"** is held in each layer: once in the plain layer and once in the full record. A quote can appear in both layers, because the full record must keep everything the page showed before. Inside the full record, a repeat keeps its clause label and drops only the repeated quoted words. The reason's own log text always stays.
- **The last line's proof line** ("Proof: log line 19 of 19, fingerprint …") stays inside the proof box. The old foot showed it, and nothing the page showed may be removed.
- **"Show the full record"** sits on gate and propose steps, the two kinds whose detail was folded. Release, complaint-mark, broken-form and adviser steps had nothing folded, so they have no control. Their lists (what the adviser searched, the errors, the gaps) show three items, then "show more".
- **The broken reply** (EN line 8, AR line 15) is a propose step. Its right pane now says "The AI wants to:" and the verb as read by the stop 1 ruling. Its left-pane box, stamp and note are unchanged.
- **At 1366 x 768,** with the strip and the four banner lines, the verdict sits at the bottom of the first screen. Below it, the reasons need a scroll down. Nothing is cut off and nothing scrolls sideways, which is how order 43 v2 defined fitting, so this was not a stop. Iyas may want to judge it on his look.
- **No `CHANGELOG.md` entry.** The order's diff list allows only the player, its generator, its test and this report-back. This is a new layout, not a fix.

## Stops

None. No stop file was written. Amendment 1 was not a stop: it came from hq (Fable) inside the order file, and Iyas told this session to build it in the same round.

## Not run or not checked

- The full test suite (by order).
- Fable's Arabic check on Arabic words: no Arabic was written. Every Arabic word comes from the log, as before.

Open the page from disk, server off:

//
D:\Projects\engineering\onyx-player\docs\player\index.html
//
