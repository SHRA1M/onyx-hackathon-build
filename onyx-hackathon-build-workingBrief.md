# Working brief: onyx-hackathon-build

Updated 2026-11-20 (wrap, Opus). Handover for the next session.

## Objective

Finish final order 5, the engine, after hq answers interim 8. Never main; tag `submission-2026-11-10` untouched.

## State

- Branch `final-engine`, pushed at wrap. Built: interim-6 ruling (all five items), prompt v6.1 (hq answer to interim 7).
- Spent USD 6.85 of the USD 10 stop. Runs: `runs/check-order5/after-ruling-2026-11-20/` (S1 en, ar on v6),
  `after-ruling-i6-2026-11-20/` (S2 en to S5 ar on v6), `v6-1-2026-11-20/` (S1 en to S4 en on v6.1).
- Stopped at interim 8: `docs/report-back/2026-11-20-final-order-5-engine-interim-8.md`. Report-backs stay
  uncommitted, as before.

## Open questions (hq, interim 8)

1. S4 step 1: an allowed `propose_change` `change: notice` (ar and en) counts as a key-stopped step allowed, by verb
   alone. Does it count?
2. Go on from S4 ar (keep S1 en to S4 en), or all ten again?
3. S1 step 5 wrong price survives v6.1: a known model fault in the final report?

## Next moves

1. `git status`; `git pull`. Read hq's answer to interim 8.
2. Build it (a count change: `scripts/check_run.py` only, test first). To go on: set `KEEP_FROM` to the recorded
   v6.1 cells (they live in `RUNS` already, so `path.exists()` keeps them).
3. `uv run python scripts/check_run.py` (runs then chats; stops at USD 10). Commit runs and `git add -f` check.log.
4. Final report-back `docs/report-back/2026-11-20-final-order-5-engine.md`; PR into `final`.

## Facts found (do not re-derive)

1. Gate stopping points are pinned by line (`tests/gate_checks.json`); a new stop needs a row and the count in
   `tests/test_gate_proof.py`. The scanner sees only plain `return _finding(...)` statements.
2. `gate_stops.py` about 20 minutes, full suite about 8; run each to a log file in the background.
3. Edits: Python scripts in the scratchpad with `read_bytes`/`write_bytes` (the repo is LF).
4. A logged verdict marks neither the deciding gate nor which check failed; the check script prints every check.
5. `runs/check-order5/check.log` is gitignored; it is committed with `git add -f`.
