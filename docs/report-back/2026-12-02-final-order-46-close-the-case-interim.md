# Report-back, order 46: a person closes the case (INTERIM: step 1 done, stopped for a fresh session)

Order: `D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-46-close-the-case-2026-12-02.md`. Built on Opus, 2026-12-02.
Why stopped: the session's context passed 200k after step 1 (Iyas's rule: wrap at the next natural break). Nothing failed. No code is edited yet.

## Where things are

- Worktree `D:\Projects\engineering\onyx-close-case`, branch `final-close-case`, cut from `origin/final` at `e07999d`. Not pushed, nothing committed yet.
- Step 1 (fit check) is done and printed: `docs/report-back/order46/fit-check.md`. No stop condition was met. Baseline suite: 110 files, 3210 passed, 2 failed (`test_live_failures_20.py`, the gitignored bge-m3 index, known), 34 skipped (`order46/suite-base.txt`).
- **Not run yet:** the baseline replay count (fit check 6's 131). Run it first in the new session, before any edit:
  `PYTHONPATH=<worktree> D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe docs/report-back/order37-suite/replay_check.py > docs/report-back/order46/replay-base.log`
- Drafts, not yet in place (in `docs/report-back/order46/drafts/`): `test_case_close_46.py` (goes to `tests/`) and `shots_close_case_46.py` (goes to `scripts/`). Never run. They assume the design below.
- Suite runner: `docs/report-back/order46/chunk46.sh <worktree> <out.log> <first> <last>`; two halves (1-56, 57-999) in parallel took about 50 minutes.
- Time limit of the order: report-back by 2026-12-04 12:00 Amman, else stop without a PR.

## The design the new session builds (from the order and the fit check; nothing here re-decides the order)

`onyx/live.py`:
- `live_settings()`: `"case_close": True` (and one docstring line); `RULED_DIFFERENT` gains `"case_close"`.
- `LiveSession(..., case_close: bool = False)`: if `case_close and not one_handover`: `raise ValueError("case_close needs one_handover ...")` before the log opens. Stored as `self.case_close`; `run_start` gets `case_close: True` only when on. `Case.status` comment gains `closed`.
- `close_case(case_id, approver, note)`: switch off: `ValueError` before `_call` (no event). Then `self._call("close_case", case=, approver=, note=)`; not on shift: event `case_close_refused` (actor = the name, `new_value {"name", "case"}`, reason "`<name>` is not among the people on shift"), return `[]`; `_find` (KeyError); not open: `ValueError("... not open")`; kind not handover/complaint: `ValueError("... only a hand-over or a complaint is closed here")`; `staff_has_chat is None`: event `case_close_refused`, reason exactly "no person has replied to the customer in this chat", return `[]`; else `case.status = "closed"`, event `case_closed` (actor = person, entity case, `new_value {"case", "kind", "person", "note", "reference"}` with reference = `coordinator.facts["complaint_reference"]` for a complaint only), return `[]`. The note never goes to `self.conversation`.
- `closed_cases()`: `[]` when off; else from the session's own `case_closed` events: `{"id", "kind", "person", "time" (the event's ts), "note"}`.
- `say`, the silent branch (`if self.one_handover: return []`, about line 646): under `case_close`, if no open handover/complaint and at least one closed one: `hand_over(self._step("care", "after_close", ""), AFTER_CLOSE)` then `_case("handover", ...)`, `AFTER_CLOSE = "the customer wrote after the case was closed"`. Still returns `[]`.
- Replay dispatcher: `case_close=bool(config.get("case_close"))`; `close_case` replayed as `release` is, inside `try/except (KeyError, ValueError)` (a recorded close that raised raises again; the session_call is logged before the raise).

`onyx/server.py`: `"close"` in `STAFF_CALLS`; `NOTICES` gains `note_needed`, `case_closed`; `GATE_REFUSALS` gains `case_close_refused`; `staff_call` `close`: switch off on the session: 404 `not_found`; `case` must be text (400 `bad_request`); note text, trimmed, 1 to 300, else 400 `note_needed`; `_route_check(s, "close", case, who)` (field map gains `close: can_close`, read with `.get(..., False)`), then `s.close_case(case, who, note)`; a close with no refusal answers `notice: case_closed`. `case_controls` gains `can_close` only when `session.case_close` (kind handover/complaint and `staff_has_chat` set). `_snap` and `staff_view` gain `closed_cases` only when on. Server passes `case_close=live.SETTINGS["case_close"]`.

`onyx/pages/staff.js`, `staff.html`, `onyx/data/page_text.json` (English only): keys `close_note_label` "Closing note", `close_case` "Close the case", `close_reply_first` "Reply to the customer first. Then the case can be closed." (shown when `can_close === false` on a hand-over or complaint), `case_closed` "Case closed.", `closed_cases_heading` "Closed cases", `closed_case_line` "{id}, {kind}: closed by {person}, {time} UTC. Note: {note}", `note_needed` "Write a closing note, up to 300 characters.". The close form has class `close-form`; a `<div id="closed-cases">` after `#case-details` in `staff.html`. Every value by `textContent`.

`scripts/rerecord_order35.py`: `case_close` in `RULED_DIFFERENCES` and `LIVE_ONLY`; expected off in all five freeze chat folders, beside `one_handover`.

## One point for hq (not a stop)

The order says a refused close is shown "the way GATE_REFUSALS are shown"; that shape puts the label `gate_refused` ("The gate refused this:") before the reason. The close is not a gated act, so the label is not quite true for it. The build follows the order and uses it; hq may want its own words in a later order.

## Next

1. The new session (Opus) in the worktree: run the replay baseline, then build steps 2 to 6 from the design above, then the full report-back at `docs/report-back/2026-12-02-final-order-46-close-the-case.md`, PR against `final`, not merged.
