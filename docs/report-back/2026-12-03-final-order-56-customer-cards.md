# Report-back: final order 56, the customer page's six cards fill the page (Opus, 2026-12-03)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-56-customer-cards-fill-the-page-2026-12-03.md`. Worktree `D:\Projects\engineering\onyx-pages`, branch `final-customer-cards`, cut from `origin/final` `cfc4aa7` (PR #73 merged). **Done. PR into `final`, not merged: it waits for Iyas's look.** No stop was needed. No model call, USD 0.

## What changed, in five lines

1. On a wide screen the six customer cards now fill the page under the banner: three across, two down, the line about Sahab above, and one row at the foot with the "on sale" line on the left and the language choice and "Start the chat" on the right.
2. Each card is the name in big bold, "Account S2" small and grey beside it, then the account's facts: a small grey label (PLAN, OCTOBER BILL ...) with the fact under it, then a gap. The words are exactly the order's table; every figure and date is in `demo.json`, which is unchanged.
3. The sixth made-up customer, "Demo subscriber D1", is now called **Rashid** on the pages. Only the page text changed; the data file keeps its words, and the name is never sent to a model.
4. A double click on a card (or Enter or Space on it) starts the chat at once, in the language chosen. One click still only picks; "Start the chat" stays for phones.
5. While a chat is open, the row with "Change customer" shows at its right end whose chat it is: "**Maryam** · Account S2 · made-up customer". It comes back after a change of tab.

## Done means, one by one

**1. The five fit check prints.** In full in `docs/report-back/order56/fit-check.md`, written before any edit. In short: (1) `origin/final` head `cfc4aa7`, the merge of PR #73. (2) Every card fact is borne out by a `demo.json` field (table with field and value for each); none needed asking. (3) A customer's name reaches a page only from the `card_<id>_name` key; the staff page and the adviser desk show account ids; the server sends ids, never names; so no page showed "Demo subscriber D1" from the server. (4) Tests: `test_four_tabs_44.py` (tests 4 and 5), `test_final_order_14i.py` line 191 (pins `demo.json`'s name, not edited), `test_look_mic_25b2.py` A.7c and `test_server_25a.py` (keys and ids kept). Walk and shot scripts: 11 named, plus `shots_adviser_desk_40.py` (its own `#subscriber`, run anyway). (5) A start is the form's submit; the picked account is the hidden `#subscriber` list; the chat's own view carries its account id.

**2. `git diff origin/final --stat`:**
```
 CHANGELOG.md                                       |   1 +
 .../2026-12-03-final-order-56-customer-cards.md    |  91 +++++++++
 .../order56-shots/customer-cards-ar-1366x768.png   | Bin 0 -> 115142 bytes
 .../order56-shots/customer-cards-ar-1920x1080.png  | Bin 0 -> 162525 bytes
 .../order56-shots/customer-cards-ar-390x844.png    | Bin 0 -> 189118 bytes
 .../order56-shots/customer-cards-en-1366x768.png   | Bin 0 -> 113174 bytes
 .../order56-shots/customer-cards-en-1920x1080.png  | Bin 0 -> 160494 bytes
 .../order56-shots/customer-cards-en-390x844.png    | Bin 0 -> 187962 bytes
 .../order56-shots/customer-chat-1366x768.png       | Bin 0 -> 58688 bytes
 .../order56-shots/customer-chat-1920x1080.png      | Bin 0 -> 60951 bytes
 .../order56-shots/customer-chat-390x844.png        | Bin 0 -> 45035 bytes
 docs/report-back/order56/chunk56.sh                |  13 ++
 docs/report-back/order56/fit-check.md              |  77 ++++++++
 docs/report-back/order56/walks56.sh                |  16 ++
 onyx/data/page_text.json                           |  75 ++++---
 onyx/pages/chat.js                                 |  43 +++-
 onyx/pages/customer.html                           |  14 +-
 onyx/pages/page.css                                |  56 +++++-
 scripts/walk_customer_cards_56.py                  | 217 +++++++++++++++++++++
 tests/test_customer_cards_56.py                    |  59 ++++++
 tests/test_four_tabs_44.py                         |  99 ++++++----
 21 files changed, 672 insertions(+), 89 deletions(-)
```
Under `onyx/`: `pages/customer.html`, `pages/chat.js`, `pages/page.css`, `data/page_text.json` only. sha256 of the other 129 tracked files under `onyx/` and `docs/judges/` (this covers `live.py`, `gate.py`, `server.py`, `data/demo.json`, every prompt and rule file): `order56/sha256-before.txt`, checked after the last edit with `sha256sum -c`: **129 OK, 0 differ**.

