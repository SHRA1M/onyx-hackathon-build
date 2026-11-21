# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus, wrap). Handover for the next session.

## Objective

Final order 14f and its amendment 1 (plain days) are built: PR #19 `final-message-by-code` into `final`, open, not merged (`2d2d732`). No model call, USD 0.

## State

- 14f amendment 1: plain days read under `message_by_code`, backed by catalogue term, calendar days, the operator's file or past dates. Replay against 14f: 0 changed, 0 key-allow stops, "neither" empty. Suite 2320 passed. Report-back `docs/report-back/2026-11-21-final-order-14f-message-by-code.md`, section "Amendment 1".
- Order 15: built on `final-rerecord` (`9290e20`), no call made; estimate USD 11.18, cap USD 13, stop at USD 12.50. It must take `final` (with 14e, 14f) before the paid run.

## Open questions

1. Order 15's old rows for the side-by-side: `eval/results.md` Governed is C3, not C5 (asked in its interim report-back).

## Next moves

1. `git status`; Iyas merges PR #19 when CI passes (`gh pr checks 19 --watch`).
2. Hq's next order (14g, or order 15's go), in a fresh session.
3. Before order 15's paid run: merge `final` into `final-rerecord`.
