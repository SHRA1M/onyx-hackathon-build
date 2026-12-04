# Report-back: final order 60, each customer card tells its story and says what to try (Opus, 2026-12-03)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-60-customer-cards-tell-the-story-2026-12-03.md`. Worktree `D:\Projects\engineering\onyx-pages`, branch `final-customer-cards` (PR #76 grows), on order 56's head `1889ca4`. **Done. PR #76 updated, not merged: it waits for Iyas's look.** No stop was needed. No model call, USD 0.

## What changed, in five lines

1. Each customer card now has three labelled parts: PLAN, THE SITUATION (what happened to this customer, in one or two plain sentences) and TRY ASKING (a first message to type).
2. Every "try asking" line is a message we have already run: copied word for word from Maryam's and Noura's scenario files and from the typed test set of 2026-11-21 (Salem, Rashid, Hind, Khalid). A test checks each one against its source.
3. The line above the cards says four customers are in a situation UAE law covers, two are ordinary, and the visitor may chat about the situation or anything else. The line at the foot now holds only the price list; Sahab's marketing partner moved into Hind's card.
4. The button reads "← Change customer".
5. On a wide screen (1920 x 1080) the six cards fit, page still; Noura's card hides 3 px (its bottom padding; all her words show). On a 1366 x 768 laptop every card scrolls inside itself and the "try asking" line is below the fold of every card: open for hq.

## Done means, one by one

**1. The four fit check prints.** In full in `docs/report-back/order60/fit-check.md`, written before any edit. In short: (1) branch head `1889ca4`, `origin/final` `cfc4aa7` (unchanged since order 56), PR #76 OPEN and it did not move (`cfc4aa7` at push time), so no mergeABLE. (2) Every figure, date, name and reference in the table's sentences and the two lines has its `demo.json` field (table with field and value for each); none needed asking. (3) The six "try asking" lines, compared by script with `==`: S1 = typed set J01 `say[0]`, S2 = `S2.json` step 2, S3 = J13, S4 = J17, S5 = `S5.json` step 3, D1 = J05; all `True`, and each chat or scenario is on the same account as the card. (4) Pinning files: `tests/test_customer_cards_56.py` (all three tests), `tests/test_four_tabs_44.py` (tables and test 5; test 4 reads every `card*` key for English only and holds unedited), `scripts/walk_customer_cards_56.py` (pins no card word; writes shots to order 56's folder). `walk_four_tabs_44.py` and `walk_look_mic.py` click `#change` by id and compare no card word.

