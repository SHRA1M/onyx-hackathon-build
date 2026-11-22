# Working brief: onyx-hackathon-build

Updated 2026-11-22 (Opus, wrap). Handover for the next session.

## Objective

Final order 14k is built on `final-notice-reask` and stopped before its paid check. Spend USD 0.

## State

- Branch `final-notice-reask`, committed and pushed; no PR yet.
- Interim report-back: `docs/report-back/2026-11-22-final-order-14k-interim-before-paid-check.md`.
- Paid check script: `scripts/reask_check_order14k.py` (`--estimate`, `--run`, `--prints`). Estimate USD 2.08, cap USD 2.50.

## Open questions

1. Five tests fail on `final` since 14j's check logs were committed; they also block `gate_stops.py`. Fix first?
2. Go for the paid check?

## Next moves

1. Hq answers the two questions.
2. Fresh session: run the paid check, write `--prints`, finish the report-back, PR into `final`.
