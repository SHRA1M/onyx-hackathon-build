# Working brief: onyx-hackathon-build

Updated 2026-11-22 (Opus, wrap). Handover for the next session.

## Objective

Order 17 ran once (USD 2.2118). PR #25 into `final` is open and must not be merged until hq rules on the five tests.

## State

- Branch `final-judge-set`, committed and pushed.
- Report-back: `docs/report-back/2026-11-22-final-order-17-judge-style-set.md`.
- `final` has 14j and 14k merged (`7eb496b`).

## Open questions (hq)

1. Add `check-order17` to `SKIP_ROOTS` and the flag tests' `FLAG_SKIP`?
2. J06 cancel blocked for the held bundle's own price; J11 reply held for "2 hours"; J08 P3 to be read.

## Next moves

1. Hq answers; if yes, a small session adds the skip, runs the five tests, merges PR #25.
2. Then order 16, then order 15, each in a fresh session with the pre-run amendments.
