# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, order 68 built; worktree `D:\Projects\engineering\onyx-judges`, branch `final-frameworks-table`).

## Objective

Order 68 is built: PR #84 into `final` waits for Iyas's look. Report `docs/report-back/2026-12-04-final-order-68-frameworks-table.md`.

## Open questions (for hq)

None from order 68.

## Next moves

1. Iyas looks at the Evidence page, section "Foreign rules", and merges PR #84 or asks for changes.
2. hq `mizan` reads the report-back.

## Notes

- Python: `.venv/Scripts/python.exe` in this worktree; `PYTHONIOENCODING=utf-8`. The IMDA text file is cp1252.
- Playwright: `uv run --no-project --python <venv python> --with playwright==1.57.0`; mock on port 8058.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- Push by explicit refspec: the branch tracks `origin/final`.
