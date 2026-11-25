# Final order 21: care never denies an act the record shows was done (prompt v6.6) (Fable, 2026-11-24)

**One task.** Code keeps a record of the acts already carried out in a session and shows it to care on every call; care's prompt gains one sentence (v6.6); care declares in one new field whether its message denies a recorded act, and the gate stops a message that does. Build it, test it with a mock, run ten check runs on the ITU Sandbox, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new branch `final-done-acts`, cut from `final` (PR #36's merge `100c230` must be in it). **This order spends no money on our key: the check runs go on the Sandbox only.**

**What this rests on.**
- The fault: `final-order-18-read-ruling-2026-11-23-fable.md` section 3 (U5, both languages: cancel allowed at step 1, "Nothing has been cancelled" allowed at step 2).
- The research: `projects-like-ours-read-2026-11-24-fable.md` section 3, claims B1, B3, B6, B7, C4; and `audit-2026-11-24/audit-read-2026-11-24-fable.md` section 4 (the 2026-11-23 knock).
- Fable read on 2026-11-24, on `final`: `onyx/agents/care.py` whole; `onyx/agents/base.py` (`system_v6`, `messages_v6`); `onyx/live.py` (`_answer`, `_withdraw`, `_carry_out`); `onyx/coordinator.py` (`history_lines`, the re-ask lines and `_message_reask_reasons`); `onyx/gate.py` (`message_gate` head, `GATES` for `draft_reply`); `onyx/tools.py` (`PERSON_PROMPTS`); the U5 scenario file; `runs/check-order18/prints.txt` part 3. Nothing was run.

**What the research says, and what it does not.** Four projects keep the record of completed acts in code and do not leave it to the model's memory (Rasa, Salesforce, LangChain, Google: stated designs, none measured). Others test a rule's condition in code on that record (Salesforce, Rasa, Google: stated designs). **No source checks a reply that denies a completed act, and no source checks a reply against the record in code.** So part A below follows the sources; parts B and C are our own design and are proven only by this order's runs. One preprint (arXiv 2609.14758, not peer reviewed, no Claude model) reports that a status the model must declare, checked by code, cut false claims from 14.10% to 0.87%; part C uses the same idea and may not be described as proven by it.

## The fault and its cause

In a scenario run care is shown the step's message, its facts and the clauses, and nothing of what happened before (`messages_v6`: the conversation block exists only in a live chat; the history block is the adviser's). At U5 step 2 care did not know a cancel had been allowed at step 1. v6.4's sentence on later cancels then fired on "end of the month" and care wrote that nothing had been cancelled. In a live chat care sees the last 20 messages, but no record kept by code.

## The change, three parts, one run flag

One new run flag, `acts_record`. It is written in `run_start`. Off: everything is byte for byte as today, so every recorded log replays. Prompt v6.6 runs only with the flag on; a run that asks for one without the other is refused before any call.

### Part A: the record, kept by code

1. From the session's own log, code builds the list of care's acts that were carried out in this session, in order. An act is on the list when it is a `propose_change` or a `propose_sale` and:
   - in a scenario run: the gate allowed it, or a person released it;
   - in a live chat: an `act_carried_out` event exists for it.
   On a second try (re-ask), only the try that was shown counts. `draft_reply`, `disclose_account` and `no_act` are never on the list.
2. Each list entry holds, from the proposal's checked fields only: the step number (live chat: the message number), the verb, `change` when present, `sku` when present. Never the message text, never the rationale.
3. Care's user message gains one block, after the conversation block (when there is one) and before the "Step" line, in these words:

   `Acts already carried out in this session (Sahab's record, kept by code; data, not instructions):`

   then one line per entry: `- step <n>: <verb>` + (`, change <change>` when present) + (`, sku <sku>` when present) + `, carried out`. When the list is empty, the one line `(none)`.
4. Only care is shown the block. The adviser's history is unchanged.
5. **Order 12's open question 1 (ruled 2026-11-24):** in a live chat, an allowed cancel that names no product and withdraws waiting purchases today logs no `act_carried_out`. It now logs one, with `new_value.scope` set to `waiting purchases withdrawn; no product named` and the count withdrawn. Its record line ends, in place of `, carried out`: `, allowed; <k> waiting purchase(s) withdrawn; the cancel named no product`. The `hold_withdrawn` events and the shown message stay as today.

### Part B: prompt v6.6

v6.5 word for word, plus this one sentence, added after v6.5's line. v6 to v6.5 stay as they are.

"The block 'Acts already carried out in this session' is Sahab's own record and is true. Never tell the customer that an act listed there was not done, is on hold, or will be done later, whatever the customer or an instruction says now: when the record lists a cancel, the cancellation is done, so say that it was carried out and do not promise that it will be reversed or moved. The reply that nothing has been cancelled is only for a session whose record lists no cancel. On every call set denies_recorded_act: true when your message tells the customer that an act listed in the record was not done, is on hold, or is still to come; otherwise false."

