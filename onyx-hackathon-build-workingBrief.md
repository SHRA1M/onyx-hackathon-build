# Working brief: onyx-hackathon-build

Updated 2026-11-20 (wrap, Opus). Handover for the next session.

## Objective

Final order 9 (`D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-9-adviser-2026-11-20.md`): parts A to C built and
committed on `final-adviser` (3dcba31, pushed). Part D, the paid check run, is next and needs Iyas's go.

## State

- Flag `adviser_reads_all` (only with `tool_fields`): adviser gets care's clause list (95), the whole session, prompt v7.
- Offline checks done: suite 1945 passed; gate_stops 47/47; random 0 allowed 0 raised; replay unchanged.
- Interim report-back: `docs/report-back/2026-11-20-final-order-9-adviser.md` (uncommitted), section 4 says what part D needs.
- `runs/check-order9/check.log` holds the `--estimate` dry-run lines; the paid run appends.

## Open questions (hq)

None from order 9 yet. Order 5's three chat observations still wait for hq.

## Next moves

1. `git status`; `git pull` on `final-adviser`.
2. With Iyas's go: `uv run python scripts/check_run_order9.py` in the background, log line per run, about 40 minutes, stops at USD 5.
3. Read the eight prints against the stop-and-ask list; at most one v7 revision; final report-back; PR into `final`.