**3. The new tests pass; `test_four_tabs_44.py` passes.**
- `tests/test_customer_cards_56.py`, written to the order, first run on a throwaway checkout of `origin/final`: **3 failed**; on this branch: **3 passed**. Prints: `6 cards, 23 facts: every name, label and value equals order 56's table` / `'Demo subscriber D1': in none of 12 page files and none of 174 page text keys` / `no card_<account>_<n> sentence key left in page_text.json (174 keys); chat.js reads none`.
- `tests/test_four_tabs_44.py`: **6 passed**. Test 5 prints: the card values and the lines above and below equal the order's; every figure and date stands in the `demo.json` field that bears it out.

Edits to `test_four_tabs_44.py` (fit check 4 named it), old and new:
- `ABOVE`, `BELOW`: order 44 v2's two lines, replaced by order 56's.
- `CARDS`: was `{id: (name, [sentence, ...])}` with "Demo subscriber D1"; now `{id: (name, [(label, value), ...])}`, order 56's table, D1 "Rashid".
- New `PAGE_ONLY_NAMES = {"D1": "Demo subscriber D1"}`: the test still checks each name against `demo.json` ("<name> (synthetic)"), D1 against its record's own name.
- `BORNE`: one row per value now (23 rows, was 22); new rows for S2's AED 185 plan line (`lines.0`), S3's Do Not Call line (`dncr`), S5's split service line; `BORNE_BELOW` adds Dunes Retail LLC (`subscribers.S3.account.partner`).
- Test 5's loop reads `card_<id>_label_<n>` and `card_<id>_value_<n>` in place of `card_<id>_<n>`. Its check that every figure and date stands in `demo.json` is unchanged.

