# Working brief: onyx-hackathon-build

Updated 2026-11-26 (Opus, wrap). Handover for the next session.

## Objective

Finish final order 27, the reach run (`docs/work-orders/2026-11-26-final-order-27-reach-run.md`), on branch `final-reach`. The build is done and committed before any model call (`b5e98e1`). Start at "Not run yet" step 1 of `docs/report-back/2026-11-26-final-order-27-reach-interim.md`.

## Next moves

1. `git switch final-reach`, `git pull`.
2. Launch with `uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/reach_order27.py`: `--first` (R6 en run 1; stop on failure), `--run1`, then commit the 20 logs and `runs/check-reach/progress.txt` (force-add) before any repeat.
3. `--repeats`, `--seen`, `--live` (parts C, D), `--ask-only` (part E). Each writes a flushed `progress.txt`; stop if one is silent 10 minutes.
4. `--print`, suite again (one file per process), full report-back, PR against `final`. Do not merge.

## Things to know

- Sandbox key: `C:\Users\SUPER\.config\onyx\sandbox-key.txt`, made 21:41 UTC 2026-11-25; the script refuses it at 12 h (09:41 UTC 2026-11-26). Fresh key in Iyas's Chrome when needed. A 403 mid-run: fresh key, go on from the next cell not run.
- A run that dies before its first step is answered: move its log to `_died/` in its folder, start it once more, say so.
- Stop and report if the runs are not finished by 2026-11-28 18:00 Amman. The Sandbox closes 2026-11-28 23:59 CET.

## Other open (hq)

- Order 25b (customer sentences plus the two order-26 read items) waits in hq.
- GitHub Actions not starting since 2026-11-25 (billing): Iyas checks "Billing & plans".
