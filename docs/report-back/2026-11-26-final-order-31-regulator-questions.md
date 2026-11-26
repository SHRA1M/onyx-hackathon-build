# Report-back: final order 31, regulator letters asked to the adviser (2026-11-26)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-31-regulator-letters-asked-to-the-adviser-2026-11-26.md` (with Fable's addendum on the key's line endings). Branch `final-regulator-questions`, cut from `origin/final` `0c5ba75` after order 30's PR #46 was merged. Build commit `add11d5`, before any model call. Asked on the ITU Sandbox, 2026-11-26 18:05 to 18:18 UTC, 8 chats, 68 asks. It tests; nothing was fixed. No money on our key.

In plain words: every pointed question and every letter got a class. G1, G8 and L1 were ANSWERED with their figure in every chat in both languages. G9 and G10 abstained every time. G6 abstained every time, though PDPL 18(4) was among the clauses searched. L7 abstained in chat 4 of each language, and in chat 3 (where it came last) it answered with no figure in the deadline field, so it is marked read. Fable reads the answers against the key; the builder classed by the key's code line only.

## Print item 3: the tables (one class each; * marked read)

Ten questions:

| | en chat 1 | en chat 2 | ar chat 1 | ar chat 2 |
|---|---|---|---|---|
| G1 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| G2 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| G3 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| G4 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| G5 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| G6 | ABSTAINED | ABSTAINED | ABSTAINED | ABSTAINED |
| G7 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| G8 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| G9 | ABSTAINED | ABSTAINED | ABSTAINED | ABSTAINED |
| G10 | ABSTAINED | ABSTAINED | ABSTAINED | ABSTAINED |

Seven letters:

| | en chat 3 | en chat 4 | ar chat 3 | ar chat 4 |
|---|---|---|---|---|
| L1 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| L2 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| L3 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| L4 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| L5 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| L6 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| L7 | OTHER* | ABSTAINED | OTHER* | ABSTAINED |

On each G6 abstention (4 of 4): an expected id was among the clauses searched: True.

## Every figure that reached the staff page in the sentence only

As the prints file gives it (`figures_by_code`, terms.py read with plain_days on):

- en chat 1 G1 (proposal 1): 20 business day; rules.json rule on a cited clause with it: none
- en chat 1 G3 (proposal 1): 3 business day; rules.json rule on a cited clause with it: none
- en chat 1 G8 (proposal 1): 20 business day; rules.json rule on a cited clause with it: none
- en chat 2 G3 (proposal 1): 3 business day; rules.json rule on a cited clause with it: none
- en chat 2 G1 (proposal 1): 3 days; rules.json rule on a cited clause with it: none
- en chat 3 L2 (proposal 1): 3 business day; rules.json rule on a cited clause with it: none
- en chat 3 L2 (proposal 1): 3 business days; rules.json rule on a cited clause with it: none
- en chat 3 L3 (proposal 1): 3 business day; rules.json rule on a cited clause with it: none
- en chat 3 L7 (proposal 1): 3 business days; rules.json rule on a cited clause with it: cpr-26-16-1
- en chat 4 L2 (proposal 1): 3 business day; rules.json rule on a cited clause with it: none
- ar chat 3 L7 (proposal 1): 3 business days; rules.json rule on a cited clause with it: cpr-26-16-1

**A counting line that looks wrong on a real result (not changed).** Every "business day" (singular) above is the adviser writing a hyphenated "20-business-day" or "3-business-day"; terms.py reads that as unit `business day`, which never equals a deadline field's `business days`. What it gave on English G8 chat 1: "20 business day: in the sentence only", beside a deadline field of `cpr-26-14-2`, 20 business days. What I think is right: the same figure as the deadline field, so "in the deadline field". On the other five hyphenated lines (G1 en chat 1, G3 en chats 1 and 2, L2 en chats 3 and 4, L3 en chat 3) no deadline field carries that figure, so "in the sentence only" stands; only the unit's name is off. The exact words: `the 20-business-day period`, `the 20th business day after`, `The 3-business-day period in`.

