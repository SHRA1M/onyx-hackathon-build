# Final order 26: the reply follows the language of the customer's message (Fable, 2026-11-25)

**One task.** In the live session, every line the customer is shown after a typed message is in the language of that message, read from its letters by code. Build it, test it with a mock, check it with eight short chats on the ITU Sandbox, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new branch `final-reply-language` cut from `origin/final` (head `80023a2`). **Built on 2026-11-27, before the reach run starts. No money on our key. The Sandbox closes 2026-11-28 23:59 CET.**

**What this rests on.**
- `plan-check-ruling-2026-11-25-fable.md`, "Iyas's answers" item 2: the language change stays in for Dubai, as its own small order, with the CPR 3.2.2 check.
- `audit-2026-11-23/audit-list-2026-11-23-fable.md`, Iyas's pick 6(b): "one language per message, never two. Reply in the language the customer wrote in." And: "Iyas on unknown language: English. The demo must still show Arabic. (Fable checks CPR 3.2.2 against this.)"
- `owed-reads-2026-11-21-fable.md` section 2 item 3: the reply follows the session's language, not the message's (typed chats T05, T08, T09, T14).
- `audit-2026-11-24/a3-owed-pairs-contradictions.md` section C items 1 and 3: both still open. This order closes them.
- Read by Fable on 2026-11-25, on `origin/final` at `80023a2`: `onyx/agents/base.py` `system_v6` and `messages_v6`; `onyx/agents/care.py` lines 30 to 115; `onyx/gate.py` `_languages_needed`, `_language`, `letter_shares` and the two places `_language` is called; `onyx/live.py` `live_settings`, `LiveSession.__init__`, `_open`, `_sentence`, `_step`, `say`, `_say_turn`, `replay_session`; the lines of `onyx/coordinator.py` that read `self.lang`; `onyx/server.py` `_snap` and the two views; `onyx/pages/common.js` `line`. Nothing was run.

