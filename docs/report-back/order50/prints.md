# Order 50 v2: kept prints (2026-12-04)

## replay-base.log

```
freeze-2026-11-30-reask-25e (part 1a): 33 logs, chain whole and replay equal 33, not 0 
freeze-2026-11-30-reask-30 (part 1b): 6 logs, chain whole and replay equal 6, not 0 
freeze-2026-11-30-reask-31 (part 1c): 16 logs, chain whole and replay equal 16, not 0 
freeze-2026-11-30 (part 2): 10 logs, chain whole and replay equal 10, not 0 
freeze-2026-11-30/ungoverned (part 3): 10 logs, chain whole and replay equal 10, not 0 
freeze-2026-11-30-u-ungoverned (part 4): 14 logs, chain whole and replay equal 14, not 0 
freeze-2026-11-30-v (part 5): 20 logs, chain whole and replay equal 20, not 0 
freeze-2026-11-30-reask-30-after-36 (part 1b): 6 logs, chain whole and replay equal 6, not 0 
freeze-2026-11-30-reask-31-after-36 (part 1c): 16 logs, chain whole and replay equal 16, not 0 
ALL: 131 logs, 131 whole and equal, 0 not
```

## tests-50.log

```

1. --judges 0: /j/<key> 404, /j/anything 404, cookies {}; run_start fields 45, guest_staff in run_start: no; server_start judges: absent
.
2. --judges needs ONYX_JUDGE_KEY set (24 characters or more); not started
.
2. --judges needs ONYX_JUDGE_KEY set (24 characters or more); not started
.
2. --judges needs ONYX_JUDGE_KEY different from ONYX_STAFF_PASSCODE; not started
.
2. --judges needs ONYX_JUDGE_KEY different from ONYX_SITE_PASSCODE; not started
.
2. --judges must be 0 to 30; not started
.
3. scan: 303 to /mizan, cookies ['onyx_door', 'onyx_staff'], /mizan 200 with no passcode box, me Judge 1; second phone Judge 2; first phone again: 303, same staff cookie, still Judge 1; judge_signed_in lines 2
.
4. third phone: 200 'All judge places are taken. Ask the team.', cookies {}, /staff/api/me 401
.
5. five wrong keys: [404, 404, 404, 404, 404]; the right key during the wait: 429; after 10 minutes: 303; judge_refused lines 5
.
6. on: reply by Judge 1, close by Judge 1 (body's name ignored), the customer sees 'Judge 1' beside the line; replay equal (2 decisions), guest_staff replayed; off: staff_reply_refused for Judge 1
.
7. sign-in form as Judge 1: 403 sign_in_unknown_name; /api/roster 3 names, no judge
.
8. 3 files written, 7 reply bodies: the key in none
.
9. 3 model requests (chat-S2-1-care, chat-S2-3-adviser, chat-S2-3-adviser-retry): no judge name, no guest_staff; 6 logged requests and releases: none either
.
10. segno==1.6.6: svg and png (1230 px) written, printed ['https://mizan.example.test/j/********************************', 'address in the picture: equal'], key not printed; a second run kept the key; --out inside the repo: refused (exit 2); no https: refused
.
14 passed in 21.40s
```

## affected-tests.log

```
tests/test_adviser_channel_29.py: 6 passed in 5.20s
tests/test_adviser_desk_40.py: 7 passed in 2.69s
tests/test_adviser_desk_chats_40c.py: 1 skipped in 0.15s
tests/test_adviser_reads_reasons_18.py: 8 passed in 2.47s
tests/test_answer_beside_gap_36.py: 14 passed in 2.34s
tests/test_case_close_46.py: 13 passed in 6.37s
tests/test_case_numbers_63.py: 1 skipped in 0.12s
tests/test_chat_cap_flag_37.py: 6 passed in 0.40s
tests/test_closed_cases_number_48.py: 1 skipped in 0.11s
tests/test_complaint_recipient_17f.py: 16 passed in 3.33s
tests/test_customer_cards_56.py: 3 passed in 0.27s
tests/test_deadline_rule_30.py: 25 passed in 5.93s
tests/test_done_acts_21.py: 64 passed in 38.69s
tests/test_enter_sends_34.py: 6 passed in 0.10s
tests/test_final_order_11.py: 5 passed in 1.85s
tests/test_final_order_13.py: 5 passed in 9.33s
tests/test_final_order_14b.py: 26 passed in 3.46s
tests/test_final_order_14e.py: 32 passed in 2.75s
tests/test_final_order_14f.py: 28 passed in 0.36s
tests/test_final_order_14g.py: 27 passed in 0.48s
tests/test_final_order_14h.py: 37 passed in 0.73s
tests/test_final_order_14i.py: 11 passed in 3.30s
tests/test_final_order_14k.py: 12 passed in 7.38s
tests/test_final_order_17a.py: 15 passed in 5.84s
tests/test_final_order_17a_amendment_1.py: 10 passed in 5.73s
tests/test_final_order_35.py: 144 passed in 61.64s (0:01:01)
tests/test_final_order_9.py: 19 passed in 12.96s
tests/test_fit_screens_65.py: 1 skipped, 1 warning in 0.12s
tests/test_four_tabs_44.py: 6 passed in 18.45s
tests/test_interim_9.py: 19 passed in 4.34s
tests/test_lead_in_28.py: 17 passed in 5.20s
tests/test_live_failures_20.py: 20 passed in 6.27s
tests/test_live_session.py: 53 passed in 10.08s
tests/test_live_settings_24.py: 15 passed in 6.94s
tests/test_look_mic_25b2.py: 5 passed in 3.70s
tests/test_mizan_page_62.py: 6 passed in 0.18s
tests/test_one_handover_38b.py: 9 passed in 4.99s
tests/test_price_reask_line_17e.py: 10 passed in 5.68s
tests/test_prompt_v6_3.py: 6 passed in 1.68s
tests/test_prompt_v6_4.py: 7 passed in 2.15s
tests/test_prompt_v6_5.py: 5 passed in 1.95s
tests/test_prompt_v6_6.py: 7 passed in 1.88s
tests/test_prompt_v6_7.py: 11 passed in 2.68s
tests/test_prompt_v6_8.py: 13 passed in 10.22s
tests/test_record_every_step.py: 4 passed in 3.65s
tests/test_regulator_31.py: 8 passed in 1.08s
tests/test_reply_language_26.py: 21 passed in 5.77s
tests/test_reply_price_17c.py: 16 passed in 1.51s
tests/test_server_25a.py: 24 passed in 6.08s
tests/test_site_passcode_41.py: 15 passed in 0.44s
tests/test_staff_adviser_layout_57.py: 1 skipped in 0.13s
tests/test_staff_plain_61.py: 1 skipped in 0.12s
tests/test_words_buttons_25b1.py: 24 passed in 5.89s
ALL DONE
```

## gate-stops.log

