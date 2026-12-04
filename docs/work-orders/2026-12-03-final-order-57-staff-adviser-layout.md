# Final order 57: the staff page and the adviser desk use the whole window (Fable, 2026-12-03)

**Decided by Iyas, 2026-12-03** (`iyas-look-44-v2-2026-12-03.md`, items 8 to 11): before a case is opened the staff page shows a narrow list on the left and nothing else; the whole window must be used. With a case open: cases left, the chat in the middle, the adviser on the right. On the adviser desk the "Customer file" box (S1 to D1) should not be there: the desk is where a staff member asks about any rule. The desk also uses only part of the screen.

**The one task:** the layout of `/staff` and `/adviser`, and the desk without its customer file box. Check: Iyas looks once. One round.

**Not started until PR #73 (order 44 v2) is in `final`.**

## The ruling, short

Read for it: his 16 points; orders 40 and 40c (why the box exists); `staff.html` and `adviser.html` whole; the outline of `page.css`; the shots `order44v2-shots/staff-case-open-1920x1080.png` and `adviser-desk-1920x1080.png`. `staff.js` and `adviser.js` were not opened. Nothing was run. No research: page layout on code that works.

1. **Staff, no case open: the cases fill the window.** The list becomes a grid of case tiles across the full width. When a case is opened the page becomes the three parts it has today at wide sizes: cases left, the chat in the middle, on the right the code's reasons with the adviser under them. That open view already matches his picture and is not redrawn.
2. **A way back.** With a case open, one plain button "All cases" shows the full grid again. It only hides the case view; the case stays open on the server.
3. **A case tile leads with who it is:** "Maryam · Account S2 · English" in bold, and under it the line the row has today, unchanged.
4. **Why the "Customer file" box exists (order 40, ruling 2):** a desk chat is built on the same session code as a customer chat, and that code needs an account to start. A session with no account was not built, so as not to touch the core days before Dubai. That still holds.
5. **So the box is taken out of sight, not out of the code.** Every desk chat starts on the account the box already starts on today (the first in the list). The page says what the desk is for, and sends a question about one customer's case to the Staff page, where the adviser reads that customer's chat.
6. **The adviser desk fills the window:** the question and answers on the left, the open customer chats on the right, no blank band.
7. **The two text links under the banner come off** ("Adviser desk" on `/staff`, "Cases" on `/adviser`). The bar of tabs does that job since order 44 v2.
8. **Phones, the adviser desk:** under 64rem the desk is one column, so it fits a phone. This closes the adviser-desk half of the phone question left open with order 50.

**What the best product designer here would refuse:** a control that asks the user for something the task does not need (the file box), and a second, different drawing of the open case. Neither is built.

---

## The order

Worktree `D:\Projects\engineering\onyx-server`, new branch `final-staff-adviser-layout`, cut from the head of `origin/final` after PR #73 is merged. The repo's own Python by its full path. `kb/index-bilingual/`, `kb/sources/`, `kb/chunks-full/` and `runs/local/teammate-try-2026-11-28/` copied in from the main folder if they are not there. Built on Opus, in a fresh session. One task, one round. When the report-back is written, the session stops.

**Sources allowed:** this file; `iyas-look-44-v2-2026-12-03.md`; orders 40, 40c, 44 v2, 46, 48 and their report-backs and rulings; the repo. If something needed is not in them, stop and ask.

**Time:** about 2 hours plus one full suite run (one file per process, one half at a time). Print a line after each numbered step and after each suite file. If the suite prints nothing new for 10 minutes, stop it and report the last line.

**Another window (order 56) is editing the customer parts of the same files.** In `page.css`, this order's rules stay inside the staff and adviser blocks (`.staff`, `.adviser-desk`, `#desk`, `#case-view`, `.cases`); in `page_text.json`, only the new keys below. Touch no customer line and no `card_` key (read them, do not edit them).

### Step 1: fit check, printed before any edit

