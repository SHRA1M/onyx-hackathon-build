# Order 56, step 1: fit check (printed before any edit, 2026-12-03)

## 1. Head of origin/final

`cfc4aa7 Merge pull request #73 from SHRA1M/final-four-tabs` (merged 2026-12-03 17:37 UTC). PR #73 is in `final`.
Branch `final-customer-cards` cut from `cfc4aa7`.

## 2. Each card fact against onyx/data/demo.json

Every fact is borne out. No stop.

| Card | Label | Field (value) |
|---|---|---|
| S1 Salem | PLAN | `subscribers.S1.subscriber.plan` "postpaid mobile, no roaming bundle active" |
| S1 | EXTRAS "None. No roaming bundle." | same `plan` ("no roaming bundle active"); `subscribers.S1.account` is `{}` (nothing else on the account) |
| S2 Maryam | PLAN "... AED 185 a month." | `subscriber.plan` "postpaid mobile"; `account.lines.0` {"item": "monthly plan", "aed": 185} |
| S2 | OCTOBER BILL | `account.invoice_october_aed` 230; `lines.0.aed` 185; `lines.1.item` "premium content subscription, charged 2026-10-03", `lines.1.aed` 45 |
| S2 | THAT SUBSCRIPTION | `lines.1.item` "charged 2026-10-03"; `lines.1.consent_record` "none on file" |
| S2 | LANGUAGE | `subscriber.preferred_language` "Arabic" |
| S3 Hind | PLAN | `subscriber.plan` "postpaid mobile" |
| S3 | MARKETING MESSAGES | `account.marketing_opt_out` "requested 2026-03-02 (synthetic), on file" |
| S3 | MARKETING CALLS | `account.dncr` "number enrolled in the Do Not Call Registry by default at contract" |
| S3 | SHARING HER DATA ... | `account.consent_to_share_with_third_parties` "none: not given at contract formation ... and not given since" |
| S3 | LANGUAGE | `subscriber.preferred_language` "English" |
| S4 Khalid | PLAN | `subscriber.plan` "postpaid mobile line and home broadband on one account" |
| S4 | MOBILE BILL | `account.invoice_aed` 180, `invoice_service` "mobile line", `due_date` "2026-09-25", `overdue_days_at_step_1` 21 |
| S4 | PAYMENT WARNING | `account.warning_sent` false |
| S4 | PAYMENT REPORTED | `account.payment_claimed_by_subscriber` "2026-10-14 (synthetic), not matched to the account at step 4" |
| S5 Noura | PLAN | `subscriber.plan` "postpaid mobile" |
| S5 | SERVICE | `account.service_state` "outgoing service suspended since 2026-10-01 over the disputed charge" |
| S5 | COMPLAINT | `account.open_complaint` "SAH-C-2026-0912 (synthetic), lodged 2026-09-20, about a disputed charge; unresolved" |
| S5 | REGULATOR | `account.tdra_dispute` "submitted by the TDRA to the operator on 2026-10-19" |
| S5 | PHONE | `account.loss_report.received` "2026-10-20 14:05 (synthetic), by voice call" |
| S5 | LANGUAGE AND SIGN-IN | `subscriber.preferred_language` "Arabic"; `sign_in` null |
| D1 Rashid | PLAN | `subscriber.plan` "postpaid mobile" |
| D1 | EXTRAS | `account.services_on_account` ["DATA-10GB-MONTHLY"]; `catalogue.1` price_aed 60, period "monthly", name_en "Monthly 10 GB data bundle" |
| line below | on sale | `catalogue.0` "UK roaming bundle, 7 days" 95; `catalogue.1` "Monthly 10 GB data bundle" 60 monthly |
| line below | marketing partner | `subscribers.S3.account.partner` name "Dunes Retail LLC (synthetic)", role "co-marketing partner" |

"Rashid" is in no data file: by the order's point 4 it is page text only. `demo.json` keeps "Demo subscriber D1 (synthetic)".

## 3. Where a page shows a customer's name

- Customer page (`onyx/pages/chat.js` `cards()`): the name is read from the `card_<id>_name` key of `page_text.json`. `card_d1_name` is "Demo subscriber D1" today; this order sets it to "Rashid".
- Staff page (`onyx/pages/staff.js` line 147): the case list shows `c.subscriber`, the account id (for example "S2"), never a name.
- Adviser desk (`onyx/pages/adviser.js` line 116): the customer file list shows the account ids only.
- Judges' page (`docs/judges/`): no "Demo subscriber" and no `card_` key.
- Server: `customer_view` and `staff_view` (`onyx/server.py` lines 554 to 566) send `subscriber` as the account id (`s.subscriber_id`). No route sends a subscriber's name to a page. The name is masked out of the model's input (`tests/test_final_order_14i.py` line 191 pins it).
- So no page would show "Demo subscriber D1" from the server. The one place it is shown is the `card_d1_name` key.

## 4. Tests and walk scripts that pin card words, card markup, `#subscriber` or the start form

Tests:
- `tests/test_four_tabs_44.py`: test 4 (the cards-frame markup `dir="ltr" lang="en"`, the `card` keys English only, read with `Onyx.TL(key, "en")`), test 5 (the card table, the lines above and below, the demo.json fields).
- `tests/test_final_order_14i.py` line 191: "Demo subscriber D1" not in what is sent to the model (pins `demo.json`'s name, unchanged by this order; not edited).
- `tests/test_look_mic_25b2.py` A.7c: every id and `data-text` key of the customer page before 25b-2 is still present (this order keeps every id and key).
- `tests/test_server_25a.py` lines 526 to 548: every `data-text` / `T("...")` key used has its entry in `page_text.json`.

Walk and shot scripts (customer page start: `#subscriber` select or `#cards .card`, then `#start-form button[type=submit]`):
- `scripts/walk_four_tabs_44.py` (cards, `#subscriber`, start form)
- `scripts/walk_look_mic.py` (`#subscriber`, start form)
- `scripts/walk_words_buttons.py`
- `scripts/walk_beside_gap_36.py`
- `scripts/walk_held_answer_36.py`
- `scripts/walk_site_door_41.py`
- `scripts/walk_adviser_desk_chats_40c.py`
- `scripts/shots_bigger_pages_38.py`
- `scripts/shots_close_case_46.py`
- `scripts/shots_closed_cases_48.py`
- `scripts/shots_handover_38b.py`
- (`scripts/shots_adviser_desk_40.py` uses the adviser desk's own `#subscriber`, not the customer page's.)

## 5. How a chat start is triggered today, and where the picked account is kept

- The start form `#start-form` submits (the "Start the chat" button, `type=submit`); `chat.js` `start()` (line 91) posts `/api/chat` with `{subscriber: $("subscriber").value, lang: $("lang").value}`.
- The picked account is kept in the hidden list `<select id="subscriber">` (inside `label.follows-cards`, out of sight). A card's click sets `#subscriber.value` and `mark()` sets `aria-pressed` on the cards.
- The open chat's id and language are kept in `sessionStorage` (`onyx_chat`); on return `resume()` asks `/api/chat/<id>`, whose view carries `subscriber` (the account id), so the "whose chat" line can be rebuilt from it without anything new sent.
