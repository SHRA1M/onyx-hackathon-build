# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus, wrap). Handover for the next session.

## Objective

Final order 14h (account data to a third party, and a renewal that sells, read by code). Fit check done and stopped; waiting for hq's answers. No model call, USD 0. PR into `final` due 2026-11-23 10:00 Amman.

## State

- Branch `final-data-by-code` (from `final` plus the 14g wrap commits), not pushed.
- Interim report-back with four questions: `docs/report-back/2026-11-21-final-order-14h-fit-check-stop.md`.
- `tests/test_final_order_14h.py` drafted, not committed, not run (needs `data_by_code` and `State.records`).

## Open questions

1. 14h line 2: 8 allowed third-party disclosures in pre-52b U8 logs. Read as confirmed?
2. 14h line 3: a reply to the TDRA resolves to third_party. Block it (a) or exempt the authority (b, and how code knows)?
3. coordinator, system, human, staff, judge: the operator's own?
4. Replay will likely show 0 changes: acceptable?
5. Older, for hq: the prompt's run-language line vs v6.1's bilingual notice (S4).

## Next moves

1. Iyas brings hq's answers; build 14h test first (fail, then pass), replay, gate_stops, remap gate_checks, report-back, PR.
2. Before order 15's paid run: merge `final` into `final-rerecord`.
