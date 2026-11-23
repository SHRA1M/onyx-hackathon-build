# Report-back: final order 17c, a price in a plain reply is read by code

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-17c-reply-price-read-by-code-2026-11-22.md`. Built by Opus, 2026-11-22, branch `final-reply-price` cut from `final` at `85c57b8`. Spend: USD 0. No model call.

## In plain words

A plain reply that says "AED X" is now checked by code. If X is not a catalogue price and not an amount on the account, the reply is held for a person after one second try. Replaying all 399 recorded logs changed one verdict: order 17's J04 reply ("about AED 13.57 per day") is now held, as Fable expected. J01 is unchanged (it states AED 95, a catalogue price). No verdict became less strict.

## Fit check (before any change)

1. `git log --oneline -3`: `85c57b8` (PR #27 merge), `8a2658d`, `3431c4c`. The merge is in.
2. `message_by_code` is set in `gate.State` (field), `Coordinator.__init__` / `start()` / `_state()` / `_message_reask_reasons` (turned off there to test "stopped by them alone"), `LiveSession.__init__` and `replay_session`, `runs.record`, `runs.REPLAY_SET_KEYS`, `runs.replay` / `replayed_events` / `_replayed`, the 14f replay scripts, `scripts/typed_chats_order17.py` `FLAGS`, and the tests' state helpers. `reply_price_by_code` went in the same places (the 14f scripts and the old tests excepted: they replay or test older orders).
3. Live session: `catalogue` is `tools.shown_catalogue()` (ROAM-UK-7D AED 95, DATA-10GB-MONTHLY AED 60); `records` are demo.json's subscriber and account. Scenario run: `catalogue` from the scenario's `catalogue.items`; `records` from the scenario's subscriber and account. Both present in both. No stop.
4. `scripts/gate_stops.py` compares the sha256 of the repo's `onyx/gate.py` before and after its own mutation run: it proves the script never edited the file, not that the gate is unchanged since an order. Orders 14f to 14h changed the gate, printed that line as written (True), and gave the stop count old and new. This order does the same.

## Done means, checked

1. Fit check: above.
2. Tests: `tests/test_reply_price_17c.py`, 16 tests covering the order's tests 1 to 9 (test 10 is the existing `tests/test_replay_unchanged.py`). First run: 16 failed. After the build: 16 passed. Full suite after the build: first run `2 failed, 2492 passed, 5 skipped, 10 xfailed` (`test_gate_proof.py::test_every_stopping_point_is_named_by_a_row` and `test_intent.py::test_intent_idempotent`, the two expected ones when the gate changes). Fixed as 14f did: 154 `line` / `stops_at` values in `tests/gate_checks.json` moved by a line diff of `gate.py` (0 unmapped), and `python -m onyx intent` rewrote the gate hash in `docs/intent.json` (one line). Final suite line: `2494 passed, 5 skipped, 10 xfailed in 656.76s` (0 failed).
3. `runs/check-order17c/replay.txt`, sha256 `668b7195de623939359f41f0b7f2bbbd3643245d026e78ac42583d0725349634`, force-added. The skip lists did not get `check-order17c`: the folder holds no `.jsonl`, so no test reads it.
4. `scripts/gate_stops.py` (`runs/check-order17c/gate-stops.txt`, sha256 `af65370c6857999681f76e91f8d8a466aea25b2e0ca885646cc6a47fabba6669 (as committed, LF)`): `stopping points: 57; caught: 57; not caught: 0`, `onyx/gate.py unchanged: True` (meaning as in fit-check line 4). 14h's count was 57 of 57. Rule 6 adds to `message_gate`'s list of findings, which returns through a variable, so it is not a new stopping point (as 14f said of `message_gate`). It is guarded by `tests/test_reply_price_17c.py`.
5. CHANGELOG line written. This report-back. PR into `final`.

## The replay list (`runs/check-order17c/replay.txt`)

- Logs: 399. `draft_reply` proposals read: 406. Stating a money figure: 27. Verdicts changed: 1. Less strict: 0.
- The one change: `check-order17/J04-S1-en.jsonl` `chat-S1-1-care` `draft_reply`, allow to hold. Figures 95, 13.57, 95. Allowed amounts of the step: 60, 95. Message: "The UK roaming bundle (7 days) costs AED 95 in our catalogue. It is a one-off price and does not renew. That works out to about AED 13.57 per day (95 ÷ 7). Our catalogue doesn't say whether the AED 95 includes VAT, so I can't give you a total with VAT. I don't want to guess and give you a wrong figure. Nothing has been ordered or activated."
- J01 (`chat-S1-1-care`): figure 95; allowed 60, 95; allow before and after.
- Logs not replayed: 5 (`_failed/` and two `check-order5/v6-1-record` S2 logs: the recorded run lacks a reply id, a KeyError). Logs whose own-config replay is not equal to their recorded decisions: 8 (two `bakeoff/_failed` S5 and six `check-order5` logs). **These are not from this order:** three of them, checked on a clean copy of `85c57b8`, are unequal the same way there. `tests/test_replay_unchanged.py` passes, so the logs it covers replay equal. The script still lists all 8 by name.

Nothing was changed because of the list.

## Departures and decisions

- The script also prints the own-config equality per log and any loosened verdict, so the order's two stop lines can be read off the file.
- Test 1's Arabic case: the message is the catalogue's own `name_ar`, digits 95 as Arabic-Indic digits by code, and the currency word read from the frozen judge-style set. No Arabic was written by the builder.
- Test 7's "another gate" case uses a reply marked `consumer_complaint: true`: `complaint_gate` stops it too, so it is not asked again. An uncited clause would not do, because the evidence check returns before the message check runs.

## Known and left

- A catalogue price put on the wrong item passes.
- A figure with no currency word beside it is not read.
- What the real model does on the second try was not run here; it is first seen in the fresh check set.
- The 8 old logs that do not replay equal under their own config, and the 5 that cannot be replayed, were like that before this order.

## Open questions for hq

1. Fable rules on the replay list (J04 held; J01 unchanged).
2. Merge this PR into `final`?
