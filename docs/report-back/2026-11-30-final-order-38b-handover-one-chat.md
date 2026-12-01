# Final order 38b: one hand-over per chat, the name on the line, the page layout (report-back, INTERIM: stopped at done means 6)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-38b-handover-one-chat-and-layout-2026-11-30.md`. His points: `order-38-iyas-look-2026-11-30.md`. Built on Opus, 2026-11-30, branch `final-handover-one-chat` cut from `final-bigger-pages` at `fda954e` (PR #61, not merged). One round. No model call, USD 0. **Not merged. PR #61 not merged either.**

**Stopped at done means 6: the full suite has 58 failed, all one cause, and fixing it needs a ruling.** `scripts/rerecord_order35.py` checks that every freeze chat log carries all of `live_settings()`. The freeze logs were recorded before `one_handover` existed, so each now reads `one_handover: False, live_settings True`. Order 36 met the same thing with `answer_beside_gap` and it took a Fable ruling (order 36, stop 2). Nothing else failed; the replay of all 131 freeze logs is equal. No PR opened while the suite is red; the branch is pushed so the pages can be seen.

**The one open question for hq (Fable):** in `scripts/rerecord_order35.py`, should `one_handover` join `RULED_DIFFERENCES` and `LIVE_ONLY`, and count as expected off in all five freeze chat folders (`BEFORE_36` and `AFTER_36`), the way order 36's stop 2 ruling treated `answer_beside_gap` in `BEFORE_36`? With that answer the fix is about 4 lines in that script, no test edited. The tests that fail: `tests/test_final_order_35.py` (56: 55 freeze logs' `settings_differ`, plus `test_the_live_differences_are_the_five_ruled`) and `tests/test_answer_beside_gap_36.py` (2: `test_stop2_a_35b_chat_run_start_with_the_switch_on_is_named`, `test_stop2_an_after_36_run_start_with_the_switch_off_is_named`).

## His six points

1. **"File a complaint" next to Speak:** done. It sits in the row with Send and Speak; with no offer and no code box the side column is gone and the messages use the full width. See `order38b-shots/customer-en-complaint-in-row-1920x1080.png`; the offer back: `customer-en-offer-1920x1080.png`.
2. **The "passed to the support team" sentence after a person answered:** done. Once a person on shift has replied, that person has the chat: the model is not called for the customer again, and later customer messages get no automated line (they show on the staff page). Test 3; shot `customer-en-after-staff-reply-1920x1080.png`.
3. **Nothing says a named person has the chat:** done. A staff line now reads "Human agent H-01 (synthetic), Support team (a person)", and in Arabic the roster's Arabic form, then the existing Arabic label. No new words. Shots `customer-en-after-staff-reply-*.png`, `customer-ar-after-staff-reply-*.png`.
4. **A new case for every message (C-1, C-2, C-3):** done. One chat has at most one open hand-over; three failed replies now give one case. Test 2; shot `staff-list-after-three-messages-one-case-1920x1080.png`.
5. **Enter does not send on the staff page:** done. Enter sends in the reply box and the adviser box; Shift and Enter makes a new line. The shot script sends every staff reply with Enter.
6. **Case details on the chat side:** done. On a wide screen "Why the code held or handed over" sits on the adviser side, above the adviser's answer and box. Shot `staff-en-chat-open-details-on-adviser-side-1366x768.png`.

## In plain words

All of points 2 to 4 sit behind one live-only switch, `one_handover`. The server turns it on; recorded logs and every older test run with it off, so nothing recorded changes. Ruling 4 holds: a failed reply before any person has replied still lets the next message try the model, but it opens no second case.

## Fit check (step 1, printed before any edit)

