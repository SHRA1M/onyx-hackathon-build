# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus, wrap). Handover for the next session.

## Objective

Final order 15 (the re-record) with amendment 1 is built and committed on branch `final-rerecord` (`9290e20`). No model call made, USD 0. The paid run starts in a fresh session after hq's go.

## State

- Orders 14b, 14c, 14d merged into `final` (PR #17 at `fb3f473`).
- Order 15: script `scripts/rerecord_order15.py` (parts 1, 3, 4: 10 + 10 + 14 runs), prints `scripts/rerecord_order15_prints.py`, tests `tests/test_final_order_15.py` (10 pass). Estimate USD 11.18; cap USD 13; stop before the next run at USD 12.50 (Iyas). Suite before spend: 2223 passed.
- Interim report-back: `docs/report-back/2026-11-21-final-order-15-rerecord-interim.md`.

## Open questions

1. hq's gate check: the go, or a fix order first.
2. Old rows for the side-by-side: `eval/results.md` Governed is C3, not C5 (asked in the report-back).

## Next moves

1. `git status`; `git pull` on `final-rerecord`.
2. With hq's go: `uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/rerecord_order15.py --part 1` (about 40 minutes, a line per run in `runs/final-2026-11/check.log`), then commit the part. Then `--part 3`, then `--part 4`.
3. Then `onyx eval --runs runs/final-2026-11 --out eval/final-2026-11`, the prints, the replay, gate_stops and gate_lists checks, the CHANGELOG line, the final report-back and a PR into `final`.