**2. `git diff origin/final --stat`:**
Under `onyx/`, against `origin/final` (order 56 and order 60 together, as PR #76 carries them):
```
 onyx/data/page_text.json | 52 +++++++++++++++++++++----------------------
 onyx/pages/chat.js       | 46 +++++++++++++++++++++++++++++++++-----
 onyx/pages/customer.html | 14 +++++++-----
 onyx/pages/page.css      | 58 +++++++++++++++++++++++++++++++++++++++---------
 4 files changed, 123 insertions(+), 47 deletions(-)
```
This order alone, against order 56's head `1889ca4` (the report-back is committed after this):
```
 CHANGELOG.md                                       |   1 +
 .../order60-shots/customer-cards-ar-1366x768.png   | Bin 0 -> 123446 bytes
 .../order60-shots/customer-cards-ar-1920x1080.png  | Bin 0 -> 224349 bytes
 .../order60-shots/customer-cards-ar-390x844.png    | Bin 0 -> 262471 bytes
 .../order60-shots/customer-cards-en-1366x768.png   | Bin 0 -> 121333 bytes
 .../order60-shots/customer-cards-en-1920x1080.png  | Bin 0 -> 222157 bytes
 .../order60-shots/customer-cards-en-390x844.png    | Bin 0 -> 260924 bytes
 .../order60-shots/customer-chat-1366x768.png       | Bin 0 -> 58814 bytes
 .../order60-shots/customer-chat-1920x1080.png      | Bin 0 -> 61078 bytes
 .../order60-shots/customer-chat-390x844.png        | Bin 0 -> 45132 bytes
 docs/report-back/order60/cards-tests.log           | 666 +++++++++++++++++++++
 docs/report-back/order60/fit-check.md              |  68 +++
 docs/report-back/order60/readers-files.txt         |  41 ++
 docs/report-back/order60/readers.log               |  44 ++
 docs/report-back/order60/readers60.sh              |  13 +
 docs/report-back/order60/sha256-before.txt         | 129 ++++
 docs/report-back/order60/test-and-walk-edits.diff  | 313 ++++++++++
 docs/report-back/order60/tests-on-order56-head.log |   5 +
 docs/report-back/order60/walk60.log                |  19 +
 onyx/data/page_text.json                           |  73 +--
 onyx/pages/chat.js                                 |  13 +-
 onyx/pages/page.css                                |   6 +-
 scripts/walk_customer_cards_56.py                  |   4 +
 tests/test_customer_cards_56.py                    |  57 +-
 tests/test_four_tabs_44.py                         | 167 +++---
 25 files changed, 1461 insertions(+), 158 deletions(-)
```
Under `onyx/`: `pages/chat.js`, `pages/page.css`, `data/page_text.json` (and order 56's `pages/customer.html`; this order did not need to change it). sha256 of the other 129 tracked files under `onyx/` and `docs/judges/` (`order60/sha256-before.txt`, taken before the first edit, checked with `sha256sum -c` after the last): **129 OK, 0 differ**. That covers `demo.json`, the scenario files, the typed sets, `live.py`, `gate.py`, `server.py` and every prompt and rule file.

**3. The card tests and `test_four_tabs_44.py`** (`order60/cards-tests.log`): **9 passed, 0 failed.** Prints:
```
6 cards, 18 parts: every name, label and part equals order 60's table; the 6 'try asking' lines equal their source messages word for word
'Demo subscriber D1': in none of 12 page files and none of 149 page text keys
no card_<account>_<n>, _label_<n> or _value_<n> key left in page_text.json (149 keys); chat.js reads none
customer page: the bar, the cards and 'Change customer' are dir=ltr in markup and style; their 31 words are English only and read in English in both page languages
12 plan and situation sentences and the lines above and below equal order 60's; 20 figures and dates each stand in the demo.json field that bears them out; 6 'try asking' lines equal their source messages word for word
the generator wrote the same 4 files twice, with the bar; tests/test_judges_42.py: 36 passed in 3.16s
```
Test first: the rewritten tests run on order 56's head (`1889ca4`, a throwaway checkout): **3 failed, 1 passed** (`order60/tests-on-order56-head.log`): the three about this order's words fail, the unchanged D1 name test passes.

The test edits, old and new (full diff in `order60/test-and-walk-edits.diff`):
- `test_four_tabs_44.py`: `ABOVE`, `BELOW`: order 56's two lines, replaced by order 60's. `CARDS`: was `{id: (name, [(label, value), ...])}`; now `{id: (name, plan, situation, try)}`, order 60's table. New `LABELS` (PLAN, THE SITUATION, TRY ASKING). `BORNE`: was one row per fact (23); now one row per plan and per situation (12), each listing every field its sentence draws on. `BORNE_BELOW`: Dunes Retail removed (now in S3's situation row). New `TRY_SOURCES` and `_try_source()`: the file and the place of each "try asking" line. Test 5: reads `card_<id>_plan`, `_situation`, `_try` in place of `_label_<n>`/`_value_<n>`, checks the three label keys and "← Change customer", keeps the check that every figure and date stands in `demo.json`, and adds: each "try asking" line equals its source message, and the source is on the card's account.
- `test_customer_cards_56.py`: test 1 now checks the three parts per card against the table, each "try asking" line against its source, the labels, "← Change customer", and that `chat.js` builds the parts in order with the line in quotation marks. Test 2 unchanged. Test 3 now also finds no `_label_<n>` or `_value_<n>` key and no reader of them in `chat.js`.
- `scripts/walk_customer_cards_56.py`: new `--shots <folder>` option; without it the walk writes where it did. Steps unchanged.

**4. Freeze logs and full suite: not run**, by Iyas's decision of 2026-12-03 in the order (they run once, on `final`, after orders 59 to 62 are merged).

**5. Every test file that reads a changed file** (any test that names `chat.js`, `page.css`, `page_text`, `PAGE_TEXT` or the pages folder: 41 files, list in `order60/readers-files.txt`), one pytest process per file (`order60/readers60.sh`, log `order60/readers.log`): **41 files, 0 failed: 677 passed, 2 skipped.** Two files (`test_adviser_desk_chats_40c.py`, `test_closed_cases_number_48.py`) first skipped whole because the runner lacked Playwright; run again with Playwright laid over, as order 56 ran them: 6 passed and 4 passed. The 2 skipped are in `test_gaps.py` (98 passed, 2 skipped), the same as in order 56's suite run.

**6. The walk and the shots.** `scripts/walk_customer_cards_56.py --shots docs/report-back/order60-shots` on the mock (`order60/walk60.log`), exit 0:
```
1 / at 1920 x 1080, measured: {"window": "1920x1080", "main_content_w": 1880, "grid_w": 1838, "form_w": 1880, "columns": 3, "rows": 2, "grid_bottom": 986, "bottom_row_top": 1002, "gap_px": 16, "form_bottom": 1068, "window_h": 1080, "page_scrolls": false, "sideways_px": 0, "cards_scrolling_inside": ["S5"]}
2 double click on Maryam: chat c660a03a opened; top right line 'Maryam · Account S2 · made-up customer' (bold 'Maryam'); placed {"row_right": 1900, "whose_right": 1900, "whose_left": 1519, "change_right": 234, "same_line": true}
3 Staff and back: chat c660a03a is there; the line reads 'Maryam · Account S2 · made-up customer'
4 Change customer: 6 cards ['S1', 'S2', 'S3', 'S4', 'S5', 'D1']; the line is empty
5 one click on Rashid: picked (D1 marked), no chat started
6 Start the chat: chat 6341d6f4 opened on D1; the line reads 'Rashid · Account D1 · made-up customer'
7 Change customer, Enter on Salem's card: chat 0ef67cfb opened; the line reads 'Salem · Account S1 · made-up customer'
shot docs/report-back/order60-shots/customer-cards-en-1920x1080.png: {"sideways_px": 0, "page_scrolls": false, "page_h": 1080, "window_h": 1080, "dir": "", "cards_dir": "ltr", "cards_scrolling_inside": ["S5"]}
shot docs/report-back/order60-shots/customer-cards-ar-1920x1080.png: {"sideways_px": 0, "page_scrolls": false, "page_h": 1080, "window_h": 1080, "dir": "rtl", "cards_dir": "ltr", "cards_scrolling_inside": ["S5"]}
shot docs/report-back/order60-shots/customer-chat-1920x1080.png: {"sideways_px": 0, "page_scrolls": false, "page_h": 1080, "window_h": 1080, "dir": "ltr", "cards_dir": "ltr"}
shot docs/report-back/order60-shots/customer-cards-en-1366x768.png: {"sideways_px": 0, "page_scrolls": false, "page_h": 768, "window_h": 768, "dir": "", "cards_dir": "ltr", "cards_scrolling_inside": ["S1", "S2", "S3", "S4", "S5", "D1"]}
shot docs/report-back/order60-shots/customer-cards-ar-1366x768.png: {"sideways_px": 0, "page_scrolls": false, "page_h": 768, "window_h": 768, "dir": "rtl", "cards_dir": "ltr", "cards_scrolling_inside": ["S1", "S2", "S3", "S4", "S5", "D1"]}
shot docs/report-back/order60-shots/customer-chat-1366x768.png: {"sideways_px": 0, "page_scrolls": false, "page_h": 768, "window_h": 768, "dir": "ltr", "cards_dir": "ltr"}
shot docs/report-back/order60-shots/customer-cards-en-390x844.png: {"sideways_px": 0, "page_scrolls": true, "page_h": 3775, "window_h": 844, "dir": "", "cards_dir": "ltr", "cards_scrolling_inside": []}
shot docs/report-back/order60-shots/customer-cards-ar-390x844.png: {"sideways_px": 0, "page_scrolls": true, "page_h": 3745, "window_h": 844, "dir": "rtl", "cards_dir": "ltr", "cards_scrolling_inside": []}
shot docs/report-back/order60-shots/customer-chat-390x844.png: {"sideways_px": 0, "page_scrolls": false, "page_h": 844, "window_h": 844, "dir": "ltr", "cards_dir": "ltr"}
failed loads: ['401 /staff/api/me'] (1 in all)
console errors: 2; excused by order 44 v2's stop 2 ruling 2 (['/favicon.ico', '/staff/api/me']); any other: 0 []
done: order 56 walk passed; 9 shots in docs/report-back/order60-shots
```
The first run failed at its last check: the open chat on a phone was 861 px in an 844 px window (the arrow, below). After the fix, the run above.
The shots, measured (sideways overflow in px; whether the page scrolls; cards that scroll inside, with px hidden from a separate measure):

| Shot | Sideways | Page scrolls | Cards scrolling inside |
|---|---|---|---|
| customer-cards-en-1920x1080 | 0 | no | S5 (3 px) |
| customer-cards-ar-1920x1080 | 0 | no | S5 (3 px) |
| customer-chat-1920x1080 | 0 | no | |
| customer-cards-en-1366x768 | 0 | no | all six: S1 103, S2 180, S3 231, S4 231, S5 257, D1 129 px |
| customer-cards-ar-1366x768 | 0 | no | the same six |
| customer-chat-1366x768 | 0 | no | (shows "← Change customer") |
| customer-cards-en-390x844 | 0 | yes (3775 px, as ordered) | none |
| customer-cards-ar-390x844 | 0 | yes (3745 px, as ordered) | none |
| customer-chat-390x844 | 0 | no (844 of 844) | |

**7. The key scan last** (`tests/test_pipeline_security.py`, after the last commit, before the push): **5 passed** (after the commit `ee41fc5`; run again after the commit of this file, before the push: its result is in PR #76's description).

**8. `origin/final` merged in before the push if it moved:** it did not move (`cfc4aa7` at push time), so no merge. PR #76 updated: https://github.com/SHRA1M/onyx-hackathon-build/pull/76. **Not merged.**

## What differs from the order, and why

- **Noura's card at 1920 x 1080 still scrolls inside, by 3 px**, after the order's fallback (values 0.95rem on wide screens, in the `min-width: 64rem` block). All her words show; the 3 px are the card's bottom padding. Reported as the order says; not a stop.
- **0.95rem applies from 64rem (1280 px) up**, so 1366 x 768 has it too: the order's "wide screens" is the same block the cards' grid already uses.
- **On a phone, the change row's gap is 0.5rem and the button's side padding 0.45rem** (was 1rem and 0.7rem). The arrow widened the button and pushed the "whose chat" line onto one more line: the open chat was 861 px in an 844 px window and the walk's own check failed. Now 844 of 844, as order 56 left it.
- **The quotation marks around the "try asking" line are added by `chat.js`**, not stored in the page text, so the stored line equals its source message byte for byte. They are the characters “ and ”; `chat.js` already held raw characters (order 56's "·").
- **`customer.html` is not changed**: the three parts and the arrow needed only `chat.js`, `page.css` and the page text.
- The order names "slanted or in the page's grey": I chose slanted (italic), in the card's own colour, for reading at a glance.

## Decisions taken

- Keys: three shared labels `card_label_plan`, `card_label_situation`, `card_label_try`; per card `card_<id>_plan`, `card_<id>_situation`, `card_<id>_try`. Order 56's `card_<id>_label_<n>` and `_value_<n>` are gone. `card_<id>_name`, `card_account`, `chat_whose_suffix` kept. All English only, read with `Onyx.TL(key, "en")` as before.
- Each part keeps order 56's drawing (a grey label, its words under it); the "try asking" part carries the class `card-try` for its slant.

## The seven layers (`_reference/llm-agents.md`)

All as shipped and untouched: prompt, grounding, gate, identity, injection defence and masking, cost cap, trace. This order adds no call to a model and no input that reaches one: the "try asking" line is page text only, not a button, and nothing is typed into the chat for the visitor. The changed files are page files and page text; every other file under `onyx/` hashes equal (done means 2).

## Open questions for hq

1. **At 1366 x 768 the "try asking" line is hidden on all six cards** until the visitor scrolls inside the card (103 to 257 px each). The order allows inside scrolling there, but a judge on a 1366-wide laptop sees PLAN and the start of THE SITUATION only. hq may want a rule for that size (for example a smaller type, or two rows that grow with the page scrolling).
2. Noura's card at 1920 x 1080 hides 3 px of padding (a scroll bar shows). Accept, or rule a small spacing change.

## For Iyas's look

Start the practice copy on the mock with this line, then open http://127.0.0.1:8000/

//
cd D:\Projects\engineering\onyx-pages; $env:PYTHONPATH="D:\Projects\engineering\onyx-pages"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999
//
