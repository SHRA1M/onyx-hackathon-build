# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, order 67 built, stopped at one test; worktree `D:\Projects\engineering\onyx-judges`, branch `final-evidence-plain`, f5815d0 pushed).

## Objective

Finish order 67 (Evidence page plain words): one change, then the PR into `final`.

## Open question (for hq, Fable)

1. Order 64's test bans "planned" anywhere in Standards; order 67's W11 says F.AIAP is "planned for 2027". (a) narrow the test to the Readiness table (note 16's words), or (b) reword W11. Details: `docs/report-back/2026-12-04-final-order-67-evidence-plain-words-interim-2.md`.

## Next moves

1. Fable rules in `D:\Projects\hq\mizan\ai-for-good-hackathon\`.
2. Fresh Opus session here on `final-evidence-plain`: make that one change (rebuild if W11 changes, re-run `docs/report-back/order67/diff67.py`), run `tests/test_judges_42.py` and `tests/test_four_tabs_44.py`, the key scan last, push, open the PR into `final`, write `docs/report-back/2026-12-04-final-order-67-evidence-plain-words.md`.
3. Then one session on `final` runs the full suite and the freeze-log replay.

## Notes

- Python: `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` the worktree, `PYTHONIOENCODING=utf-8`.
- Playwright: `uv run --no-project --python <venv python> --with playwright==1.57.0`; mock on port 8058.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- Push by explicit refspec: the branch tracks `origin/final`.
