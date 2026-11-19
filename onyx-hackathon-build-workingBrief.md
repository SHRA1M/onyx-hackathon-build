# Working brief: onyx-hackathon-build

Updated 2026-11-19 (wrap, final order 3 built, checks unfinished, Opus). Handover for the next session.

## Objective

Finish hq's final order 3 (`D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-3-gate-fail-closed-2026-11-19.md`, plus `final-order-3-stop-2-ruling-2026-11-19-fable.md`) on branch `final-gate-fail-closed`. PR into `final`. Never main; tag `submission-2026-11-10` untouched.

## State

- Code committed on the branch. Interim report-back `docs/report-back/2026-11-20-final-order-3-gate-fail-closed.md` (uncommitted) holds every result so far and the lists.
- Done: random input 9600/0/0; 112 replay (S4-3 x4 newly blocked, within the limit); crash test; fact table.

## Next moves (checks only, no new code unless a check fails)

1. `git status`; `git switch final-gate-fail-closed`; `git pull`.
2. `uv run python scripts/gate_stops.py` to a log, about 30 minutes, one line per point (43). All must be caught.
3. Whole suite to a log file (about 8 minutes), never piped through tail.
4. The reproduce workflow steps locally (`.github/workflows/reproduce.yml`), then `git diff --exit-code`.
5. `git diff --stat final`.
6. Fill done-means 2, 4, 7, 8, 9 in the report-back, remove INTERIM, open the PR, give Iyas the path.

## Open question for hq (in the report-back)

1. The sharing allow-list is empty (no key-allowed third-party share was ever recorded): confirm, or name items.
