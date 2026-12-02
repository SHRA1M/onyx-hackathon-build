# Report-back, order 46: a person closes the case (final)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-46-close-the-case-2026-12-02.md`. Built on Opus, 2026-12-02, in two sessions (step 1 in the first, steps 2 to 6 in the second; the first stopped at 200k context, see the interim `docs/report-back/2026-12-02-final-order-46-close-the-case-interim.md`).
Worktree `D:\Projects\engineering\onyx-close-case`, branch `final-close-case`, cut from `final` at `e07999d` (still the head of `final` when this session began). PR #67 against `final` (https://github.com/SHRA1M/onyx-hackathon-build/pull/67), not merged.

## In plain words

On the staff page, once a person has replied to the customer, a hand-over or complaint case now shows a "Closing note" field and a "Close the case" button. Closing writes who closed it, when, the note and the complaint's reference into the chat's log, takes the case off the open list, and shows it under "Closed cases". The customer sees nothing new. If the customer writes again after the close, a new hand-over case opens for a person, silently. No model is called and the gate is not asked. Before a reply, the case shows "Reply to the customer first. Then the case can be closed." instead of the button.

## What changed, per step

**Step 1 (fit check):** done in the first session, printed before any edit: `docs/report-back/order46/fit-check.md`. No stop condition met.

**Step 2 (the switch), `onyx/live.py`, `onyx/server.py`, `scripts/rerecord_order35.py`:** `case_close` follows `one_handover` in every place fit check 2 named: declared `True` in `live_settings()` (docstring line added); in `RULED_DIFFERENT`; `LiveSession(..., case_close=False)`; stored on the session; written to `run_start` only when on; read back by `replay_session`; passed by the server from `live.SETTINGS["case_close"]`; in `RULED_DIFFERENCES` and `LIVE_ONLY` of `scripts/rerecord_order35.py` and expected off in all five freeze chat folders. `case_close=True` with `one_handover` off: `ValueError("case_close needs one_handover: ...")` before the log opens. With the switch off, `close_case` raises before anything is logged, `closed_cases()` is `[]`, no `can_close`, no `closed_cases` field.

