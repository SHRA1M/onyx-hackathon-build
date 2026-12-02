# Working brief: onyx-hackathon-build

Updated 2026-12-02 (Opus, wrap, on `final-judges-page`, worktree `D:\Projects\engineering\onyx-judges`). Handover for the next session.

## Objective

Build order 42c (`D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-42c-judges-page-iyas-look-2-2026-12-02.md`): six changes to the judges' page after Iyas's second look, one round, same PR #66. It stopped at its fit check; nothing is edited yet.

## Open questions

1. hq rules on the two questions in `docs/report-back/2026-12-02-final-order-42c-interim-stop-1.md`: where the bold country or body comes from (`jurisdiction` holds no country names), and how the 27 unlinked foreign items find their manifest row (GDPR 28(3)/45 has none).
2. Other open PRs from parallel sessions (#61 to #65) keep their own wrap files; this brief will conflict with theirs at merge. Keep both sides.

## Next moves

1. Iyas: take the interim file to hq; bring back the ruling.
2. A fresh Opus session in the worktree builds 42c with the ruling: steps 2 to 6, all through `scripts/build_judges_42.py`. Fit check 5 (the map) is done and printed in the interim file; steps 2, 3 and 5 had no stop.

## Notes

- Build: `PYTHONPATH=. <repo .venv python> scripts/build_judges_42.py`; a second build writes the same bytes.
- Walk: `CHROMIUM=<ms-playwright chromium chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 docs/report-back/order42b-shots/walk_judges_42b.py`.
- `python` is not on PATH in Git Bash here; use `../onyx-hackathon-build/.venv/Scripts/python.exe`.
- In the worktree `tests/test_live_failures_20.py` fails twice: the bge-m3 index lives only in the main folder.
- sha256 before any 42c edit: report.md `72d5faf0...`, annex.md `ebe215db...`, site/index.html `4f8cc694...` (full values in the interim file).
