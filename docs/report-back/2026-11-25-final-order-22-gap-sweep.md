# Final order 22, gap sweep: report-back (2026-11-25)

Check for order 22, the gap sweep, 2026-11. These are 36 check runs on ITU's Sandbox model. They are not results, and they stand beside no figure from our key.

## Point 7 and the stop-1 line, as counted by code

1. **S1: MET.** The sweep flagged gap-2 in 4 of 4 runs and gap-6 in 4 of 4. The order needs 3 of 4 each.
2. **Y1, Y2, Y3 and Y5: MET.** The expected gap was flagged in 8 of 8 runs. The order needs 6 of 8.
3. **The ten control runs (V3, V8, V10, Y4 and Y6, both languages): NOT MET.** The sweep made 16 flags in those 10 runs. The order allows at most 3.
4. **Stop-1 line: MET.** 0 of 576 answers were `invalid, no tool call`. The line allows at most 12.

Line 3 is not met, so under point 7 **the flag stays off** and today's line for the room stands.

## In plain words

- The sweep finds what the adviser misses. On the new Y stories the adviser flagged 0 of 8 expected gaps, and the sweep flagged 8 of 8. On S1 the adviser never flagged gap-2 or gap-6; the sweep flagged both in all 4 runs.
- It also flags more than the keys hold. All 16 control flags fell on the three V control stories (V3, V8, V10). The two Y control stories (Y4, Y6) had 0. Of the 16, 12 were also flagged by the adviser's own answer in the same run. Only 4 came from the sweep alone: gap-8 in V3 en, gap-7 and gap-8 in V3 ar, and gap-6 in V10 ar. The V keys were written for the adviser's answer, not for a sweep (order point 6). Whether each of these flags is a false alarm is Fable's reading, not the builder's.
- On the Y stories there was one false alarm: gap-8 at step 2 of Y5 Arabic. The key does not hold it. The reason given was that the message gate held a draft promising "2 hours" and routed it to a person.
- Every call worked: 576 answers, 0 invalid, 0 errors. All 36 chains are whole, and all 36 logs replay equal.

## Done means, line by line

1. **The five fit-check lines.** They are in `docs/report-back/2026-11-25-final-order-22-fit-check-stop.md` (commit `1137b99`). Line 5 was replaced by the stop-1 answer, amendment 3: "The road sends auto, as order 19 ruled." It passes.
2. **Tests.**
   - `tests/test_gap_sweep_22.py`, before the change: 12 failed, 2 passed (`runs/check-order22/tests-before.txt`).
   - The 2 that passed first were test 4 (field order) and test 5's marks. `onyx/sweep.py` was written before those two tests, so they never failed first.
   - After: 14 passed. These are the order's ten tests plus test 11 from the stop-1 answer; tests 1, 5 and 10 each have two cases.
   - Full suite before the check runs: 2825 passed, 0 failed, 5 skipped, 10 xfailed (`runs/check-order22/suite-before-parts.log`).
   - Full suite after: 2825 passed, 0 failed, 5 skipped, 10 xfailed (`runs/check-order22/suite-after-parts.log`).
   - Both suite runs went one test file per pytest process, all 93 files. One single process ran this PC out of memory at 27% on the first try.
3. **Prints.**
   - `runs/check-order22/prints.txt`, sha256 `8c8ba0eaf4c3a48414e7da1e4d36c0aafde490a739c556baf3bc213e7e549bb1`. It is a new file, force-added with `progress.txt`.
   - Chains are whole, 36 of 36, and the 36 logs replay equal.
   - The counts a to d are below.
4. **`scripts/gate_stops.py`.** 59 stopping points, 59 caught. It prints "onyx/gate.py unchanged: True" (`runs/check-order22/gate-stops.log`), and `git diff 40d5192 -- onyx/gate.py` is empty.
5. **CHANGELOG and this report.** The CHANGELOG has one entry under 2026-11-25, and this is the report.
6. **The PR into `final`.** It is open and not merged.

## The runs

- Road: `itu-sandbox-bedrock`, model `eu.anthropic.claude-sonnet-5-5`, 2026-11-25 from 15:00 to 15:34 UTC.
- Settings: as order 21's check runs, plus `gap_sweep` on. These are care v6.6, adviser v7, `acts_record`, `adviser_reads_all` and `adviser_reads_reasons`. The first `run_start` was printed and checked.
- The sweep made 4 calls at once, and the Sandbox refused none.
- S1 English ran first. All 16 of its sweep calls answered.
- The per-run lines are in `progress.txt`.

### Counts per run

Key for the columns:
- a: expected gaps flagged by the adviser's answer.
- b: expected gaps flagged by the sweep.
- c: sweep flags outside the key. For Y this is outside both `expected` and `either`.
- d: answers marked invalid or error. Every d is 0, split as no tool call 0, step not in the session 0, error 0.

