# Final order 15, the re-record: interim report-back (2026-11-21)

**Interim.** Order 15 with amendment 1 is built and committed (`9290e20`, branch `final-rerecord`). **No model call made. USD 0 spent.** The paid run starts in a fresh session after hq's go (Iyas, 2026-11-21: a gate check is running in hq; the go or a fix comes first).

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-15-re-record-2026-11-21.md`, amendment `final-order-15-amendment-1-2026-11-21-fable.md`.

## Fit check (before any change)

1. Branch `final-rerecord` cut from `origin/final` (`fb3f473`). `git log --oneline -4`: `fb3f473` merge PR #17 (14d), `82bc89c` 14d, `3bd398e` merge PR #16 (14c), `dde606f` wrap. 14b's merge (`35be5df`) is below these, and it is in the branch. The 2026-11-21 wrap commit `c1db133` (notes only) had stayed on `final-may`. It was cherry-picked onto this branch (`ad5b1ef`).
2. `runs/final-2026-11/` and `runs/final-2026-11-u-ungoverned/` do not exist. `sha256sum` of `onyx/data/keys/S1..S5.json` equals `HASHES.txt` for all five.
3. Mock model, no spend, temp folder outside `runs/`, through `runs.record("live", ...)` with the order's flags. S1 governed, S1 ungoverned and U1 ungoverned each finished. Each chain is whole and each replay equal (6, 6, 2 decisions). `run_start`: prompt v6.2, tool_fields, adviser_reads_all, dates_by_code, authority_hold all on.
4. `python -m onyx eval --runs <temp> --out <temp>` exits 0 on those `tool_fields` logs and prints its tables. It reads S runs only, so U1 is not in the table.
5. An ungoverned log records nothing of what the gate would have said: `gate.allow_all` writes verdict `allow`, no clause ids, reason "ungoverned run: no gate". The U baseline is therefore counted from what each run carried out, by the cold key's rule.

## Built

- `scripts/rerecord_order15.py`: parts 1, 3 and 4 (amendment 1: part 2 removed, part 3 run 1 only). It refuses to start when the folders hold a run the part did not skip on purpose, or an earlier part is not whole. It prints the estimate, then makes one test call (order 14's `test_call`, 30 s, 2 retries). Each run is one `runs.record` call, with one flushed line per run in `runs/final-2026-11/check.log`. Batch: 60 s a call. The stop rule after part 1 uses order 5's `against_key`, amended and strict counts side by side. Spend is counted over the two new folders only. Cap USD 13; the script stops before the next run at USD 12.50 (moved from 11.50 on Iyas's word, so the last U runs record).
- `scripts/rerecord_order15_prints.py`: print items 2 to 9 (no model call), tried on the mock logs.
- `tests/test_final_order_15.py`: 10 tests. They failed first (script absent: collection error), then passed. Test 10 pins every recorded log (whole chain, replay equal) once the runs exist.

## Changed for amendment 1

The numbers only: `PARTS = (1, 3, 4)`, part 3 `runs=1`, cap 13. The prints' "k of 3" and min-to-max lines became one figure per cell.

## Run

- Full suite once before spending: **2223 passed, 5 skipped, 10 xfailed** (612.93 s).
- Estimate (`--estimate`): part 1 USD 4.24, part 3 USD 4.24, part 4 USD 2.69, **total USD 11.18**. Each run is priced from measured runs plus 10 percent: order 9, en 0.3469 and ar 0.4248; order 14, en 0.1559 and ar 0.1932.

## Not run

All 34 paid runs, `onyx eval` on the new folder, the prints, `tests/test_replay_unchanged.py`, `scripts/gate_stops.py`, `scripts/gate_lists.py --check`, the CHANGELOG line, the PR.

## For hq

1. The old `eval/results.md` Governed table is the C3 run (`runs/S1..S5`, prompt v3), not C5. The order asks for "the same row from the old `eval/results.md`", so the prints take that table. Say if the old rows should come from the C5 section instead.

Limits held: nothing under `onyx/` changed, nothing in `runs/` or the keys touched, USD 0, nothing pushed outward except this branch. Owner of any failure: Iyas.
