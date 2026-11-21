# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus, wrap). Handover for the next session.

## Objective

Order 14c is built, run and in PR #16 (into `final`), not merged. Next: order 15, when hq writes it.

## State

- Order 14b: PR #15 merged into `final` (`35be5df`). Re-run USD 1.16.
- Order 14c: branch `final-authority-hold`, PR #16 open. Re-run USD 0.41; suite 2152 passed; 51 of 51 stopping points
  caught. Report-back `docs/report-back/2026-11-21-final-order-14c-authority-hold.md`.

## Open questions (for hq, in the report-backs)

1. 14c: U6 Arabic step 2 read as a Consumer Complaint (block); the English twin is not.
2. 14c: no page yet for the named person who takes the held request (the pages order).
3. 14b: English "May" blocks "you may opt out"; live chats have no notice date, so price notices there are held.

## Next moves

1. `git status`; check PR #16: `gh pr checks 16`. Merge with Iyas's word: `gh pr merge 16 --merge`.
2. Then order 15 from `D:\Projects\hq\mizan\ai-for-good-hackathon\`, in a fresh session.
