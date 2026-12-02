# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, wrap, on `final-judges-page`, worktree `D:\Projects\engineering\onyx-judges`). Handover for the next session.

## Objective

Order 49 (document links in the Standards table, regulator box off the map) is built on PR #66, after 42 v2 to 42d. By order 49, PR #66 is merged into `final` next. It cannot merge yet: it conflicts with `final` in `CHANGELOG.md` and the three wrap files.

## Open questions

1. Iyas: go to merge `final` into `final-judges-page` (keep both sides of the four files; this brings order 46's `onyx/` code into the branch), then re-run `tests/test_judges_42.py` and push.
2. hq: three Documents links (Telecom Law 3/2003, PDPL, Cabinet 56/2024, all on uaelegislation.gov.ae) answer 403 to a script; not yet opened in a person's browser.
3. GDPR Art 45(1) has no manifest row (ruling: a knowledge-base item after the final).

## Next moves

1. On Iyas's go: `git merge origin/final` on `final-judges-page`, resolve the four files keeping both sides, judges tests, push.
2. Iyas merges PR #66 with the line at the end of `docs/report-back/2026-12-02-final-order-49-judges-page-links-and-box.md`.
3. Iyas's later look at the page and the freeze stay as he set them; a change he asks for is its own order.

## Notes

- Build: `PYTHONPATH=. <repo .venv python> -X utf8 scripts/build_judges_42.py` (set `PYTHONIOENCODING=utf-8`, or the print of a link with "ó" fails on cp1256); a second build writes the same bytes.
- Walk: `CHROMIUM=<ms-playwright chromium-1243 chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 docs/report-back/order42d/walk_judges_42d.py`.
- `python` is not on PATH in Git Bash here; use `../onyx-hackathon-build/.venv/Scripts/python.exe`.
- In the worktree `tests/test_live_failures_20.py` fails twice: the bge-m3 index lives only in the main folder. The full suite takes about 20 minutes.
- `*.txt` is gitignored: prints in `docs/report-back/` need `git add -f`.
- Copied words use `C(ref, line, text)`; an hq file is `"hq:<name>"`. Source lines take only repo paths; outside records only via `team=True`, `design=True` or `run=True`.
