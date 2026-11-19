# Working brief: onyx-hackathon-build

Updated 2026-11-19 (wrap, final order 3 done and merged, Opus). Handover for the next session.

## Objective

None open. Final order 3 is merged into `final` (PR #5). Next work comes from hq: the live-app order. Never main; tag `submission-2026-11-10` untouched.

## State

- `final` at 3a93c20 holds orders 1 to 3. Gate version `fail_closed` on by default.
- Report-back `docs/report-back/2026-11-20-final-order-3-gate-fail-closed.md` is final and uncommitted; hq collects it.
- Older report-backs in `docs/report-back/` (2026-11-19 and 2026-11-20) are also uncommitted, as their orders said.

## Next moves

1. `git status`; `git switch final`; `git pull`.
2. Ask Iyas for hq's next order. Do not invent work.

## Carried into the live-app order (hq ruling 2026-11-19)

1. S4 step 3 blocks in all four scored runs until the tool definition makes `services` required (A-08).
2. The disconnection basis list holds one free-text Arabic sentence; `basis` becomes a fixed-value field.
3. Sharing and opt-out lists are empty until the tool definition names their values.
4. The A-12 bridge goes when `trust_level` is its own fact (re-record).
