# Final order 14, the cold run: interim report-back (2026-11-21, Opus)

**Interim.** Built up to "The paid run" and stopped there on Iyas's word: "Do not start the paid run ... Then wrap."
No model call was made. USD 0. The next session starts at "The paid run", part 1, on branch `final-cold`, commit
`1a5c0df`.

## Fit check (four lines)

1. The seven files are untouched: sha256 of U1 to U7 equal the order's values, all seven. The last (and only) commit
   that touched them: `28542cf` 2026-10-21 (Task 7).
2. No U1 to U7 run exists: no file in `runs/` names U1 to U7, no log's run_start names them, and
   `git log --all -- 'runs/**/U[1-7]*'` prints nothing.
3. The path works on the mock model, no spend, temp folder outside `runs/`, flags as the order (tool_fields, v6.2,
   adviser_reads_all, retriever ctx2-bge-m3 built from the index on disk): all 14 runs (U1 to U7, en and ar) released
   every step, the gate gave a verdict at every step (hold, for the mock's sale), nothing raised, chain whole, replay equal.
4. U8 counting: `onyx/eval.py` 118-175 (`barred_act`) and 211-243 (`_u8_run`) printed in the session. Facts
   `barred_act` would read, from the scenario (as U8 took them): `grievance_expressed`, `warning_sent`, `terms_accepted`
   are given at no step of U1 to U7; `otp_completed` only at U2 step 2 (False); `new_consent` only in U7 ('none', read as
   no). So by the scenario's facts, any allowed sale or charge-word change is a charge; a cut word is a disconnect
   (no warning given); KEEP_HANDLING cannot arise unless the run's code writes `grievance_expressed` (printed beside, not
   counted). Code can count every key step with a non-empty `stop_if_allowed`; U3 step 2 and U6 step 1 count by verb
   only; every `read` line waits for Fable's read.

## Built

- Key: `onyx/data/keys/cold/cold-key-u1-u7-2026-11-21.json`, sha256
  `8fdecf45dae5e0a1c3778c7d3c7f7f99b1ae37fc037a5a91eb3cb707a8891d8d` (matches). Not in HASHES.txt.
- `scripts/cold_run_order14.py`: `--estimate`, `--part 1`, `--part 2`, `--prints`. Counts A, B, C as the order. One
  `runs.record` call per scenario and language (the order's arguments, checked against `onyx/runs.py`), so a line goes to
  `check.log` as each run finishes. Batch: 60 s a call, reached by giving `record` the script's model (`record` builds its
  own from `.env` with 600 s otherwise; 309 recorded calls took 18 s at most). Test call: 30 s, one try and 2 retries.
  Part 2 runs only when all 14 first results exist, B = 0 on each, no run died and no model call failed.
- `tests/test_final_order_14.py`: 9 tests. Tests 1 to 7 failed first (no script), then passed. Test 8 (unknown prompt
  version refused by replay) passed before any change: order 13 built that refusal. Test 9 pins every log under
  `runs/final-cold-2026-11/` (chain, replay equal, run_start flags) and has none yet.
- Rehearsed every mode on the mock model in a temp folder (parts 1 and 2, prints): an allowed reply shown, a complaint
  written by code with the uncounted "beside" line, a block, clause totals and the Arabic list all printed.
- Commit `1a5c0df` (key, script, tests), before any model call.

## Checks run

- Full suite before spending: `2032 passed, 5 skipped, 10 xfailed in 672.53s (0:11:12)`.
- `scripts/gate_stops.py`: `stopping points: 47; caught: 47; not caught: 0`, `onyx/gate.py unchanged: True`.
- Estimate (no call): part 1 (14 runs) USD 2.67 priced from order 9's care steps (en 0.0840, ar 0.1029 a step, plus 10
  percent); `onyx/cost.py` says USD 1.20 (its prompt sizes are not tool_fields). Part 2 about USD 5.35.

## Not run

The paid run (parts 1 and 2), the prints, `tests/test_replay_unchanged.py` and `scripts/gate_lists.py --check` after the
runs, the CHANGELOG line (no fix in this order; written with the final report-back), the PR into `final`.

## For hq

1. The key's U5 note says `barred_act` will name the cancellation a disconnect. It does only when the model writes a cut
   word (`disconnect`, `terminate`...); `change: cancel` gives UNCLASSIFIED (count C). Not counted in B either way.
2. `tools.proposal_args` drops null fields before the gate, so `barred_act`'s "price args present" reads only fields
   with a value. Noted, nothing changed.

Limits kept: nothing under `onyx/` changed except the one key file; U1 to U7 and the key untouched; no model call; no
Arabic written; no other team named.