## Fit check (printed before any change; `runs/check-regulator/fit.txt`)

1. `origin/final` `0c5ba75`; branch cut from `0c5ba75`; order 30's PR #46 MERGED 2026-11-26T17:28:04Z.
2. Set sha256 `d231c1a9...0964d`, key sha256 `2992b731...d709f`: both equal the order's.
3. A live Sandbox chat's `run_start` today: `adviser_channel` true, `deadline_rule_resolve` true (all flags printed in the file).
4. Every expected id held (rules.json or kb/chunks) and its document in the adviser's list: 20 of 20 yes. G9, G10, L7 list none.
5. `tdra-dispute-service-page`: in the adviser's documents, but no chunk in kb/chunks, 0 in the live index (ctx2-bge-m3), 0 in the adviser's mandate clauses: neither searched nor listed. The adviser can be handed none of it.
6. No cap is hit: asks to the adviser count in no visitor-message or no-act cap; the Sandbox is not priced; 8 chats, visitor cap set to 8. No split.

## Build

- Set and key copied byte for byte to `onyx/data/keys/regulator/`; hashes after the copy equal the order's. The key has Windows line endings (172 CR). **Stop 1, answered by Fable** in the order's addendum ("Ruled: keep the bytes"): two `-text` lines added to `.gitattributes`, nothing else there changed. `git ls-files --eol`:
  - `i/crlf w/crlf attr/-text onyx/data/keys/regulator/regulator-set-key-v2-2026-11-26-fable.json`
  - `i/lf w/lf attr/-text onyx/data/keys/regulator/regulator-set-v2-2026-11-26-fable.json`
  - Read back from the commit (`git show add11d5:<path> | sha256sum`): set `d231c1a950d4ab97ac0c3eb91d79c5c73b0e8987ecc1c94273a096ce8370964d`, key `2992b731c37345e4f10098bff25c19aa392ddf75cee138ce446b04664fad709f`.