**4. The freeze logs replay equal** (order 37's `replay_check.py`, `order56/replay.log`): `ALL: 131 logs, 131 whole and equal, 0 not`.

**5. The full suite.** **118 files, 0 failing.** First run (`order56/suite.log`, both halves): 117 files passed; `tests/test_enter_sends_34.py` 1 failed, 5 passed (below). Counts over the 118 files: 3330 passed, 5 skipped, 10 xfailed (expected failures), 1 failed. After the fix to `chat.js`, every test file that reads `chat.js` was run again (`order56/suite-chatjs-rerun.log`): **32 files, all passed**, `test_enter_sends_34.py` 6 passed. No other file reads the changed code. The first half was reported stopped by Claude Code for low memory; it ran on and wrote all 59 lines.

The one failure: `test_enter_sends_34.py::test_one_keydown_handler_on_the_message_box_only` (order 34) pins one keydown handler in `chat.js`, on the message box. My Enter-on-a-card handler made it two. My fit check 4 missed this test, so I did not edit it. Fix in `chat.js` instead: a card is a button, and a key press on a focused button arrives as a click with no mouse count (`event.detail` 0); such a click starts the chat, a mouse click only picks. No keydown handler is added. Side effect: **Space on a focused card also starts the chat**, as Enter does.

One pytest process per file, one half at a time (`order56/chunk56.sh`). Existing tests edited: only `test_four_tabs_44.py`, above. No test that pins session behaviour was edited.

**6. The walk and the shots.** `scripts/walk_customer_cards_56.py` on the mock (log in `order56/walk56.log`), its lines:
```
1 / at 1920 x 1080, measured: {"window": "1920x1080", "main_content_w": 1880, "grid_w": 1838, "form_w": 1880, "columns": 3, "rows": 2, "grid_bottom": 975, "bottom_row_top": 991, "gap_px": 16, "form_bottom": 1068, "window_h": 1080, "page_scrolls": false, "sideways_px": 0, "cards_scrolling_inside": ["S5"]}
2 double click on Maryam: chat 95ac3b43 opened; top right line 'Maryam · Account S2 · made-up customer' (bold 'Maryam'); placed {"row_right": 1900, "whose_right": 1900, "whose_left": 1519, "change_right": 211, "same_line": true}
3 Staff and back: chat 95ac3b43 is there; the line reads 'Maryam · Account S2 · made-up customer'
4 Change customer: 6 cards ['S1', 'S2', 'S3', 'S4', 'S5', 'D1']; the line is empty
5 one click on Rashid: picked (D1 marked), no chat started
6 Start the chat: chat 0a7782b0 opened on D1; the line reads 'Rashid · Account D1 · made-up customer'
7 Change customer, Enter on Salem's card: chat fdca6dcd opened; the line reads 'Salem · Account S1 · made-up customer'
failed loads: ['401 /staff/api/me'] (1 in all)
console errors: 2; excused by order 44 v2's stop 2 ruling 2 (['/favicon.ico', '/staff/api/me']); any other: 0 []
done: order 56 walk passed; 9 shots in docs/report-back/order56-shots
```
Shots in `docs/report-back/order56-shots/` (sideways overflow in px; whether the page scrolls):

| Shot | Sideways | Page scrolls | Cards scrolling inside |
|---|---|---|---|
| customer-cards-en-1920x1080 | 0 | no | S5 |
| customer-cards-ar-1920x1080 | 0 | no | S5 |
| customer-chat-1920x1080 | 0 | no | |
| customer-cards-en-1366x768 | 0 | no | S2, S3, S4, S5, D1 |
| customer-cards-ar-1366x768 | 0 | no | S2, S3, S4, S5, D1 |
| customer-chat-1366x768 | 0 | no | |
| customer-cards-en-390x844 | 0 | yes (3205 px, as ordered) | none |
| customer-cards-ar-390x844 | 0 | yes (3175 px, as ordered) | none |
| customer-chat-390x844 | 0 | no | |

The older walks (`order56/walks56.sh`, `order56/walks56.log`, one log each in `order56/walks/`): 11 exit 0. `walk_look_mic` exit 1, `15 of 26 checks passed`; its misses are exactly the 11 A.7d lines the stop 3 ruling of order 44 v2 accepted (customer en and ar steps 1 to 4, staff steps 1 to 3), no other FAIL line. The shots they rewrote were put back from git (`git checkout` on their ten folders).

**7. The key scan last** (`tests/test_pipeline_security.py`, after the last commit, before the PR): **5 passed** (run after the commit `3f08296`, and again after the commit that wrote these lines: see below).

**8. `origin/final` merged in before the push if it moved:** it did not move (`cfc4aa7` at push time), so no merge. PR: https://github.com/SHRA1M/onyx-hackathon-build/pull/76 into `final`. **Not merged.**

## What differs from the order, and why

- **Noura's card does not fully fit at 1920 x 1080.** With the order's sizes (labels 0.8rem, values 1rem, 0.7rem between facts, two equal rows), her six facts need about 478 px and a row holds 372 px. Her card scrolls inside itself (a scroll bar shows); the page does not scroll. The order names inside scrolling only for 1366 x 768. To come close I took the spacing the order leaves open: line height 1.25 on labels and 1.35 on values, card padding 0.7rem, 0.5rem under the name, the start form's top and bottom padding 0.7rem on wide screens. With that, Hind's card fits; only Noura's last two facts (PHONE, LANGUAGE AND SIGN-IN) sit below her card's edge at 1920 x 1080. **Open for hq:** accept, or choose one (for example a smaller value size on wide screens, or Noura's card placed where it can be taller).
- **On a phone the "whose chat" line sits beside "Change customer" in 0.8rem text** (both the button and the line), so the chat keeps the window. Built first at full size, the line took two lines under the button and pushed the chat 63 px past an 844 px window, which order 44 v2 had at 844 of 844. Now 844 of 844 again. The walk now checks that the open chat never scrolls the page at the three sizes.
- **In Arabic, the bottom row stays left to right** like the cards (the "on sale" line on the left, the language choice and "Start the chat" on the right, as the order places them); inside that group the label and the list follow the page's direction.
- **Space on a focused card starts the chat, as Enter does** (the order names Enter). Reason: order 34's test allows one keydown handler in `chat.js`, so the card listens for a keyboard click, which Enter and Space both make (done means 5).
- The walk adds one step to the order's list: Enter on Salem's card starts a chat on S1 (the order's step 4 asks for Enter; the walk proves it).
- Labels are stored in capitals exactly as the order's table writes them ("PLAN"), not turned to capitals by style.

## Decisions taken

- New keys: `card_<id>_label_<n>`, `card_<id>_value_<n>`, `chat_whose_suffix`; the old `card_<id>_<n>` keys are gone; `card_<id>_name`, `card_account`, `cards_above`, `cards_below`, `change_customer` kept (the last two with order 56's words). All English only, read with `Onyx.TL(key, "en")` as before.
- The "whose chat" line takes the account id from the chat's own view (`subscriber` in the answer to a start and to every `GET /api/chat/<id>`), so it is rebuilt after a change of tab with nothing new stored or sent.
- The double click and Enter go through `requestSubmit()` on the start form: the same path as the button, so a double click does exactly what the button does.

## The seven layers (`_reference/llm-agents.md`)

All as shipped and untouched: prompt, grounding, gate, identity, injection defence and masking, cost cap, trace. This order adds no call to a model and no input that reaches one. Where that is seen: the four changed files are page files and page text; `live.py`, `gate.py`, `server.py`, `demo.json` and every prompt and rule file hash equal before and after (done means 2); the name "Rashid" is page text only, and `test_final_order_14i.py` (unchanged, passing) still proves the record's name never goes to the model.

## Open questions for hq

1. Noura's card at 1920 x 1080 (above): accept her card scrolling, or rule a change.
2. At 1366 x 768 five of the six cards scroll inside themselves (allowed by the order). If the judges' laptops are 1366 wide, hq may want the cards shorter there.

## For Iyas's look

Start the practice copy on the mock with this line, then open http://127.0.0.1:8000/

//
cd D:\Projects\engineering\onyx-pages; $env:PYTHONPATH="D:\Projects\engineering\onyx-pages"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//
