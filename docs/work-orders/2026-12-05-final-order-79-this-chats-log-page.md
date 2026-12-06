# Final order 79: "This chat's log", a page a judge can read (Fable, 2026-12-05)

Iyas (2026-12-05): "if the judge say is this logged, i can show them, and the logs would make sense for them." Today every live chat writes its own log file, one entry per step, each entry chained to the one before it (SHA-256). But no page shows it: the only trace on screen is one sentence inside a closed fold on the staff page ("In this chat's log this case is C-1.").

**Ruling.** A new page, opened in one click from the chat that was just shown, that reads that chat's real log file and tells each entry in plain words, with the entry as written one click below. Not the replay page: its step teller cannot read a live chat's log as it is (four reasons, `log-page-read-2026-12-05-opus.md`, section 3, inferred there and not run), and changing it four days before the final risks the recorded stories. Not part of the Test runs tab: that tab shows recorded tests; this page shows the chat on screen.

**Read for it (Fable):** `log-page-read-2026-12-05-opus.md` (sections 1, 2, 4, 5 in full; section 3 by its findings), on `origin/final` at `42b0945`. **Not read:** the code itself. Nothing was run. No research round: nothing failed; this shows what is already written.

What the best audit-tool builder would refuse: a "log view" that is a retelling kept apart from the log. Every row here is made from one real entry, and the entry itself is one click away.

## The task (Opus, one task)

Repo `D:\Projects\engineering\onyx-hackathon-build`, work branch `final-chat-log-page` cut from `origin/final` as it stands. Copy in what every build window copies.

### 1. One new staff address that returns a chat's log

`GET /staff/api/chat/<id>/log`. Staff sign-in needed, like every staff route (a judge who scanned the QR has one). It finds the chat by its id in the server's memory, reads that chat's own log file (`chat.session.log_path`), and returns: the file's name; the number of entries; whether the chain checks (`audit.verify`); and the entries, in order. No file name or path is ever taken from the request. A chat id the server does not hold answers 404. Chats from before the last server start are not reachable; that is accepted and said on the page.

The server logs each read as one entry in the server log (`log_viewed`, with the staff name and the log file name), not in the chat's log, so reading a log never changes it.

### 2. One new page, `/log`

