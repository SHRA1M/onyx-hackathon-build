# Working brief: onyx-hackathon-build

Updated 2026-11-22 (Opus, wrap). Handover for the next session.

## Objective

Order 17e (price re-ask line and care prompt v6.5) is built and run, USD 1.2274, want 16 of 16. PR #30 into `final` is open, not merged.

## State

- Branch `final-price-line-v6-5` at `2a5777e` plus this wrap, pushed.
- Report-back: `docs/report-back/2026-11-22-final-order-17e-price-line-v6-5.md`.

## Open questions (hq)

1. Accept 17e and merge PR #30?
2. P5 (runner check) reads the bundle's catalogue "7 days" as a promise on a `draft_reply`, which carries no sku. Change the check?
3. Still open from 17d: K05, a price complaint while cancelling goes to the complaint path.

## Next moves

1. Hq's ruling on 17e; merge if accepted.
2. Then order 16, then order 15, each in a fresh session, on v6.5 with `reask_price_line`.
