# Working brief: onyx-hackathon-build

Updated 2026-11-26 (Opus, wrap). Handover for the next session.

## Objective

Finish final order 28 (`D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-28-adviser-reads-the-lead-in-2026-11-26.md`) on branch `final-lead-in`. Build, tests and commit are done (`c677037`, before any model call). What is left is the Sandbox runs, the prints, the after-suite, `gate_stops.py`, the report-back and the PR. Interim: `docs/report-back/2026-11-26-final-order-28-lead-in-interim.md`.

## Next moves

1. `--first`, then `--rest`, then `--print` (`scripts/lead_in_order28.py`, launched with `--with sentence-transformers==6.2.0`). About 15 minutes of runs.
2. Suite after the runs, one file per process, to `runs/check-lead-in/suite-after-runs.log`. Reprint `scripts/gate_stops.py`.
3. Report-back `docs/report-back/2026-11-26-final-order-28-lead-in.md`: open with the three English Q10 answers in full, then the Arabic three, then part 2 beside order 27. Carry the two "Known and left" lines the order gives.
4. Force-add the prints and `progress.txt`. Commit, push, PR against `final`. Do not merge.

## Things to know

- Saved Sandbox key made 21:41 UTC on 2026-11-25, refused from 09:41 UTC on 2026-11-26. After that, a fresh key in Iyas's Chrome.
- A part 1 English answer that says "may": report it, make no second change.
- PR #42 (order 27) is still open. Merge only on hq's word.
