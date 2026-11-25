# Working brief: onyx-hackathon-build

Updated 2026-11-25 (Opus, wrap). Handover for the next session.

## Objective

Finish final order 21 (`docs/work-orders/2026-11-24-final-order-21-done-acts-record-and-prompt-v6-6.md`) on branch `final-done-acts`. Read the interim report-back first: `docs/report-back/2026-11-25-final-order-21-done-acts-interim.md`.

## Next moves

1. Fix the 31 suite failures. 30 are old tests that start a live session or a record without naming a prompt and now get v6.6 (their replies lack `denies_recorded_act`): pin `prompt="v6.5"` in their helpers (`test_final_order_17a._session`, 14k, 17c, 17e, `test_live_failures_20` test 9, `test_prompt_v6_5` test 8), as 17e did. One: `test_gate_proof.py::test_six_cases[recorded-act:met_en]` (the new row's met case). Full suite to a log file, 0 failed.
2. `scripts/gate_stops.py` in the background to a log (about 10 minutes): 58 old, 59 new, every one caught.
3. Ask Iyas for a fresh short-term Sandbox key (one line). Then `uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order21.py --run` with the key in the process environment only; U5 en first; `progress.txt` must grow every 5 minutes. Then `--print` (a new file, never overwriting), sha256, force-add prints, `progress.txt`, `check.log`.
4. Full report-back (with the order's "Known and left" list word for word), suite line again, PR into `final`. Stop.

## Open questions (hq)

1. Order 18 report-back: keep the flag; more S1 runs (Sandbox free until 2026-11-28 23:59 CET)?
2. Order 15 report-back: old rows from the Governed (C3) table or C5; S4 English ungoverned notice shown in Arabic.
3. Order 16 report-back: chunk-form cites (V7, V8), two Arabic INSUFFICIENT_EVIDENCE misses. Still open: P5 runner check (17e), K05 (17d).
