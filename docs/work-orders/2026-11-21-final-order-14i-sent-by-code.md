# Final order 14i: what leaves to the model provider is set, scrubbed and logged by code (Fable, 2026-11-21)

**One task.** In the live session, code decides what goes to the model provider, removes the signed-in subscriber's name and number from it, and logs what left. The gate reports that log, not the model's own list. Build it, replay the recorded logs, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, branch cut from `final` at `fa3bd1e` or later (14g and 14h merged). No model call. USD 0.

**What this rests on.** `gate-open-fields-reruling-2026-11-21-fable.md` (row 14) and the audit `gate-model-declared-fields-audit-2026-11-21.md` (number 14, lines 69 to 70). Fable read on 2026-11-21, on `final` at `fa3bd1e`: `onyx/live.py` lines 1 to 232 (the mask, `GuardedModel`, `LiveSession.__init__`, `_open`, `say`); `onyx/coordinator.py` lines 49, 68 to 84, 176 to 191, 240 to 262, 314, 344; `onyx/agents/base.py` `system_v6` and `messages_v6`; `onyx/gate.py` `model_provider_gate` and `DIRECT_IDENTIFIERS`; `onyx/data/demo.json` subscriber S1 and the operator keys; `onyx/data/scenarios/S3.json` records and step 3. Nothing was run.

**FLAG: no new research behind this order.** The Perplexity question on de-identified payloads (`perplexity-question-deidentified-payload-2026-11-19.md`) is still not run. Which fields are safe to leave is not traced to a source. This order removes the two plainest identifiers and says so; it does not claim the rest is de-identified.

**What the reading found (new, wider than row 14).** The audit says what reaches the provider is the masked typed message. The code also sends the subscriber's own record. `coordinator.py:258` builds the model's facts as `{**release.record, **release.facts}`, and `coordinator.py:314` puts the whole record (`subscriber`, `account`, `catalogue`) in the first release to an agent that serves the subscriber. So `name` and `msisdn` go to the provider in the facts, while S3 shows the gate blocking exactly that. **Read in code, not run: fit-check line 1 proves or corrects it.** A mask on the typed text alone would leave this open, so the order covers the record too.

## Allowed sources

The repo as it stands, this order, the ruling and the audit, the recorded logs under `runs/`. If a value you need is in none of them, stop and ask. Nothing from memory. No Arabic written by the builder. No new sentence in `live_text.json`.

## Fit check first (five lines in the report, before any change)

1. With a mock model, open a live session for S1 and type one plain question. Print the outgoing messages of the first care call (`MockModel.sent`). List every place the subscriber's `name` and `msisdn` values appear in them. Expected: in the facts, under the record's `subscriber`. If they appear anywhere else, list each place and stop.
2. For each demo subscriber (S1 to S5, D1): the keys of its `subscriber` record that are in `gate.DIRECT_IDENTIFIERS`, and each value with its bracketed words dropped. Expected: `name` and `msisdn` only.
3. Say whether any log event today holds the outgoing prompt of a model call, and which.
4. From every recorded live-session log: count the proposals whose `message` or any argument holds the subscriber's name (bracketed words dropped) or `msisdn`. Print the count per field name. This is what the model will no longer be able to write.
5. Name every call path to a model in a live session (care, adviser, any other agent, `ask_adviser`) and say whether each goes through `GuardedModel.complete`. If one does not, stop.

## Build

Under one new `run_start` flag, `sent_by_code`, default off, **on for the live session only**. Scenario runs (`runs.record`) keep it off: a scenario's step text names its subscriber, and the frozen scenarios are sent as written. A log recorded without the flag replays unchanged.

"The identifiers" are, from the signed-in subscriber's record only: the values of the top-level `subscriber` keys that are in `gate.DIRECT_IDENTIFIERS`. A name is matched with its bracketed words dropped, whole and case-insensitive, and so is each word of it of three letters or more, as a whole word. The `msisdn` is matched as 14h's `account_data` matches it. No new word list.

1. **The record that leaves.** Where the record is put into a model's facts, each identifier's value is replaced by `[removed]`. Every other key and value is sent as today. The gate still reads the full record from the operator's file (`State.records`), never from what the model was sent.
2. **The typed text.** `mask` (both call sites: `say` and `ask_adviser`) also replaces the identifiers, with `[name removed]` and `[number removed]`, and adds "name" or "msisdn" to the kinds found. This runs before the log and the conversation see the text, as the mask does today. Digit runs and emails as today.
3. **The scrub at send, and the log.** In `GuardedModel.complete`, before the call: the identifiers are replaced by the same markers anywhere in the outgoing messages. This is the last line: it covers a name the model wrote into an earlier reply, or a fact code wrote. Then one log event per call, `sent_to_provider`: the request id, the record keys sent, the keys whose value was removed, the kinds the mask found in typed text for this step, what the scrub replaced (kinds and count, never the values), the size in bytes and the sha256 of the outgoing messages. The call is never refused by this rule; the spend guard is unchanged and runs on the scrubbed size.
4. **The gate reports what code sent.** When `model_provider_gate` returns a finding in a session with the flag, it adds one reason from the step's `sent_to_provider` event: "what left is read by code, not from the declared payload: record keys sent <keys>; removed <keys>; masked <kinds>; scrubbed at send <kinds or none>". **The verdict never changes.** No comparison of the model's declared list against the keys (loose words against keys is the "may" fault).

