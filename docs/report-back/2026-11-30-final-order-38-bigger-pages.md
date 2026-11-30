# Final order 38: both pages bigger, the chat fills the screen (report-back)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-38-bigger-pages-2026-11-30.md`. Ruling: `gaps-and-pages-ruling-2026-11-30-fable.md`, section 4. Built on Opus, 2026-11-30, branch `final-bigger-pages` from `final` at `5e49ae8` (orders 37 and 37b merged). One round. No model call, USD 0. **Not merged: waits for Iyas's look.**

## In plain words

- **Customer page:** the chat now fills the window under the banner, edge to edge less a small margin. The messages scroll inside their own box with a scroll bar always shown (on the left in Arabic). The newest message is at the bottom and the box moves to it by itself. The message box, Send and Speak stay fixed at the foot of the window.
- **On a wide screen the offer, the code box and "File a complaint" sit beside the messages, not under them.** When they show is unchanged (order 25b-1's rule).
- **Staff page:** uses the whole width. The list of chats, the case, the chat and the adviser's answer each scroll inside their own box. The page itself stays inside the window from 1024 px wide; below that it stacks and the page scrolls, as before.
- **Sizes:** body text 20 px, chat messages 22 px, buttons and boxes 20 px, the banner 20 px, small notes 17 px.
- **One thing for Iyas to judge:** at 1366 x 768 the staff page's chat box is small (about two messages show; the rest scrolls). Nothing is cut off. Shot: `docs/report-back/order38-shots/staff-en-held-answer-1366x768.png`.

## Fit check (step 1)

1. The two pages: `onyx/pages/customer.html`, `staff.html`; their styles: `onyx/pages/page.css`; their scripts `chat.js`, `staff.js`, `common.js`.
2. No test pins a size, width or position. The walk scripts set window sizes only (`scripts/walk_words_buttons.py`, `walk_look_mic.py`, `walk_beside_gap_36.py`, `walk_held_answer_36.py`); `walk_look_mic.py` checks no sideways scroll at 390 wide.
3. Order 25b-2's look lives in the same `page.css`.

## What changed

`onyx/pages/page.css` only (78 lines in, 4 changed):
- `html { font-size: 125% }`: 20 px, every rem-based size and space with it.
- `.line .said` 1.1rem (22 px); `.cases button` and `.case h3` from 0.9 and 0.95rem to 1rem.
- A layout block at the end (marked "Final order 38"): the customer page a full-window column, the message list `overflow-y: scroll`, the controls beside it from 64rem (1024 px) wide; the staff page a full-window grid from 64rem, the case view in two columns from 80rem (1280 px): case details and chat on one side, the adviser's answer on the other, both boxes to type in at the foot.

Nothing else on the pages: HTML and scripts untouched (the existing `scrollIntoView` in `chat.js` already moves the list to the newest message).

## Done means

1. **`git diff final --stat`:** `onyx/pages/page.css`, `CHANGELOG.md`, `scripts/shots_bigger_pages_38.py`, the 14 shots in `docs/report-back/order38-shots/`, the logs in `docs/report-back/order38-suite/`, this file. `git diff final -- onyx/` touches `page.css` only; no `.py` under `onyx/` changed.
2. **Texts unchanged:** sha256 before and after, the same:
   - `onyx/data/page_text.json` `f811c96afad7e9975f9c7a2d73f88dfafe5fad267142566d2747e86cb62a5dd9`
   - `customer.html`, `staff.html`, `chat.js`, `common.js`, `staff.js`: each equal to its hash before the edit (the after hashes in `docs/report-back/order38-suite/hashes-after.txt`).
   - `walk_look_mic.py` A.7d compared the visible words of the customer page (en, ar, 4 steps each) and the staff page (3 steps) with the page before order 25b-2: **equal at all 11** (7 to 61 text nodes each).
3. **Shots** (`scripts/shots_bigger_pages_38.py`, mock, real server, scroll bars shown), `docs/report-back/order38-shots/`, each at `1920x1080` and `1366x768`:
   - `customer-en-long-chat-<size>.png`, `customer-ar-long-chat-<size>.png`: 22 messages; per shot: `overflow_y scroll`, `scrolls true`, `newest_last_visible true`, `at_bottom true`, `page_taller_than_window false`, `sideways false`, messages 22 px, body 20 px; direction `rtl` in Arabic. The message box's foot sits 66 px above the window's foot (the speech note under it).
   - `customer-en-offer-<size>.png`, `customer-en-code-box-<size>.png`: the offer panel, then after "accept" the code box (order 25b-1 shows one at a time). The same checks pass.
   - `staff-en-chat-and-adviser-gap-beside-<size>.png`: a chat open, an adviser answer with its gap line.
   - `staff-en-held-answer-<size>.png`: the held answer of `walk_held_answer_36.py` (recorded L1 reply).
   - `staff-ar-chat-and-adviser-gap-beside-<size>.png`: the Arabic chat, the Arabic label of the gap line (`walk_beside_gap_36.py`'s recorded G3 reply).
   - Every staff shot: `page_taller_than_window false`, `sideways false`, `case_view_cut []` (no part cut off), chat, answer and case list `overflow-y: scroll`, body and buttons 20 px.
4. **Walk scripts on the mock** (log `docs/report-back/order38-suite/walks.log`), each exit 0, last line:
   - `walk_words_buttons`: `14 screenshots in docs/report-back/order25b1-shots`
   - `walk_look_mic`: `26 of 26 checks passed`
   - `walk_beside_gap_36`: `shot docs/report-back/order36-shots/staff-adviser-gap-beside-ar.png`
   - `walk_held_answer_36`: `shot docs/report-back/order36-shots/staff-adviser-held-en.png`
   - Their rewritten shots of orders 25b-1, 25b-2 and 36 were put back from git (`git checkout`), so those orders' records stay as they were.
5. **Full suite: 3,232 passed, 0 failed, 5 skipped, 10 xfailed** (109 files, one process per file, `docs/report-back/order38-suite/suite-after.log`). No test edited. Same counts as order 37b.
6. **Branch pushed, PR opened into `final`. Not merged.** PR number in the session's last message.
7. This file.

Free memory before the suite: 4,876 MB. The run notes' 5,000 line is for paid runs (Iyas allowed 4,400 to 4,900); this suite is free. It ran to the end.

## Not done or not checked

- The staff page under 1024 px wide stacks and scrolls as before; not shot (the order asks for 1920 and 1366).
- The staff chat does not move to its newest message by itself (the order asks this of the customer page only; no script changed).
- Shots were taken in headless Chromium 1243 with its scroll bars turned on; a real Chrome on Windows shows the same classic bars.

## See it yourself on the mock

The branch `final-bigger-pages` is the one checked out in the repo now. Open a PowerShell window (not Claude Code: the server keeps running and would hold the session), paste this line, and wait about a minute for the line that starts "Mizan demo server" (mock model, no cost):

//
cd D:\Projects\engineering\onyx-hackathon-build; uv run --with sentence-transformers==6.2.0 python -m onyx serve
//

Then open the customer page at http://127.0.0.1:8000/ and the staff page at http://127.0.0.1:8000/staff (the staff passcode is the one already saved in `.env`). On the mock the assistant answers nothing useful; type a message and the chat goes to the staff page, where a reply from staff fills the chat. Stop the server with Ctrl+C.
