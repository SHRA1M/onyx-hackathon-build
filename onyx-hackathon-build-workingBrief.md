# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, wrap, on `final-judges-page`, worktree `D:\Projects\engineering\onyx-judges`). Handover for the next session.

## Objective

Order 42c (the judges' page after Iyas's second look) is built with its stop 1 ruling, on PR #66 into `final`. It waits for Iyas's one look (the order's only check) and hq's read of the report-back. Nothing changes before that.

## Open questions

1. Iyas looks at `docs/judges/index.html`: merges PR #66, or asks hq for a new order naming one change.
2. GDPR Art 45(1) has no manifest row (ruling: a knowledge-base item after the final).
3. Other open PRs from parallel sessions (#61 to #65) keep their own wrap files; this brief will conflict with theirs at merge. Keep both sides.

## Next moves

1. Iyas: open the page; hand `docs/report-back/2026-12-02-final-order-42c-judges-page-iyas-look-2.md` to hq.
2. A change after that look: a fresh Opus session in the worktree, with `PYTHONPATH` set to it.

## Notes

- Build: `PYTHONPATH=. <repo .venv python> scripts/build_judges_42.py`; a second build writes the same bytes.
- Walk: `CHROMIUM=<ms-playwright chromium-1243 chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 docs/report-back/order42c/walk_judges_42c.py`.
- `python` is not on PATH in Git Bash here; use `../onyx-hackathon-build/.venv/Scripts/python.exe`.
- In the worktree `tests/test_live_failures_20.py` fails twice: the bge-m3 index lives only in the main folder.
- `*.txt` is gitignored: the prints in `docs/report-back/order42c/` need `git add -f`.
