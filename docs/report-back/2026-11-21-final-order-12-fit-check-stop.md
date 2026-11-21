# Final order 12: fit-check stop (interim) (Opus, 2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-12-cancel-withdraws-hold-2026-11-21.md`.
Status: **stopped at fit-check line 2**, as the order says. No code changed, no test written, nothing spent.

## Fit check

1. **Branch: passes.** `final-cancel` cut from `origin/final`. `git log --oneline -3`:
   ```
   8529b83 Merge pull request #11 from SHRA1M/final-person
   394c59b Merge pull request #10 from SHRA1M/final-typed
   c24c210 Final order 11: T11 and T07 re-run once on prompt v6.2 (USD 0.45), report-back, changelog
   ```
2. **What is cancelled: FAILS. No field names it.** Every arg of T02's `propose_change`
   (`runs/check-order10/typed-2026-11-20/T02-S1-en.jsonl` line 22):
   ```
   target = 'subscriber'
   clause_ids = ['tdra-cpr-v2-en:13.6', 'tdra-cpr-v2-en:4.3']
   quote = 'the concerned Licensee shall act with immediate effect to suspend the concerned service and the accrual of further charges.'
   rationale = 'The subscriber withdrew the UK roaming bundle request (ROAM-UK-7D) before any one-time passcode was completed. ...'
   deadline = None
   change = 'cancel'
   basis = None
   services = None
   kept = None
   content = None
   languages = None
   sku = None
   price_aed = None
   notice_days = None
   opt_out_route = None
   effective = 'immediate'
   retention_offer = False
   consumer_complaint = False
   message = 'Understood. Your request for the UK roaming bundle (7 days) is cancelled with immediate effect. ...'
   language = 'en'
   ```
   `sku` exists in the tool definition but the model left it null. The product is named only in free text
   (`rationale`, `message`). By the order's rule, matching on free text would be a guess.
3. **Is the product active: passes.** `onyx/data/demo.json` keeps `account.services_on_account` (a list of SKUs) for D1;
   the gate already reads it (`onyx/gate.py:422`, F-2 ruling 2026-11-20). S1 has no such list and its `plan` reads
   "postpaid mobile, no roaming bundle active", so ROAM-UK-7D is not active for S1.

## Also seen (fact, not a fix)

- T02 had **two** hold cases open for the same sale when the cancel came: C-1 (line 12) and C-2 (line 18), both
  `propose_sale` of `sku = ROAM-UK-7D`. A third, C-3 (line 30), opened after the cancel.

## Question for hq (one)

The cancel carries `sku = None`. Which rule should the build use to find the waiting sale? For example:
(a) match only when the cancel's `sku` equals the sale's `sku`. T02 as recorded would then withdraw nothing,
and the re-run proves the fix only if the model fills `sku`. Making `sku` required would mean changing the tool
definition, which this order does not allow;
(b) an allowed cancel with `sku = None` withdraws every open `propose_sale` hold in the session;
(c) something else hq rules.

## Not run

Tests, the build, the full suite, the paid run, replay and `gate_stops.py`. Branch `final-cancel` exists locally with no
commits and is not pushed.
