# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus, wrap). Handover for the next session.

## Objective

Final order 14g (the notice is read by code) is built and merged into `final` (PR #20, `4440a28`); this wrap commit sits on `final-notice-by-code`, one ahead. No model call, USD 0.

## State

- 14g: flag `notice_by_code`; replay 6 changed (the six expected English-only S4 notices), 0 other key-allow stops; suite 2361 passed; gate_stops 54/54. Report-back `docs/report-back/2026-11-21-final-order-14g-notice-by-code.md`.
- 14f and amendment 1: merged into `final` (`028d4aa`).
- Order 15: built on `final-rerecord` (`9290e20`), no call made; estimate USD 11.18, cap USD 13, stop at USD 12.50. It must take `final` (with 14e, 14f, 14g) before the paid run.

## Open questions

1. For hq: the tool-fields prompt tells the model to write every message in the run's language; v6.1 asks for a bilingual notice. Fable decides what S4 does in the paid runs.
2. Order 15's old rows for the side-by-side: `eval/results.md` Governed is C3, not C5 (asked in its interim report-back).

## Next moves

1. Push this wrap commit (`final-notice-by-code`, one ahead) and bring it into `final`.
2. Hq's answer on question 1, in a fresh session.
3. Before order 15's paid run: merge `final` into `final-rerecord`.
