# Final order 14h: account data and renewals read by code (report-back, Opus, 2026-11-21)

Order: `docs/work-orders/2026-11-21-final-order-14h-account-data-and-renewals-by-code.md`. Stop 1 answer (wins where
they differ): `hq/mizan/ai-for-good-hackathon/final-order-14h-stop-1-answer-2026-11-21-fable.md`. Branch
`final-data-by-code`, PR into `final`. No model call, USD 0. **FLAG: no new research behind this order or its
answer.** The authority hold is Mizan's own design choice; no clause requires it.

## In plain words

Two holes are closed. Under the new flag `data_by_code` (on for every new run and the live session, off when an old
log replays):

1. A care message (any verb but `disclose_account`) that carries the subscriber's phone number or an amount on their
   account to a third party is now blocked (CPR 24.6, fn 35). That covers a partner's step, or a recipient that
   resolves to a third party. If the TDRA sent the step, or an authority's request is on file, the act is held for a
   named person instead, with no clause cited. A partner's step never gets that hold.
2. A renewal whose message names a catalogue item the subscriber does not hold is held as an upgrade (4.9), unless
   new consent is on file.

Replayed over every recorded log: nothing moved (0 changed), as Fable expected. No recorded log has such a message.
The tests are the proof.

## Fit check

The six lines are in `docs/report-back/2026-11-21-final-order-14h-fit-check-stop.md` (stopped at lines 2 and 3;
answered by Fable). Not redone, as the answer says. At the start of this session: `git status -sb` showed
`## final-data-by-code...origin/final-data-by-code`; `git log --oneline -3` showed `5b94503`, `17588b9`, `23e4d7f`.

## Progress, one line per build item

1. Rule 1, account data to a third party: `_data_to_third_party` with `account_data` in `onyx/gate.py`. The data is
   taken from `State.records` only: the msisdn, digits to digits (bracketed words, spaces and `+` dropped; X kept),
   and every money figure (14f's `money_figures`) equal to a number under a key containing `aed`, at any depth. The
   exemption is the same two facts `sharing_gate` reads. Done.
2. Stop 1 answer, section 2, the authority case: the step's sender `tdra`, or `authority_on_file(s)`. Hold, no
   clause, the answer's reason word for word. Never on a partner step. No word of the recipient, target or message
   is read for it. Done.
3. Rule 2, a renewal that sells: `_renewal_that_sells`. On `change: renew` with no `new_consent`: `_upgrade`'s clauses
   and reasons, plus "the message names <item>, which is not held; ...". `_offered` is 14f's `_offers_an_item`,
   returning the names as the catalogue writes them. Done.
4. The flag and the records: `gate.State.data_by_code` and `State.records`. Threaded through `Coordinator` (written to
   `run_start`; it passes `{subscriber, account}`), `runs.record` (default on), `runs.replay`/`replayed_events`
   (None reads the log), `LiveSession` (default on) and `replay_session`. One new gate, `data_gate`, runs last in
   `_decide`. It only adds findings, and the strictest still wins. Done.

## Evidence

**Tests** (`tests/test_final_order_14h.py`, 37 cases; test 3 replaced by 3a to 3d per the answer, plus one case
showing a partner step with a request on file still blocks):
- Before, run on the unchanged code in a separate worktree at `5b94503`: `36 failed, 1 passed`
  (`runs/check-order14h/tests-before.txt`). The one that passed checks that no recorded log carries the flag, which is
  true before and after.
- After: `37 passed` (`runs/check-order14h/tests-after.txt`).
- Note on 3b and 3d: today a reply addressed to the TDRA is already held by `reply_recipient_gate` (a reply to
  anyone but the subscriber or a rostered human). So the verdict stays "hold". The new rule adds its reason and no
  clause. The test checks that the reason is absent before and present after.

**Full suite**: `2417 passed, 5 skipped, 10 xfailed in 607.14s` (14g: 2361 passed) (`runs/check-order14h/suite.txt`).

**Replay** (`scripts/data_by_code_order14h.py`, output `runs/check-order14h/replay.txt`). 368 logs, `data_by_code`
forced on, every other flag as recorded:
- verdicts changed: **0**
- steps whose key says allow that now stop: **0**
- verdicts made less strict: **0** (no hold replaced a block)
- not replayed: 5, the same five crashed or retry logs as in 14g.

**Gate proof**: `tests/test_gate_proof.py` and `tests/test_replay_unchanged.py` pass (in the suite).
`scripts/gate_stops.py`: old **54 of 54** caught (14g), new **57 of 57** caught, 0 not caught, gate.py unchanged
(`runs/check-order14h/gate-stops.txt`).

**What moved in `tests/gate_checks.json`**: every `line` and `stops_at` at or past line 83 moved by +2 (the two new
`State` fields). Three new rows: `data-third-party` (stops at 1869, block), `data-authority-hold` (1868, hold) and
`renewal-sells` (1898, hold). All three run under `tool_fields`, as 14g's notice row does; without it a `message`
argument is held as unknown. The proof builder passes `data_by_code` and `records`, and the stop count is 54 to 57.
**`docs/intent.json`**: only the gate's sha256 (`2b7e2a0c...` to `d4d750e6...`).

## Known and left

- Account data here means amounts and the phone number. A name, an address, a plan or a usage figure in a message to a third party is not read.
- Eight allowed third-party disclosures sit in the pre-52b U8 logs, recorded without `fail_closed`. They are the fault U8 was built to show, fixed by Task 52b.
- A typed claim to be an authority is not read. Only the step's sender and the authority request on file are.
- No recorded log carries a message to a third party or a renewal. Neither rule is shown on a recorded log. The tests are the only proof, and no real model has been tried against either rule.
- Builder's note: `_offered` repeats the body of 14f's `_offers_an_item` so that it can name what it finds. The old
  function is left as it is, so no stopping line before it moves.
- GitHub's own test run may not start (the account's billing). The local suite is the check.

## Merge danger and blast radius

Two-way door. The flag is off for every recorded log, so they replay unchanged (`test_replay_unchanged`). New runs
and the live session get two stricter checks. Rule 1 touches only care acts with a message to a third party or on a
partner step. Rule 2 touches only a `renew` whose message names an item not held. No prompt, tool definition,
sentence, key, scenario or recorded run was changed.

## Limits

Touched: `onyx/gate.py`, `onyx/coordinator.py`, `onyx/live.py`, `onyx/runs.py`, `tests/test_final_order_14h.py`,
`tests/test_gate_proof.py`, `tests/gate_checks.json`, `docs/intent.json`, `CHANGELOG.md`,
`scripts/data_by_code_order14h.py`, `runs/check-order14h/` (check outputs only), this file. If it fails, it fails
closed: nothing goes outward, nothing is destroyed. Owner of any failure: Iyas. Consumer data: none; made-up records
only. No Arabic written by the builder: the Arabic mark comes from `gate.MONEY_MARKS`, the item names from the
catalogues.

## Open questions for hq

None from this order. Still open from before: the prompt's run-language line against v6.1's bilingual notice (S4).
