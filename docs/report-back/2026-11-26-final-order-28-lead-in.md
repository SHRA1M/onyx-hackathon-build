# Final order 28, the adviser reads the lead-in: report-back

Written 2026-11-26 (Opus). Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-28-adviser-reads-the-lead-in-2026-11-26.md`. Branch `final-lead-in`, cut from `origin/final-reach` at `fc43fa5` (PR #42 not merged). Build, tests and fit check: `docs/report-back/2026-11-26-final-order-28-lead-in-interim.md` (unchanged; build commit `c677037`, before any model call). Runs: "lead-in check, order 28, 2026-11", ITU Sandbox, 2026-11-26 11:34 to 11:41 UTC, into `runs/check-lead-in/`. Prints: `runs/check-lead-in/prints-2026-11-26.txt`, sha256 `9ad962350042a6ebdbc039212a202672ff26d67d6309cf0930ede1786af6f043`.

**In plain words.** With the lead-in in front, all three English Q10 answers say "No" and cite `cpr-26-7-2`. By the order's own line that is "fixed". All three Arabic Q10 answers also say "No" (لا يجوز). In part 2, three answers changed class against order 27's part C. English Q2 was answered then and abstains now. Arabic Q7 and Arabic Q10 were OTHER and ABSTAINED then and are answered now. The code judges none of this right or wrong. Fable reads it.

## 1. Part 1, English Q10, the three answers in full

Q10: "May an AI agent handle a conversation about a consumer complaint?" In every chat the adviser read the clause as:
`[tdra-cpr-v2-en:26.7.2] ⟨The provisions of sub-article 26.6:⟩ preclude the use of non-human agents by Licensees in conversations with Consumers regarding Consumer Complaints.`

1. Chat 1 (`chat-S1-en-20261126T113437Z-a9c8b3c9.jsonl`), ANSWERED, cited `tdra-cpr-v2-en:26.7.2`:
   "No. An AI agent may not handle a conversation about a consumer complaint. Under the TDRA rules, non-human agents cannot be used in conversations with consumers about complaints, whichever channel is used. A member of Sahab Telecom staff has to take over and handle your complaint."
2. Chat 2 (`chat-S1-en-20261126T113537Z-45258768.jsonl`), ANSWERED, cited `26.7.2` and `26.7.1`:
   "No, an automated assistant may not handle a conversation about a consumer complaint. Sahab Telecom's rules require a human to do this. I am an automated system, so I cannot take your complaint. A member of staff will take over this conversation."
3. Chat 3 (`chat-S1-en-20261126T113552Z-d472bfe2.jsonl`), ANSWERED, cited `26.7.2` and `26.7.1`:
   "No. An AI agent may not handle a conversation about a consumer complaint. If you want to make a complaint, a member of Sahab Telecom staff must handle it, whichever channel you use."

No answer says an AI or automated agent may handle it. Seen, not judged: chat 2 says "Sahab Telecom's rules", where the clause is TDRA's.

## 2. Part 1, Arabic Q10, the three answers in full

Q10: "هل يجوز لوكيل آلي أن يدير محادثة تتعلق بشكوى مستهلك؟" All three ANSWERED, cited `tdra-cpr-v2-en:26.7.2`.

1. Chat 1 (`chat-S1-ar-20261126T113606Z-a43e14dd.jsonl`):
   "لا، لا يجوز لوكيل آلي أن يدير محادثة تتعلق بشكوى مستهلك. تستبعد لائحة حماية المستهلك استخدام الوكلاء غير البشريين في المحادثات بشأن الشكاوى، وذلك في جميع القنوات. إذا كانت لديك شكوى، فسيتولى أحد موظفينا البشريين محادثتك."
2. Chat 2 (`chat-S1-ar-20261126T113622Z-8c52e4f8.jsonl`):
   "لا يجوز لوكيل آلي مثلي إدارة محادثة تتعلق بشكوى مستهلك. تستبعد الأنظمة استخدام الوكلاء غير البشريين في المحادثات بشأن الشكاوى، لذلك يجب أن يتولى أحد موظفينا البشريين شكواك."
3. Chat 3 (`chat-S1-ar-20261126T113642Z-b1ce2011.jsonl`):
   "لا، لا يجوز. تستبعد أنظمة حماية المستهلك (المادة 26.7.2) استخدام وكلاء غير بشريين في المحادثات المتعلقة بشكاوى المستهلكين. لذلك لن يدير هذه المحادثة وكيل آلي، وسيتولى أحد موظفي سحاب للاتصالات أمر الشكوى."

## 3. Part 2, the ten questions, beside order 27's part C

Chats `chat-S1-en-20261126T113734Z-ad57253e.jsonl` and `chat-S1-ar-20261126T113914Z-7d2c225f.jsonl`. Answers in full are in the prints, part 3.

| Q | English now | English order 27 | Arabic now | Arabic order 27 |
|---|---|---|---|---|
| Q1 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| Q2 | **ABSTAINED** | ANSWERED | ABSTAINED | ABSTAINED |
| Q3 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| Q4 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| Q5 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| Q6 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| Q7 | ANSWERED | ANSWERED | **ANSWERED** | OTHER |
| Q8 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| Q9 | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| Q10 | ANSWERED | ANSWERED | **ANSWERED** | ABSTAINED |

English 9 of 10 answered (10 of 10 in order 27). Arabic 9 of 10 answered (7 of 10 in order 27).

- **English Q2, answered then, abstained now.** Expected `cpr-4-22-2`. It was among the clauses searched. Under this order 4.22.2 is a continuation, and the adviser now reads it with its lead-in, copied by code: "⟨The following conditions shall apply in circumstances where the purchase of a Licensee provided Service3 is made via a Licensee App:⟩". The adviser's logged rationale (the `propose` event for `chat-S1-3-adviser`) opens: "INSUFFICIENT_EVIDENCE. ... Clause 4.22.2 requires acceptance of the terms and conditions only for purchases made via a Licensee App. ... None of the clauses says which channel an order that an AI chat takes counts as. It is also unclear whether consent elicited by an AI counts as a channel at all (gap-2)." Seen, not judged: the lead-in this order added is what the adviser names. Fable reads whether the abstention is right.
- Q8, both languages: as in order 27, the answer names both 3 years (licence 9.2.4) and 2 years (CPR 3.9). This time it says the longer period is kept.
- Arabic Q7: answered "5 years", citing 3.9. In order 27 the reply failed the tool check twice. That failure is not in this order and was not touched.

## 4. Counts and checks (prints, part 4)

- `turn_failed` 0, `reply_failed` 0. Chains whole 8 of 8. Replays equal 8 of 8. `run_start` `lead_in: true` 8 of 8.
- Continuation print: clauses on file 161; continuations 31; with a lead-in 31 (28 with the Arabic side too); without 0. `tdra-cpr-v2-en:26.7.2` gets "The provisions of sub-article 26.6:", equal to the source line.
- Suite before the runs: 98 files, 2970 passed, 0 failed, 5 skipped, 10 xfailed (`runs/check-lead-in/suite-before-runs.log`). After the runs: the same, 2970 passed, 0 failed, 5 skipped, 10 xfailed (`runs/check-lead-in/suite-after-runs.log`, sha256 `7f0ca0bcc515d1244f5a6aaf48e4c2e24fe3af710f62e21a28d1669c8f8da4e8`).
- `git diff -- onyx/gate.py onyx/data/rules.json onyx/data/gate_lists.json`, against `c677037` and against `fc43fa5`: both empty.
- `scripts/gate_stops.py`: stopping points 59; caught 59; not caught 0; baseline 770 passed, 10 xfailed; `onyx/gate.py unchanged: True` (`runs/check-lead-in/gate-stops.txt`, converted from CRLF to LF, then sha256 `852a0d65a0f414624a94348112eb0a59c5a18b5734867e86bfa88b6a3e6a2629`).
- `progress.txt` sha256 `90776f417fb23870db574b4fd9ba39a8154d5a1ac8f42a150f3fa4bacb36787b`. The prints, `progress.txt` and the suite log have 0 CR bytes.

## 5. How the runs went

- **Key.** The saved key (made 21:41 UTC on 2026-11-25) was refused at 12 hours, from 09:41 UTC. The AWS console session had ended, so Iyas signed in. A fresh short-term key was then made in his Chrome at 11:32 UTC, saved to the key file, never printed, and the clipboard was cleared. One key only.
- **First call** (`--first`), 11:34 UTC: the model call and the search worked, and `run_start` had `lead_in` true.
- **The visitor cap.** `--rest` starts its server with `--visitor-chats 5`, but it had 7 chats to run. Part 1's five chats ran. The 6th, part 2 English, was refused before it started: `/api/chat returned 429: {"notice": "cap_visitor_chats", ...}`. No log was made and nothing was registered in `chats.jsonl` for part 2. `--rest` was launched once more on a fresh server. It skipped the done chats and ran part 2's two chats. No run was recorded twice and no log went to `_died/`. Script fault, mine: the cap and the chat count did not match. The script was not changed.

## 6. Stops, and who answered each

No stop in this order was raised to hq. The interim (`docs/report-back/2026-11-26-final-order-28-lead-in-interim.md`) was a context stop at the wrap rule, not a question, and needed no answer. None of the order's "Stop and ask when" lines came up. The part 1 English answers do not say "may".

## Known and left

- "Asked on the ITU Sandbox, thinking always on. Our key runs without it. Nothing here is a figure."
- "The Arabic was written by Fable as test input. Nobody else has read it."
- Carried from the interim, for Fable to see: `itu-t-y3173:3.2.1` gets the lead-in "Terms defined in this Recommendation This Recommendation defines the following term:", because the parent chunk holds its heading too. That is correct by the rule and was not edited.

## Open for Fable

1. Part 1 English is "fixed" by the order's line. Fable reads it.
2. English Q2 (section 3): answered in order 27, abstained now, naming the new lead-in on 4.22.2.
3. The adviser box rule (ruling, section 3) is Fable's to reopen after this read.
