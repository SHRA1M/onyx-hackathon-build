# Final order 25b-1d, stop 2: three order-17 logs no longer send the same bytes on replay (2026-11-26, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1d-general-reason-2026-11-26.md` (stop 1 ruled inside it). Branch `final-words-buttons`, head `8b53d34`. **Interim. The tree is back at `8b53d34`.** The whole build is saved, ready to apply, in `docs/report-back/2026-11-26-final-order-25b-1d-stop-2.patch` (6 files; `git apply --check`: clean).

## The stop, in one line

With the new `sentences.blocked` words, three logs of order 17 replay with equal decisions but send different bytes to the model at their second step, so `tests/test_done_acts_21.py` test 2 (order 14i: "the replay must send the same") fails 3 times. The order foresaw new shown words on replay, not a changed model request. The fix sits in a test outside "the tests that pin these strings", so the build stops.

## Why it happens

The older block sentence the customer was shown at step 1 goes into the chat history of the step 2 request. A replay writes that sentence from today's file (stop 1 ruling of 25b-1b, ruling 2), so the step 2 request now carries the new words and its sha256 changes.

| log | chain | decisions equal | requests sent equal | shown lines differing |
|---|---|---|---|---|
| `runs/check-order17/J03-S1-en.jsonl` | whole | yes | 1 of 2 | 2, both `sentences.blocked` |
| `runs/check-order17/J13-S3-en.jsonl` | whole | yes | 1 of 2 | 2, both `sentences.blocked` |
| `runs/check-order17/J14-S2-en.jsonl` | whole | yes | 1 of 2 | 2, both `sentences.blocked` |

Each shown difference is exactly "This cannot be done under the rules that bind us." changed to "This request does not comply with the applicable regulations and policies.", with the rest of the line unchanged.

## What was built and run before the stop (all in the patch)

1. Fit check: head `8b53d34` = `88e55ea` plus only the stop 1 file; tree clean. `grep -rn "rules that bind us"` over `onyx/`, `tests/`, `scripts/`: `live_text.json` lines 15 and 286 only, both in stop 1's list.
2. Script check (scratchpad `copy_25b1d.py`): values equal 7 of 7. Keys changed since `88e55ea`: exactly the seven. Old 'general' Arabic 0; old `sentences.blocked` Arabic 0. **"rules that bind us" in the whole file: 1**, inside the new `block_reasons.general.source` copied from the strings file ("(he found 'the rules that bind us' unprofessional)"). No customer or page is shown a `source` field.
3. Test 1 of 25b-1 updated: red (1 failed), then green (24 passed).
4. Page rebuilt: 9 red tags; the 'general' note 1; the new 'reply' note 1; the old 'reply' note 0; "rules that bind us" 0.
5. Mock check in ruling 1's form on the nine 25b-1 logs: chains 9 of 9, decisions 9 of 9, `turn_failed` 0, 5 ruled lines, the same as 25b-1b, none new.
6. Protected-file diff against `88e55ea`: 0 bytes.
7. **Suite, one file per process: 103 files, 3040 passed, 4 failed**, 0 errors, 5 skipped, 10 xfailed (`runs/check-words-buttons/suite-25b1d.log`):
   - `test_done_acts_21.py::test_2_every_live_log_sends_the_same_bytes_and_replays_equal` for `J03-S1-en`, `J13-S3-en`, `J14-S2-en`: the stop.
   - `test_live_session.py::test_a_block_has_no_release`: pins "cannot be done" from the older sentence. A pin of this string, inside the limits; not yet changed.

Not run: `gate_stops.py`. No CHANGELOG line kept (it is in the patch).

## Questions for Fable

1. The three order-17 logs: (a) take them out of `LIVE_SENT` in `tests/test_done_acts_21.py` (the test's count `== 44` changes too), with a line saying they were recorded before 25b-1d; or (b) leave `sentences.blocked` as it was and change only the reason 'general' and the 'reply' source (the order before stop 1); or (c) something else.
2. The `source` of the reason 'general' quotes "the rules that bind us", so done-means 2's whole-file count is 1. Leave it, or send a new `source` value?
3. The nine red tags still say "not yet read by Iyas", although this order says he approved the rest of sentence 5. Change them, or leave them for a later order?

Limits kept: no model call, no Sandbox, USD 0. Nothing committed but this file, the patch and the suite log. Owner of any failure: Iyas.
