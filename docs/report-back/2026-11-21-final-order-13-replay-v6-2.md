# Final order 13: a v6.2 log replays (Opus, 2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-13-replay-v6-2-2026-11-21.md`. Branch `final-replay`, cut
from `final` at `5fcfa3b Merge pull request #12 from SHRA1M/final-cancel` (PR #12 is in it). PR into `final`.
**No model call. Spend USD 0.** No research behind this order (the order says so).

## 1. In plain words

- **Before this order, no v6.2 log could be replayed: not a live chat, and not a scored run.** Both replays built the
  agents on the default prompt v6, so a recorded v6.2 reply failed the v6 tool check and the replay asked for a retry
  that was never recorded.
- **Now both replay.** The replay reads the care prompt version from the log it replays: `prompt_version` on a live
  chat's `run_start`, `prompt` on a scored run's. A version the code does not know, or none at all, is refused with a
  plain error naming it. It is never replayed on a default.
- Logs without `tool_fields` (C3, C4, C5, U8, scripted) never used the v6 prompts: nothing is passed for them, as before.
- **The big run cannot reach v6.2 from the command line.** `onyx record` has no `--prompt` flag; `--tool-fields` alone
  records on v6. Only the Python call `runs.record(..., prompt="v6.2")` records v6.2. Not fixed here (not ruled). See
  section 7.
- **Order 10's T02 log (v6.1) replays to the same verdicts and the same shown lines, but not the same cases.** Its replay
  now logs one `hold_withdrawn` (C-2) that the recording never had, because order 12 changed what a cancel does. That
  was true before this order too. Not changed (session behaviour is out of scope). See section 7.

## 2. Fit check (three lines)

1. Fault reproduced, before any change:
   - `runs/check-order11/typed-2026-11-21/T11-S1-en.jsonl`: `KeyError 'chat-S1-1-care-retry: not in the recorded run'`
   - `runs/check-order12/typed-2026-11-21/T02-S1-en.jsonl`: `KeyError 'chat-S1-1-care-retry: not in the recorded run'`
2. Where the version is recorded: a live chat's `run_start` has `prompt_version` (both logs: `'v6.2'`, with
   `tool_fields: True`, `adviser_reads_all: True`, `adviser_prompt: 'v7'`). A scored run's `run_start` has `prompt`,
   written by `runs.record` (`prompt=prompt if tool_fields else PROMPT_VERSION`, line 115). Survey of every committed log:
   all 66 `tool_fields` logs carry one of the two keys (check-order5, 9, 10, 11, 12); no log needed guessing.
3. A scored run on v6.2 could be recorded but **not** replayed before this order. Mock S1, `tool_fields`,
   `adviser_reads_all`, `prompt='v6.2'`, recorded as `runs.record` writes it: header
   `{'adviser_prompt': 'v7', 'adviser_reads_all': True, 'prompt': 'v6.2', 'tool_fields': True}`, no retry in the
   recording; `runs.replay`: `KeyError 'S1-2-care-retry: not in the recorded run'`. So the build covers both.
   Order 10's T02 (v6.1): `live.replay` equal, 4 decisions.

## 3. What was built

