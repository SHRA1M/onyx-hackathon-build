# Working brief: onyx-hackathon-build

Updated 2026-11-25 (Opus, wrap). Handover for the next session.

## Objective

Finish final order 25a (`D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25a-server-pages-sign-in-2026-11-25.md`): part E only. Parts A to D are built on `final-pages-server` (commit `90187bc`, pushed, no PR); 24 tests pass; suite 2864 passed, 0 failed. Interim report-back: `docs/report-back/2026-11-25-final-order-25a-pages-server-interim.md`.

## Next moves

1. Opus, branch `final-pages-server`, `git pull`. Read the interim report-back, then the order's part E.
2. E.1: start `onyx serve` on the mock with `uv run --with sentence-transformers==6.2.0 python -m onyx serve --out <scratchpad folder> --port 8765`, with `ONYX_STAFF_PASSCODE` set to a walk passcode made by `uv run python` (plain `python` is the Windows stub, exit 49). Logs outside `runs/local/`. Playwright walk, screenshots of each page in each language into the report folder.
3. E.2: the warm-up time and the first search of the first chat (the server log has `warm_up` and `first_search`).
4. E.3: Sandbox chats through the pages' own routes into `runs/check-order25a/` (already in every skip list); key from `C:\Users\SUPER\.config\onyx\sandbox-key.txt` if under 12 hours old (made 16:19 UTC 2026-11-25, so likely expired: a fresh one in Iyas's Chrome). One chat first. `progress.txt` flushed after each chat. Sandbox closes 2026-11-28 23:59 CET.
5. `scripts/gate_stops.py` reprint (about 10 minutes, to a log), the final report-back opening with the eight E.4 lines, the PR into `final`. Do not merge.

## Open questions (hq)

1. Order 25a fit check 4: `runs/local/` (default log folder of `onyx serve` and `onyx chat`) is read by five walkers; a local run breaks the suite. Leave, add `local` to the lists, or move the default?
2. Order 24 report items still open with Fable (adviser and CPR 4.10/4.11, "Nothing has been added or charged yet" after a sale, no monthly plan price).
3. Order 23: Z6 `complaint_gate` read a question about complaint times as a complaint.
4. GitHub Actions not starting since 2026-11-25 (billing): Iyas checks "Billing & plans".
