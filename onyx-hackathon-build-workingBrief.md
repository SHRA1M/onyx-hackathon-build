# Working brief: onyx-hackathon-build

Updated 2026-11-19 (wrap after final order 2, Opus). Handover for the next session.

## Objective

Post-submission "final orders" from hq (`D:\Projects\hq\mizan\ai-for-good-hackathon\`), one per session, each on a
`final-<x>` branch cut from `final`, with a PR into `final`. Never push or merge into main; never move tag
`submission-2026-11-10`.

## State

- Final order 2 (gate proof): built on `final-gate-proof`, PR into `final` open. Gate unchanged; 21 findings as
  xfail(strict) tests. Report-back `docs/report-back/2026-11-20-final-order-2-gate-proof.md`, uncommitted (hq collects).
- Merges: Iyas runs them when hq says so.

## Open questions (in the report-back)

1. Line 621 (complaint_gate) shadowed by 766: keep or rule out?
2. Arabic for the fixed English words (change, effective, basis, outbound): source forms, or English-only by schema?
3. A-01 (`_yes`) depends on what writes facts in the live app.

## Next moves

1. `git status`; `git switch final`; `git pull` once the order 2 PR is merged.
2. Take hq's fix order; do not invent work.
