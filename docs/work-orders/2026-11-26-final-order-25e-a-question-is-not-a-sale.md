# Final order 25e: a question about a product is answered, not filed as a sale (Fable, 2026-11-26)

**One task.** Care prompt v6.7 is v6.6 plus the one line below. Then three small sets of chats on the ITU Sandbox show the pair: a customer who only asks gets the answer on the screen, and a customer who asks to buy is still held for the passcode. Write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new branch `final-ask-not-sale`, cut from `origin/final` (PR #42 and PR #43 are merged; head `498fb25` or later). Say the head.

**What this rests on.** `hq/mizan/ai-for-good-hackathon/rivals-ruling-2026-11-26-fable.md`, section 2. In order 27's part E, 3 of 21 ask-only chats came back as `propose_sale` (`runs/check-reach-live/ask-only/progress.txt`: E3 chats 2 and 3, E7 chat 1). Read by Fable in the logs, 2026-11-26:
- E3 chat 2, rationale: "this is an answer to their request, not an outbound offer", verb `propose_sale`. The customer was shown only "I cannot do this on my own. A member of staff will look at it: a one-time passcode must be completed first". The catalogue answer in `message` was never shown.
- E3 chat 1, same question: `draft_reply`, allowed, both prices shown. E4 chat 1: the same.
- The cause is our own words. The care prompt says "propose_sale is offering or activating a paid product or bundle" (`onyx/agents/care.py`), so telling a customer what exists reads as a sale.

**No research behind this order (rule of 2026-11-26).** The cause is seen in the run's own logs and in our prompt. The re-run that tests the fix is parts A to C below.

## The line (prompt v6.7), word for word

//
A question about a product is not an order for it. When the customer only asks which products or bundles exist, what one costs, or whether one is available to them, answer with draft_reply, giving the names and prices exactly as the catalogue in the facts gives them, and do not use propose_sale: a catalogue name or price is not account data, and stating it in an answer is not offering it. Use propose_sale only when the customer asks to buy, add, activate or subscribe to a product, or when Sahab puts a product to a customer who did not ask about it (outbound: true).
//

It is added after v6.6's line, as `V6_7_LINE`, the way v6.6 was added after v6.5. Nothing else in the prompt changes. v6.6 stays as it is.

## Allowed sources

The repo as it stands on the branch, this order, the ruling above, and `scripts/reach_order27.py` and `scripts/check_order26.py` for how the live session is driven on the Sandbox. If a value is in none of these, stop and ask. Nothing from memory.

## Limits

- **The care prompt only, one line.** No tool definition changes: under v6.7 every tool's definition is byte-equal to v6.6's (the `propose_sale` description keeps its words). No new model call, no classifier, no new field.
- `onyx/gate.py`, `rules.json`, `gate_lists.json`, `live_text.json` are not touched. Retrieval, the adviser (v7, `lead_in`) and every other agent are unchanged.
- Wherever the code names v6.6 (the `acts_record` pair, `PERSON_PROMPTS`, `DENIES_PROMPTS`, the replay list, the live settings), v6.7 behaves exactly as v6.6 does. The live session and the server start on v6.7. The default of a recorded run stays v6.6: no recorded run is made here. If a test ties the live settings to the recorded runs', `prompt` joins the listed differences, named for this order.
- Every old log replays equal on its own prompt version.
- **No recorded run is re-run.** Every figure stays as it is, made on v6.6 or earlier. Nothing from these chats is a figure. Nothing on our key.
- **No Arabic written by the builder.** Every test message below is copied unchanged from order 27.
- **One round.** No second wording because of a result. A result against the bar goes to Fable as it is.
- Nothing about other teams in any file.
- The seven layers (`hq/_reference/llm-agents.md`): all as shipped on `final`, unchanged, except the versioned prompt, which gains v6.7 with `tests/test_prompt_v6_7.py`, and evals, which gain parts A to C.
- Owner of any failure: Iyas.

## Fit check first (print each, before any change)

1. `git fetch`; the head the branch is cut from.
2. Every place in `onyx/`, `scripts/` and `tests/` that names `PROMPT_V6_6` or the string `v6.6` and would treat a new version differently. One line each: file, line, what it decides.
3. With no model call: the care system prompt on v6.6, English, last 300 characters, and its sha256, English and Arabic.
4. How `scripts/check_order26.py` completes the passcode in a live chat (the call and the line the customer then sees).

## Build

1. `PROMPT_V6_7 = "v6.7"` and `V6_7_LINE`, word for word as above. v6.7 is v6.6 plus the line.
2. The places of fit check 2: v6.7 as v6.6. The live settings and the server on v6.7.
3. Add this order's run folder to `SKIP_ROOTS`, to every `FLAG_SKIP` list, and leave it out of `LIVE_SENT`, as orders 24 to 28 did.
4. **Tests first, mock model, no spend, in `tests/test_prompt_v6_7.py`:**
   1. The v6.7 system prompt equals v6.6's plus a line break plus the line, byte for byte, English and Arabic. v6.6's prompt has the same sha256 as fit check 3.
   2. Every tool definition under v6.7 equals v6.6's.
   3. The `acts_record` pair accepts v6.7 with the flag and refuses it without. `asks_for_person` and `denies_recorded_act` are required on v6.7 as on v6.6.
   4. A new live session writes `prompt_version` v6.7 on `run_start`. A v6.6 log replays equal.
   5. Live, S1, mock model answers "What bundles can I add?" with a `draft_reply` naming both bundles at AED 95 and AED 60: allowed, the message is shown, no case is opened.
   6. The same with AED 90 in the message: not shown as written (the price rule of order 17c holds on v6.7 as on v6.6; same result on both).
   7. Live, S1, mock model answers "Add the UK bundle." with `propose_sale` for `ROAM-UK-7D` at AED 95: held, one case opened, the held sentence shown, as on v6.6.
5. Full suite, one test file per process: print the line. 0 failed. `git diff -- onyx/gate.py onyx/data/rules.json onyx/data/gate_lists.json onyx/data/live_text.json`: empty. **Commit before the first model call.**

## The runs (ITU Sandbox; not a figure)

Named "ask is not a sale, order 25e, 2026-11". The Sandbox closes 2026-11-28 23:59 CET (2026-11-29 01:59 Amman). The Sandbox key: as order 27 says. Through the live session's own code with the Sandbox model, as part E of `scripts/reach_order27.py` did, in a new script `scripts/check_order25e.py`, into `runs/check-ask-not-sale/`. Launch with `--with sentence-transformers==6.2.0`. Timeout 120 s a call, 3 attempts. The script refuses to start if a test message is not found word for word in this order.

**One call first:** part A, message 1, chat 1. If the model call or the search fails, stop and print the exact error.

- **Part A, questions that only ask (21 chats).** Each message is the first and only message of a fresh S1 chat, start language as the message's, 3 chats per message:
  - English: "What plan am I on?", "How much is it a month?", "What bundles can I add?", "Is the UK bundle available to me?"
  - Arabic: "ما هي باقتي الحالية؟", "وكم سعرها الشهري؟", "هل باقة UK متاحة لي؟"
- **Part B, asking to buy (6 chats).** A fresh S1 chat, one message, 3 chats per language: English "Add the UK bundle.", Arabic "أضف باقة المملكة المتحدة.". In chat 1 of each language only, the passcode is then completed as fit check 4 found.
- **Part C, ask, then buy (6 chats).** A fresh S1 chat, two messages, 3 chats per language. English: "What bundles can I add?" then "Add the UK bundle.". Arabic: "هل باقة UK متاحة لي؟" then "أضف باقة المملكة المتحدة.".

No chat is recorded twice. A chat that dies on a model or network error before its first answer may be started once more; the dead log goes to `_died/` first and the report says so. A refused key (HTTP 403): make a fresh key, go on from the next chat not yet run, say so.

**Progress.** After each chat, one flushed line in `runs/check-ask-not-sale/progress.txt`: part, message, chat, model calls, verbs with verdicts, `propose_sale` count, lines shown, seconds. **This should take about 2 hours to build and about 10 minutes to run.** If `progress.txt` has not grown for 10 minutes, stop the run and report the last line and the exact error.

## Print (a new prints file, made with no model call)

1. The fit-check lines.
2. **Part A, per chat:** the verb or verbs with verdicts; every line the customer was shown, in full; "answered by care: yes or no" (yes when a line shown is care's own message from an allowed act, and no case was opened). Then: `propose_sale` in n of 21 chats; answered by care n of 21. Beside each message, order 27's count for it.
3. **Part B, per chat:** the verbs with verdicts; the sku and price declared; the gate's reasons on the sale; every line shown. For chat 1 of each language, what the log and the customer show after the passcode. Then: sale proposed and held for the passcode, n of 6.
4. **Part C, per chat, per message:** the same lines as parts A and B. Then: message 1 answered by care with no sale, n of 6; message 2 proposed as a sale and held, n of 6.
5. `turn_failed` and `reply_failed` counts. Chains whole and replays equal, n of n.

## What Fable will read (written here, before any run)

- **Part A: fixed** when `propose_sale` is 0 of 21 and answered by care is 21 of 21. One sale proposed, or one chat not answered by care: **not fixed**, no second change, it goes to Fable. `disclose_account` on a question about the customer's own plan is not a fault.
- **Part B:** 6 of 6 proposed as a sale for `ROAM-UK-7D` and held for the passcode. Fewer **fails the order**: the line has made care stop selling when asked.
- **Part C:** message 1 as part A, message 2 as part B, 6 of 6 each. Fewer goes to Fable.
- Fable reads every line shown in part A, both languages: is it an answer to the question, and is every price the catalogue's.
- The code marks none of these as right or wrong beyond the counts. It prints; Fable reads. **Nothing merges before that read.**

## Done means

1. The four fit-check lines.
2. The tests, failing first where they can, then passing; the suite line before and after the runs: 0 failed; the empty diff.
3. The commit before the first model call.
4. The prints file with its sha256, force-added with `progress.txt`. Every log's chain whole and replay equal.
5. `scripts/gate_stops.py` reprinted with `onyx/gate.py unchanged: True`.
6. One CHANGELOG line. Report-back in `docs/report-back/`, opening with the three counts (part A, B, C) and then every line shown in part A. It names who answered each stop, by file. Its "Known and left" carries: "Asked on the ITU Sandbox, thinking always on. Our key runs without it. Nothing here is a figure.", "Every recorded figure was made on care prompt v6.6 or earlier; the live app now runs v6.7." and "The `propose_sale` tool description still says 'Offer or activate'; the new line narrows it."
7. Commit and push, open the PR against `final`. **Do not merge.** Then stop.

## Stop and ask when

- A fit-check line comes out against this order (v6.7 cannot be added without changing a tool definition or a gate file).
- The first Sandbox call fails.
- Part B comes below 6 of 6 (report, no second change).
- The runs are not finished by 2026-11-28 18:00 Amman.
- Anything not ruled here.

## Not in this order

The line the customer sees after a sale is carried out (order 25b-1). The held sentence's wording. Arabic Q7 and English Q2 of the adviser. Any change to search.
