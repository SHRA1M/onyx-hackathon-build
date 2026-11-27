# Final order 25b-1c, eye-check fixes: report-back (2026-11-26, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1c-eye-check-fixes-2026-11-26.md`. Strings: `D:\Projects\hq\mizan\ai-for-good-hackathon\order-25b-1c-strings-2026-11-26-fable.json`. Branch `final-words-buttons`, same PR #48. **Final.**

## In plain words

Your corrections to sentence 5 are in. Sentence 5 now says "explain the situation" and, in Arabic, ends with "available options". The reason 'general' has your Arabic. The reason 'reply' no longer tells a customer that the prepared reply failed our checks: it now says the request has to be handled by the support team. Every value was copied by code from the strings file. The builder wrote and retyped no Arabic. No decision changed in any replay.

## What changed

- `onyx/data/live_text.json`: 5 texts and 3 sources (`sentences_v2.blocked` en, ar, source; `block_reasons.general` ar, source; `block_reasons.reply` en, ar, source). The order's heading says "seven values"; its own count line says 5 texts and 3 sources, which is 8 fields. All 8 were copied.
- `tests/test_words_buttons_25b1.py`: test 1 lays the 25b-1c values over the 25b-1b and 25b-1 values and checks the three sources against the 25b-1c file; test 2's English pin of sentence 5 says "explain the situation".
- `scripts/sentences_filled_25b1.py`: one note added to the block of reason 'reply' (allowed by the order's limits: "the page script if the note needs it").
- `runs/check-words-buttons/sentences-filled.html`: rebuilt by the script.
- `CHANGELOG.md`: one line.

## Done means

1. **Fit check.**
   - Head `ba02e5b`; no tracked change; untracked files only those already there.
   - `grep -rn "did not pass our checks\|explain the matter"` over `onyx/`, `tests/`, `scripts/`: `onyx/data/live_text.json` line 191 (sentence 5 en: changed), line 337 (reason 'reply' en: changed); `tests/test_words_buttons_25b1.py` line 175 (the pin: changed). Two `.pyc` files under `tests/__pycache__` (compiled copies, not source). Nothing else. A search by code for the old Arabic of the three entries found them only in `live_text.json`.
2. **Script check** (scratchpad `copy_25b1c.py --check`): **texts equal 5 of 5, sources equal 3 of 3**. In `sentences_v2` and `block_reasons`: "explain the matter" **0**, "did not pass our checks" **0**.
3. **Keys changed** in `live_text.json` since `ba02e5b` (by code): `block_reasons.general.{ar,source}`, `block_reasons.reply.{ar,en,source}`, `sentences_v2.blocked.{ar,en,source}`. Nothing else. `block_reasons.general.en` equal to before: **True**. `block_reasons.reply.gates` equal to before: **True**.
4. **Suite, one file per process:** **103 files, 3044 passed, 0 failed**, 0 errors, 5 skipped, 10 xfailed. Log `runs/check-words-buttons/suite-25b1c.log`. Test 1 and test 2 were red before the pin change and green after (24 passed in that file).
5. **Mock check, in ruling 1's form:** chains whole **9 of 9**, decisions equal **9 of 9**, `turn_failed` **0**, and every shown-line difference is a ruled wording change: 5 lines, the same 5 as in 25b-1b, none new.
   - chat 1: `accept_terms`, `enter_code`
   - chat 5: `needs_approval`
   - chat 6: `needs_approval`
   - chat 8: `accept_terms`

   No check chat showed sentence 5, as the order expected. `gate_stops.py`: stopping points 59, caught 59, **not caught 0**; `onyx/gate.py unchanged: True` (log `runs/check-words-buttons/gate-stops-25b1c.log`).
6. Diff of `onyx/gate.py`, `onyx/coordinator.py`, `onyx/live.py`, `onyx/data/rules.json`, `onyx/data/demo.json` against `ba02e5b`: **0 bytes**.
7. Page: `D:\Projects\engineering\onyx-hackathon-build\runs\check-words-buttons\sentences-filled.html`. Red tags "changed 2026-11-26, not yet read by Iyas": **9** (sentences 2, 3, 4 and the six blocks of sentence 5). The note "the reason 'reply' is NEW in order 25b-1c; its Arabic is not yet read by Iyas": **1**, on the block of reason 'reply'. The six old notes kept. "explain the matter" 0, "did not pass our checks" 0. CHANGELOG line written. Committed and pushed to `final-words-buttons`. PR #48 not merged.

## Limits kept

No model call, no Sandbox, USD 0. No prompt, tool, gate or model call touched; none of the seven layers of `_reference/llm-agents.md` changed. Files touched are only those in the order's limits.

## Known and left (carried from 25b-1b)

- "No Arabic string of this order has been read by anyone but its writer. The Arabic check (script, a second AI read, then Iyas on what is flagged and on everything marked new) is run by hq before the merge."
- "The staff page's labels are English in both languages."
- "The line after a release of an own-plan question says no monthly price is on file. That is true of the made-up accounts. Not changed."
- "A case of kind block, handover or complaint stays in the staff list until the server restarts. 'Take the case' is not built."
- "The opening line is in one language also when the record says unknown. Not ruled."
- The hand-over that a staff refusal opens, and the new one behind sentence 9, show the deny-by-default text on the staff page: their reasons are not in `gate.HANDOVER_WHY`, and the gate is closed.
- The Sandbox prints of 25b-1 show the older wording of sentences 2 to 5.
- "A replay writes its shown lines from today's sentence file. A log recorded before a wording change replays with equal decisions and the new words. Sentences are not versioned. Not built."

## Open for hq

- The Arabic check: a script confirms the strings; a second AI read of every pair; Iyas sees what is flagged and the one new Arabic line (reason 'reply').
- Then the merge of PR #48.

Owner of any failure: Iyas.
