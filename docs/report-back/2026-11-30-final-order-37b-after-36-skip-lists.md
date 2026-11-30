# Final order 37b: the after-36 folders join the skip lists (report-back)

**Full suite: 3,232 passed, 0 failed, 5 skipped, 10 xfailed** (109 files, one process per file, `docs/report-back/order37b-suite/suite-after.log`).

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-37b-after-36-folders-in-skip-lists-2026-11-30.md`. Built on Opus, 2026-11-30, branch `final-after-36-skip-lists` from `final` at `ae8b9ab` (holds order 37's merge, PR #58, and its report PR #59). PR #60. No model call, USD 0.

## In plain words

- The 30 tests that failed on `final` pass again. Order 36's two log folders now sit in the same skip lists as the 35b folders, as order 35a did it.
- No assertion and no pinned number changed. Nothing under `onyx/` changed.
- Order 37 is cleared: the full suite with 37 in it is green.

## Fit check (step 1)

- `final` at `ae8b9ab` (Merge pull request #59), order 37 merged; no tracked change.
- The eight files on `final`, before any edit (same 30 as the stop report):
  - `test_done_acts_21` 23 failed, 63 passed: `test_2_the_live_logs_checked` and 22 cases of `test_2_every_live_log_sends_the_same_bytes_and_replays_equal` (6 in `reask-30-after-36`, 16 in `reask-31-after-36`);
  - `test_check_run` 1 failed, 5 passed: `test_list_builder_skips_the_check_runs_and_matches_the_committed_lists`;
  - `test_final_order_14f` 1 failed, 27 passed: `test_6_without_the_flag_recorded_logs_replay_equal`;
  - `test_final_order_14g` 1 failed, 26 passed: `test_7_no_recorded_log_carries_the_flag`;
  - `test_final_order_14h` 1 failed, 36 passed: `test_7_no_recorded_log_carries_the_flag`;
  - `test_final_order_35` 1 failed, 143 passed: `test_build_5_the_folders_are_skipped_as_orders_15_25e_and_33_did`;
  - `test_gate_fail_closed` 1 failed, 62 passed, 1 xfailed: `test_gate_lists_match_the_logs`;
  - `test_words_buttons_25b1` 1 failed, 23 passed: `test_11_a_log_in_runs_local_is_read_by_none_of_the_five`.
- Order 35a's pattern: commit `dcfb3c8`. It added the six 35b folder names before `"local"` in `SKIP_ROOTS` (`scripts/gate_lists.py`) and in `FLAG_SKIP` (14f, 14g, 14h), one comment line in `gate_lists.py`, and a three-line freeze set in `LIVE_SENT` (`tests/test_done_acts_21.py`).

## What changed (every line)

- `scripts/gate_lists.py`, `SKIP_ROOTS`: `"freeze-2026-11-30-v", "local")` became `"freeze-2026-11-30-v", "freeze-2026-11-30-reask-30-after-36", "freeze-2026-11-30-reask-31-after-36", "local")`. One comment line added: `# final order 37b: order 36's two folders, freeze-2026-11-30-reask-30-after-36 and -reask-31-after-36, skipped the same way`.
- `tests/test_final_order_14f.py`, `14g`, `14h`, `FLAG_SKIP`: the same two names, at the same place.
- `tests/test_done_acts_21.py`, the freeze set of `LIVE_SENT`:
  - was `"freeze-2026-11-30-v"} & set(p.parts)  # final order 35a`
  - now `"freeze-2026-11-30-v", "freeze-2026-11-30-reask-30-after-36",` / `"freeze-2026-11-30-reask-31-after-36"} & set(p.parts)  # final order 35a; after-36: 37b`
- `CHANGELOG.md`: one line.
- **Not edited:** `test_final_order_35.py`, `test_gate_fail_closed.py`, `test_words_buttons_25b1.py`. Each failed only through another list: 35 and 25b1 on `len(done_acts.LIVE_SENT) == 44`, fail-closed on `scripts/gate_lists.py --check`. Both go true from the edits above.

## Step 3: pinned numbers

None changed. `len(LIVE_SENT) == 44` and `len(names) == 6` hold again as written.

## Done means

1. `git diff final -- onyx/`: **0 lines**. `onyx/data/gate_lists.json` sha256 before and after: `12a1eed9e4a2d4329414027fa15b239ad88251477d768f8d17c1bd69779a326d` both times. `scripts/gate_lists.py --check`: `matches the logs: True`, exit 0.
2. `git diff final --stat` (the fix commit): `CHANGELOG.md` 1, `scripts/gate_lists.py` 3, `tests/test_done_acts_21.py` 3, `tests/test_final_order_14f.py` 2, `14g` 2, `14h` 2: 6 files, 8 insertions, 5 deletions. The commit also adds the two suite and replay logs under `docs/report-back/order37b-suite/`, and this file.
3. The eight files after the fix: `test_done_acts_21` 64 passed; `test_check_run` 6 passed; `14f` 28 passed; `14g` 27 passed; `14h` 37 passed; `test_final_order_35` 144 passed; `test_gate_fail_closed` 63 passed, 1 xfailed; `test_words_buttons_25b1` 24 passed. **0 failed.**
4. **Full suite: 3,232 passed, 0 failed, 5 skipped, 10 xfailed.** Skipped and xfailed equal the stop report's (5, 10). Passed is 3,254 minus 22: the 22 removed cases are the after-36 live-log cases of `test_done_acts_21.py::test_2_every_live_log_sends_the_same_bytes_and_replays_equal`, now outside `LIVE_SENT` as the 35b logs are (86 cases became 64). No test deleted, skipped or marked xfail.
5. Freeze logs on the branch head (`docs/report-back/order37-suite/replay_check.py`, log `order37b-suite/replay.log`): **131 logs, 131 chain whole and replay equal, 0 not.**
6. Branch pushed, **PR #60** into `final` opened. The merge is attempted by the session after this file is committed; its result and the merged head of `final` are printed in the session.
7. This file.

Free memory before the suite: 5,179 MB (line 5,000).

## Open questions

None. Next, by the ruling (section 6): order 38, then the freeze tag.
