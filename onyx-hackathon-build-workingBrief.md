# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, wrap, on `final-judges-page`, worktree `D:\Projects\engineering\onyx-judges`). Handover for the next session.

## Objective

Orders 42 v2, 42b, 42c and 42d (the judges' page) are built on PR #66. hq checked 42d's report-back: passed. The page waits for Iyas's one look at 42c and 42d together. Do not merge PR #66 before that.

## Open questions

1. Iyas: merge PR #66 after his look, or ask hq for a new order naming one change.
2. GDPR Art 45(1) has no manifest row (ruling: a knowledge-base item after the final).
3. Other open PRs from parallel sessions (#61 to #65, #67) keep their own wrap files; this brief will conflict with theirs at merge. Keep both sides.

## Next moves

1. Iyas opens `docs/judges/index.html` once (Standards, fold "ITU's reference code", plus 42c's changes).
2. He merges PR #66 or asks hq for a new order.

## Notes

- Build: `PYTHONPATH=. <repo .venv python> -X utf8 scripts/build_judges_42.py` (set `PYTHONIOENCODING=utf-8`, or the print of a link with "ó" fails on cp1256); a second build writes the same bytes.
- Walk: `CHROMIUM=<ms-playwright chromium-1243 chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 docs/report-back/order42d/walk_judges_42d.py`.
- `python` is not on PATH in Git Bash here; use `../onyx-hackathon-build/.venv/Scripts/python.exe`.
- In the worktree `tests/test_live_failures_20.py` fails twice: the bge-m3 index lives only in the main folder. The full suite takes about 20 minutes.
- `*.txt` is gitignored: prints in `docs/report-back/` need `git add -f`.
- Copied words use `C(ref, line, text)`; an hq file is `"hq:<name>"`. Source lines take only repo paths; outside records only via `team=True`, `design=True` or `run=True`.
