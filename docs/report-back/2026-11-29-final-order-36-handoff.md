# Final order 36: handoff to the next session (interim, 2026-11-29)

Wrap at about 205k context (an order 36 stop). Branch `final-answer-beside-gap` (from `adc1447`). Work so far committed on the branch, not merged. USD 0 spent, no model call made.

## Read first

1. The order: `docs/work-orders/2026-11-29-final-order-36-answer-beside-gap.md`.
2. Stop 1 and its answer: `docs/report-back/2026-11-29-final-order-36-fit-check-stop.md`. Iyas chose (a): the gap line's label follows the chat's language; the rest of the staff page stays English.
3. Stop 2: `docs/report-back/2026-11-29-final-order-36-stop-2.md`, and Fable's ruling `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-36-stop-2-ruling-2026-11-29-fable.md`: (a) with conditions. **Not applied yet.**

## Done

- Part A built: `onyx/coordinator.py` (`answer_beside_gap` flag, `_abstains`, `_beside`), `live.py`, `runs.py` (`REPLAY_SET_KEYS`), `server.py` (`gaps_beside`, `gaps_lang`), `pages/common.js` (`TL`), `pages/staff.js`, `data/page_text.json` (label copied by `scripts/label_beside_gap_36.py`). `gate.py` not touched.
- B.1 to B.4: `tests/test_answer_beside_gap_36.py`, 10 tests: 9 failed first, now 10 pass.
- Suite before, one file per process: 107 files, 3212 passed, 0 failed, 5 skipped, 10 xfailed (`order36-suite/suite-before.log`).
- B.5 ran: 213 passed, 56 failed (all settings checks; every replay equal). That was stop 2.
- Fit check 5 matched Fable's 15 (`scripts/answer_beside_gap_order36.py --fit5`).

## To do, in order

1. Apply the stop 2 ruling, in `scripts/rerecord_order35.py` only (around lines 106 to 132):
   - `answer_beside_gap` joins `RULED_DIFFERENCES` and `LIVE_ONLY`.
   - `settings_differ`: for a log in a fixed list of 35b's three chat folders (1a, 1b, 1c), `answer_beside_gap` is expected **off**. A log there with it on fails. Every other key is checked as today.
   - For the two `-after-36` folders, a fixed list: all of `live_settings()`, the switch on. A log there with it off fails.
   - Test first: add the ruling's two tests to `tests/test_answer_beside_gap_36.py`, see them fail, then pass.
   - Then re-run B.5: `tests/test_replay_unchanged.py` and `tests/test_final_order_35.py`, with no test edited.
2. B.6: the full suite, one file per process: `bash docs/report-back/order36-suite/suite.sh <scratch>/suite-after.log`, then `uv run python -X utf8 docs/report-back/order36-suite/sum.py <that log>`. Compare it with 3212 plus the new tests. A single-process `pytest` stalls on low memory here, so don't use one.
3. B.7: `scripts/gate_stops.py` 59/59 with `onyx/gate.py unchanged: True`; `scripts/gate_lists.py --check` True; `git diff adc1447 -- onyx/gate.py` empty.
4. The ruling's extra print, by script, with no model call: for part 1a (`runs/freeze-2026-11-30-reask-*`, 33 chats), list the adviser replies with at least one non-`flag_gap` proposal and at least one `flag_gap` that ended in `abstain`. Give the count and the list, and judge none. Add it to `scripts/answer_beside_gap_order36.py` next to `--fit5`.
5. The re-ask script change, as an `--after-36` flag in `rerecord_order35.py`:
   - FOLDERS 1b and 1c go to `runs/freeze-2026-11-30-reask-30-after-36/` and `-reask-31-after-36/`;
   - GROUP["1a"] gets a group not in CAPS;
   - CAPS = {"1": 9.0}, so `--day-usd` is 9;
   - `--part` is limited to 1b and 1c.
   Then a free dry run: `--mock --root <scratch>`.
6. Print 8: `uv run --with playwright==1.57.0 python -X utf8 scripts/walk_beside_gap_36.py --logs <folder outside the repo>`. Not run yet.
7. Section C, on our key:
   - Print free memory first. Under 5,000 MB, tell Iyas what to close and wait. It was 1,713 MB at the wrap.
   - Give the estimate (fit check: 1b USD 2.29 plus 1c USD 4.79, USD 7.08 against the USD 9 cap), and get Iyas's go.
   - One test call first, 30 s, 2 retries. A progress line after every chat; stop if nothing prints for 5 minutes.
8. Prints 1 to 8 in `scripts/answer_beside_gap_order36.py`, in the order's order.
9. The CHANGELOG line, and one row in 35a's table (`docs/report-back/2026-11-29-final-order-35a-re-record-script.md`, about line 71, "Differences from the live app that stay"): `answer_beside_gap | no such switch | on | live session only`.
10. The report-back `docs/report-back/2026-11-29-final-order-36-answer-beside-gap.md`:
    - everything the order and the ruling say it must state plainly;
    - the Arabic label on Iyas's eye-check list;
    - one side effect: with the switch on, the adviser's own history view (`coordinator.history_lines`) no longer shows an INSUFFICIENT_EVIDENCE line for these steps.
    Then commit by file names and open a PR into `final`. The merge and the tag wait for Fable.

## Traps

- `python` is not on PATH: use `uv run python -X utf8`.
- `.playwright-mcp/`, `runs/check-regulator/gaps/` and the older untracked report-backs are not this order's: leave them.
