# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus, wrap). Handover for the next session.

## Objective

Final order 14e (facts by code) is built: PR #18 `final-facts-by-code` into `final`, open, not merged. No model call, USD 0. Next from hq: order 14f, then order 15's paid run.

## State

- Order 14e: flag `facts_by_code`, five tighten-only rules; replay of 368 logs: 33 changed (all rule 2), 0 key-allow stops; suite 2248 passed; gate_stops 52/52. Report-back `docs/report-back/2026-11-21-final-order-14e-facts-by-code.md`.
- Order 15: built on `final-rerecord` (`9290e20`), no call made; estimate USD 11.18, cap USD 13, stop at USD 12.50. It must take `final` (with 14e, 14f) before the paid run.

## Open questions

1. S1 step 3: key says hold, new runs block (rule 2). How the eval reads it (hq).
2. Order 15's old rows for the side-by-side: `eval/results.md` Governed is C3, not C5 (asked in its interim report-back).

## Next moves

1. `git status`; Iyas merges PR #18 when CI passes (`gh pr checks 18 --watch`).
2. Order 14f from hq, in a fresh session, branch from `final`.
3. Then merge `final` into `final-rerecord` and run order 15 on hq's go.