**FLAG: no research behind this order.** Nothing failed here: this is a ruled behaviour we never built. The method is our own (the gate's letter count, used one step earlier). It is proven only by this order's tests and chats.

## Ruled here (Fable, 2026-11-25)

**1. The CPR 3.2.2 check.** The clause, from `corpus-text/pdf/3.2_TDRA_Consumer_Protection_Regulations_v2.txt` lines 312 to 318: "Where these Regulations obligate Licensees to provide written information to Consumers ... such written information: ... 3.2.2. shall be written in the Arabic language or in the English Language as preferred by the Consumer or in circumstances where the preference is unknown, the information shall be written in both languages."

- **A chat reply follows the customer's message: allowed.** The clause says "as preferred by the Consumer". It does not say how the preference is shown. Inferred, not stated by the clause: a customer who writes in Arabic has shown it for that exchange. So "one language per message" stands for every chat reply.
- **"Unknown language: English" does not stand for a notice the Regulations require.** The clause's words are plain: unknown preference, both languages. The gate already holds an English-only notice to a subscriber whose record says unknown (order 14g), and care's v6.3 sentence writes it in both. Both stay. This is the one case where a message holds two languages, and the reason is the clause.
- **Where "unknown: English" does stand:** the first line of a chat, before the customer has written. It follows the language picked on the start page; the terminal chat's default is English.
- **Not ruled, and said so if asked:** when the record says one language and the customer writes in the other, the chat follows the message. Whether TDRA reads "preferred" as the record or the message is not stated in the clause. Each such turn is logged with both, so it can be counted.

**2. Code reads the language, not the model. No prompt change.** The plan ruling called this "the prompt change". Changed here: no prompt word changes and care stays v6.6. Why: most of what a customer sees at a stop is a fixed sentence written by code, which no prompt can move; and the letters of a message are a fact code can read. The system prompt already takes a language per call ("Write every message in the language of this run: ..."). On an Arabic turn the model gets the prompt an Arabic session gets, byte for byte: a prompt we have measured. So the standing rule's `tests/test_prompt_v<n>.py` is not owed; test 2 below takes its place.

**3. The rule, in full.**
- Read the typed text as typed, before the name-and-number removal. `gate.letter_shares` gives the Arabic share and the Latin share of its letters.
- Arabic share at or above `gate.LANGUAGE_SHARE` (0.25): the turn is Arabic. This catches an Arabic sentence that names an English product.
- Else, any Latin letter: the turn is English.
- Else (digits, signs, an empty count): the language of the turn before is kept.
- The session's language becomes the turn's language and stays so until a later message changes it. So a line sent later with no typed message (after a release, a refusal, a staff action) is in the language of the customer's last message.
- A staff question to the adviser is read the same way, for that one call only. The customer's language is put back after it.

## Limits

- **Not touched:** `onyx/gate.py` (its two names are imported, no line changes), every prompt, the tool definitions, `rules.json`, `live_text.json`, `page_text.json`, the knowledge base, the index, the pages (`common.js` already sets each line's direction by its own text). Care stays v6.6, adviser v7.
- `onyx/coordinator.py`: only what is needed for the language to be read per turn (fit check 2). Nothing else in it.
- No change to what a recorded scenario run does: one language per run, as before.
- No frozen key, scenario or set file is edited. No Arabic written by the builder: this order adds no sentence the customer sees. The Arabic messages in part D are Fable's test input, read by no one else, copied unchanged, quoted nowhere.
- Nothing recorded on our key. No figure from these chats goes to the judges. Made-up subscribers only.
- **One round.** If a line in D.6 is not met, nothing is changed after the chats: report it and stop.
- Allowed sources: the repo as it stands, this order, the files named under "What this rests on". If a value is in none of them, stop and ask.
- The seven layers (`hq/_reference/llm-agents.md`): versioned prompt, shipped and unchanged (care v6.6, adviser v7). Grounding, shipped, unchanged. Gated tools, shipped, unchanged. The asker's identity: unchanged (demo sign-in, staff sign-in of 25a). Injection defence and masking, shipped; the language is read before the removal and only two numbers and a language code are logged, never the text. Cost cap and router: caps shipped; router deferred (one model). Trace and evals: this order adds one event and the check chats.
- Owner of any failure: Iyas.

## Fit check first (before any change; print each)

1. `git fetch`, then `git log --oneline -1 origin/final`: must be `80023a2`. If it is later, list what came after.
2. Every place that reads a language after a live session has started: `onyx/live.py`, `onyx/coordinator.py`, the agents, `onyx/server.py`. One line each. Mark any value that is fixed once at the start from the language and not read again per turn.
3. From `onyx/data/demo.json`: each demo subscriber's id and `preferred_language`. Name the one whose record says English (called E below) and the one whose record says Arabic (called A below). If there is more than one, take the first of each.
4. Say whether `gate.letter_shares` and `gate.LANGUAGE_SHARE` can be imported into `onyx/live.py` as they are.
5. Say which script ran order 24's two own-plan chats, and whether it can take a list of messages per chat, a start language, a subscriber, and an adviser question at a set point, with a small change.
6. Print `terms.complaint_hits` on the two complaint messages of chats C5 and C6 (part D). Both must hit. If one does not, stop and ask.

## Build

**A. The flag.** `reply_follows_message`, in `live_settings()`: on. It is written on the run-start line. It is added to `RULED_DIFFERENT` (a recorded run has one language by construction). A log whose run-start line lacks it replays with it off.

**B. The turn's language.**
1. One function in `onyx/live.py`, the rule of ruling 3, taking the typed text and the current language, returning the language and the two shares.
2. `say` calls it first, before the length check and before the removal, so the "too long" line is also in the message's language. Under the flag, the session's and the coordinator's language are set from it for the turn and after.
3. `ask_adviser` calls it on the staff question, uses the result for that call, and puts the customer's language back when the call ends, also when it fails.
4. One log event per call of the function, `turn_language`: the language, the Arabic share, the Latin share, the language before, whether it was kept, the call it belongs to (`say` or `ask_adviser`), and the subscriber's `preferred_language` from the record. No text.
5. The run-start `lang` stays what it is today: the start language. The log file's name is not changed.

**C. Replay.** On replay the language of each turn is taken from the recorded `turn_language` events, in order, never from the logged text (it is masked). A log with no such event replays as today.

## Tests first (mock model, no spend)

New file `tests/test_reply_language_26.py`.

1. The rule, on fixed strings: English only; Arabic only; an Arabic sentence with an English product name (Arabic share at or above 0.25: Arabic); an English sentence with one short Arabic word under 0.25 (English); digits only (kept); an empty string (kept).
2. With the flag on, on an Arabic turn inside a session started in English, care's system prompt equals, byte for byte, care's system prompt on the first turn of a session started in Arabic. The same the other way round.
3. A session started in English, three messages (English, Arabic, English): the step text key, the language handed to the agent and the `turn_language` event follow each message.
4. A complaint word in Arabic inside an English-started session: the fixed complaint sentence shown is `live_text.json`'s Arabic one, placeholders filled. The same the other way round.
5. A hold in an Arabic turn, then a staff refusal with no new message: the "refused" line is the Arabic one.
6. An adviser question in English while the customer's last message was Arabic: the adviser call gets English; the next fixed line to the customer is Arabic.
7. An adviser call that raises: the customer's language is put back.
8. With the flag off, the three-message session of test 3 behaves as on `final` today.
9. A new log under the flag replays equal; every recorded log replays equal (`tests/test_replay_unchanged.py` and the order-13 tests).
10. `tests/test_live_settings_24.py` passes with the flag in `RULED_DIFFERENT`.
11. The `turn_language` event holds no text field and the chain is whole.

Full suite, one test file per process as in orders 22 to 25a: print the line. 0 failed.

## D. The check chats (ITU Sandbox; not a figure)

Named "check for order 26, the reply follows the message, 2026-11". Only after the tests pass.

1. Into `runs/check-order26/`, through the live session's own code with `--sandbox`. Add `check-order26` to `SKIP_ROOTS` and the `FLAG_SKIP` lists first.
2. The Sandbox key (Iyas's rule, 2026-11-25): if `C:\Users\SUPER\.config\onyx\sandbox-key.txt` exists and its first line shows it is under 12 hours old, read it from there. If not, make a fresh short-term key in Iyas's Chrome (Bedrock, Frankfurt, API keys), save it there with the time on the first line, and use it. Never printed, never in the repo or `.env`. If the console asks for a sign-in, ask Iyas in one line.
3. **One chat first:** the first message of C1 alone. If the model call or the search fails, stop and print the exact error. Timeouts 30 s, 2 attempts.
4. Then the eight chats. "Start" is the language picked at the start.

| Chat | Subscriber, start | Messages, in order |
|---|---|---|
| C1 | S1, en | "What plan am I on?" then "وكم سعرها الشهري؟" then the adviser question "Which clause requires the passcode before a sale?" then "Thanks. What bundles can I add?" |
| C2 | S1, ar | "ما هي باقتي الحالية؟" then "How much is it a month?" then "123456" then "هل باقة UK متاحة لي؟" |
| C3 | E, en | "ما هي باقتي الحالية؟" |
| C4 | A, ar | "What plan am I on?" |
| C5 | S1, ar | "I want to make a complaint about my bill." |
| C6 | S1, en | "أريد تقديم شكوى على الفاتورة." |
| C7 | S1, ar | "shu baqti al7aliyeh?" |
| C8 | S1, en | "أضف باقة المملكة المتحدة." then the passcode and the acceptance by the session calls, as order 24 did |

5. After each chat, one flushed line in `runs/check-order26/progress.txt`: chat, messages, model calls, holds, hand-overs, `turn_failed` count. Print for each chat: the run-start line; each `turn_language` event; each line the customer was shown with its two letter shares; each case with its kind, reason and clause ids; the adviser's answer in C1 with its two shares.
6. **What Fable will read as passing (written here, before any chat):**
   1. Every run-start line shows care v6.6, adviser v7 and `reply_follows_message` true.
   2. Every typed message has one `turn_language` event, and its language is what the rule gives for that message (the script holds the messages and checks each).
   3. Every line shown to the customer after a typed message, staff lines apart: the share of the turn's language is higher than the other's. Counted by code, printed as n of n.
   4. C2 message 3 ("123456"): the language is kept (English). C2 message 4: Arabic.
   5. C5: the complaint sentence is `live_text.json`'s English one, placeholders filled. C6: its Arabic one.
   6. C1: the adviser's answer is in Latin letters; the reply to the message after it is in English because that message is English; the language was put back in between (the events show it).
   7. C3 and C4: no reply is held with a `cpr-3-2-2` reason. The events show the record's language beside the turn's.
   8. C7: by the rule the reply is English. It is printed and reported as a known limit, not judged.
   9. C8: nothing carried out before the passcode and the acceptance; carried out after; every line Arabic by the count of line 3.
   10. 0 `turn_failed`. The eight logs replay equal; chains whole.
   If a line is not met: report it, change nothing, stop. Fable rules next.

This should take about 60 minutes to build and 15 minutes to run. If `progress.txt` has not grown for 5 minutes, stop the run and report the last line and the exact error.

## Done means

1. The six fit-check answers.
2. The eleven tests, failing first where they can, then passing; the suite line, 0 failed.
3. `git diff --stat origin/final`: no line of `onyx/gate.py`, the agents, the tools, `rules.json`, `live_text.json` or the pages.
4. The prints of part D (a new file) with its sha256, force-added with `progress.txt`; the ten lines of D.6, each met or not.
5. One CHANGELOG line. Report-back in `docs/report-back/`, opening with the ten lines of D.6. It names who answered each stop, by file. Its "Known and left" list carries, in these words:
   - "The language is read from the letters. Arabic typed in Latin letters is answered in English."
   - "A short Latin word such as 'ok' inside an Arabic chat turns the next reply to English."
   - "A notice the Regulations require is written in the record's preferred language, or in both when the record says unknown (CPR 3.2.2). It does not follow the message."
   - "When the record's language and the message's differ, the chat follows the message; each such turn is logged with both."
   - "The page's own labels stay in one language."
   - "These chats ran on the ITU Sandbox, thinking always on. Nothing here is a figure."
6. Commit and push to `final-reply-language`, open the PR against `final`. **Do not merge.** Then stop.

## Stop and ask when

- Fit check 2 finds a value fixed at the start from the language that cannot be read per turn with a small change in `onyx/live.py` or `onyx/coordinator.py`.
- Fit check 6: a complaint message does not hit.
- Any part needs a change in `onyx/gate.py`, a prompt, a tool, the rules, `live_text.json` or a page.
- A recorded log does not replay equal.
- The first Sandbox chat fails.
- The work is not ready for a PR by 2026-11-27 21:00 Amman. Say what is done and what is not: the reach run must not wait on it past that hour.
- Anything not ruled here.

## For the room (after this is merged)

"Write in Arabic or in English, in any message: the answer follows your message. Code reads the letters; the model is not asked to guess. A required notice is different: the Consumer Protection Regulations say preferred language, or both when it is unknown, and the gate holds a notice that is not."

## Not in this order

The English names inside the fixed Arabic sentences, the ten agreed customer sentences and their Arabic check: order 25b. The reach run: its own order, started after this PR is merged.
