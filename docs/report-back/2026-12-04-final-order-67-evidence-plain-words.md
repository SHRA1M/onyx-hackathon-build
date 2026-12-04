# Final order 67: Evidence page in plain words, done (Opus, 2026-12-04)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-67-evidence-page-plain-words-2026-12-04.md` (filed copy `docs/work-orders/2026-12-04-final-order-67-evidence-page-plain-words.md`).
Rulings: stops of interim 1, `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-67-stops-ruling-2026-12-04-fable.md`; **answer to Q1 of interim 2, `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-67-q1-planned-ruling-2026-12-04-fable.md`** (answer (a)).
Branch `final-evidence-plain`, PR into `final` (number in the session's hand-over).

## In plain words

1. Every table on the Evidence page now says what it is: a plain line above it, plain column names, a key for its code words. Built in interim 2 (`docs/report-back/2026-12-04-final-order-67-evidence-plain-words-interim-2.md`), which holds the full checks, the test edits and the one departure (the `_undo_67` helper for the 42b baseline test).
2. Q1 is closed as Fable ruled: order 64's "planned" check now reads only the Readiness table, which is what Iyas's note 16 is about. ITU's F.AIAP line (W11) keeps "planned for 2027".
3. No page word changed in this session, so no rebuild.

## The one change (Q1)

`tests/test_judges_42.py`, `test_64_every_word_is_on_the_page_and_the_old_names_and_planned_are_gone`, now:

```
    # note 16 is about Mizan's Readiness rows; ITU's F.AIAP line (order 67, W11) may say "planned for 2027".
    ri = std["blocks"].index({"t": "h", "text": "All 13 Readiness 2.0 dimensions"})
    readiness_text = json.dumps(std["blocks"][ri:ri + 3], ensure_ascii=False)  # heading, lead line, the table
    assert "planned" not in readiness_text and "Planned" not in readiness_text  # note 16: no row is shown as planned
```

Blocks `ri` to `ri + 2` are the heading, its lead line and the table (columns, 13 rows, the "Who ITU's report names" notes). Nothing else in the test changed.

## Checks the ruling asks

- "planned" in the whole Standards section: **1** time ("Planned": 0), in W11: "...about platforms for AI agents (under study, planned for 2027)...". In the Readiness table: 0.
- `tests/test_judges_42.py` and `tests/test_four_tabs_44.py`: **52 passed, 0 failed** (34.8 s).
- `CHANGELOG.md`: the order 67 entry gains one sentence for Q1.
- Key scan (`tests/test_pipeline_security.py`): runs after the commit of this file, before the push; its output is in the PR description and the hand-over.

## Not run

The full suite (the order does not ask it). No model call, USD 0.

## Open for hq

None from this build. Still owed from interim 2: hq sees the `_undo_67` departure.
