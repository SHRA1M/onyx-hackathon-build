# Final order 37, stop 1 (INTERIM): the flag is built; the full suite fails on `final` itself

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-37-chat-cap-flag-2026-11-30.md`. Built on Opus, 2026-11-30, branch `final-chat-cap-flag` cut from `final` at `6be623c`. No model call, USD 0.

## In plain words

- **The flag works.** `serve --chat-usd 2` makes every chat stop at USD 2.00. Without the flag it stays USD 0.50. Zero, a negative value or a value over `--day-usd` stops the start with one line.
- **The full suite has 30 failures, and they are not from this order.** Clean `final` (`6be623c`, no change of mine) fails the same tests. One cause: order 36 committed two new log folders, `runs/freeze-2026-11-30-reask-30-after-36/` and `runs/freeze-2026-11-30-reask-31-after-36/` (22 chat logs), and the skip lists in older tests name only the 35b folders. Those tests now read the after-36 logs and fail.
- **I stopped there.** The order says stop when an existing test fails, and the fix is an edit to existing tests. Nothing is pushed, no PR, no merge.

## Fit check (step 1)

1. `final` is at `6be623c` (PRs #56 and #57 merged), later than the brief's head; only untracked files, none tracked changed.
2. `onyx/server.py` line 284 built `live.LiveSession(...)` without `spend_cap_usd`. It is the only `LiveSession` the server builds.
3. `grep chat_usd tests/`: only `tests/test_server_25a.py:560` pins it (`"chat_usd": 0.5`).

## Done means

1. **`git diff final -- onyx/`:** `onyx/server.py | 14 +++++++++++---`, 1 file. The four changes of step 2, nothing else. `onyx/live.py` untouched; `SPEND_CAP_USD` is 0.50.
2. **New test file `tests/test_chat_cap_flag_37.py`:** first run on the old server: 5 failed, 1 passed (the default case already held). On the new server: **6 passed**. Its prints:
   - `no flag: caps chat_usd 0.5, new chat spend_cap_usd 0.5`
   - `--chat-usd 2: caps chat_usd 2.0, new chat spend_cap_usd 2.0`
   - `--chat-usd 0: --chat-usd must be more than 0 and at most --day-usd (5); not started`
   - `--chat-usd -1: ...same line...`
   - `--chat-usd 6: ...(5); not started`
   - `--chat-usd 12 --day-usd 10: ...(10); not started`
3. **Full suite: NOT PASSED.** One file per process (`docs/report-back/order37-suite/chunk.sh`, log `suite-after.log`): 109 files, **3,224 passed, 30 failed**, 5 skipped, 10 xfailed. No existing test edited. The 30 failures, all one cause (the after-36 folders):
   - `test_done_acts_21.py` 23: 22 live-log cases (6 in `reask-30-after-36`, 16 in `reask-31-after-36`; `acts_record` is in their `run_start`) plus `test_2_the_live_logs_checked` (`len(LIVE_SENT) == 44`).
   - `test_check_run.py` 1: `scripts/gate_lists.py`'s build now differs from the committed `onyx/data/gate_lists.json` (adds entries such as `deadline`, `language`).
   - `test_final_order_14f.py`, `14g`, `14h` 1 each: the after-36 logs carry `message_by_code`, `notice_by_code`, `data_by_code`.
   - `test_final_order_35.py` 1, `test_gate_fail_closed.py` 1, `test_words_buttons_25b1.py` 1 (its `LIVE_SENT == 44` check).
   - **The same on clean `final`:** a worktree of `6be623c`, `test_check_run.py` plus `test_done_acts_21.py`: **24 failed, 68 passed**, same as on the branch. So these failures date from order 36's merge (PR #54); order 36's suite ran before the re-ask logs were recorded.
4. **Freeze logs replay equal on the branch head:** `docs/report-back/order37-suite/replay_check.py` (uses `scripts/rerecord_order35.py`'s own `replay_equal`, `logs_of` and `NOT_LOGS`), log `replay.log`:
   - reask-25e 33, reask-30 6, reask-31 16, freeze-2026-11-30 10, ungoverned 10, u-ungoverned 14, v 20, reask-30-after-36 6, reask-31-after-36 16.
   - **ALL: 131 logs, 131 chain whole and replay equal, 0 not.**
5. **The mock server started with `--chat-usd 2`:** `uv run --with sentence-transformers==6.2.0 python -m onyx serve --chat-usd 2 --out <scratch> --port 8737`. The server has no caps request: caps are shown only in the server log's `server_start` entry. That entry: `{"body_bytes": 8192, "chat_usd": 2.0, "day_chats": 40, "day_usd": 5.0, "message_chars": 1000, "visitor_chats": 3, "visitor_messages": 30}`. `GET /` answered 200. I did not add a caps route (not in the order).
6. **Push, PR, merge: NOT RUN** (stopped at check 3).
7. This file, interim, in place of `2026-11-30-final-order-37-chat-cap-flag.md`.

Step 4: one CHANGELOG line (2026-11-30). No README or run notes list the server's start flags, so nothing was added there.

## Open questions for hq

1. **The 30 failures on `final`:** the fix is to add the two `-after-36` folders where order 35a added the 35b folders (the freeze set in `tests/test_done_acts_21.py` near line 125, `gate_lists.SKIP_ROOTS`, the `FLAG_SKIP` lists of `test_final_order_14f/g/h`, and the checks in `test_final_order_35.py`, `test_gate_fail_closed.py`, `test_words_buttons_25b1.py`). It edits existing tests and a script, so it needs its own order. Should it come before order 37 is merged, or may 37 merge now with the suite recorded as "30 failures, all pre-existing on `final`"?
2. **Check 5:** is the `server_start` log entry acceptable as the "caps request", or is a `GET /api/caps` route wanted (a new order)?

## State left

- Branch `final-chat-cap-flag`, committed locally, not pushed. Files: `onyx/server.py`, `tests/test_chat_cap_flag_37.py`, `CHANGELOG.md`, `docs/report-back/order37-suite/` (chunk.sh, replay_check.py, suite-after.log, replay.log), this file.
- No server left running.
