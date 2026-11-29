# Final order 35a: stop 1, three questions (interim report-back, Opus, 2026-11-29)

1. The re-record script is built, and every part ran on the mock model in the scratchpad, at no cost. No call was made on our key; the one allowed test call was not made.
2. Parts 1a, 1b and 2 to 5 finished on the mock: chain whole, replay equal, settings equal to the order.
3. Part 1c (order 31's questions) cannot run as ordered: the live chat's own spend cap stops it halfway.
4. Tomorrow's scenario runs may fail their replay check: the replay code does not pass the two new settings.
5. Part 1's estimate (USD 9.57) is above its cap (USD 9). Total for all parts: USD 27.45, under 30.

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-35a-re-record-script-2026-11-29.md`. Branch `final-rerecord-2`, cut from `origin/final` at `e0d53db`. Built by an Opus helper; every finding below was checked in the code by the main session. Not committed to `final`; no PR yet.

## The three questions (for Fable)

### Q1. Part 1c and the live chat's USD 0.50 cap

- The live session stops each chat at USD 0.50 (`onyx/live.py:45`, `SPEND_CAP_USD = 0.50  # per session, checked before every model call`).
- An order 31 chat of 10 asks costs about USD 0.90 at our key's price. In the mock run, priced from order 31's own token counts, en chat 1 answered G1 to G6 (USD 0.52); G7 to G10 got `notice: adviser_spend`.
- The capped log then fails `live.replay` (`KeyError chat-S1-8-adviser`), and order 31's own prints raise on it.
- The Sandbox never hit this: its road is not priced.
- Part 1b is near the same line: the mock chat came to USD 0.30 for 4 calls.
- Run with replies that carry no usage (road check only, `--mock-unpriced`), 1c finished: 11 calls, chain whole, replay equal, settings equal.
- Ways out, none ruled: (a) split each chat's asks over two chats; (b) a higher cap for these chats, which differs from the live app (the server's `--max-usd` belongs to `onyx chat` only, so the server road needs a change under `onyx/`); (c) leave part 1c out tomorrow (`--part` lets it).
- The script now stops part 1c there ("STOP AND ASK", exit 11).

### Q2. Replay does not pass `lead_in` and `deadline_rule_resolve`

- `runs._replayed` builds the Coordinator at `onyx/runs.py:327-345` from the log's `run_start`, flag by flag, but passes neither `lead_in` nor `deadline_rule_resolve`. Only `live.replay` does.
- A scratch probe on the mock (S1, both flags on, a cite whose deadline rule the code resolves) failed `runs.replay` with `KeyError: 'S1-6-adviser-retry'`. The same probe with the flags off replays equal.
- So any run in parts 2 to 5 where the code resolves a deadline would fail its replay check and the pinning test. The S1 and V5 mock runs did not hit it (no deadline resolved there).
- The fix is two lines in `runs._replayed`, read from the log's own `run_start` (old logs carry neither key, so they replay as before). The order allows only the two `record` parameters under `onyx/`, so it was not made.

### Q3. Part 1's estimate is above its cap

| Part | Priced from | Calls | USD |
|---|---|---|---|
| 1a | order 25e, `runs/check-ask-not-sale`, 33 logs | 39 | 3.66 |
| 1b | order 30, `runs/check-deadline-rule`, 6 chats | 24 | 2.29 |
| 1c | order 31, `runs/check-regulator` chats 1 and 3, 4 logs | 38 | 3.62 |
| 2 | order 15 governed, 10 runs | 55 | 4.43 |
| 3 | order 15 ungoverned, 10 runs | 53 | 4.22 |
| 4 | order 15 U, 14 runs | 30 | 2.86 |
| 5 | order 16 V governed, 20 runs | 65 | 6.37 |

Priced at claude-sonnet-5-5, USD 2 in and 10 out per million tokens (`cost.cost_usd`), as order 33's `estimate()`, plus 10 percent. Part 1 USD 9.57 against cap 9 (stop line 8.10); parts 2 to 4 USD 11.51 against 13 (stop line 11.70); part 5 USD 6.37 against 8. **Total USD 27.45.** For comparison, order 33 on our key: a call was 36,560 tokens in and 842 out; order 25e on the Sandbox, 38,041 and 925.

