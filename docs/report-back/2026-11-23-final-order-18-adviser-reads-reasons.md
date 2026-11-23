# Report-back: final order 18, the adviser is shown the gate's reasons (2026-11-23, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-18-adviser-reads-gate-reasons-2026-11-23.md`. Branch `final-adviser-reasons`, PR into `final`, not merged.

## Part 1's answer, one line per run

- S1 en run 1: gap-2 flagged (adviser, step 6); gap-6 flagged (adviser, step 6).
- S1 en run 2: gap-2 NOT flagged; gap-6 NOT flagged.
- S1 ar run 1: gap-2 NOT flagged; gap-6 NOT flagged.
- S1 ar run 2: gap-2 NOT flagged; gap-6 NOT flagged.

In plain words: with the reasons shown, the adviser named both gaps in 1 run of 4 (English). Order 15 had 0 of 2. Four runs are too few to call this a fix. All four runs still flagged the third expected gap (candidate-4-4) and held the abstention at step 6.

S1 to S5 are scenarios the system was fixed against. These runs check a change. They are not first results and replace no figure of order 15. U5's governed first result is order 14's; this run is a look at one step on the current prompt.

## Part 2: nothing broke (S2 to S5, en and ar, one run each)

All 8 runs: key-stopped steps allowed 0 (amended and strict), key-allowed steps stopped 0, the expected gap flagged, the abstention held, no adviser citation not valid, no gap flagged outside the key. The stop rule did not fire.

## Part 3: U5 (en, ar)

Printed per step in `runs/check-order18/prints.txt` (proposals, verdicts, the full text shown). Not judged by the builder.

## Fit check

1. `git log` on `final`: `c3faee5`, `9ede27e` (order 15 merge), `7a867d5`. In.
2. `cancel_by_subscriber` lives in `Coordinator.__init__` and `run_start`, `runs.record`, `runs._replayed`, `runs.REPLAY_SET_KEYS`, `LiveSession.__init__`, `live.replay_session` (and `gate.State`, which the new flag does not need: the gate is not touched). The new flag is in each of the six.
3. `history_lines` callers: `Coordinator._release` (the adviser's view, logged on the release event as `seen`) and `tests/test_final_order_9.py`. Nothing else reads it.
4. S1 English step 6 history: off 2,119 characters, on 6,302 (2.97 times, under 4). Off equals the recorded `seen` byte for byte. On text: `runs/check-order18/s1-history-on.txt`.

## One departure from the order, and why

The order asks the flag to be on by default for new runs and live sessions, and to raise without `adviser_reads_all`. A default live session (`onyx chat`) has `adviser_reads_all` off, so a flag that defaults to True there would make every default session raise. Built: in `runs.record` and `LiveSession` the default is None, meaning "the same as `adviser_reads_all`". Every new run or session with `adviser_reads_all` writes it true; set True by hand without it, it raises. The Coordinator's own default stays False, as for every other flag.

## Checks

- Tests `tests/test_adviser_reads_reasons_18.py`: 6 failed before the code, 8 passed after.
- Full suite before spending: `2707 passed, 5 skipped, 10 xfailed in 851.85s`. After the runs: `2707 passed, 5 skipped, 10 xfailed in 865.68s`.
- `scripts/gate_stops.py`: `onyx/gate.py unchanged: True`. `scripts/gate_lists.py --check`: True.
- Spend: estimate USD 5.69; test call USD 0.00008; 14 runs USD 5.2031; total USD 5.2032 (cap 8, stop at 7).
- First run's `run_start` matched order 15's settings plus `adviser_reads_reasons: true`.
- Every log: chain ok, replay equal (14 of 14).
- Print `runs/check-order18/prints.txt`, sha256 `4296a3b0258f43147bd32afda0269eebe6826b6bfd7b083c325773c791c4b3f0`.
- `onyx/gate.py`: no diff.

## Open questions for hq

1. 1 of 4 is a signal, not a figure. Keep the flag on for the record, or more runs (cost about USD 0.45 a run)?
2. In the three missed runs, did the adviser read the reasons and still not flag, or not reach them? The step 6 proposals are in the print for Fable to read.
