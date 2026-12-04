# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, order 68 merged; worktree `D:\Projects\engineering\onyx-judges`, branch `final-order-68-merge-line`).

## Objective

Order 68 is done: PR #84 merged into `final` (8b5b652). PR #85 (report-back merge line and this wrap) waits for Iyas. Report `docs/report-back/2026-12-04-final-order-68-frameworks-table.md`.

## Open questions (for hq)

None from order 68.

## Next moves

1. Iyas merges PR #85 into `final`.
2. hq `mizan` reads order 68's report-back.

## Notes

- Python: `.venv/Scripts/python.exe` in this worktree (plain `python` is not on PATH in Git Bash); `PYTHONIOENCODING=utf-8`. The IMDA text file is cp1252.
- Playwright: `uv run --no-project --python <venv python> --with playwright==1.57.0`; mock on port 8058.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- The "reproduce" CI check fails in about 2 s on every PR; not a sign of a broken change.
