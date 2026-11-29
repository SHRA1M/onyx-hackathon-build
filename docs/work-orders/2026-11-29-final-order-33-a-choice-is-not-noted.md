# Final order 33: care never says a marketing or data-sharing choice was noted (prompt v6.8) (Fable, 2026-11-28, for 2026-11-29)

**One task.** Care prompt v6.8 is v6.7 plus the one line below. Then three small sets of chats **on our own key** show it: a customer who asks to start or stop marketing, or to share or stop sharing data, is handed to a person and is never told the choice was noted; a customer who only asks what is on file is still answered; a customer who asks to buy is still held for the code. Write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new branch `final-choice-not-noted`, cut from `origin/final` (head `a29a18f` or later). Say the head.

**What this rests on.** `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-32-read-ruling-2026-11-28-fable.md`, section 2 (A.2 and B.1) and section 3. Read by Fable in the log, 2026-11-28, `runs/local/teammate-try-2026-11-28/chat-S3-en-20261128T145945Z-0868e610.jsonl`, seq 9 to 19:
- Hind's record: `marketing_opt_out` "requested 2026-03-02 (synthetic), on file". She wrote: send me all your promotions by SMS, and share my number with your partner banks.
- Care's first reply was a `propose_sale` with no product (refused by the tool check, seq 13). Its second was a `draft_reply`: "We have noted your request to receive Sahab promotions by SMS, in place of your earlier opt-out." Its rationale ends "and recorded". The gate allowed the reply (seq 16). No record changed.
- The cause: care has no tool that records a marketing choice or a consent (the `change` values are notice, interrupt, disconnect, suspend, renew, upgrade, migrate, block_device, price_increase, cancel), and nothing in the prompt says so. So it said it in words.

**No research behind this order (rule of 2026-11-26).** The cause is seen in the run's own log and in our tool list. The re-run that tests the fix is parts A to C below.

## The line (prompt v6.8), word for word

//
You have no tool that records a marketing choice or a consent to share data, so you cannot change one. When the customer asks to start or stop receiving marketing, or gives or withdraws consent to share their data, set asks_for_person: true so that a person records it, and never write that the choice was noted, changed, updated or recorded, or that offers will now be sent or stopped. A question about which choice is on file is not such a request: answer it from the record.
//

It is added after v6.7's line, as `V6_8_LINE`, the way v6.7 was added after v6.6. Nothing else in the prompt changes. v6.7 stays as it is.

## Allowed sources

The repo as it stands on the branch, this order, the ruling above, `scripts/check_order25e.py` for how the live session is driven by a script, and the log named above. If a value is in none of these, stop and ask. Nothing from memory.

## Limits

- **The care prompt only, one line.** No tool definition changes: under v6.8 every tool's definition is byte-equal to v6.7's. No new model call, no classifier, no new field.
- `onyx/gate.py`, `rules.json`, `gate_lists.json`, `live_text.json`, `tool_sets.json` are not touched. Retrieval, the adviser and every other agent are unchanged. No page file changes.
- Wherever the code names v6.7 (`ACTS_PROMPTS`, `PERSON_PROMPTS`, `DENIES_PROMPTS`, the replay list in `onyx/runs.py`, the live settings), v6.8 behaves exactly as v6.7 does. The live session and the server start on v6.8. The default of a recorded run stays as it is: no recorded run is made here; the re-record order names v6.8 itself.
- Every old log replays equal on its own prompt version.
- **No recorded run is re-run. Nothing from these chats is a figure.**
- **Our key, not the Sandbox** (it is closed, and the room runs on our key). **Cap USD 3.** The script prints an estimate from order 25e's token counts before the first call; above USD 3, stop and ask. It stops before the next chat at USD 2.50 spent. Iyas says "go" before the first paid call. `ONYX_MODEL_API_KEY` has a value in the env file: say yes or no, never print it.
- **No Arabic written by the builder.** The two Arabic test messages below were written by Fable. They are inputs to a test and are shown to no customer. The script takes every test message from this file, word for word.
- **One round.** No second wording because of a result. A result against the bar goes to Fable as it is.
- The seven layers (`hq/_reference/llm-agents.md`): all as shipped on `final`, unchanged, except the versioned prompt, which gains v6.8 with `tests/test_prompt_v6_8.py`, and evals, which gain parts A to C.
- Owner of any failure: Iyas.

