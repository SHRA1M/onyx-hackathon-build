# Final order 72: any staff member can take a case; the first to reply owns it (Fable, 2026-12-05)

**One task.** In the live app, every staff sign-in name can reply in and close any open case, until one of them replies. From that reply on, the chat belongs to that person: another name's reply or close is refused, with the owner's name in the reason. Test it, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new worktree and branch `final-case-owner`, cut from `origin/final` (head `3cde8a8` when written; say the head you cut from). **No model call. USD 0.**

**Why (Iyas, 2026-12-05, after the ITU meeting):** signed in as H-01 he closed a case on one account, opened a case on another account and could not reply: "The gate refused this: Human agent H-01 (synthetic) is not among the people on shift".
**Cause, seen in the code (no research round):** each demo account carries its own `human_agents_on_shift` list; `LiveSession.on_shift()` (`onyx/live.py`, about line 924) returns that list plus `guest_staff`; `staff_reply`, `close_case`, release and refuse refuse a name not in it. The sign-in roster (`onyx/server.py`, about line 90) is the union of all the lists, so a person can sign in with a name that most accounts refuse.

## Fit check first (three lines in the report, before any change)

1. Where the server builds `guest_staff` for a live session (order 50 v2), and that it can carry the roster names as well as the judge names.
2. That `guest_staff` reaches no model: no prompt, no tool field, no fact a model reads. Quote the lines. Order 50 v2 proved this for the judge names; show it still holds.
3. What the staff page shows today when `staff_reply_refused` is logged: the reason sentence as written in the code, in a fixed frame. Say the file and line.

## What to build

1. **Everyone on the sign-in roster counts as on shift, live only.** The server passes every roster name (the list `/api/roster` gives) into the session the same way it passes the judge names. Recorded runs and replays do not get them: 131 of 131 logs must replay equal.
2. **Owner of a chat.** New live-only switch on the session, off by default, on in the server's live sessions: `case_owner`.
   - No owner at the start.
   - The first **accepted** `staff_reply` in the chat sets the owner to that approver. A log event `case_owner_set` with the name and the chat.
   - While there is an owner: `staff_reply` and `close_case` by another name are refused. The existing events (`staff_reply_refused`, `case_close_refused`), with the reason `this case is with <owner>, who replied first`. Nothing else changes.
   - When the owner closes the last open hand-over or complaint case of the chat, the owner is cleared (`case_owner_cleared`). A new case in that chat is free again.
   - Release and refuse of a hold, and `ask_adviser`, are not touched by the owner rule.
   - Reading a case stays open to every signed-in name.
3. **Judges** ("Judge N") follow the same rule as staff names.

## Limits

- `onyx/server.py`, `onyx/live.py`, new test file `tests/test_case_owner_72.py`. **Not** `onyx/gate.py`, `onyx/coordinator.py`, any prompt, any agent file (Iyas's decision 6: the agents' code is locked). **Not** `onyx/pages/staff.js` (order 73 is changing it in another window).
- No new sentence in `onyx/data/page_text.json`, in either language. The reason is a code sentence in English, shown as refusals are shown today. No Arabic is written.
- Order 55's line-number rule applies (this order changes `server.py` and `live.py`): rebuild `docs/judges/`, stamp line only.
- Seven layers: no model call added or changed; gate, identity, injection defence, masking, cost caps, trace unchanged. The new events are trace.
- Copy in before testing: `kb/index-bilingual/`, `kb/sources/`, `kb/chunks-full/`, `runs/local/teammate-try-2026-11-28/`.

## Done means (each run, output shown)

1. `tests/test_case_owner_72.py` passes:
   1. Account whose own list lacks H-01, switch on, roster passed: H-01's reply is accepted; `case_owner_set` logged.
   2. Then H-02 replies: refused, reason names H-01, nothing sent to the customer.
   3. H-02 closes: refused. H-01 closes: closed, `case_owner_cleared`.
   4. A new hand-over in the same chat: H-02's reply accepted, H-02 is the owner.
   5. Switch off (the default): behaviour as today, a name not on the account's list is refused with today's sentence.
   6. Release of a hold by a second name while an owner exists: as today.
2. The tests of the files touched (`server.py`, `live.py`) pass. Not the full suite.
3. The 131-log replay: 131 equal.
4. In a browser, on the local server with the staff passcode from `onyx-hackathon-build/.env`: sign in as H-01, open two chats on two different accounts, reply in both: both accepted. Sign in in a second browser as another name, reply in the first chat: refused, the page shows the reason with H-01's name. Screenshot of each.
5. `tests/test_pipeline_security.py` once more after the last commit (key scan last).
6. One CHANGELOG line. Report-back `docs/report-back/2026-12-05-final-order-72-case-owner.md`, five plain lines first; it names who answered each stop, by file.

## Stop and ask when

- Fit check 2 fails: a roster name passed this way would reach a model.
- The rule cannot be built without touching `gate.py`, `coordinator.py` or a prompt.
- The replay is not 131 equal.

Deploy is not part of this order. Iyas runs the merge line after his look.
