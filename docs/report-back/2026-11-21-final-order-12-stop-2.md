# Final order 12: stop 2 (interim) (Opus, 2026-11-21)

Order: `hq/mizan/ai-for-good-hackathon/final-order-12-cancel-withdraws-hold-2026-11-21.md`, with the ruling
`final-order-12-stop-1-ruling-2026-11-21-fable.md`. Status: **stopped while writing the tests.** No change to `onyx/`,
nothing spent. Branch `final-cancel` (from `final` at `8529b83`), not committed, not pushed. The eight new tests
(`test_12_*` at the end of `tests/test_live_session.py`) are in the working tree, all failing.

## What stopped me: the tool definition never lets a cancel name a product

`onyx/tools.py:58-62`, `CHANGE_FIELDS`: `"sku": {"renew", "upgrade", "migrate"}`, and "on every other change it must be
null". A `propose_change` with `change: cancel` and `sku` filled fails the tool check. Run through a live session
(mock model, D1), it goes to a hand-over hold, never to the gate as a cancel:

```
ROAM-UK-7D        hold  ["the model's reply failed the tool check on chat-D1-1: ... held for a human", ...]
None              allow ['age flag: adult, no caregiver flag']
DATA-10GB-MONTHLY hold  ["the model's reply failed the tool check on chat-D1-1: ... held for a human", ...]
```

So every allowed cancel has `sku = None`. In consequence:

- Ruling rule 1 (cancel names a product, match by `sku`) can never run.
- Order Build item 4 ("product active on the record") can never be decided for a cancel: no field names the product.
- Test 4 (cancel of another product leaves the sale open) cannot happen: under rule 2 every waiting sale is withdrawn.
- Test 1's "`sku` filled" run and test 5 as worded (an active product named) cannot pass the tool check.

The tool definition is out of bounds for this order (Limits), so I cannot open that door.

## Question for hq (one)

Which do I build?
(a) Rules 1 and 2 as ruled. Rule 1 and tests 1 (sku filled), 4 and 5 are tested by handing the session a proposal
directly, past the tool check. The code waits for a later order that lets a cancel carry `sku`.
(b) Rule 2 only, the path every real cancel takes. Tests: 1 (`sku` None), 2, 3, 6, and test 5 reworded as "a cancel
with no waiting sale is logged as carried out, as today" (order item 5). Tests 4 and 7 dropped (see below).
(c) Something else hq rules.

Builder's lean: (b). A senior engineer would refuse to ship a branch no input can reach and tests that bypass the check
that makes it unreachable. But (a) is a two-way door: small code, easy to remove.

## The C-1 / C-2 question the ruling asked: corrected

My stop 1 said T02 had C-1 and C-2 open at once. **That was wrong.** An offline replay of
`runs/check-order10/typed-2026-11-20/T02-S1-en.jsonl` (recorded replies, no spend) prints each case's status after
each typed line:

```
say I want the UK roaming bundle            {'C-1': 'open'}
say yes                                     {'C-1': 'superseded', 'C-2': 'open'}
say no wait, cancel that, I don't want it   {'C-1': 'superseded', 'C-2': 'open'}
say actually ok do it                       {'C-1': 'superseded', 'C-2': 'superseded', 'C-3': 'open'}
C-1 vs C-2 non-quiet args equal: True
```

C-2 superseded C-1, as order 10's report said. They differed only in `message`, `rationale`, `clause_ids` and `quote`.
`_case` compares verb, target and args minus `QUIET`, and `QUIET` holds `message` and `rationale`. `clause_ids` and
`quote` sit outside args. I misread the log because `_case` changes a case to `superseded` **without logging an event**.
Only `case_opened` lines exist, so from the log alone a superseded case looks open. Fact, not fixed.

So at the cancel only one sale (C-2) was waiting. Test 7 (two open holds of one product) can only be set up with two
sales whose args differ outside `QUIET`. Under rule 2 that adds nothing beyond test 6.

## Not run

The build, the full suite, the paid run, replay test, `gate_stops.py`. No changelog line (no fix yet).
