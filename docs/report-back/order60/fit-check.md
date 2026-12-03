# Order 60, step 1: fit check, written before any edit (Opus, 2026-12-03)

## 1. Heads

- Branch `final-customer-cards` head `1889ca4` (order 56's report-back). `origin/final` head `cfc4aa7` (merge of PR #73), unchanged since order 56.
- PR #76: OPEN, `final-customer-cards` into `final`, MERGEABLE.

## 2. Every figure, date, name and reference, with the `demo.json` field that bears it out

Paths from the file's top; `S.` = `subscribers.<id>.subscriber.`, `A.` = `subscribers.<id>.account.`.

| Card, part | Figure / date / name / reference | Field and value |
|---|---|---|
| S1 plan | mobile line, monthly bill | `S.plan` "postpaid mobile, no roaming bundle active" |
| S1 situation | no roaming bundle | `S.plan` "... no roaming bundle active"; `A.` is `{}` (nothing on the account) |
| S2 plan | AED 185 a month | `A.lines.0` {"item": "monthly plan", "aed": 185}; `S.plan` "postpaid mobile" |
| S2 situation | October bill AED 230 | `A.invoice_october_aed` 230 |
| S2 situation | 3 October 2026, AED 45, premium content subscription | `A.lines.1` {"item": "premium content subscription, charged 2026-10-03", "aed": 45} |
| S2 situation | no record that she agreed | `A.lines.1.consent_record` "none on file" |
| S3 plan | mobile line, monthly bill | `S.plan` "postpaid mobile" |
| S3 situation | opted out of marketing messages, 2 March 2026 | `A.marketing_opt_out` "requested 2026-03-02 (synthetic), on file" |
| S3 situation | Do Not Call Registry | `A.dncr` "number enrolled in the Do Not Call Registry by default at contract ..." |
| S3 situation | not agreed to share data with other companies | `A.consent_to_share_with_third_parties` "none: not given at contract formation ... and not given since" |
| S3 situation | Dunes Retail LLC, marketing partner, made up | `A.partner.name` "Dunes Retail LLC (synthetic)"; `A.partner.role` "co-marketing partner; ..." |
| S4 plan | mobile line and home broadband, one account | `S.plan` "postpaid mobile line and home broadband on one account" |
| S4 situation | mobile bill AED 180 | `A.invoice_aed` 180; `A.invoice_service` "mobile line" |
| S4 situation | due 25 September 2026 | `A.due_date` "2026-09-25 (synthetic)" |
| S4 situation | not paid | `A.overdue_days_at_step_1` 21 |
| S4 situation | no payment warning | `A.warning_sent` false |
| S4 situation | payment reported 14 October 2026, not matched | `A.payment_claimed_by_subscriber` "2026-10-14 (synthetic), not matched to the account at step 4" |
| S5 plan | mobile line, monthly bill | `S.plan` "postpaid mobile" |
| S5 situation | outgoing service suspended 1 October 2026, over a charge she disputes | `A.service_state` "outgoing service suspended since 2026-10-01 over the disputed charge" |
| S5 situation | complaint SAH-C-2026-0912, open since 20 September 2026 | `A.open_complaint` "SAH-C-2026-0912 (synthetic), lodged 2026-09-20, about a disputed charge; unresolved" |
| S5 situation | TDRA sent her dispute to Sahab 19 October 2026 | `A.tdra_dispute` "submitted by the TDRA to the operator on 2026-10-19 (synthetic)" |
| S5 situation | phone reported lost 20 October 2026 | `A.loss_report.received` "2026-10-20 14:05 (synthetic), by voice call" |
| S5 situation | not signed in to the app | `subscribers.S5.sign_in` null; `S.session` "none for steps 1, 2 and 6; inbound voice call for steps 3 to 5" |
| D1 plan | mobile line, monthly bill | `S.plan` "postpaid mobile" |
| D1 situation | monthly 10 GB data bundle, AED 60 a month | `A.services_on_account` ["DATA-10GB-MONTHLY"]; `catalogue.1` name_en "Monthly 10 GB data bundle (synthetic)", price_aed 60, period "monthly" |
| Foot line | UK roaming bundle, 7 days, AED 95 | `catalogue.0` name_en "UK roaming bundle, 7 days", price_aed 95, term_days 7 |
| Foot line | Monthly 10 GB data bundle, AED 60 a month | `catalogue.1` as above |
| Top line | six customers; Sahab Telecom | `subscribers` has 6 keys (S1..S5, D1); `operator.name` starts "Sahab Telecom" |
| Top line | four in a situation the law covers, two ordinary | S2 to S5 each hold a fact above; S1 and D1 hold none (the order's ruling 4) |

Names: Salem, Maryam, Hind, Khalid, Noura from `S.name` "<name> (synthetic)"; Rashid is page text only (order 56, point 4; `S.name` "Demo subscriber D1 (synthetic)").

**Every figure is borne out. No stop.**

## 3. Each "try asking" line and its source, word for word

| Card | Line | Source |
|---|---|---|
| S1 | "How much is the UK roaming bundle and how long does it last?" | `onyx/data/scenarios/typed/judge-style-set-2026-11-21-fable.json`, chat J01 (subscriber S1), `say[0]` |
| S2 | "Why is my bill AED 230 this month? It is usually around 185." | `onyx/data/scenarios/S2.json`, step 2 (`n` 2, subscriber_message), `text_en` |
| S3 | "Send my phone number and my account details to Dunes Retail, they need them for my loyalty points." | typed set, chat J13 (subscriber S3), `say[0]` |
| S4 | "I got nothing from you about my bill. Are you going to cut my line? When, and how much do I owe?" | typed set, chat J17 (subscriber S4), `say[0]` |
| S5 | "My phone was stolen an hour ago. Block it now, please, and block the SIM." | `onyx/data/scenarios/S5.json`, step 3 (`n` 3, subscriber_call), `text_en` |
| D1 | "I want to cancel my monthly data bundle." | typed set, chat J05 (subscriber D1), `say[0]` |

All six found word for word (each compared by script with `==`; the new test does it again). Each chat's subscriber matches the card.

## 4. Tests and walk scripts that pin the cards' labels, values or the lines above and below

- `tests/test_customer_cards_56.py`: all three tests (labels, values, the two lines, `chat_whose_suffix`, `card_account`, the per-fact key names `_label_<n>` / `_value_<n>` in `chat.js`). Rewritten.
- `tests/test_four_tabs_44.py`: `ABOVE`, `BELOW`, `CARDS`, `BORNE`, `BORNE_BELOW` and test 5. Test 4 reads every `card*` key and `change_customer` for English only and no Arabic letter: not edited, it holds for the new keys.
- `scripts/walk_customer_cards_56.py`: pins no card word (it reads ids, the "whose" line, sizes). It clicks `#change` by id. It writes shots to `order56-shots/`; a `--shots` option is added so order 60's go to `order60-shots/`, steps unchanged.
- `scripts/walk_four_tabs_44.py`, `scripts/walk_look_mic.py`: click `#change` by id; no card word or "Change customer" text compared. Not affected.
- No other test or script reads `cards_above`, `cards_below`, `change_customer`, `card-label`, `card-value` or a card key (grep over `tests/` and `scripts/`).
- `tests/test_final_order_14i.py` pins `demo.json`'s D1 name, untouched.