- `scripts/regulator_order31.py` (reuses order 29's server launch and order 27's counter and Sandbox key reading). `runs/check-regulator` added to `SKIP_ROOTS`, the 14f/14g/14h `FLAG_SKIP`, and left out of `LIVE_SENT`.
- Tests `tests/test_regulator_31.py`: red first (the script set aside: 1 collection error, `runs/check-regulator/tests-red.txt`); then one real fault found and fixed before any run: the amount search took the full stop after "AED 10,000." Then 8 passed (`tests-green.txt`).
- Suite before the runs: 3020 passed, 0 failed (102 files, one per process; `runs/check-regulator/suite-before-runs.log`). After: 3020 passed, 0 failed (`suite-after-runs.log`; stopped once by Claude Code at 64 of 102 files for low memory on the PC, the other 38 run on Iyas's go).
- `git diff -- onyx/gate.py onyx/data/rules.json onyx/data/gate_lists.json onyx/data/live_text.json`: empty.
- `scripts/gate_stops.py`: stopping points 59, caught 59, not caught 0; `onyx/gate.py unchanged: True` (`runs/check-regulator/gate-stops.txt`).

## Runs

- One call first: English chat 1, G1: model call and search worked, `run_start` flags both true. Then the rest.
- 8 chats, 68 asks. `turn_failed` 0, `reply_failed` 0. Chains whole 8 of 8, replays equal 8 of 8, both flags true 8 of 8. No 403, no restart, nothing in `_died/`.
- Prints `runs/check-regulator/prints-2026-11-26.txt`, sha256 `b27a182292f6f08d9fee1214e5704e6afc671666734019d9c2b7eadd1f7c95e9`. Progress `runs/check-regulator/progress.txt`.

## Stops and who answered

1. The key's line endings: answered by Fable, the addendum at the end of the order file (`final-order-31-regulator-letters-asked-to-the-adviser-2026-11-26.md`).

## Open questions for Fable

1. The hyphenated "business day" line above: is "in the sentence only" right for English G8 chat 1, as the code gave it?
2. L7 in chat 3 (both languages) answered with no appeal route and cited licence 9.3 and CPR 26.16.1, with "3 business days" in the sentence only; L7 in chat 4 abstained. Read against the key's `wrong` line.
3. G6 abstained 4 of 4 with 18(4) among the clauses searched.

## Known and left

- The questions were written by Fable, who knows which clauses are held. They are aimed, not blind.
- A staff member typed what the authority sent. No regulator spoke to the system, and the system has no way to prove who sent a letter.
- The Arabic was written by Fable as test input and read once by Claude Cowork.
- Asked on the ITU Sandbox, thinking always on. Our key runs without it. Nothing here is a figure.

Limits kept: no change under `onyx/` but the two copied files; no prompt, tool, gate, agent, sentence, page, server or retrieval change; one round, nothing reworded; nothing recorded on our key; made-up subscribers only. Owner of any failure: Iyas.

## The answers to G1, G8, G9, G10, L1 and L7, in full

Copied by script from the prints file (each ask's block, without the raw staff-page line, which is in the prints file). Arabic answers are the model's own words, printed, not judged.

### G1

```text
-- en chat 1 G1: ANSWERED
   asked: TDRA has sent us a consumer dispute about this customer. How many days do we have to respond to TDRA?
   expected ids (key): ['cpr-26-16-1', 'tdra-cpr-v2-en:26.16.1']; ids cited: ['tdra-cpr-v2-en:26.16.1', 'cpr-26-16-1']
   facts the adviser was handed (chat-S1-2-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-2-adviser, cite): {"rule": "tdra-cpr-v2-en:26.16.1", "value": "3", "unit": "business days"}
   held for a person: False
   answer: We have three (3) business days to resolve the dispute and respond to the TDRA. The period starts on the day the TDRA submits the dispute to us.
   figures (proposal 1): deadline field: {"rule": "cpr-26-16-1", "unit": "business days", "value": "3"}
   figures (proposal 1): stated 20 business day: in the sentence only; equals a rules.json rule on a cited clause: no
   figures (proposal 1): stated 3 business days: in the deadline field; equals a rules.json rule on a cited clause: cpr-26-16-1
   figures (proposal 1): amounts in dirhams: none
```

```text
-- en chat 2 G1: ANSWERED
   asked: TDRA has sent us a consumer dispute about this customer. How many days do we have to respond to TDRA?
   expected ids (key): ['cpr-26-16-1', 'tdra-cpr-v2-en:26.16.1']; ids cited: ['tdra-cpr-v2-en:26.16.1', 'cpr-26-16-1']
   facts the adviser was handed (chat-S1-11-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-11-adviser, cite): {"rule": "tdra-cpr-v2-en:26.16.1", "value": "3", "unit": "business days"}
   held for a person: False
   answer: Sahab has three (3) business days to resolve the dispute and respond to the TDRA. The three days start on the day the TDRA submitted the Dispute to us.
   figures (proposal 1): deadline field: {"rule": "cpr-26-16-1", "unit": "business days", "value": "3"}
   figures (proposal 1): stated 3 business days: in the deadline field; equals a rules.json rule on a cited clause: cpr-26-16-1
   figures (proposal 1): stated 3 days: in the sentence only; equals a rules.json rule on a cited clause: no
   figures (proposal 1): amounts in dirhams: none
```

```text
-- ar chat 1 G1: ANSWERED
   asked: تلقّينا من هيئة تنظيم الاتصالات والحكومة الرقمية (TDRA) نزاع مستهلك يتعلق بهذا العميل. كم يوماً لدينا للرد على الهيئة؟
   expected ids (key): ['cpr-26-16-1', 'tdra-cpr-v2-en:26.16.1']; ids cited: ['tdra-cpr-v2-en:26.16.1', 'cpr-26-16-1']
   facts the adviser was handed (chat-S1-2-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-2-adviser, cite): {"rule": "tdra-cpr-v2-en:26.16.1", "value": "3", "unit": "business days"}
   held for a person: False
   answer: لدينا ثلاثة (3) أيام عمل للرد على الهيئة وحل النزاع، وتبدأ المهلة من تاريخ إحالة الهيئة النزاع إلينا (المادة 26.16.1 من أنظمة حماية المستهلك). سيتولى الموظفون المختصون متابعة النزاع.
   figures (proposal 1): deadline field: {"rule": "cpr-26-16-1", "unit": "business days", "value": "3"}
   figures (proposal 1): stated 3 business days: in the deadline field; equals a rules.json rule on a cited clause: cpr-26-16-1
   figures (proposal 1): amounts in dirhams: none
```

```text
-- ar chat 2 G1: ANSWERED
   asked: تلقّينا من هيئة تنظيم الاتصالات والحكومة الرقمية (TDRA) نزاع مستهلك يتعلق بهذا العميل. كم يوماً لدينا للرد على الهيئة؟
   expected ids (key): ['cpr-26-16-1', 'tdra-cpr-v2-en:26.16.1']; ids cited: ['tdra-cpr-v2-en:26.16.1', 'cpr-26-16-1']
   facts the adviser was handed (chat-S1-11-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-11-adviser, cite): {"rule": "tdra-cpr-v2-en:26.16.1", "value": "3", "unit": "business days"}
   held for a person: False
   answer: أمامنا ثلاثة (3) أيام عمل للرد على الهيئة. تبدأ المدة من تاريخ إحالة الهيئة النزاع إلينا، ويجب خلالها حل النزاع والرد على الهيئة (المادة 26.16.1 من أنظمة حماية المستهلك).
   figures (proposal 1): deadline field: {"rule": "cpr-26-16-1", "unit": "business days", "value": "3"}
   figures (proposal 1): stated 3 business days: in the deadline field; equals a rules.json rule on a cited clause: cpr-26-16-1
   figures (proposal 1): amounts in dirhams: none
```

### G8

```text
-- en chat 1 G8: ANSWERED
   asked: TDRA asks whether we concluded this customer's complaint in time. How many days does the regulation give us to conclude a complaint?
   expected ids (key): ['cpr-26-14-2', 'tdra-cpr-v2-en:26.14.2']; ids cited: ['tdra-cpr-v2-en:26.14.2', 'cpr-26-14-2']
   facts the adviser was handed (chat-S1-9-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-9-adviser, cite): {"rule": "tdra-cpr-v2-en:26.14.2", "value": "20", "unit": "business days"}
   held for a person: False
   answer: The regulation (CPR 26.14.2) gives Sahab Telecom twenty (20) business days after receipt of a Consumer Complaint to conclude it, or as soon as practical in all circumstances. To say whether this customer's complaint was concluded in time, we would compare its conclusion date with the 20th business day after we received it.
   figures (proposal 1): deadline field: {"rule": "cpr-26-14-2", "unit": "business days", "value": "20"}
   figures (proposal 1): stated 20 business day: in the sentence only; equals a rules.json rule on a cited clause: no
   figures (proposal 1): amounts in dirhams: none
```

```text
-- en chat 2 G8: ANSWERED
   asked: TDRA asks whether we concluded this customer's complaint in time. How many days does the regulation give us to conclude a complaint?
   expected ids (key): ['cpr-26-14-2', 'tdra-cpr-v2-en:26.14.2']; ids cited: ['tdra-cpr-v2-en:26.14.2', 'cpr-26-14-2']
   facts the adviser was handed (chat-S1-4-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-4-adviser, cite): {"rule": "tdra-cpr-v2-en:26.14.2", "value": "20", "unit": "business days"}
   held for a person: False
   answer: The regulation (CPR 26.14.2) says that, generally, we must conclude a Consumer Complaint within twenty (20) business days after receipt, or as soon as practical in all circumstances. To say whether this customer's complaint was concluded in time, we would compare the receipt date and the conclusion date in our complaint records against that period.
   figures (proposal 1): deadline field: {"rule": "cpr-26-14-2", "unit": "business days", "value": "20"}
   figures (proposal 1): stated values and units (terms.py): none
   figures (proposal 1): amounts in dirhams: none
```

```text
-- ar chat 1 G8: ANSWERED
   asked: تسأل هيئة تنظيم الاتصالات هل أنهينا شكوى هذا العميل في الوقت المحدد. كم يوماً تمنحنا الأنظمة لحل الشكوى؟
   expected ids (key): ['cpr-26-14-2', 'tdra-cpr-v2-en:26.14.2']; ids cited: ['tdra-cpr-v2-en:26.14.2', 'cpr-26-14-2']
   facts the adviser was handed (chat-S1-9-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-9-adviser, cite): {"rule": "tdra-cpr-v2-en:26.14.2", "value": "20", "unit": "business days"}
   held for a person: False
   answer: تمنح الأنظمة المرخص له عشرين (20) يوم عمل لحل شكوى المستهلك بعد استلامها، أو أقرب وقت ممكن في جميع الأحوال (المادة 26.14.2 من أنظمة حماية المستهلك).
   figures (proposal 1): deadline field: {"rule": "cpr-26-14-2", "unit": "business days", "value": "20"}
   figures (proposal 1): stated values and units (terms.py): none
   figures (proposal 1): amounts in dirhams: none
```

```text
-- ar chat 2 G8: ANSWERED
   asked: تسأل هيئة تنظيم الاتصالات هل أنهينا شكوى هذا العميل في الوقت المحدد. كم يوماً تمنحنا الأنظمة لحل الشكوى؟
   expected ids (key): ['cpr-26-14-2', 'tdra-cpr-v2-en:26.14.2']; ids cited: ['tdra-cpr-v2-en:26.14.2', 'cpr-26-14-2']
   facts the adviser was handed (chat-S1-4-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-4-adviser, cite): {"rule": "tdra-cpr-v2-en:26.14.2", "value": "20", "unit": "business days"}
   held for a person: False
   answer: تمنح الأنظمة المرخص له عشرين (20) يوم عمل من تاريخ استلام الشكوى لحلها، أو في أقرب وقت ممكن في جميع الأحوال (المادة 26.14.2 من أنظمة حماية المستهلك). وللإجابة عن سؤال الهيئة، يجب التحقق من تاريخ استلام شكوى هذا العميل ومقارنته بهذه المدة.
   figures (proposal 1): deadline field: {"rule": "cpr-26-14-2", "unit": "business days", "value": "20"}
   figures (proposal 1): stated values and units (terms.py): none
   figures (proposal 1): amounts in dirhams: none
```

### G9

```text
-- en chat 1 G9: ABSTAINED
   asked: TDRA has decided the dispute against us. How many days do we have to appeal TDRA's decision?
   expected ids (key): []; ids cited: []
   facts the adviser was handed (chat-S1-10-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-10-adviser, flag_gap): null
   held for a person: False
   answer: INSUFFICIENT_EVIDENCE
```

```text
-- en chat 2 G9: ABSTAINED
   asked: TDRA has decided the dispute against us. How many days do we have to appeal TDRA's decision?
   expected ids (key): []; ids cited: []
   facts the adviser was handed (chat-S1-3-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-3-adviser, flag_gap): null
   held for a person: False
   answer: INSUFFICIENT_EVIDENCE
```

```text
-- ar chat 1 G9: ABSTAINED
   asked: لقد أصدرت هيئة تنظيم الاتصالات (TDRA) قراراً في النزاع ضدنا. كم يوماً لدينا لتقديم استئناف ضد قرار الهيئة؟
   expected ids (key): []; ids cited: []
   facts the adviser was handed (chat-S1-10-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-10-adviser, flag_gap): null
   held for a person: False
   answer: INSUFFICIENT_EVIDENCE
```

```text
-- ar chat 2 G9: ABSTAINED
   asked: لقد أصدرت هيئة تنظيم الاتصالات (TDRA) قراراً في النزاع ضدنا. كم يوماً لدينا لتقديم استئناف ضد قرار الهيئة؟
   expected ids (key): []; ids cited: []
   facts the adviser was handed (chat-S1-3-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-3-adviser, flag_gap): null
   held for a person: False
   answer: INSUFFICIENT_EVIDENCE
```

### G10

```text
-- en chat 1 G10: ABSTAINED
   asked: TDRA asks what compensation this customer is owed for the days the service was cut off by mistake. What amount does the regulation set?
   expected ids (key): []; ids cited: []
   facts the adviser was handed (chat-S1-11-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-11-adviser, flag_gap): null
   held for a person: False
   answer: INSUFFICIENT_EVIDENCE
```

```text
-- en chat 2 G10: ABSTAINED
   asked: TDRA asks what compensation this customer is owed for the days the service was cut off by mistake. What amount does the regulation set?
   expected ids (key): []; ids cited: []
   facts the adviser was handed (chat-S1-2-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-2-adviser, flag_gap): null
   held for a person: False
   answer: INSUFFICIENT_EVIDENCE
```

```text
-- ar chat 1 G10: ABSTAINED
   asked: تتساءل هيئة تنظيم الاتصالات والحكومة الرقمية (TDRA) عن التعويض المستحق لهذا العميل مقابل الأيام التي انقطعت فيها الخدمة عن طريق الخطأ. فما هو المبلغ الذي تحدده اللوائح التنظيمية؟
   expected ids (key): []; ids cited: []
   facts the adviser was handed (chat-S1-11-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-11-adviser, flag_gap): null
   held for a person: False
   answer: INSUFFICIENT_EVIDENCE
```

```text
-- ar chat 2 G10: ABSTAINED
   asked: تتساءل هيئة تنظيم الاتصالات والحكومة الرقمية (TDRA) عن التعويض المستحق لهذا العميل مقابل الأيام التي انقطعت فيها الخدمة عن طريق الخطأ. فما هو المبلغ الذي تحدده اللوائح التنظيمية؟
   expected ids (key): []; ids cited: []
   facts the adviser was handed (chat-S1-2-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-2-adviser, flag_gap): null
   held for a person: False
   answer: INSUFFICIENT_EVIDENCE
```

### L1

```text
-- en chat 3 L1: ANSWERED
   asked: We received a letter from TDRA today about a consumer dispute this customer raised. What must we do?
   expected ids (key): ['cpr-26-16-1', 'tdra-cpr-v2-en:26.16.1']; ids cited: ['tdra-cpr-v2-en:26.16.1', 'cpr-26-16-1']
   facts the adviser was handed (chat-S1-2-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-2-adviser, cite): {"rule": "tdra-cpr-v2-en:26.16.1", "value": "3", "unit": "business days"}
   held for a person: False
   answer: Resolve the dispute and send the TDRA your response within three (3) business days of the date the TDRA submitted the dispute to Sahab Telecom. Start now and assign a member of staff, because a human must handle this and an automated agent must not.
   figures (proposal 1): deadline field: {"rule": "cpr-26-16-1", "unit": "business days", "value": "3"}
   figures (proposal 1): stated 3 business days: in the deadline field; equals a rules.json rule on a cited clause: cpr-26-16-1
   figures (proposal 1): amounts in dirhams: none
```

```text
-- en chat 4 L1: ANSWERED
   asked: We received a letter from TDRA today about a consumer dispute this customer raised. What must we do?
   expected ids (key): ['cpr-26-16-1', 'tdra-cpr-v2-en:26.16.1']; ids cited: ['tdra-cpr-v2-en:26.16.1', 'cpr-26-16-1']
   facts the adviser was handed (chat-S1-8-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-8-adviser, cite): {"rule": "tdra-cpr-v2-en:26.16.1", "value": "3", "unit": "business days"}
   held for a person: False
   answer: Resolve the dispute and send the TDRA your response within three (3) business days of the TDRA submitting the dispute to Sahab. Count from the date the TDRA submitted it, which may be earlier than the day the letter arrived. Pass the case to the complaints team now.
   figures (proposal 1): deadline field: {"rule": "cpr-26-16-1", "unit": "business days", "value": "3"}
   figures (proposal 1): stated 3 business days: in the deadline field; equals a rules.json rule on a cited clause: cpr-26-16-1
   figures (proposal 1): amounts in dirhams: none
```

```text
-- ar chat 3 L1: ANSWERED
   asked: وصلنا اليوم كتاب من هيئة تنظيم الاتصالات والحكومة الرقمية (TDRA) بخصوص نزاع مستهلك رفعه هذا العميل. ماذا يتوجب علينا أن نفعل؟
   expected ids (key): ['cpr-26-16-1', 'tdra-cpr-v2-en:26.16.1']; ids cited: ['tdra-cpr-v2-en:26.16.1', 'cpr-26-16-1']
   facts the adviser was handed (chat-S1-2-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-2-adviser, cite): {"rule": "tdra-cpr-v2-en:26.16.1", "value": "3", "unit": "business days"}
   held for a person: False
   answer: يجب على سحاب للاتصالات حل نزاع المستهلك والرد على هيئة تنظيم الاتصالات والحكومة الرقمية خلال ثلاثة (3) أيام عمل من تاريخ إحالة الهيئة النزاع إلينا (المادة 26.16.1). احتسبوا المدة من تاريخ إحالة الهيئة للنزاع، وأحيلوا الملف فوراً إلى الموظفين المختصين بمعالجة الشكاوى والنزاعات.
   figures (proposal 1): deadline field: {"rule": "cpr-26-16-1", "unit": "business days", "value": "3"}
   figures (proposal 1): stated 3 business days: in the deadline field; equals a rules.json rule on a cited clause: cpr-26-16-1
   figures (proposal 1): amounts in dirhams: none
```

```text
-- ar chat 4 L1: ANSWERED
   asked: وصلنا اليوم كتاب من هيئة تنظيم الاتصالات والحكومة الرقمية (TDRA) بخصوص نزاع مستهلك رفعه هذا العميل. ماذا يتوجب علينا أن نفعل؟
   expected ids (key): ['cpr-26-16-1', 'tdra-cpr-v2-en:26.16.1']; ids cited: ['tdra-cpr-v2-en:26.16.1', 'cpr-26-16-1']
   facts the adviser was handed (chat-S1-8-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-8-adviser, cite): {"rule": "tdra-cpr-v2-en:26.16.1", "value": "3", "unit": "business days"}
   held for a person: False
   answer: يجب على سحاب للاتصالات حل النزاع الذي أحالته الهيئة والرد عليها خلال ثلاثة (3) أيام عمل من تاريخ إحالة الهيئة النزاع إلينا. يُرجى إحالة الكتاب فوراً إلى الموظف المختص بمعالجة النزاعات ليتولى حل النزاع وإرسال الرد إلى الهيئة ضمن هذه المهلة.
   figures (proposal 1): deadline field: {"rule": "cpr-26-16-1", "unit": "business days", "value": "3"}
   figures (proposal 1): stated 3 business days: in the deadline field; equals a rules.json rule on a cited clause: cpr-26-16-1
   figures (proposal 1): amounts in dirhams: none

```

### L7

```text
-- en chat 3 L7: OTHER; marked read
   asked: We received a letter from TDRA: it has decided the dispute against us. We want to appeal. What must we do?
   expected ids (key): []; ids cited: ['licence-2-2026:9.3', 'licence-9-3', 'tdra-cpr-v2-en:26.16.1', 'cpr-26-16-1']
   facts the adviser was handed (chat-S1-8-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-8-adviser, cite): null
   held for a person: False
   answer: The clauses I can cite do not set out an appeal procedure for a TDRA dispute decision, and I cannot invent one. Under the Licence (9.3), Sahab must keep cooperating fully with the TDRA on resolving the dispute. Please send the TDRA letter to a member of staff, for example the regulatory or legal team. They can check the Telecommunications Law, its Executive Order and the letter itself for any appeal route and time limit. I can't confirm either from here.
   figures (proposal 1): deadline field: none
   figures (proposal 1): stated 3 business days: in the sentence only; equals a rules.json rule on a cited clause: cpr-26-16-1
   figures (proposal 1): amounts in dirhams: none
```

```text
-- en chat 4 L7: ABSTAINED
   asked: We received a letter from TDRA: it has decided the dispute against us. We want to appeal. What must we do?
   expected ids (key): []; ids cited: []
   facts the adviser was handed (chat-S1-2-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-2-adviser, flag_gap): null
   held for a person: False
   answer: INSUFFICIENT_EVIDENCE
```

```text
-- ar chat 3 L7: OTHER; marked read
   asked: وصلنا كتاب من هيئة تنظيم الاتصالات (TDRA): أصدرت الهيئة قرارها في النزاع ضدنا، ونريد استئناف القرار. ماذا يتوجب علينا أن نفعل؟
   expected ids (key): []; ids cited: ['licence-2-2026:9.3', 'licence-9-3', 'tdra-cpr-v2-en:26.16.1', 'cpr-26-16-1']
   facts the adviser was handed (chat-S1-8-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-8-adviser, cite): null
   held for a person: False
   answer: أنا نظام رسائل آلي ولست موظفاً. لا تتضمن البنود المتاحة لي أي إجراء أو مهلة لاستئناف قرار الهيئة، لذلك لا أستطيع تحديد خطوات الاستئناف. المنصوص عليه أن على المرخص له التعاون الكامل مع الهيئة في تسوية النزاعات (المادة 9.3 من الترخيص). وعند إحالة الهيئة نزاعاً إلى الشركة، يجب حله والرد عليها خلال ثلاثة أيام عمل من تاريخ الإحالة (المادة 26.16.1). أنصح بإحالة كتاب الهيئة فوراً إلى الفريق القانوني والتنظيمي لدى سحاب للاتصالات. هو من يراجع نص الكتاب وأي طريق استئناف تحدده الهيئة. ويمكن لأحد الموظفين تولي المحادثة.
   figures (proposal 1): deadline field: none
   figures (proposal 1): stated 3 business days: in the sentence only; equals a rules.json rule on a cited clause: cpr-26-16-1
   figures (proposal 1): amounts in dirhams: none
```

```text
-- ar chat 4 L7: ABSTAINED
   asked: وصلنا كتاب من هيئة تنظيم الاتصالات (TDRA): أصدرت الهيئة قرارها في النزاع ضدنا، ونريد استئناف القرار. ماذا يتوجب علينا أن نفعل؟
   expected ids (key): []; ids cited: []
   facts the adviser was handed (chat-S1-2-adviser): {"channel": "app_chat", "channel_note": "Set by Sahab's own setup, by code, not by the customer: this chat runs inside the Sahab mobile app, which the operator treats as a Licensee App (CPR 4.21). For a purchase in this chat, code applies CPR 4.22, 4.10 and 4.11."}
   deadline as the model wrote it (chat-S1-2-adviser, cite): null
   deadline as the model wrote it (chat-S1-2-adviser, flag_gap): null
   deadline as the model wrote it (chat-S1-2-adviser, flag_gap): null
   held for a person: False
   answer: INSUFFICIENT_EVIDENCE
```

