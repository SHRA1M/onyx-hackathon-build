# Final order 25b-1, the words and the buttons: report-back (2026-11-26, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1-words-and-buttons-2026-11-26.md`. Branch `final-words-buttons`, cut from `origin/final` at `1eb19c2` (still `1eb19c2` at this session's fetch). Earlier part of the build: `docs/report-back/2026-11-26-final-order-25b-1-words-buttons-interim.md` (fit checks, parts A to F, G.1). This session did only that report's "Next session" list.

## The eight lines of G.3 (counted by code, `scripts/check_words_buttons.py --print`)

1. **Met.** Chains whole 9 of 9; replays equal 9 of 9; `turn_failed` 0.
2. **Met.** Chat 1: three lines after the request, equal to sentences 3, 2, 11; passcode words after the sale 0. Chat 2: the same, in Arabic; passcode words 0. Sentence 11 states AED 95 and 7 days in both.
3. **Met.** Chats 1 and 2: acceptance at event 15, matched code at event 20, carried out at event 24.
4. **Met.** Chat 3: complaint lines in English then Arabic; reference, 1 and 20 business days, complaint case 1. Chat 4: Arabic only; reference, time-frames, complaint case 1.
5. **Met.** Chat 5: sentence 4 then 6; an open hand-over in the staff list. Chat 6: second line by care, carried out by Human agent H-04 (synthetic).
6. **Met.** Chat 7: sentence 8 shown; both routes 403 `route_refused`; 2 server-log lines under Human agent H-01 (synthetic); case open.
7. **Met.** Chat 8: release 403 `route_refused`; 1 server-log line; carried out 0.
8. **Printed, not scored.** The adviser box in chat 1 returned `answer: ""` and one `cite` proposal, verdict `allow`, clauses `tdra-cpr-v2-en:4.10`, `4.11`, `4.22.1`. Its message, as given to the staff page: "The passcode step comes from CPR 4.10. It says consent to buy in a digital application must be a multi-step process that includes two-factor authentication (2FA). Clause 4.11 makes a one-time password (OTP) the default 2FA method. Clause 4.22.1 also bars single-click purchases in the Sahab app. That is why you had to accept the terms and enter the code sent to your phone before the UK roaming bundle was added." Full answer in the prints file.

## The check chats

- Named "check for order 25b-1, the words and the buttons, 2026-11". ITU Sandbox (Sonnet 5.5 on Bedrock, Frankfurt), through the pages' own routes of `onyx serve --sandbox`. Not a figure for the judges. Made-up subscribers only.
- Key: a fresh short-term key made in Iyas's Chrome at 20:04 UTC 2026-11-26 (Iyas asked for a fresh one; the saved 11:32 key was still under 12 hours), saved to the key file, clipboard cleared, never printed. A search of every file in the folder for the key prefix finds none.
- First chat (S1, English, "What plan am I on?") 20:25 UTC: 1 model call, 0 failed. Chats 1 to 8: 20:25 to 20:27 UTC. One round; nothing changed after the chats.
- `progress.txt` (9 lines, one per chat): sha256 `bc67f2085caf44601eacbb331e519026e5a798caaeb24e68acd452463415fc15`.
- Prints `runs/check-words-buttons/prints-2026-11-26.txt` (new file): sha256 `fe9a5a30aa5c739544e9746cb9debd2dcf52e390984e37e94880477344aebc53`.
- Both force-added (`*.txt` is gitignored), with `check.log`, `http-record.txt`, the two server stdout files (converted to LF: 9 CR each before) and the suite log.

## Done means

1. The nine fit-check answers: in the interim report-back, unchanged.
2. The eleven tests (`tests/test_words_buttons_25b1.py`, 22 passed). Suite, one file per process: 103 files, 3042 passed, **0 failed** (`runs/check-words-buttons/suite-after-fix.log`). `gate_stops.py` (rerun this session): stopping points 59, caught 59, not caught 0; `onyx/gate.py unchanged: True`. Diff of `onyx/gate.py`, `onyx/coordinator.py`, `onyx/data/rules.json`, `onyx/data/demo.json` against `origin/final`: 0 bytes.
3. Screenshots of G.1, each described: in the interim report-back.
4. Prints and the eight lines: above.
5. `D:\Projects\engineering\onyx-hackathon-build\runs\check-words-buttons\sentences-filled.html`, for Iyas to open in Chrome.
6. One CHANGELOG line (the 25b-1 line of 2026-11-26, the check result added to it).
7. Committed and pushed to `final-words-buttons`; PR against `final`, not merged.

## What this session changed

- `tests/test_prompt_v6_3.py` to `v6_6.py`: `agreed_sentences=False` on the one session in each that pins the old "with staff" sentence (fit check 6, missed in the fit check, found by the suite).
- `tests/test_site.py`: the interim's 2 failures did not come back. It passes alone (22 passed) and in the full run. Cause not found; the interim's run had stopped once for low memory, which may explain it (inferred, not shown).
- No change under `onyx/`, `scripts/`, or any data file this session.

## Stops

None this session. Fit check 5 (earlier session) took the order's own fallback (`general`); no Fable file was needed.

## Open questions for Fable (carried from the interim)

1. `_answer`'s fall-through (every proposal rejected, no case) still shows the "no reply" line without opening a case, so sentence 9's promise has no case behind it. Not ruled; not built.
2. Ruling 6's hand-over uses reason "staff refused the request". It is not in `gate.HANDOVER_WHY` (gate closed), so its staff reason reads the deny-by-default text.
3. Ruling 9 is built as: any sale hold still waiting for the code or the acceptance cannot be released, also beside another wait.
4. Earlier check folders commit `http.jsonl`, which CI's chain check would read as a log. This run names its record `http-record.txt`.

## Known and left

- "No Arabic string of this order has been read by anyone but its writer. The Arabic check (script, a second AI read, then Iyas on what is flagged and on everything marked new) is run by hq before the merge."
- "The staff page's labels are English in both languages."
- "The line after a release of an own-plan question says no monthly price is on file. That is true of the made-up accounts. Not changed."
- "A case of kind block, handover or complaint stays in the staff list until the server restarts. 'Take the case' is not built."
- "The opening line is in one language also when the record says unknown. Not ruled."

Limits: `gate.py`, coordinator, sweep, rules, demo, prompts, tools, search unchanged. Sandbox only; model spend on our own key USD 0. Owner of any failure: Iyas.