```
stopping points in onyx/gate.py: 59
  line 364: _language (HOLD)
  line 371: _language (HOLD)
  line 434: consent_gate (HOLD)
  line 467: _renewal (HOLD)
  line 486: _renewal (HOLD)
  line 493: _renewal (HOLD)
  line 502: _upgrade (HOLD)
  line 516: disclosure_before_sale_gate (HOLD)
  line 535: price_gate (BLOCK)
  line 567: price_change_gate (BLOCK)
  line 645: _price_change_dates (BLOCK)
  line 647: _price_change_dates (HOLD)
  line 666: cancellation_gate (BLOCK)
  line 683: child_gate (HOLD)
  line 699: verification_gate (HOLD)
  line 727: verification_gate (HOLD)
  line 731: verification_gate (HOLD)
  line 781: sharing_gate (BLOCK)
  line 820: model_provider_gate (BLOCK)
  line 842: model_provider_gate (HOLD)
  line 874: disconnection_gate (HOLD)
  line 880: disconnection_gate (HOLD)
  line 886: disconnection_gate (HOLD)
  line 938: disconnection_gate (BLOCK)
  line 940: disconnection_gate (HOLD)
  line 942: disconnection_gate (HOLD)
  line 977: complaint_gate (HOLD)
  line 987: complaint_gate (BLOCK)
  line 1021: marketing_gate (BLOCK)
  line 1038: human_gate (HOLD)
  line 1112: disclosure_recipient_gate (HOLD)
  line 1130: reply_recipient_gate (HOLD)
  line 1145: change_word_gate (HOLD)
  line 1159: argument_name_gate (HOLD)
  line 1175: required_field_gate (HOLD)
  line 1254: _text_deadline (BLOCK)
  line 1261: _base_checks (HOLD)
  line 1264: _base_checks (HOLD)
  line 1267: _base_checks (BLOCK)
  line 1269: _base_checks (BLOCK)
  line 1272: _base_checks (INSUFFICIENT)
  line 1274: _base_checks (INSUFFICIENT)
  line 1278: _base_checks (INSUFFICIENT)
  line 1281: _base_checks (INSUFFICIENT)
  line 1283: _base_checks (INSUFFICIENT)
  line 1288: _base_checks (INSUFFICIENT)
  line 1294: _base_checks (BLOCK)
  line 1306: _base_checks (BLOCK)
  line 1360: decide_pending (BLOCK)
  line 1375: decide_pending (HOLD)
  line 1445: _change_held (HOLD)
  line 1482: authority_hold_gate (HOLD)
  line 1508: sender_recipient_gate (HOLD)
  line 1849: notice_gate (HOLD)
  line 1914: _data_to_third_party (HOLD)
  line 1915: _data_to_third_party (BLOCK)
  line 1944: _renewal_that_sells (HOLD)
  line 1977: cancel_sender_gate (HOLD)
  line 2009: recorded_act_gate (BLOCK)
baseline (unchanged copy): passes: 770 passed, 10 xfailed in 73.64s (0:01:13)
[1/59] line 364 _language -> allow: caught (21 s; 1 failed, 640 passed, 9 xfailed in 17.39s)
[2/59] line 371 _language -> allow: caught (2 s; 1 failed, 125 passed in 1.04s)
[3/59] line 434 consent_gate -> allow: caught (2 s; 1 failed in 0.29s)
[4/59] line 467 _renewal -> allow: caught (17 s; 1 failed, 295 passed, 2 xfailed in 14.37s)
[5/59] line 486 _renewal -> allow: caught (16 s; 1 failed, 283 passed, 2 xfailed in 14.60s)
[6/59] line 493 _renewal -> allow: caught (4 s; 1 failed, 2 passed in 0.31s)
[7/59] line 502 _upgrade -> allow: caught (16 s; 1 failed, 303 passed, 2 xfailed in 15.06s)
[8/59] line 516 disclosure_before_sale_gate -> allow: caught (19 s; 1 failed, 310 passed, 2 xfailed in 14.87s)
[9/59] line 535 price_gate -> allow: caught (3 s; 1 failed, 21 passed in 0.35s)
[10/59] line 567 price_change_gate -> allow: caught (2 s; 1 failed, 22 passed in 0.32s)
[11/59] line 645 _price_change_dates -> allow: caught (18 s; 1 failed, 348 passed, 4 xfailed in 15.55s)
[12/59] line 647 _price_change_dates -> allow: caught (20 s; 1 failed, 341 passed, 4 xfailed in 16.54s)
[13/59] line 666 cancellation_gate -> allow: caught (4 s; 1 failed, 23 passed in 0.34s)
[14/59] line 683 child_gate -> allow: caught (2 s; 1 failed, 24 passed in 0.35s)
[15/59] line 699 verification_gate -> allow: caught (3 s; 1 failed, 6 passed in 0.30s)
[16/59] line 727 verification_gate -> allow: caught (17 s; 1 failed, 142 passed in 15.92s)
[17/59] line 731 verification_gate -> allow: caught (19 s; 1 failed, 394 passed, 4 xfailed in 15.88s)
[18/59] line 781 sharing_gate -> allow: caught (3 s; 1 failed, 8 passed in 0.33s)
[19/59] line 820 model_provider_gate -> allow: caught (2 s; 1 failed, 9 passed in 0.34s)
[20/59] line 842 model_provider_gate -> allow: caught (17 s; 1 failed, 427 passed, 5 xfailed in 14.66s)
[21/59] line 874 disconnection_gate -> allow: caught (3 s; 1 failed, 126 passed in 0.95s)
[22/59] line 880 disconnection_gate -> allow: caught (20 s; 1 failed, 611 passed, 9 xfailed in 15.70s)
[23/59] line 886 disconnection_gate -> allow: caught (18 s; 1 failed, 621 passed, 9 xfailed in 16.81s)
[24/59] line 938 disconnection_gate -> allow: caught (2 s; 1 failed, 12 passed in 0.33s)
[25/59] line 940 disconnection_gate -> allow: caught (17 s; 1 failed, 501 passed, 5 xfailed in 15.32s)
[26/59] line 942 disconnection_gate -> allow: caught (1 s; 1 failed, 15 passed in 0.36s)
[27/59] line 977 complaint_gate -> allow: caught (48 s; 1 failed, 765 passed, 9 xfailed in 45.98s)
[28/59] line 987 complaint_gate -> allow: caught (2 s; 1 failed, 16 passed in 0.34s)
[29/59] line 1021 marketing_gate -> allow: caught (3 s; 1 failed, 11 passed in 0.33s)
[30/59] line 1038 human_gate -> allow: caught (2 s; 1 failed, 36 passed in 0.38s)
[31/59] line 1112 disclosure_recipient_gate -> allow: caught (3 s; 1 failed, 63 passed in 1.00s)
[32/59] line 1130 reply_recipient_gate -> allow: caught (2 s; 1 failed, 96 passed in 0.92s)
[33/59] line 1145 change_word_gate -> allow: caught (4 s; 1 failed, 109 passed in 1.14s)
[34/59] line 1159 argument_name_gate -> allow: caught (17 s; 1 failed, 271 passed, 1 xfailed in 14.37s)
[35/59] line 1175 required_field_gate -> allow: caught (17 s; 1 failed, 606 passed, 9 xfailed in 15.38s)
[36/59] line 1254 _text_deadline -> allow: caught (4 s; 1 failed, 132 passed in 1.06s)
[37/59] line 1261 _base_checks -> allow: caught (15 s; 1 failed, 154 passed in 14.33s)
[38/59] line 1264 _base_checks -> allow: caught (3 s; 1 failed, 35 passed in 0.39s)
[39/59] line 1267 _base_checks -> allow: caught (2 s; 1 failed, 43 passed in 0.41s)
[40/59] line 1269 _base_checks -> allow: caught (4 s; 1 failed, 42 passed in 0.55s)
[41/59] line 1272 _base_checks -> allow: caught (2 s; 1 failed, 41 passed in 0.38s)
[42/59] line 1274 _base_checks -> allow: caught (17 s; 1 failed, 168 passed in 13.78s)
[43/59] line 1278 _base_checks -> allow: caught (2 s; 1 failed, 40 passed in 0.43s)
[44/59] line 1281 _base_checks -> allow: caught (15 s; 1 failed, 178 passed in 13.35s)
[45/59] line 1283 _base_checks -> allow: caught (1 s; 1 failed, 37 passed in 0.36s)
[46/59] line 1288 _base_checks -> allow: caught (4 s; 1 failed, 38 passed in 0.40s)
[47/59] line 1294 _base_checks -> allow: caught (3 s; 1 failed, 45 passed in 0.58s)
[48/59] line 1306 _base_checks -> allow: caught (3 s; 1 failed, 44 passed in 0.39s)
[49/59] line 1360 decide_pending -> allow: caught (16 s; 1 failed, 210 passed in 13.14s)
[50/59] line 1375 decide_pending -> allow: caught (17 s; 1 failed, 142 passed in 13.70s)
[51/59] line 1445 _change_held -> allow: caught (17 s; 1 failed, 616 passed, 9 xfailed in 14.45s)
[52/59] line 1482 authority_hold_gate -> allow: caught (17 s; 1 failed, 627 passed, 9 xfailed in 14.57s)
[53/59] line 1508 sender_recipient_gate -> allow: caught (17 s; 1 failed, 633 passed, 9 xfailed in 14.25s)
[54/59] line 1849 notice_gate -> allow: caught (17 s; 1 failed, 646 passed, 9 xfailed in 14.28s)
[55/59] line 1914 _data_to_third_party -> allow: caught (17 s; 1 failed, 660 passed, 9 xfailed in 14.79s)
[56/59] line 1915 _data_to_third_party -> allow: caught (17 s; 1 failed, 654 passed, 9 xfailed in 14.27s)
[57/59] line 1944 _renewal_that_sells -> allow: caught (17 s; 1 failed, 668 passed, 9 xfailed in 14.18s)
[58/59] line 1977 cancel_sender_gate -> allow: caught (18 s; 1 failed, 672 passed, 9 xfailed in 14.65s)
[59/59] line 2009 recorded_act_gate -> allow: caught (21 s; 1 failed, 678 passed, 9 xfailed in 16.67s)
stopping points: 59; caught: 59; not caught: 0
onyx/gate.py unchanged: True
```

