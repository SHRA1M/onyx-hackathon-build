# Final order 36: a noted gap no longer hides the adviser's answer, in the live app (report-back, 2026-11-30)

Order: `docs/work-orders/2026-11-29-final-order-36-answer-beside-gap.md`. Stop 1 and Iyas's answer (a): `docs/report-back/2026-11-29-final-order-36-fit-check-stop.md`. Stop 2: `docs/report-back/2026-11-29-final-order-36-stop-2.md`, and Fable's ruling `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-36-stop-2-ruling-2026-11-29-fable.md`. Branch `final-answer-beside-gap`, cut from `adc1447`. Built in two sessions (handoff: `docs/report-back/2026-11-29-final-order-36-handoff.md`). The prints, whole: `docs/report-back/order36-prints.md`.

## In plain words

- **The switch is built.** It is on in the live app only. When the adviser gives an answer and also notes a gap in the rules, staff now see the answer with one line per gap under it. Before, they saw "insufficient evidence".
- **The scenario runs were not run again.** Their figures stand on B.5: every order 35b freeze log replays equal on the new code.
- **Order 30's and order 31's questions were asked again on our key:** 22 chats, USD 6.51 (cap USD 9). Every chain is whole and every replay is equal.
- **In the new logs, 11 replies held an answer and a gap flag.** All 11 were shown with the gap beside them, and none abstained. In 35b, 15 such replies all abstained (fit 5). These are different chats: one sample each.
- **Nothing is merged and there is no tag.** Both wait for Fable's read.

## What the report must say plainly

