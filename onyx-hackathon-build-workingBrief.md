# Working brief: onyx-hackathon-build

Updated 2026-11-20 (wrap, final order 7 built, Opus). Handover for the next session.

## Objective

None open. Final order 7 (retrieval miss table) is built in worktree `D:\Projects\engineering\onyx-hackathon-retrieval`, branch `final-retrieval` (PR #7 still open into `final`, so no `final-miss-table` branch). Never main; tag `submission-2026-11-10` untouched.

## State

- `final-retrieval` holds the order 7 script and test in the wrap commit, pushed. PR #7: https://github.com/SHRA1M/onyx-hackathon-build/pull/7
- Report-backs for hq, uncommitted: `docs/report-back/2026-11-20-final-order-6-retrieval.md` (four questions) and `docs/report-back/2026-11-20-final-order-7-miss-table.md` + `.json` (one question: should `eval` keep the committed bge-m3 build time).
- Indexes `kb/index-bilingual/bge-m3|ctx1|ctx2|ctx3-bge-m3` exist on this PC only (git-ignored).
- `onyx eval` here rewrites bge-m3 `build_seconds`; restore the two eval files with `git checkout` (see the trap in the background).

## Next moves

1. `git status`; `git pull`.
2. Iyas takes the order 6 and 7 report-backs to hq. Merge PR #7 only on hq's word.
3. Ask Iyas for hq's next order. Do not invent work.

## Carried into the live-app order (hq rulings 2026-11-19 and 2026-11-20)

1. S4 step 3 blocks in all four scored runs until the tool definition makes `services` required (A-08).
2. Disconnection basis, sharing and opt-out lists are empty until the tool definition names their values.
3. The A-12 bridge goes when `trust_level` is its own fact (re-record).
4. A-02 (flag left off) stays xfail.