**Step 3 (the session), `onyx/live.py`:**
- `close_case(case_id, approver, note)`: `_call("close_case", case, approver, note)`; not on shift: `case_close_refused` (actor the name, `new_value {name, case}`, reason "`<name>` is not among the people on shift"); no such case: `KeyError`; not open: `ValueError`; not a hand-over or complaint: `ValueError`; `staff_has_chat is None`: `case_close_refused`, reason "no person has replied to the customer in this chat"; otherwise status `closed` and one `case_closed` event (actor the person, entity the case, `new_value {case, kind, person, note, reference}`, reference = the session fact `complaint_reference` for a complaint, `null` for a hand-over; the time is the event's own `ts`). Returns `[]`. The note is not added to `self.conversation`.
- `Case.status` comment gains `closed`.
- `say`, the silent branch under `one_handover`: under `case_close`, if the chat has no open hand-over or complaint case and at least one closed one, `coordinator.hand_over(self._step("care", "after_close", ""), AFTER_CLOSE)` then `_case("handover", ...)`, as `refuse` opens one. `AFTER_CLOSE = "the customer wrote after the case was closed"`. Still returns `[]`; no model call.
- `closed_cases()`: from the session's own `case_closed` events: id, kind, person, time (`ts`), note.
- Replay: `close_case` in `REPLAYED`; replayed as `release` is, inside `try/except (KeyError, ValueError)` (a close that raised when recorded raises again and changes nothing).

**Step 4 (the server), `onyx/server.py`:** `close` in `STAFF_CALLS`; `NOTICES` gains `note_needed`, `case_closed`; `GATE_REFUSALS` gains `case_close_refused`. `staff_call` `close`: switch off on the session: `404 not_found`; `case` not text: `400 bad_request`; note not text or not 1 to 300 characters after trimming: `400 note_needed`; then, under the chat's lock, `_route_check(s, "close", ...)` (field map gains `close: can_close`), then `s.close_case(case, who, note)` with the signed-in name. A close with no refusal answers `notice: case_closed`. `case_controls` gains `can_close` only when the session's switch is on (true for a hand-over or complaint once `staff_has_chat` is set); the old body moved unchanged into `_controls`. `_snap` and `staff_view` gain `closed_cases` only when on; the customer view is not touched.

**Step 5 (the staff page), `onyx/pages/staff.js`, `onyx/pages/staff.html`, `onyx/data/page_text.json`:** seven new keys, English only, the order's exact words: `close_note_label` "Closing note", `close_case` "Close the case", `close_reply_first` "Reply to the customer first. Then the case can be closed.", `case_closed` "Case closed.", `closed_cases_heading` "Closed cases", `closed_case_line` "{id}, {kind}: closed by {person}, {time} UTC. Note: {note}", `note_needed` "Write a closing note, up to 300 characters.". The close form (class `close-form`) shows when `can_close` is true; the reply-first line shows under the no-decision line when `can_close` is false on a hand-over or complaint. `<div id="closed-cases">` after `#case-details`. Every value goes in by `textContent` (`Onyx.el`); the time is shown as `YYYY-MM-DD HH:MM` UTC. The customer page is not touched.

**Step 6 (checks):** below.

## Checks (order step 6)

| # | Check | Result |
|---|---|---|
| 1 | Switch off: no call, no field; replay of recorded runs | `test_1_*` (3 tests) pass: "switch off: close_case refused before the log, no event; C-1 open"; "switch off on the server: no can_close, no closed_cases, close answers 404". Replay: before the edit `ALL: 131 logs, 131 whole and equal, 0 not` (`order46/replay-base.log`); after `ALL: 131 logs, 131 whole and equal, 0 not` (`order46/replay-after.log`). |
| 2 | S2 on the mock: bill, dispute, complaint; close before reply refused; reply; close works | "refused before a reply ('no person has replied to the customer in this chat'); after the reply: C-1 closed, reference SAH-C-2026-0001 (synthetic), at 2026-12-02T13:56:01.648+00:00; open list []". `closed_cases` holds it. |
| 3 | Not on shift; hold and block | "not on shift: 'Human agent H-09 (synthetic) is not among the people on shift'; C-1 still open". "hold and block: no close, refused before the session [('S1', 'hold', 403), ('D1', 'block', 403)]", each a `route_refused` line in the server log with the signed-in name. |
| 4 | Note empty, and 301 characters | "note '', spaces, 301 chars, not text: 400 note_needed, log 26 -> 26 events; 300: closed". |
| 5 | Close twice | "second close: ValueError in the session, 409 case_not_open on the server". |
| 6 | Customer writes after the close | "after the close: shown [], model calls 1 -> 1, new case C-2 (handover, 'the customer wrote after the case was closed')". A second message opens no third case. |
| 7 | The log replays to the same state | "replay: cases [('C-1', 'complaint', 'closed'), ('C-2', 'handover', 'open')], decisions equal (3)"; the three refusals replay as recorded. |
| 8 | The note in no prompt | "3 model requests, the note in 0 of them and not in the conversation" (one of them an adviser question after the close). |
| 9 | `scripts/gate_stops.py` | `stopping points in onyx/gate.py: 59`, as in fit check 6 (`order46/gate-stops-after.log`). `onyx/gate.py` not changed. |
| 10 | Full suite | Before (fit check 1, `order46/suite-base.txt`): 110 files; 3210 passed, 2 failed, 34 skipped (10 xfailed). After (`order46/suite-after.txt`, same runner `order46/chunk46.sh`): 111 files; **3223 passed, 2 failed, 34 skipped** (10 xfailed). The 13 more passed are `tests/test_case_close_46.py`. The 2 failures are the same two, `tests/test_live_failures_20.py` (the bge-m3 index `kb/index-bilingual` is gitignored and lives only in the main folder; it fails the same way in every worktree). No new failure. |
| 11 | Screenshots, no console error | Four shots below. Console: no error from the close. Two lines, both on the staff page before sign-in and both from code this order did not touch: `401 /staff/api/me` (the page asks who is signed in before anyone is, `staff.js` `init`) and a 404 that is not a page request (Playwright saw no 404 response from the page; the server has no `/favicon.ico` route, so it is the browser's own icon request). `order46/shots.log`. |

All 13 tests in `tests/test_case_close_46.py` pass on the mock, no key (`order46/tests-46.log`). The full printed lines are in that log.

## Screenshots (`docs/report-back/order46-shots/`, `scripts/shots_close_case_46.py`, 1920 x 1080, real server on the mock)

1. `docs/report-back/order46-shots/1-staff-complaint-before-reply.png`: the complaint case C-1 on the list; no button; "Reply to the customer first. Then the case can be closed." under the no-decision line.
2. `docs/report-back/order46-shots/2-staff-after-reply-close-shown.png`: after H-01's reply, "Closing note" and "Close the case".
3. `docs/report-back/order46-shots/3-staff-after-close.png`: "No open cases."; "Closed cases" with "C-1, complaint: closed by Human agent H-01 (synthetic), 2026-12-02 13:53 UTC. Note: ..."; notice "Case closed."
4. `docs/report-back/order46-shots/4-customer-after-close.png`: the customer page: the opening line, the complaint sentence, H-01's reply. Nothing about the close.

Run: `PYTHONPATH=<worktree> uv run --no-project --python D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe --with playwright==1.57.0 python -X utf8 scripts/shots_close_case_46.py --logs <folder outside the repo>`.

## Differences from the order, and why

- The drafts written in the first session were never run. Three things changed when they ran: (a) the server test signed in H-03 to close an S2 case, but S2's own account record names H-01 alone on shift (`onyx/data/demo.json`, S2's `human_agents_on_shift`), so the session rightly refused; the test now signs in H-01 and puts H-03's name in the body, and checks the log names H-01; (b) the shots script looked for the closed-cases heading as `h2`; the page uses `h3` inside the panel; (c) the shots script now scrolls the case box to the new line and to the form before shots 1 and 2, so the words are in the picture, and records each failing response's address.
- `case_controls`' old body moved unchanged into a helper `_controls`, so `can_close` is added in one place. Behaviour with the switch off is the same (the 25b-1 tests pass).
- Nothing else.

## Not done, and why

- Nothing in the order was left out.
- Not run: the paid test of S2's first message (the order puts it out of scope, point 6).

## Points for hq (not stops)

1. The order says a refused close is shown "the way GATE_REFUSALS are shown". That shape puts the label "The gate refused this:" before the reason. The close is not a gated act, so the label is not quite true for it. Built as ordered; hq may want its own words in a later order.
2. A close refused before the session (`can_close` false) answers `route_refused`, whose words are "The server refused this: staff cannot release or refuse this kind of case." For a close the words do not fit (the page hides the button, so only a direct call sees it). Not changed: the order fixes the words and adds none for this.
3. The close on `final` and order 40c's adviser desk both touch `onyx/server.py` and `onyx/pages/staff.js`; whichever merges second takes `final` in (order 46, point 7).

## Who answered any stop

No stop in either session. Nothing was asked.

## Files

- Changed: `onyx/live.py`, `onyx/server.py`, `onyx/pages/staff.js`, `onyx/pages/staff.html`, `onyx/data/page_text.json`, `scripts/rerecord_order35.py`, `CHANGELOG.md`.
- New: `tests/test_case_close_46.py`, `scripts/shots_close_case_46.py`, `docs/report-back/order46-shots/` (4), `docs/report-back/order46/` (fit check, suite runner, base and after logs), the interim and this file.
- Not touched (shown by `git diff --stat origin/final` over them, empty): `runs/`, `onyx/data/keys/`, `onyx/data/live_text.json`, `onyx/gate.py`, `onyx/prompts`, `docs/report.md`, `docs/annex.md`, `docs/site/`, `docs/judges/`, the customer page. No Arabic added. No model call, USD 0.
