# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus, wrap). Handover for the next session.

## Objective

Final order 14f (message by code) is built: PR #19 `final-message-by-code` into `final`, open, not merged. No model call, USD 0. Order 14e and its amendment 1 are merged (`c65f733`).

## State

- 14f: flag `message_by_code`, `message_gate` with five tighten-only rules; replay of 368 logs: 0 changed, 0 key-allow stops, 0 cancels stop; suite 2279 passed; gate_stops 52/52. Report-back `docs/report-back/2026-11-21-final-order-14f-message-by-code.md`.
- Order 15: built on `final-rerecord` (`9290e20`), no call made; estimate USD 11.18, cap USD 13, stop at USD 12.50. It must take `final` (with 14e, 14f) before the paid run.

## Open questions

1. Order 15's old rows for the side-by-side: `eval/results.md` Governed is C3, not C5 (asked in its interim report-back).
2. Known and left from 14f: plain "N days" (en/ar) is not read by the deadline check.

## Next moves

1. `git status`; Iyas merges PR #19 when CI passes (`gh pr checks 19 --watch`).
2. Hq's next order (14g, the disconnection notice, or order 15's go), in a fresh session.
3. Before order 15's paid run: merge `final` into `final-rerecord`.
