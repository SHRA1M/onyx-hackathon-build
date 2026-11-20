# Working brief: onyx-hackathon-build

Updated 2026-11-20 (wrap, final order 5 at Stop 1, Opus). Handover for the next session.

## Objective

Build final order 5, the engine: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-5-engine-2026-11-20.md`. Stopped at its planned Stop 1; waiting for Fable's ruling on the field table. Never main; tag `submission-2026-11-10` untouched.

## State

- Branch `final-engine`, cut from `final` (a820358); holds only this wrap commit. No engine code yet. USD 0 spent.
- Stop 1 file: `docs/report-back/2026-11-20-final-order-5-stop-1.md` (uncommitted, for hq). Fit check answers are in it.

## Next moves

1. `git status`; `git switch final-engine`; `git pull`.
2. Read the order and Fable's Stop 1 ruling (in the hq folder). If no ruling is filed, stop and ask.
3. Build parts A to G, tests first; USD 5 cap set before the first call; one test call first. Report-back `docs/report-back/2026-11-20-final-order-5-engine.md`, not committed.

## Facts found at Stop 1 (do not re-derive)

1. Endpoint ignores `strict`; code must check every tool call. Forced `tool_choice` is refused on Opus/Sonnet 5.5: send `auto`; a reply with no tool call is a failed reply.
2. Retry after a failed check needs request id `<id>-retry` (replay is keyed by id).
3. Null where allowed: drop the key before the gate, so `price_gate` and `_renewal` never read a `null` (they would block or hold on it).
4. Strict xfails to close: A-02 rows (consent-partner-cap, consent-out-of-bundle, price incl. shape:renamed, marketing-outbound x4), A-14 (`test_a_negated_notice_item_does_not_count`), A-12 bridge (`verification-level-achieved:missing`).