1. Head of `origin/final`; that PR #73's merge is in it. If not: stop.
2. How `staff.js` draws a case row (the fields it has: account, language, kind) and how it shows and hides `#case-view`, with line numbers.
3. How `adviser.js` starts a desk chat: which account it sends when the box is untouched, and that "New chat" reads the box's value.
4. **What of the account record reaches the adviser's prompt in a desk chat** (from the code, with line numbers; no model call). Reported under "For hq"; not a stop.
5. Every test and walk script that pins `#subscriber` on `/adviser`, the two page links (`link_adviser_desk`, `link_cases`), the case row's text, or the staff layout. Listed by name.
6. The thread's height on `/staff` (case open) and `/adviser` at 1366 x 768 today, measured.

### Step 2: the staff page (`staff.html`, `staff.js`, `page.css`)

- **No case open, 64rem and wider:** the cases panel takes the full width and the height left under the banner. Its list is a grid of tiles, each at least 20rem wide, as many across as fit. A tile: the bold line, the row's line of today, the "Open" button. The panel scrolls inside itself when the tiles do not fit.
- **No open case at all:** the line the page shows today (`no_cases`), centred in the panel. Its words do not change.
- **A case open:** the layout of today at every width (cases left 16 to 22rem, the case view beside it; its two columns at 80rem and wider). The cases column shows the same tiles, one under another.
- **The bold line:** the customer's name from the key `card_<account>_name` (lower case id, as the customer page reads it), then " · Account S2 · English" (or "Arabic"). If the key for an account is missing, the bold line is "Account S2 · English".
- **"All cases":** a plain button in the case view's first heading row, right end. It hides the case view and shows the full grid. It sends nothing to the server. Opening a tile shows the case again as today.
- The link line under the banner (`link_adviser_desk`) is removed from the page.
- Sizes, fonts and colours as they are. No new colour.
- Order 44 v2's stop 2 measures hold: at 1366 x 768 with a case open, "Close the case" is reachable, the thread is at least 120 px, sideways overflow 0 px.

### Step 3: the adviser desk (`adviser.html`, `adviser.js`, `page.css`, `page_text.json`)

- `main` has no width cap: at 64rem and wider, the "Ask the adviser" panel takes all the width left beside a 24rem "Customer chats" column, and both take the height left under the banner.
- Under 64rem: one column, "Ask the adviser" first, "Customer chats" under it. No sideways overflow at 390 x 844.
- The label "Customer file" and its box stay in the page and are put out of sight the way order 44 v2 did for the customer page's list (clipped, not `display: none`; `tabindex="-1"`, `aria-hidden="true"`), so every script that uses the box still works. Its value stays the one it has today when untouched.
- Under the heading "Ask the adviser", one new line, key `adviser_desk_about`, English: "Ask about any rule in the knowledge base, or paste a letter from an authority. For a question about one customer's case, open the case on the Staff page: there the adviser reads that customer's chat."
- While the thread is empty it shows one grey line, key `adviser_desk_empty`, English: "Your questions and the adviser's answers appear here."
- "New chat" stays, at the right end of the heading row.
- The link line under the banner (`link_cases`) is removed from the page.
- No word of an answer, of the verdict line, or of a held answer changes.

### Step 4: tests and a walk

