# Final order 25b-1d, reason 'general': report-back (2026-11-27, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1d-general-reason-2026-11-26.md`. Strings: `D:\Projects\hq\mizan\ai-for-good-hackathon\order-25b-1d-strings-2026-11-26-fable.json`. Rulings: stop 1 inside the order; stop 2 `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1d-stop-2-ruling-2026-11-27-fable.md`. Stops: `docs/report-back/2026-11-26-final-order-25b-1d-stop-1.md`, `...-stop-2.md`. Branch `final-words-buttons`, same PR #48. **Final.**

## In plain words

The reason 'general' now says "it does not comply with the applicable regulations and policies", the words you picked. The note on the reason 'reply' says you read and approved its Arabic. The older block sentence was left as it was (stop 2 ruling 1): the live app never shows it, and a replay must send the model the same bytes as on the day. Every Arabic value was copied by code. The builder wrote and retyped no Arabic. No decision changed in any replay.

## What changed

- `onyx/data/live_text.json`, four values: `block_reasons.general` en and ar (from the strings file), `block_reasons.general.source` (stop 2 ruling 2, copied by code from the ruling file), `block_reasons.reply.source` (from the strings file). `sentences.blocked` equal to `88e55ea`.
- `tests/test_words_buttons_25b1.py`: test 1 lays the 25b-1d values over the earlier ones and expects ruling 2's source for 'general'. Red before (1 failed), green after (24 passed). The `sentences.blocked` check of the stop 2 build was dropped.
- `scripts/sentences_filled_25b1.py`: the 'general' note added; the 'reply' note in the order's words.
- `runs/check-words-buttons/sentences-filled.html`: rebuilt by the script.
- `CHANGELOG.md`: one line.
- How: the stop 2 patch applied, then `sentences.blocked` set back to its `88e55ea` value and the new source set, both by code (scratchpad `fix_25b1d.py`).
- Not touched: `tests/test_done_acts_21.py` (`LIVE_SENT` 44), `tests/test_live_session.py`, the recorded logs, transcripts and prints in `runs/`, the old report-backs.

## Done means

1. **Fit check.** Head `88e55ea` plus only stop files (`8b53d34` stop 1, `6255eb1` stop 2, its patch and suite log); no tracked change in code. `grep -rn "rules that bind us"` over `onyx/`, `tests/`, `scripts/`: `live_text.json` line 15 (`sentences.blocked.en`, stays) and line 286 (`block_reasons.general.en`, changes). No other hit.
2. **Script check:** `general.en`, `general.ar`, `reply.source` equal the strings file **3 of 3**; `general.source` equals ruling 2: **True**. In the whole file: "rules that bind us" **1 time**, key `sentences.blocked.en`. The 'general' Arabic as it stood at `88e55ea` (Iyas's line from 25b-1c): **0 times**. The 25b-1 'general' wording "الأنظمة الملزمة لنا", which `sentences.blocked.ar` shares: **1 time**, key `sentences.blocked.ar`, nowhere else. `sentences.blocked` equal to `88e55ea`: **True**.
3. **Keys changed** since `88e55ea` (by code, 4): `block_reasons.general.{ar,en,source}`, `block_reasons.reply.source`. Nothing else.
4. **Suite, one file per process:** **103 files, 3044 passed, 0 failed**, 0 errors, 5 skipped, 10 xfailed. Log `runs/check-words-buttons/suite-25b1d-final.log`.
5. **Mock check, in ruling 1's form:** chains whole **9 of 9**, decisions equal **9 of 9**, `turn_failed` **0**, 5 shown-line differences, every one a ruled wording change, the same 5 as in 25b-1b, none new.
   - chat 1: `accept_terms`, `enter_code`
   - chat 5: `needs_approval`
   - chat 6: `needs_approval`
   - chat 8: `accept_terms`

   `tests/test_done_acts_21.py` test 2 on all 44 logs, unchanged: **45 passed** (44 logs plus the count test). `gate_stops.py`: stopping points 59, caught 59, **not caught 0**; `onyx/gate.py unchanged: True` (log `runs/check-words-buttons/gate-stops-25b1d.log`).
6. Diff of `onyx/gate.py`, `onyx/coordinator.py`, `onyx/live.py`, `onyx/data/rules.json`, `onyx/data/demo.json` against `88e55ea`: **0 bytes**.
7. Page: `D:\Projects\engineering\onyx-hackathon-build\runs\check-words-buttons\sentences-filled.html`. Red tags: **9** (kept, ruling 3). 'general' note: **1**. New 'reply' note: **1**; old 'reply' note: **0**. Six old notes kept. "rules that bind us" on the page: **0**. CHANGELOG line written. Committed and pushed to `final-words-buttons`. PR #48 not merged.

## Limits kept

No model call, no Sandbox, USD 0. No prompt, tool, gate or model call touched; none of the seven layers of `_reference/llm-agents.md` changed. Files touched are only those in the order's limits.

## Known and left (carried from 25b-1c)

- "No Arabic string of this order has been read by anyone but its writer. The Arabic check (script, a second AI read, then Iyas on what is flagged and on everything marked new) is run by hq before the merge." (For 25b-1d the order says the Arabic is already read: Iyas picked the 'general' line on the options page.)
- "The staff page's labels are English in both languages."
- "The line after a release of an own-plan question says no monthly price is on file. That is true of the made-up accounts. Not changed."
- "A case of kind block, handover or complaint stays in the staff list until the server restarts. 'Take the case' is not built."
- "The opening line is in one language also when the record says unknown. Not ruled."
- The hand-over that a staff refusal opens, and the new one behind sentence 9, show the deny-by-default text on the staff page: their reasons are not in `gate.HANDOVER_WHY`, and the gate is closed.
- The Sandbox prints of 25b-1 show the older wording of sentences 2 to 5.
- "A replay writes its shown lines from today's sentence file. A log recorded before a wording change replays with equal decisions and the new words. Sentences are not versioned. Not built."
- New: the older sentence `sentences.blocked` still says "the rules that bind us". It is shown only with `agreed_sentences` off and in replays of logs recorded before 25b-1 (stop 2 ruling 1).
- New: the nine red tags still say "not yet read by Iyas" (stop 2 ruling 3: one question to Iyas after the merge).

Owner of any failure: Iyas.
