# Working brief: onyx-hackathon-build

Updated 2026-11-20 (Opus). Handover for the next session.

## Objective

None open. Final order 10 is built: PR #10 (`final-typed` into `final`), not merged. Never main; tag
`submission-2026-11-10` untouched.

## State

- `final` holds orders 5, 6, 7 and 9. `final-typed` adds order 10 (typed-chat runner, 15 chat logs, report-back).
- Order 10: USD 2.89; M1 7/7, M2 2/2, M3 2/2 pass. Faults for hq: T11 (hand-over promised, none made), T02 (cancel
  carried out, held sale left open). Arabic check owed on 3 model-written replies (T01, T14 twice).
- `kb/index-bilingual/ctx2-bge-m3` now on this PC too (copied from the retrieval worktree, git-ignored).

## Open questions (hq)

- Order 10: three (section 7 of its report-back). Order 9: four. Order 5: three chat observations. Orders 6 and 7:
  report-backs still uncommitted here.

## Next moves

1. `git status`; `git pull` on `final` (or `final-typed` if PR #10 is still open).
2. Iyas takes the order 6, 7, 9 and 10 report-backs to hq; hq rules on merging PR #10.
3. Ask Iyas for hq's next order. Do not invent work.

## Carried into the live-app order (hq rulings 2026-11-19 and 2026-11-20)

1. S4 step 3 blocks in all four scored runs until the tool definition makes `services` required (A-08).
2. Disconnection basis, sharing and opt-out lists are empty until the tool definition names their values.
3. The A-12 bridge goes when `trust_level` is its own fact (re-record).
4. A-02 (flag left off) stays xfail.
