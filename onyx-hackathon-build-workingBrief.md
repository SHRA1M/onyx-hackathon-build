# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, order 70 built; worktree `D:\Projects\engineering\onyx-judges`, branch `final-evidence-first-grade`).

## Objective

Order 70 is built: the Standards section of `/judges/` in first-grade words. PR #88 into `final` waits for Iyas's look. Report `docs/report-back/2026-12-04-final-order-70-evidence-first-grade.md`.

## Open questions (for hq)

1. Owed by order 70, not built: the checks-on and checks-off figures (`c-sources.md` item 6 (ii)).
2. Inferred words for Iyas's eye: the short dimension meanings in W20 to W27, "choosing the right desk" in W17.
3. `tests/test_fit_screens_65.py:404` expects 19 Evidence tables; there are 20 since order 68.

## Next moves

1. Iyas looks at the page on the mock and merges PR #88, or takes his notes to hq `mizan`.
2. Deploy: `bash deploy.sh <merge commit>` in `mizan-demo-host`.
3. Order 70b (replay links) from hq, after the merge.

## Notes

- Python: `.venv/Scripts/python.exe` in this worktree; `PYTHONIOENCODING=utf-8`.
- Playwright: `uv run --no-project --python <venv python> --with playwright==1.57.0`; `MSYS_NO_PATHCONV=1` when an argument starts with `/`.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- The "reproduce" CI check fails in about 2 s on every PR; not a sign of a broken change.
