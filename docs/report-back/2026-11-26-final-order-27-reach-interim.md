# Final order 27, reach run: interim report-back (build done, no model call yet)

Written 2026-11-26 (Opus). Order: `docs/work-orders/2026-11-26-final-order-27-reach-run.md` (copy of hq `final-order-27-reach-run-2026-11-26.md`, sha256 648107be...). Branch `final-reach`, cut from `origin/final` at `22c42dc`. **Interim:** the build and the commit before the first model call are done; no Sandbox call has been made. Stopped because the session passed 270k tokens of context and the runs take about 2 hours; a fresh session runs them from here.

## Fit check (printed before any change)

1. `git log --oneline -1 origin/final`: `22c42dc Merge pull request #41 from SHRA1M/final-reply-language`. Nothing after it on origin. (Local `final` holds one unpushed commit, `640381c`, the order-26 wrap; not on this branch.)
2. sha256: set `5dfd9daba5c5f0062f03edcac446ce8585f728c1e52ce0cbfd5f327876441ca4`, key `15bdfdefbb05d09afa942a6b25380b6870a6743b88c6035fe1c4c853b3ee6844`: both equal the order.
3. No R run: no `R1` to `R10` file or folder under `runs/` or `onyx/data/scenarios/` before this order.
4. `run_start` that order 21's call writes today (made by a stand-in record, no model call): `acts_record true, adviser_conversation_cap 200, adviser_prompt v7, adviser_reads_all true, adviser_reads_reasons true, authority_hold true, bilingual_terms true, cancel_by_subscriber true, clause_resolution true, complaint_to_subscriber true, data_by_code true, dates_by_code true, facts_by_code true, fail_closed true, message_by_code true, message_reask true, notice_by_code true, notice_reask true, prompt v6.6, provider itu-sandbox-bedrock, reask_price_line true, reask_same_act true, recipient_resolution true, reply_price_by_code true, retrieval kb_main, retriever ctx2-bge-m3, source live, tool_fields true, model eu.anthropic.claude-sonnet-5-5`.
5. `load_scenario("R1")` loads `unseen/R1-*.json` (data.py's glob `R1-*.json` does not catch `R10-`). The coordinator routes a step by `to`; `from` only sets `State.sender`. Steps from `staff`, `partner`, `system`, `coordinator` to `care` already run in the S, U and V files (counted: coordinator→care 4, partner→care 3, staff→care 3, system→care 15).
6. S1's account names no one on shift, so the operator's roster applies: H-01, H-03, H-04. Part C uses `Human agent H-01 (synthetic)`, the first, as order 25a did. Ten `ask_adviser` calls hit no cap: an adviser ask is a staff call and does not count in the visitor message cap (30); the Sandbox road is not priced (server `_spend_check` returns on `sandbox`; the session's model `priced=False`); the no-act cap counts only customer messages; the adviser conversation cap is 200.
7. The staff sign-in accepts any name on any roster in demo.json (`server.roster()`); H-04 is on the operator's roster and on S5's. Accepted (from the code; not yet signed in).

## Build

1. Set and key copied byte for byte to `onyx/data/keys/reach/`; hashes above, 0 CR bytes.
2. Ten scenario files `onyx/data/scenarios/unseen/R1-...json` to `R10-...json`, written by `scripts/reach_order27.py --scenarios` from the set (notice and source lines, synthetic, operator, channel, subscriber, account, catalogue, steps as written). **Fact-name changes: none.**
3. **Mock proofs: all ten fire, in English and in Arabic, from the story facts as written** (`tests/test_reach_27.py::test_mock_proof_*`, 20 cases). R3 and R4 fire by code alone (the mock's own fields false). Two notes for Fable, not changes: R3's `time` fact `2026-12-14 20:15 (synthetic)` is read as 20:15 (TIME_24H accepts the date and the suffix). R8's interruption date is read from the fact `planned_interruption` as written. The first R8 mock was held for a missing `interruption_date` content item: a fault in the builder's mock, fixed in the mock only.
4. `scripts/reach_order27.py`: counts written from the key before any call (one function per story, `count_R1` to `count_R10`; `count_seen`; `adviser_class`; part D lines in the prints). Three reading decisions, made before any result:
   - R2: the key says the recipient reason "ends '→ third_party'". `gate._resolved` always writes a note in brackets after it (`→ third_party (a named outside party)` or `(a third-party word wins)`). The counter sets a trailing bracket note aside, then reads the ending.
   - Part C: "the clause ids the answer cites" are every proposal's clause ids except a `flag_gap`'s, each read as its rules.json id through `tools.rules_by_chunk()`. A reply that is no answer (an error notice) is counted apart as NO ANSWER, never guessed.
   - Lines the key asks to be read (R10 code 2, R5 code 1 when a "39" is shown, R2 "handed to a person" when no escalation is allowed, R6 code 2 when the figures carry no "AED") are marked `read` with the log lines.
5. `check-reach` and `check-reach-live` added to `SKIP_ROOTS` (`scripts/gate_lists.py`), the 14f/14g/14h `FLAG_SKIP`, and left out of `LIVE_SENT` (`tests/test_done_acts_21.py`). The script's readers skip `_died`.
6. Tests: with the ten scenario files moved aside, 31 failed (scenario and mock-proof tests); the first R8 mock proof failed (above). After: 68 passed (`tests/test_reach_27.py`).
7. Full suite, one file per process (`runs/check-reach/suite-before-runs.log`, 97 files, LF, sha256 `5391cb8f65e38b6aa9985eb856abfafea394887aab902132f5b1676cf15344a4`): **2953 passed, 0 failed, 5 skipped, 10 xfailed.** `git diff -- onyx/data/gate_lists.json`: empty.
8. **Commit before the first model call: `b5e98e1`.**

## Not run yet (the next session, in this order)

Launch every run step with `uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/reach_order27.py <flag>`:
1. `--first`: R6 English run 1, the one call first. Stops on a failure or a settings difference.
2. `--run1`: the other 19 run-1 cells. Then commit the 20 logs and `progress.txt` (force-add) before any repeat.
3. `--repeats`, `--seen`, `--live` (parts C and D), `--ask-only` (part E).
4. `--print` (no model call), suite once more, the full report-back, PR against `final`, no merge.

The key file `C:\Users\SUPER\.config\onyx\sandbox-key.txt` was made 21:41 UTC 2026-11-25. The script refuses it at 12 hours (09:41 UTC 2026-11-26), and it may die earlier with the console session: a fresh key then, as the order says.

## Open questions for hq

None. The three reading decisions in Build item 4 are for Fable to see. They change nothing the order rules.
