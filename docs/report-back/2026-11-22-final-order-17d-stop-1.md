# Final order 17d, stop 1 (interim, Opus, 2026-11-22)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-17d-fresh-check-set-2026-11-22.md`. Branch `final-fresh-check`, cut from `final` at `3119350` (holds `1d40c2b`). No model call made, no money spent.

## The one question

The order says the set is "Ten chats, K01 to K10, 12 customer lines". The set file has 11: K04 has two `say` lines, every other chat one. Both copies have sha256 `d4a6d5f6bd84d1a56593b481cb308be9ed7caf6ad810b82114261e3dd23317ae`, equal.

Is 11 right (the order's 12 is a slip), so the paid run goes ahead on the file as it is? Or is a line missing from the file, so a new set file comes first?

The file is never edited by the builder, so either way nothing in it changes here.

## What was done and run

1. Fit check, four lines:
   - `git log --oneline -3`: `3119350`, `1d40c2b` (PR #28 merge), `137fbfa`. Met.
   - The set loads; K01 to K06 use D1, K07 to K10 use S1; D1 holds `DATA-10GB-MONTHLY`; S1's account is empty, so it does not hold `ROAM-UK-7D`. Met.
   - The runner took its set from two constants (`SET_PATH`, `FROZEN_SHA256`) and ran the checks each chat's `must` names. Smallest change: `--set` picks a set by name from a table, each with its own frozen sha256; the J set stays the default.
   - A mock session for D1 en, D1 ar, S1 en, S1 ar: prompt v6.4, retriever ctx2-bge-m3, `facts_by_code`, `message_by_code`, `notice_by_code`, `data_by_code`, `sent_by_code`, `notice_reask`, `reply_price_by_code`, `message_reask`, `reask_same_act` all True. Met.
2. The set copied to `onyx/data/scenarios/typed/fresh-check-set-2026-11-22-fable.json`; both sha256 equal (above).
3. Built in `scripts/typed_chats_order17.py`: `--set`, `--per-call-from` (estimate from 17b's cost per call), check P9 (gate's `money_figures` and `_as_amount`), the three `want` counts, both messages printed under each `message_reasked` event. `check-order17d` added to `SKIP_ROOTS` and the three `FLAG_SKIP` lists. Nothing in `onyx/` changed.
4. Mock tests `tests/test_fresh_check_17d.py`: 9 failed before the code, 9 passed after.
5. Full suite before the paid run: `2503 passed, 5 skipped, 10 xfailed in 650.47s`. 0 failed.
6. Estimate (no call): USD 0.95, worst USD 2.22 (11 lines x USD 0.0782 mean per call of 17b's 5 calls, plus 10 percent; worst: two calls a line at 17b's dearest call, USD 0.0918). Under the USD 2.50 cap.

## Not run

The paid run, the prints, the replay, `gate_stops.py`, the PR.
