# Working brief: onyx-hackathon-build

Updated 2026-11-23 (Opus, wrap). Handover for the next session.

## Objective

Order 15's paid run, after hq's go. Orders 16 and 17f are merged into `final` (`117426a`).

## Open questions (hq)

1. Order 16 report-back: the chunk-form cites (V7, V8), the two Arabic INSUFFICIENT_EVIDENCE misses.
2. Order 17f report-back `docs/report-back/2026-11-23-final-order-17f-cancel-sender.md`: none open.
3. Still open: P5 runner check (17e), K05 (17d).

## Next moves

1. Bring `final-rerecord` up to `final` (it was cut before 16 and 17f), then order 15's paid run.
2. Launch any live run with `uv run --with sentence-transformers==6.2.0`: without it the retriever refuses every run.