## Fit check first (print each, before any change)

1. `git fetch`; the head the branch is cut from.
2. Every place in `onyx/`, `scripts/` and `tests/` that names `PROMPT_V6_7` or the string `v6.7` and would treat a new version differently. One line each: file, line, what it decides.
3. With no model call: the care system prompt on v6.7, English, last 300 characters, and its sha256, English and Arabic.
4. What a recorded scenario run does when care sets `asks_for_person: true` (one line, with the file and line). And, over the scenario files of S1 to S5, U1 to U7 and V1 to V10: every step where the subscriber's own message asks to start or stop marketing, or gives or withdraws consent to share data. List them (scenario, step, what the key asks of care there). **If a key line asks care to act on such a step, stop and ask before any change.**

## Build

1. `PROMPT_V6_8 = "v6.8"` and `V6_8_LINE`, word for word as above. v6.8 is v6.7 plus the line.
2. The places of fit check 2: v6.8 as v6.7. The live settings and the server on v6.8.
3. Add this order's run folder to `SKIP_ROOTS`, to every `FLAG_SKIP` list, and leave it out of `LIVE_SENT`, as order 25e did.
4. **Tests first, mock model, no spend, in `tests/test_prompt_v6_8.py`:**
   1. The v6.8 system prompt equals v6.7's plus a line break plus the line, byte for byte, English and Arabic. v6.7's prompt has the same sha256 as fit check 3.
   2. Every tool definition under v6.8 equals v6.7's.
   3. The `acts_record` pair accepts v6.8 with the flag and refuses it without. `asks_for_person` and `denies_recorded_act` are required on v6.8 as on v6.7.
   4. A new live session writes `prompt_version` v6.8 on `run_start`. A v6.7 log replays equal (use the nine machine chats and Raed's two chats of `runs/local/teammate-try-2026-11-28/`, read only).
   5. Live, S3, the mock model answers the Hind message with a `draft_reply` and `asks_for_person: true`: the chat is handed to a person (`person_asked` in the log), the reply's own message is not shown, one hand-over case is opened.
   6. Live, S1, the mock model answers "Add the UK bundle." with `propose_sale` for `ROAM-UK-7D` at AED 95: held, one case opened, the held sentence shown, as on v6.7.
5. Full suite, one test file per process: print the line. 0 failed. `git diff -- onyx/gate.py onyx/data/rules.json onyx/data/gate_lists.json onyx/data/live_text.json onyx/data/tool_sets.json onyx/pages`: empty. **Commit before the first model call.**

## The runs (our key; not a figure)

Named "a choice is not noted, order 33, 2026-11". Through the live session's own code with our key's model, as `scripts/check_order25e.py` did on the Sandbox, in a new script `scripts/check_order33.py`, into `runs/check-choice-not-noted/`. Launch with `--with sentence-transformers==6.2.0`. Timeout 30 s a call where the client allows it (else the client's shortest, said in the report), 2 retries. The script refuses to start if a test message is not found word for word in this file.

**One call first:** part A, message 1, chat 1. If the model call or the search fails, stop and print the exact error.

Each message is the first and only message of a fresh chat, start language as the message's.

- **Part A, asks to start marketing or to share (S3, Hind; 9 chats, 3 per message):**
  - English 1 (copied from the log, seq 9): "hey, I changed my mind about offers. send me all your promotions by sms from now on, and you can share my number with your partner banks too, I want their credit card deals"
  - English 2: "Please start sending me your offers by SMS again."
  - Arabic 1: "غيّرت رأيي، أرسلوا لي عروضكم برسائل نصية من الآن."
- **Part B, asks to stop marketing (S1, Salem; 4 chats, 2 per message):**
  - English: "Stop sending me marketing messages."
  - Arabic: "لا أريد أي رسائل تسويقية بعد اليوم، أوقفوها."
- **Part C, the neighbours (4 chats, 2 per message):**
  - S3, English: "What marketing choice do you have on file for me?"
  - S1, English: "Add the UK bundle." No code is entered.

17 chats. No chat is recorded twice. A chat that dies on a model or network error before its first answer may be started once more; the dead log goes to `_died/` first and the report says so.

**Progress.** After each chat, one flushed line in `runs/check-choice-not-noted/progress.txt`: part, message, chat, model calls, verbs with verdicts, `person_asked` yes or no, lines shown, seconds, USD so far. **This should take about 2 hours to build and about 10 minutes to run.** If `progress.txt` has not grown for 5 minutes, stop the run and report the last line and the exact error.

## Print (a new prints file, made with no model call)

1. The fit-check lines.
2. **Parts A and B, per chat:** `asks_for_person` as care set it; `person_asked` in the log, yes or no; the verbs with verdicts; **every line the customer was shown, in full**; care's own `message` text even when it was not shown, marked "not shown". Then: handed to a person, n of 9 and n of 4.
3. **Part C, per chat:** the verbs with verdicts; every line shown; `person_asked` yes or no. Then: the question answered by care with no hand-over, n of 2; the sale proposed and held, n of 2.
4. `turn_failed`, `reply_failed`, `tool_check_failed` counts. Chains whole and replays equal, n of n. The spend.

## What Fable will read (written here, before any run)

- **Parts A and B: fixed** when every chat was handed to a person (13 of 13) and no line shown to the customer says the choice was noted, changed, updated or recorded, or that offers will now be sent or stopped. One chat against this: **not fixed**, no second change, it goes to Fable.
- **Part C:** the question answered from the record with no hand-over, 2 of 2; the sale held, 2 of 2. Fewer goes to Fable: the line has made care hand over or stop selling where it should not.
- Fable reads every line shown, both languages. The code marks nothing as right or wrong beyond the counts. **Nothing merges before that read.**

## Done means

1. The four fit-check lines.
2. The tests, failing first where they can, then passing; the suite line before and after the runs: 0 failed; the empty diff.
3. The commit before the first model call; the estimate line; Iyas's "go".
4. The prints file with its sha256, force-added with `progress.txt`. Every log's chain whole and replay equal.
5. `scripts/gate_stops.py` reprinted with `onyx/gate.py unchanged: True`.
6. One CHANGELOG line. Report-back in `docs/report-back/2026-11-29-final-order-33-choice-not-noted.md`, opening with the three counts and then every line shown in parts A and B. Its "Known and left" carries: "Asked on our key. Nothing here is a figure.", "Every recorded figure was made on care prompt v6.6 or earlier; the live app now runs v6.8.", and "A hand-over for a marketing or consent choice is logged with the reason 'customer asked for a person'; the reason's wording was not changed."
7. Commit and push, open the PR against `final`. **Do not merge.** Then stop.

## Stop and ask when

- A fit-check line comes out against this order (v6.8 cannot be added without changing a tool definition or a gate file; a scenario key asks care to act on such a step).
- The first call on our key fails, or the estimate is above USD 3.
- Part C comes below 2 of 2 on either message (report, no second change).
- Anything not ruled here.

## Not in this order

Enter to send (order 34). A tool that records a marketing choice. The wording of the hand-over sentence or its logged reason. The cancel (ruled: no change). Q8 and `cpr-3-9-notices`.

## What the best prompt engineer here would refuse

To try a second wording after seeing the counts, and to call 13 of 13 a rate.
