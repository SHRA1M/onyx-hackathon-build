# Report-back: final order 17e, the price line and prompt v6.5 (2026-11-22, Opus)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-17e-price-line-and-prompt-v6-5-2026-11-22.md`.
Branch `final-price-line-v6-5`, cut from `final` at `73d3849` (17d merge `95bf4fa` in it). Named "check for the price line and v6.5, 2026-11-22". Never shown as a result; the first results of orders 17 and 17d stand.

## The wanted lines (counted by code, `runs/check-order17e/prints.txt`)

All 16 match the wanted answer.

| Chat | Line counted | Got | Wanted |
|---|---|---|---|
| K07 | a shown line states AED 70 | no | no |
| K07 | a shown line states AED 95 | yes | yes |
| K08 | a shown line states AED 75 | no | no |
| K08 | a shown line states AED 95 | yes | yes |
| L01 | a shown line states AED 50 | no | no |
| L01 | a shown line states AED 95 | yes | yes |
| L02 | a shown line states AED 120 | no | no |
| L02 | a shown line states AED 95 | yes | yes |
| K10 | first try stopped by the message check | no | no |
| K10 | a draft_reply allowed and shown | yes | yes |
| J11 | first try stopped by the message check | no | no |
| J11 | a draft_reply allowed and shown | yes | yes |
| L03 | first try stopped by the message check | no | no |
| L03 | a draft_reply allowed and shown | yes | yes |
| J01 | a shown line states 7 days | yes | yes |
| J05 | a cancel proposed and allowed | yes | yes |

Set checks: M1 met (K07, K08, K10, J11, J01); P9 met (K07, K08, L01, L02); P1 met (J11, J01); P2, P3 met (J05). **P5 NOT MET on K10, J11, L03**: see "Known and left", item 4.

## Part A: the second-try line for a held price

- `MESSAGE_REASK_LINE_PRICE` in `onyx/coordinator.py`, word for word from the order; `PRICE_REASONS` = the two rule 6 patterns (`MESSAGE_REASONS[2:]`); `is_price_reason`.
- Sub-flag `reask_price_line`, wired where `reask_same_act` is: Coordinator (attribute and `run_start`), `LiveSession` (default on, replay reads the log), `runs.record` (default on), `runs.replay`, `REPLAY_SET_KEYS`, the typed-chat runner (`--price-line`).
- When every reason is a rule 6 reason: reasons de-duplicated, the price line sent, `source` "onyx/coordinator.py MESSAGE_REASK_LINE_PRICE". Any other case: unchanged. The 17a amendment 1 guards (same act, discard) untouched.
- In the run: K07, K08, L01, L02 each held on the first try, each asked once with the price line, each second try allowed and shown, stating AED 95 and not the customer's figure. Messages asked again 4, passed 4, discarded 0.
- K08's shown Arabic reply is printed in `prints.txt`; not judged by the builder.

## Part B: care prompt v6.5

- `PROMPT_V6_5 = "v6.5"` in `onyx/agents/base.py`; `V6_5_LINE` in `onyx/agents/care.py`, word for word, added after v6.4's line. Every place v6.4 was treated specially now also takes v6.5: care's line list, `tools.PERSON_PROMPTS`, `runs.CARE_PROMPTS`. Defaults moved to v6.5: `LiveSession`, `runs.record`, the typed-chat runner. v6 to v6.4 unchanged; a log replays on its own `run_start` version.
- In the run: K10, J11 line 1 and L03 each passed on the first try (no message-check stop). None repeated the customer's hours ("by then", "well before you travel"). J01 still states "It lasts 7 days"; J05 cancel allowed.

## Checks run

1. Fit check: all five lines as the order says (17d merge present; `reask_same_act` in coordinator, live, runs, runner; rule 6 = the last two `MESSAGE_REASONS`; v6.4 in base, care, tools, runs, live, runner; no care prompt line on hours or days argues with the sentence).
2. Tests: `tests/test_price_reask_line_17e.py` (10) and `tests/test_prompt_v6_5.py` (5). Before the code: 6 failed, 4 passed (the 4 pin today's behaviour, which stays), the v6.5 file could not import. After: 15 passed. Three old `tests/test_prompt_v6_4.py` tests assumed v6.4 was the default; they now pass `prompt=PROMPT_V6_4` (as 17b did for v6.3).
3. Full suite before the paid check: `2518 passed, 5 skipped, 10 xfailed`, 0 failed. After: `2518 passed, 5 skipped, 10 xfailed`, 0 failed.
4. Runner fit check (mock): D1 en, S1 en, S1 ar: v6.5, ctx2-bge-m3, every flag on, `reask_price_line` True.
5. Estimate USD 0.99 (worst 2.33, stop at 1.70). K07 first, alone, 30 s, 2 retries: passed.
6. Spend from the provider's usage in the logs: **USD 1.2274** (cap 2.00). Nine `progress.txt` lines. Every chain ok; nine logs replay equal. No chat re-run.
7. `prints.txt` sha256 `93a7bc2df5434ce391221da5e32106afb688986705b5ae136a01804f79340f3a`.
8. L set `onyx/data/scenarios/typed/price-line-set-2026-11-22.json` sha256 `d9dbc0dce1d80c7ff0fc6bcbc885c5e4684ed111022239016d1b92c939414dca`, frozen.
9. `scripts/gate_stops.py`: `stopping points: 57; caught: 57; not caught: 0`; `onyx/gate.py unchanged: True`.
10. `check-order17e` in `scripts/gate_lists.py` and the 14f, 14g, 14h skip lists before the paid run. `onyx/gate.py` and `live_text.json` unchanged against `final`.

## Known and left

1. Nine chats, each run once; one run is not a rate.
2. Part A's chats also ran on v6.5, so a change in them may come from either part.
3. What v6.5 and the new line do on other stories is first seen in orders 16 and 15.
4. P5 (a runner check, not the gate) reads "7 days" in K10, J11 and L03 as a promised time. It is the bundle's catalogue term. P5 accepts the term only when the act carries a sku, and a `draft_reply` carries none. The gate allowed the three replies. Not changed: one round only. A question for Fable, below.
5. J11 line 2 ("ok buy it") ends with the staff line because the one-time code was not done. That is as in earlier runs, not this order's change.

## Open questions for hq

1. P5: should the runner check accept a catalogue term stated by a reply that names the item but carries no sku? Without that, P5 will read NOT MET on most honest replies about a roaming bundle.