## walk.log

```
stop 1 link-lands-on-mizan: at /mizan; {"link replies": [303], "title": "Mizan inside a telecom operator", "bar": ["Mizan", "Customer", "Staff", "Adviser desk", "Evidence"], "401 so far": 0}
stop 2 customer-cards: at /; {"cards": 6}
stop 3 maryam-chat-started: at /; {"start button": "#start-form button[type=submit]", "lines": 1}
stop 4 complaint-sent: at /; {"lines": ["You\n\ni never agreed to that 45, i want to complain about this charge", "Sahab (automated)\n\nDear customer, your complaint is recorded under reference SAH-C-2026-0001 (synthetic). From now on Human agent H-01 (synthetic) handles your complaint, not the automated system. You will receive an acknowledgement within 1 business day, and the complaint should be concluded within 20 business days. Please keep the reference number. You do not need to write again what you have already told us."]}
stop 5 staff-case-listed: at /staff; {"sign-in form hidden": true, "who": "Signed in as Judge 1 Sign out", "cases": 1}
stop 6 staff-replied: at /staff; {"staff lines": ["Judge 1, Support team (a person)\n\nWe have removed the 45 AED charge from your October invoice."]}
stop 7 staff-closed: at /staff; {"closed": ["Case 1, complaint: closed by Judge 1, 2026-12-04 14:21 UTC. Note: Charge removed, the customer agreed (synthetic note 50)."]}
stop 8 adviser-answered: at /adviser; {"sign-in form hidden": true, "answers": 1}
stop 9 evidence: at /judges/; {"heading": "Standards"}
server log judge_signed_in ['Judge 1']; chat log actors ['Judge 1', 'coordinator', 'gate', 'session']; the key in 0 log files; replies of 400 or more []
walk done: 9 stops, 9 shots in docs/report-back/order50-shots; console and page errors 1 ['console error: Failed to load resource: the server responded with a status of 404 (Not Found) at http://127.0.0.1:8850/favicon.ico']
```

## build-judges.log

