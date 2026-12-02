# Working brief: onyx-hackathon-build

Updated 2026-12-01 (Opus, wrap, on `final-judges-page`, worktree `D:\Projects\engineering\onyx-judges`). Handover for the next session.

## Objective

Order 42 v2 (the judges' page, PR #66 into `final`) is built and waits for hq's read and Iyas's look. One round only: nothing changes before that.

## Open questions

1. PR #66: hq reads the page and the report-back; Iyas looks, then merges or asks hq for a new order naming one change.
2. Other open PRs from parallel sessions (#61 to #65) keep their own wrap files; this brief will conflict with theirs at merge. Keep both sides.

## Next moves

1. Iyas: open `docs/judges/index.html` in the worktree, hand `docs/report-back/2026-12-01-final-order-42-v2-judges-page.md` to hq.
2. A change after that look: a fresh Opus session in the worktree, with `PYTHONPATH` set to it.

## Notes

- Build: `PYTHONPATH=. <repo .venv python> scripts/build_judges_42.py`; a second build writes the same bytes.
- Walk: `CHROMIUM=<ms-playwright chromium-1243 chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 docs/report-back/order42-shots/walk_judges_42.py`.
- In the worktree `tests/test_live_failures_20.py` fails twice: the bge-m3 index lives only in the main folder.
