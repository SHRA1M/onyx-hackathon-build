# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, wrap during order 50 v2; worktree `D:\Projects\engineering\onyx-server`, branch `final-judges-link`).

## Objective

Finish order 50 v2 (the judges' QR link). Interim report: `docs/report-back/2026-12-04-final-order-50-v2-judges-qr-interim.md`.

## Next moves

1. Run the 6 Playwright page-test files (as `docs/report-back/order48/chunk48.sh`), and the freeze replay (`docs/report-back/order37-suite/replay_check.py`): expect 131 of 131.
2. Rebuild `docs/judges/` on the code commit (stamp line only), commit; key scan; merge `origin/final` if it moved; push by explicit refspec; PR into `final`, not merged.
3. Final report-back `docs/report-back/2026-12-04-final-order-50-v2-judges-qr.md`, ending with the QR command for `https://mizan.dp-technologies.net` and `--judges 12` between `//` lines.

## Open questions

1. hq: `/favicon.ico` 404 shows as a console error on every page; the complaint sentence names the account's person even when a judge replies.

## Notes

- Python: `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` the worktree. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- Backslashes: Bash collapses them in heredocs; edit such text with the Edit tool.
