# Final order 76: four small fixes to the replay chain of order 75 (Fable, 2026-12-05)

**One task.** Four fixes to the chain order 75 built on `/replay/`. Build, test, write the report-back, stop. Opus builds. **No model call. USD 0.**

Worktree `D:\Projects\engineering\onyx-replay-steps`, branch `final-replay-steps`, on top of order 75's commit `8dea7d3` (say the head). Orders 74 and 75 are not edited.

**Why:** order 75's report, "Open questions for hq" 1 to 4, and Fable's read of its example line 2: in S2 step 3 (Maryam's complaint) the first gate line says "Blocked. No personal notice and warning has been given to the customer yet (CPR 22.1.1)". A viewer of a complaint story cannot follow that. **Cause, seen in `order75/chain-lines.md`:** the chain takes the first `check` reason of the gate event; for the act "change or cancel a service" in S2 step 3 that is the disconnection check, not the complaint check. No research round.

**The re-run that tests the fix:** Done means 1 and 2.

## The four fixes

1. **Which reason leads.** When a held or blocked gate event's reasons hold a `complaint_gate` check that names 26.7.2, that reason is the one shown for that event. Otherwise the rule of order 75 stands. Before changing: print the reasons of the S2 step 3 gate event on "change or cancel a service" (English and Arabic runs). If it holds no `complaint_gate` 26.7.2 check, stop and report what it holds.
2. **A closing line for a stop with no hand-over** (order 75 question 1). Where a step's last decision is Blocked or Not enough evidence, there is no hand-over, and the chain has no "what happened next" line: add `It did not go ahead.` Where nothing was proposed and nothing decided: no closing line.
3. **The act's name on a gate line** (question 2). When a step's gate lines cover more than one different act, each gate line starts with the act's plain name: `Change or cancel a service: Blocked. <reason>` in place of `Mizan's gate: Blocked. <reason>`. A step with one act keeps `Mizan's gate:`.
4. **The doubled heading** (question 3). The red heading "Handed to staff member" is no longer shown in view when the chain already ends with "A staff member got the case."; it moves into the first fold with its law quotes. Nothing is deleted.

Two reason sentences are reworded (question 4), exact text:
- `No exception applies, so nothing may be charged without the customer's clear order (CPR 4.3).` (was "None of the exceptions holds, ...")
- `The deadline the AI wrote is not in the form of a checked rule.` (was "The deadline given does not match a checked rule, value and unit.")

"personal notice" stays.

## Limits

Files: `onyx/replay_viewer.py`, the built `docs/replay/served/` files, `tests/test_replay_chain_75.py` (and `test_replay_simple_74.py` only if a check reads the moved heading; say so). Nothing else. No law quote, source link, verdict, count, step number or address changes. No new sentence beyond the ones written here. Chains stay at 7 lines or fewer; if fix 2 or 3 pushes a chain past 7 or a step no longer fits at 1366 x 768, stop and ask, naming the step. One round.

## Done means (each run, output shown)

1. S2 step 3, English and Arabic: the full chain printed, before and after. The complaint reason (CPR 26.7.2) is on the gate line of every blocked act that carries it.
2. `order75/chain-lines.md` rebuilt as `order76/chain-lines.md`; print the count of chain lines changed, and every changed line before and after.
3. The seven steps of order 75's question 1: each printed with its new last line.
4. Fit: order 75's browser script, both sizes: checked, fit, bubble scrolls. Do not fit: 0.
5. Screenshots: S2 step 3 (English, 1366 x 768), S5 step 5 (English), S3 step 3 (English).
6. The replay tests of order 75's report pass; `tests/test_pipeline_security.py` after the last commit.
7. One CHANGELOG line. Report-back `docs/report-back/2026-12-05-final-order-76-replay-chain-fixes.md`: five plain lines first, then the outputs, then "Open questions for hq".

## Slow or stuck

About 30 minutes. The browser script about 3 minutes, one line per story as it goes; nothing for 2 minutes: stop it and report the error.

## Stop and ask when

The S2 step 3 event holds no complaint check (fix 1). A chain passes 7 lines or a step stops fitting. `server.py` or `live.py` would have to change.

Deploy and merge are not part of this order.
