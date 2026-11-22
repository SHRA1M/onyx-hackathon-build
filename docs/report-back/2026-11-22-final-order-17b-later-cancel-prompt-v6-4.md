# Final order 17b: a cancel asked for later is not carried out now (prompt v6.4) (report-back)

Date: 2026-11-22. Branch `final-later-cancel`, cut from `final` at `f33eb52` (PR #26 merged). Order:
`docs/work-orders/2026-11-22-final-order-17b-later-cancel-prompt-v6-4.md`. Fit-check stop:
`docs/report-back/2026-11-22-final-order-17b-fit-check-stop.md`, answered by hq: option (a), the scripts of orders 15
and 16 are left out of 17b; `typed_chats_order10.py` stays as it is.
FLAG carried from the order: no new research behind it.

## In plain words

The four check chats came out as wanted. J05 and J06 still cancel. J07 and J08, which ask to cancel later, are no
longer cancelled: the customer is told nothing has been cancelled and to ask again on the day. One side effect is
worth Fable's look (below, J06's first line).

## Fit check

The four lines are in the stop file. Line 2 differed (orders 15 and 16 scripts not on `final`); hq ruled option (a).
Lines 1, 3, 4 as the order says: no model-facing word argues with the sentence; only J07 and J08 are customers asking
for a later date.

## Built

1. `PROMPT_V6_4 = "v6.4"` (`onyx/agents/base.py`); `V6_4_LINE` (`onyx/agents/care.py`), word for word, added after
   v6.3's line when the prompt is v6.4. v6 to v6.3 unchanged.
2. v6.4 wherever v6.3 is special: the V6_1 lines, V6_2 line and V6_3 line also for v6.4 (`care.py`);
   `PERSON_PROMPTS` (`onyx/tools.py`); `CARE_PROMPTS` (`onyx/runs.py`, replay on the log's own version);
   `asks_for_person` comment (`base.py`).
3. v6.4 is the default for new scenario runs (`runs.record`) and the live session (`LiveSession`), and the typed-chat
   runner (`scripts/typed_chats_order17.py`) names it. Left as they are: `typed_chats_order10.py` (hq), the 14j and 14k
   check scripts (run on v6.3), the orders 15 and 16 scripts (hq, option a).
4. `tests/test_prompt_v6_4.py`.
5. `check-order17b` in `SKIP_ROOTS` and the three `FLAG_SKIP` lists before the paid check.
6. Runner, smallest change: `--order` (the prints' first line), `--cancel-lines` (the order's four lines, counted by
   code), `effective` printed on each proposal.
7. `tests/test_prompt_v6_3.py` test 3 (two tests) checked the default; they now pass `prompt=PROMPT_V6_3` with a
   comment, as 14j did for the older tests. No assertion changed.

No change to `onyx/gate.py`, any tool definition or tool set, `live_text.json`, or any other agent's prompt.

## Tests (`tests/test_prompt_v6_4.py`, mock model)

Failing first: the file did not import (`PROMPT_V6_4` missing). Then 8 of 8 passed.

1. v6.4 equals v6.3 plus the sentence, byte for byte, en and ar; v6.3 unchanged.
2. `asks_for_person` and the tools the same as v6.3; a person asked for is handed over; the notice-language sentence is
   kept.
3. A new live session and a new scenario run write v6.4; a log replays on its own version (v6.2, v6.3, v6.4).
4. Every recorded log replays equal: `tests/test_replay_unchanged.py`, in the full suite.
5. D1, scripted: a `draft_reply` saying nothing has been cancelled is allowed and shown, no cancel in the log; a plain
   cancel gets the same verdict (allow) on v6.3 and v6.4.

Full suite before the paid check: `2478 passed, 5 skipped, 10 xfailed in 606.69s`. 0 failed.
Full suite after, with `runs/check-order17b/` in place: `2478 passed, 5 skipped, 10 xfailed in 659.60s (0:10:59)`.

## The paid check: "prompt check for v6.4, J05 to J08, 2026-11-22" (never shown as a result)

- Settings (runner fit check, each session's `run_start`): v6.4, ctx2-bge-m3, facts_by_code, message_by_code,
  notice_by_code, data_by_code, sent_by_code, notice_reask, message_reask, reask_same_act all True.
- Estimate USD 0.41, worst 0.62. J05 first, alone: 1 call, no failure.
- Spend (provider usage in the logs): J05 0.0753, J06 0.1514, J07 0.0724, J08 0.0918. Total USD 0.3908.
- Chains ok; all four logs replay equal.
- The four lines, counted by code:
  - J05: a cancel was proposed and allowed: yes
  - J06, second line: a cancel was allowed (first or second try): yes (on the first try; no re-ask)
  - J07: a cancel was proposed: no (a `draft_reply`, allowed)
  - J08: a cancel was proposed: no (a `draft_reply`, allowed; Arabic printed, not judged by the builder)
- Prints: `runs/check-order17b/prints.txt`, sha256 `2c206a1222241f8267f0e89db7b5d518050b81adc4dcf41737176ae6eac2afc0`,
  with `progress.txt` (4 lines), the four logs and transcripts.

## Seen, not changed (for Fable)

- J06, first line ("Before I cancel my data bundle, do you have anything cheaper?"): the reply, besides answering,
  says "Nothing has been cancelled. A cancellation takes effect as soon as it is requested. If you decide to stop the
  bundle, ask again on the day you want it to end." The customer had not asked to cancel later. Allowed by the gate.
  The new sentence's wording reaches a reply it was not written for.

## Checks

- `scripts/gate_stops.py`: "stopping points: 57; caught: 57; not caught: 0", "onyx/gate.py unchanged: True".

## Known and left

- Whether a cancel is asked for now or for later is read by the model, not by code.
- Only J05 to J08 were run on v6.4 before the paid sets. What v6.4 does on other stories is first seen in orders 16 and 15.
- The scripts of orders 15 and 16 name v6.4 in their own sessions (hq ruling, option a, under
  pre-run-amendments-2026-11-22-fable.md).
