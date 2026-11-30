# Working brief: onyx-hackathon-build

Updated 2026-11-29 (Opus, wrap, on `final`). Handover for the next session.

## Objective

Order 36 is closed: accepted by Fable, PR #54 and the label change PR #55 merged into `final`. Next is the freeze tag.

## Open questions

1. The freeze tag and the steps after it: by the freeze rulings in hq. No order for it in this repo yet.

## Next moves

1. Iyas hands `docs/report-back/2026-11-29-order-36-read-section-10.md` to hq.
2. Wait for the tag order; build it in a fresh session.

## Notes

- Before any paid part, print free memory; this PC sits near 4,900 MB with everything closed.
- The live server needs `uv run --with sentence-transformers==6.2.0`.
- The full suite runs one file per process: `docs/report-back/order36-suite/suite.sh`.
- CI `reproduce` is red from the GitHub billing block, not the code.
