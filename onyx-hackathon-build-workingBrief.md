# Working brief: onyx-hackathon-build

Updated 2026-12-03 (Opus, order 61 finished; worktree `D:\Projects\engineering\onyx-server`, branch `final-staff-adviser-layout`, PR #75 into `final`).

## Objective

Order 61 is done and pushed. PR #75 (orders 57 and 61) waits for Iyas's look. No order is open in this worktree.

## Open questions

1. hq: the 9 `kb/chunks-full/` text-layer differences (order 61 report-back, "For hq").
2. Iyas: look at PR #75 with the start line at the end of the report-back, then merge or send notes.

## Next moves

1. Iyas's look at `/staff` and `/adviser`.
2. The next order from hq.

## Notes

- Python: `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe`, `PYTHONPATH` the worktree; `PYTHONIOENCODING=utf-8` for `build_judges_42.py` (the console is cp1256). `python` is not on PATH.
- Affected test files run in parts of about 12 (`docs/report-back/order61/chunk61b.sh <log> <list>`); the whole 63 at once ran out of memory.
- The walk rewrites order 57's shots: `git checkout docs/report-back/order57-shots` after it.
- `walk_look_mic.py`: 10 accepted A.7d misses since order 57.
- `*.txt` and logs are gitignored: `git add -f`.
