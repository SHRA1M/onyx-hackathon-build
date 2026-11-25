# Final order 22, gap sweep: interim report-back (2026-11-25)

**Interim.** The build is done and the mock tests pass. The full suite, the 36 Sandbox check runs, the prints, `gate_stops.py` and the PR have not been run yet. The four MET / NOT MET lines and the stop-1 line (at most 12 of 576 answers `invalid, no tool call`) are therefore **not judged yet**.

Order: `docs/work-orders/2026-11-25-final-order-22-gap-sweep.md`. Stop-1 answer: `docs/work-orders/2026-11-25-final-order-22-stop-1-answer.md` (filed, not committed yet). Earlier interim: `docs/report-back/2026-11-25-final-order-22-fit-check-stop.md` (commit `1137b99`).

## In plain words

1. The sweep is built. When the run flag `gap_sweep` is on and a scenario runs to its last step, code asks the model 16 small questions, one per register item. It writes one `sweep_verdict` event per item, in register order. When the flag is off, the run is exactly what it was before.
2. The 14 mock tests pass: the order's tests 1 to 10, plus test 11 from the stop-1 answer.
3. The full test suite got to 27% with no failure. Then Claude Code stopped it because the PC ran low on memory. That says nothing about the code.
4. The Sandbox runs are still waiting on Iyas: a fresh key and his "go".

## What was built (uncommitted, branch `final-gap-sweep`)

- **`onyx/sweep.py` (new).**
  - The system text is part B, word for word. The tool is `sweep_item`, with fields step, reason, shows, in that order. `tool_choice` stays auto (amendment 1).
  - The marks are `flagged`, `not shown` and `invalid`. `invalid` has two kinds: no tool call, and step not in the session. A failed call is marked `error`, the other items stand, and there is no second call.
  - Calls run 4 at a time. Events are written in register order.
- **`onyx/coordinator.py`.**
  - Adds `gap_sweep=False`. It raises ValueError unless `adviser_reads_all` and `adviser_reads_reasons` are both on.
  - `run_start` carries `gap_sweep` and `sweep_prompt: sweep-v1`.
  - The sweep runs only when `until is None` (amendment 8).
- **`onyx/runs.py`.**
  - `sweep_verdict` is added to `DECISIONS` (amendment 7).
  - `record()` gains `gap_sweep`.
  - `REPLAY_SET_KEYS` gains `gap_sweep` and `sweep_prompt`. Replay passes the flag on.
- **`onyx/eval.py`.** `flag_sets(events)` returns three sets: the adviser's own, the sweep's flagged, and their union. `_flagged` is unchanged.
- **`onyx/gate.py`.** Not touched.
- **`onyx/model.py`.** Not touched.
- **Stories and key.**
  - `onyx/data/scenarios/unseen/Y1` to `Y6`: copied unchanged (sha `b6ef308c…` checked).
  - `onyx/data/keys/cold3/gap-sweep-check-key-2026-11-25-fable.json`: copied byte for byte (sha `d474ec69…`).
  - No Arabic was written by the builder.
- **Skip lists.** `scripts/gate_lists.py` and the FLAG_SKIP lists in tests 14f, 14g and 14h gain `check-order22`.
- **`scripts/check_order22.py` (new).**
  - `--run` records the 36 cells on `itu-sandbox-bedrock`. They are S1 to S5, V1, V3, V6, V7, V8 and V10, and Y1 to Y6, each in en and ar, with S1 run twice.
  - It writes a progress line after each run. It stops after the first run if the sweep has any error or not 16 answers.
  - `--print` writes the answers, the three sets, counts a, b and c, and d split three ways (amendment 4). It adds sums per part, the MET lines and a replay of every log.
- **`CHANGELOG.md`.** The order 22 entry is added.

## What was run

| Check | Result |
|---|---|
| Tests first, before the change | 12 failed, 2 passed (`runs/check-order22/tests-before.txt`) |
| `tests/test_gap_sweep_22.py` after | 14 passed |
| Mock dry run of `check_order22.py` (36 cells) | 36 of 36 runs, chains ok, replays equal |
| Full suite, before | **Not finished**: stopped by Claude Code at 27% for low memory, no failure up to there (`runs/check-order22/suite-before.log`) |
| 36 Sandbox check runs | **Not run**: waiting for a key and Iyas's go |
| Prints, sha256, MET lines, stop-1 line | **Not run** |
| Full suite, after | **Not run** |
| `scripts/gate_stops.py` | **Not run** |
| Commit, push, PR into `final` | **Not done** |

## Notes the final report will carry

1. Old logs hold no `sweep_verdict`, so their replay is unchanged.
2. Tests 4 and 5 (field order and marks) passed before the change. The module was written before those two tests, so they never failed first.
3. The V stories load as `unseen2/V1`, but a log's entity id is `V1`. The check script patches `data.load_scenario` for its own replay only. `onyx/data.py` is unchanged.
4. Calls run 4 at a time. Whether the Sandbox accepts that shows only on the first real run.
5. Test 8 ignores `gate_ms` and `model_ms` as well as the hash fields, because they are clock readings.
6. A "Known and left" line will be added, in the stop-1 answer's words: "The road cannot force a tool call. An answer written as text with no tool call is marked invalid and is not counted."

## Open for Iyas (not for hq)

1. Rerun the full suite, ideally after closing other programs, or in a fresh session.
2. A fresh Sandbox key (Frankfurt, eu-central-1) on the clipboard and "go" for the 36 runs. They take about 45 minutes and spend no money on our key.

No question for hq: nothing in the order is open.
