# Final order 39a: the old sweep logs, read again by one rule (Fable, 2026-11-30)

Ruling behind it: `D:\Projects\hq\mizan\ai-for-good-hackathon\gaps-and-pages-ruling-2026-11-30-fable.md`, section 3. No research behind it: the cause is seen in the logs (order 22 and 23 read rulings), and this order builds no fix; it counts.

Repo: `D:\Projects\engineering\onyx-hackathon-build`. Branch `final-sweep-free-read`, cut from `final`. Built on Opus. One task. When the report-back is written, the session stops.

**Sources allowed:** this file, the ruling above, the order 22 and 23 read rulings in the same folder, the repo. If something needed is not in them, stop and ask.

**Time:** about 40 minutes. No model call. USD 0. Print a line after each numbered step.

## Task

A script `scripts/sweep_free_read_39a.py` reads the recorded runs in `runs/check-order22` and `runs/check-order23` and sorts every sweep flag into one of three kinds. It writes one print file. Nothing is run against a model.

1. Fit check, before the script, printed:
   - how many run logs each folder holds, and how many carry sweep answers;
   - where a sweep answer sits in a log (the event name and its fields: gap id, yes or no, step, reason);
   - where the adviser's own gap flags sit in the same log;
   - where a gate's stop sits (rule name, verdict, reason);
   - **whether the repo's own data links a gate rule to a gap id** (look in `onyx/data/gaps.json`, `onyx/data/rules.json`, `onyx/data/gate_lists.json` for a field that names one from the other). Print the field, or print "no link in the data".
2. The rule, fixed here, applied by code to every sweep answer that says yes:
   - **expected**: the gap id is in `gaps_expected` of that story's key.
   - **backed**: not expected, and in the same run either (a) the adviser's own answer flagged the same gap id at any step, or (b) a gate stopped a step (hold, block or insufficient evidence) and the data of fit check 1 links that gate rule to this gap id. If the data holds no such link, (b) is not used; no table is written by the builder.
   - **alone**: every other yes.
3. The print file `runs/check-order39a/prints.txt`:
   - one table per folder: story, language, run, then the counts expected / backed by adviser / backed by gate / alone;
   - one total line per folder and one for both;
   - a count of "alone" by gap id;
   - **every "alone" flag whole**: story, language, run, gap id, step, the sweep's reason uncut, and the gate's verdict and reason at that step;
   - for each story's key: which expected gaps the sweep said yes to, and which it missed.
4. Report-back at `docs/report-back/2026-11-30-final-order-39a-sweep-free-read.md`: the fit check's five lines, the three totals, the path of the print. No reading of the flags, no judgment on which are right: that is Fable's.

## Done means (each run, output in the report-back)

1. The script runs twice and writes the same file both times (print the two hashes).
2. The count of yes answers in the print equals the count of yes answers in the logs (both printed).
3. `git diff final -- onyx/ tests/` is empty. Printed.
4. Branch pushed, PR opened into `final`, merged if the session's permission check allows; else the merge line is given to Iyas between `//` lines.

The full suite is not run by this order (nothing under `onyx/` or `tests/` changes); the report says "suite: not run".

## Limits

- No model call. No Sandbox. USD 0.
- Nothing under `onyx/` or `tests/` is edited. No key file is edited.
- The rule in step 2 is not changed, widened or narrowed. If it cannot be applied as written, stop.
- No count from this order is a figure. The report and the print carry the line: "Sandbox check runs of 2026-11-25, re-sorted; never a figure."
- Nothing about competitors, the history clean or the old repo goes into any repo file.

## Stop and ask when

- The logs do not carry the sweep's answers per gap id and step.
- A story in the logs has no key with `gaps_expected`.
- The two folders hold a different number of runs than their report-backs say (36 and the order 23 count).
