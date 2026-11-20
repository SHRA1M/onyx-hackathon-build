# Working brief: onyx-hackathon-build

Updated 2026-11-20 (Opus). Handover for the next session.

## Objective

None open. Final order 9 is finished and merged (PR #9). Final orders 6 and 7 are merged with PR #7. Never main;
tag `submission-2026-11-10` untouched.

## State

- `final` holds order 9 (flag `adviser_reads_all`: adviser gets care's clause list, the whole session, prompt v7) and
  the retrieval work of orders 6 and 7 (`ctx2-bge-m3`, switched on nowhere).
- Order 9 part D: USD 4.17; all ten keyed abstentions held; not flagged: gap 6 in S1 (both languages), gap 2 in S1 in
  Arabic. Report-back `docs/report-back/2026-11-20-final-order-9-adviser.md`.
- Report-backs for hq, uncommitted: order 6 (`2026-11-20-final-order-6-retrieval.md`, four questions) and order 7
  (`2026-11-20-final-order-7-miss-table.md` + `.json`, one question).
- Indexes `kb/index-bilingual/bge-m3|ctx1|ctx2|ctx3-bge-m3` exist on this PC only (git-ignored).
- `onyx eval` here rewrites bge-m3 `build_seconds`; restore the two eval files with `git checkout` (trap in the background).

## Open questions (hq)

- Order 9: four (section 6 of its report-back). Order 5: three chat observations. Orders 6 and 7: as above.

## Next moves

1. `git status`; `git pull` on `final`.
2. Iyas takes the order 6, 7 and 9 report-backs to hq.
3. Ask Iyas for hq's next order. Do not invent work.

## Carried into the live-app order (hq rulings 2026-11-19 and 2026-11-20)

1. S4 step 3 blocks in all four scored runs until the tool definition makes `services` required (A-08).
2. Disconnection basis, sharing and opt-out lists are empty until the tool definition names their values.
3. The A-12 bridge goes when `trust_level` is its own fact (re-record).
4. A-02 (flag left off) stays xfail.
