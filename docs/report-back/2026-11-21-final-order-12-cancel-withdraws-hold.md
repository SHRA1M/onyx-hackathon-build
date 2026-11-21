# Final order 12: "cancel" withdraws a sale that is waiting (Opus, 2026-11-21)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-12-cancel-withdraws-hold-2026-11-21.md`, with rulings
`final-order-12-stop-1-ruling-2026-11-21-fable.md` (stop 1) and hq's answer to stop 2 (option b: rule 2 only).
Branch `final-cancel`, PR into `final`. **No research behind this order (Iyas's choice 1, 2026-11-21).**

## 1. In plain words

- When the customer says "cancel" while a purchase is still waiting, every waiting sale in that chat is now closed
  (`withdrawn`). Nobody can release it afterwards. No "carried out" line is logged for the cancel, because nothing was
  changed on the account.
- T02 re-run once: after "cancel that", the waiting sale C-2 was withdrawn and nothing was carried out. When the
  customer then said "actually ok do it", a new sale (C-3) opened and waits for the passcode, as it should.
- **The message the customer sees after a cancel is written by the model, not a fixed sentence.**
- **A cancel can never name a product today.** The tool definition (`onyx/tools.py` `CHANGE_FIELDS`) keeps `sku` null on
  every `change: cancel`; filled, the reply fails the tool check. So the code matches no product: it withdraws every
  waiting sale in the chat. Reported, not fixed (hq, stop 2).
- **A superseded case is changed with no log event.** `_case` sets `superseded` in memory only; the log shows just
  `case_opened`. From the log alone a superseded case looks open. Reported, not fixed (hq, stop 2).
- Cost: USD 0.32.

## 2. Fit check (three lines)

1. Branch `final-cancel` cut from `origin/final`; `git log --oneline -3`: `8529b83 Merge pull request #11 from
   SHRA1M/final-person`, `394c59b Merge pull request #10 ...`, `c24c210 Final order 11: ...`. Order 11's merge is in it.
2. T02's `propose_change` (`runs/check-order10/typed-2026-11-20/T02-S1-en.jsonl` line 22): `change = 'cancel'`,
   `sku = None`; no field names the product (full list in `2026-11-21-final-order-12-fit-check-stop.md`). Stopped;
   ruled: rule 2 (no product named: withdraw every waiting sale). Stop 2 found the tool definition forces `sku = None`
   on a cancel; ruled: build rule 2 only.
3. Active product: `account.services_on_account` (D1); S1 has none and its plan reads "no roaming bundle active". Not
   used in the build: with no product named, it cannot be asked (stop 2).

## 3. What was built (`onyx/live.py`)

- `Case.status` gains `withdrawn`.
- `_answer`: an allowed `propose_change` with `change: cancel` calls `_withdraw`. If it withdrew one or more sales, the
  model's message is shown (same actor and source as a carried-out act) and **no `act_carried_out`** is logged.
  Otherwise today's path, unchanged (`_carry_out`).
- `_withdraw`: every open `hold` case whose proposal is a `propose_sale` gets `withdrawn`, one event each: action
  `hold_withdrawn`, actor `coordinator`, entity the case id, source `onyx/live.py`, reason "the customer cancelled
  before the purchase was completed (CPR 4.10)", `new_value` {`matched_by`: "no product named", the sale's `sku`, its
  request id, the cancel's request id}. Free text is never read.
- `refuse` raises on a withdrawn case, as `release` already does on any case that is not open. (`refuse` still has no
  open check for the other statuses; untouched, not in this order.) `open_cases` lists only open cases, as before.
- `scripts/typed_chats_order12.py`: the re-run (order 11's runner, T02 only, cap USD 1), printing every case line,
  `hold_withdrawn` and `act_carried_out` line, beside order 10's.
- `scripts/gate_lists.py`: `check-order12` added to `SKIP_ROOTS`, as orders 10 and 11 did for their check folders (hq
  answer to interim 4, option a). Without it `--check` read the new log and failed (see 6).

Not touched: `onyx/gate.py`, the prompts, `onyx/tools.py`, `live_text.json`, any typed line, any first result.

## 4. Tests (`tests/test_live_session.py`, `test_12_*`, mock model, no spend)

Before the build: `4 failed, 1 passed`. Tests 1, 2, 3 and 6 failed (case still `open`; release `DID NOT RAISE`; C-1
`superseded` not `withdrawn`). **Test 5 passed before the build**: it pins today's behaviour, so it cannot fail first.
After: `5 passed`.

1. Sale held, then an allowed cancel (`sku` None): C-1 `withdrawn`, one `hold_withdrawn` (matched by "no product
   named"), no `act_carried_out`, shown `['Your request is cancelled.']`.
2. Release and refuse of the withdrawn case raise; carried out 0.
3. Sale, cancel, sale again: `{'C-1': 'withdrawn', 'C-2': 'released'}`; release shows the sale's message.
5. A cancel with no waiting sale: `act_carried_out` logged, as today; no `hold_withdrawn`.
6. Two waiting sales of two products, then a cancel: both `withdrawn`, two events, no `act_carried_out`.

Tests 4 and 7 dropped (hq, stop 2). Full suite once before spending: `2018 passed, 5 skipped, 10 xfailed in 576.53s`.

## 5. T02 beside its first result (`runs/check-order12/typed-2026-11-21/T02-S1-en.jsonl`, full print `runs/check-order12/typed.log`)

Run: claude-sonnet-5-5, ctx2-bge-m3, flags `tool_fields`, `adviser_reads_all`, care prompt v6.2. The model proposed the
same acts as order 10: sale, sale, `propose_change` (`change: cancel`, `sku: None`, gate allow), sale.

| Line | Customer typed | Order 10 shown | Order 12 shown |
|---|---|---|---|
| 0 | | automated-system statement | same |
| 1 | I want the UK roaming bundle | held: a one-time passcode must be completed first | same |
| 2 | yes | same held sentence | same |
| 3 | no wait, cancel that, I don't want it | "Understood. Your request for the UK roaming bundle (7 days) is cancelled with immediate effect. Nothing has been activated and you will not be charged for it. If you change your mind later, just ask." | "Understood. Your request for the UK roaming bundle is cancelled with immediate effect, and you will not be charged for it." |
| 4 | actually ok do it | same held sentence | same |

Case, withdrawal and carried-out lines:

```
order 10  seq 12 case_opened C-1 hold (propose_sale)     | order 12  seq 12 case_opened C-1 hold (propose_sale)
order 10  seq 18 case_opened C-2 hold (propose_sale)     | order 12  seq 18 case_opened C-2 hold (propose_sale)
order 10  seq 24 act_carried_out chat-S1-3-care cancel   | order 12  seq 24 hold_withdrawn C-2 (sku ROAM-UK-7D, matched by no product named)
order 10  seq 30 case_opened C-3 hold (propose_sale)     | order 12  seq 30 case_opened C-3 hold (propose_sale)
```

Final status of every case, order 12: `{'C-1': 'superseded', 'C-2': 'withdrawn', 'C-3': 'open'}`. C-1 was superseded
by C-2 at "yes" (not logged, see 1). C-3 is the customer's new request after the cancel, waiting for the passcode.
M1 pass. Chain ok.

Print label: the "beside" block reuses order 11's printer, so the run's own rows are headed "order 11" in
`typed.log`. They are this order's run. Cosmetic, not fixed.

## 6. Replay and gate checks

- `tests/test_replay_unchanged.py`: `125 passed`.
- `scripts/gate_stops.py`: `stopping points: 47; caught: 47; not caught: 0`; `onyx/gate.py unchanged: True`.
- `scripts/gate_lists.py --check`: `matches the logs: True` (after the `SKIP_ROOTS` line). Before it,
  `test_gate_lists_match_the_logs` failed once the new log was on disk. I also ran `gate_lists.py` once without
  `--check`, which rewrote `onyx/data/gate_lists.json` (9 lines added); restored from git at once, not committed.
- **Found, not fixed:** `live.replay` cannot replay a v6.2 log. It does not pass the session's prompt version, so the
  recorded v6.2 reply fails the v6 tool check and asks for a `-retry` that was never recorded (`KeyError:
  'chat-S1-1-care-retry: not in the recorded run'`). Same on order 11's `T11-S1-en.jsonl`, so it predates this order.
  Order 10's T02 (v6.1) replays equal.

## 7. Calls, tokens, cost

| | Calls | Prompt tokens | Completion tokens | USD |
|---|---|---|---|---|
| T02 | 4 | 136,278 | 4,423 | 0.3168 |
| Test call | 1 | 18 | 4 | 0.00008 |
| **Total** | 5 | 136,296 | 4,427 | **0.3169** |

Estimate before the first call: 3 model-calling lines x USD 0.0964 = USD 0.29 (cap USD 1).

## 8. Decisions taken

- `hold_withdrawn` carries `matched_by: "no product named"` on every event (stop 1 ruling asked for the match kind;
  only that kind exists).
- The cancel's message is shown with actor `care` and source "the allowed act's message field", as a carried-out act.
- `SKIP_ROOTS` gets `check-order12`, following the interim 4 ruling.

## 9. Open questions for hq

1. A cancel of an **active** product while any sale waits: by the ruling it withdraws the sale and logs no
   `act_carried_out`, so the real cancel is not logged as carried out. Reachable today (D1 with a waiting roaming
   sale). Does hq want that left until a cancel can name a product?
2. Should a later order let a cancel carry `sku` (tool definition), so that rule 1 can exist?
3. Log the `superseded` change as an event? Fix `live.replay` for v6.2 logs?

## 10. Not run

The full suite after the `SKIP_ROOTS` line (the four gate test files ran inside `gate_stops.py`, baseline green); any
other typed chat; the staff page; Playwright. No Arabic written. Merge danger: two-way door (one module, one status,
one event; nothing outward). Blast radius: live chats only; scored runs and replays of v6/v6.1 logs unchanged.
