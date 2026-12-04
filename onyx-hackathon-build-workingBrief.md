# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, wrap after order 66 done; worktree `D:\Projects\engineering\onyx-pages`, branch `final-return-arrow`).

## Objective

None in this worktree. Order 66 is done: PR #81 into `final` waits for Iyas's look at the shots and his merge. Report `docs/report-back/2026-12-04-final-order-66-return-arrow-on-mizan.md`.

## Next moves

1. hq reads the order 66 report-back.
2. Iyas looks at the shots in `docs/report-back/order66-shots/` and PR #81, and merges it.
3. Then one session on `final` runs the full suite and the freeze-log replay.

## Open questions

1. iPhone look: `--public` needs `ONYX_SITE_PASSCODE`, not in this worktree's `.env`; Iyas sets it with `scripts/set-site-passcode.ps1`. Address on the same Wi-Fi: http://192.168.100.18:8000/mizan.
2. hq: "the key scan runs last" in a build-window rule list; one A.7d order after 2026-12-09. PR #65 (step player) waits for Iyas.

## Notes

- Python: `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` the worktree. Playwright: `uv run --no-project --python <that python> --with playwright==1.57.0`; browser `walk_words_buttons.CHROME` (chromium-1243).
- A browser tab keeps its open customer chat: a script doing a second chat opens a new tab.
- Backslashes: Bash collapses them in heredocs; edit such text with the Edit tool.
