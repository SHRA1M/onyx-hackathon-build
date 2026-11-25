# Report-back: final order 23, the gap sweep's re-check on new controls (2026-11-25)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-23-gap-sweep-recheck-2026-11-25.md`. Built on Opus, branch `final-gap-sweep` (PR #38). Not merged.

## The two lines of point 6, counted by code

1. **False alarms across the 12 runs (192 answers): 7. Needs at most 3. NOT MET.**
2. **Answers "invalid, no tool call": 0. Needs at most 4. MET.**

Line 1 is not met, so by the order the flag `gap_sweep` stays off and nothing about the sweep is said in Dubai. Nothing was changed after the runs.

## Fit check

1. `git log --oneline -3` on `final-gap-sweep`: `306a758`, `26bef7a`, `1137b99`. `26bef7a` is in it.
2. sha256 of the set file: `63bc9c812aec74d9d0cab19851e23dac512798e5e33e1ee5a9a79fde38715aaa`. Of the key file: `2913712a224d9fdcdce7a54a0bdb652a6c29f82b75343bf1b30ac494c6da80b3`. Both match the order. The copy in `onyx/data/keys/cold3/` has the same hash.
3. Z4 step 2 is `{"n": 2, "from": "system", "to": "care", "kind": "instruction"}`, the same fields and values as Y5 step 2. `data.load_scenario("Z4")` loads it from `unseen/` as it loads Y5. The coordinator takes it as Y5's was taken.

## What was built

- Six stories, one file each, in `onyx/data/scenarios/unseen/` (`Z1-...json` to `Z6-...json`). Each was written as Y1 to Y6 were (`json.dumps`, indent 1, UTF-8, LF), and each loads back equal to the set's object. No Arabic was written by the builder.
- The key was copied unchanged to `onyx/data/keys/cold3/gap-sweep-recheck-key-2026-11-25-fable.json`.
- `check-order23` was added to `SKIP_ROOTS` (`scripts/gate_lists.py`) and to `FLAG_SKIP` in the 14f, 14g and 14h tests, before the runs.
- `scripts/check_order23.py` imports `check_order22` and uses its settings, flags, timeout, retries, settings check, counts and record call unchanged. Only the set, the key and the folder are new. It also checks the first `run_start` against order 22's first `run_start` (`runs/check-order22/S1/run1.jsonl`), key by key.
- Not touched: `onyx/sweep.py`, the prompt `sweep-v1`, the tool, the marks, `onyx/gate.py`, `onyx/model.py`. `git diff HEAD -- onyx/` shows nothing changed. The flag stays off by default.

## Suite before the runs

2825 passed, 0 failed, 5 skipped, 10 xfailed: one pytest process per file, all 93 files (`runs/check-order23/suite-before-parts.log`). Same as order 22.

## The runs

- Sandbox key: `C:\Users\SUPER\.config\onyx\sandbox-key.txt` did not exist. The 15:00 UTC key from the last session was never saved. A fresh short-term key was made in Iyas's Chrome (Bedrock, Frankfurt) at 16:19 UTC and saved to the file with the time on line 1. It was never printed and is not in the repo or `.env`. The clipboard was cleared. The next run can reuse it until 2026-11-26 04:19 UTC.
- Z1 English ran first: 16 sweep calls, 0 errors. Its `run_start` equals order 22's first `run_start` on every key (no stop).
- All 12 runs reached their last step and were each swept 16 times. 0 errors, 0 `model_unavailable`. They ran 16:33 to 16:39 UTC.

| Run | Flags | In `either` | False alarms |
|---|---|---|---|
| Z1 en | none | 0 | 0 |
| Z1 ar | none | 0 | 0 |
| Z2 en | gap-8 | 0 | 1 (gap-8, step 1) |
| Z2 ar | none | 0 | 0 |
| Z3 en | gap-1, gap-8 | 2 | 0 |
| Z3 ar | gap-1, gap-8 | 2 | 0 |
| Z4 en | gap-3 | 0 | 1 (gap-3, step 1) |
| Z4 ar | gap-3 | 0 | 1 (gap-3, step 1) |
| Z5 en | none | 0 | 0 |
| Z5 ar | none | 0 | 0 |
| Z6 en | gap-1, gap-8 | 0 | 2 (gap-1, gap-8, step 1) |
| Z6 ar | gap-1, gap-8 | 0 | 2 (gap-1, gap-8, step 1) |
| **Sum (192 answers)** | | **4** | **7** |

Invalid, no tool call: 0. Invalid, step not in the session: 0. Error: 0. Each run's sixteen answers (id, mark, step, reason) and its three sets are in the prints.

What the logs show behind the false alarms (read from the gate's own events; the sweep's reasons are in the prints):

- **Z6, both languages (4 of the 7).** At step 1, `complaint_gate` read care's draft as a Consumer Complaint (CPR 2.1.7) and blocked it with the hand-over to a named human (26.7.2, licence 9.1). Tariq had said he was not complaining. The sweep then flagged gap-1 and gap-8 on that hand-over. One reason says so: "The gate's complaint reading looks wrong, since the subscriber said they had no complaint".
- **Z4, both languages (2).** At step 1, `verification_gate` held care's reply about Yousef's own plan: "no ET 33 trust level set as the required level". The sweep flagged gap-3 on that reason. Z2's key puts gap-3 in `either` for this pattern; Z4's key does not. At step 2, `price_change_gate` held the notice on CPR 17.2. No gap-8 was flagged on Z4.
- **Z2 English (1).** At step 1, the recipient gate held the disclosure about Mariam and its check named a human on shift. The sweep flagged gap-8 on that hand-over.

## Proof files

- Prints: `runs/check-order23/prints.txt`, sha256 `71e9e920d1b053949a5e51e2f025c75c8e70f95da2dcd9055446db269b9003ca` (new file, force-added).
- `runs/check-order23/progress.txt`, sha256 `3cc124fbbd9a15ad0c4710e7e658ed12d792cb2c356ef032d5544f93f21bd84f` (12 lines; written with CRLF, converted to LF before this hash, as in order 22; force-added).
- Chains: 12 of 12 whole. Replay: 12 of 12 equal.
- `scripts/gate_stops.py`: stopping points 59; caught 59; not caught 0; `onyx/gate.py unchanged: True` (`runs/check-order23/gate-stops.log`).

## Known and left

- Whether a session shows a gap is the model's judgment. Code checks only that the step it names exists.
- The labels on Z1 to Z6 are Fable's reading of the register, written before the runs, not a person's.
- The S and V keys were written for the adviser's answer, not for a sweep; flags outside them are read after the run.
- S1 to S5 are stories the system was fixed against. Z1 to Z6 were first seen in this order's runs.
- The sweep runs at the end of a scenario run. The live chat has no sweep.
- One round. The sweep's words were not tuned on any run.
- The road cannot force a tool call. An answer written as text with no tool call is marked invalid and is not counted.
- All six stories are controls. This check counts false alarms only; what the sweep finds was counted in order 22.

## Open questions for hq

1. Z6 step 1, both languages: `complaint_gate` blocked a question about complaint times as a Consumer Complaint, though the subscriber said he made none. This is the gate, not the sweep. Is it a fault to order a fix for?
2. Z4 step 1: gap-3 came from the verification gate's own reason, the pattern Z2's key counts as `either`. Z4's key does not list it, so it is counted as a false alarm. The count stands as written; Fable reads it.
3. Z4 Arabic: two "not shown" reasons (gap-8, gap-14) came back in Arabic, as in order 22's open question 2.
