# Final order 25b-1b, read fixes: report-back (2026-11-26, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1b-read-fixes-2026-11-26.md`. Ruling on stop 1: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1b-stop-1-ruling-2026-11-26-fable.md`. Stop file: `docs/report-back/2026-11-26-final-order-25b-1b-stop-1.md`. Branch `final-words-buttons`. **Final.**

## In plain words

Parts A and B are built and pass. The one open point, the old Sandbox logs replaying with the new English, is closed by the ruling: it is met in the ruling's form, sentences are not versioned, and a short README in the run folder says so. No file under `onyx/`, `scripts/` or `tests/` changed after the stop, so no check was run again.

## Done means

1. **Fit check.** Met (as run at the stop):
   - Head `27ef02a`; no tracked change; untracked files only those already there.
   - `grep -rn "go ahead"` over `onyx/`, `tests/`, `scripts/` (no `site/`): `onyx/data/live_text.json` lines 170, 177, 184 (sentences 2, 3, 4: changed); `onyx/data/scenarios/typed/typed-chats-2026-11-20.json` line 31 (the customer's own words: not changed); `onyx/replay_viewer.py` lines 114 and 138 (not changed); `tests/test_words_buttons_25b1.py` lines 139, 141, 142 (the pins: changed).
   - The fall-through of `_answer`: not reachable from any input found (`onyx/agents/base.py` line 378 sends a reply with no tool call to the `pending` hand-over; line 452 means a passing reply has a proposal or a `no_act`). Part B built anyway.
2. **Script check** (`copy_25b1b.py --check`): values equal **7 of 7**, sources equal 5 of 5; `go ahead` in `sentences_v2`: **0**. Seven, not six (ruling 5). The builder wrote no Arabic.
3. **Keys changed** in `live_text.json` since `27ef02a` (by code): `block_reasons.marketing.{ar,en,source}`, `sentences_v2.accept_terms.{en,source}`, `sentences_v2.blocked.{ar,en,source}`, `sentences_v2.enter_code.{en,source}`, `sentences_v2.needs_approval.{en,source}`. Nothing else.
4. **New test** `test_25b1b_a_reply_with_no_proposal_and_no_no_act_opens_a_case[en]` and `[ar]`: red first, then green (sentence 9 shown, one open `handover` case C-1, `with_staff`, reason "no reply to show" in the log, no `tool_check_failed`, `reply_failed` or `turn_failed`, chain whole). **Suite, one file per process: 103 files, 3044 passed, 0 failed.**
5. **Mock check. Met in the ruling's form (ruling 1):** chains whole 9 of 9, decisions equal 9 of 9, `turn_failed` 0, and every shown-line difference is a wording change ruled by this order: 5 lines.
   - chat 1: sentence `accept_terms`, sentence `enter_code`
   - chat 5: sentence `needs_approval`
   - chat 6: sentence `needs_approval`
   - chat 8: sentence `accept_terms`

   `gate_stops.py`: stopping points 59, caught 59, **not caught 0**; `onyx/gate.py unchanged: True`.
6. Diff of `onyx/gate.py`, `onyx/coordinator.py`, `onyx/data/rules.json`, `onyx/data/demo.json` against `origin/final`: **0 bytes**.
7. New page `runs/check-words-buttons/sentences-filled.html`: 9 red tags "changed 2026-11-26, not yet read by Iyas" (sentences 2, 3, 4 and the six blocks of sentence 5); the six old notes kept; "go ahead" 0 times.
8. CHANGELOG line written. Committed and pushed to `final-words-buttons`. PR #48 not merged.

## Done after the ruling

- `runs/check-words-buttons/README.md` added (three lines): recorded at `27ef02a` with the 25b-1 wording; decisions replay equal 9 of 9 on later code, 5 shown English lines differ (chats 1, 5, 6, 8), each a 25b-1b wording change; the prints file is the record and is not recounted.
- Nothing under `onyx/`, `scripts/` or `tests/` changed, so no check was run again. Checked with `git status` before the commit.
- The 25b-1 Sandbox prints and its G.3 eight lines stay as the record of that run at `27ef02a`, not rewritten and not recounted (ruling 3).

## Decisions taken in the build (accepted, ruling 4)

- Part B is behind the flag `agreed_sentences`.
- A `CHANGED` tag was added to `scripts/sentences_filled_25b1.py`.
- Test 1 of 25b-1 lays the seven 25b-1b values over the 25b-1 strings.

## Known and left

- "No Arabic string of this order has been read by anyone but its writer. The Arabic check (script, a second AI read, then Iyas on what is flagged and on everything marked new) is run by hq before the merge."
- "The staff page's labels are English in both languages."
- "The line after a release of an own-plan question says no monthly price is on file. That is true of the made-up accounts. Not changed."
- "A case of kind block, handover or complaint stays in the staff list until the server restarts. 'Take the case' is not built."
- "The opening line is in one language also when the record says unknown. Not ruled."
- The hand-over that a staff refusal opens, and the new one behind sentence 9, show the deny-by-default text on the staff page: their reasons are not in `gate.HANDOVER_WHY`, and the gate is closed.
- The Sandbox prints of 25b-1 show the older wording of sentences 2 to 5.
- "A replay writes its shown lines from today's sentence file. A log recorded before a wording change replays with equal decisions and the new words. Sentences are not versioned. Not built."

## Open for hq

- Iyas reads the nine red blocks on `runs/check-words-buttons/sentences-filled.html`.
- The Arabic check, then the merge of PR #48.

Limits kept: no model call, no Sandbox, USD 0. Owner of any failure: Iyas.
