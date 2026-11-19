# Working brief: onyx-hackathon-build

Updated 2026-11-19 (wrap, final order 3 stopped before code, Opus). Handover for the next session.

## Objective

Build hq's final order 3 (`D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-3-gate-fail-closed-2026-11-19.md`) on branch `final-gate-fail-closed` (made from `final` 9bd15bf), PR into `final`. Never main; tag `submission-2026-11-10` untouched.

## State

- Order 2 merged into `final` (PR #4). Branch for order 3 exists, nothing built.
- Fit check stop answered by hq: known argument names per verb = recorded proposals + prompt hints + names the gate reads; unknown name: hold.
- Second stop, waiting: `docs/report-back/2026-11-19-final-order-3-stop-2.md`.

## Open questions (for hq)

1. `opt_out_route` list empty (no recorded proposal has it): accept every route blocking, or move A-04 to the live-app order?
2. A-12 would hold 8 key-allowed run-steps (S1-2, S2-2): accept, read the adviser's listed level, or other?
3. Rule 3 lists from all `runs/` logs except `_failed`, or `runs/c5` only?

## Notes for the build

- Scenario fact values already dumped: permits forms include `terms_accepted` "explicit tap on 'Accept'; ...", `dpia_on_file` "yes, DPIA-2026-03 ...", contract/notice "yes, ..." strings; bars no-form `marketing_opt_out: "none on file"`. `time` forms: `HH:MM` and `YYYY-MM-DD HH:MM (synthetic)`.
- `gate_checks.json` rows name stopping lines by number: any gate.py edit shifts them, and new stops need rows.
- Coordinator line 234 also calls `gate._yes` (grievance): a bars fact.

## Next moves

1. `git status`; `git switch final-gate-fail-closed`; `git pull origin final`.
2. Read hq's answers, then build.
