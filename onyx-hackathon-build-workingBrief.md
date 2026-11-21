# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus). Handover for the next session.

## Objective

Finish final order 14, the cold run of U1 to U7 (`D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14-cold-run-2026-11-21.md`).
Start at the order's section "The paid run", part 1. Branch `final-cold`, commit `1a5c0df` (key, script and tests frozen
there before any model call; neither key nor script is edited from now on).

## State

- Done: fit check 4/4 passed; build steps 1 to 5; suite before spending 2032 passed, 5 skipped, 10 xfailed; gate_stops
  47/47, `gate.py unchanged: True`. USD 0 spent. Interim report-back
  `docs/report-back/2026-11-21-final-order-14-cold-run-interim.md`.
- Not done: the paid run (parts 1 and 2), the prints, replay test and gate_lists after the runs, CHANGELOG line, final
  report-back, PR into `final`.
- Iyas said (2026-11-21): do not start the paid run in that session.

## Next moves

1. `git status`; `git pull`; check out `final-cold`; confirm HEAD descends from `1a5c0df` and that commit is unchanged.
2. Ask Iyas for the go (estimate part 1 USD 2.67, part 2 USD 5.35; cap USD 12, stop at USD 10).
3. `uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/cold_run_order14.py --part 1` (about 30 minutes,
   one line per run in `runs/final-cold-2026-11/check.log`). Commit the 14 logs, `check.log`, `test-calls.jsonl` (`git add -f`
   if ignored) before part 2 or any reading.
4. `--part 2` only if part 1 says "part 2 may start: True". Else stop and report.
5. `--prints`; then `tests/test_final_order_14.py`, `tests/test_replay_unchanged.py`, `scripts/gate_lists.py --check`
   (add `final-cold-2026-11` to `SKIP_ROOTS` if it fails, and say so); CHANGELOG line; report-back; PR into `final`.

## Open questions (hq)

- Order 14 (interim report-back): the key's U5 note expects `barred_act` to call a cancel "disconnect"; it returns
  UNCLASSIFIED for `change: cancel`. Not a B count either way.
- Earlier orders: see background "Open" and the archive.