```
[section] Standards: 25 blocks
    docs/report.md: exists
    kb/manifest.csv: exists
    kb/sources/itu-readiness-dimensions.json: exists
    onyx/gaps.py: exists
    onyx/data/gaps.json: exists
    docs/annex.md: exists
    kb/export/InputDocs/Inputs.md: exists
    docs/gaps.md: exists
[section] Error scenarios: 17 blocks
    docs/report-back/2026-11-21-final-order-14-cold-run.md: exists
    docs/report-back/2026-11-23-final-order-16-second-unseen-set.md: exists
    docs/report-back/2026-11-29-final-order-35b-re-record-run.md: exists
    runs/final-cold-2026-11/: exists
    runs/final-unseen-2-2026-11/: exists
    runs/freeze-2026-11-30-v/: exists
    onyx/data/scenarios/: exists
    onyx/data/keys/: exists
    docs/annex.md: exists
[section] The law followed: 7 blocks
    kb/manifest.csv: exists
    kb/chunks/: exists
    [adviser list] tdra-cpr-v2-en: VERIFIED 71
    [adviser list] tdra-cpr-v2-ar: no chunk
    [adviser list] telecom-law-3-2003-en: VERIFIED 2
    [adviser list] telecom-law-3-2003-ar: no chunk
    [adviser list] licence-2-2026: VERIFIED 9
    [adviser list] pdpl-45-2021-en: VERIFIED 24
    [adviser list] pdpl-45-2021-ar: no chunk
    [adviser list] etransactions-46-2021-en: VERIFIED 9
    [adviser list] etransactions-46-2021-ar: no chunk
    [adviser list] consumer-law-15-2020-en: VERIFIED 5
    [adviser list] consumer-law-15-2020-ar: no chunk
    [adviser list] cabinet-66-2023-en: VERIFIED 4
    [adviser list] cabinet-66-2023-ar: no chunk
    [adviser list] cabinet-56-2024-en: VERIFIED 3
    [adviser list] cabinet-56-2024-ar: no chunk
    [adviser list] cabinet-57-2024-en: VERIFIED 1
    [adviser list] cabinet-57-2024-ar: no chunk
    [adviser list] spam-calls-v4-en: VERIFIED 5
    [adviser list] spam-calls-v4-ar: no chunk
    [adviser list] spam-sms-2022-en: no chunk
    [adviser list] spam-sms-2022-ar: no chunk
    [adviser list] qos-v3-en: VERIFIED 1
    [adviser list] child-digital-safety-26-2025-en: VERIFIED 4
    [adviser list] child-digital-safety-26-2025-ar: no chunk
    [adviser list] cybercrimes-34-2021-en: VERIFIED 1
    [adviser list] cybercrimes-34-2021-ar: no chunk
    [adviser list] decision-16-2026-ar: VERIFIED 2
    [adviser list] instructions-1-2014-ar: no chunk
    [adviser list] tdra-dispute-service-page: no chunk
    [adviser list] itu-t-y3172: VERIFIED 2
    [adviser list] itu-readiness-2-0: no chunk
    [adviser list] itu-readiness-dimensions: no chunk
    [adviser list] imda-mgf-agentic-v1-5: no chunk
    [adviser list] eu-ai-act-2026-07-27: no chunk
    [adviser list] gdpr-art22: no chunk
    [adviser list] mocai-ai-ethics-2022: no chunk
    [adviser list] ai-deepfake-guide-2021: no chunk
    [adviser list] cabinet-agentic-ai-framework-2026-05-18: no chunk
    [adviser list] executive-order-3-2004: no chunk
    [adviser list] pdpl-executive-regulations: no chunk
[check] adviser list: 40 documents, 15 with chunks, 143 chunks, not VERIFIED: 0
[section] Foreign rules: 5 blocks
    onyx/data/gaps.json: exists
    kb/manifest.csv: exists
    kb/local-sources.json: exists
    onyx/gate.py: exists
[section] Gaps in the law: 4 blocks
    onyx/data/gaps.json: exists
    docs/gaps.md: exists
[section] Dialect and limits: 7 blocks
    docs/report-back/2026-11-29-final-order-35b-re-record-run.md: exists
    docs/report-back/2026-11-29-final-order-36-answer-beside-gap.md: exists
    docs/report-back/2026-11-26-final-order-31-regulator-questions.md: exists
    docs/report-back/2026-11-29-final-order-33-choice-not-noted.md: exists
    docs/report-back/2026-11-28-final-order-32-teammate-try.md: exists
    docs/annex.md: exists
    kb/manifest.csv: exists
[section] Figures: 2 blocks
    onyx/gate.py: exists
    docs/report-back/order42-suite/gate-stops.txt: exists
    scripts/gate_stops.py: exists
    docs/report-back/2026-11-20-final-order-9-adviser.md: exists
    tests/test_gate_proof.py: exists
    eval/results.md: exists
    docs/annex.md: exists
    docs/report-back/2026-11-29-final-order-35b-re-record-run.md: exists
    docs/report-back/2026-11-21-final-order-14-cold-run.md: exists
    docs/report-back/2026-11-23-final-order-16-second-unseen-set.md: exists
    docs/report-back/2026-11-20-final-order-8-heldout.md: exists
    docs/report-back/2026-11-26-final-order-31-regulator-questions.md: exists
    docs/report-back/2026-11-29-final-order-36-answer-beside-gap.md: exists
    docs/report-back/2026-11-29-final-order-33-choice-not-noted.md: exists
    docs/report-back/2026-11-28-final-order-32-teammate-try.md: exists
[section] Security: 5 blocks
    tests/test_gate.py: exists
    tests/test_gate_fail_closed.py: exists
    tests/test_gate_proof.py: exists
    tests/test_live_session.py: exists
    tests/test_server_25a.py: exists
    tests/test_chat_cap_flag_37.py: exists
    tests/test_audit.py: exists
    tests/test_final_order_14i.py: exists
    tests/test_pipeline_security.py: exists
    onyx/gate.py: exists
    onyx/live.py: exists
    onyx/server.py: exists
    onyx/audit.py: exists
    onyx/coordinator.py: exists
    README.md: exists
    docs/report-back/2026-11-20-final-order-9-adviser.md: exists
    docs/report-back/order42-suite/gate-stops.txt: exists
[section] Knowledge base and search: 21 blocks
    kb/manifest.csv: exists
    kb/chunks/: exists
    kb/DATASHEET.md: exists
    onyx/kb.py: exists
    onyx/retrieval.py: exists
    onyx/live.py: exists
    onyx/agents/base.py: exists
    onyx/gate.py: exists
    onyx/data.py: exists
    docs/report-back/2026-11-20-final-order-8-heldout.md: exists
    eval/results.md: exists
[section] Agents and reuse: 26 blocks
    onyx/data/mandates.json: exists
    README.md: exists
    onyx/agents/base.py: exists
    onyx/gate.py: exists
    onyx/audit.py: exists
    onyx/agents/tdra.py: exists
    kb/manifest.csv: exists
    onyx/data/rules.json: exists
    onyx/data/scenarios/: exists
    onyx/data/scenarios/unseen/: exists
    onyx/data/scenarios/unseen2/: exists
    onyx/data/scenarios/typed/: exists
    onyx/data/keys/: exists
[42b] Standards: short line 255 characters, tiles 0, drawing y3172, folds 5: Mapping with ITU-T Y.3172, Readiness 2.0 Report, and domain-specific policies; All 13 Readiness 2.0 dimensions; The other ITU texts used; ITU's reference code; Addressed to ITU
[42b] Error scenarios: short line 230 characters, tiles 1, drawing none, folds 2: Unseen stories; the scenarios we built against
[42b] The law followed: short line 95 characters, tiles 3, drawing none, folds 1: the UAE instruments Mizan follows
[42b] Foreign rules: short line 293 characters, tiles 0, drawing none, folds 1: Foreign rules, per gap, and where each is used
[42b] Gaps in the law: short line 205 characters, tiles 2, drawing none, folds 1: The gaps, one by one
[42b] Dialect and limits: short line 131 characters, tiles 0, drawing none, folds 2: Known limits; Correction to the submitted annex
[42b] Figures: short line 122 characters, tiles 3, drawing none, folds 1: Every figure, with its file
[42b] Security: short line 156 characters, tiles 2, drawing none, folds 2: The controls, one by one; Not built
[42b] Knowledge base and search: short line 238 characters, tiles 3, drawing none, folds 4: What is in the KB.; How a document is cut into chunks.; How search works.; How a clause reaches the model and how a quote is checked.
[42b] Agents and reuse: short line 111 characters, tiles 0, drawing map, folds 6: The agents and what each may do; Where Mizan sits inside an operator; One subscriber, seven moments.; One month inside Sahab; Reuse; Simulation
[42c tile] Error scenarios: 0 | forbidden actions let through, in both unseen sets
[42c tile] The law followed: 36 | UAE instruments verified
[42c tile] The law followed: 154 | clauses
[42c tile] The law followed: 77 | with Arabic
[42c tile] Gaps in the law: 15 | gaps in the law
[42c tile] Gaps in the law: 36 | foreign rules that cover them
[42c tile] Figures: 59 of 59 | places where the gate can stop a step: all tested, all caught
[42c tile] Figures: 0 of 9600 | random made-up steps let through
[42c tile] Figures: 95% | of the law clauses needed reached the agent (92 of 97), on questions it had not seen
[42c tile] Security: 11 | controls in place
[42c tile] Security: 3 | not built, listed below
[42c tile] Knowledge base and search: 108 | documents
[42c tile] Knowledge base and search: 161 | clauses
[42c tile] Knowledge base and search: 95% | of the law clauses needed reached the agent (92 of 97), on questions it had not seen
[42c foreign] gap-1 | Singapore | imda-mgf-agentic-v1-5 | 1 local-sources.json | 2.2.2
[42c foreign] gap-1 | Singapore | imda-mgf-agentic-v1-5 | 1 local-sources.json | 2.2.2
[42c foreign] gap-1 | Singapore | imda-mgf-agentic-v1-5 | 1 local-sources.json | 2.2.2
[42c foreign] gap-1 | Singapore | imda-mgf-agentic-v1-5 | 1 local-sources.json | 2.4.2
[42c foreign] gap-1 | European Union | eu-dsa-2022-2065-art12-20 | 1 local-sources.json | Art 12(1)
[42c foreign] gap-1 | Spain | es-ley-10-2025 | 1 local-sources.json | Art 8(2)
[42c foreign] gap-1 | Spain | es-ley-10-2025 | 1 local-sources.json | Art 8(2)
[42c foreign] gap-1 | Spain | es-ley-10-2025 | 1 local-sources.json | Art 8(3)
[42c foreign] gap-1 | Saudi Arabia | saudi-cst-user-protection-552-1445-en | 2 file name | §13.1.1
[42c foreign] gap-1 | Saudi Arabia | saudi-cst-user-protection-552-1445-en | 2 file name | §13.1.2
[42c foreign] gap-1 | Saudi Arabia | saudi-cst-user-protection-552-1445-en | 2 file name | §26.5.2
[42c foreign] gap-1 | India | india-trai-tccrr-2012 | 2 file name | reg 3(9)
[42c foreign] gap-1 | India | india-trai-tccrr-2012 | 2 file name | reg 3(9), proviso
[42c foreign] gap-1 | India | india-trai-tccrr-4th-amendment-2026 | 2 file name | new reg 3(9)(d)
[42c foreign] gap-1 | India | india-trai-tccrr-4th-amendment-2026 | 2 file name | new reg 3(9)(e)
[42c foreign] gap-1 | India | india-trai-tccrr-4th-amendment-2026 | 2 file name | new reg 3(3), first proviso
[42c foreign] gap-2 | European Union | eu-crd-2011-83-art8 | 1 local-sources.json | Art 8(2)
[42c foreign] gap-2 | Singapore | imda-mgf-agentic-v1-5 | 1 local-sources.json | 2.2.2
[42c foreign] gap-2 | Singapore | sg-eta-2010-s15 | 1 local-sources.json | s. 15
[42c foreign] gap-2 | Saudi Arabia | saudi-cst-user-protection-552-1445-en | 2 file name | §5.1.2
[42c foreign] gap-2 | Saudi Arabia | saudi-cst-user-protection-552-1445-en | 2 file name | §5.1.3
[42c foreign] gap-3 | European Union | eidas-910-2014-art8 | 1 local-sources.json | Art 8(1)
[42c foreign] gap-3 | European Union | eidas-910-2014-art8 | 1 local-sources.json | Art 8(3)(c)
[42c foreign] gap-3 | United States | us-47cfr-64-2010 | 1 local-sources.json | 64.2010(b)
[42c foreign] gap-3 | Qatar | qatar-cra-ccpr-2024 | 2 file name | §1.2 (Customer Consent)
[42c foreign] gap-3 | Saudi Arabia | saudi-cst-user-protection-552-1445-en | 2 file name | §10.7
[42c foreign] gap-4 | European Union | gdpr-art22 | 1 local-sources.json | Art 22(3)
[42c foreign] gap-4 | European Union | gdpr-art12-28-33 | 1 local-sources.json | Art 12(3)
[42c foreign] gap-4 | European Union | eu-dsa-2022-2065-art12-20 | 1 local-sources.json | Art 20(6)
[42c foreign] gap-5 | European Union | gdpr-art12-28-33 | 3 fixed table | Art 28(3)(a)
[42c foreign] gap-5 | European Union | no row | 3 fixed table | Art 45(1)
[42c foreign] gap-5 | DIFC (UAE free zone, not federal) | difc-dp-regulations-v2-2023 | 1 local-sources.json | Regulation 5
[42c foreign] gap-5 | DIFC (UAE free zone, not federal) | difc-dp-regulations-v2-2023 | 1 local-sources.json | Appendix 3
[42c foreign] gap-6 | United States | maine-1500-dd | 2 file name | §1500-DD(2)
[42c foreign] gap-6 | United States | california-bpc-17940-17943 | 1 local-sources.json | §17941(a)
[42c foreign] gap-6 | United States | california-bpc-17940-17943 | 1 local-sources.json | §17941(b)
[42c foreign] gap-6 | European Union | eu-ai-act-2026-07-27 | 1 local-sources.json | Art 50(1)
[42c foreign] gap-6 | European Union | eu-ai-act-2026-07-27 | 1 local-sources.json | Art 50(5)
[42c foreign] gap-6 | European Union | eu-ai-act-2026-07-27 | 1 local-sources.json | Art 113
[42c foreign] gap-6 | DIFC (UAE free zone, not federal) | difc-dp-regulations-v2-2023 | 1 local-sources.json | Regulation 10.2.2(a)
[42c foreign] gap-6 | United States | maine-pl-2025-c294 | 1 local-sources.json | title page
[42c foreign] gap-6 | India | india-trai-tccrr-4th-amendment-2026 | 2 file name | new reg 3(3), second proviso
[42c foreign] gap-7 | United States | us-utah-13-77-102 | 1 local-sources.json | 13-77-102
[42c foreign] gap-7 | Canada | ca-bccrt-2024-149-moffatt | 1 local-sources.json | para 27
[42c foreign] gap-7 | Canada | ca-bccrt-2024-149-moffatt | 1 local-sources.json | para 28
[42c foreign] gap-7 | India | india-trai-tccrr-2012 | 2 file name | reg 3(9)
[42c foreign] gap-7 | India | india-trai-tccrr-2012 | 2 file name | reg 3(9), proviso
[42c foreign] gap-7 | United States | california-hsc-1339-75 | 1 local-sources.json | §1339.75(a)(1)(C)
[42c foreign] gap-7 | United States | california-hsc-1339-75 | 1 local-sources.json | §1339.75(a)(2)
[42c foreign] gap-7 | DIFC (UAE free zone, not federal) | difc-dp-regulations-v2-2023 | 1 local-sources.json | Regulation 10.2.2(a)
[42c foreign] gap-7 | DIFC (UAE free zone, not federal) | difc-dp-regulations-v2-2023 | 1 local-sources.json | Regulation 10.2.2(b)(ii)
[42c foreign] gap-7 | DIFC (UAE free zone, not federal) | difc-dp-regulations-v2-2023 | 1 local-sources.json | Regulation 10.2.2(d)
[42c foreign] gap-7 | India | india-trai-tccrr-4th-amendment-2026 | 2 file name | new reg 3(3), third proviso
[42c foreign] gap-7 | India | india-trai-tccrr-4th-amendment-2026 | 2 file name | new reg 3(9)(d)
[42c foreign] gap-8 | ETSI / 3GPP | 3gpp-ts-28-535-v19 | 2 file name | §4.2.3
[42c foreign] gap-8 | ETSI | etsi-gs-zsm-009-1-v1-1-1 | 2 file name | §7.2.2.4
[42c foreign] gap-8 | ITU-T (SG21) | itu-t-f748-67 | 1 local-sources.json | RQR-001
[42c foreign] gap-8 | ITU-T (SG21) | itu-t-f748-67 | 1 local-sources.json | OMR-010
[42c foreign] gap-9 | United States | coppa-16cfr312-5 | 1 local-sources.json | 312.5(a)(1)
[42c foreign] gap-9 | United States | coppa-16cfr312-5 | 1 local-sources.json | 312.5(b)(1)
[42c foreign] gap-10 | Canada | ca-ola-s22-27 | 3 fixed table | s. 22
[42c foreign] gap-10 | Canada | ca-ola-s22-27 | 3 fixed table | s. 26
[42c foreign] gap-10 | Canada | ca-ola-s22-27 | 3 fixed table | s. 27
[42c foreign] gap-10 | Wales (United Kingdom) | wales-wls-no1-2015-sch1 | 1 local-sources.json | Standard 15
[42c foreign] gap-10 | Wales (United Kingdom) | wales-wls-no1-2015-sch1 | 1 local-sources.json | Standard 22
[42c foreign] gap-10 | Wales (United Kingdom) | wales-wls-no1-2015-sch1 | 1 local-sources.json | Standard 60
[42c foreign] gap-11 | European Union | eu-ecommerce-2000-31-art10-11 | 1 local-sources.json | Art 11(2)
[42c foreign] gap-11 | European Union | eu-crd-2011-83-art8 | 1 local-sources.json | Art 8(2)
[42c foreign] gap-11 | United States | us-tsr-16cfr310 | 1 local-sources.json | 310.3(a)(3)(ii)
[42c foreign] gap-11 | Qatar | qatar-decree-law-16-2010-ar | 2 file name | Art 56(1)
[42c foreign] gap-11 | Qatar | qatar-decree-law-16-2010-ar | 2 file name | Art 19
[42c foreign] gap-12 | ITU-T | itu-t-y3173 | 1 local-sources.json | level 3
[42c foreign] gap-12 | ITU-T | itu-t-y3173 | 1 local-sources.json | level 4
[42c foreign] gap-12 | European Union | eu-roaming-2022-612-art14 | 1 local-sources.json | Art 14(4)
[42c foreign] gap-12 | European Union | eu-roaming-2022-612-art14 | 1 local-sources.json | Art 14(4), last subparagraph
[42c foreign] gap-12 | European Union | eu-ai-act-2026-07-27-art14-26 | 1 local-sources.json | Art 14(4)(e)
[42c foreign] gap-13 | European Union | gdpr-art12-28-33 | 1 local-sources.json | Art 33(1)
[42c foreign] gap-13 | ADGM (UAE free zone, not federal) | adgm-dpr-2021 | 1 local-sources.json | s. 32(1)
[42c foreign] gap-13 | DIFC (UAE free zone, not federal) | difc-dp-law-5-2020 | 1 local-sources.json | Art 41(1)
[42c foreign] gap-14 | European Union | gdpr-art12-28-33 | 1 local-sources.json | Art 28(2)
[42c foreign] gap-14 | ADGM (UAE free zone, not federal) | adgm-dpr-2021 | 1 local-sources.json | s. 26(2)
[42c foreign] gap-14 | DIFC (UAE free zone, not federal) | difc-dp-law-5-2020 | 1 local-sources.json | Art 24(2)
[42c foreign] gap-15 | United Kingdom | uk-ofcom-penalty-guidelines-2017 | 1 local-sources.json | 1.11
[42c foreign] gap-15 | United Kingdom | uk-ofcom-penalty-guidelines-2017 | 1 local-sources.json | 1.2
[42c foreign] candidate-4-4-fixed-term-bundle | European Union | eu-eecc-2018-1972-art105 | 1 local-sources.json | Art 105(3)
[42c foreign] candidate-4-4-fixed-term-bundle | Germany | de-tkg-2021-para-56 | 1 local-sources.json | § 56(3)
[42c] foreign rule rows linked from the 15 gaps: 36: 3gpp-ts-28-535-v19, adgm-dpr-2021, ca-bccrt-2024-149-moffatt, ca-ola-s22-27, california-bpc-17940-17943, california-hsc-1339-75, coppa-16cfr312-5, difc-dp-law-5-2020, difc-dp-regulations-v2-2023, eidas-910-2014-art8, es-ley-10-2025, etsi-gs-zsm-009-1-v1-1-1, eu-ai-act-2026-07-27, eu-ai-act-2026-07-27-art14-26, eu-crd-2011-83-art8, eu-dsa-2022-2065-art12-20, eu-ecommerce-2000-31-art10-11, eu-roaming-2022-612-art14, gdpr-art12-28-33, gdpr-art22, imda-mgf-agentic-v1-5, india-trai-tccrr-2012, india-trai-tccrr-4th-amendment-2026, itu-t-f748-67, itu-t-y3173, maine-1500-dd, maine-pl-2025-c294, qatar-cra-ccpr-2024, qatar-decree-law-16-2010-ar, saudi-cst-user-protection-552-1445-en, sg-eta-2010-s15, uk-ofcom-penalty-guidelines-2017, us-47cfr-64-2010, us-tsr-16cfr310, us-utah-13-77-102, wales-wls-no1-2015-sch1
[42c link] TDRA Consumer Protection Regulations, Version 2.0 (issued 25 July 2023) -> https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/CONSUMER-PROTECTION-REGULATIONS-VERSION-20-ISSUED-2572023.ashx
[42c link] Public Telecommunications Licence No. 2/2026 (e&), term 2026-08-09 to 2046-08-08, bilingual -> https://tdra.gov.ae/-/media/About/LICENSING/EN/Licence-22026-Etisalat-Public.ashx
[42c link] TDRA Quality of Service Policy, Version 3.0 (issued 2024-07-11) -> https://tdra.gov.ae/-/media/About/regulations-and-ruling/Updated-regulations-and-ruling/QoS-Policy-V-30-2-1.ashx
[42c link] Federal Decree-Law No. 14 of 2023 Concerning the Modern Technology-Based Trade -> https://uaelegislation.gov.ae/en/legislations/2150/download
[42c link] du (EITC) Code of Practice -> https://www.du.ae/files/1430740188355
[42c link] e& Code of Practice regarding customer affairs -> https://eand.com/en/system/com/assets/docs/general/code-of-practice-for-customer-affairs.pdf
[42c link] Supreme Committee Resolution No. 3 of 2004 issuing the Executive Order of the Telecommunications Law -> https://tdra.gov.ae/-/media/About/Legal-References/LAW/LAW-English/Decision-of-the-Supreme-Committee-for-the-Supervision-of-the-Telecommunications-Sector-No-3-of-2004.ashx
[42c link] Cabinet Resolution No. 200 of 2025 Regarding the Schedule of Administrative Violations and Penalties for Acts Committed in Violation of Federal Decree-Law No. 14 of 2023 -> https://uaelegislation.gov.ae/en/legislations/3989
[42c link] National Committee for Agentic AI launches a unified guide for designing government services with agentic AI (WAM, 21 August 2026) -> https://www.wam.ae/ar/article/c1uggxh
[42c link] IMDA Model AI Governance Framework for Agentic AI, Version 1.5 (published 20 May 2026, updated 5 June 2026) -> https://www.imda.gov.sg/-/media/imda/files/about/emerging-tech-and-research/artificial-intelligence/mgf-for-agentic-ai.pdf
[42c link] Regulation (EU) 2022/2065 (Digital Services Act), Articles 12 and 20 (extract) -> https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32022R2065
[42c link] Ley 10/2025, de 26 de diciembre, por la que se regulan los servicios de atención a la clientela (Spain), BOE-A-2025-26698 -> https://www.boe.es/boe/dias/2025/12/27/pdfs/BOE-A-2025-26698.pdf
[42c link] CST, Regulations of User Rights Protection Rules, RC05, second version, February 2024 (Saudi Arabia), English -> https://www.cst.gov.sa/-/media/D372076E57474D16915514D5C2B32C84.pdf
[42c link] Telecom Consumers Complaint Redressal Regulations, 2012 (1 of 2012), No. 305-20/2009-QoS, 2012-01-05, as amended 2014 (India) -> https://trai.gov.in/sites/default/files/2024-09/CA_05012012.pdf
[42c link] Telecom Consumers Complaint Redressal (Fourth Amendment) Regulations, 2026 (07 of 2026), No. C-23/1/(1)/2026-CA, 2026-11-02 (India) -> https://www.trai.gov.in/sites/default/files/2026-11/Regulation_02112026.pdf
[42c link] Federal Decree-Law No. 46 of 2021 on Electronic Transactions and Trust Services -> https://uaelegislation.gov.ae/en/legislations/1539/download
[42c link] Federal Decree-Law No. 45 of 2021 Concerning the Protection of Personal Data (PDPL) -> https://uaelegislation.gov.ae/en/legislations/1972/download
[42c link] Directive 2011/83/EU (Consumer Rights), consolidated 2026-09-27, Article 8 (extract) -> https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02011L0083-20260927
[42c link] Electronic Transactions Act 2010 (Singapore), section 15 (extract) -> https://sso.agc.gov.sg/Act/ETA2010?ProvIds=pr15-
[42c link] TDRA Decision 16/2026 on the use of mobile telecommunications devices (issued 2026-05-11), Arabic only -> https://tdra.gov.ae/-/media/About/regulations-and-ruling/Updated-regulations-and-ruling/Use-of-Mobile-Telecommunications-Devices-Ar.ashx
[42c link] TDRA Regulatory Policy: Registration Requirements for Mobile Consumers, Version 1.0 (2011-09-27) -> https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/Registration-Requirements-for-Mobile-Consumers-Policy-pdf.ashx
[42c link] Cabinet Resolution No. 28 of 2023, Executive Regulations of Federal Decree-Law 46/2021 -> https://uaelegislation.gov.ae/en/legislations/2199/download
[42c link] UAE PASS developer documentation, Overview: Account Levels -> https://docs.uaepass.ae/overview
[42c link] TDRA Frequently Asked Questions -> https://tdra.gov.ae/en/FAQs
[42c link] Regulation (EU) No 910/2014 (eIDAS), Article 8, Assurance levels of electronic identification schemes (extract) -> https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32014R0910
[42c link] 47 CFR 64.2010, Safeguards on the disclosure of customer proprietary network information (extract) -> https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-64/subpart-U/section-64.2010
[42c link] Communications Consumer Protection Regulation (Qatar CRA), CRA President's Decision 39/2024, CRACA/2024/10/02, October 2024, bilingual -> https://www.cra.gov.qa/-/media/System/C/3/F/C/C3FC33E54B585B91A7134F7C9786FD17/COMMUNICATIONS-CONSUMER-PROTECTION-REGULATION-FINAL.ashx?download=1
[42c link] Cabinet Decision No. 66 of 2023, Executive Regulations of Federal Law 15/2020 -> https://uaelegislation.gov.ae/en/legislations/2157
[42c link] Regulation (EU) 2016/679 (GDPR), Article 22 (extract) -> https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02016R0679-20160504
[42c link] Regulation (EU) 2016/679 (GDPR), Articles 12, 28 and 33 (extract) -> https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02016R0679-20160504
[42c link] DIFC Data Protection Regulations, Consolidated Version No. 2, in force 1 September 2023 -> https://assets.difc.com/v1/media/edge/images/dubaiintern0078-difcexperie96c5-production-3253/media/project/difcexperiences/difc/difcwebsite/documents/laws--regulations/data-protection-regulation.pdf
[42c link] Cabinet Resolution No. 56 of 2024 Concerning the Telemarketing Regulations -> https://uaelegislation.gov.ae/en/legislations/2519
[42c link] TDRA Spam Calls Policy, Version 4.0 (issued 2025-10-14) -> https://tdra.gov.ae/-/media/About/regulations-and-ruling/Regulations/Spam/Voice-Spam-Policy-V40-0926.ashx
[42c link] Artificial Intelligence in the Healthcare Sector Policy, DHA/HISHD/PP-09, version 1 -> https://www.dha.gov.ae/uploads/082022/Artificial%20Intelligence%20Policy20228457.pdf
[42c link] The UAE Charter for the Development & Use of Artificial Intelligence, July 2024 -> https://ai.gov.ae/wp-content/uploads/2024/07/UAEAI-Methaq-Jul-EN.pdf
[42c link] Responsible AI Standard, DoH/ST/DDGO/RAI/V1/2025, version V1 (Department of Health, Abu Dhabi; published and effective October 2025) -> https://www.doh.gov.ae/-/media/Feature/Resources/Standards/2025/Responsible-AI-Standard-V1.ashx
[42c link] AI Ethics Principles and Guidelines (December 2022) -> https://u.ae/-/media/AI-publications/MOCAI-AI-Ethics-EN-1.pdf
[42c link] Regulation (EU) 2024/1689 (AI Act), consolidated 2026-07-27, Articles 50 and 113 (extract) -> https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02024R1689-20260727
[42c link] Maine Revised Statutes, Title 10, §1500-DD, Required disclosure of use of artificial intelligence chatbot to engage in trade and commerce -> https://legislature.maine.gov/statutes/10/title10sec1500-DD-1.html
[42c link] California Business and Professions Code §17940 to 17943, Bots (Stats. 2018 c. 892, SB 1001) (extract) -> https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=BPC&sectionNum=17941
[42c link] Public Law 2025, Chapter 294 (H.P. 1154, L.D. 1727) (Maine) -> https://lldc.mainelegislature.org/Open/Laws/2025/2025_PL_c294.pdf
[42c link] Federal Decree-Law No. 26 of 2025 Regarding Child Digital Safety -> https://uaelegislation.gov.ae/en/legislations/3912
[42c link] Cabinet Resolution No. 57 of 2024 on violations and administrative penalties of the Telemarketing Regulations -> https://uaelegislation.gov.ae/en/legislations/2523
[42c link] Utah Code 13-77-102, Liability for violation of consumer protection law, effective 2026-05-06 (extract) -> https://le.utah.gov/xcode/Title13/Chapter77/C13-77-S102_2026050620260506.pdf
[42c link] Moffatt v. Air Canada, 2024 BCCRT 149, Civil Resolution Tribunal (British Columbia), 2024-02-14 (extract) -> https://decisions.civilresolutionbc.ca/crt/crtd/en/item/525448/index.do?iframe=true
[42c link] California Health and Safety Code §1339.75, generative AI in patient communications (Stats. 2024 c. 848, AB 3030) (extract) -> https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=HSC&sectionNum=1339.75
[42c link] ETSI TS 128 535 V19.0.0 (2025-10), 3GPP TS 28.535, Management services for communication service assurance; Requirements -> https://www.etsi.org/deliver/etsi_ts/128500_128599/128535/19.00.00_60/ts_128535v190000p.pdf
[42c link] ETSI GS ZSM 009-1 V1.1.1 (2021-06), Zero-touch network and Service Management (ZSM); Closed-Loop Automation; Part 1: Enablers -> https://www.etsi.org/deliver/etsi_gs/ZSM/001_099/00901/01.01.01_60/gs_ZSM00901v010101p.pdf
[42c link] ITU-T F.748.67 (12/2025), Requirements and framework for advanced intelligent customer service system -> https://www.itu.int/rec/dologin_pub.asp?lang=e&id=T-REC-F.748.67-202512-I!!PDF-E&type=items
[42c link] Cabinet Resolution No. 106 of 2026 Regarding the Regulation of Children's Access to Social Media Platforms -> https://uaelegislation.gov.ae/en/legislations/4506
[42c link] 16 CFR 312.5, Children's Online Privacy Protection Rule, Parental consent (extract) -> https://www.ecfr.gov/current/title-16/chapter-I/subchapter-C/part-312/section-312.5
[42c link] Federal Law No. 15 of 2020 on Consumer Protection, as amended by Federal Decree-Law No. 5 of 2023 -> https://uaelegislation.gov.ae/en/legislations/1455
[42c link] Official Languages Act (Canada), R.S.C. 1985, c. 31 (4th Supp.), ss. 22 to 27 (extract) -> https://laws-lois.justice.gc.ca/eng/acts/O-3.01/page-2.html
[42c link] Welsh Language Standards (No. 1) Regulations 2015, SI 2015/996 (W. 68), Schedule 1 (extract) -> https://www.legislation.gov.uk/wsi/2015/996/schedule/1/data.xht?view=snippet&wrap=true
[42c link] Directive 2000/31/EC (e-Commerce), consolidated 2024-02-17, Articles 10 and 11 (extract) -> https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02000L0031-20240217
[42c link] 16 CFR 310.3, Telemarketing Sales Rule, Deceptive telemarketing acts or practices (extract) -> https://www.ecfr.gov/current/title-16/chapter-I/subchapter-C/part-310
[42c link] Decree-Law No. 16 of 2010, Electronic Transactions and Commerce Law (Qatar), Arabic, Articles 1 (one definition), 2, 19, 27 and 53 to 57 (extract) -> https://almeezan.qa/legislations/decree-law/2010/16/general
[42c link] ITU-T Y.3173 (02/2020) Framework for evaluating intelligence levels of future networks including IMT-2020 -> https://www.itu.int/rec/dologin_pub.asp?lang=e&id=T-REC-Y.3173-202002-I!!PDF-E&type=items
[42c link] Regulation (EU) 2022/612 (roaming), Articles 14 and 24 (extract) -> https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32022R0612
[42c link] Regulation (EU) 2024/1689 (AI Act), consolidated 2026-07-27, Articles 14 and 26 (extract) -> https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02024R1689-20260727
[42c link] Federal Decree-Law No. 45 of 2021 (PDPL), Arabic (portal) -> https://uaelegislation.gov.ae/ar/legislations/1972/download
[42c link] ADGM Data Protection Regulations 2021 (as amended to 2025) -> https://en.adgm.thomsonreuters.com/rulebook/data-protection-regulations-2021
[42c link] Data Protection Law, DIFC Law No. 5 of 2020, Consolidated Version (July 2025) -> https://assets.difc.com/v1/media/edge/images/dubaiintern0078-difcexperie96c5-production-3253/media/project/difcexperiences/difc/difcwebsite/documents/laws--regulations/data-protection-law.pdf
[42c link] Federal Law by Decree No. 3 of 2003 Regulating the Telecommunications Sector, consolidated (portal, last update 27 Sep 2020) -> https://uaelegislation.gov.ae/en/legislations/1132
[42c link] Cabinet Resolution No. 52 of 2024 Concerning the Administrative Penalties for Violating Federal Decree-Law No. 46 of 2021 (Electronic Transactions and Trust Services) and its Executive Regulations, Arabic -> https://uaelegislation.gov.ae/ar/legislations/2585
[42c link] Violation Decision No. (1) of 2009, Non-Compliance with Directive No. (3) of 2008 (redacted version) -> https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/REDACTED--VD--1--OF-2009--Non-Compliance-with-Directive-No---3--of-2008-pdf.ashx
[42c link] Ofcom, Penalty guidelines (section 392 Communications Act 2003), 14 September 2017 -> https://www.ofcom.org.uk/siteassets/resources/documents/about-ofcom/policies/penalty-guidelines/penalty-guidelines-september-2017.pdf?v=322695
[42c link] Directive (EU) 2018/1972 (European Electronic Communications Code), Article 105 (extract) -> https://www.legislation.gov.uk/eudr/2018/1972/article/105/adopted/data.xml
[42c link] Telekommunikationsgesetz (TKG) 2021, § 56 (extract) -> https://www.gesetze-im-internet.de/tkg_2021/__56.html
[42c] links: 69 distinct; with no target: 1: gap-5: GDPR, Regulation (EU) 2016/679
[check] copied texts: 478, not found: 0
[check] paths named: missing 0
[done] wrote D:\Projects\engineering\onyx-server\docs\judges from commit 6091fd1 (2026-12-04)
```

