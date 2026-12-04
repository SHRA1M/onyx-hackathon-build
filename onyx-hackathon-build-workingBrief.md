# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, order 69 bar icon removed; worktree `D:\Projects\engineering\onyx-judges`, branch `final-icon-landing`).

## Objective

Order 69 is built and Iyas's look is applied: the Mizan icon is in the browser tab only, the bar says plain "Mizan", phone tab gap 0.9rem. PR #86 merged into `final` (0f67444) on 2026-12-04; this wrap is in PR #87. Report `docs/report-back/2026-12-04-final-order-69-icon-tab-title-landing.md` (section 9 is the look).

## Open questions (for hq)

1. `tests/test_fit_screens_65.py:404` expects 19 Evidence tables; since order 68 there are 20.
2. The judges' page heading still says "For the judges" while its tab says "Evidence".

## Next moves

1. Iyas merges wrap PRs #87 (this one) and #85 (order 68's) into `final`.
2. Deploy: `bash deploy.sh <final head>` in `mizan-demo-host`, then Iyas checks the tab icon, the landing and Customer on PC and iPhone.
3. Next session: Iyas's next change, with an order from hq `mizan` unless he says otherwise.

## Notes

- Python: `uv run python` (no `python` on the path); `PYTHONIOENCODING=utf-8` for the judges build.
- Playwright: `uv run --with playwright==1.57.0 pytest ...`; phone shots with `is_mobile=True`; `MSYS_NO_PATHCONV=1` when an argument starts with `/`.
- Python edits with backslashes or `\n` go in a script file written with Write, not a Bash heredoc.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- The "reproduce" CI check fails in about 2 s on every PR; not a sign of a broken change.