1. Head `fda954e` (order 38's wrap), no tracked change.
2. The switch follows `agreed_sentences` and `answer_beside_gap`: `live_settings()` and `RULED_DIFFERENT`, the `LiveSession` argument, `run_start` only when on, read back in `replay_session`. One difference, as ordered: its `LiveSession` default is off, so `server.py` passes `live.SETTINGS["one_handover"]`. The `onyx chat` command line passes nothing, so it runs with the switch off.
3. Pins: sentence 8 after a message to a staffed chat: `test_live_session.py` (complaint helper line 193, the no-act cap test line 293), `test_words_buttons_25b1.py::test_3_promise_sentence_8_with_staff`, all with the switch off, all pass unedited. A second hand-over case in one chat: no test. Customer text-node order: no test; `scripts/walk_look_mic.py` A.7d. Case-details column: no test. Also named: `test_enter_sends_34.py::test_staff_page_has_no_enter_to_send`, which pinned point 5's opposite.
4. `self.conversation` goes into each model step whole (`live.py` line 585); care reads only `from` and `text`. The names are kept beside it in a separate map and never enter it.

## What changed

- `onyx/live.py`: the switch. A: `_case` opens no second `handover` while a `handover` or `complaint` case is open, and logs `handover_already_open` (open case id, trigger, request id); the gate's hand-over decision is still made and logged as before. B: the first accepted `staff_reply` sets `with_staff` and logs `staff_has_chat` (actor the person); a name not on shift changes nothing. C: a customer message in a chat with staff returns no line. D: `staff_names` (line place to display name, `display_person` in the chat's language at the time) and `line_names()`.
- `onyx/server.py`: passes the switch; the views carry `names` beside `lines`, only when there is a name.
- Pages: `customer.html` (complaint button into the send row), `page.css` (the customer grid drops the side column when it is empty; the staff grid puts the case details on the adviser side), `staff.html` (chat, reply, then case details, adviser: the narrow-screen order; ids on two headings and two buttons), `common.js` (name first, a comma per language, the name in its own `bdi`), `chat.js` and `staff.js` (pass the name), `staff.js` (Enter).
- `tests/test_one_handover_38b.py` (new), `tests/test_enter_sends_34.py` (one test rewritten, below), `scripts/shots_handover_38b.py` (new), `CHANGELOG.md`.

## Decision taken in the build

