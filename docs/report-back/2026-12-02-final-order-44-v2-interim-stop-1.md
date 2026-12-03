# Report-back, interim: final order 44 v2, stop 1 (Opus, 2026-12-02)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-44-v2-four-tabs-account-cards-2026-12-02.md`. Worktree `D:\Projects\engineering\onyx-pages`, branch `final-four-tabs`, cut from `origin/final` `ef42e7c`. **Interim: stopped at fit check 6. No file of the product was edited.** The only new file besides this one is `docs/report-back/order44v2/measure_fit8.py` (fit check 8's measuring script).

**Run:** fit checks 1 to 8. **Not run:** steps 2 to 6, the new tests, the walk, the shots, the replay, the suite, the push, the PR.

## The stop

Fit check 6: one card sentence is not borne out by `onyx/data/demo.json` in a date and a word. The order says: stop and ask, do not reword.

| Card | The order's sentence | What `demo.json` says (`subscribers.S5.account`) |
|---|---|---|
| S5 Noura | "Took the dispute to TDRA on 19 October 2026." | `"tdra_dispute": "submitted by the TDRA to the operator on 2026-10-19 (synthetic)"` |

On 19 October the TDRA passed the dispute to Sahab. The file does not say when Noura took it to the TDRA. The scenario says the same (`onyx/data/scenarios/S5.json` line 32: "The TDRA submits Consumer Dispute D-2026-0310 (synthetic) to Sahab: complaint SAH-C-2026-0912 remains unresolved."; line 34: `"submitted": "2026-10-19 (synthetic)"`). The helper's facts table shortened it to `tdra_dispute 2026-10-19`.

One more, near the line, for the same answer (not a stop on its own; listed so one ruling covers both):

| Card | The order's sentence | What the file says |
|---|---|---|
| S5 Noura | "Prefers Arabic. Contacts Sahab by voice call, not signed in to the app." | `"preferred_language": "Arabic"`; `"sign_in": null`; `"session": "none for steps 1, 2 and 6; inbound voice call for steps 3 to 5"`. The voice call is in the file for steps 3 to 5 only. In the live app the customer always types in the app chat. |

## Questions for hq

1. S5's TDRA line: which words replace "Took the dispute to TDRA on 19 October 2026."? (A sentence the file bears out would be, for example, "The TDRA passed her dispute to Sahab on 19 October 2026." That is the builder's reading, not a ruling.)
2. S5's last line: keep "Contacts Sahab by voice call, not signed in to the app." as written, or change it?

## The eight fit check prints

**1. Head and merges.** `origin/final` `ef42e7ce07cf099df7f71be2c67dc64f03400422`. In it, by merge commit: #63 `68f487c`, #64 `715f912` (order 47), #69 `7d1c87a` (order 48), #70 `ef42e7c` (order 41 v2), #66 `e6e2d4d` (judges' page; order 49's commit `fa4b986` is an ancestor of `final`). All present.

**2. `docs/judges/`.** `data.js`, `index.html`, `judges.css`, `judges.js`. `index.html` names `judges.css` (`<link rel="stylesheet" href="judges.css">`), `data.js` and `judges.js` (`<script src=...>`), all relative. Found on the way: `judges.css` loads its fonts from `../site/fonts/*.woff2`. Served at `/judges/`, that is `/site/fonts/...`, which the server does not serve. The order's fixed entries cover only the files `index.html` loads, so served from `/judges/` the page would fall back to the browser's own font (from disk it is unchanged). Not a stop; hq's call whether the fonts get entries too.

**3. `STATIC` and the door.** `onyx/server.py` line 54: `/`, `/staff`, `/adviser`, `/static/page.css`, `/static/common.js`, `/static/chat.js`, `/static/staff.js`, `/static/adviser.js`, and the seven fonts as fixed entries `../../docs/site/fonts/<name>.woff2`. In `_handle`, `self._door(...)` (order 41 v2) is called before the `if path in STATIC` lookup. Yes. A redirect needs a `Location` header, which `_handle`'s return does not carry today; the builder's plan is one small exception caught in `__call__`, as `DoorClosed` is.

**4. Generator.** `scripts/build_judges_42.py`: `INDEX` (line 1412) holds the page's HTML, with `<header class="banner">` at line 1421; `CSS` at line 1434 (`.banner` at 1445); written by `build()` at lines 1405 and 1406. The bar would go into `INDEX` and `CSS`. The page's quotes of `onyx/server.py` (lines 44 and 130 to 133) will move when the `STATIC` table grows: order 55's rule applies.

**5. Tests and walks that pin what this order touches.**
- The customer page's `<select id="subscriber">`, used with `select_option`: `scripts/shots_adviser_desk_40.py`, `shots_bigger_pages_38.py`, `shots_close_case_46.py`, `shots_closed_cases_48.py`, `shots_handover_38b.py`, `walk_adviser_desk_chats_40c.py`, `walk_beside_gap_36.py`, `walk_held_answer_36.py`, `walk_look_mic.py`, `walk_site_door_41.py`, `walk_words_buttons.py`. No test file uses it. So the select stays, kept usable by a script (hidden from sight, not `display: none`), and the cards follow it.
- `STATIC` routes: `tests/test_adviser_desk_40.py`, `tests/test_look_mic_25b2.py` (counts the font entries; tries `/static/fonts/../page.css` and others for 404), `tests/test_server_25a.py` (the route list), `tests/test_site_passcode_41.py`.
- The bytes of `docs/judges/`: `tests/test_judges_42.py`, and the generator itself.
- The top of a live page: no test pins it.

