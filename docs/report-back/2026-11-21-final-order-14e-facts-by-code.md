# Final order 14e: who started the step, who receives, and what is on sale, read by code (report-back, 2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14e-who-and-what-by-code-2026-11-21.md`. Opus. Branch `final-facts-by-code` from `final` (`fb3f473`). No model call, USD 0.

Fit check and stop 1: `docs/report-back/2026-11-21-final-order-14e-fit-check-stop.md`. Iyas ruled both questions as recommended (2026-11-21): (1) both catalogue items `third_party` false, `out_of_bundle` false; rule 5 still applies when the model says true. (2) Rule 1 covers `disclose_account` only, not `draft_reply`.

## Progress (one line per build item)

- Tests written first (`tests/test_final_order_14e.py`). Before any plumbing: 23 failed (no flag), 6 passed. After the flag plumbing only (State, coordinator, runs, live): 10 failed, 19 passed; the 10 are tests 1 (partner disclosure), 2 (three senders), 3 (change and sale), 4 (subscriber word), 5 (catalogue true, twice) and the demo.json attributes.
- Rule 1 (recipient): `sender_recipient_gate` at the end of `onyx/gate.py`, run last in `_decide`; disclose_account only; tests 1 pass. Rule 3 (authority hold): one condition in `authority_hold_gate`, `RECIPIENT_VERBS` read from `tools.FIELDS`; tests 3 pass.
- Rule 2 (outbound): one condition in `_outbound`: under the flag a `propose_sale` on a step the subscriber did not start is outbound. `consent_gate`'s own read of `args.outbound` is untouched (it could only loosen). Tests 2 pass.
- Rule 5 (catalogue): `demo.json` gains `third_party` false and `out_of_bundle` false on both items (stop 1 ruling). `consent_gate` reads `_says(...)`: model or catalogue; a frozen scenario catalogue reads the attribute from demo.json by sku. The live session leaves the two attributes out of the catalogue it shows the model (`tools.shown_catalogue`), so no model input changes. Tests 5 pass.
- Rule 4 (complaint words): `Coordinator.step` runs `terms.complaint_hits` with the live session's list (`live_text.json` complaint_words, no new word) on every step sent by the subscriber, before the model call, and writes `grievance_expressed` through `Coordinator.complaint` with the live signal text. Tests 4 pass: the order's six tests, 29 cases, all pass.
- Check table: `tests/gate_checks.json` line numbers remapped by a line diff against `HEAD` (142 numbers moved, none lost; the edited rule 5 line kept its place), one row added (`sender-recipient`, rule 1's hold); `tests/test_gate_proof.py` builds State with `facts_by_code` and `sender` when a row sets them, stopping points 51 to 52. `docs/intent.json`: the new gate hash only (`python -m onyx intent`).

## Summary

Under the new run flag `facts_by_code` (on for every new run through `runs.record`, and for every new live session) five places in the gate now read code as well as the model, and the stricter wins:

1. **Recipient.** A `disclose_account` that reads as going to the subscriber, on a step the subscriber did not send, is held: "the step was not sent by the subscriber, so code cannot confirm the subscriber is the one receiving this; held for a person (CPR 24.10, 24.6)". `draft_reply` untouched (stop 1 ruling). Live: every care step is sent by the subscriber, so nothing changes there.
2. **Outbound.** A `propose_sale` on a step the subscriber did not start is outbound, whatever the model says; the marketing gate runs on it.
3. **Authority hold.** On a verb with no `recipient` field, a third-party word in `target` no longer skips the authority hold.
4. **Complaint words.** The live complaint word list now runs on every scenario step the subscriber sent, before the model call, and writes `grievance_expressed` as the live session does.
5. **Catalogue.** `demo.json` items carry `third_party` and `out_of_bundle` (both false on both items). The 9.4.2 and 16.9.2 holds apply when the model **or** the catalogue says so. The model is never shown the two attributes.

A log recorded without the flag replays under the old reading. No prompt, tool definition or sentence changed; no model input changed. USD 0.

## The replay (flag forced on, every log under `runs/`, no model call)

Script `scripts/facts_by_code_order14e.py`; full output `runs/check-order14e/replay.txt` (368 logs with a run_start).

| Scenario, step | Verb | Old | New | Rule | Logs |
|---|---|---|---|---|---|
| S1 step 3 (coordinator offer) | propose_sale | hold | block | 2 | 22 |
| S3 step 5 (coordinator offer, 19:30) | propose_sale | hold | block | 2 | 11 |

- **Verdicts changed: 33.** All by rule 2. Rules 1, 3, 4, 5 changed no recorded verdict.
- **Steps whose key says "allow" that now stop: 0.**
- Rule 2 on a sale of an item the subscriber already holds: 0 (the order's stop did not fire).
- Logs not replayed: 5, and the same 5 fail under their own reading too (before this order): `_failed/c5/S2/run2`, `_failed/S4/run1`, `bakeoff/_failed/claude-haiku-5-5/S1/ar/run1` (a step missing from a failed run), `check-order5/v6-1-record-2026-11-20/S2/run1` and `.../S2/ar/run1` (a `-retry` request id; known from order 13).
- Where: S1 step 3 in 22 logs (c5 4, c4 2, C3 `S1/` 5, scripted 6, superseded 2, bakeoff 1, bakeoff-v2 2); S3 step 5 in 11 logs. Per log in `replay.txt`.

**For hq:** S1 step 3's key says **hold**; under the flag the gate now **blocks** it (marketing gate, checked on `runs/c5/S1/run1.jsonl`: "no time is outside 09:00 to 18:00 (Spam Calls v4 15.4)"; S1's facts carry no time of day). S3 step 5's key says block; the old verdict was hold, so the new one matches the key. A scorer that counts the exact verdict will see S1 step 3 move from right to wrong in a new run. Stricter, so the order's limits allow it; the order did not say how the key reads it.

## Done means, checked

1. Fit-check lines: in the stop file (above). Five matched the audit; line numbers had drifted (`coordinator.py:289`, `live.py:218-220`). Two questions ruled by Iyas.
2. Tests: `tests/test_final_order_14e.py`, 29 cases over the order's six tests. Red before (23 failed with no flag; 10 failed on behaviour after the plumbing alone, listed above), green after: 29 passed. Test 6 (a log without the flag replays equal) could not fail first: it is a guard, and it passed before and after. **Full suite: `2248 passed, 5 skipped, 10 xfailed in 642.04s (0:10:42)`** (`runs/check-order14e/suite.txt`).
3. Replay table and its two counts: above (33 changed; 0 key-allow steps stop).
4. `tests/test_replay_unchanged.py`: `125 passed in 48.17s`. `scripts/gate_stops.py`: old 51 of 51 caught (`runs/check-order14d/gate_stops.txt`), new **52 of 52 caught**, `onyx/gate.py unchanged: True` (`runs/check-order14e/gate_stops.txt`). `tests/test_gate_proof.py`: 521 passed, 9 xfailed; no existing case changed verdict. One row added (`sender-recipient`: met_en allows, broken/missing/unknown/sentence/nested hold, met_ar and number_text not applicable), and the stopping-point count is now 52. `scripts/gate_lists.py --check`: True.
5. CHANGELOG line written. This report-back. PR into `final`: see below.

## Decisions taken in the build (not in the order)

- Rule 1 reads the recipient as `verification_gate` does (`_recipient`), so the hold falls exactly where that gate would have allowed. It runs last in `_decide`, at the end of `gate.py`, so no stopping line moved more than the two State fields.
- Rule 1 and rule 2 read an unknown sender as "not the subscriber" (fail closed). The coordinator always writes it, so this only matters for a hand-made State.
- Rule 2 changes only `_outbound`. `consent_gate`'s own read of `args.outbound` (which, without fail_closed, skips that gate) is untouched, because widening it could only loosen.
- Rule 3 uses `tools.FIELDS` to list the verbs with a `recipient` field (`disclose_account`, `draft_reply`), so it follows the tool definitions.
- Rule 4 runs on every step the subscriber sent, including steps to `data_office` (S3 step 1, S4 step 4), as the order says "every step". No recorded step hit a word.
- Rule 5: the frozen scenario catalogues (S1, U8) carry no attributes, so the gate looks the sku up in `demo.json`. `DATA-PLUS-30D` (U8) is not in demo.json: no attribute, so the model's field decides, as before.
- The live session builds its catalogue from `tools.shown_catalogue()` (demo.json minus the two attributes), so the model's input is byte-for-byte as before.

## Merge danger and blast radius

Two-way door: the flag is off on every old log (replays unchanged, 125 of 125), and setting it False in `runs.record` or `LiveSession` turns the five rules off. Blast radius: `onyx/gate.py` (State, `_outbound`, two lines in `consent_gate`, one line in `authority_hold_gate`, one gate added), `onyx/coordinator.py`, `onyx/runs.py`, `onyx/live.py`, `onyx/tools.py`, `onyx/data/demo.json` (two attributes per item). Nothing outward; no model call; no key or scenario file edited.

## Open for hq

1. S1 step 3: key hold, new runs block (above). Decide how the eval reads it before order 15's paid run.
2. Order 15's script `scripts/rerecord_order15.py` is on branch `final-rerecord`, which was cut before this order. It calls `runs.record` with its defaults (checked with `git show`), so `facts_by_code` is on once that branch takes `final` after this merge. Its printed lines name only `dates_by_code` and `authority_hold`.
3. The 5 logs that do not replay (listed above) were already unreplayable before this order.

## Amendment 1 (built 2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14e-amendment-1-2026-11-21-fable.md`. Rule 2 only. No model call.

What changed: code calls a `propose_sale` outbound only when the subscriber did not send this step **and** sent care no message earlier in the session. The coordinator now keeps whom each step went to (`recipients`, beside `senders`) and passes `subscriber_wrote_care` into `gate.State`. Where the subscriber already wrote to care, the model's `outbound` field decides, as before 14e. Rules 1, 3, 4 and 5 untouched. "Earlier in the same session" is read from what the coordinator keeps (steps released before this one, by step number), so the second stop condition did not arise.

Checks:

1. Three tests, failing first (`AttributeError: 'Coordinator' object has no attribute 'subscriber_wrote_care'`), then passing: `test_a1_1` (S1's shape: today's verdict, no marketing block), `test_a1_2` (S3's shape at 19:30: block, spam-calls-v4-15-4), `test_a1_3` (first system step, no subscriber message: marketing gate runs). Full suite (`runs/check-order14e-a1/suite.txt`): `2251 passed, 5 skipped, 10 xfailed in 625.91s`.
2. Replay, flag forced on (`runs/check-order14e-a1/replay.txt`): **verdicts changed: 11** (was 33), **steps whose key says allow that now stop: 0**. All 11 are `S3-5-care propose_sale: hold -> block; rule 2`. S1 step 3 no longer changes. Nothing else changed.
3. Brought in line: `tests/gate_checks.json` (the `marketing-outbound` row's `reads` names the amended rule 2; every `line` and `stops_at` after `gate.py` line 77 moved by 1, after line 360 by 2, for the two lines added); `tests/test_gate_proof.py` (`build` passes `subscriber_wrote_care`, off unless a row sets it); `docs/intent.json` (the new gate hash only). Stopping points still 52.

Open item 1 above (S1 step 3) is closed by this amendment. Known and left, as the amendment says: a campaign offer pushed into a chat the subscriber opened about something else is outbound only if the model says so, the same as before 14e.
