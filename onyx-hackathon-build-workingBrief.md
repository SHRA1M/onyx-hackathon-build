# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, order 69 built; worktree `D:\Projects\engineering\onyx-judges`, branch `final-icon-landing`).

## Objective

Order 69 is built: PR #86 into `final` waits for Iyas. Report `docs/report-back/2026-12-04-final-order-69-icon-tab-title-landing.md`. Iyas brings a new change to the next session (he said so at the wrap); it needs an order from hq `mizan` unless he says otherwise.

## Open questions (for hq)

1. `tests/test_fit_screens_65.py:404` expects 19 Evidence tables; since order 68 there are 20.
2. The judges' page heading still says "For the judges" while its tab says "Evidence".

## Next moves

1. Iyas merges PR #86 (and #85, order 68's wrap) into `final`.
2. Deploy: `bash deploy.sh <merge commit>` in `mizan-demo-host`, then Iyas checks the tab, the landing and Customer on PC and iPhone.
3. Next session: Iyas's change.

## Notes

- Python: `.venv/Scripts/python.exe` in this worktree; `PYTHONIOENCODING=utf-8`.
- Playwright: `uv run --no-project --python <venv python> --with playwright==1.57.0`; `MSYS_NO_PATHCONV=1` when an argument starts with `/`.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- The "reproduce" CI check fails in about 2 s on every PR; not a sign of a broken change.
