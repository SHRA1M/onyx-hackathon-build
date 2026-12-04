# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, order 67 done; worktree `D:\Projects\engineering\onyx-judges`, branch `final-evidence-plain`, PR #83 into `final`).

## Objective

Order 67 is finished. Nothing to build here until a new order comes.

## Open questions (for hq)

1. hq reads the final report-back `docs/report-back/2026-12-04-final-order-67-evidence-plain-words.md` and the `_undo_67` departure in interim 2.

## Next moves

1. Iyas merges PR #83 into `final`.
2. Then one session on `final` runs the full suite and the freeze-log replay.

## Notes

- Python: `uv run` in this worktree works (`.venv` made 2026-12-04); `PYTHONIOENCODING=utf-8`.
- Playwright: `uv run --no-project --python <venv python> --with playwright==1.57.0`; mock on port 8058.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- Push by explicit refspec: the branch tracks `origin/final`.
