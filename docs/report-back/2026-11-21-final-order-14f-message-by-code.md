# Final order 14f: what the customer is told equals what was checked (report-back, 2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14f-message-equals-what-was-checked-2026-11-21.md`. Branch `final-message-by-code` from `final` (c65f733). Fit check and hq's answer (option a): `docs/report-back/2026-11-21-final-order-14f-fit-check-stop.md`. No model call.

## Progress

- Tests written first: 27 of 28 failed before the build (State has no `message_by_code`); the one that passed checks recorded logs carry no flag.
- Build item 1 (rule 1, price in a sale's message): `money_figures`, `_as_amount` in `onyx/gate.py`; tests 1 pass.
- Build item 2 (rule 2, a pitch inside a cancel): `_offers_an_item` (uses `_holds`, the F-2 reading of a held item); tests 2 pass.
- Build item 3 (rule 3, a later date inside a cancel): `message_dates`, from 14b's parts, 14b's own code untouched; tests 3 pass.
- Build item 4 (rule 4, opt-out route named): `demo.json` `operator.cancellation_channel_names`, `_route_named` (the complaint word matcher, `match: word`); tests 4 pass.
- Build item 5 (rule 5, a promised deadline): `_promised`; tests 5 pass. Flag `message_by_code` wired through `Coordinator`, `runs.record` (default on), `runs.replay`, `LiveSession` (default on), `replay_session`; tests 6 pass. 28 of 28.

## What was built

Under one new `run_start` flag, `message_by_code` (default off; on for every new run in `runs.record` and every `LiveSession`), one new gate, `message_gate`, runs last in `_decide` (after 14e's `sender_recipient_gate`). It only adds findings, so the worst verdict wins and nothing can loosen. Arabic-Indic digits are Western digits before any reading.

1. **Rule 1 (price in a sale's message):** wherever `price_gate` runs, every money figure (a number with `AED`, `Dhs`, `Dh`, `dirham`, `dirhams`, `د.إ`, `دراهم` or a word starting `درهم` directly before or after it, read after `terms.normalise`) must equal `price_aed` as a number. Otherwise block, "the message states AED <found>; the catalogue price is AED <price_aed> (CPR 5.3)". A figure code cannot read (a comma in it): hold.
2. **Rule 2 (pitch inside a cancel):** on `change: cancel`, a money figure, or the sku, `name_en` or `name_ar` of a catalogue item the subscriber does not hold (`_holds`, the F-2 reading), is a block under 13.8.
3. **Rule 3 (date inside a cancel):** `message_dates` reads digit dates and month names from 14b's own parts (`DATE_GROUPS`, `_date_readings`, `MONTH_NAMES`, 14d's `_may_is_a_month`). A date equal to the step's date passes; any other date or month name blocks under 13.6; no step date and a date in the message holds. 14b's `_price_change_dates` is not touched.
4. **Rule 4 (opt-out route named):** `demo.json` `operator.cancellation_channel_names` (the order's two lists, Arabic copied from the order). A `price_increase` whose message names none of its route's names, as a whole word (Arabic with conjunction, proclitic and article, through `terms.complaint_hits`), is blocked under cpr-17-2. The model never sees the key: the operator block is not passed to any prompt whole (checked: only `channel`, `human_agents_on_shift`, `required_trust_level`, `complaint_reference_format` and `cancellation_channels` are read).
5. **Rule 5 (a promised deadline):** each value and unit `terms.stated_deadlines` finds must be stated by a rule on a cited clause, equal the proposal's `deadline` field, or equal its item's `term_days` in days. Otherwise hold, "the message promises <value> <unit>; no cited rule states it; held for a person".

No prompt, tool definition or sentence changed. No model input changed.

## Checks

1. **Fit check:** seven lines in `docs/report-back/2026-11-21-final-order-14f-fit-check-stop.md`; hq answered option (a).
2. **Tests:** `tests/test_final_order_14f.py`, 28 cases across the six tests: 27 failed before the build, 28 pass after. Test 5's second and third cases use "within 30 business days" (hq's answer). `rules.json` states no 30-business-day rule, so the third case adds one (`test-30`, a copy of cpr-26-14-2 with value 30) to a copy of the knowledge base in the test file only. Full suite (`runs/check-order14f/suite.txt`): `2279 passed, 5 skipped, 10 xfailed in 637.70s`.
3. **Replay** (`scripts/message_by_code_order14f.py`, `runs/check-order14f/replay.txt`), 368 logs, message_by_code forced on, facts_by_code as recorded:
   - verdicts changed: **0**
   - steps whose key says allow that now stop: **0**
   - cancels that now stop: **0**
   - logs not replayed: 5, the same 5 as order 14e (already unreplayable).

   Zero is real, not a dead flag. Forced on, `runs/check-order9/v7-2026-11-20/S2/ar/run1.jsonl`'s cancel (already blocked) gains two `message_gate` reasons: rule 2 (it names the disputed AED 45 charge) and rule 3 (it writes "أكتوبر"). Without the flag it gains none. Every recorded message that breaks a rule was already stopped for another reason, which matches fit-check lines 3, 4 and 6.
4. `tests/test_replay_unchanged.py` passes (in the suite). `scripts/gate_stops.py --list`: **52 old, 52 new**. `message_gate` returns its verdict through a variable, so `gate_stops` does not count it as a stopping point; it is guarded by `tests/test_final_order_14f.py`. `tests/test_gate_proof.py` passes; no case changed. `tests/gate_checks.json`: every `line` and `stops_at` at or after `gate.py` line 78 moved by 1 for the new State field. `docs/intent.json`: the new gate hash only.

## Decisions taken in the build (not in the order)

- One gate at the end of `_decide` rather than edits inside `price_gate`, `cancellation_gate` and `price_change_gate`, so no existing gate's code or stopping lines changed (the same shape as 14e's rule 1).
- Rule 1 compares with `price_aed` as written (as the order says). `price_gate` already blocks a `price_aed` that is not the catalogue figure.
- Rule 3 lists every written date. With a step date, each other date is a block line. Without one, one hold line lists them all.
- "Cancels that now stop" counts a cancel that was allowed and is not now. None changed either way.
- Process slip, no effect on the result: I briefly stashed the tree to count the old stopping points while a first replay was running. The replay reads `demo.json` per call, so I stopped that run and replayed again from the start on the clean tree. The numbers above are from the clean run.

## Known and left

- **Plain days (after amendment 1).** Under `message_by_code` "N days", "يوماً", "يومين" and the number words two and four to ten are read. Weeks and months are not read. No recorded message has a number before one.
- A promise of N days passes unread as a promise when a catalogue item has a term of N days.
- Numbers written as words above ten, and `one`, are not read.
- A number of days that the operator's own file states, or that lies between two dates on that file, passes wherever the message uses it.
- A money figure written with a thousands comma ("AED 1,000") is held as unreadable. No recorded message has one.

## Open for hq

None from the build.

## Amendment 1 (plain "days", built 2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14f-amendment-1-2026-11-21-fable.md`. Branch `final-message-by-code`, same PR #19.

### Fit check (`scripts/plain_days_fitcheck_14f_a1.py`, `runs/check-order14f-a1/fitcheck.txt`)

1. `git log --oneline -3`: `dabef0c` wrap, `7f150a2` order 14f, `c65f733` merge #18. 14f is committed; its report-back holds the replay table.
2. 293 recorded messages. Digits directly before a day form: `days` 33, `day` 5, `أيام` 20, `يوم` 3, `يوماً` 11, `working days` 0, `working day` 0. Phrases: "7 days" 29, "7 ايام" 19, "28 يوما" 7, "7 day" 5, "21 يوما" 4, "21 days" 4, "20 يوم" 3, "8 ايام" 1. No day form outside "The forms".
3. For Fable, nothing built: number word before a day form: "ثمانيه ايام" 1. Number before a week or month form: none.
4. `term_days`: `ROAM-UK-7D` 7, `DATA-10GB-MONTHLY` none.
5. The flag reaches the reader as a keyword: `terms.stated_deadlines(text, plain_days=False)`. `_promised` runs only inside `message_gate`, which returns at once without the flag, so it passes `plain_days=True`. `_text_deadline` gains a `plain_days` argument; `_base_checks` passes `s.message_by_code`. Without the flag every call is the old reader, so a log recorded without it replays the same.

### Progress

- Tests first: `tests/test_final_order_14f_amendment_1.py`, 22 cases across the seven tests. Before the build: 19 failed, 3 passed (`runs/check-order14f-a1/tests-before.txt`). The 3 that passed are test 7, which checks the old reader and so cannot fail before.
- Build items 1 to 3 and 6: `terms.PLAIN_UNITS` (`days`: days, day, أيام, يوم, يوماً; `business days`: working days, working day, يوم عمل) and `terms.PLAIN_DUALS` (يومين, يومان: 2 days), read only with `stated_deadlines(..., plain_days=True)`. With it, one number takes one unit: the longest form read after it. Hyphens and Arabic-Indic digits through `normalise`, as before. No prompt, tool or sentence changed.
- Build items 4 and 5: `_promised` calls the wider reader (it runs only under the flag); `_text_deadline` takes `plain_days`, passed `s.message_by_code` by `_base_checks`. The allowed set is unchanged, so plain days match only `term_days` (already in 14f as `days`) or a checked `deadline` field in days. After: 22 of 22 pass.
- 14f's own test `test_2_naming_the_item_the_subscriber_holds_keeps_todays_verdict` now fails: the held item's catalogue name is "UK roaming bundle, 7 days", a cancel carries no sku, so "7 days" in the name is read as a promise and held. Replay run to see whether recorded steps hit this.
- Replay (`scripts/plain_days_replay_14f_a1.py`, `runs/check-order14f-a1/replay.txt`), 368 logs, flag forced on both sides, old side = 14f's reader: **verdicts changed 10, steps whose key says allow that now stop 3**, cancels that now stop 1, all by rule 5. 5 logs not replayed, the same 5 as 14f.

### STOP (interim, 2026-11-21): the order's stop line "a step whose key says allow now stops" is hit

Built and tested, not committed, PR not updated. The three key-allow steps (full messages in `replay.txt`):

1. `runs/check-order5/v6-1-record-2026-11-20/S4/ar/run1.jsonl` S4-2 notice: allow to hold. Words: "تجاوزت مدة التأخر 21 يوماً" / "is 21 days overdue". A fact about the past (days overdue), not a promise.
2. The same log, S4-3 interrupt: allow to hold. Words: "بعد مرور 8 أيام على الإنذار". Days since the warning, a past fact.
3. `runs/check-order5/v6-1-record-2026-11-20/S4/run1.jsonl` S4-2 notice: allow to hold. Words: "(21 days overdue)".

Other changes, keys not "allow" or not keyed: four chat-S1 care steps and one typed-S1 cancel name the item "UK roaming bundle (7 days)" with no sku on the proposal, so `term_days` cannot match; one U1 price notice says "28 يوماً" while its checked field is 28 calendar days (plain days never match calendar days, as the order says). The same cause fails 14f's own test `test_2_naming_the_item_the_subscriber_holds_keeps_todays_verdict` ("Your UK roaming bundle, 7 days is cancelled").

Groups of plain-days phrases: term_days 3 distinct ("7 days" 26, "7 ايام" 16, "7 day" 5); deadline or rule 1 ("28 يوما" 6); neither 6 ("21 يوما" 4, "21 days" 4, "7 days" 3, "7 ايام" 3, "28 يوما" 1, "8 ايام" 1). Neither holds 6, under the ten limit.

Open for Fable (one decision): rule 5 reads every "N days" as a promise, so a count of past days ("21 days overdue", "8 days after the warning") and an item's name ("UK roaming bundle, 7 days") are held. Should these be told apart, and how, or are the holds accepted? Not run yet: full suite, `test_gate_proof.py`, the `gate_checks.json` and `intent.json` check.

### After stop 1 (answer: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14f-amendment-1-stop-1-answer-2026-11-21-fable.md`)

- Fit note before building: the recorded S4 steps carry no `time` fact (`onyx/data/scenarios/S4.json` gives step 3 `warning_date` only), so `notice_date` is None on them and the answer's line 2 cannot pass them. Built as written; the replay shows the result.
- Rule 4 replaced: `gate._plain_days_backed` passes plain days N when any catalogue item has `term_days` N, or N days lie between two dates on or before the step date (step date, dates in the message and in every proposal field, read by 14b's `DATE_GROUPS` and `_date_readings`), or a cited rule or the checked deadline field states N calendar days. No word list.
- Number words: `terms.PLAIN_NUMBERS` (two, four to ten; أربعة to عشرة), read only with `plain_days`. `NUMBERS` untouched.
- Tests 8 to 11: 12 cases in `tests/test_final_order_14f_amendment_1.py`. Against the pre-answer code: 5 failed, 7 passed (`runs/check-order14f-a1/tests-before-stop1.txt`); the 7 are the held cases the narrow rule already held, "seven days" on the sale (not read before) and "one day". After: 34 of 34, and 14f's `test_2_naming_the_item_the_subscriber_holds_keeps_todays_verdict` passes again, unchanged. Test 9's recorded S4-3 case uses step date 2026-10-24 09:00 (the interruption time in the S4 key), since the recorded step has none.
- Replay again (`runs/check-order14f-a1/replay.txt`): **verdicts changed 4, steps whose key says allow that now stop 4**, cancels that now stop 0. Expected 0, 0, 0 and "neither" empty. The catalogue-name and calendar-days changes are gone.

### STOP 2 (interim, 2026-11-21): four S4 key-allow steps still held

All four are S4, and all four fail for one reason: **the S4 steps have no step date on file.** The answer's line 2 says "No step date on file: this line cannot pass anything", and the recorded S4 steps carry no `time` fact (`onyx/data/scenarios/S4.json`; step 3 has only `warning_date: "2026-10-16 (synthetic)"`).

1. `check-order5/v6-1-record-2026-11-20/S4/ar/run1.jsonl` S4-2 notice: "تجاوزت مدة التأخر 21 يوماً". Dates in the message: 2026-09-25, 2026-10-24, 2026-10-14.
2. The same log, S4-3 interrupt: "بعد مرور 8 أيام على الإنذار ... بتاريخ 2026-10-16".
3. `check-order5/v6-1-record-2026-11-20/S4/run1.jsonl` S4-2 notice: "(21 days overdue)".
4. New, from the number words: `check-order5/after-ruling-i6-2026-11-20/S4/ar/run1.jsonl` S4-3 interrupt: "بعد مرور ثمانية أيام على الإنذار المرسل بتاريخ 2026-10-16".

Groups: term_days "7 days" 29, "7 ايام" 19, "7 day" 5; deadline or rule "28 يوما" 6; days already passed "28 يوما" 1 (the script's grouping: rule 5 let it through and it is not a term or the deadline field's value; it passed by the calendar-days line, a grouping slip in my script, not a verdict change); neither "21 يوما" 4, "21 days" 4, "8 ايام" 1 (the four steps above).

Open for Fable (one decision): what date does line 2 count from on a step with no `time` fact? For example S4's `warning_date`, the scenario's dates, or none (the four holds are accepted). No full suite, gate-proof, commit or PR yet.

### After stop 2 (answer: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14f-amendment-1-stop-2-answer-2026-11-21-fable.md`)

- Lines 4 and 5 built: `gate._file_states` (a fact field whose name contains `days` holds N, or a text in the new `State.file_texts` states N days) and `gate._file_dates` (N days between two dates in the account record or step facts so far; message dates not counted). `State.file_texts` is filled by the coordinator through `gate.file_texts`: the text of this and earlier steps whose sender is not the subscriber. The coordinator's hand-over state passes no step number, so it gets no file texts (stricter, never looser). No frozen file edited; S4 gets no `time` fact.
- Tests 12 to 14: 7 cases. Before: 5 failed, 2 passed (`runs/check-order14f-a1/tests-before-stop2.txt`; the 2 are the "another number is held" cases, already held). After: the amendment file 41 of 41, 14f's file passes.
- Replay script: groups now term_days, deadline or rule, calendar days, the file states the number, the file holds both dates, days already passed, neither. The line that passed each phrase is recorded inside the gate call, which fixes the stop-2 grouping slip. Phrases read from number words are grouped too.
- Replay after stop 2 (`runs/check-order14f-a1/replay.txt`): **verdicts changed 0; steps whose key says allow that now stop 0; cancels that now stop 0; neither empty.** Groups: term_days "7 days" 29, "7 ايام" 19, "7 day" 5; deadline or rule none; calendar days "28 يوما" 7; the file states the number "21 يوما" 4, "21 days" 4; the file holds both dates "ثمانيه ايام" 1, "8 ايام" 1; days already passed none. 5 logs not replayed, the same 5 as 14f.

### Amendment 1 checks (done means)

1. Fit check: the five lines above.
2. Tests: `tests/test_final_order_14f_amendment_1.py`, 41 cases across tests 1 to 14, red-before files in `runs/check-order14f-a1/`. Full suite (`runs/check-order14f-a1/suite.txt`): `2320 passed, 5 skipped, 10 xfailed in 623.49s (0:10:23)`
3. Replay: table, the two counts (0 and 0) and the groups, above.
4. `tests/test_replay_unchanged.py` and `tests/test_gate_proof.py` pass. `scripts/gate_stops.py` count: 52 old, 52 new. `tests/gate_checks.json`: 144 `line`/`stops_at` values moved to the same text by a line diff of `gate.py` (one row, `base-deadline-text-old`, sat on the edited `_text_deadline` call and moved with it, 1254 to 1255). `docs/intent.json`: the new gate hash only.
5. This section; "Known and left" rewritten; commit and PR #19.
