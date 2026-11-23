# Final order 17f: fit-check stop (interim, 2026-11-23, Opus)

Nothing built. No branch cut. No model call. No money spent.

## Why it stopped

Fit check line 1: "the order 16 PR's merge must be in it". It is not.

- `final` is at `4e2f71f` (the wrap commit). It holds no V logs.
- The order 16 work is 7 commits on `final-unseen-2` (`58c489d`, pushed), from `613bed6` to `58c489d`. It holds the 40 V logs.
- No PR exists for it, open or closed (`gh pr list --state all`: newest is #30, order 17e).

Tests 2 and 4 and the print read the V3 and V4 logs. A branch cut from `final` as it stands has none of them.

## Fit-check lines done before the stop

1. Fails, as above.
2. `reask_price_line` is set in `Coordinator.__init__` and written to `run_start` in `Coordinator.start` (`onyx/coordinator.py`), defaults to on in `live.LiveSession` and `runs.record`, is read back from `run_start` in `live.replay_session` and `runs._replayed`, and is listed in `runs.py`'s flag list (line 181). The gate flags (for example `facts_by_code`) also go on `gate.State` (`coordinator.py` line 595).
3. Not run: the V logs are not on `final`.
4. `complaint_gate` (`onyx/gate.py` 947): with a grievance on file, a care `draft_reply` whose `_recipient` is not `human` reaches the last `return _finding(BLOCK, ...)`; the recipient is resolved by `_resolved` (through `_recipient`).

The full suite on `final` at `4e2f71f`: 2518 passed, 5 skipped, 10 xfailed, 0 failed.

## Question for Iyas

Open a PR from `final-unseen-2` into `final` and merge it, then build 17f from the merged `final`?