- `onyx/runs.py`: `CARE_PROMPTS = (v6, v6.1, v6.2)` and `recorded_care_prompt(config, key)`. Under `tool_fields` it
  returns the log's own version for the coordinator, or raises `ValueError: care prompt 'v6.9' recorded on this log
  (prompt) is not one the code knows (v6, v6.1, v6.2); not replayed`. Without `tool_fields` it returns nothing.
  `runs._replayed` passes it with key `prompt`.
- `onyx/live.py`: `replay` split into `replay_session(path, into)` (returns the re-driven session, so tests can compare
  shown lines and cases) and `replay` (unchanged result: recorded and replayed decisions). `replay_session` passes the
  version with key `prompt_version`.
- `onyx/coordinator.py` `start`: a new `tool_fields` log names `prompt` (the coordinator's own) when the caller did not
  name `prompt` or `prompt_version` (Build 3). `runs.record` and live sessions already named it, so their headers do not
  change. It was needed because two existing tests make scored logs by calling the coordinator directly, with no
  version in the header: after the build their replay was refused (first full-suite run, section 5). Old logs are not
  rewritten.
- Not touched: `onyx/gate.py`, the prompts (`onyx/agents/care.py`, `adviser.py`), `onyx/tools.py`, `live_text.json`,
  any recorded log. No session behaviour changed.

## 4. Tests (`tests/test_final_order_13.py`), mock model and recorded logs, no spend

Before the build (after only the `replay_session` split, so each failed on the real fault, not on a missing name):

```
E           KeyError: 'chat-S1-1-care-retry: not in the recorded run'      (test 1)
E           KeyError: 'chat-S1-1-care-retry: not in the recorded run'      (test 2)
E           KeyError: 'S1-2-care-retry: not in the recorded run'           (test 3)
E       AssertionError: assert 'v6' == 'v6.1'                              (test 4)
E       Failed: DID NOT RAISE ValueError                                   (test 5)
5 failed in 2.06s
```

After: `5 passed in 8.31s`.

1. Order 11 T11 replays equal: same verdicts, same shown lines, same case events; care agent on v6.2.
2. Order 12 T02 replays equal, care agent on v6.2; C-2 `withdrawn`. **Case statuses come from the session's state**
   (as the order allows): `superseded` has no log event, so the log alone cannot show it.
3. A mock scored S1 on v6.2 (`tool_fields`, `adviser_reads_all`) replays equal, with the same `seen` lines.
4. Order 10 T02 (v6.1): **its equality parts passed before the build**; only the version check failed (the replay ran
   on v6). It pins today's behaviour: same verdicts, same shown lines, cases equal except the one `hold_withdrawn` of C-2.
5. A live chat and a scored run recorded on `v6.9` are refused, each with the error naming `'v6.9'`.

## 5. Checks

- Full suite, first run (before the `coordinator.start` header fix): `2 failed, 2021 passed, 5 skipped, 10 xfailed in
  581.12s`. Failed: `test_final_order_9.py::test_c_a_new_run_replays_to_the_same_decisions_and_the_same_lines`,
  `test_tool_fields.py::test_a_tool_fields_scenario_log_replays`, both `ValueError: care prompt None recorded on this
  log (prompt)`. They failed first and pass after the fix (`127 passed` on the five related files).
- Full suite, second run on the final code: `2023 passed, 5 skipped, 10 xfailed in 553.64s (0:09:13)`
- `tests/test_replay_unchanged.py`: inside the full suite; alone, `125 passed in 39.16s`
- `scripts/gate_stops.py`: `stopping points: 47; caught: 47; not caught: 0`, `onyx/gate.py unchanged: True`
- `scripts/gate_lists.py --check`: `onyx/data/gate_lists.json matches the logs: True`

## 5b. Every committed `tool_fields` log, replayed (verdicts only)

All 66, on `final` (a worktree at `5fcfa3b`) and on this branch:

- Before: 55 equal, 11 not. After: **58 equal, 8 not**. Fixed: T11, T02 (order 12) and T07 (order 11).
- **The same 8 fail before and after, all under `runs/check-order5/`** (order 5, recorded 2026-11-20 before later
  changes): `S1/run1`, `after-ruling-2026-11-20/S2/run1`, `v6-1-record-2026-11-20/` `chat-S1-en`, `chat-S1-ar`,
  `S2/run1`, `S2/ar/run1` (both `KeyError 'S2-4-care-retry'`), `S5/run1`, `S5/ar/run1`. Found, not fixed: not this
  order's fault and no test pins them. `tests/test_replay_unchanged.py` does not cover `check-order*` folders.

## 6. For the big run: one line a script can copy

```
runs.record("live", ROOT, tool_fields=True, prompt="v6.2", adviser_reads_all=True, retriever=retrieval.named_retriever("ctx2-bge-m3"), retriever_name="ctx2-bge-m3")
```

- Care prompt `v6.2` (`prompt=`), adviser prompt `v7` (set by `adviser_reads_all=True`, not a flag of its own),
  `tool_fields=True`. The header then carries `prompt: 'v6.2'`, `tool_fields`, `adviser_reads_all`, `adviser_prompt:
  'v7'`, `retriever: 'ctx2-bge-m3'`, and the replay reads them all from it.
- **The retriever is hq's choice, not this order's.** `ctx2-bge-m3` is the index orders 10 to 12 ran on (final order 6:
  "the picked index"). The replay does not depend on it: it uses the recorded retrieval.
- `onyx record --source live --tool-fields --adviser-reads-all` records on **v6**, not v6.2: the command has no
  `--prompt`. Use the Python call, or hq orders the flag.

## 7. Open questions for hq

1. Add `--prompt` to `onyx record`, so the command line can record v6.2? Not built: not ruled here.
2. Order 10's v6.1 logs replay to the same verdicts and shown lines, but order 12's cancel adds a `hold_withdrawn` the
   recording never had. Should a replay of a log recorded before order 12 run the old cancel path (a session flag read
   from the log, as the gate versions are), or is "same verdicts" enough for those logs?
3. Still open from order 12: log the `superseded` change as an event, so the log alone shows every case's status.
4. Eight order 5 logs under `runs/check-order5/` do not replay equal, before or after this order (section 5b). Fix,
   or mark them as not replayable? They are not scored runs.

## 8. Not run

- No model call of any kind (the order forbids it). No live chat, no scored run recorded to `runs/`.
- The big run's line in section 6 was not run, not even on the mock (the `record` path needs `--source live` for
  `tool_fields`). Test 3 records the same header through the coordinator directly.
- Order 11's T07 (`runs/check-order11/typed-2026-11-21/T07-S2-ar.jsonl`) was not named by the order and has no test.
  Checked once by hand: before, `KeyError 'chat-S2-1-care-retry'`; after, equal (2 decisions).
