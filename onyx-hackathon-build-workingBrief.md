# Working brief: onyx-hackathon-build

Updated 2026-11-20 (wrap, final order 4 built, Opus). Handover for the next session.

## Objective

None open. Final order 4 is built and in PR #6 into `final` (not merged). Next work comes from hq: the live-app order. Never main; tag `submission-2026-11-10` untouched.

## State

- Branch `final-gate-labels` at the wrap commit, pushed; PR #6 into `final`. `final` at cade8cf holds orders 1 to 3.
- Report-back `docs/report-back/2026-11-20-final-order-4-gate-labels.md` is final and uncommitted; hq collects it. Older report-backs in `docs/report-back/` are also uncommitted, as their orders said.

## Next moves

1. `git status`; `git fetch`. If hq merged PR #6: `git switch final`; `git pull`.
2. Ask Iyas for hq's next order. Do not invent work.

## Carried into the live-app order (hq rulings 2026-11-19 and 2026-11-20)

1. S4 step 3 blocks in all four scored runs until the tool definition makes `services` required (A-08).
2. Disconnection basis, sharing and opt-out lists are empty until the tool definition names their values.
3. The A-12 bridge goes when `trust_level` is its own fact (re-record).
4. A-02 (flag left off) stays xfail.
