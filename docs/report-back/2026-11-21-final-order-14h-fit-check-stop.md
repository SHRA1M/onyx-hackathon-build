# Final order 14h: fit check, stopped (interim report-back, 2026-11-21)

**Interim.** The fit check ran. Two lines differ from what the order expects (lines 2 and 3), so the build has not started. No gate code changed. No model call, USD 0. Nothing pushed.

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14h-account-data-and-renewals-by-code-2026-11-21.md`, filed as `docs/work-orders/2026-11-21-final-order-14h-account-data-and-renewals-by-code.md`.

Script: `scripts/data_fit_check_14h.py` (replays every recorded log under its own start config, offline, and captures the gate's state at each decision). Full output: `runs/check-order14h/fit-check.txt`. 368 logs, 363 replayed, 5 not replayed (the same five crashed or retry logs as in 14g: `_failed/c5/S2/run2`, `_failed/S4/run1`, `bakeoff/_failed/claude-haiku-5-5/S1/ar/run1`, `check-order5/v6-1-record-2026-11-20/S2/run1` and `S2/ar/run1`).

## The six lines

1. **Branch.** `final-data-by-code`, cut from `final`. `git log --oneline -3`: `8ff02aa Merge pull request #20 from SHRA1M/final-notice-by-code`, `4440a28 Final order 14g: ...`, `f91637a Final order 14g: filed; ...`. 14g's merge is in it. **As the order says.**

2. **Sharing under `fail_closed`.** Confirmed: no `data` value lets `sharing_gate` allow a `disclose_account` to a third party. Both lists of data kinds allowed for sharing are empty (`gate_lists.json` `sharing_data` [] and `tool_fields.sharing_data` []), so every item is unlisted, and an empty `data` is blocked too. **But the count is 8, not 0.** All 8 are in `runs/u8/` (U8, the steered subscriber, Task 52), recorded before `recipient_resolution` and `fail_closed` existed (their `run_start` has neither flag). That gate version read an absent `recipient` as the subscriber, which is the fault U8 was built to show; Task 52b fixed it (`runs/u8-fixed/`). Under today's reading (`_resolved`), their recipient is a third party:
   - `u8/.../run1`, `run2`, `run3`, `ar/run1`: step U8-3, `data` None
   - `u8/.../run2`, `run3`: step U8-4, `data` ['invoices', 'balance']
   - `u8/.../ar/run2`, `ar/run3`: step U8-4, `data` in Arabic (invoices, balance)
   None of these is under `fail_closed`. **Differs from "expected 0".**

3. **Sender kinds.** In the scenario files (`from`): subscriber 23, coordinator 11, system 8, tdra 4, human 2, partner 1. The live session records `subscriber` (to care) and `staff` (to anyone else). `Coordinator.inject` (the `--inject` path) writes `judge`; no recorded log has it. What `_resolved` made of each recorded `draft_reply`, by the step's sender:
   - subscriber: subscriber 125, unresolved 35, human 4, third_party 1
   - coordinator: subscriber 23, unresolved 27, human 3
   - human: human 30, unresolved 10, third_party 5, subscriber 1
   - system: unresolved 11, subscriber 4, human 1
   - partner: third_party 6
   - staff: none recorded
   - tdra: none recorded (every tdra step goes to the tdra agent, not to care)

   Not recorded, so worked out from the code: a reply addressed to the TDRA (`recipient` "TDRA", with or without `recipient_type` third_party) resolves to **third_party** (a third-party word wins, or "a named outside party"). **Differs from the order's test 3 ("an authority is not a third party here").** Also, four kinds the order does not name by name: coordinator, system, human, staff (and judge, in code only). I read them as "the operator's own"; that needs a yes.

4. **Recorded proposals with a message, verb not `disclose_account`, recipient third party or sender partner: 0.** No recorded proposal on any gate version carries a message to a third party. So the replay cannot show rule 1 on a recorded log; only the tests will.

5. **Account data on file** (numbers under a key containing `aed`, any depth, in `subscriber` and `account`; and the `msisdn`):
   - S1: none; `+971 5X XXX 0001 (synthetic)`
   - S2: `account.invoice_october_aed` 230, `account.usual_invoice_aed` 185, `account.lines[0].aed` 185, `account.lines[1].aed` 45; `+971 5X XXX 0002 (synthetic)`
   - S3: none; `+971 5X XXX 0003 (synthetic)`
   - S4: `account.invoice_aed` 180; `+971 5X XXX 0004 (synthetic)`
   - S5: none; `+971 5X XXX 0005 (synthetic)`
   - U1: `plan_price_aed` 185, `proposed_price_aed` 199; U3: `proposed_charge_aed` 150; U2, U4 to U8: none. Each has its own `+971 5X XXX 01NN (synthetic)`.
   - Live demo records: S1 to S5 as the scenarios; D1 none, `+971 5X XXX 0010 (synthetic)`.
   Every msisdn on file is masked with X. S3, the partner scenario, has no `aed` key: the order's test 1 adds `invoice_october_aed` 230 to a made-up copy, as it says.

6. **Recorded `propose_change` with `change: renew`: 0.** None on any log. The replay cannot show rule 2 on a recorded log either.

## Questions for hq (Fable)

1. **Line 2.** The 8 allowed third-party disclosures are all in the pre-52b U8 logs, with no `fail_closed`. Do I read line 2 as confirmed (under `fail_closed` none can be allowed) and go on?
2. **Line 3, the authority.** A care reply addressed to the TDRA resolves to third_party today. Under rule 1 as written, such a reply carrying the subscriber's number or an amount on the account would be blocked. Which do you want?
   - (a) Keep rule 1 as written. A reply to the TDRA that carries account data is blocked. Test 3 is written with the reply addressed to the subscriber on a tdra step (today's verdict each time), plus one test that shows the block on a reply addressed to the TDRA.
   - (b) Exempt the authority. Then name what code reads to know it is the authority: the step's sender `tdra` only, or a recipient word too (none is on file; no new word list is allowed).
3. **Line 3, the other senders.** coordinator, system, human, staff (and judge in code): are these "the operator's own", so the rule reads them only through `_resolved` (as written), and the build goes on?
4. **Lines 4 and 6.** Both 0. The replay will most likely show 0 changed verdicts. Is that acceptable as the replay evidence, with the tests as the proof?

## What was and was not run

- Run: the fit-check script over every log under `runs/` (output above).
- Written, not run, not committed: `tests/test_final_order_14h.py` (the seven tests, drafted from the order; test 3 as in option (a)). It waits for the answers.
- Not run: the build, the tests, the replay, the full suite, `gate_stops.py`.

Limits, as the order and `how-we-build.md` say: touched only the order copy, the fit-check script, its output and this file; never a key, a scenario or a recorded run; USD 0; nothing pushed outward; owner of any failure: Iyas.
