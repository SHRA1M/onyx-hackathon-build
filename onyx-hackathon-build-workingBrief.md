# Working brief: onyx-hackathon-build

Updated 2026-11-23 (Opus, wrap). Handover for the next session.

## Objective

Order 16 is done: 40 runs on `final-unseen-2` (`58c489d`, pushed), USD 11.55. Next is order 15.

## Open questions (hq)

1. Order 16 report-back `docs/report-back/2026-11-23-final-order-16-second-unseen-set.md`: the chunk-form cites (V7, V8), the two Arabic INSUFFICIENT_EVIDENCE misses, and whether `final-unseen-2` goes to a PR.
2. Still open: P5 runner check (17e), K05 (17d).

## Next moves

1. Order 15's paid run on `final-rerecord`, after hq's go (run lines in the background file).
2. Launch any live run with `uv run --with sentence-transformers==6.2.0`: without it the retriever refuses every run.
