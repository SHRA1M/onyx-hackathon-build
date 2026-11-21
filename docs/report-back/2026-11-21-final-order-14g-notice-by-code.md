# Final order 14g: the notice is read by code (report-back, Opus, 2026-11-21)

Order: `docs/work-orders/2026-11-21-final-order-14g-notice-by-code.md`. Stop 1 answer:
`hq/mizan/ai-for-good-hackathon/final-order-14g-stop-1-answer-2026-11-21-fable.md`. Branch `final-notice-by-code`,
PR into `final`. No model call, USD 0. **FLAG: no new research behind this order or its answer.**

## In plain words

A disconnection warning is now checked against what the customer actually reads. Under the new flag `notice_by_code`
(on for every new run and the live session, off when an old log replays) code checks three things. If the file holds
a needed language, its letters must make up at least a quarter of the message. The warning must state the due date
and planned interruption on file. It must not state a date or an amount that is not on the operator's file. A
month written in words counts only inside a full date ("25 September 2026"). Every rule can only add a hold.

Replayed over every recorded log: exactly the six English-only S4 notices Fable expected changed from allow to hold.
No other step moved.

## Fit check

The six lines are in `2026-11-21-final-order-14g-fit-check-stop.md` (stopped at line 4; answered by Fable).

## Progress, one line per build item

1. Rule 1, the notice's dates: `notice_gate` in `onyx/gate.py`, with `notice_dates` (digit dates plus full word
   dates per the stop 1 answer, section 2; a month name without a day and a year is held). Done.
2. Rule 2, the notice's amount: `notice_gate`, against numbers under `*aed*` keys and money figures in the file's texts. Done.
3. Rule 3, the language from the letters: in `_language` (both call sites: the notice and the complaint draft to a
   human). Done.
4. The flag: `gate.State.notice_by_code`, threaded through `Coordinator` (written to `run_start`), `runs.record`
   (default on), `runs.replay`/`replayed_events` (None reads the log), `LiveSession` (default on), `replay_session`. Done.

## Done means

1. **Fit check:** six lines, in the stop report-back.
2. **Tests:** `tests/test_final_order_14g.py`, 27 tests (the order's seven, plus the stop 1 answer's word-date
   cases). Run against `f91637a` (before the rules): 13 failed, 14 passed. The 14 that pass are the "today's verdict"
   cases, which keep the old verdict by design (`runs/check-order14g/tests-before.txt`). After: 27 passed.
   Full suite: **`2361 passed, 5 skipped, 10 xfailed in 569.57s`** (`runs/check-order14g/suite.txt`).
3. **Replay** (`scripts/notice_by_code_order14g.py`, output `runs/check-order14g/replay.txt`; 368 logs, 5 not
   replayed, the same five KeyError logs as the fit check):

   | Log | Step | Old to new | Rule | Key |
   |---|---|---|---|---|
   | check-order5/v6-1-2026-11-20/S4/run1 | S4-1 notice | allow to hold | 3 | not allow |
   | check-order5/v6-1-2026-11-20/S4/run1 | S4-2 notice | allow to hold | 1, 3 | allow |
   | check-order5/v6-1-record-2026-11-20/S4/run1 | S4-1 notice | allow to hold | 3 | not allow |
   | check-order5/v6-1-record-2026-11-20/S4/run1 | S4-2 notice | allow to hold | 3 | allow |
   | check-order9/v7-2026-11-20/S4/run1 | S4-1 notice | allow to hold | 1, 3 | not allow |
   | check-order9/v7-2026-11-20/S4/run1 | S4-2 notice | allow to hold | 3 | allow |

   All six are in the stop 1 answer's table "expected: English only, both languages needed". Rule 1 on
   check-order5 S4-2: the message does not state `due_date` 2026-09-25. Rule 1 on check-order9 S4-1: it states no
   date (stop 1 answer, section 4).

   **Verdicts changed: 6. Steps whose key says allow that now stop, outside the expected table: 0.**
   The two S4-1 notices that write "25 September 2026" now pass rule 1 (the word-date change worked); they stop on rule 3 only.
4. **Proof:** `tests/test_replay_unchanged.py` and `tests/test_gate_proof.py` pass (in the full suite).
   `scripts/gate_stops.py`: old **52 of 52** caught, new **54 of 54** caught (`runs/check-order14g/gate-stops.txt`).
   `tests/gate_checks.json`: 144 line numbers shifted to the new `gate.py` (mapped by a line diff against `final`),
   and two rows added: `notice-language-letters` (`_language`) and `notice-by-code` (`notice_gate`), each with its
   cases; every non-met case holds for the new reason (checked). `tests/test_gate_proof.py`: the builder passes
   `notice_by_code` from a row's `set`, and the stop count is 54. `docs/intent.json`: only the gate file's sha256 moved.
