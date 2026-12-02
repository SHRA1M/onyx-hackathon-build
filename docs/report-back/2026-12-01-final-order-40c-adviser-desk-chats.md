# Final order 40c: the adviser desk lists the open customer chats (report-back)

What changed, in five lines:
1. `/adviser` now has a "Customer chats" column on the right, beside the desk chat. It says "You have N open customer chats." (or "No customer chat is waiting.") and lists one row per open case.
2. The rows are drawn by the staff page's own row function (`Onyx.caseRow` in `staff.js`), the same one the Cases page uses. The row is not written twice.
3. "Open" on a row goes to `/staff#chat=<id>`. The staff page opens that chat, with the customer chat and the adviser side by side as today, then takes `#chat=...` off the address.
4. The list refreshes every 1.5 seconds, the staff list's own period (one constant, `Onyx.casesPeriod`). A 401 signs the desk out. The desk chat itself (picker, "New chat", thread, question box) is unchanged.
5. No server change: `GET /staff/api/cases` already carried everything. Desk chats never appear in the list.

Branch `final-adviser-desk-chats`, cut from `final-adviser-desk` at `3908ba2`, because PR #63 is not merged. **PR #64 (https://github.com/SHRA1M/onyx-hackathon-build/pull/64), stacked on #63. Not merged.** Built on Opus. No model call, USD 0.

## Who answered each stop

No stop was raised, so nobody had to answer one. Each of the order's four stop conditions was checked:
- `GET /staff/api/cases` carries what the list needs: `cases` (each with `chat`, `subscriber`, `lang`) and `chats` (`onyx/server.py` 641 to 643). `server.py` is unchanged.
- The case row is shared, not copied (`caseRow(c, onOpen)`).
- The column fits at 1366 x 768 without the page growing (measured below).
- No session-behaviour test failed. All 131 freeze logs replay equal.

## Step 1: fit check (printed before any edit)

The full text is in `docs/report-back/order40c-suite/fit-check.txt`.
1. Base `final-adviser-desk` at `3908ba2`, with no tracked change. #63 is open.
2. The words live in `onyx/data/page_text.json`, read by `Onyx.T` through `/page_text.json`. `open_case` "Open", `no_cases` "No open cases.", `cases_heading` "Open cases, all open chats", `link_cases` "Cases", `link_adviser_desk` "Adviser desk".
3. The staff list refreshes in `staff.js` 184, `setInterval(poll, 1500)`.
4. Nothing on the staff page read `location` before this order.
5. These read the pages or the case list:
   - Tests: `test_adviser_desk_40.py` (1, 3), `test_enter_sends_34.py`, `test_server_25a.py` (3, page_text), `test_words_buttons_25b1.py` (1, 9), `test_look_mic_25b2.py::test_a7c[staff.html]`.
   - Walk scripts: `walk_words_buttons`, `walk_look_mic`, `walk_beside_gap_36`, `walk_held_answer_36`, `shots_bigger_pages_38`, `shots_handover_38b`, `shots_adviser_desk_40`. They click `#cases li button`, so the row's markup was kept exactly as it was.

## Step 2: what was built

- `onyx/pages/staff.js`:
  - `renderCases`' row became `caseRow(c, onOpen)` and is shared as `Onyx.caseRow`. The period is one constant, `CASES_PERIOD`, shared as `Onyx.casesPeriod`.
  - On load the page reads `#chat=<id>`. After the sign-in check, the first case list decides:
    - id in `chats`: the page calls `select(id)`.
    - otherwise: the page shows the notice `desk_chat_gone`.
  - Either way the fragment is removed with `history.replaceState`.
  - If the staff member is not signed in, the fragment is kept until a good sign-in, and then the same check runs.
- `onyx/pages/adviser.html`, `adviser.js`:
  - A new section `#desk-chats`: heading, count line, the line for no chats, the rows and the note. It is shown only while signed in.
  - It is refreshed by `GET /staff/api/cases` and never fetched while signed out.
  - The count is the number of different chats with an open case. There is one row per open case.
- `onyx/pages/page.css`:
  - The desk page's `main` becomes a two-column grid: the desk chat on the left, the chats column (22rem) on the right. The column scrolls inside itself.
  - The note uses the existing `--muted` colour. No new colour, font or size.
  - At 1920 the page's main area is now up to 1440 px wide (as on the staff page) instead of 46rem, to make room for the column.
- `onyx/data/page_text.json`: six English keys.

**One decision taken, for hq to confirm:** the order gives `desk_chats_count` two forms ("You have {n} open customer chats." and, for 1, "You have 1 open customer chat."). A page_text entry holds only `en` and `ar`, so the one-chat form is its own key, `desk_chats_count_one`, holding the order's exact words. No word outside the order's five was written.

**Why beside and not above:** at 1366 x 768 with order 38's 20 px text, the thread is 202 px tall. A block above would have pushed it under its 6rem floor (120 px). Beside, the thread stays 202 px, the same as under order 40.

## Step 3: checks

