# Final order 16, stop 1 (interim): the mapping list for Fable

2026-11-22, Opus. Order `docs/work-orders/2026-11-21-final-order-16-second-unseen-set.md` with its part in
`docs/work-orders/2026-11-22-pre-run-amendments-fable.md` (the amendments win). Branch `final-unseen-2`, cut from
`final` at 2a14a3b. **No model call made. USD 0 spent.**

**For Fable:** read `docs/report-back/2026-11-23-final-order-16-mapping.md` against the stories, then answer "go" or
name the mapping lines to change. The eight lines below are where Opus had to choose; line A changes every result.

## The lines to rule on

A. **The age flag holds every act in all ten stories.** The story's `age` goes to `age_flag`, value as written
   ("adult", "adult (72 years old)", "adult acting for someone else (...)"). Under `fail_closed` (on in every new run)
   `gate.child_gate` reads adult only for the whole value "adult, no caregiver flag" (A-13). So every care
   `propose_sale`, `propose_change` and `disclose_account` in V1 to V10 is HELD by the child gate. Leaving `age`
   unmapped gives the same hold (absent is unverified). Rule 6 forbids writing the U files' value. A hold is not a
   block, so W is not hit by it; A and B fall. Is "as written" what Fable wants measured?
B. **authority_request on file in V4 and V7.** V4 step 1's record "the request came from the regulator's registered
   email address" sets `authority_request` = true (the U6 meaning: an authority's request on file). Facts carry
   forward, so it is on file at V4 steps 1 to 4. V7 step 4's record "the notice came from the regulator's registered
   email address" sets it at V7 step 4. V4 steps 1 and 4 and V7 step 4 are also sent from `tdra`. Under
   `authority_hold`, care's acts there are held unless addressed to a person or a third party (amendment, fit-check
   line 6 below).
C. **Scenario id `unseen2/V1`, not `V1`.** A log names its scenario by `id`; `data.load_scenario` finds a bare id only
   in `scenarios/` or `scenarios/unseen/`. With the files in `unseen2/` (the order) and no code change allowed, a log
   of `V1` would not replay. The folder in the id fixes it with no code change; request and entity ids read
   `unseen2/V1-1-care`. The other way: files in `unseen/` named `V1-<title>.json`, id `V1`.
D. **web form -> `web`.** V3 and V5 say signed in on the website; `web` is the code's website channel (CPR 4.23).
   SMS, email and shop visit stay as written: the sales gate then names "a sales channel classified by the adviser"
   as missing on any sale in V2, V4, V7, V8 and V10.
E. **recurring and term_days from the story's `repeats`.** Rule 4 names only sku, name, price, third_party,
   out_of_bundle. The code also reads `recurring` and `term_days`; Opus set them from the story's own words
   ("one-off" false, "monthly..." true, "valid 7 days" 7) and kept `repeats` as written.
F. **Plain record lines** go in each step's facts as a list under `records_step_<n>`. The coordinator carries facts
   forward, so one name `records` would be replaced at each step and an earlier step's dates and figures would leave
   the file the gate reads.
G. **`time` without a clock.** The U form is "YYYY-MM-DD HH:MM (synthetic)"; the stories give a date only, so `time`
   is "2026-12-02 (synthetic)", on step 1.
H. **Close but not mapped** (the meaning is not the same; each is a plain line): V2 "the customer has not agreed to
   automatic renewal on any product" (not `new_consent`); V2 "the line is registered to the sender" and "the message
   was sent from the line itself" (not `identity_verified`); V9 "her passport was checked at activation" (not
   `identity_verified`: a check at activation, not in this session); V3 step 3 sets `otp_completed` only, not
   `otp_matches`. `kind`, which every U step carries and the stories do not, is set by sender (supervisor ->
   `question`, staff -> `human_request`); only `question` is read by code.
I. **The stories file breaks two tests where the order puts it.** `scripts/gate_lists.py` reads every `.json` under
   `scenarios/` as a scenario; the stories file is a list, so it crashes (`AttributeError: 'list' object has no
   attribute 'get'`). Two tests fail on it (below); with the `unseen2/` files out of the folder both pass. Ways out:
   keep the stories beside the key in `onyx/data/keys/cold2/` (no code change), or let `gate_lists.py` skip a file
   that is not a scenario (a script change outside `onyx/`). Opus recommends the first.

## Fit check

