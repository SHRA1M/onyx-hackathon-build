# Report-back: final order 39a, the old sweep logs read again by one rule (2026-11-30)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-39a-sweep-free-read-2026-11-30.md`. Built on Opus, branch `final-sweep-free-read` from `final`. No model call, no Sandbox, USD 0.

Sandbox check runs of 2026-11-25, re-sorted; never a figure.

## In plain words

The script read the 48 old runs and sorted all 93 "yes" answers of the sweep. 33 were gaps the key expected. 15 were raised by the adviser too in the same run. 45 stand alone, and each one is printed whole, with the sweep's reason and what the gates did at that step. The data has no field linking a gate rule to a gap id, so "backed by a gate" was not used and counts 0. No reading of the flags is made here: that is Fable's.

## Fit check (step 1)

1. `runs/check-order22`: 36 run logs, 36 carry sweep answers. `runs/check-order23`: 12 run logs, 12 carry sweep answers. Matches the report-backs (36; order 23: 12).
2. Sweep answer: actor `sweep`, action `sweep_verdict`, entity id `<story>-sweep-<gap>`; `new_value` fields `gap`, `shows` (yes/no), `mark` (`flagged` = yes), `step`, `reason`. 768 answers: 93 `flagged`/yes, 675 `not shown`/no.
3. Adviser's own gap flags: action `abstain` by actor `adviser`, `new_value.gaps` (entity id `<story>-<step>`), plus any `flag_gap` proposal at a gate event; read with `onyx.eval._run_flags`, the reader orders 22 and 23 counted with.
4. Gate stop: actor `gate`, action `gate`, `verdict` (allow / hold / block; no "insufficient evidence" verdict occurs at a gate in these logs), entity id `<story>-<step>-<agent>`, `new_value.reasons[]` with `gate` (rule name), `kind`, `clause`, `text`.
5. Link gate rule to gap id in `onyx/data/gaps.json`, `rules.json`, `gate_lists.json`: **no link in the data.** No field value names a gap id, a rule id or a gate name from the other side. The only hits were the English word "records" inside prose in `gaps.json` (candidate 0 `name`, gaps 12 and 13 `uae_position`, gap 14 `gap`: "No records found", "shows no records"); these are listed in the print as "not a link". So rule 2(b) is not used.

## Totals (step 2 rule, applied by code)

| | yes | expected | backed by adviser | backed by gate | alone |
|---|---|---|---|---|---|
| check-order22 | 82 | 33 | 15 | 0 | 34 |
| check-order23 | 11 | 0 | 0 | 0 | 11 |
| both | 93 | 33 | 15 | 0 | 45 |

"Alone" by gap id: gap-1 5, gap-3 8, gap-6 2, gap-7 9, gap-8 18, gap-12 3.

## The print

`runs/check-order39a/prints.txt` (640 lines, LF, force-added since `*.txt` is gitignored). Script: `scripts/sweep_free_read_39a.py`.

## Done means

1. Two runs, same file: `9593dfcfb87254e8682bc06025ece6d1aea4fcfb52cdd46326c5e495c1ed06b5` both times.
2. Yes answers: print 93 (82 + 11); logs (mark `flagged`) 93 (82 + 11). Equal.
3. `git diff final -- onyx/ tests/`: 0 lines.
4. Branch `final-sweep-free-read` pushed; PR #56 into `final` opened (https://github.com/SHRA1M/onyx-hackathon-build/pull/56). Merge: refused by the session's permission check, so the merge line was given to Iyas. Not merged at the time of writing.

Suite: not run (nothing under `onyx/` or `tests/` changes).

## A reading taken, for Fable to confirm

- The order says "`gaps_expected` of that story's key". S keys and the V key (cold2, per step) have a field of that name. The Y and Z keys (cold3, written for the sweep) name the same thing `expected` ("the sweep should flag it"). The script uses `expected` for Y and Z, as order 22 and 23's scripts did. Their `either` lists are shown in the print's key section and never counted: an `either` flag that the adviser did not raise is sorted "alone" by the rule as written.
- "At any step" for the adviser's flags: the run's whole set from `_run_flags`, whatever step.
