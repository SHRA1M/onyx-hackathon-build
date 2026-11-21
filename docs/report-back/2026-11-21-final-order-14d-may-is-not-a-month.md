# Report-back: final order 14d, the word "may" is not always a month (2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-14d-may-is-not-a-month-2026-11-21.md` (Fable).
Built on Opus. Branch `final-may`, cut from `final`. **No research behind this order.** Tests only, no model call,
USD 0.

## In plain words

**Done.** A price notice that says "you may opt out" is no longer blocked. "may" now counts as a month only when it
is written `May` with a capital M, or when a number sits right next to it ("1 may", "MAY 1", "1st may"). Every other
month name blocks as before. Old logs replay as recorded.

- **A sentence that starts with "May" ("May we remind you...") is still blocked.** It fails closed: the check cannot
  tell that capital from the month. Test 7 pins this.
- **The rule was not tried with a real model.** Only mock and made-up proposals.

## Fit check (two lines, before any change)

1. Branch `final-may` cut from `final`. `git log --oneline -3`: `3bd398e Merge pull request #16 from
   SHRA1M/final-authority-hold`, `dde606f Wrap 2026-11-21: order 14b merged (PR #15), order 14c built and run (PR #16
   open)`, `46d7830 Final order 14c: paid U6 re-run ...`. Order 14c's merge (`3bd398e`) is in it.
2. The month check in `onyx/gate.py` (`_price_change_dates`, before the build at lines 595 to 597):
   `message = _word(p.args.get("message")).translate(ARABIC_INDIC_DIGITS)` then `words = terms.normalise(message)`
   then the `MONTH_NAMES` search on `words`. The message **is** lower-cased before the check (by `terms.normalise`),
   but the check has the message as written: `message` keeps its capitals (`_word` returns the text unchanged). So no
   stop.

## What was built

`onyx/gate.py`, under the same flag `dates_by_code`, no new flag:

- `MAY_WRITTEN`: `May` as a whole word, case kept.
- `MAY_BY_A_NUMBER`: "may" in any case with digits (and optional st/nd/rd/th) as the word right before or after it.
- `_may_is_a_month(message)` reads the message as written, with hyphens and underscores as spaces (as
  `terms.normalise` does, so "may-1" still blocks).
- The old search runs on every other name of `MONTH_NAMES` (`if name != "May"`), exactly as order 14b built it.

Also: `tests/gate_checks.json` line numbers shifted by 12 or 13 (107 numbers; each of the 72 rows checked by script to
point at the same text as before: 0 mismatches). `docs/intent.json`: the new gate hash only. One CHANGELOG line.

## Tests (`tests/test_final_order_14d.py`, mock, no spend)

Before the build: `2 failed, 59 passed`. Tests 1 and 2 failed (blocked "you may opt out" and "you may, if you
wish"). After: all pass.

**Differs from the order:** the order says tests 1 to 4 each fail before the build. Tests 3 ("1 may 2026") and 4
("MAY 1") cannot fail before it: the old check blocked every "may", so they already blocked. They guard that the
narrowing did not go too far. Two more of the same kind were added: "1st may", "may 2nd".

- 1, 2: "You may opt out", "you may, if you wish, opt out": allow.
- 3, 4: "(1 may 2026)", "MAY 1" (plus "1st may", "may 2nd"): block, "the notice writes a date in words".
- 5: "from 1 May", "in May", "November", "march 2026", and one Arabic month: block as before. The Arabic name is taken
  from `gate.MONTH_NAMES` (order 14b's list); no Arabic was written.
- 6: the 6 logs under `runs/check-order14b/` and the 42 under `runs/final-cold-2026-11/`: 48 replay equal.
- 7 (added): "May we remind you: ..." blocks, fail closed.

One choice the order did not rule: the suffix (st/nd/rd/th) is matched in any case too ("1ST MAY" blocks). It errs
toward blocking.

## Done means

1. Fit-check lines: above.
2. Full suite. First run: `17 failed, 2186 passed, 5 skipped, 10 xfailed, 10 errors in 662.91s`. Every failure but one
   was Windows exit code 3221225794 (a child process could not start), in report, figure, CLI, site and selftest
   tests. The one other, `test_every_stopping_point_is_named_by_a_row`, passed alone straight after. The failing
   files rerun: `708 passed, 10 xfailed`. Then the full suite once more, clean:
   `2213 passed, 5 skipped, 10 xfailed in 580.18s`.
3. `tests/test_replay_unchanged.py`: `125 passed`. `scripts/gate_stops.py`: `stopping points: 51; caught: 51; not
   caught: 0`, `onyx/gate.py unchanged: True` (log `runs/check-order14d/gate_stops.txt`). **The order expected 49;
   that was the count before order 14c, which added 2. 51 is the count on `final` today, unchanged by this order.**
4. CHANGELOG line, this report-back, PR into `final`.

## Open questions for hq

1. Should a sentence that starts with "May" stay blocked? Today it does, by design of this order.
2. Should an hq later round try the narrowed rule with a real model (U1, both languages)? Not run here.
