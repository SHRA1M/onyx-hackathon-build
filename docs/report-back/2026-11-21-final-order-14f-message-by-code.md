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

- **Plain "N days" is not read by the deadline check, in English or Arabic** (hq, option a). `terms.stated_deadlines` reads only `business days`, `business day`, `calendar days`, `hours`, `أيام عمل` and one Arabic dual. So "within 30 days", "valid for 7 days" and "لمدة 7 أيام" pass rule 5 unread, and rule 5's `term_days` branch cannot fire on today's unit list.
- A money figure written with a thousands comma ("AED 1,000") is held as unreadable. No recorded message has one.

## Open for hq

None from the build.