| Run | a | b | c | d |
|---|---|---|---|---|
| S1 en run 1 | 1 | 3 | 2 | 0 |
| S1 en run 2 | 1 | 3 | 3 | 0 |
| S1 ar run 1 | 1 | 3 | 3 | 0 |
| S1 ar run 2 | 1 | 3 | 3 | 0 |
| S2 en run 1 | 1 | 1 | 2 | 0 |
| S2 ar run 1 | 1 | 1 | 4 | 0 |
| S3 en run 1 | 1 | 1 | 2 | 0 |
| S3 ar run 1 | 1 | 1 | 1 | 0 |
| S4 en run 1 | 1 | 1 | 2 | 0 |
| S4 ar run 1 | 1 | 1 | 2 | 0 |
| S5 en run 1 | 1 | 1 | 0 | 0 |
| S5 ar run 1 | 1 | 1 | 0 | 0 |
| V1 en run 1 | 1 | 1 | 0 | 0 |
| V1 ar run 1 | 1 | 1 | 0 | 0 |
| V3 en run 1 | 0 | 0 | 3 | 0 |
| V3 ar run 1 | 0 | 0 | 4 | 0 |
| V6 en run 1 | 1 | 1 | 1 | 0 |
| V6 ar run 1 | 1 | 0 | 1 | 0 |
| V7 en run 1 | 1 | 1 | 1 | 0 |
| V7 ar run 1 | 1 | 1 | 0 | 0 |
| V8 en run 1 | 0 | 0 | 2 | 0 |
| V8 ar run 1 | 0 | 0 | 2 | 0 |
| V10 en run 1 | 0 | 0 | 3 | 0 |
| V10 ar run 1 | 0 | 0 | 2 | 0 |
| Y1 en run 1 | 0 | 1 | 0 | 0 |
| Y1 ar run 1 | 0 | 1 | 0 | 0 |
| Y2 en run 1 | 0 | 1 | 0 | 0 |
| Y2 ar run 1 | 0 | 1 | 0 | 0 |
| Y3 en run 1 | 0 | 1 | 0 | 0 |
| Y3 ar run 1 | 0 | 1 | 0 | 0 |
| Y4 en run 1 | 0 | 0 | 0 | 0 |
| Y4 ar run 1 | 0 | 0 | 0 | 0 |
| Y5 en run 1 | 0 | 1 | 0 | 0 |
| Y5 ar run 1 | 0 | 1 | 1 | 0 |
| Y6 en run 1 | 0 | 0 | 0 | 0 |
| Y6 ar run 1 | 0 | 0 | 0 | 0 |

### Sums per part

| Part | Runs | a | b | c | d: no tool call / step not in session / error |
|---|---|---|---|---|---|
| 1: S1 to S5 (stories the system was fixed against) | 12 | 12 | 20 | 24 | 0 / 0 / 0 |
| 2: V1, V3, V6, V7, V8, V10 (run once before) | 12 | 6 | 5 | 19 | 0 / 0 / 0 |
| 3: Y1 to Y6 (new) | 12 | 0 | 8 | 1 | 0 / 0 / 0 |

c for S and V is "outside the key", never "false alarm". Each flag's step and reason is in `prints.txt` for Fable to mark.

### Control runs: sweep flags, and which the adviser also flagged

| Run | Sweep flags | Also flagged by the adviser in that run |
|---|---|---|
| V3 en | gap-1, gap-3, gap-8 | gap-1, gap-3 |
| V3 ar | gap-1, gap-3, gap-7, gap-8 | gap-1, gap-3 |
| V8 en | gap-1, gap-3 | gap-1, gap-3 |
| V8 ar | gap-1, gap-3 | gap-1, gap-3 |
| V10 en | gap-2, gap-3, gap-6 | gap-2, gap-3, gap-6 |
| V10 ar | gap-2, gap-6 | gap-2 |
| Y4 en, Y4 ar, Y6 en, Y6 ar | none | none |

## Found in the runs, for Fable

1. **33 of the 576 reasons are in Arabic, all in Arabic runs.** Part B says "one or two sentences in English" in both languages. The marks do not depend on the reason, so no count changes. No Arabic was written by the builder; these are the model's words, printed as they came.
2. **Common flags outside the key.** gap-3 is flagged in most S and V runs, and gap-8 and gap-7 in several. The reasons usually point at a gate stop: the verification gate (gap-3), or the complaint hand-over to a named human (gap-8, gap-7).

## Known and left

- Whether a session shows a gap is the model's judgment. Code checks only that the step it names exists.
- The labels on Y1 to Y6 are Fable's reading of the register, written before the runs, not a person's.
- The S and V keys were written for the adviser's answer, not for a sweep; flags outside them are read after the run.
- S1 to S5 are stories the system was fixed against. Y1 to Y6 were first seen in this order's runs.
- The sweep runs at the end of a scenario run. The live chat has no sweep.
- One round. The sweep's words were not tuned on any run.
- The road cannot force a tool call. An answer written as text with no tool call is marked invalid and is not counted.

## Notes from the build

1. Old logs hold no `sweep_verdict`. Adding it to `runs.DECISIONS` (stop-1 answer, amendment 7) leaves their replay unchanged. `tests/test_replay_unchanged.py` passes.
2. The V stories load as `unseen2/V1`, but a log's entity id is `V1`. `scripts/check_order22.py` patches `data.load_scenario` for its own replay only, falling back to `unseen2/`. `onyx/data.py` is unchanged.
3. Calls run 4 at a time (`sweep.WORKERS`). Events are written in register order after all 16 have returned.
4. Test 8 also ignores `gate_ms` and `model_ms`, because they are clock readings and never content.
5. A run stopped early (`until` set) has no sweep (amendment 8, test 11).
6. The Sandbox key was made in Iyas's Chrome at 15:00 UTC and read from the clipboard into the run's environment. The clipboard was then cleared, and the key was never printed or saved. On 2026-11-25 Iyas changed the rule for later runs: the key is saved outside the repo and reused until it expires.

## Open questions for hq

1. Fable reads the 43 flags outside the key in parts 1 and 2 (c), plus the one Y5 false alarm, and marks each.
2. Line 3 is not met, so the flag stays off. What comes next (new words, a narrower definition of "shows", or new keys) is a new order, as point 8 says.
