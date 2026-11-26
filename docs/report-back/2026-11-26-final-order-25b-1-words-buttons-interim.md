# Final order 25b-1, the words and the buttons: INTERIM report-back (2026-11-26, Opus)

**Interim.** The session reached its context limit, so it stopped at the end of a part, as the order says. Parts A, B, C, D, E and F are built and their tests pass. Part G.1 (the browser walk) is done. **Part G.2 and G.3 (the Sandbox check chats) were not run.** No Sandbox call was made. The full suite is not yet 0 failed: four older test files need the flag off (below). Nothing is committed to `final`. No PR is open.

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1-words-and-buttons-2026-11-26.md`. Branch `final-words-buttons`, cut from `origin/final` at `1eb19c2`.

## The eight lines of G.3

Not run. None is met or not met yet. The driver is written: `scripts/check_words_buttons.py` (`--first`, `--rest`, `--print`). It counts all eight lines by code.

## Fit checks (all nine run on the mock)

1. `origin/final` is `1eb19c2`. Met.
2. Sentences 1 to 10, English and Arabic, against the agreed page, by code: 20 of 20 equal.
3. Three hold states, S1, "Add the UK bundle.": nothing done has both "waits for an OTP completed and matched" and "waits for acceptance of the terms"; acceptance done has only the OTP line; code matched has only the acceptance line. Those two texts tell them apart.
4. A release by a name on shift with nothing done by the customer: the sale **is carried out** today, and the customer is shown the model's pre-code line. As ruling 9 expected.
5. Code cannot name the gate that blocked. The verdict does not mark which finding decided, and `message_gate`'s recorded-act block (`onyx/gate.py:2009`) cites no clause, so the first clause id can belong to a gate that only held. **Every block gets `general`** (ruling 7's fallback).
6. Tests pinning old sentences: `test_live_session`, `test_final_order_11`, `test_live_failures_20` (helper), `test_prompt_v6_7`, `test_reply_language_26` take the flag off. `test_server_25a` and `onyx chat` (`test_live_failures_20` test 4) take the new words: they run the live settings. Order 13's replay tests pass untouched (old logs carry no flag). **Missed in the fit check, found by the suite:** `test_prompt_v6_3` to `v6_6` (one test each) pin the old "with staff" sentence and need the flag off too.
7. Catalogue: `ROAM-UK-7D` recurring false, term_days 7; `DATA-10GB-MONTHLY` recurring true, period monthly. Both fit.
8. Tool check failed twice: `adviser_view` gives `{"answer": "", "proposals": [], "held_for_a_person": true}`.
9. `local` was in none of the five lists.

## What was built

- **A** (`onyx/live.py`, `live_text.json`): flag `agreed_sentences` (on in `live_settings()`, in `RULED_DIFFERENT`, on `run_start`, read back by `replay_session`). Sentences 1 to 11; unit function; Arabic name and reference forms with direction isolates; hold sentence 3, then 2 (code sent by code, `otp_sent`, no `session_call`), then 4; the next sentence after each customer step; sentence 11 from the catalogue after a held sale; sentence 5 with `general`; a refusal opens a hand-over case; sentence 7 twice when the record says unknown. Helpers `sale_needs()` and `is_with_staff()` (read-only, not behind the flag).
- **B** (customer page): labels and direction follow the chat's language; offer box, code controls and complaint button only when needed; `code_wrong` notice.
- **C** (server, staff page): `can_release` / `can_refuse` per case; the server refuses before the session and logs `route_refused` with the signed-in name, case and kind.
- **D**: adviser reasons per proposal; "returned nothing" line; verdict line, sentence, clauses, code's reasons, reasoning in separate rows.
- **E**: `local` and `check-words-buttons` in `SKIP_ROOTS`, the three `FLAG_SKIP`, `LIVE_SENT`.
- **F**: `runs/check-words-buttons/sentences-filled.html` (full path: `D:\Projects\engineering\onyx-hackathon-build\runs\check-words-buttons\sentences-filled.html`).
- Strings copied by code: `scripts/words_buttons_25b1.py` (`--check` passes).

## Checks run

- New tests `tests/test_words_buttons_25b1.py`: 22 passed (tests 1 to 11 of the order; test 3 one per sentence, test 8 one per kind).
- `tests/test_server_25a.py`: 24 passed. Tests 4 and 5 moved to S5's own-plan hold (a hold staff may release); test 6 now expects `route_refused` (ruling 10).
- `scripts/gate_stops.py`: 59 of 59 caught; `onyx/gate.py` unchanged.
- `git diff origin/final -- onyx/gate.py onyx/coordinator.py onyx/data/rules.json onyx/data/demo.json`: empty (0 bytes).
- Full suite (one file per process): **not 0 failed**. `test_prompt_v6_3`, `v6_4`, `v6_5`, `v6_6`: 1 failed each (old "with staff" sentence). `tests/test_site.py`: 2 failed, cause not read; the run was then stopped by Claude Code for low memory on the PC, so the files after it were not run. The next session reads `test_site.py` first.
- G.1 screenshots in `docs/report-back/order25b1-shots/` (14), each opened:
  - customer-en-1-start: opening sentence 1; only the message box and "File a complaint".
  - customer-en-2-offer: sentence 3; offer box (UK roaming bundle, 7 days; AED 95; charged once, 7 days) with "I accept the terms"; no code controls.
  - customer-en-3-code: sentence 2; demo phone with a code, code entry, "Send a new code"; no offer box.
  - customer-en-4-done: sentence 11 with AED 95 and 7 days; no code or offer controls.
  - customer-ar-1 to 4: the same four moments, page right to left, every label in Arabic.
  - staff-handover: no buttons; line "A request for a person, or a complaint, is not released or refused."
  - staff-block: no buttons; line "A block cannot be released or refused."
  - staff-sale-waiting-for-code: "Refuse" only; line "This sale waits for the customer's own code or acceptance."
  - staff-hold-a-person-may-release (S5, H-04): "Release" and "Refuse".
  - staff-adviser-nothing-returned: the `adviser_nothing` line, no empty box.
  - staff-adviser-held-answer-stubbed (a stubbed result, said as such): hold line, sentence, clause, "What the code found", reasoning.

## Next session (one task: finish 25b-1)

1. Add `agreed_sentences=False` to the session helpers of `tests/test_prompt_v6_3.py` to `v6_6.py`; rerun the full suite to 0 failed.
2. Key: saved key made 11:32 UTC 2026-11-26, refused from 23:32 UTC. A later session needs a fresh one from Iyas's Chrome.
3. `--first`, then `--rest`, then `--print`; G.3 lines from the prints; force-add `prints-2026-11-26.txt` and `progress.txt`.
4. Final report-back, commit, push, PR into `final`. Do not merge.

## Open questions for Fable

1. `_answer`'s fall-through (every proposal rejected, no case): it still shows the "no reply" line without opening a case, so sentence 9's promise has no case behind it. Not ruled; not built.
2. Ruling 6's hand-over uses reason "staff refused the request". It is not in `gate.HANDOVER_WHY` (gate closed), so its staff reason reads the deny-by-default text, as `_person`'s hand-over already does.
3. Ruling 9 is built as: any sale hold still waiting for the code or the acceptance cannot be released, also beside another wait.
4. Earlier check folders commit `http.jsonl`, which CI's chain check would read as a log. This run names its record `http-record.txt`.

## Known and left

- "No Arabic string of this order has been read by anyone but its writer. The Arabic check (script, a second AI read, then Iyas on what is flagged and on everything marked new) is run by hq before the merge."
- "The staff page's labels are English in both languages."
- "The line after a release of an own-plan question says no monthly price is on file. That is true of the made-up accounts. Not changed."
- "A case of kind block, handover or complaint stays in the staff list until the server restarts. 'Take the case' is not built."
- "The opening line is in one language also when the record says unknown. Not ruled."

Limits: touched only the files above; `gate.py`, coordinator, rules, demo, prompts, tools, search unchanged; no model call, USD 0, nothing pushed. Owner of any failure: Iyas. Stops answered: none needed a Fable file (fit check 5 took the order's own fallback).
