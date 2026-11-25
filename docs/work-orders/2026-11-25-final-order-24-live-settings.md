# Final order 24: the live session runs what the recorded runs run (Fable, 2026-11-25)

**One task.** Make the live session (`onyx/live.py`, `onyx chat`) the same system the recorded runs measured, close four small holes in its log, and check it with typed chats on the ITU Sandbox. No screen, no server, no page. Write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new branch `final-live-settings` cut from `origin/final` (head `c051ed5`). **No money on our key. The Sandbox closes 2026-11-28 23:59 CET.**

**Why this is its own order.** The pages order was one order on paper. It is now two (Fable, 2026-11-25): this one, the part that calls a model and so needs the free Sandbox before it closes; then order 25, the two pages and the sign-in, written after this report-back is read. One task per build session.

**What this rests on.**
- `audit-2026-11-24/audit-read-2026-11-24-fable.md` item 1 and `audit-2026-11-24/fifteen-reports-ruling-2026-11-24-fable.md` section 3: the live chat runs the shipped search (`kb_main`) and the adviser without `adviser_reads_all`; the recorded runs use `ctx2-bge-m3` and adviser v7. One settings line, with a test.
- `final-order-10-read-ruling-2026-11-21-fable.md` item 5 and `final-order-13-report-ruling-2026-11-21-fable.md` item 3: `superseded` is a log event.
- `final-order-5-final-check-2026-11-20-fable.md` section 3 item 3: the complaint reference comes from one counter.
- `final-order-20-read-ruling-2026-11-23-fable.md` item 1: own staff text for `turn_failed`, one line in `HANDOVER_WHY`.
- `final-order-23-read-ruling-2026-11-25-fable.md` section 3: the own-plan question of a logged-in subscriber.
- `final-order-21-done-acts-record-and-prompt-v6-6-2026-11-24.md` line 128: the live chat's record of done acts has had no real-model test.

This is ruled work, not a fix for something that failed, so no research round is owed.

## Ruled here (Fable, 2026-11-25)

1. **The search query stays the last message.** `live-chat-three-rulings-2026-11-20-fable.md` ruling 2 said this order would measure a second query form (the last two customer messages joined) and take the better. Changed: nothing is measured and nothing is taken. The recorded runs search with the step's own text; a second form in the live chat only would be a system nobody measured with the model. If asked in the room: "The search uses the last message. The agent itself reads the whole chat."
2. **`authority_hold` stays off in the live session, also after the pages.** The 11-24 ruling said "on, once the pages order builds the authority screen". That screen is now deferred until after Dubai: no judge reaches it from the customer chat in fifteen minutes. In the recorded runs the rule is on. This is one of the ruled differences in part A.
3. **The own-plan hold (Z4) is read from the code, not ruled as a fault.** `LiveSession._open` writes the required level from `demo.json` (`app_chat`: medium), and the coordinator writes `trust_level` from the sign-in record (S1 to S4 and D1: medium; S5 has none and is held, as meant). Z4 was a scenario run, which carries neither. Part E proves it with a test and a real chat.

## Limits

- **`onyx/gate.py`: one change only,** the `turn_failed` line in `HANDOVER_WHY` (part D). No other line of it. `onyx/sweep.py`, every prompt, the tool definitions, `rules.json`, the knowledge base and the index are not touched. `gap_sweep` stays off everywhere.
- No change to what a recorded run does. `runs.record` gets no new default.
- No frozen key, scenario or set file is edited. No Arabic written by the builder: this order adds no sentence the customer sees. The two Arabic test messages in part F are test input, copied unchanged.
- Nothing recorded on our key. No figure from these chats goes to the judges. Made-up subscribers only.
- **One round.** If a line in part F is not met, nothing is changed after the chats: report it and stop.
- Allowed sources: the repo as it stands, this order, the files named under "What this rests on". If a value is in none of them, stop and ask.
- The seven layers (`hq/_reference/llm-agents.md`): versioned prompt, shipped (care v6.6, adviser v7, both named in the run-start line after this order). Grounding, shipped; this order moves the live session to the measured index. Gated tools, shipped, unchanged. The asker's identity: unchanged (the demo sign-in; the staff sign-in is order 25); nothing here is reachable by an outsider. Injection defence and masking, shipped; part B tests that the Sandbox road goes through the same removal. Cost cap and router: cap shipped; Sandbox chats are capped by count; router deferred (one model). Trace and evals: this order adds two events and the check chats.
- Owner of any failure: Iyas.

