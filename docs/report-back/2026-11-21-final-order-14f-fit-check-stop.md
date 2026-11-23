# Final order 14f: fit check stop (interim, 2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14f-message-equals-what-was-checked-2026-11-21.md`.
Branch `final-message-by-code`, cut from `final` at c65f733. **No code changed, nothing committed, no model call.**

## Fit check (seven lines)

1. Branch `final-message-by-code`. `git log --oneline -3`: `c65f733 Merge pull request #18 from SHRA1M/final-facts-by-code`, `c46f371 Final order 14e amendment 1 ...`, `8c6d9c2 Wrap 2026-11-21 ...`. 14e's merge is in it.
2. Every care verb carries `message` (`onyx/tools.py:28`, `CARE_FIELDS`). The live session shows it on an allowed act at `onyx/live.py:309` (`_carry_out`: `return self._say(str(proposal.args.get("message", "")), actor="care", ...)`) and on an allowed cancel that withdrew a waiting sale at `onyx/live.py:270`. The audit's `live.py:345` has moved; same code.
3. Money in recorded messages (94 allowed `propose_sale`, 26 `propose_change` cancels): `AED 45`, `AED 45,`, `AED 95.` (mark before); `95 درهم`, `45 درهماً`, `95 درهماً`, `95 درهمًا`, `درهماً إماراتياً` (mark after, all starting with `درهم`). No other mark (no USD, $, riyal, fils). All in rule 1's list.
4. Allowed `price_increase` notices: 3. Two Arabic name the route as `عبر تطبيق سحاب` (route `app`); one English as `through the Sahab app` (route `app`). All in rule 4's list.
5. 14b's date reader is not one function: it is inline in `_price_change_dates` (`onyx/gate.py:591`), built from module-level parts that work on any text: `ARABIC_INDIC_DIGITS`, `DATE_GROUPS`, `_date_readings`, `_may_is_a_month` (order 14d), `MONTH_NAMES`. Plan: lift those lines into one helper used by both gates, with no change to 14b's behaviour.
6. Proposals with a message where `terms.stated_deadlines` finds a value and unit: **18**. Grouped: stated by a rule on a cited clause 18; equal to `term_days` 0; neither 0. No "neither" to print.
7. After the gate blocks a cancel in the live session (`onyx/live.py:277-279`): a `block` case is opened for staff, and the subscriber sees "This cannot be done under the rules that bind us. A member of staff can explain: {why}" (`live_text.json` `blocked`). The chat stays open: the subscriber's next message goes to the model again, which can propose the cancel again; a person on shift can answer with `staff_reply`. A block cannot be released (`release`, line 428). So the subscriber is not left with no person.

Also checked, for the replay stop: of 26 recorded cancels, 15 were allowed and none of the 15 has a money figure or a date in its message. The 7 that do (S2's disputed AED 45 charge of 2026-10-03) were already blocked.

## Why I stopped

**`terms.stated_deadlines` does not read plain "days".** Its units (`onyx/terms.py`, `UNITS`) are `business days`, `business day`, `calendar days`, `hours`, plus `أيام عمل` and one Arabic dual. Run on the order's test texts:

- `valid for 7 days` -> nothing found
- `لمدة 7 أيام` -> nothing found
- `within 30 business days` -> `('30', 'business days')`

So test 5's "we will reply within 30 days" finds no value, and rule 5 cannot hold it. The test fails as written. Making it pass needs `days` (and an Arabic form) added to the unit list, and the order allows no new words. The same gap means rule 5's `term_days` branch never fires today: a sale message's "7 days" is not read at all, which is why line 6 shows 0 in that group.

## Question for hq (one)

Which way?

- **(a) Recommended:** keep the unit list. Test 5's second and third cases use "within 30 business days" (read today) instead of "within 30 days". Rule 5 is built as written; plain "N days" stays unread, and that is said in the report-back as known and left.
- **(b)** Add `days` to the unit list, with the Arabic form Fable writes (I write no Arabic). This widens rule 5: every "7 days" in a sale message is then read, matched to `term_days`, and must be replayed.

Nothing else in the fit check differs from the order. Everything after the fit check waits for this answer.
