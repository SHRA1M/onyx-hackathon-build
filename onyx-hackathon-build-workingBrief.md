# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, wrap, on `final-judges-page`, worktree `D:\Projects\engineering\onyx-judges`). Handover for the next session.

## Objective

Order 42d (the judges' page says ITU's reference code was run) stopped at its source line, before any edit. It waits for hq's ruling. Then 42d is built on PR #66, and Iyas looks once at 42c and 42d together.

## Open questions

1. hq: how the source line under "ITU's reference code" names order 45's run record. Recommended (a) leave it as is. Detail: `docs/report-back/2026-12-02-final-order-42d-interim-stop-1.md`.
2. GDPR Art 45(1) has no manifest row (ruling: a knowledge-base item after the final).
3. Other open PRs from parallel sessions (#61 to #65) keep their own wrap files; this brief will conflict with theirs at merge. Keep both sides.

## Next moves

1. Iyas: hand the 42d interim file to hq; Fable rules.
2. A fresh Opus session in the worktree builds 42d with the ruling: two rows, the source line, checks 2 to 5, report `docs/report-back/2026-12-02-final-order-42d-judges-page-itu-run.md`.
3. Iyas looks at `docs/judges/index.html` once; merges PR #66 or asks hq for a new order.

## Notes

- Build: `PYTHONPATH=. <repo .venv python> scripts/build_judges_42.py`; a second build writes the same bytes.
- Walk: `CHROMIUM=<ms-playwright chromium-1243 chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 docs/report-back/order42c/walk_judges_42c.py`.
- `python` is not on PATH in Git Bash here; use `../onyx-hackathon-build/.venv/Scripts/python.exe`.
- In the worktree `tests/test_live_failures_20.py` fails twice: the bge-m3 index lives only in the main folder.
- `*.txt` is gitignored: prints in `docs/report-back/` need `git add -f`.
- Copied words use `C(ref, line, text)`; an hq file is `"hq:<name>"`. Source lines take only repo paths; outside records only via `team=True` or `design=True`.