- New `tests/test_staff_adviser_layout_57.py`, mock only: (1) `/adviser` holds the two new lines with these exact words, and the box is in the page with `aria-hidden="true"`; (2) a desk chat started with the box untouched is on the account fit check 3 printed, and the ask goes through the same route as before; (3) neither page holds the removed link line; (4) the staff page's script builds the bold line from the `card_` name key (checked on S2 and on an id with no key).
- One walk on the mock in a browser, `scripts/walk_staff_adviser_57.py`: Customer, Maryam, start, send a message that is handed over; Staff, sign in: the grid is as wide as `main` (measured, printed); open the case: three parts; "All cases": the grid again; open it again; Adviser desk: the two lines, no visible box, ask one question: an answer with its verdict line; the desk's "Open" on a customer chat lands on `/staff` with the case open. Console: only the two messages the stop 2 ruling of order 44 v2 excused. Last line printed.
- Shots in `docs/report-back/order57-shots/` at 1920 x 1080, 1366 x 768 and 390 x 844: staff with no case open (two cases waiting), staff with a case open, the adviser desk empty, the adviser desk with one answer. For each: sideways overflow in pixels, and the thread's height.
- Order 46's close walk, `shots_closed_cases_48.py` and the walk scripts fit check 5 named run on the mock, each last line printed; `walk_look_mic.py` is held to the accepted list of order 44 v2's stop 3 ruling (11 A.7d misses, those steps, nothing else), with this exception named now: removing the link line may turn the three staff A.7d misses into the same three misses with other counts. Any new failing check: stop. Their rewritten shots put back from git.

## Done means (each run, output in the report-back)

1. The six fit check prints.
2. `git diff origin/final --stat`. Under `onyx/`: `pages/staff.html`, `pages/staff.js`, `pages/adviser.html`, `pages/adviser.js`, `pages/page.css`, `data/page_text.json` only. sha256 of `live.py`, `gate.py`, `server.py`, `data/demo.json`, every prompt and rule file: equal before and after.
3. The new tests pass, prints shown.
4. **The freeze logs replay equal:** 131 of 131.
5. **The full suite: 0 failed.** Counts printed. An existing test may be edited only if fit check 5 named it; each edit printed, old and new line. A test that pins session behaviour passes unedited.
6. The walk's last line; the shots' paths and measures; a plain line: does `/staff` and does `/adviser` fit a phone, yes or no.
7. **The key scan last** (`tests/test_pipeline_security.py`) after the last commit, before the PR: 5 passed.
8. `origin/final` merged in before the push if it moved (order 56 may have merged: both sides of `page.css` and `page_text.json` kept). PR into `final`. **Not merged.** It waits for Iyas's look.
9. Report-back at `docs/report-back/2026-12-03-final-order-57-staff-adviser-layout.md`. It opens with what changed in five plain lines. Its last lines give this start line between `//` lines, with the addresses `http://127.0.0.1:8000/staff` and `http://127.0.0.1:8000/adviser`:

`cd D:\Projects\engineering\onyx-server; $env:PYTHONPATH="D:\Projects\engineering\onyx-server"; uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with sentence-transformers==6.2.0 python -m onyx serve --visitor-chats 999 --visitor-messages 9999 --day-chats 9999`

A check that was not run is reported as not run.

## Limits

- No model call. USD 0.
- No change to `live.py`, the gate, `server.py`, a prompt, a rule, `demo.json`, the customer page, the judges' page, the staff sign-in or the site door. No recorded log edited or re-recorded.
- No session without an account is built. The desk's route, its spend counting and its gate are untouched.
- No case, reply, close or adviser behaviour changes. "All cases" changes only what the page shows.
- No Arabic written. No word outside this order's. No new colour, font or logo.
- One round. After the report-back nothing more is changed until Iyas has looked.
- The seven layers of `_reference/llm-agents.md`: all as shipped and untouched (prompt, grounding, gate, identity, injection defence and masking, cost cap, trace). This order adds no call to a model and changes no input that reaches one: a desk chat starts on the same account as before. Fit check 4 says what of that account reaches the adviser.

## Stop and ask when

- PR #73 is not in `final`.
- The desk cannot start a chat with the box out of sight, or a script that uses the box cannot work with it clipped.
- The stop 2 measures of order 44 v2 cannot be kept at 1366 x 768.
- A test that pins session behaviour fails, a freeze log does not replay equal, or `walk_look_mic.py` shows a failing check outside the exception named in step 4.

## For hq (in the report-back)

- What fit check 4 found: if facts of the first account's record reach the adviser's prompt in a desk chat, name them. Fable then rules whether the desk needs an account with an empty record.
- Still owed and not measured: an ask on the desk (order 40, ruling 7; order 40b).