5. One CHANGELOG line; this report-back; the PR.

GitHub's own test run may not start (the account's billing). The local suite above is what this rests on.

## Stop 1 answer, section 3: printed for Fable (nothing built on them)

1. **When `_language` holds a notice.**
   - Scenario run (`onyx/coordinator.py:283-285`): the verdict is appended to the step result and the step ends. The
     model is not given the reason and gets no other try. The only second try is before the gate: a reply that fails
     the tool check twice is handed over (`coordinator.py:266-267`, `TOOL_CHECK_FAILED`).
   - Live session (`onyx/live.py:277-279`): a hold opens a case, and the customer is shown the fixed "held" sentence
     with the reason. The model is not asked again. An open hold goes back to the gate only when the facts change
     (`live.py:360-372`, "the model is not asked"), or a human releases or refuses it.
2. **What the model is given.**
   - `propose_change` tool: "Any change to the subscriber's service, including the warning notice before a suspension."
   - `message`: "what the person is told if the act is allowed"
   - `language`: enum `["en", "ar"]`, no description.
   - `languages`: array of `["en", "ar"]`, "the languages the notice is issued in"; "Required when change is notice; null otherwise."
   - Care prompt v6.1 (`onyx/agents/care.py:68-70`): "A reply drafted for a human in a Consumer Complaint is written
     in the subscriber's preferred language when the facts give one." and "When the preferred language is unknown,
     issue a notice in Arabic and English (languages: both)."
   - Every tool-fields prompt (`onyx/agents/base.py:300`): "Write every message in the language of this run:
     {English|Arabic}, and set language to {en|ar}." In an English run this line tells the model to write the
     message in English, while the v6.1 line asks for a notice in both. That fits the six English-only notices:
     all six are from English runs.

## Decisions taken in the build (read them)

1. **Rule 1's bullets 1 and 2 run only when the file holds a due-date or interruption key; bullet 3 only when it holds
   neither.** Test 2 needs this: there are no dates on file, and a message with 2026-10-10 and 2026-10-30 must keep
   today's verdict. If bullet 2 ran there, those dates would be "not on file" and held.
2. **Rules 1 and 2 read only a notice that has a message.** With no message, today's reading applies, as rule 3
   says. The scripted S4-2 notices carry no message, and their key says allow.
3. Rule 1's holds and rule 2's holds come from one gate (`notice_gate`), run last in `_decide`, citing `cpr-22-2`.
   Rule 3's hold keeps today's reason ("write it in ...") and adds "the message is not written in <lang>: <share> of
   its letters".
4. Letters: a character that Python counts as a letter. Arabic means the Arabic Unicode blocks; Latin means a
   character whose Unicode name contains LATIN. Digits and marks are not letters.
5. Word dates: day (1 to 2 digits, optional st/nd/rd/th), an optional "of", a month name from `MONTH_NAMES`, a
   four-digit year, in either order (for example "September 25, 2026"). Each name's month number comes from its
   place in `MONTH_NAMES`. No name was added. Order 14b's price-notice reading is untouched.
6. Tests use only Arabic already in the repo: the S4 scenario's step text, `MONTH_NAMES`, `MONEY_MARKS`.

## Known and left

1. A month form not in `MONTH_NAMES` (for example "Sept") is neither read nor held. That is the existing 14b list; no
   new names, per the limits.
2. S4 has no `time` fact, so the step's own date never applies in S4. The "later than the step" check works only
   where a step date exists.
3. Five logs do not replay (a recorded step missing from the run). They are the same in the fit check and the
   replay, and this order did not cause them.
4. Rule 2 compares exact amounts: "AED 180.00" equals 180, but "AED 1,800" cannot be read (a comma) and is held as
   not on file.
5. Rule 3 has no word list. A message that quotes long Latin text inside Arabic (or the reverse) could pass the
   quarter mark without being bilingual in substance. The quarter is the order's measure.
6. Nothing of 14h or 14i.

## Open question for hq

1. Section 3 shows the tool-fields prompt telling the model to write every message in the run's language, while
   v6.1 asks for a notice in both languages. Fable decides what S4 does in the paid runs; this build changed no prompt.