1. **New tests, mock only** (`tests/test_adviser_desk_chats_40c.py`, 6 tests; log `order40c-suite/new-tests.log`). Real server on a free port, pages in the walk scripts' Chromium:
   - `test_1`: no case: "No customer chat is waiting.", 0 rows. One chat: "You have 1 open customer chat.", 1 row. Two chats: "You have 2 open customer chats.", 2 rows.
   - `test_2`: a desk chat started; rows before 2, after 2; the desk id is not in `chats` or in any case.
   - `test_3` (three tests):
     - `/staff#chat=<listed id>`: the case view opens with `C-1` and the address ends `/staff`.
     - Unknown id: nothing opens, the notice says "That chat is no longer open." and the hash is empty.
     - Signed out with the fragment: the sign-in form shows; after sign-in the chat opens and the fragment is gone.
   - `test_open_on_a_desk_row...`: "Open" on the desk lands on `/staff` with that chat's lines shown.
   - Order 40's `test_adviser_desk_40.py` passes unedited (7 passed).
   - These tests need playwright. A plain `uv run pytest` skips that one file. The suite here ran with `--with playwright==1.57.0` (`order40c-suite/chunk.sh`).
2. **The walk on the mock** (`scripts/walk_adviser_desk_chats_40c.py`, `order40c-suite/walk.log`), at both sizes:
   1. Sign in.
   2. A customer chat on S2 sends "Add the UK bundle."; care returns nothing, so it is handed to a person.
   3. `/adviser` shows "You have 1 open customer chat." and the row `S2 en, C-1: handover, escalate_to_human`.
   4. "Open" lands on `/staff` with the case view and `C-1`.
   5. Back on `/adviser`: two questions with no case get 2 answers.

   Last line: `done: 6 shots in docs/report-back/order40c-shots, walk passed at both sizes`.
3. **Shots** (`docs/report-back/order40c-shots/`), with the measured heights:

   | Shot | Window | Page | Taller? | Sideways? | Thread |
   |---|---|---|---|---|---|
   | desk-no-chats-1920x1080 | 1080 | 1080 | no | no | 514 px |
   | desk-one-row-1920x1080 | 1080 | 1080 | no | no | 514 px |
   | staff-from-open-1920x1080 | 1080 | 1080 | no | no | |
   | desk-no-chats-1366x768 | 768 | 768 | no | no | 202 px |
   | desk-one-row-1366x768 | 768 | 768 | no | no | 202 px |
   | staff-from-open-1366x768 | 768 | 768 | no | no | |

4. **Earlier walk scripts on the mock** (`order40c-suite/walks.log`):
   - `walk_words_buttons` exit 0: `14 screenshots in docs/report-back/order25b1-shots`
   - `walk_look_mic` exit 1: `17 of 26 checks passed`. Every PASS and FAIL line is the same as under order 40 (`diff` empty). These are the same A.7d misses order 40 reported.
   - `walk_beside_gap_36` exit 0: `shot docs/report-back/order36-shots/staff-adviser-gap-beside-ar.png`
   - `walk_held_answer_36` exit 0: `shot docs/report-back/order36-shots/staff-adviser-held-en.png`
   - `shots_handover_38b` exit 0: `done: 12 shots in docs/report-back/order38b-shots`
   - `shots_adviser_desk_40` exit 0: `done: 8 shots in docs/report-back/order40-shots`
   - The shots these scripts rewrite (orders 25b-1, 25b-2, 36, 38b and 40) were put back from git.
5. **Full suite: 0 failed** (one process per file, `order40c-suite/suite.log`): 112 files, **3,254 passed, 0 failed, 5 skipped, 10 xfailed**. That is order 40's 3,248 plus the 6 new tests. **No existing test was edited.**
6. **Freeze logs** (order 37's `replay_check.py`, `order40c-suite/replay.log`): **ALL: 131 logs, 131 whole and equal, 0 not.**
7. **Branch pushed, PR #64 into `final-adviser-desk`, stacked on #63. Not merged.**
8. This file.

`git diff 3908ba2 --stat -- onyx` shows `page_text.json`, `adviser.html`, `adviser.js`, `page.css` and `staff.js` only. `server.py`, `live.py`, the gate, prompts and rules are unchanged.

## Notes and open questions for hq

1. `desk_chats_count_one` is a sixth key holding the order's own one-chat words (see above). hq may confirm or rule otherwise.
2. The rows show the case (subscriber, language, case id, kind, verb), as on the staff page. They do not show the chat's id, so two chats on the same customer file look alike in the list. The staff page has the same look today.
3. A fragment change alone (typing `#chat=...` on a staff page that is already open) does not reopen anything. The order says "on load", and "Open" from the desk always loads the page.
4. Merge order: #61, #62, #63, then #64.

## See it yourself on the mock

First close any old server on port 8000. Then open a PowerShell window (not Claude Code: the server keeps running), paste this line, and wait about a minute for the line that starts "Mizan demo server" (mock model, no cost):

//
cd D:\Projects\engineering\onyx-hackathon-build; git checkout final-adviser-desk-chats; uv run --with sentence-transformers==6.2.0 python -m onyx serve
//

The two addresses (the staff passcode is the one already saved in `.env`):
- Adviser desk: http://127.0.0.1:8000/adviser
- Staff page: http://127.0.0.1:8000/staff