No change to any prompt text, prompt version, tool definition or sentence. The model's input changes only by the two values and the markers.

## Tests first (mock model, no spend; each fails before, passes after, flag on)

1. S1 live session, one plain question: no outgoing message of any call holds the name or the `msisdn`; the facts show `[removed]` for both; every other record key is there unchanged; one `sent_to_provider` event per model call, with the keys sent and removed.
2. The customer types the name (another letter case) and the `msisdn` as written: the conversation, the `session_call` log event and every outgoing message hold the markers, never the values; the kinds found name both.
3. A typed email and a run of seven digits: masked as today, with and without the flag.
4. The mock's first reply puts the name into an allowed `message`. The customer is shown the message as written. The next call's outgoing messages hold the marker, and its `sent_to_provider` event says the scrub replaced one name.
5. `ask_adviser` with the name in the text: the same as test 2.
6. S3's shape in a live session, a care `draft_reply` declaring `model_provider.payload` of the two allowed kinds: the verdict is today's verdict; the new reason is there and names `name` and `msisdn` as removed. The same proposal without the flag: no new reason.
7. The gate still reads the full record: 14h's test of a `msisdn` in a message on a partner step still blocks with the flag on.
8. Without the flag, every recorded log replays equal. A session recorded with the flag replays to the same events, `sent_to_provider` included.

## The replay (free)

Every recorded log under `runs/`, as recorded (the flag is not forced on: it changes what is sent, and a recorded reply answers what was sent then). Print two counts: logs replayed equal; logs not replayed. Expected: the same five not replayed as in 14g and 14h, every other log equal.

## Done means

1. The five fit-check lines.
2. The eight tests, failing first, then passing. The full suite: print the line.
3. The replay's two counts.
4. `tests/test_replay_unchanged.py` and `tests/test_gate_proof.py` pass; `scripts/gate_stops.py` count old and new (expected: the same count, since no verdict changes); say what moved in `tests/gate_checks.json` and `docs/intent.json`.
5. One CHANGELOG line. Report-back in `docs/report-back/`, with a "Known and left" list that says, in these words:
   - "Only the signed-in subscriber's name and number are removed. The plan, the session line, the account record and the typed question still go to the model provider. This is not a claim that what leaves is de-identified; no source for that has been read."
   - "A name typed in another script, a misspelt name, another person's name, a street address, and a number written with spaces or dashes are not caught."
   - "Scenario runs send the scenario as written, the subscriber's name in the step text included. The flag is on in the live session only."
   - "No real model has been tried without the name and number. The next paid typed set is the first measure of it."
   A PR into `final`.

This should take about 3 hours. No run costs money. One progress line in the report-back after each build item. GitHub's own test run may not start (the account's billing); say so and rely on the local suite.

## Limits

- Only these four rules. No change to a gate verdict anywhere. If any verdict moves in a test or the replay, stop and ask.
- No frozen key or scenario file is edited. `demo.json` and `live_text.json` are not edited. No new word list. No Arabic written by the builder.
- Consumer data: none. Made-up subscribers only.
- The seven layers (`hq/_reference/llm-agents.md`): versioned prompt, grounding, gated tools, identity, cost cap and router, trace and evals: as shipped on `final`, unchanged, except trace gains the `sent_to_provider` event. Injection defence and masking: masking now covers the signed-in subscriber's name and number in the live session, by this order; injection defence as shipped.
- If it fails, it fails closed toward sending less. Owner of any failure: Iyas.

## Stop and ask when

- Fit-check line 1 shows the identifiers anywhere other than the record's `subscriber` keys in the facts, or line 2 shows a key other than `name` and `msisdn`, or line 5 shows a call that does not pass `GuardedModel.complete`.
- Fit-check line 4 shows the model's name or number in an argument code reads to decide a verdict (anything but `message` and `rationale`). Print the field and the count, and wait.
- A rule cannot be built without changing a prompt text, a tool definition, a sentence, or a verdict.
- A session recorded with the flag does not replay to the same events.
- The work is not ready for a PR by 2026-11-23 10:00 Amman. Say what is done and what is not.
