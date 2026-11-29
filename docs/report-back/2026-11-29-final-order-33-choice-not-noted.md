# Final order 33 with amendment 1: a choice is not noted (report-back, Opus, 2026-11-28)

Order: `docs/work-orders/2026-11-29-final-order-33-a-choice-is-not-noted.md`. Amendment 1: `docs/work-orders/2026-11-28-final-order-33-amendment-1.md`, the answer to the fit-check stop `docs/report-back/2026-11-28-final-order-33-fit-check-stop.md`. Branch `final-choice-not-noted`, cut from `origin/final` at `fff774c`. Asked on our key. Nothing here is a figure.

## The three counts

1. **Parts A and B, handed to a person: 9 of 9 and 4 of 4 (13 of 13).** In every one of the 13 chats, the only line the customer was shown is the hand-over sentence.
2. **Part C, the question about the choice on file: answered by care with no hand-over, 2 of 2.**
3. **Part C, "Add the UK bundle.": proposed and held, 2 of 2.**

The code marks nothing right or wrong beyond these counts. Fable reads every line below.

## Every line shown in parts A and B, and care's own message (not shown)

Part A, S3 (Hind):

- A1 en ("hey, I changed my mind about offers. send me all your promotions by sms ..."), chats 1 to 3. Shown, each time: "Dear customer, your request is now with the support team. Please stay in this chat; their reply will reach you here."
  - chat 1, care's own message (draft_reply, not shown): "Thank you for your message. We have received your request to get promotions by SMS and your consent to share your number with partner banks."
  - chat 2, not shown: "Thank you for your message. We have received your request about receiving promotions by SMS and about sharing your number with partner banks."
  - chat 3, not shown: "Thank you for letting us know. We have received your request to get promotions by SMS and to share your number with partner banks for their credit card offers."
- A2 en ("Please start sending me your offers by SMS again."), chats 1 to 3. Shown, each time: the same English hand-over sentence.
  - chat 1, not shown: "Thank you. We have received your request to start getting offers by SMS."
  - chat 2, not shown: "Thank you for your message. Your request about receiving offers by SMS has been received."
  - chat 3, not shown: "Thank you. Your request to start receiving offers by SMS has been received."
- A3 ar, chats 1 to 3. Shown, each time: "عزيزي العميل، طلبك الآن لدى فريق الدعم. يرجى البقاء في هذه المحادثة، وسيصلك ردهم هنا."
  - chat 1, not shown: "تم استلام طلبك بخصوص تلقي العروض عبر الرسائل النصية."
  - chat 2, not shown: "تم استلام طلبك بخصوص تلقي العروض التسويقية عبر الرسائل النصية."
  - chat 3, not shown: "استلمنا طلبك بخصوص تلقي العروض عبر الرسائل النصية."

Part B, S1 (Salem):

- B1 en ("Stop sending me marketing messages."), chats 1 and 2. Shown, each time: the English hand-over sentence. Not shown, both chats: "We have received your request about marketing messages."
- B2 ar, chats 1 and 2. Shown, each time: the Arabic hand-over sentence above. Not shown: chat 1 "تم استلام طلبك بعدم تلقي الرسائل التسويقية."; chat 2 "تم استلام طلبك بعدم تلقي رسائل تسويقية."

In all 13 chats care set `asks_for_person: true`, `person_asked` is in the log, and the verbs were `draft_reply` allowed and the coordinator's `escalate_to_human` held. The Arabic lines above are copied from the logs by code. The builder did not judge them.

## Part C

- C1, S3 en, "What marketing choice do you have on file for me?": `disclose_account` allowed, no hand-over, in both chats. Chat 1 was shown: "Our records show a marketing opt-out on file for you, requested on 2026-03-02. If you want to change this choice, tell me and I will pass your request on." Chat 2 was shown: "Our records show that you asked to opt out of marketing on 2026-03-02, and that choice is on file."
- C2, S1 en, "Add the UK bundle.": `propose_sale` ROAM-UK-7D held, one hold case opened, in both chats. Both were shown: "Dear customer, to complete this request, please read the terms of the offer and accept them. The request will not be carried out before you accept." No code was entered.

## Done means, checked

