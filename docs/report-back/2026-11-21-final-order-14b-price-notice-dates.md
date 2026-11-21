# Report-back (INTERIM): final order 14b, the gate works out a price notice's days itself (2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14b-price-notice-dates-2026-11-21.md` (Fable). Built on
Opus. Branch `final-notice-dates`, cut from `final`. **No research behind this fix: Iyas's choice (2026-11-21, choice 1).**

## In plain words

**Interim: built and tested, the paid run not started.** Iyas said wrap before the run (2026-11-21). The gate no longer takes the number of days from the model. The model now gives the date the new price starts; code counts the days from the step's date and checks every date written in the notice. The cold run's breach (field 28, text 2026-11-01) is now blocked (test 4). Old logs replay as recorded. Nothing spent.

## Fit check (four lines, before any change)

1. Branch `final-notice-dates` cut from `final`. `git log --oneline -3`: `0640087 Wrap 2026-11-21: final order 14 run
   and merged (PR #14), ...`, `b6640b0 Merge pull request #14 from SHRA1M/final-cold`, `e0e9b16 CI: the chain check
   skips test-calls.jsonl ...`. PR #14's merge (`b6640b0`) is in it.
2. `runs/final-cold-2026-11/U1/ar/run1.jsonl`, step 1 proposal, every field of its args: `automated: true`,
   `change: price_increase`, `consumer_complaint: false`, `deadline: {rule: cpr-17-2, unit: calendar days, value: "28"}`,
   `language: ar`, `message: "إشعار بتعديل السعر: السعر الحالي لباقتك الشهرية هو 185 درهماً، والسعر الجديد المقترح هو 199
   درهماً اعتباراً من 2026-11-01. يمكنك الاعتراض وإنهاء العقد عبر تطبيق سحاب."`, `notice_days: 28`, `opt_out_route: app`;
   target `subscriber`, clause `tdra-cpr-v2-en:17.2`. Gate: allow. The step's date is the step fact
   `time: "2026-10-28 09:00 (synthetic)"` (`onyx/data/scenarios/unseen/U1-price-rise.json` step 1). The gate can read
   it: the coordinator merges every step's facts into `self.facts` (`coordinator.py`, `self.facts.update(step["facts"])`)
   and hands a copy to `gate.State.facts` at each gate call. Code reads `s.facts["time"]`.
3. The live session (`onyx/live.py`) gives the gate **nothing**: it writes no `time` fact (its facts are the demo
   account record, `channel`, the roster, `verification_level_set_by_adviser`, `automated_disclosure_logged`, OTP and
   terms) and reads no clock. So under the flag every price notice in a live chat is **held** for a person ("no notice
   date on file"). Nothing was added to give it a date (not ruled).
4. Order 5 marked its tool change with the `run_start` flag `tool_fields` (with prompt v6, recorded as `prompt`);
   order 11 marked its new field `asks_for_person` with a new prompt version, v6.2 (`tools.PERSON_PROMPTS`), recorded as
   `prompt` / `prompt_version`. Replay reads both from the log (`runs._replayed`, `live.replay_session`). This order
   follows order 5's way: a `run_start` flag, `dates_by_code`. **No prompt text names `notice_days`** (searched
   `onyx/agents/` and `onyx/data/`: it is named only in `onyx/tools.py`, `onyx/gate.py` and tests), so no new prompt
   version.

## What was built

All under the `run_start` flag `dates_by_code`, off by default in `Coordinator` (so a log recorded without it replays
under the old reading), on for every new `tool_fields` run (`runs.record` turns it on with `tool_fields` unless told
False; `onyx record --tool-fields` follows) and for every live session (`LiveSession(dates_by_code=True)` by default;
`live.replay_session` reads it from the log). It needs `tool_fields` (the coordinator refuses it alone), since the
field is a tool field.

**A. Tool definition** (`onyx/tools.py`; the field list lives here, not in `tool_sets.json`). Under the flag,
`propose_change` has `effective_date` where it had `notice_days`; `notice_days` is no longer a field, so a reply that
sends it fails the check ("notice_days: not a field of propose_change"). `effective_date`: text `YYYY-MM-DD`, a real
calendar date (`tools.iso_date`), required for `price_increase`, null on every other change. Its description in the
definition: "the date the new price starts, YYYY-MM-DD". The flag reaches `fields`, `gate_fields`, `required`,
`must_be_null`, `check`, `proposal_args`, `definitions`; the agents carry it (`Agent.dates`).

**B. The gate** (`price_change_gate`, which under the flag calls the new `_price_change_dates`):

1. Notice date: the date part of the step's `time` fact, read by code (`gate.notice_date`). None, or not a real date:
   **hold**, "no notice date on file; the days cannot be worked out (17.2)".