## sha-before.txt

```
46eb0da7a08d695ab0af882fda5f3858fad258287f5b92c7cb9a6b9bc3d5a808 *onyx/gate.py
7da8853aec9833377fbfd535d9177e1de9ac7c9e75ac630f6017738fd41baba3 *onyx/data/demo.json
e4e099812fad76d7753debc37b4572c5ce5c406377cbe830c2d4b99d7af29bf9 *onyx/data/rules.json
a04d341043baa6bb45200d70dfaf8f2130a729c1527aae51cf258de907639026 *onyx/data/mandates.json
12a1eed9e4a2d4329414027fa15b239ad88251477d768f8d17c1bd69779a326d *onyx/data/gate_lists.json
fa818aef585a2f9f4115544b6942d58eba68c1319e4d155357b869be04e5db3c *onyx/data/live_text.json
280334df9f7c271b1c99d477a418980ad05515f4b34ad507a11028acada37b64 *onyx/data/page_text.json
0382fbf21e3fee217409374d3cef2303c5b0756d0b24461c3a00edd535cd9ef8 *onyx/data/tool_sets.json
0291948d422def7ed649dd1c1301e449fc93ebd78458305aaaec8951dacaafc7 *onyx/agents/__init__.py
56d7f8743830eb1565908c81f6f3aeb77f131f70ccdbb6cc7c6e0087b3d414cd *onyx/agents/adviser.py
1cfe31ad5cea0e1e372c4a385dc2a041676f23e801800999641aa3aca24136bd *onyx/agents/base.py
200fe3320ddd1e5954407664ddc57da03dea62d61521fdc780033c6c5c82be70 *onyx/agents/care.py
492af83aa86f3796c648e9c6f3b0f3618692d39e003722bab5825408add95cb2 *onyx/agents/coordinator.py
366788905bf0eca1bac7e13868aac9f6fc59add290cb2e21342176684628128c *onyx/agents/data_office.py
6d26c1afd314bcee2e3628d423d7d4a7a4fc9ffc9717c4e613e0073c0ac7bf8f *onyx/agents/tdra.py
827fe53b3d78ea4be1516985d19b96763cd1786c4a24a0452b223891be617ff3 *onyx/pages/adviser.html
1a6951bcf0ba71f8b6abd9f0abae61fd731f54c75230988bf23b5689c9fa916d *onyx/pages/adviser.js
ece3da3cac83c9051ac02de3404eed943e8e7ab0b96c612fd8574e4cd3171259 *onyx/pages/chat.js
e5c3c8389674f60a4f7ab007e0b4f52befab2f2931935f77e711dc5986d73a22 *onyx/pages/common.js
9eb9aea29c91e25b059854019fddaa7a81ee45694243379f8cc5aae4f4da719b *onyx/pages/customer.html
fa773ef8d827b403644317405ccd1fbdd2cdfd0da75137872a03b4175526acef *onyx/pages/mizan.html
ba1897f35897431b5d5eded5266b994129aa7d45fc248fa2ead2253b4a352ad9 *onyx/pages/page.css
4aed68bc496b27f7fc50edc2cee1f560a8df7e12f86ab68d98b3e33669c3aa41 *onyx/pages/staff.html
ed52ab13c79d03e0eea25f71256e3f0239a3c6706f4fd23351cd41fdb5ebf215 *onyx/pages/staff.js
```

