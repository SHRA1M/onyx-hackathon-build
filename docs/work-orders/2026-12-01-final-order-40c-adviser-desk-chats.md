# Final order 40c: the adviser desk lists the open customer chats (Fable, 2026-12-01)

**Decided by Iyas, 2026-12-01 (said twice, after looking at `/adviser` on the mock):** the adviser page shows the staff member the customer chats that are waiting ("you have N chats, click to open") and keeps the adviser chat with no case. This overrides section 4 of `player-shows-unseen-runs-ruling-2026-12-01-fable.md` ("no rebuild"). Fable wrote how.

## The ruling, short

Read for it: `onyx/pages/adviser.js` (whole), `onyx/pages/staff.js` lines 60 to 110, `onyx/server.py` lines 470 to 491 and 634 to 651, order 40 and its report-back. Nothing was run. No research behind it: it is a page change on code that works, not a fix for a failure.

**Ruled:**
1. **The smallest change that gives him what he asked.** The desk gets a list of the open cases, the same rows the staff page shows. "Open" on a row goes to the staff page with that chat already open, where the customer chat and the adviser sit together as today. The desk does not draw a customer chat itself: that would be the staff page built twice, days before the freeze tag.
2. **No server change.** `GET /staff/api/cases` already returns the cases and is behind the staff sign-in. A desk chat is still never listed.
3. **The words say "open", never "assigned to you".** A case is not given to one staff member in the code: every signed-in member sees every open case. The page must not say otherwise.
4. The desk chat itself (picker, "New chat", thread, question box) is not changed.
5. Staff pages are English only today, so the new words are English only.

---

## The order

Repo: `D:\Projects\engineering\onyx-hackathon-build`. Branch `final-adviser-desk-chats`, cut from `final` if order 40 (PR #63) is merged there; if it is not, from the head of `final-adviser-desk`, PR stacked on #63. Built on Opus. One task, one round. When the report-back is written, the session stops.

**Sources allowed:** this file, the repo. If something needed is not in them, stop and ask.

**Time:** about 1 hour plus one full suite run (one file per process). Print a line after each numbered step and after each suite file. If the suite prints nothing new for 10 minutes, stop it and report the last line.

### Step 1: fit check, printed before any edit

1. The base and its head. No tracked change.
2. Where the page words live (the file `Onyx.T` reads) and the text of the existing keys `open_case`, `no_cases`, `cases_heading`, `link_cases`, `link_adviser_desk`.
3. How the staff page refreshes its list (the timer and its period), with line numbers.
4. Whether anything on the staff page already reads the address (`location`). Print the answer.
5. Which tests and walk scripts read `adviser.html`, `adviser.js`, `staff.js` or the staff page's case list. Name each.

### Step 2: the build

**`onyx/pages/staff.js`**
- The one function that draws the case rows (`renderCases`' row) is offered to the desk the way order 40 offered `drawAdviser`: one drawing, used by both pages. Do not write the row twice. The function takes what "Open" does as an argument.
- On load, after the sign-in check, if the address ends in `#chat=<id>` and that id is in the list `GET /staff/api/cases` returns (`chats`), the page calls its own `select(id)`. An id not in the list: nothing is opened and the plain notice `desk_chat_gone` is shown. The fragment is then removed from the address (`history.replaceState`), so a refresh does not reopen it.
- Not signed in with a fragment: the sign-in form as today; after a good sign-in the same check runs.

**`onyx/pages/adviser.html`, `adviser.js`, `page.css`**
- Signed in, above or beside the desk chat (the builder's call, by what fits at 1366 x 768 without the page growing past the window): a block with the heading `desk_chats_heading`, one line `desk_chats_count` with the number of different chats that have an open case, and the rows, drawn by the staff page's function. With none: the line `desk_no_chats` and no rows.
- "Open" on a row goes to `/staff#chat=<id>`.
- The block refreshes on the staff page's own period, by `GET /staff/api/cases`. A 401 signs the page out as today. It never asks while the page is signed out.
- Sizes, fonts and colours as order 38 set them. No new colour.

**The words (English only; no other new word):**
- `desk_chats_heading`: "Customer chats"
- `desk_chats_count`: "You have {n} open customer chats." (with 1: "You have 1 open customer chat.")
- `desk_no_chats`: "No customer chat is waiting."
- `desk_chats_note`: "A chat opens on the Cases page, with the adviser beside it."
- `desk_chat_gone`: "That chat is no longer open."

### Step 3: checks, each printed

1. Tests added, mock only:
   - the desk page's list is empty when no chat has a case, and shows the count and one row per open case when there are some;
   - a desk chat never appears in the list (order 40's test still passes unedited);
   - `/staff#chat=<id>` with a listed id opens that chat's view; with an unknown id it opens nothing and shows the notice; the fragment is gone after load.
2. One walk on the mock, by a script kept in the repo beside order 40's: sign in; a customer chat on S2 is taken to its hand-over (as order 36's walk does); `/adviser` shows "You have 1 open customer chat." and the row; "Open" lands on `/staff` with that chat and its case shown; back on `/adviser`, two questions to the adviser with no case still get their answers. Last line printed.
3. Shots in `docs/report-back/order40c-shots/`, mock, 1920 x 1080 and 1366 x 768: the desk with no chats; the desk with one row; the staff page reached by "Open". The page never grows past the window and never scrolls sideways at either size; print the measured heights.
4. The walk scripts of orders 25b, 36, 38b and 40 run on the mock, each last line printed; their rewritten shots put back from git.
5. **The full suite: 0 failed.** Counts printed. An existing test may be edited only if fit check 5 named it; each edit printed, old line and new line. A test that pins session behaviour must pass unedited; if one does not, stop.
6. Branch pushed, PR into `final` (or stacked on #63). **Not merged.** It waits for Iyas's look.
7. Report-back at `docs/report-back/2026-12-01-final-order-40c-adviser-desk-chats.md`. It opens with what changed in five lines. It says who answered each stop, by file. Its last lines give the start line for the mock between `//` lines and the two addresses.

A check that was not run is reported as not run.

## Limits

- No model call. USD 0.
- No change to `onyx/server.py`, `live.py`, the gate, a prompt or a rule. No recorded log edited, moved or re-recorded.
- The desk does not show a customer's messages and does not release, refuse or reply. Those stay on the staff page.
- No word that says a chat belongs to one staff member.
- No Arabic written. No word outside the five above.
- No colour, logo or font change.
- One round. After the report-back nothing more is changed until Iyas has looked.
- Nothing about competitors, the history clean or the old repo goes into any repo file.
- The seven layers of `_reference/llm-agents.md`: all as order 40 left them (prompt, grounding, gate, identity, injection defence and masking, cost cap, trace: shipped and untouched). This order adds no call to a model.

## Stop and ask when

- `GET /staff/api/cases` does not carry what the list needs, so `server.py` would have to change.
- The case row cannot be shared without copying it.
- The block cannot fit at 1366 x 768 without the page growing past the window.
- A test that pins session behaviour fails, or a freeze log does not replay equal.