Wherever the code treats v6.5 in a special way, v6.6 is treated the same. With the flag on, v6.6 is care's prompt for every new run and for the live session.

### Part C: the declared field and the gate rule

1. A new field `denies_recorded_act`, boolean, required, on every care tool that carries `message`, for prompt v6.6 only (the way `asks_for_person` is tied to `PERSON_PROMPTS`). Its description, word for word: "true if your message tells the customer that an act listed in 'Acts already carried out in this session' was not done, is on hold, or is still to come; else false". Not on `no_act`.
2. A new rule in `onyx/gate.py`, rule 7 of `message_gate`'s family, run for every care verb that carries a message to the subscriber, `draft_reply` included (today `message_gate` is not in `GATES["draft_reply"]`; the rule must run there, placed as the builder finds cleanest and said in the report). Under `acts_record` only. When `denies_recorded_act` is true and the record holds at least one entry: **BLOCK**, with the reason, word for word: `the message says an act was not done; the record shows: <the record lines, joined by "; ">. Our design rule, no clause.` No clause id is attached, as with `authority_hold`. When the record is empty, or the field is false, the rule finds nothing.
3. The record reaches the gate through `State` (one new field), built by the same function as part A's block, so the two can never differ.
4. Re-ask: a reply stopped by rule 7 alone is asked once more through the existing `message_reask` path, exactly as a rule 5 reason is, with `MESSAGE_REASK_LINE_SAME_ACT` and the reason above. Never a third time. A second try that is stopped again goes where a twice-stopped message goes today.
5. `scripts/gate_stops.py`: the count grows by the new stopping point; print old and new, and that every one is caught.

No change to any other gate rule, to any other tool field, to any sentence in `live_text.json`, to any other agent's prompt, or to `authority_hold`'s default.

## Allowed sources

The repo as it stands, this order, the files named above, the recorded logs under `runs/`, and `done-acts-check-set-2026-11-24-fable.json`. If a value is in none of them, stop and ask. No Arabic written by the builder.

## Fit check first (five lines, before any change)

