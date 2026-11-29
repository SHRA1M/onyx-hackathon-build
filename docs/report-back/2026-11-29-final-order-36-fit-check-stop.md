# Final order 36: fit check, and one stop question (interim, 2026-11-29)

Order: `docs/work-orders/2026-11-29-final-order-36-answer-beside-gap.md` (copied from hq `final-order-36-answer-beside-gap-2026-11-29.md`). Branch `final-answer-beside-gap`, cut from `origin/final` at `adc1447`. Nothing under `onyx/` changed yet. No model call made.

## Fit check

1. PR #53 merged on Iyas's "yes" (2026-11-29). `git log origin/final --oneline -3`:
   `adc1447 Merge pull request #53 from SHRA1M/final-rerecord-run` / `f18905e Wrap 2026-11-29: PR #52 merged, order 35b run in full, PR #53 open` / `f1acb37 Final order 35b: prints, checks, report-back, CHANGELOG`.
2. `onyx/coordinator.py` lines 886 to 887, as the ruling quotes:
   `if self.tool_fields and any(p.verb == "flag_gap" for p in out.proposals):` / `return True  # v6: a flag_gap call says a rule is missing`.
3. Callers and readers:
   - `_abstains`: one caller, `Coordinator.step` (`coordinator.py:571`), for a release to the adviser of kind question or inject. The same code serves both roads: scenario runs (`runs.record`, eval, replay, what-if, self-test, model-down) and the live session (`live.ask_adviser`, `coordinator.step`). The switch is what separates them.
   - `result.answer`, `searched`, `gaps`: live session and staff page: `server.adviser_view` (`server.py:643`), drawn by `onyx/pages/staff.js` `adviser()`. Scenario runs, eval, replay: the `abstain` log event, read by `eval.py:652, 770`, `replay_page.py:203`, `replay_viewer.py:307`, `coordinator.history_lines:244` (the adviser's own history view) and the check scripts.
4. Staff page today: (a) an abstention shows "No law in the knowledge base answers this. Clauses searched:" and the searched list; the gap ids are in the payload but not drawn. (b) An answer shows, per proposal: the verdict line, "adviser says", clauses, quoted words, the code's reasons on a hold or block, the adviser's reasoning.
   A `flag_gap` reaching the page as a proposal today would be drawn as a second answer block: an "allowed" verdict line, an empty "adviser says" row, its clause ids and quote, and its rationale.
5. By script (`scripts/answer_beside_gap_order36.py --fit5`), 22 chat logs read: **15**, as expected. INSUFFICIENT_EVIDENCE first in 0.
   Order 30: Q8 ar chat 1; Q7 en chat 2; Q8 en chat 2; Q8 en chat 3. Order 31: ar G3, G7, G8, L2; en G1, G2, G3 (cite held), G4, G5, L2, L7.
6. Key `ONYX_MODEL_API_KEY` has a value: yes. Estimate: part 1b USD 2.29, part 1c USD 4.79, together USD 7.08 against this order's cap of USD 9.

## Stop question (one)

The order gives the gap line's label in English and Arabic, and print 8 asks for a screenshot "in English and in Arabic". But order 25b-1, ruling 11, says "The staff page stays English": every staff label is shown in English today, so the Arabic label would never appear.

1. In an Arabic chat, which label does the staff page show above the gap line?
   - (a) Recommended: the label follows the chat's language for this one line only (Arabic in an Arabic chat). The rest of the staff page stays English.
   - (b) English always, as ruling 11 says. The Arabic string is stored in `page_text.json` but not shown. The Arabic screenshot then shows an Arabic chat's answer with the English label.