- **The name travels beside the line, not inside it.** I first put `name` into each staff line the views send. `test_server_25a.py::test_9` (the script-as-text test) then failed: it expects the staff line as `{"from", "text"}`. That test is not one the order lets me edit, and it runs with the switch on (the server's settings), so the stop line for switch-off tests does not cover it either. So the views send `names` (line place to name) next to `lines`, and the page joins them. The line itself is as before; test 9 passes unedited. The order's words "each staff line the customer page receives carries the person's display name" are met on the page, not in the line object. Say if hq wants it the other way.

## Done means

1. **`git diff final-bigger-pages --stat`** (tracked files):
```
 CHANGELOG.md                 |  1 +
 onyx/live.py                 | 50 ++++++++++++++++++++++++++++++++++++++------
 onyx/pages/chat.js           |  2 +-
 onyx/pages/common.js         | 14 +++++++++++--
 onyx/pages/customer.html     |  2 +-
 onyx/pages/page.css          | 18 +++++++++++-----
 onyx/pages/staff.html        | 10 ++++-----
 onyx/pages/staff.js          | 14 ++++++++++++-
 onyx/server.py               | 15 ++++++++++---
 tests/test_enter_sends_34.py | 14 +++++++++----
 10 files changed, 112 insertions(+), 28 deletions(-)
```
   Plus new: `tests/test_one_handover_38b.py`, `scripts/shots_handover_38b.py`, `docs/report-back/order38b-shots/` (12), `docs/report-back/order38b-suite/`, this file. No prompt, rule, gate or text file.
2. **Texts, gate, prompts, rules: sha256 before and after equal** (`order38b-suite/hashes-before.txt`, `hashes-after.txt`, `diff` empty):
   - `page_text.json` `f811c96a...a5dd9`, `live_text.json` `fa818aef...db3c`, `gate.py` `46eb0da7...5a808`
   - the prompts (`onyx/agents/__init__.py`, `adviser.py`, `base.py`, `care.py`, `coordinator.py`, `data_office.py`, `tdra.py`) and `onyx/data/rules.json`: 8 more, all equal.
3. **The new test file: 9 passed** (`order38b-suite/new-tests.log`):
```
1. switch off: open cases ['C-1', 'C-2', 'C-3'] (today's behaviour)
2. switch on: open cases ['C-1']; handover_already_open x2, trigger 'tool check failed'
3. after the staff reply: shown [], model calls 2 -> 2, with_staff True
3b. a name not on shift: refused, with_staff stays false
4. no staff reply yet: model calls 2 -> 4, open cases ['C-1']
5. complaint: sentence 7 x1, sentence 8 x0, lines to the customer 1, model calls unchanged
6. the page's staff line: name <the Arabic roster form of H-01>; 2 model requests, none carries the name
7. replay equal: 2 decisions, 8 lines, cases [('C-1', 'handover')]
one_handover: on in live_settings(), in RULED_DIFFERENT
```
4. **Freeze logs replay equal on the branch head** (order 37's `docs/report-back/order37-suite/replay_check.py`, log `order38b-suite/replay.log`): **131 logs, 131 whole and equal, 0 not.**
5. **Walk scripts on the mock** (`order38b-suite/walks.log`):
   - `walk_words_buttons` exit 0: `14 screenshots in docs/report-back/order25b1-shots`
   - `walk_look_mic` exit 1: `18 of 26 checks passed`. **All 8 misses are A.7d**, the check that the page's visible words come in the same order as before order 25b-2. Checked by code on its `visible-words.json`: at every one of the 8 steps the words are the same set; at 6 steps only the order differs (the complaint button now in the send row; the case details now after the chat), and at the 2 "with staff" steps the one change is the person's name before the label. No word added or lost. These are points 1, 3 and 6. The script is not edited. The other 18 checks pass.
   - `walk_beside_gap_36` exit 0: `shot docs/report-back/order36-shots/staff-adviser-gap-beside-ar.png`
   - `walk_held_answer_36` exit 0: `shot docs/report-back/order36-shots/staff-adviser-held-en.png`
   - Their rewritten shots (orders 25b-1, 25b-2, 36) put back from git.
6. **Full suite: NOT MET. 3,183 passed, 58 failed, 5 skipped, 10 xfailed** (110 files, one process per file, `order38b-suite/suite-after.log`). The 58: see the stop at the top. Every test that pins session behaviour with the switch off passed unedited (all of `test_live_session.py`, `test_words_buttons_25b1.py`, `test_server_25a.py`, `test_live_settings_24.py` green).
   - One existing test edited (named in fit check 3): `tests/test_enter_sends_34.py`. It pins the staff page, not session behaviour.
     - old: `def test_staff_page_has_no_enter_to_send():` with `assert "keydown" not in staff` and `assert "requestSubmit" not in staff`
     - new: `def test_staff_page_enter_sends_with_the_same_key_checks():` one keydown handler on the reply and adviser boxes, with every check of `chat.js` (Enter alone, Shift, Ctrl, Alt, Meta, `isComposing`, key code 229, `preventDefault`, empty box, button disabled or hidden, the form's own `requestSubmit`).
7. **Branch pushed. PR into `final` NOT opened**, because done means 6 is not met; it opens after the ruling and a green suite. PR #61 not merged.
8. This file.

## Shots (`docs/report-back/order38b-shots/`, `scripts/shots_handover_38b.py`, log `order38b-suite/shots.log`)

Each at 1920x1080 and 1366x768, one fresh mock server per size:
- `customer-en-complaint-in-row-*`: `complain_in_send_row true`, `side_column_display none`, the messages 1838 of 1840 px wide (1284 of 1286 at 1366).
- `staff-list-after-three-messages-one-case-*`: three customer messages, `cases_listed 1`: `S1 en, C-1: handover, escalate_to_human`.
- `customer-en-after-staff-reply-*`: label `Human agent H-01 (synthetic), Support team (a person)`; the customer's next message got no automated line.
- `customer-ar-after-staff-reply-*`: the Arabic name, the Arabic comma, the Arabic label; `dir rtl`.
- `staff-en-chat-open-details-on-adviser-side-*`: chat and reply at the left of the case view, details and adviser form at the right (1200 px at 1920, 923 px at 1366), details above the adviser form, `case_view_cut []`.
- `customer-en-offer-*`: the side column back (`display block`), the messages 1338 px (784 at 1366).
- On every shot: page no taller than the window, no sideways scroll.

## Not done or not checked

- **The mock server on port 8000** that hq left running for Iyas's look was **not stopped**: the permission check refused the stop. It still runs the code from before this order. No walk or shot used port 8000 (they use 8765 to 8782), so nothing here was affected. To see this order, stop that server (close its window) and start the line below.
- At 1366x768 the staff chat box still opens at its top, as in order 38 (it does not move to the newest message by itself; not in this order).
- Not shot below 1024 px wide (the order asks for two sizes).
- No sourced research behind the hand-over practice, as the order says at its head.

## See it yourself on the mock

The branch `final-handover-one-chat` is the one checked out in the repo now. First close the old server on port 8000 (its PowerShell window, Ctrl+C). Then open a PowerShell window (not Claude Code: the server keeps running), paste this line, and wait about a minute for the line that starts "Mizan demo server" (mock model, no cost):

//
cd D:\Projects\engineering\onyx-hackathon-build; uv run --with sentence-transformers==6.2.0 python -m onyx serve
//

Then open the customer page at http://127.0.0.1:8000/ and the staff page at http://127.0.0.1:8000/staff (the staff passcode is the one already saved in `.env`). Type three messages: one case on the staff page. Reply from staff with Enter: the name shows on the customer's line, and the customer's next message gets no automated line.
