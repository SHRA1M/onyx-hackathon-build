# Working brief: onyx-hackathon-build

Updated 2026-12-03 (Opus, wrap during order 61; worktree `D:\Projects\engineering\onyx-server`, branch `final-staff-adviser-layout`, PR #75 into `final`).

## Objective

Finish order 61 (interim). Code, new test, clause check, replay and judges rebuild are done and committed.

## Open questions

1. hq: the 9 `kb/chunks-full/` text-layer differences (report-back, "For hq").
2. Iyas: look at PR #75 (orders 57 and 61) once order 61 is finished.

## Next moves

1. Read `docs/report-back/2026-12-03-final-order-61-staff-plain-and-links.md`, "For the next session".
2. Print free memory; run the 23 test files left with `docs/report-back/order61/chunk61.sh` (from `tests/test_one_handover_38b.py`).
3. Walk (`scripts/walk_staff_adviser_57.py`, then `git checkout docs/report-back/order57-shots`), shots (`scripts/shots_staff_plain_61.py`).
4. Fill the report-back, commit, key scan last, push by refspec, hand the path to hq.

## Notes

- Python: `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe`, `PYTHONPATH` the worktree; `PYTHONIOENCODING=utf-8` for `build_judges_42.py` (the console is cp1256).
- `walk_look_mic.py`: 10 accepted A.7d misses since order 57.
- `*.txt` and logs are gitignored: `git add -f`.
