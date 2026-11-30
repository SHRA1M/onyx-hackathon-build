# Working brief: onyx-hackathon-build

Updated 2026-11-30 (Opus, wrap, on `final-sweep-recorded`). Handover for the next session.

## Objective

Orders 39a and 39b are built and reported. Fable reads 39b's print for bar line 3 and rules whether the sweep may be said. Then the freeze tag.

## Open questions

1. PRs #56 (39a) and #57 (39b) into `final`: not merged; the permission check refused `gh pr merge`. Iyas merges.
2. Fable's read of 39b: the 6 alone flags and the 19 V flags (bar line 3, wrong at most 1).
3. The freeze tag and order 38 (bigger pages): by the hq rulings; no order in this repo yet.

## Next moves

1. Iyas: `gh pr merge 56 --merge && gh pr merge 57 --merge`, then hands `docs/report-back/2026-11-30-final-order-39b-sweep-recorded.md` to hq.
2. Next session: `git checkout final && git pull`, then the next order from hq.

## Notes

- Before any paid part, print free memory; this PC sits near 4,900 MB with everything closed.
- The live server needs `uv run --with sentence-transformers==6.2.0`.
- The full suite runs one file per process: `docs/report-back/order36-suite/suite.sh`.
- CI `reproduce` is red from the GitHub billing block, not the code.
- A sweep over a recorded log costs about USD 0.10 to 0.21 (16 calls, our key).
