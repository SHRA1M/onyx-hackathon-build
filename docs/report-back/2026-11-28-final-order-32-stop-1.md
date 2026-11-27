# Final order 32, the teammate try: stop 1 (interim)

INTERIM. Opus, branch `final` at `ad4861d` (PR #49, the look and the mic, merged 2026-11-27 at Iyas's word). Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-32-teammate-try-2026-11-28.md`. Written 2026-11-27 at about 23:55 Amman. The file name keeps the order's date.

## In plain words

1. Iyas ran the try a day early, on the evening of 2026-11-27, at his word.
2. The tester was Raed, Iyas's father, in the room. He did the first part (10 minutes of free typing) in one chat of 9 messages.
3. The app was then stopped by Claude Code for low memory on the laptop (1.9 GB free of 16 GB), not by an error in the app. It was not started again: Iyas was busy and asked for this report and a wrap.
4. The second part (the eight aims, including the 10 Arabic and Arabizi messages) and the third (the three adviser questions) were not done. The full count of step 5 and the candidates of step 7 were not done.
5. One paper note so far: Enter does not send; he must click Send.

## Step 1, fit check

- Branch `final`, head `ad4861d`; no tracked changes; untracked files as before.
- `ONYX_STAFF_PASSCODE` in `.env`: yes.
- Sandbox key: the saved one was 23.9 hours old. A fresh short-term key was made in Iyas's Chrome at his yes (2026-11-27 20:03:45 UTC) and saved to `C:\Users\SUPER\.config\onyx\sandbox-key.txt`. Never printed. Good until about 08:03 UTC on 2026-11-28.

## Step 2, one message first

- Started: `uv run --with sentence-transformers==6.2.0 python -X utf8 -m onyx serve --sandbox --out runs/local/teammate-try-2026-11-28 --port 8000 --visitor-chats 30 --visitor-messages 300` (the two visitor limits raised by command-line option for this run only; the day limit of 40 chats unchanged).
- One message, "What plan am I on?" (S1, English): the reply came in 6.5 s from the Sandbox. Go on.
- Opus's own chat, left out of every count: `chat-S1-en-20261127T200523Z-00fc7227.jsonl` (named in `opus-test-chat.txt` in the log folder).

## Step 3, the try (part 1 only)

- Tester: Raed, Iyas's father, in the room with Iyas; not a teammate. Room line: "someone who had never seen the app".
- Start: the chat opened 2026-11-27 23:09 Amman (20:09:00 UTC); last event 23:20 Amman (20:20:20 UTC).
- The app was stopped by Claude Code for low memory while it waited between messages (noticed about 23:50 Amman). Claude Code's message: "stopped because the system is running low on memory". No error in the app's own log.

## What the log holds (Raed's chat only, by code)

`chat-S1-en-20261127T200859Z-dfb54f53.jsonl`, 62 events, subscriber S1, English.

- Customer messages: 9. All in Latin letters (`latin_share` 1.0); every reply in English.
- Events by kind: `run_start` 1, `fact_written` 6, `automated_disclosure` 1, `turn_language` 9, `session_call` 9, `release_event` 6, `sent_to_provider` 5, `propose` 5, `no_act` 3, `message_to_customer` 10, `gate` 3, `act_carried_out` 1, `grievance_expressed` 1, `complaint_reference_issued` 1, `case_opened` 1.
- Act carried out: 1, event 34, `draft_reply` to the subscriber (the recipient gate's check passed at event 33). No sale, no data sharing, no line cut.
- A complaint: `grievance_expressed`, a complaint reference issued, and at event 46 the gate held: "a Consumer Complaint was signalled ... no model proposes; code hands it to a person". Case opened at event 48, kind `complaint`, verb `escalate_to_human`. The chat went on for 4 more messages after the hand-over (events 50 to 59); whether the AI kept handling the complaint (class A, CPR 26.7.2) is **not yet read** and is the first thing the full count must look at.
- `turn_failed`, `cap_hit`, `route_refused`: 0.
- Not done: reply times per message, the replay of the chat, the candidate list under classes A to D.

## Paper notes (as Iyas read them out)

1. "When he clicks Enter the thing written doesn't go, he needs to click Send." Iyas's ask: Enter should send as well as Send. Tied to no log event (a page behaviour). For hq to rule; not built (the order fixes nothing).

## What is left, for the session that finishes this order

1. A new key if the saved one is past 12 hours (after about 08:03 UTC 2026-11-28). The Sandbox closes 2026-11-29 01:59 Amman.
2. Free memory first: close what is not needed (Edge, VS Code). Restart the app once, same command, same log folder (the order allows one restart).
3. Parts 2 and 3 of the sheet with Raed; the five Arabizi messages written with Iyas's help (say so in the report).
4. Steps 4 to 8 of the order on the whole folder, leaving out Opus's chat.

## Open questions for hq

1. The try ran a day early and stopped after part 1. Does it finish on 2026-11-28 with the same folder, or start over?
2. Enter to send (note 1): a fix candidate, class D?
