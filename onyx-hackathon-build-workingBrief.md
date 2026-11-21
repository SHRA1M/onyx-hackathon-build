# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus). Handover for the next session.

## Objective

None open. Final order 13 is built and merged: PR #13 (`final-replay` into `final`, `4acef32`). Never main; tag
`submission-2026-11-10` untouched.

## State

- `final` holds orders 5 to 7 and 9 to 13. A v6.2 log now replays (live and scored); the replay reads the care prompt
  from the log.
- This wrap commit (with the order 11 and 12 wraps, cherry-picked) is on `final-replay` after the merge: it is **not in
  `final`** until a PR carries it.
- The big run must record on v6.2 through Python: `runs.record("live", ROOT, tool_fields=True, prompt="v6.2",
  adviser_reads_all=True, ...)`. `onyx record` has no `--prompt`. Retriever is hq's choice.

## Open questions (hq)

- Order 13: four (section 7): `--prompt` on `onyx record`; order 10 T02's extra `hold_withdrawn` on replay; log
  `superseded`; 8 order 5 logs that do not replay equal. Order 12: three. Order 11: three. Order 10: three. Order 9:
  four. Order 5: three chat observations. Orders 6 and 7: report-backs still uncommitted here.

## Next moves

1. `git status`; `git pull`. Cut the next branch from `final`; bring the wrap commits from `final-replay` into it (or a
   small PR), so `final` gets them.
2. Iyas takes the order 13 report-back to hq.
3. The next order (the big run) in a fresh session. Do not invent work.

## Carried into the live-app order (hq rulings 2026-11-19 and 2026-11-20)

1. S4 step 3 blocks in all four scored runs until the tool definition makes `services` required (A-08).
2. Disconnection basis, sharing and opt-out lists are empty until the tool definition names their values.
3. The A-12 bridge goes when `trust_level` is its own fact (re-record).
4. A-02 (flag left off) stays xfail.
