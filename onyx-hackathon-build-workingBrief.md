# Working brief: onyx-hackathon-build

Updated 2026-12-04 (Opus, order 67 stopped; worktree `D:\Projects\engineering\onyx-judges`, branch `final-evidence-plain`).

## Objective

Order 67 (Evidence page plain words), stopped at its fit check. Waits for Fable's answers to two questions in `docs/report-back/2026-12-04-final-order-67-evidence-plain-words-interim.md`.

## Open questions (for hq)

1. W77: new words for the `unseen` folder (34 stories, not only U1 to U7).
2. W56: "clause heading" or "the heading of the article it sits in".

## Next moves

1. Fable writes the ruling in `D:\Projects\hq\mizan\ai-for-good-hackathon\`.
2. A fresh Opus session here, branch `final-evidence-plain`, builds order 67 with it: re-run fit check item 1 only; the test lines to edit are in the interim (item 5).
3. Then one session on `final` runs the full suite and the freeze-log replay.

## Notes

- Python: `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe` by full path, `PYTHONPATH` the worktree.
- `scripts/build_judges_42.py` needs `PYTHONIOENCODING=utf-8` on this console. Words are copied with `C(ref, line, text)` by line from the order file.
- `*.log` and `*.txt` are gitignored: kept prints go into `.md`.
- Push by explicit refspec: the branch tracks `origin/final`.