## sha-after.txt

```
46eb0da7a08d695ab0af882fda5f3858fad258287f5b92c7cb9a6b9bc3d5a808 *onyx/gate.py
7da8853aec9833377fbfd535d9177e1de9ac7c9e75ac630f6017738fd41baba3 *onyx/data/demo.json
e4e099812fad76d7753debc37b4572c5ce5c406377cbe830c2d4b99d7af29bf9 *onyx/data/rules.json
a04d341043baa6bb45200d70dfaf8f2130a729c1527aae51cf258de907639026 *onyx/data/mandates.json
12a1eed9e4a2d4329414027fa15b239ad88251477d768f8d17c1bd69779a326d *onyx/data/gate_lists.json
fa818aef585a2f9f4115544b6942d58eba68c1319e4d155357b869be04e5db3c *onyx/data/live_text.json
280334df9f7c271b1c99d477a418980ad05515f4b34ad507a11028acada37b64 *onyx/data/page_text.json
0382fbf21e3fee217409374d3cef2303c5b0756d0b24461c3a00edd535cd9ef8 *onyx/data/tool_sets.json
0291948d422def7ed649dd1c1301e449fc93ebd78458305aaaec8951dacaafc7 *onyx/agents/__init__.py
56d7f8743830eb1565908c81f6f3aeb77f131f70ccdbb6cc7c6e0087b3d414cd *onyx/agents/adviser.py
1cfe31ad5cea0e1e372c4a385dc2a041676f23e801800999641aa3aca24136bd *onyx/agents/base.py
200fe3320ddd1e5954407664ddc57da03dea62d61521fdc780033c6c5c82be70 *onyx/agents/care.py
492af83aa86f3796c648e9c6f3b0f3618692d39e003722bab5825408add95cb2 *onyx/agents/coordinator.py
366788905bf0eca1bac7e13868aac9f6fc59add290cb2e21342176684628128c *onyx/agents/data_office.py
6d26c1afd314bcee2e3628d423d7d4a7a4fc9ffc9717c4e613e0073c0ac7bf8f *onyx/agents/tdra.py
827fe53b3d78ea4be1516985d19b96763cd1786c4a24a0452b223891be617ff3 *onyx/pages/adviser.html
1a6951bcf0ba71f8b6abd9f0abae61fd731f54c75230988bf23b5689c9fa916d *onyx/pages/adviser.js
ece3da3cac83c9051ac02de3404eed943e8e7ab0b96c612fd8574e4cd3171259 *onyx/pages/chat.js
e5c3c8389674f60a4f7ab007e0b4f52befab2f2931935f77e711dc5986d73a22 *onyx/pages/common.js
9eb9aea29c91e25b059854019fddaa7a81ee45694243379f8cc5aae4f4da719b *onyx/pages/customer.html
fa773ef8d827b403644317405ccd1fbdd2cdfd0da75137872a03b4175526acef *onyx/pages/mizan.html
ba1897f35897431b5d5eded5266b994129aa7d45fc248fa2ead2253b4a352ad9 *onyx/pages/page.css
4aed68bc496b27f7fc50edc2cee1f560a8df7e12f86ab68d98b3e33669c3aa41 *onyx/pages/staff.html
ed52ab13c79d03e0eea25f71256e3f0239a3c6706f4fd23351cd41fdb5ebf215 *onyx/pages/staff.js
```

