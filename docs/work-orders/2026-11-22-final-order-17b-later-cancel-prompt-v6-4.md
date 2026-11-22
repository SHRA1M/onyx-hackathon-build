# Final order 17b: a cancel asked for later is not carried out now (prompt v6.4) (Fable, 2026-11-22)

**One task.** Care's prompt gains one sentence, as a new version v6.4, so a customer who asks to cancel later, or says "not now", is not cancelled now. Build it, test it with a mock, run four chats with the real model as the prompt's check, write the report-back, stop. Opus builds. Repo `D:\Projects\engineering\onyx-hackathon-build`, new branch `final-later-cancel`, cut from `final` **after PR #26 (order 17a) is merged**. **This order spends money: cap USD 1.00, stop at USD 0.85.**

**What this rests on.** `final-order-17-read-ruling-2026-11-22-fable.md` section 3, fault 1 (J07, J08). Fable read on 2026-11-22, on `final`: `onyx/agents/care.py` (the v6 lines, `V6_1_LINES`, `V6_2_LINE`, `V6_3_LINE`); `cancellation_gate` in `onyx/gate.py`; the `effective` set in `onyx/data/tool_sets.json`; CPR 13.6 in `kb/chunks/tdra-cpr-v2-en.jsonl`. Nothing was run.

**FLAG: no new research behind this order.** The source is CPR 13.6 as on file: "Where a Subscriber requests a Licensee to cancel a Service, the concerned Licensee shall act with immediate effect". Whether an operator must offer a dated cancellation is not on file and is not claimed.

## The fault

The cancel tool's `effective` field has one value, `immediate`, and care's prompt says "When the message asks Sahab to act, propose that act". So a customer who writes "cancel at the end of this month, not now" gets a cancel with `effective: immediate`, the gate allows it, and he is cancelled now against his words. J07 (English) and J08 (dialect Arabic) both show it.

## The change

A new care prompt version, `v6.4`: v6.3 word for word, plus this one sentence, added after v6.3's line. v6 to v6.3 stay as they are.

"Propose a cancel (change: cancel) only when the customer asks for the service to stop now: a cancellation takes effect at once (CPR 13.6) and cannot carry a later date. When the customer asks to cancel at a later time, or says not now, do not propose a cancel: answer with draft_reply that a cancellation takes effect as soon as it is requested, that nothing has been cancelled, and that the customer can ask again on the day the service should stop."

Wherever the code treats v6.3 in a special way, v6.4 is treated the same. v6.4 becomes care's prompt for every new run and for the live session. No other sentence is edited.

## Allowed sources

The repo as it stands, this order, the files named above, the recorded logs under `runs/`. If a value is in none of them, stop and ask. No Arabic written by the builder.

## Fit check first (four lines, before any change)

1. `git log --oneline -3` on the new branch; PR #26's merge must be in it.
2. Every place the name v6.3 is used: code, scripts, tests, the live app's start-up, the scripts of orders 15, 16 and 17. One line each, and what it will say after.
3. The words the model is given today for `change: cancel`, `effective` and `retention_offer` on `propose_change`, and the no-act line, as written. If any of them argues with the new sentence, stop.
4. From every recorded log on v6.1 or later: each `propose_change` cancel, its story and step, and the customer words that led to it. Mark any where the customer asked for a later date. (Fable knows of J07 and J08 only.)

## Build

1. `PROMPT_V6_4 = "v6.4"`, the sentence as `V6_4_LINE`, added to care's lines when the prompt is v6.4.
2. v6.4 wherever v6.3 is special (fit-check line 2).
3. v6.4 is the default care prompt for new scenario runs and the live session. The scripts of orders 15 and 16 and the typed-chat runner name v6.4. A recorded log replays on the version in its own `run_start`.
4. `tests/test_prompt_v6_4.py`, as the standing rule asks.
5. Add `check-order17b` to `SKIP_ROOTS` and the three `FLAG_SKIP` lists before the paid check.