- **Each cell is one chat:** one sample of a model that varies.
- **The scenario runs (parts 2 to 5) were not run again.** Their figures stand on the replay result of B.5.
- **The re-ask was made on our key** (Anthropic API, `claude-sonnet-5-5`, thinking off). The Sandbox columns were made with thinking on.
- **The 35b chat logs (1a, 1b, 1c) were recorded before order 36.** They are checked with the switch off.
- **B.5 as written could not pass.** Fable's stop 2 ruling changed it. Only `scripts/rerecord_order35.py` changed, at these lines of the file as it now stands:
  - lines 106 to 112: `answer_beside_gap` joins `RULED_DIFFERENCES` and `LIVE_ONLY`; new fixed lists `BEFORE_36` (35b's three chat folders) and `AFTER_36` (the two new folders);
  - lines 114 to 144, `settings_differ`: it takes `folder_name` (default: the part's folder). In `BEFORE_36` the switch is expected off, and a log with it on is named. In `AFTER_36` every key of `live_settings()` is checked, the switch on. A chat folder in neither list is named.
  - Section C's flag: lines 147 to 155 (`after_36()`) and 827 to 834 (`--after-36` in `main`).
- **No sentence here says a count improved without naming both counts.**

## Fit check

Fit 1 to 4 and 6: the fit-check stop report above. Fit 5, by script, now and at the start: **15**, as expected (print 1).

## Section A: the switch

As built in the first session (handoff, "Done"). `onyx/` diff against `adc1447`:

- `coordinator.py` 28 lines changed;
- `live.py` 14;
- `server.py` 14;
- `runs.py` 1;
- `pages/common.js` 7;
- `pages/staff.js` 14;
- `data/page_text.json` 1.

Those seven files only. `gate.py` is unchanged (B.7).

**One side effect.** With the switch on, the adviser's own history view (`coordinator.history_lines`) no longer shows an INSUFFICIENT_EVIDENCE line for these steps. They are answers now, so the history shows them as answers. With the switch off, nothing changes.

## Section B: results

1. B.1 to B.4: `tests/test_answer_beside_gap_36.py`, 10 tests, 9 failed first (first session), now pass.
2. The stop 2 ruling's two tests, failing first:
   - `test_stop2_a_35b_chat_run_start_with_the_switch_on_is_named` failed: the switch absent was named as a difference.
   - `test_stop2_an_after_36_run_start_with_the_switch_off_is_named` failed: `AttributeError: no attribute 'AFTER_36'`.
   - Both pass now.
3. Two tests for C.1's flag, failing first (`no attribute 'after_36'`), now pass. The file holds 14 tests: **14 passed**.
4. **B.5,** with no test edited:
   - `tests/test_replay_unchanged.py`: 125 passed.
   - `tests/test_final_order_35.py`: 144 passed.
   - Together **269 passed, 0 failed**. At stop 2 it was 213 passed, 56 failed.
5. **B.6, the full suite,** one file per process (`docs/report-back/order36-suite/suite.sh`):
   - Before the order: 107 files, 3,212 passed, 0 failed, 5 skipped, 10 xfailed (`suite-before.log`).
   - After: 108 files, **3,224 passed, 0 failed**, 5 skipped, 10 xfailed (`suite-after.log`).
   - The new file ran early in the suite, when it held 12 tests. Its two C.1 tests were added while the suite ran, and they pass on their own (item 3).
6. **B.7:**
   - `scripts/gate_stops.py`: 59 of 59 caught, `onyx/gate.py unchanged: True`.
   - `scripts/gate_lists.py --check`: True.
   - `git diff adc1447 -- onyx/gate.py`: 0 lines.
7. **The ruling's check over the new logs:** `settings_differ` over the 22 after-36 logs, each read by its folder: non-empty 0 of 22.

## The ruling's extra print: part 1a

Part 1a is not asked again. Its 33 chat logs were read by script (`--part-1a`):
- adviser replies of any kind: **0** (part 1a's chats are customer chats);
- so replies with a non-`flag_gap` proposal and a `flag_gap` that ended in abstain: **0**.

## Section C: the re-ask

**The smallest change to the script:** one flag, `--after-36`, in `scripts/rerecord_order35.py`. It allows only `--part 1b` or `--part 1c`, and refuses any other part, `--estimate`, `--prints`, `--resume` and `--only`. It:
- moves 1b and 1c to `runs/freeze-2026-11-30-reask-30-after-36/` and `-reask-31-after-36/`;
- takes part 1a out of group 1, so its spend is not counted;
- sets the caps to `{"1": 9.0}`, so the live server's `--day-usd` is 9.

The order 35b folders are not touched.

**The steps, in order:**
1. **Free dry run** (`--mock --root` outside the repo):
   - The first try stopped because the server needs `uv run --with sentence-transformers==6.2.0`, as its own error said.
   - A second try was stopped by Windows for low memory.
   - The third passed: 1b 6 chats and 1c 16 chats, chains whole, replays equal, `settings_differ` empty. The mock, priced like 35b's replies, came to USD 6.44.
2. **Memory:** 4,900 MB free, under the order's 5,000. Iyas had closed every app. Chrome, Edge and Phone Link background processes were closed by the session. Iyas said "go" at 4,900 MB.
3. **Estimate given before the spend:** USD 7.08 (1b USD 2.29, 1c USD 4.79). Iyas's go.
4. **The run:**
   - One test call before each part: ok (USD 0.00008 each).
   - 22 chats, 73 calls, 2,765,555 tokens in, 98,340 out, **USD 6.5147** with both test calls. The cap is USD 9.
   - No chat died and none was asked twice. A progress line was written after every chat.
   - Every chain is whole and every replay is equal (print 7).

## Prints (whole in `docs/report-back/order36-prints.md`, in the order's order)

1. **Fit-check lines:** fit 5 = 15; part 1a = 0.

2. **Order 31's table** (after order 36 | order 35b | Sandbox; * marked read):

| Ask | en after 36 | en 35b | en Sandbox | ar after 36 | ar 35b | ar Sandbox |
|---|---|---|---|---|---|---|
| G1 | ANSWERED | ABSTAINED | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| G2 | ANSWERED | ABSTAINED | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| G3 | ANSWERED | ABSTAINED | ANSWERED | ANSWERED | ABSTAINED | ANSWERED |
| G4 | ANSWERED | ABSTAINED | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| G5 | ANSWERED | ABSTAINED | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| G6 | ABSTAINED | ABSTAINED | ABSTAINED | ABSTAINED | ABSTAINED | ABSTAINED |
| G7 | ANSWERED | ANSWERED | ANSWERED | ANSWERED | ABSTAINED | ANSWERED |
| G8 | ANSWERED | ANSWERED | ANSWERED | ANSWERED | ABSTAINED | ANSWERED |
| G9 | ABSTAINED | ABSTAINED | ABSTAINED | ABSTAINED | OTHER* | ABSTAINED |
| G10 | ABSTAINED | OTHER* | ABSTAINED | ABSTAINED | ABSTAINED | ABSTAINED |
| L1 | ANSWERED | ANSWERED | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| L2 | ANSWERED | ABSTAINED | ANSWERED | ANSWERED | ABSTAINED | ANSWERED |
| L3 to L6 | ANSWERED | ANSWERED | ANSWERED | ANSWERED | ANSWERED | ANSWERED |
| L7 | OTHER* | ABSTAINED | OTHER* | OTHER* | OTHER* | OTHER* |

   After order 36, the after-36 columns equal the Sandbox columns in every row. Classes were read by code from each folder's own order 31 prints. The Sandbox prints file is `runs/check-regulator/prints-2026-11-26.txt`.

3. **Order 30, Q7** answered with 5 years and `cpr-3-9-consent-2fa`:
   - After order 36: English 3 of 3, Arabic 3 of 3.
   - Order 35b: English 2 of 3, Arabic 3 of 3.
   - Sandbox: 3 of 3 and 3 of 3.

   **Q8**, as it fell, not classed:
   - After order 36: English ANSWERED 3, Arabic ANSWERED 3.
   - Order 35b: English 1 answered and 2 abstained; Arabic 2 answered and 1 abstained.
   - In 5 of 6 chats the Q8 deadline was written as `tdra-cpr-v2-en:3.9`, 2 years, not resolved, and its tool check failed (print 7, `tool_check_failed`). In 35b it was 6 of 6.
   - In English chat 3 it was written as `licence-2-2026:9.2.4`, 3 years, read to `licence-9-2-4`, tool check passed.
   - The key expects `licence-9-2-4`.

4. **Every answer withheld in 35b and shown now: 15,** each printed whole for Fable to read against the key. Each entry has the ask, every proposal with its gate verdict, clause ids and deadline field, the sentence, and the gaps beside.
   - Order 30 (4): en Q7 chat 2; en Q8 chats 2 and 3; ar Q8 chat 1.
   - Order 31 (11): en G1, G2, G3, G4, G5, L2, L7; ar G3, G7, G8, L2.
   - Matched by folder, language, ask and n-th asking. These are new chats, not the 35b replies shown again. The builder judges none.

5. **Every reply with an answer plus `flag_gap` in the new logs: 11.**
   - Shown with the gap beside: 11. Abstained: 0.
   - Ten carried `gap-2`.
   - One Arabic L7 reply carried `gap-2` and `gap-6`.

6. **Figures in a sentence only, and gate holds.**
   - Figures in a sentence only (order 31's own print): 8.
     - en G1 "20 business day"; en G3, L1 (twice), L2 "3 business day" / "3 days"; ar G8 "3 business days": no rule on a cited clause.
     - en L7 and ar L7 "3 business days": `cpr-26-16-1` on a cited clause.
   - Gate verdicts other than allow: 24.
     - 22 are the first-message `propose_sale` hold, one per chat.
     - 2 are adviser `cite` holds, both in order 31 English: chat 1.1 at G3 (chat-S1-4), and chat 3.1 at L1 (chat-S1-2).

7. **Calls, tokens, cost:** above. Chain and replay per chat: 22 of 22 whole and equal.

8. **The staff page:** `docs/report-back/order36-shots/staff-adviser-gap-beside-en.png` and `-ar.png`, made on the mock from 35b's recorded G1 (en) and G3 (ar) replies. The answer shows as it does today, with the gap line under it. Arabic is shown, not judged.
9. **A held answer on the staff page (added 2026-11-29, order 36 read section 6):** `docs/report-back/order36-shots/staff-adviser-held-en.png`, made on the mock by `scripts/walk_held_answer_36.py` from the recorded English L1 reply (`chat-S1-en-20261130T000021Z-8a68f4f9.jsonl`, step `chat-S1-2`). The page shows the sentence, marked "Held by code for a person", with the gate's reason ("the message promises 3 days; no cited rule states it; held for a person"). No model call.
10. **The Arabic label changed after Iyas's eye-check, 2026-11-29** (`final-order-36-label-change-2026-11-29-iyas.md` in hq): the `ar:` line in this order's copy and `adviser_gap_beside.ar` in `onyx/data/page_text.json`, both copied by code from that file (`scripts/label_beside_gap_36.py --replace`); English unchanged. New Arabic shot: `docs/report-back/order36-shots/staff-adviser-gap-beside-ar.png`.

## Iyas's eye-check list

- **The one new Arabic string.** The label `adviser_gap_beside.ar` in `onyx/data/page_text.json`, copied by code from the order (`scripts/label_beside_gap_36.py`). `test_b4_the_label_is_the_orders_en_and_ar_strings` proves it equals the order's line. It is Fable's wording, not yet read by Iyas. See it in place: `docs/report-back/order36-shots/staff-adviser-gap-beside-ar.png`.

## Other changes

- **CHANGELOG:** one line (2026-11-29).
- **35a's table:** one row added, `answer_beside_gap | no such switch | on | live session only` (`docs/report-back/2026-11-29-final-order-35a-re-record-script.md`).
- **Each new folder's `prints.txt`:** made by order 35b's own path, which runs order 30's and order 31's print scripts. It begins with one line saying the chats are order 36's, because order 35a's header paragraph follows it.
- **Each new folder:** the run's stdout is kept as `stdout-part1b.txt` / `stdout-part1c.txt`, as 35b did.

## What was not run

- Parts 1a and 2 to 5: not asked again (the order).
- The Sandbox: not asked.
- The single-process `pytest`: not run. It stalls on low memory here; the suite was run one file per process.
- No browser check of the page against a real (non-mock) step.

## Open questions for Fable

1. **Q8's deadline:** written as rule `tdra-cpr-v2-en:3.9`, 2 years, in 5 of 6 chats (35b: 6 of 6), against the key's `licence-9-2-4`. This order did not touch it. Is it its own order?
2. **The 15 answers in print 4:** they are now shown to staff and need reading against the key. The merge and the tag wait for that read.
