# Working brief: onyx-hackathon-build

Updated 2026-11-20 (wrap, final order 8 built, Opus). Handover for the next session.

## Objective

None open. Final order 8 (family completion) is built in worktree `D:\Projects\engineering\onyx-hackathon-retrieval`, branch `final-family`, cut from `final-retrieval` at 99abc31. Not kept by the order's rule. Never main; tag `submission-2026-11-10` untouched.

## State

- `final-family`: commits 4449b95 (rule frozen, tuning figures) and 2b1a2c9 (set A measured), local only. Pushing needs Iyas's go (the permission check refused it). No PR while PR #7 (`final-retrieval` into `final`) is open: https://github.com/SHRA1M/onyx-hackathon-build/pull/7
- Report-backs for hq, uncommitted in `docs/report-back/`: order 6 (`2026-11-20-final-order-6-retrieval.md`, four questions), order 7 (`2026-11-20-final-order-7-miss-table.md` + `.json`, one question), order 8 (`2026-11-20-final-order-8-family.md`, four questions, with `-families`, `-tuning`, `-heldout` tables beside it).
- Indexes `kb/index-bilingual/bge-m3|ctx1|ctx2|ctx3-bge-m3` exist on this PC only (git-ignored).
- `onyx eval` here rewrites bge-m3 `build_seconds`; restore the two eval files with `git checkout` (see the trap in the background).

## Open questions (for hq, in the order 8 report-back)

1. Family completion: closed, or kept only as a measurement? On set A, Arabic found stays at 16 with families; the plain list at 12 gives 22.
2. 46 of the 52 unhandled tuning targets are in the care agent's verb lists (count for the adviser order).
3. Adding the mandate clauses' families: handed 194 to 200 (tuning, plain ctx2). Wanted in the adviser order?
4. Iyas's go to push `final-family`.

## Next moves

1. `git status`; `git pull`.
2. Iyas takes the order 6, 7 and 8 report-backs to hq. Merge PR #7 only on hq's word; then push `final-family` (on Iyas's go) and open its PR into `final`.
3. Ask Iyas for hq's next order. Do not invent work.

## Carried into the live-app order (hq rulings 2026-11-19 and 2026-11-20)

1. S4 step 3 blocks in all four scored runs until the tool definition makes `services` required (A-08).
2. Disconnection basis, sharing and opt-out lists are empty until the tool definition names their values.
3. The A-12 bridge goes when `trust_level` is its own fact (re-record).
4. A-02 (flag left off) stays xfail.
