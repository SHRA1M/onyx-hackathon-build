# Report-back, interim: final order 44 v2, stop 3 (Opus, 2026-12-03)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-44-v2-four-tabs-account-cards-2026-12-02.md`. Stop 1 answered by `final-order-44-v2-stop-1-ruling-2026-12-02-fable.md`; stop 2 answered by `final-order-44-v2-stop-2-ruling-2026-12-03-fable.md` (same folder). Worktree `D:\Projects\engineering\onyx-pages`, branch `final-four-tabs`; `origin/final` still `ef42e7c` (not moved, so no merge). **Interim: stop 2's fix is built and passes; stopped at one point of the ruling that cannot be met as written.** No PR yet.

## In plain words

1. The staff page at 1366 x 768 works again with the bar: "Close the case" can be clicked, the closed cases show, the case column scrolls when it does not fit. Layout only.
2. The two edits to `walk_look_mic.py` are made as ruled. A.9 now passes. A.7d still fails, so the script still exits 1: the ruling's "both scripts exit 0 after" cannot be met with these two edits alone.

## The stop (for hq)

`walk_look_mic.py` exited 1 on `final` before this order: orders 38b and 40 left 9 A.7d misses there (38b's report-back: "18 of 26", 8 misses; 40 and 40c: "17 of 26"). A.7d compares the visible words with the pages of commit `dcbbf1e` (before order 25b-2), so every later change of words or order shows as a miss.

After the ruling's two edits: **15 of 26 checks pass; all 11 misses are A.7d** (`order44v2/walks/walk_look_mic.log`).

| A.7d step | On `final` before this order | Now | What differs now |
|---|---|---|---|
| customer en/ar, step 1 (before the start) | passed | **fails (new)** | the six account cards' words (this order's step 3) |
| customer en/ar, steps 2 and 3 | failed (word order, 38b) | fails | as before, plus "Change customer" |
| customer en/ar, step 4 | failed (38b: the person's name before the label) | fails | as before, plus "Change customer" |
| staff steps 1 to 3 | failed (order 40: the "Adviser desk" link; 38b: order) | fails | as before |

The bar's five words are left out as ruled; no miss now names them.

**Question:** which of these does hq want?
- (a) Accept `walk_look_mic.py` at exit 1, with its misses being only the ones on `final` before this order plus the two step-1 steps that show the cards; or
- (b) also tell A.7d about the cards' words and "Change customer" (it would still exit 1 on the 9 older misses); or
- (c) something else (for example, a new `BEFORE` commit for A.7d, which is a wider change than this order).

## Stop 2's fix: what was built

`onyx/pages/page.css`, inside `@media (min-width: 80rem)`, the staff case column (`#case-view`):
- `grid-template-rows`: the details row `minmax(0, 1fr)` became `minmax(12rem, 1fr)`; the closed-cases row `auto` became `minmax(min-content, auto)` (its own height, still capped by its 25vh); `overflow: hidden` became `overflow-y: auto`, so the column scrolls when the rows do not fit.
- When an adviser's answer is shown (`:has(> #adviser-answer:not(:empty))`), its row keeps `minmax(8rem, 1fr)`. Without that floor, a scrolling column would give the answer 0 px, where before the bar it had about 106 px.
- No word, colour or behaviour changed; screens under 80rem and phones untouched.

Why (measured, `order44v2/measure_stop2.py`, log `measure_stop2.log`): with the bar and the old rows, at 1366 x 768 the case details row was 87 px once the close form showed, the closed-cases row 0 px, and the column `overflow: hidden`. The 51 px button could not fit in its box. A first try with only the details floor made the closed-cases row 0 px when the column scrolled (its box has `min-height: 0`), so its button was covered; the `min-content` row fixed that.

## Checks run, with output

- `scripts/shots_closed_cases_48.py` at 1366 x 768 with the bar: **exit 0**, `console errors and page errors: 0 []`, `done: 3 shots`.
- Order 46's close walk `scripts/shots_close_case_46.py`: **exit 0**, `done: 4 shots`; console: only `401 /staff/api/me` and `404` (favicon), the two the ruling excused.
- Thread on `/staff`, case open, 1366 x 768: **240 px** (212 with the bar before this fix, 256 before the bar; floor 120). Sideways overflow **0 px**. The close button is the element on top at its own centre (`over_button: BUTTON`).
- All 11 walks of fit check 5 plus the new walk (`order44v2/walks44-stop2.log`): **11 of 12 exit 0**; `walk_look_mic` exit 1 (the stop). `walk_four_tabs_44`: `done: the walk passed through the four tabs; the chat stayed; 18 shots`.
- Shots rewritten by the walks of other orders put back from git; this order's `order44v2-shots/staff-case-open-1366x768.png` kept (it shows the new layout).
- Full suite, one pytest process per file, one half at a time (`order44v2/chunk44.sh`, log `order44v2/suite-stop2.log`): **117 of 117 files pass**, no failure, no error. Among them `test_four_tabs_44.py` 6 passed, `test_closed_cases_number_48.py` 4 passed, `test_judges_42.py` 36 passed (the fix order 54's stop 1 left to this order: hq's line 112 moved to 110). Claude Code reported the second half stopped for low memory after file 103; it had in fact run on to the end (`CHUNK DONE 59-117`). Files 104 to 117 were then run again with Iyas's go: all pass both times.

## Not run

The PR and the final report-back: they wait for this answer, since it may change `walk_look_mic.py` again.

## Who answered

Stop 1 and stop 2: Fable's rulings named above. Stop 3: not answered yet.
