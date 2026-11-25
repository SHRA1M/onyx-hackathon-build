# Final order 24, interim: parts A to E built, part F (the check chats) not run yet

Opus, 2026-11-25. Branch `final-live-settings`, cut from `origin/final` (`c051ed5`). Order filed at `docs/work-orders/2026-11-25-final-order-24-live-settings.md`.

**Interim.** The session stopped at the context limit (Iyas's rule: past 200k, wrap at the next natural break), after the build and before the Sandbox chats. Part F, the full suite line before the chats, the commit of the run logs, the PR and the final report-back are left for the next session. No model call was made in this session and nothing was recorded.

## Fit check (printed before any change)

1. `origin/final` is `c051ed5`. `final-gap-sweep` holds one commit not in it, `102e262`: wrap notes only (archive, background, brief). It was cherry-picked onto this branch so the folder notes stay current.
2. The order's path `runs/final-2026-11/S1/en/run1.jsonl` does not exist; the English governed run is `runs/final-2026-11/S1/run1.jsonl` (`runs.run_path`). Its run_start against a fresh mock `onyx chat` (S1, en), fields that differed: `acts_record` (live only), `adviser_conversation_cap`, `adviser_prompt` v7, `adviser_reads_all`, `authority_hold`, `retrieval` kb_main, `retriever` ctx2-bge-m3, `run` (recorded only); `conversation_cap`, `max_chars`, `no_act_cap`, `sent_by_code`, `session`, `spend_cap_usd`, `subscriber` (live only); `model` (claude-sonnet-5-5 / mock); `prompt` v6.5 vs `prompt_version` v6.6; `source` live / chat. That order-15 run predates order 18 and 21, so the reference for "the recorded final runs" is the order 21 and 23 check runs (v6.6, `acts_record`, `adviser_reads_reasons`), e.g. `runs/check-order21/U5/ar/run1.jsonl`.
3. A recorded run builds the ctx2 retriever with `onyx.retrieval.named_retriever("ctx2-bge-m3")` (the `record --retriever` CLI and every check script). The live session can call it unchanged: `LiveSession` takes any retriever.
4. `model.from_sandbox_env()` returns a `BedrockMessagesModel` (model `eu.anthropic.claude-sonnet-5-5`). `LiveSession` wraps it in `GuardedModel`, but `GuardedModel` runs `cost.guard` before every call, and that refuses a model with no price row: every Sandbox call would end as a spend-cap hand-over. Taken as buildable from two rulings, not a new decision: order 19's stop 1 answer (on the Sandbox road `cost.guard` is not called, the batch is capped by count, `onyx/cost.py` untouched) and this order's own line "Sandbox chats are capped by count". So `GuardedModel` stays around the Sandbox model (the 14i scrub and its log), with its USD guard off on that road only; the check script caps the chats at 17. **Fable may want to confirm this reading.**
5. `scripts/typed_chats_order10.py` gets its model from `model_mod.from_env(.env)` (our key), its retriever from `retrieval.named_retriever("ctx2-bge-m3")`, its folder from the constants `ROOT`/`RUNS` (`runs/check-order10/`), and builds its own `LiveSession` (prompt v6.3, `price_as` the model). Small change made: `run_chat` takes an optional `make_session`; with none it behaves as before. Order 24's script passes the Sandbox model, the ctx2 retriever and `runs/check-order24/typed/`.
6. `live.replay` compares decisions only, not shown lines. The order-13 tests compare shown lines, on three logs that hold no complaint reference. No test compared a reference in a shown line before this order (`test_c3` now does, on a new log and on order 10's `T07-S2-ar`).

## What was built

- **A.** `live.live_settings()` (one place): retriever `ctx2-bge-m3`, care v6.6 with `acts_record`, `adviser_reads_all` and `adviser_reads_reasons`, every by-code and re-ask flag on; `authority_hold` off, `sent_by_code` on, `gap_sweep` off. `LiveSession`'s defaults are read from it (`SETTINGS`); new parameters `authority_hold`, `retriever_name`, `provider`. The live run_start now writes `retrieval: kb_main` and `retriever` as a recorded run does; `adviser_prompt` v7 comes with `adviser_reads_all`. `live.RULED_DIFFERENT` names the fields that may differ. `onyx chat` builds its retriever with `live.live_retriever()` (ctx2); it no longer calls `coordinator._kb_retriever()`, which stays for the old roads.
- **B.** `onyx chat --sandbox`: model `live.live_sandbox_model()` (process environment, 30 s x 2 attempts), inside `GuardedModel` (scrub on, USD guard off), run_start `provider: itu-sandbox-bedrock`. `--sandbox` needs `--out`; `--sandbox` with `--live` is refused. A session (and the CLI, before the old log is renamed) is refused in a folder holding logs of another provider, both ways.
- **C.1** `case_superseded` event (old case id, new request id) when `_case` supersedes a case.
- **C.2** `live.next_reference_number(folder)`: `complaint-counter.txt` in the log folder, raised under `complaint-counter.lock` (O_EXCL lock file, 10 s wait). Missing file starts at 1.
- **C.3** `replay_session` hands the session the recorded `complaint_reference_issued` references; a replay never touches a counter.
- **D.** `onyx/gate.py`, one line in `HANDOVER_WHY`: `"turn failed": "The system could not finish this turn; the log's turn_failed event names the cause."`. `LiveSession.turn_failed` hands over with reason `live.TURN_FAILED` ("turn failed") instead of "model unavailable". `tests/gate_checks.json`: 17 line values moved by one (difflib remap, every one +1). `docs/intent.json` regenerated (gate hash only).
- **E.** No code change (as expected).
- **F prepared, not run:** `scripts/check_order24.py` (chats and `--read`); `check-order24` added to `SKIP_ROOTS` and the 14f/14g/14h `FLAG_SKIP`. A dry run on a mock model and a stub search into the scratchpad went end to end (17 logs, chains whole, replays equal 17 of 17).

## Tests

- `tests/test_live_settings_24.py`, 15 tests: 14 failed before the code (S5's own-plan hold already passed), 15 passed after.
  - A: `test_a1`, `test_a5_a_live_start_equals_a_recorded_start_but_for_the_ruled_fields` (recorded side made by `runs.record` on the Sandbox road with the order-21 flags), `test_a5_the_same_against_the_committed_order_21_run`, `test_a6_onyx_chat_reads_the_settings_not_kb_main`. Fields that differ in both: `authority_hold`, `conversation_cap`, `max_chars`, `no_act_cap`, `run`, `sent_by_code`, `session`, `source`, `spend_cap_usd`, `subscriber`. All in `RULED_DIFFERENT`.
  - B: `test_b1` (provider on run_start, `cost.guard` never called, model inside `GuardedModel`), `test_b2` x2 (folder refusal both ways; `--sandbox` needs `--out`), `test_b3` (name and number removed under the Sandbox; the sent text equals the one without it).
  - C: `test_c1` (event, chain whole), `test_c2` x2 (two sessions in one folder: 0001, 0002; two processes: 0001, 0002), `test_c3` (new log with counter at 6 shows 0007 and replays equal; order 10's T07 replays equal; no counter written by a replay).
  - D: `test_d_a_failed_turn_has_its_own_staff_line`.
  - E: `test_e_the_own_plan_question[S1-False]`: allow, "trust level medium, at or above the required level medium (ET 33)". `[S5-True]`: hold, "session trust level none is below the level the adviser set (medium)".
- Old tests changed: `tests/test_final_order_13.py` tests 1, 2 and 4: replaying a log made before this order now writes `case_superseded`, which the recording never held; the comparison leaves that new event out for such logs, and test 4's list of extra events now names `("C-1", "case_superseded")` before `("C-2", "hold_withdrawn")`.
- Full suite, one file per process (2026-11-25, 938 s): 2835 passed, 5 failed, 5 skipped, 10 xfailed. The 5 failures: order 13 (2, the change above) and 14f/14g/14h (1 each: a stray `runs/local/chat-S1-en.jsonl` written by my own first red run of `test_b2`, before `--sandbox` existed; gitignored, deleted). The four files rerun after: 13: 5 passed; 14f+14g+14h: 96 passed (with 13). **A whole-suite line with 0 failed is still owed** (next session, before the chats).
- `scripts/gate_stops.py`: running at the stop; its result goes in the final report-back.

## Decisions taken (each from a ruling, none new)

1. Sandbox USD guard off, count cap instead: fit check 4 above.
2. Live run_start keeps `prompt_version` for the care prompt (order 13: `prompt` on a scored run, `prompt_version` on a live session); the part A test reads the two names as one field.
3. `run` counted among "the fields that name the session itself" (a recorded run's number; a live session has none). **Fable may want to confirm.**
4. The hand-over reason key is "turn failed" (plain words, as "consumer complaint" and "cap reached").

## Not done yet (next session, this order)

1. Whole suite, 0 failed; `gate_stops.py` result (count must stay 59; `gate.py` diff one line).
2. Part F: `uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order24.py`, key from `C:\Users\SUPER\.config\onyx\sandbox-key.txt` (made 16:19 UTC, good until 2026-11-26 04:19 UTC). Then `--read` for the prints and the seven lines of F.7.
3. CHANGELOG line, final report-back with F.7 first and the "Known and left" list, commit and push, PR into `final`, not merged.

## Limits (repeated)

Touches only the named files; `onyx/gate.py` one line; no prompt, tool, rule, index or KB change; `gap_sweep` off everywhere; nothing recorded on our key; USD 0 spent. Owner of any failure: Iyas.
