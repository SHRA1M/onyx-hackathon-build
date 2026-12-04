# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, order 71 built; worktree `D:\Projects\engineering\onyx-judges`, branch `final-policy-gaps-and-proofs`).

## Objective

Order 71 is built: one "Policy gaps and foreign rules" section, every proof one click away, the replay served at `/replay/`. PR #89 into `final` waits for Iyas's look. Report `docs/report-back/2026-12-04-final-order-71-policy-gaps-and-proofs.md`.

## Open questions (for hq)

1. The replay's line "To check a run yourself, use Verify." has no Verify button on `/replay/`.
2. Owed by ruling 12: "text" in the law section and about ten other places.
3. Inferred words for Iyas's eye: "Who it touches" for gap-8 and candidate-arabic-records.

## Next moves

1. Iyas looks at the page on the mock and merges PR #89, or takes his notes to hq `mizan`.
2. Deploy: `bash deploy.sh <merge commit>` in `mizan-demo-host`.

## Notes

- Python: `.venv/Scripts/python.exe` in this worktree; `PYTHONIOENCODING=utf-8`.
- Playwright: `uv run --no-project --python <venv python> --with playwright==1.57.0`; `MSYS_NO_PATHCONV=1` when an argument starts with `/`.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- The "reproduce" CI check fails in about 2 s on every PR; not a sign of a broken change.
