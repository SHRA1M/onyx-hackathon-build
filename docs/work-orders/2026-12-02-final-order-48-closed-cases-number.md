# Final order 48: closed cases show as a number (Fable, 2026-12-02)

**Decided by Iyas, 2026-12-02** (`iyas-decisions-after-46-look-2026-12-02.md`, items 2, 9, 11): on the staff page, closed cases must not pile up as a long list. The number shows ("Closed cases: N"); clicking it opens the full list.

**The one task:** that change on the staff page. Check: Iyas looks once (the cases, the number, the click). One round.

**Not started until PR #63 and PR #64 are merged into `final`** (order 47). They change `onyx/pages/staff.js`, `page.css` and `page_text.json`, which this order also changes.

## The ruling, short

Read for it: `repo-facts-for-orders-2026-12-02-opus.md` (hq, same folder), part B; order 46 and its read ruling. Nothing was run. No research behind it: a fold on a list we already draw.

What the page does today (part B): closed cases are drawn only after a chat is opened, under that chat's case details, as a heading "Closed cases" and one line per case. They are that chat's closed cases, sent by `GET /staff/api/chat/<id>`.

1. **The heading becomes a button that carries the count: "Closed cases: N".** N is the number of closed cases of the chat that is open.
2. **One closed case: its line shows under the button, as today.** Order 46's read ruling made that line the picture the demo chat ends on; one line is not a pile. **Two or more: the lines are folded away and only the button shows.** A click opens the full list; a second click folds it again. *This reading of "when there are many" is mine (Fable); if Iyas wants it folded always, it is one line to change and he says so at his look.*
3. **The fold survives the page's own refresh.** The page asks the server again every 1.5 seconds; an opened list must not snap shut. It resets when another chat is opened.
4. **Page only.** The server already sends what is needed. `onyx/server.py` and `onyx/live.py` are not touched.

---

## The order

New worktree `D:\Projects\engineering\onyx-pages`, branch `final-closed-cases-number`, cut from the head of `origin/final`. The repo's own Python by its full path. `kb/index-bilingual` is copied in from the main folder before the suite (it is not in git), as order 46's second window did. Built on Opus, in a fresh session. One task, one round. When the report-back is written, the session stops.

**Sources allowed:** this file; the facts file named above; order 46 with its report-back; the repo. If something needed is not in them, stop and ask.

**Time:** about 1 hour plus one full suite run (one file per process). Print a line after each numbered step and after each suite file. If the suite prints nothing new for 10 minutes, stop it and report the last line.

### Step 1: fit check, printed before any edit

1. Head of `origin/final`; that the merges of PR #63 and #64 are in it, each by its commit. If one is missing: stop.
2. `renderClosed`, `closedLine` and `renderChat` in `onyx/pages/staff.js` as they stand; the keys `closed_cases_heading` and `closed_case_line` in `page_text.json`; that staff keys carry `en` only.
3. Every test and walk script that pins the closed list's markup or the words "Closed cases". Listed by name.

### Step 2: the page

- `onyx/pages/staff.js`, `renderClosed`: a `<button type="button">` with the text of a new key, then the list.
  - Empty list: the box is cleared, as today.
  - One case: the list shows.
  - Two or more: the list is hidden until the button is clicked. The button carries `aria-expanded` true or false.
  - The open or folded state is kept in the page between refreshes and reset when `renderChat` is given another chat id.
- `onyx/data/page_text.json`: one new key, `closed_cases_count`, English only, exactly: **"Closed cases: {n}"**. The key `closed_cases_heading` stays in the file if any test or page still reads it; otherwise it is removed and that is said.
- `onyx/pages/page.css`: the button looks like the page's other plain buttons; no new colour, no new font. Sizes as order 38 set them.
- The line of each closed case keeps its words (`closed_case_line`).

### Step 3: tests and a walk

- `tests/test_closed_cases_number_48.py`, mock only, no model call:
  1. no closed case: no button;
  2. one closed case: the button reads "Closed cases: 1" and the line is visible;
  3. three closed cases: the button reads "Closed cases: 3", no line is visible; after a click all three are, in the order the server sent; after a second click none;
  4. opened, then two page refreshes: still open; another chat opened: folded again.
  If the repo has no way to run page script in a test, checks 2 to 4 run in the walk below and the test file pins the script's text; the report says which.
- One walk on the mock in a browser through the existing walk tooling: S2, the customer's message, sign in as H-01, reply, close the case with a note; shot 1: "Closed cases: 1" with its line. The customer writes again, the person replies and closes again; shot 2: "Closed cases: 2", folded; shot 3: after the click. Shots in `docs/report-back/order48-shots/` at 1366 x 768. No console error. Last line printed.

## Done means (each run, output in the report-back)

1. The three fit check prints.
2. `git diff origin/final --stat`. Under `onyx/`: `pages/staff.js`, `pages/page.css`, `data/page_text.json` only. Printed.
3. `onyx/server.py`, `onyx/live.py`, `onyx/gate.py`, every prompt and rule file: sha256 before and after, equal.
4. The new tests pass, their prints shown; `tests/test_case_close_46.py` passes unedited, or each edit is printed with the old and the new line (only tests fit check 3 named).
5. **The freeze logs replay equal:** 131 of 131.
6. **The full suite: 0 failed.** Counts printed.
7. The walk's last line and the three shots' paths.
8. Before the push, `origin/final` is merged into the branch if it has moved. Branch pushed, PR into `final`. **Not merged.** It waits for Iyas's look.
9. Report-back at `docs/report-back/2026-12-02-final-order-48-closed-cases-number.md`. It opens with what changed in three lines. It says who answered each stop, by file. Its last lines say what Iyas opens and checks (the cases, the number, the click) and give the mock's start line between `//` lines.

A check that was not run is reported as not run.

## Limits

- No model call. USD 0.
- No change to the server, the session, the gate, a prompt or a rule. No change to what a closed case's line says.
- One new key, English only. No Arabic is written.
- One round. After the report-back nothing more is changed until Iyas has looked.
- Nothing about competitors, the history clean or the old repo goes into any repo file.
- The seven layers of `_reference/llm-agents.md`: all as shipped and untouched; this order adds no call to a model and no input that reaches one.

## Stop and ask when

- PR #63 or #64 is not in `final`.
- The fold cannot be kept across the page's refresh without changing how the page asks the server.
- A test that pins session or server behaviour fails, or a freeze log does not replay equal.
