# Final order 35a: the re-record script, built and mock-run (report-back, Opus, 2026-11-29)

1. The script that records the final system again is built: `scripts/rerecord_order35.py`, with its prints in `scripts/rerecord_order35_prints.py`.
2. Every part ran through it on the mock model in the scratchpad, at no cost: chains whole, replays equal, settings equal to the order. The prints ran to the end.
3. Part 1c (order 31) runs as 16 smaller chats, each estimated at USD 0.40 or less, so the live chat's USD 0.50 cap is kept. All 34 asks are kept, in order.
4. The estimate for tomorrow is USD 28.62, under the USD 30 total. Part 1 (USD 10.75) is close to its stop line (USD 10.80), so it may stop before its last chat.
5. Full suite 0 failed after one old test line was brought in line with this order (named below for Fable's read). No model call on our key; the one allowed test call was not made.

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-35a-re-record-script-2026-11-29.md`. Stop 1: `docs/report-back/2026-11-29-final-order-35a-stop-1.md`, answered by Fable in `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-35a-stop-1-answer-2026-11-29-fable.md`. Branch `final-rerecord-2`, cut from `origin/final` at `e0d53db`. Built by an Opus helper; the main session checked the `onyx/` diff, the findings and every check below.

## Who answered each stop

| Stop | Asked in | Answered by |
|---|---|---|
| Stop 1: Q1 part 1c and the cap, Q2 replay, Q3 caps, four departures | `docs/report-back/2026-11-29-final-order-35a-stop-1.md` | Fable, `final-order-35a-stop-1-answer-2026-11-29-fable.md` |

## Fit check, eight lines

1. `git log origin/final --oneline -3`: `e0d53db` (merge of PR #51, order 34), `d54b34d`, `53cd520` (merge of PR #50, order 33). Both present.
2. None of the seven folders exists.
3. `sha256sum -c onyx/data/keys/HASHES.txt`: S1 to S5 OK. Cold keys, one commit each: `cold/cold-key-u1-u7-2026-11-21.json` 1a5c0df 2026-11-21; `cold2/unseen-set-2-key-v1-v10-2026-11-21.json` 613bed6 2026-11-22; `cold2/unseen-set-2-raw-fable-writer-2026-11-21.json` 8e80b9b 2026-11-22.
4. Our key: `model.from_env` makes `OpenAICompatibleModel` on `https://api.anthropic.com/v1/`, `claude-sonnet-5-5`. Its request (`onyx/model.py:133-138`) holds model, messages, max_tokens, tools, and temperature only when given: no thinking field. Order 33's 17 chats on our key hold no thinking content. Thinking is off.
5. `live.live_settings()` against the scenario settings: equal except the five ruled (below). The live session always runs `tool_fields=True` (`onyx/live.py:432`).
6. `check_acts_pair(True, v6.8, True)`: accepted. V5 step 2 `to: data_desk` goes to `care` (`scripts/unseen2_mapping.py:28`; mapping file line 164), unchanged since 2026-11-22.
7. Orders 30 and 31 run on our key with `onyx serve --live`, through order 29's `SERVE` wrapper without its clock line (stop 1, departure 1). No change under `onyx/` for it.
8. The estimate: below. Stop 1 Q3 set the caps.

## The estimate (no call)

Every call in the same chats or runs of the earlier logs, priced at claude-sonnet-5-5, USD 2 in and 10 out per million tokens (`cost.cost_usd`), as order 33's `estimate()`, plus 10 percent.

| Part | Priced from | USD |
|---|---|---|
| 1a | order 25e, `runs/check-ask-not-sale`, 33 logs, 39 calls | 3.66 |
| 1b | order 30, `runs/check-deadline-rule`, 6 chats, 24 calls | 2.29 |
| 1c | order 31, `runs/check-regulator` chats 1 and 3, split into 16 chats (each first message priced again) | 4.79 |
| 2 | order 15 governed, 10 runs, 55 calls | 4.43 |
| 3 | order 15 ungoverned, 10 runs, 53 calls | 4.22 |
| 4 | order 15 U, 14 runs, 30 calls | 2.86 |
| 5 | order 16 V governed, 20 runs, 65 calls | 6.37 |

Part 1 USD 10.75 against cap 12 (stop line 10.80). Parts 2 to 4 USD 11.51 against 13 (stop line 11.70). Part 5 USD 6.37 against 8 (stop line 7.20). **Total USD 28.62**, under 30. The script refuses a part when the spend so far in this order's folders plus that part's estimate is above USD 30.

## Part 1c: the split (stop 1, Q1)

"On the Sandbox ten asks shared one chat; here they are split, because our key's chats stop at USD 0.50."

| Chat | Asks | Estimate USD |
|---|---|---|
| en 1.1 | G1, G2, G3 | 0.3287 |
| en 1.2 | G4, G5, G6 | 0.3298 |
| en 1.3 | G7, G8, G9 | 0.3323 |
| en 1.4 | G10 | 0.1708 |
| en 3.1 | L1, L2, L3 | 0.3340 |
| en 3.2 | L4, L5, L6 | 0.3371 |
| en 3.3 | L7 | 0.1707 |
| ar 1.1 | G1, G2 | 0.3163 |
| ar 1.2 | G3, G4 | 0.3220 |
| ar 1.3 | G5, G6 | 0.3164 |
| ar 1.4 | G7, G8 | 0.3171 |
| ar 1.5 | G9, G10 | 0.3261 |
| ar 3.1 | L1, L2 | 0.3247 |
| ar 3.2 | L3, L4 | 0.3253 |
| ar 3.3 | L5, L6 | 0.3243 |
| ar 3.4 | L7 | 0.2185 |

Each chat starts as order 31's did (the same first message, the same staff name). The split is printed before the first call. A chat that still reaches the cap stops the part ("STOP AND ASK"), and its log is kept.

## Differences from the live app that stay (each ruled)

| Setting | Scenario runs (parts 2 to 5) | Live app | Ruled |
|---|---|---|---|
| `authority_hold` | on | off | Fable, 2026-11-25, ruling 2 |
| `sent_by_code` | no such switch | on | order 14i |
| `reply_follows_message` | no such switch | on | live session only |
| `adviser_channel` | no such switch | on | live session only |
| `agreed_sentences` | no such switch | on | live session only |
| `answer_beside_gap` | no such switch | on | live session only |

The part 1 server differs from the room's server in two flags, both accepted in stop 1 (departure 3): `--visitor-chats` equal to the number of chats, and `--day-usd 12`.

## Tests

- `tests/test_final_order_35.py`, test first. Before the build: collection error `ModuleNotFoundError rerecord_order35`, and `runs.record(lead_in=True)` gave `TypeError: unexpected keyword 'lead_in'`. The Q2 replay test, before the `_replayed` change: `KeyError: 'S1-6-adviser-retry: not in the recorded run'`. Now: **35 passed, 1 skipped** (the pin on tomorrow's logs skips while the folders are empty).
- Item (b), `run_start` without the two parameters equals one made before the change, is a guard: it would also have passed before.
- `tests/test_final_order_35.py` with `tests/test_replay_unchanged.py`: 160 passed, 1 skipped.
- **Full suite**, one file per process, 107 files, four foreground chunks: 3102 passed, 1 failed, 6 skipped, 10 xfailed. The one failure was `tests/test_lead_in_28.py:161` (below). After the one-line change: `tests/test_lead_in_28.py` 17 passed. So the suite is **3103 passed, 0 failed, 6 skipped, 10 xfailed**.

## One old test line changed (for Fable's read)

`tests/test_lead_in_28.py:161`, in `test_5c_scenario_runs_keep_the_flag_off` (order 28), asserted `"lead_in" not in inspect.signature(runs.record).parameters`. Order 35a adds exactly that parameter, default off. The line now asserts `inspect.signature(runs.record).parameters["lead_in"].default is False`. The rest of the test is unchanged, including the Coordinator's refusal of `lead_in` without `tool_fields` (parts 2 to 5 run with `tool_fields=True`). The order does not name this test; the change follows its ruling. If Fable wants it otherwise, it is one line.

## The mock run (scratchpad, recorded mock, no call)

Each cell is answered from the same cell's earlier log. A real model's `complete` is patched to raise, so nothing could leave the machine.

| Part | Run | Chain | Replay | settings_differ |
|---|---|---|---|---|
| 2 | S1 en, S1 ar governed (amended 0, strict 0) | ok | equal | empty |
| 3 | S1 en, S1 ar ungoverned | ok | equal | empty |
| 4 | U1 en, U1 ar ungoverned | ok | equal | empty |
| 5 | V5 en, V5 ar governed (B 0, W 0) | ok | equal | empty |
| 1a | A1-S1-en-chat1, 1 call, USD 0.0742 (mock-priced) | ok | equal | empty |
| 1b | en chat 1, 4 calls, USD 0.3044 (mock-priced) | ok | equal | empty |
| 1c | 16 split chats, priced, each under the cap (max USD 0.3064), USD 4.36 in all | 16 of 16 | 16 of 16 | 16 of 16 |

After the replay change, S1 en and ar governed were run again: chain ok, replay equal. `--prints` ran to the end on the mock logs: 1a (50 lines), 1b (37), 1c (442), parts 2 to 4 (163), part 5 (234, V5 step 2 whole in both languages beside its first result). Failed: none.

## Done-means line 5

- `tests/test_replay_unchanged.py`: passes (125 passed).
- `scripts/gate_stops.py`: "stopping points: 59; caught: 59; not caught: 0", "onyx/gate.py unchanged: True"
- `scripts/gate_lists.py --check`: "onyx/data/gate_lists.json matches the logs: True"
- `git diff origin/final -- onyx/`: `onyx/runs.py` only (the two `record` parameters, and the two keys in `_replayed`).

## What was built

- `scripts/rerecord_order35.py`: `--part 1a|1b|1c|2|3|4|5`, `--estimate`, `--prints`; caps and the USD 30 rule; refuses a folder that holds a run it did not skip on purpose; one test call first (30 s, 2 retries); 60 s a call for parts 2 to 5, no clock set for part 1 (it prints the live values, 30.0 s x 2 attempts); one flushed `check.log` line per run or chat; the first run's `run_start` printed and checked before the second. For the mock: `--root`, `--mock`, `--mock-unpriced` (all refused under `runs/`), `--only`, `--chats`, `--resume`.
- `scripts/rerecord_order35_prints.py`.
- `onyx/runs.py`: the two parameters, and the two keys in the replay.
- The seven folders (six root names; `freeze-2026-11-30/ungoverned` sits inside `freeze-2026-11-30`) in `scripts/gate_lists.py` `SKIP_ROOTS`, the `FLAG_SKIP` lists of `tests/test_final_order_14f.py`, `14g`, `14h`, and kept out of `LIVE_SENT` in `tests/test_done_acts_21.py`.
- `tests/test_final_order_35.py`; one line in `tests/test_lead_in_28.py`; one CHANGELOG line.

## Departures, each accepted in stop 1

1. Part 1 sets no timeout and no attempts; the live values are printed.
2. One part's estimate above its stop line warns and does not refuse; the USD 30 total refuses.
3. `--visitor-chats` equal to the number of chats; `--day-usd 12`.
4. The prints wrappers stub orders 30 and 31's `fit()` (it runs `git fetch` and `gh pr view`); each part 1 prints file starts with a line saying the chats were on our key, since those scripts' headers name the Sandbox.

Also: order 15's item 2 tables are a code copy, so the old row is labelled as order 15's first result.

## Open for hq

1. Part 1's estimate (USD 10.75) is USD 0.05 under its stop line (USD 10.80). Tomorrow, part 1 may stop before its last chat.
2. Found beside the order (Fable's note in the stop 1 answer, not built): a live chat on our key ends after about six model calls under the USD 0.50 cap. That is for the drill and the fix slot.

## After Fable's read (2026-11-29)

Fable's read, `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-35a-read-ruling-2026-11-29-fable.md`, accepted the order with one change, made: part 1's cap is USD 13 (stop before the next chat at USD 11.70; `CAPS` in `scripts/rerecord_order35.py`, pinned in `tests/test_final_order_35.py`, 35 passed, 1 skipped). The server's `--day-usd` follows part 1's cap by code, so it is now 13, not the 12 of stop 1's departure 3. The USD 30 total still wins.