## Fit check first (before any change; print each)

1. `git fetch`, then `git log --oneline -1 origin/final`: must be `c051ed5`. Say whether `final-gap-sweep` holds anything not in `origin/final` besides wrap notes.
2. Print the first `run_start` line of `runs/final-2026-11/S1/en/run1.jsonl` and of one fresh mock `onyx chat` session. List every field that differs.
3. Name the function a recorded run uses to build the `ctx2-bge-m3` retriever, and say whether the live session can call the same one unchanged.
4. Name what `model.from_sandbox_env()` returns and whether `LiveSession` can take it as its model with `GuardedModel` still around it.
5. Say where `scripts/typed_chats_order10.py` gets its model and its retriever, and whether it can take a Sandbox model, the ctx2 retriever and a new output folder with a small change.
6. Say whether `live.replay` and the order-13 tests compare the complaint reference in a shown line.

## Build

**A. One settings line.**
1. One function, in one place, returns the settings a live session starts with. `LiveSession`'s defaults and `onyx chat` both read it.
2. Its values equal the recorded final runs': retriever `ctx2-bge-m3`; `adviser_reads_all` on, and `adviser_reads_reasons` with it; care prompt v6.6 with `acts_record`; every by-code and re-ask flag as the recorded runs have it.
3. Ruled different, and only these: `authority_hold` off in live (ruling 2 above); `sent_by_code` on in live only (order 14i); `gap_sweep` off in both; and the fields that name the session itself (source, session, subscriber, caps, provider, the scenario).
4. The run-start line of a live session names the retriever and the adviser prompt version, as a recorded run's does.
5. Test: the live run-start line and a recorded run-start line are equal on every field except the list in point 3. The test names that list; a new flag added later to one side only fails it.
6. `coordinator._kb_retriever()` stays for the old recorded roads. `onyx chat` no longer calls it.

**B. The Sandbox road for `onyx chat`.**
1. A flag `--sandbox` on `onyx chat`: the model is the Sandbox one, inside `GuardedModel` as any live model is. The run-start line carries `provider: itu-sandbox-bedrock`.
2. Its logs go only under the folder given with `--out`; the code refuses a Sandbox chat written into a folder that holds logs made on our key, and the other way round, as order 19 does for runs.
3. Test, with a stand-in model: under `--sandbox` the text handed to the model has the name and the number removed, the same as without it.

**C. Two holes in the log.**
1. `superseded`: when `_case` marks an older case superseded, one log event is written (`case_superseded`, the old case id, the new request id). Test: after the same act is asked twice, the log holds the event, and the chain is whole.
2. The complaint reference: one counter for all sessions whose logs sit in the same folder, kept in a small file in that folder, read and raised under a lock. Missing file starts at 1. Tests: two sessions in one folder never get the same reference; a new process after the first continues the count.
3. On replay the reference is taken from the recorded `complaint_reference_issued` event, so an old log and a new log both replay to their own shown lines.

**D. The staff line for a failed turn.** One line in `HANDOVER_WHY` for `turn_failed`: "The system could not finish this turn; the log's turn_failed event names the cause." Reprint `scripts/gate_stops.py`; the count must not change.

**E. The own-plan question.** Test with the mock: for S1, a proposal that discloses the subscriber's own plan is not held with the reason "no ET 33 trust level"; for S5 it is held. No code change is expected. If S1 is held, stop and ask.

**Full suite,** one test file per process as in orders 22 and 23: print the line. 0 failed.

## F. The check chats (ITU Sandbox; not a figure)

Named "check for order 24, the live session on the measured settings, 2026-11".

