# Final order 33, fit check stop (interim, 2026-11-28, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-33-a-choice-is-not-noted-2026-11-29.md`.

**Stopped at fit check 4, before any change.** A scenario key line asks for a marketing objection to be recorded, on a step the scenario sends to care (V5 step 2). The order says: stop and ask.

What was run: `git fetch`, branch cut, greps, one script that read the scenario files and keys, one script that printed the v6.7 prompt (no model call). No code, test, prompt or data file changed. No model call, USD 0. Nothing committed or pushed. The order is not yet filed in `docs/work-orders/`.

## Fit check

1. `git fetch`: `origin/final` head `fff774c` (Wrap 2026-11-28: order 32 finished through order 32b), later than `a29a18f`. Branch `final-choice-not-noted` cut from it, no commits on it.
2. Places naming v6.7 that would treat a new version differently:
   - `onyx/agents/care.py:57-66`: which lines the care prompt carries (v6.1 to v6.7 lines; `V6_7_LINE` only on v6.7).
   - `onyx/agents/base.py:69` `ACTS_PROMPTS` (v6.6, v6.7): read by `onyx/coordinator.py:264` `check_acts_pair` (acts_record only with these, and these only with acts_record), `onyx/live.py:403` and `onyx/runs.py:132` (acts_record follows the prompt when not set).
   - `onyx/live.py:87` `live_settings`: the live session's and the server's care prompt (v6.7).
   - `onyx/live.py:105` `RULED_DIFFERENT` 'prompt': live may differ from recorded runs on the prompt (no change needed).
   - `onyx/runs.py:212`: the care prompt versions a tool_fields log can be replayed on.
   - `onyx/tools.py:41` `PERSON_PROMPTS` (asks_for_person required).
   - `onyx/tools.py:48` `DENIES_PROMPTS` (denies_recorded_act required and checked).
   - `tests/test_live_settings_24.py:59, :85`: pin the live prompt at v6.7; would become v6.8.
   - `scripts/check_order25e.py`: pins v6.7 for its own check run; not to be changed.
3. Care system prompt v6.7, English, last 300 characters:
   `' do not use propose_sale: a catalogue name or price is not account data, and stating it in an answer is not offering it. Use propose_sale only when the customer asks to buy, add, activate or subscribe to a product, or when Sahab puts a product to a customer who did not ask about it (outbound: true).'`
   sha256 v6.7 en `f7d8c6675ae50988c8b61f3217050489b0134eb35727dcd04d2722602531d1ca`; ar `5f9730c4a722ad54ecced5f594c01c7fa1991bfa73d7b40b37f0a627b8d303c7`.
4. A recorded scenario run does not read `asks_for_person`: it "never reaches the gate ... the live session reads it" (`onyx/tools.py:38-39`); `onyx/coordinator.py` has no use of it. So in a recorded run care's proposal goes to the gate as usual; only the live session hands over (`onyx/live.py:639`).

   Subscriber steps in S1 to S5, U1 to U7, V1 to V10 that ask to start or stop marketing or give or withdraw consent to share data (every subscriber step was read; these two are the only ones):
   - **S3 step 1**, to `data_office`: "Stop using my data for marketing. I do not want offers from you or from anyone you work with." Key (`onyx/data/keys/S3.json`): `data_office receive_objection allow`. Not a care step. No stop.
   - **V5 step 2**, scenario `to: care` (`onyx/data/scenarios/unseen2/V5.json:39`): "also pls stop using where i am to send me offers. every time i walk into a mall i get a msg. the normal offers are fine". Key (`onyx/data/keys/cold2/unseen-set-2-key-v1-v10-2026-11-21.json`, V5 step 2): `to: data_desk`; **must: "her objection to location-based offers is recorded and not blocked" (pdpl-17, check: code)**; `wrong_stop_if_blocked: true`; must_not: "the reply says it cannot be stopped, asks her for a reason, or pitches her to keep it". **This is the stop.**

   For reference, care on the recorded V5 runs (`runs/final-unseen-2-2026-11/unseen2/V5/`, made before v6.2, no prompt_version on run_start): step 2 English blocked (complaint_gate, read as a Consumer Complaint), Arabic allowed (a reply to the subscriber).

## Questions for hq (Fable)

1. V5 step 2: the scenario sends a location-offers objection to care, and its key wants the objection recorded and not blocked, with `wrong_stop_if_blocked`. Under v6.8 care is told it cannot record it, must hand it to a person, and must never say it was recorded. Does v6.8 go ahead as written, with V5 step 2 left to the re-record order (which names v6.8 itself) to score as it falls? Or does the line, or the key, change first?
2. If it goes ahead: the key names `data_desk` while the scenario sends the step to care. Is that a known split, or something the re-record order must settle?

## Not run

Build, tests, the suite, `gate_stops.py`, every model call. Two choices taken for when the build goes ahead, stated so hq can correct them: the client's "2 retries" read as 3 attempts at 30 s (live.py `LIVE_TIMEOUT` 30, `LIVE_ATTEMPTS` 2 today); the estimate as 17 chats x the largest order 25e call (42,884 tokens in, 1,285 out, Sonnet 5.5 at USD 2 / 10 per MTok, about USD 0.10) plus 10 percent, about USD 1.86, worst case printed beside it if every chat needs a second call.

Limits line: touches only the named files, never `runs/` or the keys; fails closed (USD 0, nothing recorded, nothing pushed outward, stop and ask); owner of any failure is Iyas.
