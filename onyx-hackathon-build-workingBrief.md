# Working brief: onyx-hackathon-build

Updated 2026-12-05 (Opus, order 72 built and merged; worktree `D:\Projects\engineering\onyx-case-owner`).

## Objective

Order 72 is done: any signed-in staff name can reply in any open chat until one replies; then the chat is theirs. PR #91 merged into `final` (a93209f). Report `docs/report-back/2026-12-05-final-order-72-case-owner.md`.

## Open questions (for hq)

1. S5 tells the customer "H-04 handles your complaint", then H-01 replies.
2. The owner refusal shows under "The gate refused this:", though plain code refuses it.
3. No way to hand ownership on: an owner who walks away holds the chat until a restart.

## Next moves

1. hq `mizan` reads the report-back and answers the three questions.
2. Deploy, when Iyas says: `bash deploy.sh a93209f` in `mizan-demo-host`.

## Notes

- Python: the main folder's `.venv/Scripts/python.exe` with `PYTHONPATH` set to the worktree; `PYTHONIOENCODING=utf-8`. Plain `python` is not on Git Bash's path.
- Playwright: `uv run --no-project --python <venv python> --with playwright==1.57.0`; Chromium at `chromium-1243`.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- The "reproduce" CI check fails in about 2 s on every PR; not a sign of a broken change.
