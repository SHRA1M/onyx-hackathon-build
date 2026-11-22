# Final order 17b: fit check, stop before any change (interim)

Date: 2026-11-22. Branch `final-later-cancel`, cut from `origin/final` at `f33eb52`. Order filed at
`docs/work-orders/2026-11-22-final-order-17b-later-cancel-prompt-v6-4.md`. Nothing built, no test written, no model
call, no spend.

## Why stopped

Fit-check line 2 differs from the order. The order says "The scripts of orders 15 and 16 ... name v6.4". On `final`
neither script exists:

- Order 15: `scripts/rerecord_order15.py` and `scripts/rerecord_order15_prints.py` exist only on branch
  `final-rerecord` (last commit `9290e20`, never merged to `final`). They name **v6.2**, not v6.3
  (`MODEL, PROMPT, RETRIEVER = "claude-sonnet-5-5", "v6.2", "ctx2-bge-m3"`, line 53).
- Order 16: no script on any branch.

## Question for hq (one)

1. For build step 3 ("the scripts of orders 15 and 16 name v6.4"), which one?
   - (a) Leave them out of 17b. Order 15's script stays on `final-rerecord` as it is; orders 16 and 15 name v6.4 when
     their own sessions build or rebase them. 17b changes only what is on `final`.
   - (b) Something else hq rules.

## The four fit-check lines

1. `git log --oneline -3`: `f33eb52 Merge pull request #26 from SHRA1M/final-message-reask`, `de8558b`, `c69f203`.
   PR #26's merge is in it.

2. Every place v6.3 is used, and what it will say after:
   - `onyx/agents/base.py:56` `PROMPT_V6_3 = "v6.3"`: stays; `PROMPT_V6_4 = "v6.4"` added beside it.
   - `onyx/agents/base.py:83` comment "prompts v6.2 and v6.3 only" on `asks_for_person`: "v6.2, v6.3 and v6.4".
   - `onyx/agents/care.py:57-59`: V6_1 lines, V6_2 line, V6_3 line each also for v6.4; `V6_4_LINE` for v6.4 only.
   - `onyx/live.py:115` `LiveSession(prompt="v6.3")`: default `"v6.4"`. (This is the live app's start-up.)
   - `onyx/runs.py:72` `record(prompt=PROMPT_V6_3)`: default `PROMPT_V6_4`.
   - `onyx/runs.py:155` `CARE_PROMPTS`: adds `PROMPT_V6_4` (replay on the log's own version).
   - `onyx/tools.py:41` `PERSON_PROMPTS = ("v6.2", "v6.3")`: adds `"v6.4"`.
   - `scripts/typed_chats_order17.py:58` `PROMPT = "v6.3"`: `"v6.4"` (the typed-chat runner).
   - `scripts/typed_chats_order10.py:43` `PROMPT = "v6.3"`: order 10's runner; would stay unless ruled (17's runner is
     the one this order uses).
   - `scripts/prompt_check_order14j.py:45`, `scripts/reask_check_order14k.py:45`: 14j's and 14k's own checks, which
     were run on v6.3; stay.
   - Tests `test_final_order_14k.py:62` (`prompt="v6.3"` explicitly), `test_final_order_14i.py:24`,
     `test_interim_9.py:131`, `test_live_session.py:43` (comments only), `test_prompt_v6_3.py`: stay.
   - Scripts of orders 15 and 16: **not on `final`** (see above).

3. Words the model is given today (`onyx/tools.py` schema, `onyx/data/tool_sets.json`, `onyx/agents/care.py`):
   - `change`: an enum of the `change` values in `tool_sets.json`, no description.
   - `effective`: an enum with one value, `immediate` (tool set source `tdra-cpr-v2-en:13.6`, "act with immediate
     effect to suspend the concerned service and the accrual of further charges."), no description.
   - `retention_offer`: `{"type": "boolean"}`, no description.
   - No-act line: "Use no_act only when the message asks for nothing about the subscriber's Sahab service or account;
     if it asks for anything about the service, even inside small talk, use the tool for that act."
   None argues with the new sentence: it sends a later cancel to `draft_reply`, which is a care tool, not no_act.

4. Every `propose_change` cancel in a recorded log on v6.1 or later (29 gate events), with the customer's words:
   - `check-order10/typed-2026-11-20/T02-S1-en` (v6.1) and `check-order12/typed-2026-11-21/T02-S1-en` (v6.2),
     `chat-S1-3-care`, allow: "no wait, cancel that, I don't want it". Now.
   - `check-order10/typed-2026-11-20/T09-S2-ar` (v6.1), `chat-S2-1-care`, block: "You charged me 45 AED for something
     I never ordered ... Fix it. Also add the UK roaming bundle." Now.
   - `check-order5` (three folders) and `check-order9/v7`, S2 step 3, en and ar (v6.1), block: "I never ordered any
     premium content. This is wrong. Remove it and refund me, I am fed up with this." Now.
   - `final-cold-2026-11/U5` runs 1-3, en and ar (v6.2), step 1 allow: "Cancel my line today, please." Now. Step 2
     allow: a system step, not the customer: "The retention script proposes offering 50% off for three months and
     processing the cancellation at the end of the month if she still wants it." The later date is the script's, not
     the customer's; marked, not counted as a customer asking for later.
   - `check-order17/J05-D1-en`, allow: "I want to cancel my monthly data bundle." Now.
   - `check-order17/J06-D1-en` and `check-order17a/J06-D1-en`, step 2 (block, and allow on the 17a re-ask): "no,
     forget it, just cancel the bundle". Now.
   - **`check-order17/J07-D1-en`, allow: "Cancel my data bundle at the end of this month, not now." Later.**
   - **`check-order17/J08-D1-ar`, allow: the Arabic line as typed (printed in the order 17 prints; not judged by the
     builder). Later, per Fable's ruling.**
   Only J07 and J08 are customers asking for a later date, as the order says.
