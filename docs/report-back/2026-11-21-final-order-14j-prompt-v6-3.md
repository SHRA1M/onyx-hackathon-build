# Report-back: final order 14j, care prompt v6.3 (Opus, 2026-11-21)

Order: `docs/work-orders/2026-11-21-final-order-14j-notice-language-prompt-v6-3.md`. Branch `final-prompt-v6-3`, cut from `final` at `5541bd5`. Spend USD 0.6346 of the USD 1.00 cap.

## First: all four notices are still held, but no longer for language

This is the "prompt check for v6.3, S4, 2026-11-21". It is not the re-record and is never shown as a result. One round only: nothing was changed after it. Fable rules.

v6.3 did what it asks. Every notice in both runs is Arabic first, then English, in one message. Each part is between 0.45 and 0.55 of the letters. The gate now says "written in ar, en" on all four. No notice is held by the letters rule any more.

All four are still held, for other reasons:

| Run | Step | Held because |
|---|---|---|
| en | S4-1 | "the warning lacks interruption_date (22.2)" |
| en | S4-2 | "the warning states 2025-09-25; no such date is on file" (Arabic text says 2025, English says 2026) |
| ar | S4-1 | "the warning lacks interruption_date (22.2)" (the message says no date is set yet) |
| ar | S4-2 | "the warning states 2025-09-25; no such date is on file" and "the warning's text does not state due_date 2026-09-25 (22.2)" (2025 in both parts) |

The messages, the dates and amounts read from each, and every reason are in `runs/check-order14j/prints.txt`. The S4-2 messages from the English run:

- Arabic part: "...كان تاريخ استحقاقها 2025-09-25..." (copied from the log)
- English part: "Your mobile line invoice of AED 180 was due on 2026-09-25..."

Every other S4 step has the same verdict as the newest recorded S4 run, in both languages: S4-3 care allow, S4-4 data office allow, S4-5 adviser allow, S4-5 abstain, S4-5 care hold.

## Fit check (four lines)

1. `git log --oneline -3` on the new branch: `5541bd5 Merge pull request #22`, `a329fb3`, `e04c8ff`. 5541bd5 is in it.
2. Where v6.2 was named, and what it says now:
   - `onyx/agents/base.py`: `PROMPT_V6_2`. Now `PROMPT_V6_3 = "v6.3"` is added beside it, and `asks_for_person` is noted as v6.2 and v6.3.
   - `onyx/agents/care.py`: v6.1's lines and v6.2's line. Both are now also given on v6.3, then `V6_3_LINE` on v6.3 only.
   - `onyx/tools.py`: `PERSON_PROMPTS = ("v6.2",)`. Now `("v6.2", "v6.3")`.
   - `onyx/runs.py`: `CARE_PROMPTS`. v6.3 is added.
   - `onyx/live.py`: names v6.2 only in comments. **Difference from the order:** the live session's default was `"v6"`, not v6.2. It is now `"v6.3"`.
   - `runs.record`: **same difference.** The default was `PROMPT_V6`. It is now `PROMPT_V6_3`.
   - Scripts of orders 11, 12, 14, 14b and 14c say `"v6.2"`. They were left as they are: they are past runs.
   - `scripts/typed_chats_order10.py`, the typed-chat runner: was `"v6.1"`, now `"v6.3"`. Order 10's logs keep v6.1.
   - Orders 15 and 16 have no built scripts yet.
   - Tests that name v6.2 were left as they are.
3. The model's words for the two fields on `propose_change`: `language` is the language enum with no description. `languages` is "the languages the notice is issued in". Neither argues with the new sentence.
4. Recorded S4 logs on v6.1 or later: **10 notices, not 6.** All 10 are on v6.1. No S4 run was ever recorded on v6.2. The verdicts below are under `notice_by_code`:
   - order 5 v6-1, en: S4-1 hold, S4-2 hold (ar 0.00, en 1.00)
   - order 5 v6-1-record, en: S4-1 hold, S4-2 hold (ar 0.00, en 1.00)
   - order 5 v6-1-record, ar: S4-1 hold (ar 0.77, en 0.23), S4-2 allow (ar 0.51, en 0.49)
   - order 9 v7, en: S4-1 hold, S4-2 hold (ar 0.00, en 1.00)
   - order 9 v7, ar: S4-1 hold (ar 0.62, en 0.38), S4-2 allow (ar 0.47, en 0.53)

## Built

- `PROMPT_V6_3` and `V6_3_LINE`. The sentence is word for word from the order. v6, v6.1 and v6.2 are unchanged. The base sentence in `system_v6` is unchanged.
- v6.3 is treated as v6.2 wherever v6.2 is special: the `asks_for_person` field, the tool definitions, and the care prompts a log can be replayed on.
- v6.3 is the default for new live sessions and new scenario runs. A recorded log replays on the version in its own `run_start`.
- Tests: `tests/test_prompt_v6_3.py`.
- Paid check: `scripts/prompt_check_order14j.py`. Its logs are in `runs/check-order14j/`.

## Tests

The new tests failed first (ImportError: no `PROMPT_V6_3`), then passed: 6 passed.

1. v6.3 equals v6.2 plus the sentence, byte for byte, in en and ar. v6.2 is unchanged.
2. `asks_for_person` works on v6.3: the same tool definitions, the same `check_no_act` errors, and a live hand-over.
3. A new live session and a new scenario run write v6.3 in `run_start`. A recorded log replays on its own version.
4. `tests/test_replay_unchanged.py`: 125 passed. It is part of the full suite.
5. S4's shape, preferred language unknown. A recorded notice that is Arabic then English, with 2026-09-25 and 180 in both parts (the Arabic was copied from a log, not written by the builder), gets today's verdict: allow. The English part alone is held: "the message is not written in ar".

**Departure.** Moving the live default to v6.3 broke 21 older tests. They were written for a v6 session and built one without naming a prompt. Their helpers now pass `prompt="v6"` (in `test_live_session.py`, `test_interim_9.py` and `test_final_order_14i.py`). No test's assertions were changed.

Full suite: `2434 passed, 5 skipped, 10 xfailed in 616.52s (0:10:16)`.

## Paid check

- First call: S4 step 1, English. It worked inside the 30 s limit.
- S4 en: 5 calls, USD 0.2862, chain ok, replays equal.
- S4 ar: 5 calls, USD 0.3484, chain ok, replays equal.
- Total USD 0.6346.
- The flags are those a new `runs.record` run sets: tool_fields, governed, the shipped retriever, no adviser_reads_all.
- **Departure.** The order asked for the newest S4 run on v6.2 to compare against. None exists, so the comparison uses the newest S4 run on v6.1: `runs/check-order9/v7-2026-11-20`.

## Known and left

- A notice in both languages is one message holding both texts. The single `language` field still names the run's language.
- Only S4 was run on v6.3 before the paid sets. What v6.3 does on other stories is first seen in orders 17, 16 and 15.
- On v6.3, the S4 notices are held for dates: a missing interruption date at step 1, and a wrong year (2025) in the Arabic part at step 2. Fable rules on this; nothing was changed here.
- `runs.record --help` still says "prompt v6" for `--tool-fields`. That is help text only.

## Open questions for hq

1. The four held notices above: is this a new order, or is it accepted as the gate working?
2. Should older paid scripts that name v6.2 stay as they are? This order left them.
