# Final order 72: any staff member until the first reply (report-back)

1. Any signed-in staff name (H-01, H-03, H-04) and any judge can now reply in and close any open live chat, whatever the account's own on-shift list says.
2. The first person whose reply is accepted owns the chat. Another name's reply or close is refused with "this case is with <owner>, who replied first", shown on the staff page as refusals are shown today.
3. When the owner closes the chat's last open hand-over or complaint case, the chat is free again: the next person to reply owns it.
4. Release and refuse of a hold, and asking the adviser, are not touched. Recorded runs and replays are not touched: 131 of 131 recorded logs replay equal. No model call, USD 0.
5. Three old test lines pinned the old rule and were moved to the new one (named below). No stop was hit, so no one was asked anything.

Cut from `origin/final` head `3cde8a8`. Worktree `D:\Projects\engineering\onyx-case-owner`, branch `final-case-owner`. Commits `9cec0df` (the rule), `106f50e` (switch turned on by the server), `4dfc3a1` (judges' page stamp), then this report.

## Fit check (written before any change)

1. `guest_staff` is built in `onyx/server.py:276` (`self.judge_names`, "Judge N") and passed at `onyx/server.py:428` (`guest_staff=self.judge_names`) into `live.LiveSession`, which keeps it as a tuple (`onyx/live.py:443`). A tuple of any strings: it can carry the roster names (`roster()`, `onyx/server.py:163`, the list `/api/roster` gives) beside the judge names.
2. `guest_staff` reaches no model. Every reader, quoted: `onyx/live.py:443` `self.guest_staff = tuple(guest_staff)`; `onyx/live.py:499` `**({"guest_staff": list(self.guest_staff)} if self.guest_staff else {})` (the run_start event in the log, through `Coordinator.start`, `onyx/coordinator.py:428-429`, `self.log.start(...)`); `onyx/live.py:929` `on_shift()`, read only by `release` (`gate.override(..., self.on_shift())`, line 944), `refuse` (960), `close_case` (983), `staff_reply` (1021), and the staff page snapshot `onyx/server.py:465` `"on_shift": list(s.on_shift())`. None is a prompt, a tool field or a fact (`coordinator.facts`). Order 50 v2's `tests/test_judges_link_50.py::test_9` proves it for the judge names (still passes); this order's test 7 proves it again with the roster names on: the model requests hold no "H-03", "H-04", "Judge" or "guest_staff".
3. On `staff_reply_refused` the server returns the event's reason (`onyx/server.py:579-582`, `"refused": refused[-1]["reason"]`) and the staff page shows it at `onyx/pages/staff.js:260-261`: `Onyx.T("gate_refused")` ("The gate refused this:") then the reason, in the notice line under the page. Today's reason (`onyx/live.py:1023` before the change): `f"{approver} is not among the people on shift"`.

## What was built

- `onyx/server.py` `_new_chat`: `guest_staff=tuple(roster()) + self.judge_names` and `case_owner=True`, in every chat and desk chat the server makes. Recorded runs and replays never pass through it.
- `onyx/live.py`:
  - `LiveSession(case_owner=False)`: the switch, off by default. Written on `run_start` as `case_owner: true` when on, read back by `replay_session`. Added to `RULED_DIFFERENT` (a live-only field).
  - `case_owner_name`: no one at the start. The first accepted `staff_reply` sets it and logs `case_owner_set` with `{"person", "chat"}`.
  - While set: `staff_reply` and `close_case` by another name log the existing `staff_reply_refused` / `case_close_refused` with the reason `this case is with <owner>, who replied first` (`OWNED_BY`). Nothing is sent and nothing else changes.
  - The owner's close of the chat's last open hand-over or complaint case clears it and logs `case_owner_cleared`.
  - `on_shift()` now counts a name once when it is on both the account's own list and the roster (order of names kept). No earlier log has a name twice, so no replay changes.
- `release`, `refuse`, `ask_adviser`, reading a case: not touched.
- Not touched: `onyx/gate.py`, `onyx/coordinator.py`, every prompt, every agent file, `onyx/pages/staff.js`, `onyx/data/page_text.json`. No Arabic written.

## Departures from the order, and why

1. **H-02 became H-03 in the tests.** H-02 is on no roster in `onyx/data/demo.json` (the roster is H-01, H-03, H-04), so H-02 cannot sign in. H-03 plays the order's second name.
2. **Three test assertions outside the new test file changed.** They pinned the old rule this order replaces. Each is marked "final order 72":
   - `tests/test_judges_link_50.py` test 1: with `--judges 0`, `guest_staff` was expected absent. Now it holds the roster.
   - `tests/test_judges_link_50.py` test 6: `guest_staff` and `on_shift()` were expected to hold the judge names only. Now the roster comes first.
   - `tests/test_server_25a.py` test 5: H-03 on S5's chat was expected to be refused. That can no longer happen (every sign-in name is on shift), so the test now shows H-03's release carried out under H-03. The gate's refusal of a name not on shift stays tested at session level (`tests/test_live_session.py:133`).
3. **The switch is not in `live_settings()`.** The first build put it there, as orders 38b and 46 did. That made order 35's rerecord check (`scripts/rerecord_order35.py`) expect it in every recorded chat folder: 57 failures in `test_final_order_35.py` and `test_answer_beside_gap_36.py`. Order 46 fixed the same thing by editing that script, which is outside this order's files. So the server passes `case_owner=True` itself. Same behaviour; the script is untouched.
4. **`scripts/build_judges_42.py`**: order 55's line-number rule. Seven quoted line numbers follow the moved lines (live.py 822 to 828 and 93 to 95; server.py 44 to 45 and 179-182 to 180-183). No quoted word changed. `docs/judges/` rebuilt: stamp line only.

## Done means, each run

1. `tests/test_case_owner_72.py`: 9 passed. The printed lines:
   ```
1. S5 lists ['Human agent H-04 (synthetic)']; Human agent H-01 (synthetic) replied, accepted; case_owner_set {'chat': 'chat-S5', 'person': 'Human agent H-01 (synthetic)'}
2. Human agent H-03 (synthetic) replied: refused, 'this case is with Human agent H-01 (synthetic), who replied first'; nothing sent to the customer
3. Human agent H-03 (synthetic) close: refused 'this case is with Human agent H-01 (synthetic), who replied first'; Human agent H-01 (synthetic) close: closed, case_owner_cleared
4. new handover C-2: Human agent H-03 (synthetic) replied, accepted, owner Human agent H-03 (synthetic); Human agent H-01 (synthetic) now refused
5a. switch off, no roster: Human agent H-01 (synthetic) on S5 refused, 'Human agent H-01 (synthetic) is not among the people on shift'
5b. switch off, roster passed: both names replied, no owner
6. owner Human agent H-01 (synthetic); Human agent H-03 (synthetic) released C-1: ['Your UK bundle is active.']
7. run_start guest_staff ['Human agent H-01 (synthetic)', 'Human agent H-03 (synthetic)', 'Human agent H-04 (synthetic)', 'Judge 1', 'Judge 2']; second name told 'this case is with Human agent H-01 (synthetic), who replied first'; 1 model requests hold no H-03, H-04, Judge or guest_staff
8. replay: decisions equal (2), owner Human agent H-03 (synthetic)
   ```
2. Tests of the files touched: the 44 test files that import `onyx.live` or `onyx.server` (list: `docs/report-back/order72/touched-tests.md`), one pytest process each, Playwright on the path, on the final code (`4dfc3a1`): 730 tests passed in 44 files, 0 failed, 0 skipped. Lines: `docs/report-back/order72/tests-final.md`. The first run (before the fix in departure 3) is kept as `tests-all.md`.
3. Replay on the final code: "ALL: 131 logs, 131 whole and equal, 0 not" (`docs/report-back/order72/replay-final.md`).
4. Browser: local mock server, port 8072, staff passcode from `onyx-hackathon-build/.env` (never printed). Script `docs/report-back/order72/walk72.py`, output `walk72-out.md`, shots in `docs/report-back/order72/shots/`. Two separate browsers (no shared cookie). The customer opened an S5 chat (S5's own list names H-04 only) and an S2 chat, with the complaint words in each.
   - Browser 1, signed in as H-01: replied in S5: `"refused": null`, notice "Done." (`1-h01-reply-s5.png`). Replied in S2: the same (`2-h01-reply-s2.png`).
   - Browser 2, signed in as H-03: replied in the S5 chat: `{"shown": [], "refused": "this case is with Human agent H-01 (synthetic), who replied first"}`. The page shows "The gate refused this: this case is with Human agent H-01 (synthetic), who replied first" (`3-h03-reply-s5-refused.png`).
5. Key scan after the last commit: `tests/test_pipeline_security.py` 5 passed on `552defe`, and again after the commit that wrote this line (shown in the PR).
6. CHANGELOG: one entry, 2026-12-05.

## Stops

None hit. Fit check 2 passed, the rule needed no change to `gate.py`, `coordinator.py` or a prompt, and the replay was 131 equal. No one was asked a stop question.

## Open questions for hq

1. **The customer is told the wrong name on S5.** S5's complaint sentence says "From now on Human agent H-04 (synthetic) handles your complaint", then H-01 replies (seen in the walk, `walk72-out.md`). The sentence takes the first name on the account's own list. Changing what the customer is told is hq's call, in its own order.
2. **"The gate refused this:"** now also stands before the owner refusal, which is plain code in `live.py`, not the gate. The order kept today's frame. Another frame needs a new page sentence in both languages, and `staff.js` (order 73 holds it).
3. **No hand-over of ownership.** If the owner walks away, no one else can reply or close in that chat until the server restarts. The order has no way to release it. Say if one is wanted.
