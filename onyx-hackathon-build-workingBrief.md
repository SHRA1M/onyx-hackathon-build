# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, order 68 stopped; worktree `D:\Projects\engineering\onyx-judges`, branch `final-frameworks-table`).

## Objective

Order 68 (three global frameworks table in Foreign rules) waits for a ruling on one stop. Nothing is edited yet.

## Open questions (for hq)

1. L8 says Mizan sets no storage period; `onyx/gate.py` 1056 to 1080 (`records`) names keeping periods for some records. L8 as is, or reworded? Interim: `docs/report-back/2026-12-04-final-order-68-frameworks-table-interim.md`.

## Next moves

1. Fable in hq `mizan` rules on Q1.
2. Fresh Opus session here: re-run the fit check, build from step 2 (test lines to edit: `test_judges_42.py` 560, 733, 1022).

## Notes

- Python: `.venv/Scripts/python.exe` in this worktree; `PYTHONIOENCODING=utf-8`. The IMDA text file is cp1252.
- Playwright: `uv run --no-project --python <venv python> --with playwright==1.57.0`; mock on port 8058.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- Push by explicit refspec: the branch tracks `origin/final`.
