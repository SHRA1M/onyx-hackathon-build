# Working brief: onyx-hackathon-build

Updated 2026-11-29 (Opus, wrap, on `final-rerecord-2`). Handover for the next session.

## Objective

Final order 35b: the paid re-record run on our key, 2026-11-30. Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-35b-re-record-run-2026-11-30.md`.

## Where it stands

- Order 35a is finished and accepted by Fable. PR #52 (`final-rerecord-2` into `final`) is open, not merged: merge only on Iyas's word, before 35b starts.
- `scripts/rerecord_order35.py --estimate`: USD 28.62 of the USD 30 total. Part 1 USD 10.75 against its cap 13 (stop 11.70). Part 1c is 16 chats.
- 35b's scope (full, or keep USD 80) is Iyas's word.

## Next moves

1. Merge PR #52 on Iyas's word; cut 35b's branch from `origin/final` as its order says.
2. Build 35b, one task. Launch with `uv run --with sentence-transformers==6.2.0`.

## Notes

- Model calls go on our key (`.env`), each with a cost estimate and Iyas's go. The Sandbox is closed.
- Run the full suite one file per process in four foreground chunks; `gate_stops.py` takes over 10 minutes (run it in the background, to a log).
