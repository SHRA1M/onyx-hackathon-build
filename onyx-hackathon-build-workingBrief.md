# Working brief: onyx-hackathon-build

Updated 2026-12-05 (Opus, order 74 built; worktree `D:\Projects\engineering\onyx-replay-simple`, branch `final-replay-simple`).

## Objective

Order 74 is built: `/replay/` is one simple view that fits the window. Branch `final-replay-simple` (commits 5be5889, 92f81af, plus this wrap) waits for Iyas's look and a PR into `final`. Report `docs/report-back/2026-12-05-final-order-74-replay-simple.md`.

## Open questions (for hq)

1. 41 of 68 step views are over 120 words; the frame the order asks for is 60 to 72 words alone. Shorten kept text in a new order?
2. "About this run" keeps the old line "press Present on a scenario card"; Present is gone.
3. Model-down steps have one fold (no gates-off run).
4. The new words also reached the unserved pages (`docs/replay/index.html`, `docs/site/runs.html`, `modeldown.html`).
5. Four acts have no plain name: `flag_gap`, `route`, `receive_objection`, `request_human_review`.

## Next moves

1. Iyas looks at the screenshots in `docs/report-back/order74-shots/` and merges the PR into `final`, or takes notes to hq `mizan`.
2. Deploy: `bash deploy.sh <merge commit>` in `mizan-demo-host` (hq's Opus).
3. Next session (fresh, Opus): the next order hq gives, cut from `final`.

## Notes

- Python: the main folder's `.venv/Scripts/python.exe` with `PYTHONPATH=.` in a worktree; `PYTHONIOENCODING=utf-8`.
- Playwright: `uv run --no-project --with playwright==1.57.0 python <script>`.
- `*.log` and `*.txt` are gitignored: `git add -f` for kept logs.
- Bash collapses double backslashes: edit scripts with backslashes go through the Write tool.
- Push a worktree branch with an explicit refspec.
