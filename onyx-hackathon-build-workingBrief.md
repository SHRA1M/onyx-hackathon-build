# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus, wrap). Handover for the next session.

## Objective

Finish final order 14b (`D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14b-price-notice-dates-2026-11-21.md`):
built and tested on branch `final-notice-dates`, the paid run not started (Iyas said wrap first).

## State

- Fit check passed (four lines in the report-back). Flag `dates_by_code` built; suite 2115 passed, 5 skipped, 10 xfailed.
- Interim report-back: `docs/report-back/2026-11-21-final-order-14b-price-notice-dates.md`.
- Estimate USD 1.20 for 6 runs (cap USD 2). Nothing spent.

## Open questions

1. Iyas's go for the paid run (one test call, then U1 en and ar, 3 each).
2. English "May" is on the month list, so "you may opt out" blocks. Followed the order; flagged for hq.

## Next moves

1. `git status`; `git pull` on `final-notice-dates`.
2. With Iyas's go: `uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/notice_dates_order14b.py --run`
   (about 6 minutes; stop if nothing prints for 10). Stops on its own at USD 2 or 3 tool-check failures on the new field.
3. `uv run python -X utf8 scripts/notice_dates_order14b.py --prints`; `uv run python scripts/gate_stops.py` (expect
   49/49, about 30 minutes, log to a file); `scripts/gate_lists.py --check`.
4. Fill the report-back's placeholders (results, done-means 3 to 6), commit logs and prints (`-f` for `.txt`), PR into
   `final`. Then order 14c (U6).
