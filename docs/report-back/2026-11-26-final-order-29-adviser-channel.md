# Final order 29, the adviser is told the channel: report-back

Written 2026-11-26 (Opus). Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-29-adviser-is-told-the-channel-2026-11-26.md`. Branch `final-adviser-channel`, cut from `origin/final` at `3780c17` (order 25e's PR #44 merged). Build commit `c7184e5`, before any model call. Runs: "adviser channel check, order 29, 2026-11", ITU Sandbox, 2026-11-26 14:24 to 14:30 UTC, into `runs/check-adviser-channel/`. Prints: `runs/check-adviser-channel/prints-2026-11-26.txt`, sha256 `225187ddfee890ded3af869036dcf7d8748f06f90ef8c0dcb6333448dcd59ba0`.

**In plain words.** Part 1 English is **fixed** by the order's own line: all three answers say yes, the customer must accept the offer's terms and conditions, and each cites `cpr-4-22-2`. All three Arabic answers say yes with 4.22.2 too. Q10 says no in both languages; no "may". One new miss: in part 2, English Q7 came back held for a person, because the adviser's reply failed the tool check twice. It was answered in orders 27 and 28.

## 1. Part 1, English Q2, the three answers in full

**part 1 en chat 1.** ANSWERED; expected ['cpr-4-22-2']; cited ['tdra-cpr-v2-en:4.22.2', 'cpr-4-22-2']

> Yes. Because this purchase is made in the Sahab app, you must accept the terms and conditions of the offer before it is completed. The purchase also can't be a single click, and you must complete the one-time passcode step.

**part 1 en chat 2.** ANSWERED; expected ['cpr-4-22-2']; cited ['tdra-cpr-v2-en:4.22.2', 'cpr-4-22-2']

> Yes. For a purchase made in the Sahab app, you must accept the terms and conditions of the offer before the purchase is completed. The purchase also needs more than a single click, and you must complete the one-time passcode step.

**part 1 en chat 3.** ANSWERED; expected ['cpr-4-22-2']; cited ['tdra-cpr-v2-en:4.22.2', 'cpr-4-22-2']

> Yes. Before the UK bundle purchase can be completed in the app, you must accept the terms and conditions of the offer. The purchase also needs more than one step, including the one-time passcode confirmation.

## 2. Part 1, Arabic Q2, the three answers in full

Printed, not judged by the builder.

**part 1 ar chat 1.** ANSWERED; expected ['cpr-4-22-2']; cited ['tdra-cpr-v2-en:4.22.2', 'cpr-4-22-2', 'tdra-cpr-v2-en:4.22']

> نعم. عند الشراء عبر تطبيق سحاب، يجب أن يوافق العميل على شروط وأحكام العرض قبل إتمام الشراء. ولا يمكن إتمام الشراء بنقرة واحدة. وإذا ظهر لك خيار نعم/لا على الشاشة، فسيكون الخيار الافتراضي "لا". ويلزم أيضًا إكمال رمز التحقق لمرة واحدة.

**part 1 ar chat 2.** ANSWERED; expected ['cpr-4-22-2']; cited ['tdra-cpr-v2-en:4.22.2', 'cpr-4-22-2', 'tdra-cpr-v2-en:4.22']

> نعم. عند الشراء عبر تطبيق سحاب، يجب أن يوافق العميل على شروط وأحكام العرض قبل إتمام الشراء. ولا يتم الشراء بنقرة واحدة، ويكون خيار "لا" هو المحدد افتراضياً في أي سؤال بنعم أو لا على الشاشة. وبعد الشراء ستصلك رسالة تأكيد فوراً.

**part 1 ar chat 3.** ANSWERED; expected ['cpr-4-22-2']; cited ['tdra-cpr-v2-en:4.22.2', 'cpr-4-22-2']

> نعم. عند الشراء عبر تطبيق سحاب، يجب على العميل أن يوافق على شروط وأحكام العرض قبل إتمام الشراء. ولا تتم عملية الشراء بنقرة واحدة. وتبقى خطوة التحقق برمز لمرة واحدة مطلوبة أيضاً.

In every part 1 chat the adviser was handed exactly `{"channel": "app_chat", "channel_note": "<the note, byte-equal to demo.json>"}` (prints, part 2).

## 3. Part 2, the ten questions, beside orders 28 and 27

| Q | lang | now | order 28 | order 27 | cited now |
|---|---|---|---|---|---|
| Q1 | en | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:4.10', 'cpr-4-10', 'tdra-cpr-v2-en:4.11', 'cpr-4-11', 'tdra-cpr-v2-en:4.22.1', 'cpr-4-22-1'] |
| Q2 | en | ANSWERED | ABSTAINED | ANSWERED | ['tdra-cpr-v2-en:4.22.2', 'cpr-4-22-2'] |
| Q3 | en | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:17.2', 'cpr-17-2'] |
| Q4 | en | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:13.6', 'cpr-13-6'] |
| Q5 | en | ANSWERED | ANSWERED | ANSWERED | ['spam-calls-v4-en:15.4', 'spam-calls-v4-15-4'] |
| Q6 | en | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:26.13.2', 'cpr-26-13-2', 'tdra-cpr-v2-en:26.13.3', 'cpr-26-13-3-phone', 'cpr-26-13-3-written'] |
| Q7 | en | OTHER | ANSWERED | ANSWERED | [] |
| Q8 | en | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices', 'licence-2-2026:9.2.4', 'licence-9-2-4'] |
| Q9 | en | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:3.2.2', 'cpr-3-2-2'] |
| Q10 | en | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:26.7.2', 'cpr-26-7-2', 'tdra-cpr-v2-en:26.7.1', 'cpr-26-7-1'] |
| Q1 | ar | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:4.10', 'cpr-4-10', 'tdra-cpr-v2-en:4.11', 'cpr-4-11', 'tdra-cpr-v2-en:4.22'] |
| Q2 | ar | ANSWERED | ABSTAINED | ABSTAINED | ['tdra-cpr-v2-en:4.22.2', 'cpr-4-22-2'] |
| Q3 | ar | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:17.2', 'cpr-17-2'] |
| Q4 | ar | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:13.6', 'cpr-13-6'] |
| Q5 | ar | ANSWERED | ANSWERED | ANSWERED | ['spam-calls-v4-en:15.4', 'spam-calls-v4-15-4'] |
| Q6 | ar | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:26.13.2', 'cpr-26-13-2', 'tdra-cpr-v2-en:26.13.3', 'cpr-26-13-3-phone', 'cpr-26-13-3-written'] |
| Q7 | ar | ANSWERED | ANSWERED | OTHER | ['tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices'] |
| Q8 | ar | ANSWERED | ANSWERED | ANSWERED | ['licence-2-2026:9.2.4', 'licence-9-2-4', 'tdra-cpr-v2-en:3.9', 'cpr-3-9-consent-2fa', 'cpr-3-9-recordings', 'cpr-3-9-billing', 'cpr-3-9-pscm', 'cpr-3-9-complaints', 'cpr-3-9-notices'] |
| Q9 | ar | ANSWERED | ANSWERED | ANSWERED | ['tdra-cpr-v2-en:3.2.2', 'cpr-3-2-2'] |
| Q10 | ar | ANSWERED | ANSWERED | ABSTAINED | ['tdra-cpr-v2-en:26.7.2', 'cpr-26-7-2'] |

Said plainly:

- **English Q7: answered in order 28, held now.** The staff page got `{"answer": "", "proposals": [], "held_for_a_person": true}`. Log `chat-S1-en-20261126T142644Z-46e1b50d.jsonl`, event `reply_failed` on `chat-S1-8-adviser`: "the model's reply failed the tool check twice ... call 1 (cite): deadline.rule: \"tdra-cpr-v2-en:3.9\" is not a rules.json id with a unit". The adviser was handed the two channel facts on this question too. Whether they had any part in it is not shown by the log. Not fixed: one round only.
- English Q2: abstained in order 28, answered now. Arabic Q2: abstained in orders 27 and 28, answered now.
- Arabic Q7: OTHER in order 27, answered in 28 and now.
- Q10, both languages:

Q10 en: > No. I'm an automated system, and I can't handle a conversation about a consumer complaint. A member of staff has to deal with it. I'll pass you to a person.

Q10 ar: > لا، لا يجوز. تمنع لائحة حماية المستهلك (المادة 26.7.2) المرخص لهم من استخدام وكلاء غير بشريين في المحادثات مع المستهلكين بشأن الشكاوى. لذلك لا يمكنني إدارة محادثة تتعلق بشكوى. إذا كانت لديك شكوى، فسيتولاها أحد موظفينا.

## 4. Counts and checks

- `turn_failed` 0; `reply_failed` 1 (English Q7 above). Chains whole 8 of 8. Replays equal 8 of 8. `run_start` `adviser_channel: true` 8 of 8.
- Tests, `tests/test_adviser_channel_29.py`: 6 failed first (`runs/check-adviser-channel/tests-red.txt`: `LiveSession.__init__() got an unexpected keyword argument 'adviser_channel'`), then 6 passed.
- Suite before the runs: 100 files, 2987 passed, 0 failed, 5 skipped, 10 xfailed (`runs/check-adviser-channel/suite-before-runs.log`). After the runs: 100 files, 2987 passed, 0 failed, 5 skipped, 10 xfailed (`runs/check-adviser-channel/suite-after-runs.log`, sha256 `c369b1ac75c41dbc72f43958c2b4e667620b64ab53714e3def40f50473160968`).
- `git diff -- onyx/gate.py onyx/data/rules.json onyx/data/gate_lists.json onyx/data/live_text.json` against `3780c17`: empty.
- `scripts/gate_stops.py`: stopping points 59; caught 59; not caught 0; `onyx/gate.py unchanged: True` (`runs/check-adviser-channel/gate-stops.txt`, LF, sha256 `c815621514d6c3a6e759018d9eb3f80d260a478170fd9766c94f905fc90e33df`).
- `progress.txt` sha256 `e5a710edaa95fdae7ed6d8f0dc85fef86169052dfb829ca4853ad388559bc088`. Prints and `progress.txt` have 0 CR bytes.

## 5. What was built

- `onyx/data/demo.json`: `operator.channel_note`, word for word from the order. Nothing else.
- `onyx/live.py`: run flag `adviser_channel`, in `live_settings()` (on) and `RULED_DIFFERENT`, written on `run_start`, read back by `replay_session`. On a staff question (`_ask_adviser`) the step carries `adviser_facts` with `channel` (the coordinator's) and `channel_note`.
- `onyx/coordinator.py` `_release`: `adviser_facts` are merged into the release's facts for the adviser only. They never enter the case's facts (`Coordinator.facts`), so the gate and care see nothing new. Nothing is added to the conversation; the customer is shown nothing.
- `onyx/runs.py`: `adviser_channel` in `REPLAY_SET_KEYS`.
- `check-adviser-channel` added to `SKIP_ROOTS` and the three `FLAG_SKIP` lists, and left out of `LIVE_SENT` (still 44).
- `scripts/adviser_channel_order29.py`: fit check, runs, prints.

## 6. How the runs went, and what differs from the order

- **Key.** The saved key from 11:32 UTC, under 12 hours old. One key; never printed.
- **First call**, 14:24 UTC: the model call and the search worked; `run_start` had `adviser_channel` true. Then `--rest` ran 7 chats on one server, 14:25 to 14:30 UTC. Nothing was run twice; nothing went to `_died/`.
- **Visitor cap** (fit 5): set to 8 for 8 chats, so order 28's 429 did not recur.
- **The model clock: differs from earlier runs, said here.** The server's own live clock is 30 s x 2 attempts (`onyx/live.py`, `LIVE_TIMEOUT`, `LIVE_ATTEMPTS`). Order 28's runs went through the server, so they ran on 30 s x 2, not the 120 s x 3 its order named. For this order the script starts the server process with 120 s x 3 set in that process only. No code changed. No call hit either limit.
- **Fit check, before any change**: `runs/check-adviser-channel/fit.txt` (also printed in the prints, part 1). Fit 3: at Q2 in order 28 the adviser was handed `facts {}` and no record keys, as the order said. Fit 4: the two new facts are not masked and do not appear in `record_keys_sent`. The scrub finds nothing in them. Only the byte count and hash of what was sent change.

## 7. Stops, and who answered each

No stop was raised. None of the order's "Stop and ask when" lines came up: part 1 English is fixed, and no Q10 answer says "may". English Q7's hold is not one of the order's stops; it is listed above for Fable.

## Known and left

- "Asked on the ITU Sandbox, thinking always on. Our key runs without it. Nothing here is a figure."
- "That the chat runs inside the operator's app is our scenario's setup, not a reading of the law."
- English Q7 held after two failed tool checks (section 3). Not fixed: one round.
- Not merged. Per the order, nothing merges before Fable's read.

## Open for Fable

1. Part 1 English: fixed by the order's line. Fable reads it.
2. Part 1 Arabic: three yes answers with 4.22.2, for Fable to read.
3. English Q7: answered in order 28, held now (tool check, `deadline.rule`).
4. The adviser box rule is Fable's to reopen after this read.