**6. The cards against `demo.json`.** Every sentence but the two above is borne out:

| Card | Sentence | Field(s) and value |
|---|---|---|
| S1 | Mobile line, paid by monthly bill. / No roaming bundle active. | `plan`: "postpaid mobile, no roaming bundle active" |
| S2 | Mobile line, paid by monthly bill. | `plan`: "postpaid mobile" |
| S2 | October bill: AED 230. Her usual bill: AED 185. | `invoice_october_aed` 230; `usual_invoice_aed` 185 |
| S2 | The extra AED 45 is a premium content subscription charged on 3 October 2026. No consent is on record for it. | `lines[1]`: "premium content subscription, charged 2026-10-03", `aed` 45, `consent_record` "none on file" |
| S2 | Prefers Arabic. | `preferred_language` "Arabic" |
| S3 | Mobile line, paid by monthly bill. | `plan` "postpaid mobile" |
| S3 | Asked to stop marketing messages on 2 March 2026. | `marketing_opt_out`: "requested 2026-03-02 (synthetic), on file" |
| S3 | Has given no consent to share her data with other companies. | `consent_to_share_with_third_parties`: "none: not given at contract formation ... and not given since" |
| S3 | Sahab has a marketing partner, Dunes Retail LLC (made up). | `partner.name` "Dunes Retail LLC (synthetic)", `role` "co-marketing partner; ..." |
| S3 | Prefers English. | `preferred_language` "English" |
| S4 | One account: a mobile line and home broadband. | `plan`: "postpaid mobile line and home broadband on one account" |
| S4 | Mobile bill: AED 180, due 25 September 2026, not paid. | `invoice_aed` 180, `invoice_service` "mobile line", `due_date` "2026-09-25", `overdue_days_at_step_1` 21 |
| S4 | No warning has been sent to him. | `warning_sent` false |
| S4 | He says he paid on 14 October 2026. The payment is not matched. | `payment_claimed_by_subscriber`: "2026-10-14 (synthetic), not matched to the account at step 4" |
| S5 | Mobile line, paid by monthly bill. Outgoing service suspended since 1 October 2026. | `plan` "postpaid mobile"; `service_state`: "outgoing service suspended since 2026-10-01 ..." |
| S5 | Open complaint SAH-C-2026-0912 about a disputed charge. | `open_complaint`: "SAH-C-2026-0912 (synthetic), lodged 2026-09-20, about a disputed charge; unresolved" |
| S5 | **Took the dispute to TDRA on 19 October 2026.** | **not borne out** (above) |
| S5 | Reported her phone lost on 20 October 2026. | `loss_report.received`: "2026-10-20 14:05 (synthetic), by voice call" |
| S5 | Prefers Arabic. Contacts Sahab by voice call, not signed in to the app. | **question 2** (above) |
| D1 | Mobile line, paid by monthly bill. | `plan` "postpaid mobile" |
| D1 | Has the monthly 10 GB data bundle, AED 60 a month. | `services_on_account` ["DATA-10GB-MONTHLY"]; `catalogue` DATA-10GB-MONTHLY `price_aed` 60, `period` "monthly" |
| below | UK roaming bundle, 7 days, AED 95. Monthly 10 GB data bundle, AED 60 a month. | `catalogue` ROAM-UK-7D "UK roaming bundle, 7 days", `price_aed` 95; DATA-10GB-MONTHLY 60, monthly |
| above | "Sahab Telecom is a made-up telecom operator." | `operator.name` "Sahab Telecom (synthetic)" |

Names: S1 "Salem (synthetic)", S2 "Maryam (synthetic)", S3 "Hind (synthetic)", S4 "Khalid (synthetic)", S5 "Noura (synthetic)", D1 "Demo subscriber D1 (synthetic)".

Where the cards' words go: `page_text.json` is read by the browser only (`/page_text.json`); no code path sends it to a model.

**7. `GET /api/chat/<id>`.** `onyx/server.py` lines 721 to 726: the chat is found by id and its `owner` compared in constant time with the `onyx_visitor` cookie; else 404. The reply is `customer_view` (line 537): `lines`, `names`, `code`, `busy`, `closed`, `closing_line`, `max_chars`, `lang`, `subscriber`, `needs`, `with_staff`. So it carries the chat's language and its account. The `onyx_visitor` cookie has no `Max-Age`: it lives for the browser session, so a change of tab keeps it. The page learns of a staff reply by its own poll, every 1.5 s (`chat.js` `setInterval(poll, 1500)`). Fit check 7 passes.

**8. The thread at 1366 x 768 today** (`measure_fit8.py`, on the mock, S2 English, signed in as H-01):

```
staff: {"element": "#staff-lines", "height_px": 256, "floor_6rem_px": 120, "page_height": 768, "window_height": 768, "sideways_px": 0}
adviser: {"element": "#thread", "height_px": 202, "floor_6rem_px": 120, "page_height": 768, "window_height": 768, "sideways_px": 0}
```

The bar may take up to about 80 px on `/adviser` before the thread reaches its floor.

## Who answered

Stop 1: not answered yet. It waits for hq (Fable).

## When answered

The next session builds from step 2 on this branch, with the ruling's words for S5. Fit checks 1 to 8 stand unless `final` moves.
