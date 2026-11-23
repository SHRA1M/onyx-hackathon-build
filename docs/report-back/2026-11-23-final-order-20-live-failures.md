# Report-back: final order 20, the live chat never crashes, hangs or loses its record (2026-11-23)

Opus built it. Branch `final-live-failures`, cut from `final` at `d55d349` (holds `a5613b4`). No model call, no spend. Mock tests only.

- **A. Bad reply:** real (JSONDecodeError, KeyError, IndexError, TypeError on today's code). Fixed.
- **B. Cut-off reply:** real (a `length` or `max_tokens` reply with a valid call was used). Fixed.
- **C. Short live clock:** real (600 s x 4). Fixed: 30 s x 2 in the live chat only.
- **D. Any other turn error:** real (retriever error, log write error, missing key all ended in a traceback). Fixed.
- **E. Restart keeps the old log:** real (the old log was deleted). Fixed.

## Fit check

1. `git log --oneline -3` on `final`: `d55d349` Wrap 2026-11-23; `a5613b4` Merge PR #35; `dc773f3` Final order 19.
2. Cut-off replies in recorded logs: 520 files under `runs/` scanned, **0** replies with `finish_reason` `length` or `max_tokens`. No file.
3. Hand-over after a coordinator exception: yes. `coordinator.hand_over` releases a new step and sends a plain-code `escalate_to_human` to `gate.decide_pending`, no `gate.py` change. No act is skipped: an act is carried out in `live.py` only after its verdict, so an exception mid-step leaves no act done without a decision.
4. Readers of the live log's file name:
   - `/cases`: reads in-memory cases, not the file. No change.
   - Replay viewer, site build, `tests/test_replay_unchanged.py`: read fixed paths under `runs/` (c4, c5, S1 to S5, ungoverned, u8). `runs/local/` is not among them. No change.
   - Spend guard (`cost.live_runs`, the session's folder): matches `run*.jsonl`; a kept file is `chat-...jsonl`. No change.
   - `runs.py` lists `run*.jsonl`: no change.
   - `scripts/cancel_fit_check_17f.py` scans `runs/**/*.jsonl`, so it would also read kept logs in `runs/local/` (gitignored, on this machine only). It was a one-off fit check for order 17f; not a live reader. Noted, not stopped.
5. The two bare catches in `coordinator.py`, as found (lines 531 and 558 on `final`; 519 and 546 in the audit):
   - `except Exception:  # noqa: BLE001 - a gate exception is never a reason to ask again` then `return []` (notice re-ask, 14k)
   - `except Exception:  # noqa: BLE001 - a gate exception is never a reason to ask again` then `return []` (message re-ask, 17a)

## Tests (`tests/test_live_failures_20.py`, 20 cases)

Crash line on today's code, from the first run before any change:

1. Not JSON: `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)`
2. No choices: `KeyError: 'choices'`; empty choices: `IndexError: list index out of range`; a list body: `TypeError: list indices must be integers or slices, not str`; no message: `KeyError: 'message'`. Sandbox with no `content`: **no crash today**; it took the tool-check road (two calls, `tool_check_failed`, hand-over). The test failed on `assert (0 == 1)`: no `model_unavailable`. Now it is a `BadReply`.
3. Retriever raises: `test_live_failures_20.SearchBroke: collection kb_main is gone`
4. Log write raises: `OSError: [Errno 28] No space left on device`. Missing key: `onyx.model.MissingModelKey: no value in .env for ...` (traceback).
5. Cut off: `AssertionError: assert ['chat-D1-1-care'] == ['chat-D1-1-c...1-care-retry']` (the cut-off reply was used, no second call), for both `length` and `max_tokens`.
6. Restart: `assert (0 == 1)`: no kept file; the old log was deleted.

After the change: **20 passed in 3.48 s** (tests 1 to 10, plus: a cut-off then whole reply is used; a scenario run still dies loudly on a retriever error; `BadReply` is a `URLError`, retried 4 times outside the live chat).

11. Replay: `tests/test_replay_unchanged.py` passes inside the full suite.

Full suite: **2738 passed, 5 skipped, 10 xfailed in 834.99s (0:13:54)**. 0 failed.

Gate: `git diff --quiet onyx/gate.py` gives `onyx/gate.py unchanged: True`. `scripts/gate_stops.py`: `stopping points in onyx/gate.py: 58`; its baseline copy `768 passed, 10 xfailed`. (The script prints no literal "unchanged: True" line; the git line above is the check.) `scripts/gate_lists.py --check`: `onyx/data/gate_lists.json matches the logs: True`.

## What was built

- `onyx/model.py`: `BadReply(URLError)`. Both classes share one retry loop (`_send`) that checks the body (JSON, an object, `choices[0].message`; for the Sandbox a `content` list before translation). Both take `attempts` (default `ATTEMPTS` = 4, unchanged). The error raised after the last try carries `attempts`, so `attempts_made` reports 2 in the live chat. `from_env(path, timeout=600, attempts=4)`.
- `onyx/agents/base.py`: a reply with `finish_reason` `length` or `max_tokens` fails the check with "the reply was cut off at the token limit"; its calls are dropped.
- `onyx/live.py`: `LIVE_TIMEOUT = 30`, `LIVE_ATTEMPTS = 2`, `live_model()`. `say` catches any error: `turn_failed` (`error` class name, `where` file:line), a hand-over case, `no_reply`. Every terminal command goes through the same catch. If that cannot be logged: `no_reply`, the line "the log could not be written; this chat is closed", exit 1. Missing key: one line, exit 2. `keep_old_log` renames an existing log and prints "The earlier log is kept as <path>; its open cases are not reloaded."
- `onyx/coordinator.py`: both re-ask catches log `reask_skipped` (`error` class name, `check` notice or message). Behaviour unchanged.

## Differs from the order, and decisions taken

1. **Sandbox "no content"** read as: the Messages body has no `content` list. Before, `_from_messages` turned that into an empty message, so it never had "no `choices[0].message`". Test 2 asks for it, so it is now a `BadReply`.
2. **A `turn_failed` hand-over uses the reason `model unavailable`.** The order says "opened the way the model-down path opens one". Any other reason string would make `gate.decide_pending` write "the adviser answered INSUFFICIENT_EVIDENCE", which is wrong, and `gate.py` is closed. So staff see "the model was unavailable on ..." even when the retriever failed. The log's `turn_failed` event names the real class. See question 1.
3. The catch covers every terminal command, not only typed messages (`/code`, `/accept` and the rest go through `_typed`). A scenario or batch run is not caught (tested).

## Open questions for hq

1. Should a `turn_failed` hand-over have its own staff text (for example "the turn failed on ...")? That needs one line in `gate.py` `HANDOVER_WHY`, which this order kept closed.
2. `scripts/cancel_fit_check_17f.py` would read kept chat logs under `runs/local/`. Leave it (one-off), or narrow it in a later order?