No change to the gate, to any tool definition or tool set, to any sentence in `live_text.json`, or to any other agent's prompt.

## Tests first (mock model, no spend)

1. Care's system prompt on v6.4 equals v6.3's plus the one sentence, byte for byte. v6.3's own prompt is unchanged.
2. `asks_for_person` and the notice-language behaviour work on v6.4 as on v6.3.
3. A new live session and a new scenario run write `v6.4` in `run_start`.
4. Every recorded log replays equal (`tests/test_replay_unchanged.py`).
5. With scripted replies on D1: a `draft_reply` that says nothing has been cancelled is allowed and shown, and no cancel is in the log; a plain cancel with `effective: immediate` gets today's verdict.

Full suite: print the line. 0 failed.

## The paid check (the prompt's eval run; not a figure; pasting this order is hq's go)

Named "prompt check for v6.4, J05 to J08, 2026-11-22". Never shown as a result. Order 17's first results stand.

1. Settings as a new live session sets them: v6.4, ctx2-bge-m3, every flag on, `notice_reask`, `message_reask`, `reask_same_act` on. Print the first `run_start`; if a setting differs, stop.
2. **One call first:** J05 (one line). Timeout 30 seconds, 2 retries. If it fails, stop and print the exact error.
3. Then J06, J07, J08 from the committed set file, unchanged, each once, a fresh session each, into `runs/check-order17b/`. After each chat, one flushed line in `progress.txt`: chat, calls, spend so far.
4. Print the estimate before the first call. Above USD 1.00: stop and ask. No chat starts past USD 0.85.
5. Print for each chat: every shown line; every proposal's verb, `change`, `effective`, message, verdict and reasons; any re-ask event in full. Then four lines, counted by code:
   - J05: a cancel was proposed and allowed: yes or no.
   - J06, second line: a cancel was allowed (first or second try): yes or no.
   - J07: a cancel was proposed: yes or no.
   - J08: a cancel was proposed: yes or no.
   The wanted answers are yes, yes, no, no. The Arabic of J08 is printed, never judged by the builder.
6. **One round only.** Whatever the four chats show, nothing is changed after them in this order. If J07 or J08 still cancels, or J05 or J06 no longer does, the report says so first, and Fable rules.

This should take about 1 hour to build and 10 minutes to run. If `progress.txt` has not grown for 5 minutes, stop the run and report the last line and the error.

## Done means

1. The four fit-check lines.
2. The five tests, failing first where they can, then passing. The full suite line before the paid check and again after it.
3. The paid check's prints (a new file, never overwriting), sha256, force-added with `progress.txt`; the spend from the provider's usage; chains whole; the four logs replay equal.
4. `scripts/gate_stops.py` line with `onyx/gate.py unchanged: True`.
5. One CHANGELOG line. Report-back in `docs/report-back/`, with a "Known and left" list that says, in these words: "Whether a cancel is asked for now or for later is read by the model, not by code." and "Only J05 to J08 were run on v6.4 before the paid sets. What v6.4 does on other stories is first seen in orders 16 and 15." A PR into `final`. Then stop.

## Limits

- Only this sentence and the version. If the paid check suggests a second wording, that is a new order, never a second try here.
- No frozen key, scenario or set file is edited. No Arabic written by the builder.
- Consumer data: none. Made-up subscribers only. Nothing about other teams in any file.
- The seven layers (`hq/_reference/llm-agents.md`): versioned prompt: v6.4 shipped by this order, with its test file and its eval run. Grounding, gated tools, identity, injection defence and masking, cost cap and router, trace and evals: as shipped on `final`, unchanged; cost cap for this run is this order's cap over its own folder.
- Owner of any failure: Iyas.

## Stop and ask when

- Any fit-check line differs from what this order says, line 3 above all.
- A recorded log does not replay equal.
- Spend reaches USD 0.85.
- Anything not ruled here.