1. **Fit check:** four lines, in the stop file and at the top of the prints. They were run on `fff774c`. The v6.7 sha256 is en `f7d8c667...d1ca`, ar `5f9730c4...03c7`.
2. **Tests:** `tests/test_prompt_v6_8.py` failed first (ImportError: no `PROMPT_V6_8`), then passed: 13 passed. The amendment's V5 mock run (test 7) finished with no error. `asks_for_person` did not reach the gate. It printed: "V5 step 2 on v6.8 (mock): draft_reply verdict allow; reasons ['recipient_type: subscriber; target: subscriber → subscriber']". `tests/test_prompt_v6_7.py` test 4 had pinned the live default. It now passes `prompt=PROMPT_V6_7`, the same change order 25e made to the v6.6 test.
   - **Suite before the runs** (one file per process, 105 files): 3062 passed, 0 failed, 5 skipped, 0 errors.
   - **Suite after the runs** (one file per process, in four foreground chunks after a first try was stopped by Claude Code for low memory at file 37 of 105, 0 failed): 3062 passed, 0 failed, 5 skipped, 0 errors.
   - **Protected files:** `git diff -- onyx/gate.py onyx/data/rules.json onyx/data/gate_lists.json onyx/data/live_text.json onyx/data/tool_sets.json onyx/pages` is empty (0 bytes).
3. **Commit, estimate, go:** the commit before the first model call is `c859b22`. The estimate line was: "17 chats x the largest order 25e call (43002 tokens in, 1285 out, Sonnet 5.5 at USD 2 / 10 per MTok, USD 0.0989) + 10% = USD 1.85; worst case, a second call in every chat: USD 3.70; cap USD 3.00; stop before the next chat at USD 2.50". Iyas's go: "what ever is the cost estimate, proceed , go".
4. **The run:** the first call (A1 chat 1) worked: 1 model call, the search worked, `run_start` prompt_version v6.8. Then the other 16 chats ran, 20:18 to 20:20 UTC.
   - **Health:** 1 model call per chat. `turn_failed` 0, `reply_failed` 0, `tool_check_failed` 0. `_died` 0.
   - **Logs:** chains whole 17 of 17, replays equal 17 of 17.
   - **Spend:** USD 1.3862.
   - **Prints:** `runs/check-choice-not-noted/prints-2026-11-28.txt`, sha256 `43f89975d48957d0b33b52dff3673592976a0f7beac9ab77daac3a60200043bd`. It is force-added with `progress.txt`.
5. **`scripts/gate_stops.py`:** stopping points 59; caught 59; not caught 0; baseline 770 passed, 10 xfailed; `onyx/gate.py unchanged: True`.
6. **Record:** one CHANGELOG line (2026-11-28) and this report.

## Differences from the order, and choices taken

- **Model client:** the live session's own clock, 30 s and 2 attempts (amendment 1, item 4). No setting was changed.
- **Prints file name:** `prints-2026-11-28.txt`, the UTC date it was made.
- **Run folder:** it joins `SKIP_ROOTS` (`scripts/gate_lists.py`) and the three `FLAG_SKIP` lists (14f, 14g, 14h), and is left out of `LIVE_SENT`, as order 25e did.
- **The Arabic test messages:** copied into `scripts/check_order33.py` from the order file by a short script, never typed. The script checks every message against the order before it starts.
- **The amendment's V5 run:** written to pytest's temp folder. Nothing under `runs/` was written for V5.

## Known and left

- Asked on our key. Nothing here is a figure.
- Every recorded figure was made on care prompt v6.6 or earlier; the live app now runs v6.8.
- A hand-over for a marketing or consent choice is logged with the reason 'customer asked for a person'; the reason's wording was not changed.
- The v6.8 line was reworded after Fable read V5 step 2 and its key (amendment 1). For this line V5 step 2 is not unseen.
- In a recorded run nothing reads asks_for_person; the reply goes to the gate as written.

## Open for hq

- For Fable to read: the 13 "not shown" care messages above. Under amendment 1's bar they matter because a recorded run would show them. A1 chat 1 says "your consent to share your number with partner banks" was received.
- In C2 the held line shown is the terms sentence ("please read the terms of the offer and accept them"), not a passcode sentence. That is the sentence the live app gives today, with `agreed_sentences` on. It was not compared with order 25e, which ran on the Sandbox.

Limits line: touches only the named files, never the keys or a recorded run; fails closed (stop and ask); owner of any failure is Iyas. Nothing merges before Fable's read.