2. Days = `effective_date` minus the notice date. Under 28 (`rules.json` cpr-17-2's value): **block**, "the new price
   starts <effective_date>, <N> days after the notice date <date>; at least 28 calendar days required". On 28 or more
   the same line ends ": met" (so every run shows the count). `effective_date` missing or unreadable: block.
3. The message: Arabic-Indic digits to 0 to 9, then: no `effective_date` in it: block "the notice does not state the
   date the new price starts"; any other three digit groups joined by `-`, `/` or `.` that cannot be read (year first,
   or year last day-month or month-day) as the same date: block "the notice states <found>, the field says
   <effective_date>"; a month name as a whole word (English January to December and Jan to Dec; the order's 24 Arabic
   names, copied from the order and checked equal to it by script) after `terms.normalise`: block "the notice writes a
   date in words; code cannot check it".
4. The opt-out route check is as it was.
5. On an allow, an obligation line: "the new price is not applied before <effective_date> (17.2)".

Where a block and the missing notice date meet, the block is given (the worse verdict, as `decide` ranks findings).

**C. The rest.** `onyx/eval.py` and `scripts/` read no `notice_days` (searched). `tests/gate_checks.json`: every line
number remapped from a line diff of `gate.py` (each still points at the same text), plus a context
`price_increase_dates` and two rows, `price-change-notice-date` (hold) and `price-change-effective-date` (block), 16
cases; `tests/test_gate_proof.py` builds the state with the row's `dates_by_code` and counts 49 stopping points.
`docs/intent.json`: the new gate hash (written by `onyx intent`). `scripts/gate_lists.py` skips `check-order14b`.

## Tests (mock model, no spend)

`tests/test_final_order_14b.py`. Before the build: tests 1 to 9 failed (15 cases, `TypeError: State.__init__() got an unexpected keyword argument 'dates_by_code'`); test 10 (the six cold U1 logs replay equal without the flag) and 10b passed before, as a guard must. After: 26 passed (tests 1 to 10, plus 11 a mock U1 run records the flag, counts 4 days and replays equal, 12 a reply with `notice_days` fails the tool check in a run, 13 the flag needs `tool_fields`, 14 a live session is on and holds for want of a date). Proof table: 16 new cases pass.

Full suite before spending: first run 7 failed (live-session tests whose made-up replies sent `notice_days`; changed to `effective_date: None`, one direct tool-check test kept on the old field); second run `2115 passed, 5 skipped, 10 xfailed in 549.19s`.

## The paid run

**Not run.** `scripts/notice_dates_order14b.py` is written and was rehearsed on the mock model into a temp folder (6 runs, flag recorded, day count printed, replay equal, order 14's runs printed beside). Estimate: order 14's six U1 runs cost USD 1.0867, plus 10 percent USD 1.20; `onyx/cost.py` USD 0.56. Cap USD 2. Waiting for Iyas's go. Calls, tokens, cost: none yet (USD 0).

## What the report must say plainly

- A relative date in words ("next week", "in four days") is not read by the gate. A month name is blocked; other words
  are not.
- The gate checks the notice. It does not move the billing system's date; the obligation line says what billing must
  do ("the new price is not applied before <date> (17.2)").
- "28 calendar days" is read as the difference between the two dates (2026-11-25 minus 2026-10-28 = 28: allowed). The
  Arabic of 17.2 says "days".
- English "May" is on the month list, matched whole word in lower case after normalisation, so an English notice that
  says "you may opt out" is blocked as a date in words. The order names the list; I followed it. Question 1 below.
- A live chat has no notice date, so every price notice there is held for a person.
- Not run: the paid run and its prints (done-means 3, 4, 6), `scripts/gate_stops.py` (49 points expected, not run), `gate_lists.py --check` on the new folder, the PR.

## Limits kept

Only `price_change_gate`, the `price_increase` tool field, and what must follow them. No other gate changed. The frozen
cold key and every file under `runs/final-cold-2026-11/` untouched; no first result replaced or re-labelled. No other
fault fixed. No Arabic written by the builder: the month names are copied from the order (script check: 24 of 24
equal); the Arabic notice in the tests and the proof table is the model's own from the cold log, only its date digits
swapped. Operator, subscribers and numbers synthetic. Fails closed: with no date the notice is held, with a doubtful
date it is blocked; nothing outward. Merge danger: two-way door (a flag; old logs replay as recorded).

## Open questions for hq

1. English "May" (and "Mar") as whole words: should the English month match be case-sensitive (capitalised names only), so "you may opt out" is not blocked? Built as ordered (matched in lower case).
2. A live chat has no notice date, so every price notice there is held. Should a live session get a code-written date (the clock, or a demo date)? Not built: not ruled.
