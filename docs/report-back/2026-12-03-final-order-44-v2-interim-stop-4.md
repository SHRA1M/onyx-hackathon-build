# Report-back, interim: final order 44 v2, stop 4 (Opus, 2026-12-03)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-44-v2-four-tabs-account-cards-2026-12-02.md`. Stops 1 to 3 answered by Fable's rulings in the same folder: `final-order-44-v2-stop-1-ruling-2026-12-02-fable.md`, `final-order-44-v2-stop-2-ruling-2026-12-03-fable.md`, `final-order-44-v2-stop-3-ruling-2026-12-03-fable.md`. Worktree `D:\Projects\engineering\onyx-pages`, branch `final-four-tabs`. **Interim: the order is built and every check but one passes. The one that fails is on `final` itself, brought in by order 54. No PR yet.**

## In plain words

1. As the stop 3 ruling said, `origin/final` had moved to `98ddbc7` (order 54, PR #72). It is merged into this branch; one clash, in `CHANGELOG.md`, with both sides kept.
2. Order 54 changed a file under `tests/`, so the full suite ran again: **116 of 117 files pass**.
3. The one failure is `tests/test_pipeline_security.py::test_no_provider_key_in_the_source_tree`. It fails on `final` (`98ddbc7`) itself, without this order: shown below on a clean copy of `final`.
4. Done means 6 asks for "0 failed". This order may not edit order 54's files or that test, so the builder stopped.

## The stop (for hq)

The test reads every tracked file and fails on any text shaped like a provider key. Order 54 committed a made-up key for its key-script check. All 9 hits are that one made-up string (first 14 characters shown, nothing more):

```
docs/report-back/2026-12-02-final-order-54-passcodes-survive-stop-1.md sk-ant-MADEUP- 1
docs/report-back/2026-12-02-final-order-54-passcodes-survive.md sk-ant-MADEUP- 1
docs/report-back/order54/check1-key-script.ps1 sk-ant-MADEUP- 3
docs/report-back/order54/check1-key-script.txt sk-ant-MADEUP- 4
```

None of them is a real key. Order 54's own suite (`order54/suite-half2.log`) shows `tests/test_pipeline_security.py | 5 passed`: it ran before these files were committed, and the test reads committed files only.

On a clean copy of `origin/final` (`98ddbc7`, a temporary worktree, removed after):
```
FAILED tests/test_pipeline_security.py::test_no_provider_key_in_the_source_tree
1 failed, 4 passed in 21.26s
```

**Question:** how should this be fixed, and by which order?
- (a) A small fix order on `final` (or on this branch, if hq rules so): the made-up key in order 54's four files is written so the pattern does not match it (for example `sk-ant-` split, or a shorter tail), words otherwise unchanged; or
- (b) the test learns to skip that one made-up string; or
- (c) accept this one failure for order 44 v2's PR, named in its report-back, and fix it in its own order.

## What else was run after the merge, with output

- Merge: `095576e Merge origin/final (98ddbc7, order 54) into final-four-tabs`. `CHANGELOG.md`: `final`'s 337 lines plus this branch's two 2026-12-03 entries (339).
- Full suite, one pytest process per file, one half at a time (`order44v2/chunk44.sh`, log `order44v2/suite-final.log`): half 1, 58 of 58 pass (`test_chat_cap_flag_37.py | 6 passed`, order 54's changed test); half 2, 58 of 59 pass, the one above. Among them `test_four_tabs_44.py | 6 passed`, `test_closed_cases_number_48.py | 4 passed`, `test_judges_42.py | 36 passed`.
- Freeze logs (order 37's `replay_check.py`, `order44v2/replay-final.log`): `ALL: 131 logs, 131 whole and equal, 0 not`.
- sha256 of every tracked file under `onyx/` and `docs/judges/` against `origin/final`: 122 of 133 equal; the 11 changed are `onyx/server.py`, `adviser.html`, `chat.js`, `common.js`, `customer.html`, `staff.html`, `page.css`, `onyx/data/page_text.json` and `docs/judges/` `data.js`, `index.html`, `judges.css`. `live.py`, `gate.py`, `demo.json`, `mandates.json`, `rules.json`: equal.
- `walk_look_mic.py` against the stop 3 ruling's accepted list (`order44v2/walks/walk_look_mic.log`, run before the merge; the merge brought no page change): `15 of 26 checks passed`; the 11 misses are A.7d at customer en and ar steps 1 to 4 and staff steps 1 to 3, exactly the list; no check outside A.7d fails.

## Not run

The PR and the final report-back (`2026-12-02-final-order-44-v2-four-tabs.md`): they wait for this answer.

## Who answered

Stops 1, 2 and 3: Fable's rulings named above. Stop 4: not answered yet.
