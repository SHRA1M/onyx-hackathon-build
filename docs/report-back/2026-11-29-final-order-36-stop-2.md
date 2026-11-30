# Final order 36: stop 2, B.5 (interim, 2026-11-29)

Order: `docs/work-orders/2026-11-29-final-order-36-answer-beside-gap.md`. Branch `final-answer-beside-gap` (from `adc1447`), nothing committed yet. No model call made, USD 0.

## Where the build stands

- Stop 1 (fit check): answered by Iyas, 2026-11-29: option (a), the gap line's label follows the chat's language; the rest of the staff page stays English.
- Part A built: `onyx/coordinator.py`, `live.py`, `runs.py` (one replay key), `server.py`, `pages/staff.js`, `pages/common.js` (one helper, `TL`), `data/page_text.json` (one label, copied from the order by `scripts/label_beside_gap_36.py`). `gate.py` not touched.
- Suite before the change, one file per process: 107 files, 3212 passed, 0 failed, 5 skipped, 10 xfailed.
- B.1 to B.4: `tests/test_answer_beside_gap_36.py`, 10 tests: 9 failed first, then 10 passed. (The scenario-run guard passes before and after: it guards, it does not prove the change.)

## B.5: what came out

`tests/test_replay_unchanged.py` with `tests/test_final_order_35.py`: **213 passed, 56 failed**.

- **Every freeze log replays equal.** The 55 failures are all in `test_tomorrows_logs_whole_replay_equal_settings_equal`, at line 270. Line 269, `assert recorded == replayed`, passed for each of them. `tests/test_replay_unchanged.py` passed whole.
- **Line 270 is the settings check:** `r35.settings_differ(run_start, part)` compares each part 1 chat log's `run_start` against `live.live_settings()` *as it stands now*. Order 36 adds `answer_beside_gap: True` there, and the 55 order 35b chat logs (1a: 33, 1b: 6, 1c: 16) were recorded before it. Each one fails with exactly one line: `answer_beside_gap: False, live_settings True`. The 34 scenario logs (parts 2 to 5) pass.
- **The 56th** is `test_the_live_differences_are_the_five_ruled` (line 250): `r35.RULED_DIFFERENCES` lists the five ruled differences between a scenario run and the live app, and the new switch is a sixth.

So the order's two checks cannot both hold: "every live log matches live_settings() as it stands" and "live_settings() gets a new switch", with no test edited.

## Stop question (one)

1. Which way?
   - (a) Recommended: two changes in `scripts/rerecord_order35.py`, no test edited. `answer_beside_gap` joins `RULED_DIFFERENCES` and `LIVE_ONLY` (the same row the order adds to 35a's table). `settings_differ` checks a log in order 35b's three chat folders against `live_settings()` without that one key, because those chats were recorded before order 36. A log in the two new `-after-36` folders is checked against all of `live_settings()`, so one without the switch on still fails.
   - (b) Edit the two test lines instead, and name them in the report for Fable's read.
   - (c) Stop here for Fable to rule.

## Answer

Fable ruled (a) with conditions, 2026-11-29: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-36-stop-2-ruling-2026-11-29-fable.md`. Not applied yet at the wrap; see `2026-11-29-final-order-36-handoff.md`.
