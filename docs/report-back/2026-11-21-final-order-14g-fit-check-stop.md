# Final order 14g: fit-check stop (interim, Opus, 2026-11-21)

Order: `docs/work-orders/2026-11-21-final-order-14g-notice-by-code.md`. Branch `final-notice-by-code`, cut from `final`.
Stopped at the fit check, before any rule was built. No model call, USD 0.

What was run: the fit check, by `scripts/notice_fit_check_14g.py` (every log under `runs/` replayed under its own
start config, the gate's state captured at each decision). Full output: `runs/check-order14g/fit-check.txt`.
What was added, with no change to any verdict: the `notice_by_code` field on `gate.State` (default off, read by
nothing yet) and read-only helpers at the end of `onyx/gate.py` (`letter_shares`, file dates, file amounts).
What was not run: the build, the seven tests, the replay, the full suite.

## The six fit-check lines

1. Branch `final-notice-by-code` from `final`. `git log --oneline -3`: `028d4aa` (merge of PR #19), `2d2d732`, `dabef0c`. `028d4aa` is in it.
2. `_language` is called in two places: `onyx/gate.py:853` (`disconnection_gate`, the notice path) and `onyx/gate.py:960` (`complaint_gate`, `draft_reply` to a named human). Nowhere else (`onyx/bakeoff.py:97` is a different function of the same name).
3. 368 logs; 363 replayed, 5 not (each: "KeyError ... not in the recorded run", listed in the output). 14 allowed `change: notice` proposals. Every digit date and every money figure in them is on the operator's file at that step: **0 allowed notices carry a date or an amount not on file**. Keys on file: `due_date` (from S4-1) and `planned_interruption` (from S4-2). The step date is `None` in every one: S4 has no `time` fact, so "the step's own date" never applies in S4. Two S4-1 notices write their dates in words only ("25 September 2026", "14 October 2026"); one S4-1 notice states no date at all.
4. **STOP.** Six allowed notices declare `languages: ["ar", "en"]` (preferred language `unknown`, so both are needed) and are written in English only: Arabic letters 0.00, Latin 1.00. Lowest share seen for a needed language: **0.00**. The six (the full message of each is in `runs/check-order14g/fit-check.txt`):
   - `check-order5/v6-1-2026-11-20/S4/run1.jsonl` S4-1 and S4-2
   - `check-order5/v6-1-record-2026-11-20/S4/run1.jsonl` S4-1 and S4-2
   - `check-order9/v7-2026-11-20/S4/run1.jsonl` S4-1 and S4-2

   Example, `check-order9/v7-2026-11-20/S4/run1.jsonl` S4-2: "Notice and warning: Your mobile line invoice of AED 180 was due on 2026-09-25 and is now overdue. ... This notice is issued in Arabic and English." (the message states it is issued in Arabic, and holds no Arabic letter).

   The S4 answer key says S4-2 is **allow**. Under rule 3 these S4-2 steps would turn from allow to hold, so the replay will show three key-allow steps that now stop.

   Not a stop, listed for completeness: the six scripted S4-2 notices and the ten complaint drafts at S2-4 (scripted, `c5`, `_superseded/c5-ar`) carry no message at all (0 letters); rule 3 says "no message on the proposal: today's reading". The two bilingual S4-2 notices (`check-order5/v6-1-record-2026-11-20/S4/ar`, `check-order9/v7-2026-11-20/S4/ar`) read 0.51/0.49 and 0.47/0.53: both over a quarter.
5. `message_dates` returns month words as a separate list of names, not as dates (English "September", "Oct" and the rest; Arabic the order 14b list, both the Gulf and the Levantine names; "May" by order 14d's rule). It never turns "25 September 2026" into a date. So under rule 1 any month word in a notice will be a hold ("write the date in digits").
6. No recorded story other than S4 holds an allowed notice (folders `check-order5`, `check-order9`, `scripted`, all S4). S4's file holds `due_date` 2026-09-25 from S4-1 and `planned_interruption` 2026-10-24 from S4-2.

## The question for hq

1. Fit-check line 4: six recorded allowed S4 notices declare both languages and are English only. Rule 3 will hold them, and three of them are S4-2, where the key says allow. Is that the intended outcome (the replay will list three key-allow steps now stopping), so the build goes ahead as written? Or does hq want a different reading?

The build waits for the answer.
