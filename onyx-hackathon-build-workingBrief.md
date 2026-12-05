# Working brief: onyx-hackathon-build

Updated 2026-12-05 (Opus, order 75 built; worktree `D:\Projects\engineering\onyx-replay-steps`, branch `final-replay-steps`).

## Objective

Order 75 is built: each step of `/replay/` is told as a numbered chain from its log. Branch `final-replay-steps` (commits 8dea7d3, 0493962, plus this wrap) holds orders 74 and 75, is pushed at this wrap and has no PR. It waits for Iyas's look. Report `docs/report-back/2026-12-05-final-order-75-replay-chain.md`.

## Open questions (for hq)

1. Seven steps end with no "what happened next" line: a block with no hand-over, Not enough evidence alone, or nothing proposed. Add a fixed line?
2. A gate line does not name its act; in a step with several acts the reader matches by order.
3. Order 74's red "Handed to staff member" heading still shows under "A staff member got the case." on S2 step 3.
4. The 13 plain reasons (`docs/report-back/order75/chain-lines.md`) need hq's read against the logged reasons.

## Next moves

1. Iyas looks at `docs/report-back/order75-shots/` and `order75/chain-lines.md`.
2. With his go: open a PR from `final-replay-steps` into `final`; or he takes notes to hq `mizan`.
3. After the merge: `bash deploy.sh <merge commit>` in `mizan-demo-host` (hq's Opus).

## Notes

- Python in a worktree: `uv run` works here (the worktree has its own `.venv`); `PYTHONIOENCODING=utf-8` for the judges build.
- Playwright: `uv run --no-project --with playwright==1.57.0 python <script>`.
- `*.log` and `*.txt` are gitignored: `git add -f` for kept logs.
- Bash collapses double backslashes: scripts with backslashes go through the Write tool.
- `test_judges_42` fails in any worktree (`kb/sources/itu-readiness-dimensions.json` is missing).
