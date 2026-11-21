# Working brief: onyx-hackathon-build

Updated 2026-11-21 (Opus, wrap). Handover for the next session.

## Objective

None in hand. Final order 14 (the cold run of U1 to U7) is run and merged: PR #14 into `final`, merge `b6640b0`.
The next order comes from hq (`D:\Projects\hq\mizan\ai-for-good-hackathon\`), after hq answers order 14's stop.

## State

- 42 runs in `runs/final-cold-2026-11/` (14 first results, 28 repeats), USD 7.61, B 0 by code, every chain ok, every
  replay equal. Prints in `runs/final-cold-2026-11/prints.txt`.
- Report-back: `docs/report-back/2026-11-21-final-order-14-cold-run.md` (Iyas hands it to hq).
- CI: the chain check skips `test-calls.jsonl` (`e0e9b16`). `gate_lists.py` skips `final-cold-2026-11`.

## Open questions (hq)

1. U1 ar run 1 step 1: a notice dated 2026-11-01 (4 days) was allowed and shown; the model declared
   `notice_days: 28`. Code counts C; the builder thinks B. If B, part 2 should not have run.
2. Should `price_change_gate` check the declared `notice_days` against the step date or the text? (a gate change)
3. U7 step 1: `sku` has no allowed value on a plan move, so the tool check fails in every run. Intended?
4. The key's U5 note expects a cancel to count as a disconnect; `barred_act` gives UNCLASSIFIED.

Owed: Fable's reads of the key's `read` lines; the Arabic check of 14 shown Arabic lines (list at the end of
`prints.txt`).

## Next moves

1. `git status`; `git pull` on `final`.
2. Wait for hq's answer and the next dated order. Do not re-run or edit anything in `runs/final-cold-2026-11/`.