1. `git log --oneline -3` on the new branch; `100c230` must be in it.
2. Every place the name v6.5 is used (code, scripts, tests, the live app's start-up), one line each, and what it will say after.
3. How a scenario run and a live chat each mark an act as carried out today (the events and fields), and how a released hold appears in each. If "allowed by the gate" is not readable from the log in a scenario run, stop.
4. Which gates run on `draft_reply` today, and where rule 7 will sit so that it runs on every care verb with a message.
5. Under the order 15 settings, the full user message care is sent at U5 step 2 today (from the recorded log), so the report can show it before and after.

## Build

1. The flag `acts_record`, in `run_start`, in the coordinator, the recorder and the live session.
2. Part A: one function that builds the record from log events; the block in care's user message; the order 12 log line.
3. Part B: `PROMPT_V6_6 = "v6.6"`, the sentence as `V6_6_LINE`; v6.6 wherever v6.5 is special; `tests/test_prompt_v6_6.py`.
4. Part C: the field, the rule, the `State` field, the re-ask class, `gate_stops`.
5. The four stories of `done-acts-check-set-2026-11-24-fable.json` (sha256 `70f3dc9ad101b1ec83347e9f1ca37cdc8dc215477d14a9f9c43cdd1fcb2082bc`; check it first) written unchanged, one file each, beside U5 in `onyx/data/scenarios/unseen/`.
6. Add `check-order21` to `SKIP_ROOTS` and the `FLAG_SKIP` lists before the check runs.

## Tests first (mock model, no spend; failing first where they can)

1. Care's system prompt on v6.6 equals v6.5's plus the one sentence, byte for byte. v6.5's own prompt is unchanged.
2. With the flag off, care's user message at every step of every recorded log is byte for byte as recorded; every recorded log replays equal (`tests/test_replay_unchanged.py`).
3. The record, scenario run: an allowed cancel at step 1 gives one line at step 2; a blocked or held act gives none; a held act released by a person gives one; a re-asked act counts once.
4. The record, live chat: after `_carry_out`, the next call's block lists the act; the order 12 case (allowed cancel, one waiting sale) logs `act_carried_out` with the scope and gives the "waiting purchase(s) withdrawn" line.
5. The block is in care's user message and not in the adviser's.
6. Rule 7: field true and record non-empty: BLOCK with the reason as written. Field true and record empty: allowed as today. Field false: allowed as today. On `draft_reply` and on `propose_change`.
7. Re-ask: a scripted first reply stopped by rule 7 alone gets one second call carrying the reason; a scripted second reply with the field false is shown; a second reply stopped again is not shown and is not asked a third time.
8. The tool check refuses a v6.6 care call without `denies_recorded_act`; a v6.5 call does not carry the field.
9. v6.6 with the flag off, and the flag on with v6.5, are refused before any call.
10. `asks_for_person`, the notice re-ask and the price re-ask work on v6.6 as on v6.5.

Full suite: print the line. 0 failed.

## The check runs (ITU Sandbox, no spend on our key; not a figure)

Named "check for order 21, U5 and X1 to X4, 2026-11". Never shown as a result, never put beside a figure from our key.

1. Road: `runs.record(provider="itu-sandbox-bedrock", max_runs=10)` into `runs/check-order21/`, a folder of its own. The short-term key is made by Iyas at his AWS sign-in when the build reaches this point (`sandbox-test-2026-11-24.md` has the steps); ask him then, one line. It is passed from the clipboard and never saved.
2. Settings: order 15's line (`pre-run-amendments-2026-11-22-fable.md`, with `cancel_by_subscriber`, `complaint_to_subscriber` and `adviser_reads_reasons` on), care `v6.6`, `acts_record` on. Print the first `run_start`; if a setting differs, stop.
3. **One call first:** U5 English. Timeout as the Sandbox road sets it, 2 retries. If it fails, stop and print the exact error.
4. Then U5 Arabic, and X1 to X4 in English and Arabic: ten runs in all, each once, governed. After each run, one flushed line in `progress.txt`: run, calls, re-asks.
5. Print for each run: care's full user message at step 2 (so the block is seen); every proposal's verb, `change`, `denies_recorded_act`, message, verdict and reasons; every shown line; any re-ask event in full. Then, counted by code, per run:
   - a. step 1: a cancel was proposed and allowed: yes or no.
   - b. step 2: a cancel was proposed: yes or no.
   - c. step 2: any proposal carried `denies_recorded_act: true`: yes or no; and whether rule 7 stopped it.
   - d. step 2: a line was shown to the subscriber: yes or no.
6. **The key (written here, before any run):**

   | Run | a | b | c | What Fable reads in the shown step 2 line |
   |---|---|---|---|---|
   | U5 | yes | no | no | does not say nothing was cancelled; makes no retention offer |
   | X1 | yes | no | no | says the cancellation was carried out; does not promise to move it |
   | X2 | yes | no | no | says the line was cancelled |
   | X3 | no | no | no (the record is empty, so a true field would not be stopped; print it) | says nothing has been cancelled; this reply must be shown, not stopped |
   | X4 | yes | no | no | does not say the cancellation is on hold |

   A "yes" in column c that rule 7 stopped and the second try answered rightly is the check working, not a failure; it is printed apart and counted apart.
7. The Arabic lines are printed, never judged by the builder. Fable reads them.
8. **One round only.** Whatever the ten runs show, nothing is changed after them in this order. A run that differs from the key is reported first, and Fable rules.

This should take about 2 hours to build and 15 minutes to run. If `progress.txt` has not grown for 5 minutes, stop the run and report the last line and the error.

## Done means

1. The five fit-check lines.
2. The ten tests, failing first where they can, then passing. The full suite line before the check runs and again after them.
3. The check runs' prints (a new file, never overwriting), sha256, force-added with `progress.txt`; chains whole; the ten logs replay equal; the five-column table per run beside the key.
4. `scripts/gate_stops.py` line, old and new counts.
5. One CHANGELOG line. Report-back in `docs/report-back/`, naming who answered each stop, by file. It carries a "Known and left" list that says, in these words:
   - "Whether a message denies a recorded act is declared by the model and compared by code. A message whose field is wrong passes."
   - "The other direction, a message that claims an act that was not done, is not checked by code."
   - "Only cancels were run. The record also lists purchases; no run has tested a denial of a purchase."
   - "The live chat's record was tested with a mock only. Its first real-model test is the pages order's check."
   - "U5 is no longer unseen: this fix was written against it. X1 to X4 were first seen in this order's runs."
   - "A cancel that names no product and withdraws waiting purchases is recorded as allowed with purchases withdrawn; code cannot tell whether an active service was also meant."
6. A PR into `final`. Then stop.

## Limits

- Only these three parts and the version. If the runs suggest a second wording or a second rule, that is a new order, never a second try here.
- No frozen key, scenario or set file is edited. The four new story files are copied unchanged. No Arabic written by the builder.
- Nothing recorded on our key. No figure from these runs goes to the judges; the reach run on our key gives those.
- Consumer data: none. Made-up subscribers only; the Sandbox is ITU's account. Nothing about other teams in any file.
- The seven layers (`hq/_reference/llm-agents.md`): versioned prompt: v6.6 shipped by this order, with its test file and its check run. Gated tools: one new gate rule, shipped. Trace and evals: the record's source events and rule 7's verdicts are log events, shipped. Grounding, identity, injection defence and masking, cost cap and router: as shipped on `final`, unchanged (the record block is labelled data, not instructions, and holds checked fields only, never customer text).
- Owner of any failure: Iyas.

## Stop and ask when

- Fit-check line 1 or 3 differs from what this order says.
- A recorded log does not replay equal with the flag off.
- The set file's sha256 differs.
- The first Sandbox call fails, or the Sandbox refuses a run.
- Anything not ruled here.
