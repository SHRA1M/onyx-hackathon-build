# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, order 50 v2 done; worktree `D:\Projects\engineering\onyx-server`, branch `final-judges-link`).

## Objective

None in this worktree. Order 50 v2 is done: PR #82 into `final` waits for Iyas. Report `docs/report-back/2026-12-04-final-order-50-v2-judges-qr.md`.

## Next moves

1. hq reads the order 50 v2 report-back (three questions for hq in it).
2. Iyas merges PR #82; then makes the QR and starts the server with `--judges 12` (the two lines at the end of the report).
3. Then one session on `final` runs the full suite and the freeze-log replay.

## Notes

- Python: `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` the worktree. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`.
- `scripts/build_judges_42.py` needs `PYTHONIOENCODING=utf-8` on this console.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
