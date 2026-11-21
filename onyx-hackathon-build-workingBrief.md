# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus). Handover for the next session.

## Objective

None open. Final order 12 is built: PR #12 (`final-cancel` into `final`), not merged. Never main; tag
`submission-2026-11-10` untouched.

## State

- `final` holds orders 5, 6, 7, 9, 10 and 11. `final-cancel` adds order 12 and order 11's wrap commit (it had missed
  `final`).
- Order 12: an allowed cancel withdraws every waiting sale; T02 re-run USD 0.32. Care prompt v6.2 is the big run's.

## Open questions (hq)

- Order 12: three (section 9): active-product cancel while a sale waits; let a cancel carry `sku`; log superseded and
  fix `live.replay` for v6.2. Order 11: three. Order 10: three. Order 9: four. Order 5: three chat observations.
  Orders 6 and 7: report-backs still uncommitted here.

## Next moves

1. `git status`; `git pull` on the branch hq names (`final-cancel` if PR #12 is still open).
2. Iyas takes the order 12 report-back to hq; hq rules on merging PR #12.
3. The next order in a fresh session. Do not invent work.

## Carried into the live-app order (hq rulings 2026-11-19 and 2026-11-20)

1. S4 step 3 blocks in all four scored runs until the tool definition makes `services` required (A-08).
2. Disconnection basis, sharing and opt-out lists are empty until the tool definition names their values.
3. The A-12 bridge goes when `trust_level` is its own fact (re-record).
4. A-02 (flag left off) stays xfail.
