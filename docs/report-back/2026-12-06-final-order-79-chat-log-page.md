# Report-back: final order 79, "This chat's log" (Opus, 2026-12-06)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-79-this-chats-log-page-2026-12-05.md`. Worktree `D:\Projects\engineering\onyx-chat-log`, branch `final-chat-log-page`, cut from `origin/final` at f35bf5b. Status: **done**, PR into `final` waits for Iyas. Not deployed.

## In plain words

A staff member (or a judge who scanned the QR) opens a chat on the Staff page and clicks "Open this chat's log". A new tab shows that chat's real log file: its name, how many entries, whether the hash chain checks, and one row per entry in plain words, with the entry exactly as written one click below. Nothing about how the log is written changed.

## Progress, one line per part

1. Staff address `GET /staff/api/chat/<id>/log`: built (`onyx/server.py`, `App.chat_log`). Staff sign-in, 404 for an unknown id, file taken only from `chat.session.log_path`, `log_viewed` in the server log (actor = staff name, value = file name and entry count).
2. Page `/log`: built (`onyx/pages/log.html`, `log.js`, `log.css`; words in `onyx/data/log_words.json`, served at `/log_words.json`). Tab bar as on `final`, none marked open.
3. Links: staff page under the chat's lines; adviser desk under the thread once the first question is asked; the case fold's sentence is now a link to `/log#chat=<id>&case=C-1`, which scrolls to and marks that row.
4. Line numbers: `scripts/build_judges_42.py` server.py copies moved 45 to 46 and 180-183 to 185-188, words unchanged; `docs/judges/` rebuilt.
5. Tests: `tests/test_chat_log_page_79.py`, 12 tests, (a) to (h).

## Done means, with output

1. **Tests.** New file: `12 passed in 7.47s`. Tests of the files touched (33 files, run in three parts): part 1 `85 passed`; part 2 `230 passed, 2 skipped` after one fix (below); part 3 `150 passed`, 2 failed + rerun of the fixed file `5 passed`. The 2 failures are `tests/test_proofs_71.py::test_7_one_link_of_each_kind_shows_its_target[1920-1080]` and `[390-844]`: empty `.run-tech` on `/replay/#S1`. That failure is already on `final` (found at order 78); this order touches no replay file (`git diff origin/final -- docs/replay onyx/replay_viewer.py onyx/replay_page.py` is empty).
   Test prints: no sign-in 401, unknown id 404, 0 log reads; `20 lines in the file, 20 entries returned, chain ok`; `one byte changed in line 9: chain_ok False, broken_at 9`; `7 addresses with dots or a file name: all 404, no file read`; `three reads: the chat's log 21390 bytes before and after; 3 log_viewed lines`; `46 listed actions: 32 with their own headline, 14 to 'Another entry'`; `/log: 19 entries under All entries, 13 under Main steps; the typed <script> shown as text`.
2. **Local server, stand-in model** (`python -m onyx serve --port 8079`, mock model, no paid call). Browser walk: Maryam's card (S2), the order's message, Staff page signed in as H-01, case "Maryam · Account S2 · English / Handed to a person... / Case 1" opened, one click on "Open this chat's log". Page drawn 0.11 s after the tab opened.
   Pictures: `docs/report-back/2026-12-06-final-order-79-shots/log-main-steps.png` (Main steps), `log-row-fold-open.png` (the gate row, "The gate decided: hold (waits for a person).", fold open). Also `staff-opened-case.png`.
   Case link: `/log#chat=84bc...&case=C-1`, marked row "A case was opened for staff: C-1."
3. **Counts:** log file `chat-S2-en-20261206T011033Z-19df2b27.jsonl`: **19 lines**; page: **"All entries (19)"**, 19 rows shown. Equal.
4. **390 wide:** `log-phone-390.png`; sideways scroll **0 px**.
5. **Judges build twice:** two builds, same bytes (sha256 of every file equal). `git diff docs/judges`: one line, the stamp ("from commit 45b2987" to "from commit f35bf5b").
6. **Key scan** (`tests/test_pipeline_security.py`): `5 passed`. Then the PR into `final`.

## What differs from the order, and why

- **Detail lines: all that apply, not "up to three".** The order says "up to three detail lines" and also lists five labels; a `propose` row can carry Text, Clauses, Proposed act and Took (four). I followed the list and showed every label the entry has. If Fable wants a hard cap of three, say which label drops.
- **One page word added:** an entry line that is not JSON any more (a changed byte can do that) is shown as "This line could not be read as an entry. It is shown as written." with the raw line in the fold. Also words for the page's own states (no chat in the address, not signed in with a link to the Staff page, chat not held: "Chats from before the last server start cannot be opened here.", loading, error). All in `log_words.json`.
- **`insufficient_evidence` gate rows** get no colour: the staff page has colours for allow, hold and block only.
- **Read without the chat's lock**, so the page never waits on a running model call. A last line still being written is left out of that read (complete lines only); a chain break found only on that unfinished line is not reported.
- **One older test changed:** `tests/test_look_mic_25b2.py` test a7c lists the labels allowed to be new on the staff page since order 25b-2; `open_chat_log` added beside `all_cases`, as order 57 did.
- **Staff page link placement:** one new line under the chat's lines, above the reply box. Nothing from orders 72 or 73 moved; the reply box sits one line lower.
- **Report date** 2026-12-06: the machine clock was past midnight UTC.

## Stop-and-ask checks

- `chat.session.log_path` is reachable from the chat the staff route finds: yes.
- Size: the stand-in chat's response is 22,873 characters for 19 entries, drawn in 0.11 s. **Not measured: a 10-message chat on the real model.** Real `propose` entries carry the provider's whole reply (`model_response`), so a live chat is larger; the 3-second check should be done once on the online copy after deploy.
- The staff page had room for the link without moving anything.

## Open questions for hq

1. Cap the detail lines at three, or keep all that apply (see above)?
2. The stand-in model's care step fails the format check, so the walk shows a hand-over, not the complaint path a real model takes on Maryam's message. The real-model look is Iyas's after deploy.
