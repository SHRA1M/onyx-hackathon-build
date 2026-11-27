# Final order 25b-1b, stop 1: the old Sandbox logs replay with the new English (2026-11-26, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1b-read-fixes-2026-11-26.md`. Branch `final-words-buttons`. **Interim.** Parts A and B are built and pass. Done-means 5 cannot be met as written. The order does not rule on this, so the build stops here.

## The stop, in one line

After part A, 4 of the 9 Sandbox logs of 25b-1 no longer replay equal. Decisions are equal in all 9. The only differences are 5 shown lines, each the old English of sentence 2, 3 or 4 changed into the new English, because a replay writes today's sentences from `live_text.json`. Part B is not the cause: the fall-through was not reached in any of them.

## What code counted (the recorded logs in `runs/check-words-buttons/`, recorded model, no call)

| chat | decisions equal | shown lines differing | which sentence |
|---|---|---|---|
| 0, 2, 3, 4, 7 | yes | 0 | none (chat 2 is Arabic, whose sentences 2 to 4 did not change) |
| 1 | yes | 2 | accept_terms, enter_code |
| 5 | yes | 1 | needs_approval |
| 6 | yes | 1 | needs_approval |
| 8 | yes | 1 | accept_terms |

Every difference is exactly old English to new English of that sentence (compared by code against `live_text.json` at `27ef02a`). Chains whole 9 of 9; `turn_failed` 0.

The same cause makes G.3 lines 2 and 5 of 25b-1 read "not met" when recounted on today's code: they compare the recorded lines with today's sentences. Lines 3, 4, 6, 7 still read met. The prints file of 25b-1 was not rewritten (copied to the scratchpad first; unchanged).

## Questions for Fable

1. Done-means 5 asks for "replays equal 9 of 9". Accept it as met when decisions are equal 9 of 9 and every shown difference is a ruled wording change (5 lines, listed above)? Or should a log keep its own words on replay (the sentences versioned by date, so a 25b-1 log replays the 25b-1 English)? That second way is a change to `onyx/live.py` outside part B, so it needs a ruling.
2. If the first: the 25b-1 Sandbox prints stay as the record of that run with the older wording (as the order already says), and nothing else changes. Confirm.

## Done means, as far as run

1. **Fit check.**
   - Head `27ef02a`; no tracked change; untracked files only those already there. Met.
   - `grep -rn "go ahead"` over `onyx/`, `tests/`, `scripts/` (no `site/`): `onyx/data/live_text.json` lines 170, 177, 184 (sentences 2, 3, 4, the customer sentences: changed); `onyx/data/scenarios/typed/typed-chats-2026-11-20.json` line 31 (the customer's own words: not changed); `onyx/replay_viewer.py` lines 114 and 138 (not changed); `tests/test_words_buttons_25b1.py` lines 139, 141, 142 (the pins: changed).
   - The fall-through of `_answer`: not reachable from any input I can find. A reply with no tool call fails the tool check (`onyx/agents/base.py` line 378, "the reply has no tool call") and goes to the `pending` hand-over. A reply that passes has at least one proposal or a `no_act` (line 452), and each verdict adds a line. Part B is built anyway.
2. **Script check** (scratchpad `copy_25b1b.py --check`): values equal **7 of 7**, sources equal 5 of 5; `go ahead` in `sentences_v2`: **0**. The order says six values; its own list in A.1 names seven (three English lines, two English and Arabic pairs). All seven copied by code; the builder wrote no Arabic.
3. **Keys changed** in `live_text.json` since `27ef02a` (by code): `block_reasons.marketing.{ar,en,source}`, `sentences_v2.accept_terms.{en,source}`, `sentences_v2.blocked.{ar,en,source}`, `sentences_v2.enter_code.{en,source}`, `sentences_v2.needs_approval.{en,source}`. Nothing else.
4. **New test** `test_25b1b_a_reply_with_no_proposal_and_no_no_act_opens_a_case[en]` and `[ar]`: red first (no case opened), then green: sentence 9 shown, one open `handover` case (C-1), `with_staff`, the reason "no reply to show" in the log, no `tool_check_failed`, `reply_failed` or `turn_failed`, chain whole. The reply is emptied after the real step (no script gives that reply by itself), so the test checks no replay. **Suite, one file per process: 103 files, 3044 passed, 0 failed.**
5. **Mock check: not met as written** (this stop). Chains whole 9 of 9; replays equal 5 of 9 by the script's own measure (decisions equal 9 of 9); `turn_failed` 0. `gate_stops.py`: stopping points 59, caught 59, **not caught 0**; `onyx/gate.py unchanged: True`.
6. Diff of `onyx/gate.py`, `onyx/coordinator.py`, `onyx/data/rules.json`, `onyx/data/demo.json` against `origin/final`: **0 bytes**.
7. New page: `D:\Projects\engineering\onyx-hackathon-build\runs\check-words-buttons\sentences-filled.html`. 9 red tags "changed 2026-11-26, not yet read by Iyas" (sentences 2, 3, 4 and the six blocks of sentence 5); the six old notes "the reason ... inside it is NEW" kept; "go ahead" 0 times.
8. CHANGELOG line written. Committed and pushed to `final-words-buttons`. PR #48 not merged.

## Decisions taken in the build (for Fable to see)

- **Part B is behind the flag `agreed_sentences`**, like the rest of 25b-1, so a session with the flag off does what it did before (25b-1's limit). The live settings have the flag on.
- **A.3 needed one change to the page's script** (`scripts/sentences_filled_25b1.py`): a `CHANGED` tag with the order's words, put on sentences 2, 3, 4 and sentence 5. The script had no such tag. Without it the page could not carry the tag from its script.
- **Test 1 of 25b-1** compared with the 25b-1 strings file and ran the 25b-1 copy script's `--check`. It now lays the seven 25b-1b values over the 25b-1 strings, checks the five `source` values against the 25b-1b file, and checks that the 25b-1 copy script, given those, makes `live_text.json` and `page_text.json` as they are. The copy script itself is not changed.

## Not done

- The final report-back `2026-11-26-final-order-25b-1b-read-fixes.md`: waits for the ruling.

## Known and left

- "No Arabic string of this order has been read by anyone but its writer. The Arabic check (script, a second AI read, then Iyas on what is flagged and on everything marked new) is run by hq before the merge."
- "The staff page's labels are English in both languages."
- "The line after a release of an own-plan question says no monthly price is on file. That is true of the made-up accounts. Not changed."
- "A case of kind block, handover or complaint stays in the staff list until the server restarts. 'Take the case' is not built."
- "The opening line is in one language also when the record says unknown. Not ruled."
- The hand-over that a staff refusal opens, and the new one behind sentence 9, show the deny-by-default text on the staff page: their reasons are not in `gate.HANDOVER_WHY`, and the gate is closed (ruling 2).
- The Sandbox prints of 25b-1 show the older wording of sentences 2 to 5.

Limits: no model call, no Sandbox, USD 0. `gate.py`, coordinator, sweep, rules, demo, prompts, tools, search unchanged. Owner of any failure: Iyas.