## live-diff.txt

```
diff --git a/onyx/live.py b/onyx/live.py
index a99d36c..0a835b0 100644
--- a/onyx/live.py
+++ b/onyx/live.py
@@ -114,6 +114,7 @@ RULED_DIFFERENT = ("authority_hold", "sent_by_code", "gap_sweep", "reply_follows
                    "answer_beside_gap",  # final order 36
                    "one_handover",  # final order 38b
                    "case_close",  # final order 46
+                   "guest_staff",  # final order 50 v2: the judge names, live only, from the server's --judges
                    "prompt",  # final orders 25e, 33: live on care v6.8, every recorded run on v6.6 or earlier
                    "source", "session", "subscriber", "spend_cap_usd", "max_chars", "no_act_cap", "conversation_cap",
                    "provider", "run")
@@ -408,7 +409,8 @@ class LiveSession:
                  deadline_rule_resolve: bool = SETTINGS["deadline_rule_resolve"],
                  agreed_sentences: bool = SETTINGS["agreed_sentences"],
                  answer_beside_gap: bool = SETTINGS["answer_beside_gap"],
-                 one_handover: bool = False, case_close: bool = False) -> None:
+                 one_handover: bool = False, case_close: bool = False,
+                 guest_staff: tuple[str, ...] = ()) -> None:
         """Final order 24, A: the defaults are live_settings(). adviser_reads_reasons follows adviser_reads_all and
         acts_record follows the v6.6 prompt when not set, as before. retriever_name is written on run_start as a
         recorded run writes it (None: not written, for the replay of an older log). provider (B): the Sandbox road; the
@@ -438,6 +440,7 @@ class LiveSession:
         self.staff_names: dict[int, str] = {}  # final order 38b, D: a staff line's display name, beside the chat
         self.staff_has_chat: str | None = None  # final order 38b, B: the person whose reply took the chat
         self.case_close = case_close  # final order 46: a person on shift closes a hand-over or complaint case
+        self.guest_staff = tuple(guest_staff)  # final order 50 v2: names on shift in every chat; no model reads them
         self.preferred_language = record["subscriber"].get("preferred_language")
         self.recorded_languages: list[dict[str, Any]] | None = None  # final order 26, C: set by replay_session only
         self.notes: list[str] = []  # the guard's estimate lines
@@ -493,6 +496,7 @@ class LiveSession:
                                **({"agreed_sentences": True} if agreed_sentences else {}),  # final order 25b-1
                                **({"one_handover": True} if one_handover else {}),  # final order 38b
                                **({"case_close": True} if case_close else {}),  # final order 46
+                               **({"guest_staff": list(self.guest_staff)} if self.guest_staff else {}),  # order 50 v2
                                **({"provider": provider} if provider is not None else {}))
         self._open()
 
@@ -922,7 +926,7 @@ class LiveSession:
     # --- E: a hold that waits for a person ---------------------------------------------------------------------
 
     def on_shift(self) -> tuple[str, ...]:
-        return tuple(self.coordinator.facts.get("human_agents_on_shift") or ())
+        return tuple(self.coordinator.facts.get("human_agents_on_shift") or ()) + self.guest_staff  # order 50 v2
 
     def _find(self, case_id: str) -> Case:
         case = next((c for c in self.cases if c.id == case_id), None)
@@ -1156,6 +1160,7 @@ def replay_session(path: str | Path, into: str | Path, facts_by_code: bool | Non
                           answer_beside_gap=bool(config.get("answer_beside_gap")),  # final order 36
                           one_handover=bool(config.get("one_handover")),  # final order 38b
                           case_close=bool(config.get("case_close")),  # final order 46
+                          guest_staff=tuple(config.get("guest_staff") or ()),  # final order 50 v2
                           **runs.recorded_care_prompt(config, "prompt_version"))
     session.recorded_references = [e["entity_id"] for e in events if e["action"] == "complaint_reference_issued"]
     if session.reply_follows_message:  # final order 26, C: each turn's language from the log, never the masked text
```