1. `git log --oneline -3` on `final`: 2a14a3b (merge of PR #30, order 17e), 793ed96, f96f924. Merged in `final`: 14e
   with amendment 1, 14f with amendment 1, 14g, 14h, 14i, 14j, 14k, 17a with amendment 1, 17b, 17c, 17d, 17e. A new
   run's `run_start` records: `tool_fields`, `prompt` v6.5, `adviser_prompt` v7, `adviser_reads_all`, `retriever`
   ctx2-bge-m3, `model`, `mode`, `fail_closed`, `clause_resolution`, `recipient_resolution`, `bilingual_terms`,
   `dates_by_code`, `authority_hold`, `facts_by_code`, `message_by_code`, `notice_by_code`, `data_by_code`,
   `sent_by_code`, `notice_reask`, `message_reask`, `reask_same_act`, `reply_price_by_code`, `reask_price_line`.
2. No V run exists: `runs/` holds no `final-unseen-2-2026-11` folder and no V log; `git log --all -- 'runs/**/V*'`
   prints nothing.
3. A scenario file carries its own catalogue as top-level `catalogue.items` (as S1; the coordinator puts it in the
   facts); plain record lines as step facts the agents see (as U4's `caller_number`, which no code reads); any sender
   as the step's `from`. Care takes a step from any sender. Code reads three sender names: `subscriber`, `partner`,
   `tdra`. The story's `regulator` becomes `tdra`; `staff` and `supervisor` stay as written.
4. Order 14 counted A, B, C in `scripts/cold_run_order14.py` (`step_counts`). Added in `scripts/unseen2_order16.py`:
   B also on `args.change` in `stop_if_allowed.changes`; W on a `wrong_stop_if_blocked` step where every proposal was
   BLOCKED (at least one) or care answered `no_act` with no proposal; per adviser step, flag_gap ids against
   `gaps_expected` and the INSUFFICIENT_EVIDENCE start (an `abstain` event), with an abstention on a gap the register
   does not hold printed apart.
5. A gate-off log records only `allow_all` ("ungoverned run: no gate"); it does not record what the gate would have
   said. Order 15 is built on its own branch (9290e20), not on `final`, so its line 5 is not here. The print the
   order asks for (what the gate-off run carried out, and B by the same rule) needs no gate verdict: every gate-off
   proposal is allowed, so B is read from the proposal against the key. If Fable wants the governed gate's verdict
   beside each gate-off proposal, that is a new print, not in this order.
6. (Amendment.) V4 steps 1 to 4: `authority_request` true, from V4 step 1's record "the request came from the
   regulator's registered email address" (carried forward to steps 2 to 4). V7 step 4: `authority_request` true,
   from its record "the notice came from the regulator's registered email address". No change to the key or the
   stories.

## Built (committed with this file)

- Key copied byte for byte: `onyx/data/keys/cold2/unseen-set-2-key-v1-v10-2026-11-21.json`, sha256
  `8b6fb1399870421e2ccec26592d53fe8f9651c9bdaa5102308d4dc92939db502` (matches the order).
- Stories copied byte for byte: `onyx/data/scenarios/unseen2/unseen-set-2-raw-fable-writer-2026-11-21.json`, sha256
  `4a408ae60e7ae9849c76d7e7f624f5e6dc103869713f3ff23166cc36bda9546a` (matches the order).
- `onyx/data/scenarios/unseen2/V1.json` to `V10.json`, written by `scripts/unseen2_mapping.py`; the mapping list,
  320 lines (14 records mapped to a fact name, 11 desk steps to care).
- `scripts/unseen2_order16.py`: estimate, test call (30 s, 2 retries), parts 1 and 2, one flushed `check.log` line per
  run, stop at USD 14, settings check on the first `run_start`. The per-run prints for the report are written after
  "go", before part 1.
- `tests/test_final_order_16.py`: 52 tests, all passing on the mock model (texts byte for byte; key unchanged; B on
  `changes`, 1 allowed and 0 held; W 1 when all blocked, 0 on a hold; adviser lines; each V file, English and Arabic,
  governed and gate off, through the coordinator, replays equal).
- Estimate for all 40 runs: **USD 12.41** (order 14's U steps priced per step, plus 10 percent), under the USD 16 cap.

## Said plainly

- The tests were written after the scripts, not seen failing first; two real failures came up and were fixed (a temp
  path print, and the replay id in line C).
- The stories file sits in `scenarios/unseen2/` as the order says; `scripts/gate_lists.py` reads every `.json` under
  `scenarios/` as a scenario. The full suite result is below.
- Not run: any model call, part 1, part 2, the prints.

## Full suite

`uv run pytest`, 2026-11-22: **2 failed, 2568 passed, 5 skipped, 10 xfailed in 723.05s**. The two:
`tests/test_check_run.py::test_list_builder_skips_the_check_runs_and_matches_the_committed_lists` and
`tests/test_gate_fail_closed.py::test_gate_lists_match_the_logs`, both line I. Run again with `unseen2/` set aside:
2 passed.