Served like the other pages (behind the site door; its data needs the staff sign-in). Its own script and style files (the site's content rule allows no inline script). It reads `#chat=<id>` from its address. It carries the site's tab bar as the bar stands on `final` when this is built, with no tab marked open. English only, left to right; message text inside rows keeps its own direction (`dir="auto"`). No Arabic words are added.

**Top of the page**, three lines:
- "Log of this chat" and, under it, "Every step of this chat was written to this file as it happened. This page reads the file; it does not retell it."
- "File: <name>  ·  <N> entries"
- A badge: "Chain check: OK. Each entry carries the fingerprint of the one before it, so an entry cannot be changed or removed without breaking the chain." or, in red, "Chain check: BROKEN at entry <n>."

**Then two buttons:** "Main steps" (shown first) and "All entries (<N>)".

**Then the rows**, oldest first. Each row: the entry number (`seq`), the time (`ts`, as written), who (`actor`), a headline in plain words, up to three detail lines, and a closed fold "The entry as written" that shows that entry's JSON, indented, whole, hash fields included.

Headlines, by the entry's `action` (and `new_value.call` for `session_call`). "Main" marks the rows shown under "Main steps":

| action | Headline | Main |
|---|---|---|
| `run_start` | The chat's log starts. The settings in force are written down. | yes |
| `fact_written` | A fact about the account was written down: <entity_id>. | no |
| `automated_disclosure` | Code told the customer they are talking to an automated system. | yes |
| `turn_language` | Code read the language of the message: <new_value.language>. | no |
| `session_call`, call `say` | The customer wrote a message. | yes |
| `session_call`, call `ask_adviser` | A staff member asked the adviser. | yes |
| `session_call`, any other call | A button was used: <call>. | yes |
| `release_event` | Code handed the step to an agent: <the agent named in `reason`>. | no |
| `sent_to_provider` | What left for the AI provider was written down, with what was removed first. | yes |
| `propose` | The AI (<actor>) proposed its step. | yes |
| `gate` | The gate decided: <verdict>. | yes |
| `no_act` | The AI proposed no act; code sent a fixed sentence. | yes |
| `message_to_customer` | A message was shown to the customer. | yes |
| `case_opened` | A case was opened for staff: <entity_id>. | yes |
| `grievance_expressed` | Code read the message as a complaint. | yes |
| `complaint_reference_issued` | A complaint reference was issued: <entity_id>. | yes |
| `person_asked` | The customer asked for a person; code handed the chat over. | yes |
| `act_carried_out` | The allowed step was carried out. | yes |
| `not_carried_out` | The step was not carried out. | yes |
| `otp_sent` | A one-time passcode was sent. The code itself is never logged. | yes |
| `abstain` | The adviser found no law that answers this, and said so. | yes |
| `answer_beside_gap` | The adviser answered and also flagged a gap in the rules. | yes |
| `override_release` | A staff member released a held step: <actor>. | yes |
| `hold_refused` | A staff member refused a held step: <actor>. | yes |
| `override_refused`, `staff_reply_refused`, `case_close_refused` | The gate refused a staff action. | yes |
| `case_closed` | A staff member closed the case. | yes |
| `tool_check_failed`, `reply_failed` | The AI's reply failed the format check; nothing from it reached the gate. | yes |
| `model_unavailable`, `gate_error`, `turn_failed`, `cap_hit` | Something stopped here: <action, underscores as spaces>. | yes |
| any other | Another entry: <action, underscores as spaces>. | no |

Detail lines, each shown only when the entry has the field, in this order, with these labels:
- "Text:" the message text (`new_value.text`, or `new_value.sentence`, or for `propose` each proposal's message).
- "Why:" the entry's `reason`, as written. For `gate`, the `text` of each reason in `new_value.reasons`, as written.
- "Clauses:" the `clause_ids`, as written.
- For `propose` only: "Proposed act:" the verb and target of each proposal.
- For `propose` and `gate` only: "Took:" `model_ms` or `gate_ms`, rounded, in milliseconds.

The headline and labels live in one data file (`onyx/data/log_words.json`), not in the script. The verdict words shown in the `gate` headline are the log's own (`allow`, `hold`, `block`, `insufficient_evidence`), each followed once in brackets by its meaning: "allow (goes ahead)", "hold (waits for a person)", "block (stopped)", "insufficient_evidence (no law found to rest on)". The gate row is coloured by verdict with the colours the staff page already uses.

Every value from the log is put on the page as text, never as markup: a customer can type anything, and it is in the log.

### 3. One click to get there

- Staff page, in the opened chat: a link "Open this chat's log", placed beside the chat's lines, opening `/log#chat=<id>` in a new tab.
- Adviser desk: the same link for the desk's own chat, once a question has been asked.
- The sentence in the case's fold ("In this chat's log this case is C-1.") becomes a link to the same page.
- On the log page, the row of that case (`case_opened` with that id) can be reached by `/log#chat=<id>&case=C-1`: the page scrolls to it and marks it.

### 4. Line numbers

`onyx/server.py` gains lines. Order 55's rule applies: move the generator's copied line numbers (`scripts/build_judges_42.py`), words unchanged, rebuild `docs/judges/`, stamp line only.

### 5. Tests, `tests/test_chat_log_page_79.py`

(a) the log address answers 401 without a staff sign-in and 404 for an unknown chat id; (b) for a test chat with one customer message, it returns as many entries as the file has lines, in file order, and the chain flag true; (c) after one byte of the file is changed by the test, the flag is false and the broken entry's number is returned; (d) a request with `..` or a file name in the id reads no file; (e) reading the log adds no line to the chat's log file; (f) every `action` the helper file lists (sections 1.1 to 1.28) either has a headline in `log_words.json` or falls to "Another entry"; (g) the page script never assigns log values through `innerHTML` (text search of the script); (h) a message holding `<script>` shows as text (Playwright, if the repo's other page tests use it; else a unit test of the row builder).

## Done means (each one runs and shows output in the report-back)

1. The new test file and the tests of the files touched: passed counts.
2. A local server start with the model switched to the repo's stand-in (no paid call) or, if no stand-in runs the live path, one real chat of two messages with the caps in force and the cost printed. Then, in a browser: Maryam's account, the message "I never ordered any premium content. Remove it and refund me, I am fed up with this.", the staff page, the opened case, one click on "Open this chat's log". Two pictures in `docs/report-back/`: the log page on "Main steps" and one row with its fold open.
3. Printed beside the pictures: the number of lines in the log file and the number the page shows under "All entries". They must be equal.
4. The same page at 390 wide: one picture; no sideways scroll.
5. `python scripts/build_judges_42.py` twice: same bytes; committed `docs/judges/` equals the output but for the stamp line.
6. Key scan last (`tests/test_pipeline_security.py`), then the PR into `final`. Iyas merges. The deploy is not part of this task.

## Limits

- The log's writing is not changed: no new field, no new entry in a chat's log, no change to `onyx/audit.py`, the gate, a prompt or the coordinator.
- The replay page and the recorded runs are not touched.
- No full suite (Iyas, 2026-12-03): the tests of the files touched and the key scan.
- **Seven layers (`_reference/llm-agents.md`):** versioned prompt: unchanged. Grounding: unchanged. Gated tools: unchanged. The asker's identity: shipped for this route (staff sign-in on the new address; no path from the request). Injection defence and masking: shipped for this page (log text shown as text only; the log already holds typed text after the mask, `onyx/live.py` lines 14 to 17). Cost cap and router: unchanged (the page makes no model call). Trace and evals: shipped (this page is the trace made readable; each read is itself logged).
- Consumer data: the accounts are made up, but a visitor can type anything. The page is for staff sign-ins only, the same people who already see the chat's lines.
- Nothing about competitors, the history or the old repo in any repo file.
- Time limit: about 2 hours. Progress: one line per numbered part in the report-back file as it goes.

## Stop and ask when

- `chat.session.log_path` is not reachable from the chat the staff route already finds.
- An entry's JSON is so large that the page takes more than 3 seconds to open for a 10-message chat: say the sizes, per `action`; Fable decides what is left out of the first load.
- The staff page has no place for the link without moving something Iyas approved in orders 72 and 73.

## After this order

Opus deploys. Then Iyas tries it once after demo 1 on the online copy. **If this order is not merged and deployed by the evening of 2026-12-07,** it is left for after Dubai, and the answer to "is this logged?" is: the Test runs tab, a story's "About this run" fold (file name and "hash chain: ok"), and the case fold on the staff page.

Room line once it is live: "Yes. This is the log of the chat you just saw: <N> entries, each chained to the one before. This row is the gate's decision; this is the entry as it was written."