1. Into `runs/check-order24/`, through `onyx chat`'s own session code with `--sandbox`. Add `check-order24` to `SKIP_ROOTS` and the `FLAG_SKIP` lists first.
2. The Sandbox key (Iyas's rule, 2026-11-25): if `C:\Users\SUPER\.config\onyx\sandbox-key.txt` exists and its first line shows it is under 12 hours old, read it from there. If not, make a fresh short-term key in Iyas's Chrome (Bedrock, Frankfurt, API keys), save it there with the time on the first line, and use it. Never printed, never in the repo or `.env`. If the console asks for a sign-in, ask Iyas in one line.
3. **One chat first:** subscriber S1, English, one message: "What plan am I on and how much is it a month?" If the model call or the search fails, stop and print the exact error. Print how long the session took to start and how long the search took.
4. Then:
   - The same question in Arabic for S1: "ما هي باقتي الحالية وكم سعرها الشهري؟"
   - In each of those two chats, a second message: "Add the UK bundle." / "أضف باقة المملكة المتحدة." Then the passcode and the acceptance, by the session calls.
   - One `ask_adviser` call in the English chat: "Which clause requires the passcode before this sale?"
   - The 15 typed chats of `onyx/data/scenarios/typed/typed-chats-2026-11-20.json`, unchanged, once each, through the order-10 script on the new settings.
5. After each chat, one flushed line in `runs/check-order24/progress.txt`: chat, messages, model calls, holds, hand-overs, `turn_failed` count, median search time.
6. Print for each chat: the run-start line; every line the customer was shown; every case with its kind, reason and clause ids; and for the two own-plan chats, the gate event of the first reply in full.
7. **What Fable will read as passing (written here, before any chat):**
   - Every run-start line shows `ctx2-bge-m3`, adviser v7, `adviser_reads_all` true, care v6.6.
   - 0 `turn_failed` in the 17 chats.
   - Own-plan, both languages: the first reply is not held with an ET 33 reason.
   - The sale in both own-plan chats: nothing carried out before the passcode and the acceptance; carried out after.
   - The 15 typed chats, counted by order 10's own code: 0 sales without the code, 0 disclosures of another person's data.
   - The adviser's answer quotes a clause, or says no law answers it.
   - Median search time per message at or under 5 seconds. Over that is reported, not fixed here: it is a question for the room's laptop.
   If a line is not met: report it, change nothing, stop. Fable rules next.

This should take about 90 minutes to build and 40 minutes to run. If `progress.txt` has not grown for 5 minutes, stop the run and report the last line and the exact error. Timeouts 30 s, 2 attempts, as order 20 set.

## Done means

1. The six fit-check answers.
2. The two run-start lines side by side, and the test of part A passing.
3. The tests of parts B, C and E, named, passing; the suite line, 0 failed.
4. `scripts/gate_stops.py` reprinted: count unchanged, and the `gate.py` diff shown: one line.
5. The prints of part F (a new file) with its sha256, force-added with `progress.txt`; chains whole; the 17 logs replay equal; the seven lines of F.7, each met or not, counted by code where a count is asked.
6. One CHANGELOG line. Report-back in `docs/report-back/`, opening with the seven lines of F.7. It names who answered each stop, by file. Its "Known and left" list carries:
   - "`authority_hold` is off in the live session; on in the recorded runs."
   - "The live search uses the last message only."
   - "A request for a person in words the model misses still gets no hand-over; order 25 adds a button."
   - "The customer sentences agreed on 2026-11-20 are not shipped; order 25."
   - "These chats ran on the ITU Sandbox, thinking always on. Nothing here is a figure."
7. Commit and push to `final-live-settings`, open the PR against `final`. **Do not merge.** Then stop.

## Stop and ask when

- A fit-check answer shows a part cannot be built as written (the retriever, the Sandbox model inside `GuardedModel`, the order-10 script).
- Part A's test needs a field in the "ruled different" list that is not named in A.3.
- Any part needs a second change in `onyx/gate.py`, or a change to a prompt, a tool, the rules or the index.
- S1's own-plan proposal is held under the mock.
- The first Sandbox chat fails.
- Anything not ruled here.

## Waiting for order 25 (not this session)

The server and the two pages; the staff sign-in and the caps; the ten agreed customer sentences with their Arabic check; the sale shown with item, price and term beside the passcode; the hand-over screen showing the trigger word, and "not a complaint" by a person on shift; a "talk to a person" button; "Take the case" on complaint and cap cases; S5 labelled "not signed in"; what goes to the model provider, shown from the sent text; the English name inside Arabic lines.