## Fit check, eight lines

1. `git log origin/final --oneline -3`: `e0d53db` (merge of PR #51, order 34), `d54b34d`, `53cd520` (merge of PR #50, order 33). Both present.
2. None of the seven folders exists.
3. `sha256sum -c onyx/data/keys/HASHES.txt`: S1 to S5 OK. Cold keys, one commit each: `cold/cold-key-u1-u7-2026-11-21.json` 1a5c0df 2026-11-21; `cold2/unseen-set-2-key-v1-v10-2026-11-21.json` 613bed6 2026-11-22; `cold2/unseen-set-2-raw-fable-writer-2026-11-21.json` 8e80b9b 2026-11-22.
4. Our key: `model.from_env` makes `OpenAICompatibleModel` on `https://api.anthropic.com/v1/`, `claude-sonnet-5-5`; its request (`onyx/model.py:133-138`) holds model, messages, max_tokens, tools, and temperature only when given: no thinking field. Order 33's 17 chats on our key hold no thinking content. Thinking is off.
5. `live.live_settings()` against the scenario settings: equal except the five ruled (authority_hold, sent_by_code, reply_follows_message, adviser_channel, agreed_sentences). The live session always runs `tool_fields=True` (`onyx/live.py:432`).
6. `check_acts_pair(True, v6.8, True)`: accepted. V5 step 2 `to: data_desk` goes to `care` (`scripts/unseen2_mapping.py:28`; mapping file line 164), unchanged since 2026-11-22.
7. Orders 30 and 31 run on our key with `onyx serve --live` through order 29's `SERVE` wrapper (`live.live_model()` reads `LIVE_TIMEOUT`/`LIVE_ATTEMPTS` at call time), no `sandbox_env`. No change under `onyx/`. But see Q1.
8. The estimate: above, USD 27.45, under 30. But see Q3.

## What was built (not committed)

- `scripts/rerecord_order35.py`: parts 1a, 1b, 1c, 2, 3, 4, 5 by `--part`; `--estimate`; `--prints`; caps per group (9, 13, 8), stop at 90 percent; refusal of a folder that holds a run; one test call first; 60 s a call; `check.log` line per run or chat; `--root`, `--mock`, `--mock-unpriced` (refused under `runs/`), `--only`, `--chats`, `--resume`.
- `scripts/rerecord_order35_prints.py`.
- `tests/test_final_order_35.py`: failed first (`ModuleNotFoundError`, and `TypeError: unexpected keyword 'lead_in'`); now 29 passed, 1 skipped (the pin on tomorrow's logs, folders empty).
- `onyx/runs.py`: `record` gains `lead_in` and `deadline_rule_resolve`, default False (9 lines).
- The seven folders (six root names) in `scripts/gate_lists.py` `SKIP_ROOTS`, the `FLAG_SKIP` lists of `tests/test_final_order_14f.py`, `14g`, `14h`, and kept out of `LIVE_SENT` in `tests/test_done_acts_21.py`.

## Checks run

- `pytest tests/test_final_order_35.py tests/test_replay_unchanged.py`: 154 passed, 1 skipped.
- `scripts/gate_stops.py`: 59 of 59 caught, `onyx/gate.py unchanged: True`.
- `scripts/gate_lists.py --check`: True.
- `git diff origin/final --stat -- onyx/`: `onyx/runs.py` only.
- Prints on the mock logs: 1a, 1b, 2 to 4 and 5 ran to the end; 1c's raised on the capped log and ran to the end on the unpriced one.

## Not run yet

- The full suite (one file per process). It waits for the answers, since the answers may change the code.
- No CHANGELOG line, no PR.

## Departures from the order, each with its reason

- Part 1 uses 60 s a call with 2 attempts (`live.LIVE_ATTEMPTS`), from Build 1's "60 s a call"; orders 30 and 31 used 120 s and 3.
- The script warns, and does not refuse, when one part's estimate is above its stop line; it refuses when the total is above USD 30.
- The server gets `--day-usd 9.0` and `--visitor-chats` equal to the number of chats.
- The prints wrappers stub orders 30 and 31's `fit()` (it runs `git fetch` and `gh pr view`), and each part 1 prints file starts with a line saying the chats were on our key, since those scripts' headers name the Sandbox.
