# Working brief: onyx-hackathon-build

Updated 2026-11-27 (Opus, wrap, written on branch `final-look-mic`). Handover for the next session.

## Objective

Two orders, one per session, each on Iyas's go:

1. Finish final order 25b-2 (the look and the mic) in the worktree `D:\Projects\engineering\onyx-look-mic`, branch `final-look-mic`. Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-2-look-and-mic-2026-11-27.md`.
2. Final order 32 (the try), the evening of 2026-11-28, from the main folder `D:\Projects\engineering\onyx-hackathon-build` on `final`, which order 25b-2 does not touch.

## Where 25b-2 stands

- Built and committed in this wrap on `final-look-mic`: `page.css`, `customer.html`, `staff.html`, `chat.js`, `staff.js` (class names only), `server.py` (7 font entries), `page_text.json` (6 keys by code), tests, walk script, 19 screenshots, CHANGELOG line.
- Passed: `tests/test_look_mic_25b2.py` plus the page tests, 53 of 53; browser walk 26 of 26.
- Interim report-back: `docs/report-back/2026-11-27-final-order-25b-2-look-mic-interim.md`.

## Next moves (25b-2)

1. Full suite before, alone: in `D:\Projects\engineering\onyx-before-25b2` (detached at `dcbbf1e`, data copied), output to `D:\Projects\engineering\onyx-look-mic\runs\check-look-mic\suite-before-full.log`. About 16 minutes. Nothing else running.
2. Full suite after, alone, in `onyx-look-mic`. Then `scripts/gate_stops.py` (about 10 minutes, to a log).
3. B.8 with Iyas: `uv run python -m onyx serve --port 8778 --out <scratchpad>` from the worktree; his Chrome; four sentences; `runs/check-look-mic/mic-spoken.txt`, one flushed line each.
4. Final report-back `docs/report-back/2026-11-27-final-order-25b-2-look-mic.md`, push, PR against `final`, not merged. Then `git worktree remove ../onyx-before-25b2`.

## Notes

- One suite at a time: two side by side were stopped for low memory on 2026-11-27.
- Order 32: the tester is Iyas's father (see Claude's memory note).
