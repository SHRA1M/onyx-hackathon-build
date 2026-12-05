# Final order 73: the staff page's adviser box behaves like the Adviser desk's (Fable, 2026-12-05)

**One task.** On the staff page, the box where staff ask the adviser sends once, empties, and shows it is waiting, as the Adviser desk's box does. Test it, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new worktree and branch `final-staff-adviser-box`, cut from `origin/final` (head `3cde8a8` when written; say the head). **No model call in the tests. USD 0** (the browser look asks the adviser twice on the local server: say what it cost).

**Why (Iyas, 2026-12-05):** on the staff page he typed a question to the adviser and pressed Enter: "nothing happened". He clicked Ask: it was sent, the question stayed in the box, and a second click sent it again. The Adviser desk page works as a normal chat.

**Cause, seen in the code (no research round):** `onyx/pages/staff.js`, the `adviser-form` submit handler (about line 380): it does not empty `adviser-text`, does not disable the box or the button while the answer is awaited, and shows nothing while waiting. `onyx/pages/adviser.js` (about lines 28 to 75) does all three. The Enter handler is already there (order 38b, about line 390).
**Inferred, to be confirmed in step 1:** Enter did send; the page showed no change for the seconds the answer took, so it looked dead, and the click sent a second ask.

## Step 1, before any change

On the local server, staff page, a case open: type a question in the adviser box, press Enter once, wait. Read the log: how many `ask_adviser` calls? Write the number in the report.
- **One:** the inference holds. Go on.
- **None:** Enter does not send. Stop and report what the browser console shows. Do not guess a fix.

## What to build (staff.js only)

1. On submit (button or Enter, one path): if an ask is already awaited, nothing happens.
2. The box is emptied at once. The box and the Ask button are disabled until the answer or a refusal comes back.
3. While waiting, the page shows the same waiting sign the Adviser desk shows, drawn the same way, with the desk's own existing text key. If the desk has no such sign, the disabled state is the sign and no word is added.
4. If the call fails or is refused: the box and button are enabled again and the question is put back in the box.
5. The reply box (`reply-form`), the answer drawing (`drawAdviser`), the "why this happened" section, the log and every server call stay exactly as they are.

## One fact to report, nothing to change

By reading `onyx/live.py` and `onyx/coordinator.py`: when staff ask the adviser a second question in the same case, does the adviser's prompt contain the first question and its answer? And does the care AI's prompt contain the earlier turns of its chat? Answer each yes or no, with file and line. (Iyas asked. Background says "the adviser reads the whole session"; say what "the whole session" holds.) If either is no, say so plainly; do not build memory here.

## Limits

- `onyx/pages/staff.js` and one new test file `tests/test_staff_adviser_box_73.py` only. `onyx/pages/page.css` only if the desk's waiting sign needs a class that is not there for the staff page. No change to `adviser.js`, `server.py`, `live.py`, `page_text.json`. No new sentence in either language; no Arabic is written.
- Order 72 is changing `server.py` and `live.py` in another window: do not touch them.
- Seven layers: no model call added or changed; nothing else touched.
- Copy in before the look: `kb/index-bilingual/`, `kb/sources/`, `kb/chunks-full/`, `runs/local/teammate-try-2026-11-28/`. The staff passcode comes from `onyx-hackathon-build/.env`.

## Done means (each run, output shown)

1. `tests/test_staff_adviser_box_73.py`, by reading the file: the handler empties the box, sets and clears the disabled state on both the box and the button, returns early while an ask is awaited, restores the text on failure.
2. In a browser, local server:
   1. Type a question, Enter: the box is empty at once, box and button disabled, the answer arrives, both enabled. Log: exactly one `ask_adviser`.
   2. Type, click Ask twice fast: exactly one `ask_adviser`.
   3. Shift and Enter: a new line, nothing sent.
   4. The staff reply box: behaves as before (one reply sent, box emptied).
   5. The Adviser desk page: behaves as before.
   Screenshot of 1 while waiting and after.
3. The tests that read `staff.js` (orders 34, 38b, 40, 40c tests) pass. Not the full suite.
4. `tests/test_pipeline_security.py` once more after the last commit.
5. One CHANGELOG line. Report-back `docs/report-back/2026-12-05-final-order-73-staff-adviser-box.md`, five plain lines first, with the step 1 number and the memory fact.

## Stop and ask when

- Step 1 shows no `ask_adviser` call on Enter.
- The desk's waiting sign cannot be reused without a new sentence.

Deploy is not part of this order. Iyas runs the merge line after his look.
