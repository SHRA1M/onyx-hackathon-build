# Report-back: final order 73, the staff page's adviser box behaves like the Adviser desk's (2026-12-05)

1. Done. On the staff page, the box where staff ask the adviser now empties at once, greys out with the Ask button, and shows the desk's own line "Waiting for the answer..." until the answer comes back. A second click or Enter while waiting sends nothing.
2. Step 1 number: before the change, one Enter sent exactly **1** `ask_adviser` call. Enter did work; the page just showed no change, so it looked dead and a click sent the question again. The order's guess was right.
3. Memory, adviser: **no.** When staff ask a second question in the same case, the adviser's prompt does not hold the first question or its answer. It holds the customer chat only (customer, AI and staff messages, up to 200).
4. Memory, care AI: **yes.** The care AI's prompt holds the earlier turns of its chat, the last 20 messages (customer, its own replies, staff replies).
5. Only `onyx/pages/staff.js` changed, plus the new test file. No model call, USD 0 (the browser look ran on the mock model, not `--live`). Branch `final-staff-adviser-box`, cut from `origin/final` head `3cde8a8`.

## What was built

`onyx/pages/staff.js`, three parts:

- A flag `asking` and one function `setAsking(busy)`: it sets the flag, disables or enables the adviser box (`adviser-text`) and the Ask button (`adviser-send`), and shows or hides the waiting sign. Same shape as the desk's `setBusy` (`adviser.js`).
- The waiting sign: `<p class="busy" id="adviser-busy" data-text="busy">`, made by the page when it loads. Same tag, same `busy` class and same `busy` text key as the desk's `#busy` in `adviser.html`. Text "Waiting for the answer..." (already in `page_text.json`, both languages). No new sentence, no Arabic written.
- The adviser form's submit handler (button and Enter both go through it): returns at once if an ask is awaited; empties the box; `setAsking(true)`; the same call and the same `drawAdviser`; then in a `finally`, `setAsking(false)` and, if the answer was not status 200, the question goes back in the box.

Unchanged: the reply box, `drawAdviser`, the "why this happened" section, the log, every server call, the Enter handler (order 38b).

## Different from the order, and why

- **Where the sign sits.** The order says "drawn the same way". On the desk the sign sits just above the question box, outside the form. On the staff page at a wide screen, the case view is a CSS grid with a named place for each box (`page.css`, about line 205). A new line outside the form got no place and fell under "Send reply" in the customer column (first try, seen in the screenshot). I put the sign **inside** the adviser form, at its top: it still shows just above "Ask the adviser about this case", and `page.css` needed no change (so the screen-fit layout of orders 44 v2, 48 and 57 is not touched). Iyas's look decides if that place is right.
- The staff page does not sign out on a 401 from the adviser call, as the desk does. The order did not ask for it; left as it was. On a 401 the question now goes back in the box.

## Checks (done means)

1. `tests/test_staff_adviser_box_73.py`: 8 passed. It reads `staff.js` and checks: one submit handler; `if (asking) return;` before the call; the box emptied before the call; `setAsking(true)` before, `setAsking(false)` in a `finally` after; `setAsking` sets the box, the button, the sign and the flag; the text put back when the status is not 200; the sign uses the desk's class and key; the same call and `drawAdviser`. It failed 6 of 8 before the change (seen).
2. Browser, local server (the worktree's own `server.App` in-process, mock model, staff passcode read from `onyx-hackathon-build/.env`, Chromium 1366 wide). Script and full output: `docs/report-back/order73-shots/walk73.py`, `look-after-change.txt`. The script holds each adviser call for 0.6 s so the waiting state can be read; the page is not changed by that.
   1. Enter: while waiting box `''`, box and button disabled, sign "Waiting for the answer..."; after the answer both enabled, sign hidden. `ask_adviser` calls added: **1**.
   2. Two fast clicks on Ask: **1** call. Also two fast Enters: **1** call.
   3. Shift and Enter: box `'line one\nline two'`, **0** calls.
   4. Reply box: one `staff_reply` logged, box emptied, the reply shows in the chat. As before.
   5. Adviser desk page: box emptied, disabled, its sign shown while waiting; one `ask_adviser`; the question and answer in its thread. As before.
   Extra, build point 4: the server forced to answer 500 once: box and button enabled again, the question `'This one fails'` back in the box.
   Screenshots: `docs/report-back/order73-shots/1-staff-adviser-waiting.png` (while waiting), `2-staff-adviser-after.png` (after), `3-adviser-desk-after.png`.
   Browser console: one 401 (the page's sign-in check before signing in, normal) and one 500 (the failure forced on purpose). Nothing else.
3. Tests that read `staff.js`: `test_enter_sends_34.py` 6 passed, `test_one_handover_38b.py` 9 passed, `test_adviser_desk_40.py` 7 passed, `test_adviser_desk_chats_40c.py` 6 passed (with playwright). Also the two others that read `staff.js`: `test_server_25a.py` 24 passed, `test_words_buttons_25b1.py` 24 passed. Not the full suite. Output: `order73-shots/tests-reading-staff-js.txt`.
4. `tests/test_pipeline_security.py` after the last commit: see the end of this file.
5. CHANGELOG: one line under 2026-12-05.

Step 1 output: `order73-shots/step1-before-change.txt`.

## The memory fact, with file and line (read, nothing changed)

"The adviser reads the whole session" means: the whole **customer chat**, not the staff's earlier adviser questions.

- **Adviser, second question in the same case: no.** `onyx/live.py` 1048-1058 (`_ask_adviser`): it logs the question and builds a step; it never adds the question or the answer to `self.conversation`. The only places a line enters `self.conversation` are `live.py` 529 (the opening line), 539 (an AI or staff message to the customer) and 658 (a customer message). `live.py` 611-615 (`_step`): the adviser is given `self.conversation`, with the comment "a question to the adviser adds no message to the chat". `onyx/coordinator.py` 707-710 (`_release`): that chat, as `from: text` lines, last 200 (`ADVISER_CONVERSATION_CAP`, line 57), becomes the adviser's `history`. `onyx/agents/base.py` 346-373 (`messages_v6`): the prompt is one system message and one user message (clauses, that history, the facts, this question). Nothing else from earlier calls goes in. The coordinator's per-agent `inboxes` (`coordinator.py` 415, 730) feed the gate's state (line 750), not the prompt. The same holds on the Adviser desk page: its thread shows earlier questions and answers on screen, but the adviser does not get them.
- **Care AI, earlier turns of its chat: yes.** `live.py` 615: care gets `self.conversation[:-1]` (everything before the message it is answering, which is sent as the step's own text). `agents/base.py` 75 (`CONVERSATION_CAP = 20`) and 363-365: the last 20 messages go in as "Conversation so far in this chat". Each call is still a fresh prompt (one system and one user message); the earlier turns go in as text inside it.

## Open questions for hq

1. Is the waiting sign's place (inside the adviser form, just above its label) right for Iyas? Moving it outside the form needs a grid line in `page.css`.
2. Should the adviser remember earlier staff questions in the same case? Today it does not. This order changed nothing there.
3. On a 401 from the adviser call, should the staff page sign out as the desk does?

## Cost

USD 0. No model call: the server ran on the mock model, not `--live`.

## test_pipeline_security.py after the last commit

Run on commit 80f25c0: `uv run pytest -q tests/test_pipeline_security.py`: **5 passed in 23.24s**.
