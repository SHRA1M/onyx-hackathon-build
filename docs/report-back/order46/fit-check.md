# Order 46, step 1: fit check (printed before any edit, 2026-12-02)

Worktree `D:\Projects\engineering\onyx-close-case`, branch `final-close-case`, cut from `origin/final` at
`e07999d683b955e3c697c70a97fd94d787b40167` ("Merge pull request #62 from SHRA1M/final-handover-one-chat").

## 1. Head of `final`; PRs #63 and #64; the suite before any edit

- Head: `e07999d`. `git log origin/final | grep -cE '#6[34]'` = 0: **#63 and #64 are not in it** (`gh pr list`: 64 OPEN base `final-adviser-desk`, 63 OPEN base `final-handover-one-chat`).
- Suite counts before any edit (`chunk46.sh`, one pytest process per file, the repo's Python `D:\Projects\engineering\onyx-hackathon-build\.venv\Scripts\python.exe`, `PYTHONPATH` = the worktree; per-file lines in `suite-base.txt`): **110 files; 3210 passed, 2 failed, 34 skipped.**
- The 2 failures, both in `tests/test_live_failures_20.py` (`2 failed, 18 passed`): the known worktree gap, the bge-m3 index `kb/index-bilingual` is gitignored and exists only in the main folder (memory note of order 42 v2; it fails the same way in every worktree).

## 2. Every place `one_handover` appears (onyx/, scripts/, tests/)

| File:line | What it does there | `case_close` follows |
|---|---|---|
| `onyx/live.py:88` | docstring of `live_settings()` | yes, one line |
| `onyx/live.py:100` | declared in `live_settings()`, `True` | yes, `"case_close": True` |
| `onyx/live.py:111` | `RULED_DIFFERENT`, may differ from recorded runs | yes |
| `onyx/live.py:406` | `LiveSession(..., one_handover=False)` parameter | yes, `case_close=False` |
| `onyx/live.py:429` | stored on the session | yes |
| `onyx/live.py:485` | written to `run_start` only when on | yes |
| `onyx/live.py:523` | staff line names (behaviour) | no (38b's own act) |
| `onyx/live.py:529` | docstring of `line_names` | no |
| `onyx/live.py:646` | `say`: a message to a chat a person holds is taken silently | yes: the reopen goes here (step 3) |
| `onyx/live.py:774` | `_case`: one open hand-over per chat | no change (a closed case is not open, so a new one opens) |
| `onyx/live.py:965` | `staff_reply`: the person who replied has the chat | no change (read by `close_case`) |
| `onyx/live.py:1099` | replay reads it back from `run_start` | yes |
| `onyx/server.py:289` | server passes `live.SETTINGS["one_handover"]` | yes |
| `scripts/rerecord_order35.py:108` | `RULED_DIFFERENCES` | yes |
| `scripts/rerecord_order35.py:110` | `LIVE_ONLY` | yes |
| `scripts/rerecord_order35.py:120, 139` | expected off in all five freeze chat folders | yes, off in all five |
| `scripts/shots_handover_38b.py:2` | docstring | no |
| `tests/test_one_handover_38b.py` (14 lines) | 38b's tests | not edited |

## 3. A log event's time

`onyx/audit.py:56-60`, `AuditLog.append`: `record.update(seq=..., ts=event.get("ts") or self.clock(), ...)`. Field **`ts`**, from the log's clock, on every event. One `staff_has_chat` event, whole, from 38b's test session (`_session(one_handover=True)`, `say("hi")`, `staff_reply(H01, "Hello.")`):

```
{"action": "staff_has_chat", "actor": "Human agent H-01 (synthetic)", "clause_ids": [], "entity_id": "chat-S1", "entity_type": "session", "gate_ms": null, "hash": "7e145f9705b2a559875bdcb9a5084389b7cd0a0a9759cd9f810465761c636936", "model_ms": null, "model_request_id": null, "model_response": null, "new_value": {"person": "Human agent H-01 (synthetic)"}, "old_value": null, "prev_hash": "4279c420f604108b557f715eb84de88f289f7e6ccaae6bf3bd117550d238839e", "quote": null, "reason": "a person on shift replied: that person has the chat and the care model is not called for the customer again in it (final order 38b)", "seq": 23, "source": "onyx/live.py", "ts": "2026-12-02T13:14:25.001+00:00", "verdict": null}
```

## 4. The complaint's reference

`onyx/live.py:870-883`, `_complaint`: the reference is written as the session fact `complaint_reference` (`c.write_fact(...)`) and as one `complaint_reference_issued` event (`entity_id` = the reference); then `_case("complaint", ...)` opens the case. The `Case` does not hold the reference. It can be tied: in this chat a complaint opens once (after it `with_staff` is true and the button and words say `with_staff`), so the session fact `complaint_reference` is that case's reference. `close_case` reads it from `self.coordinator.facts` for a `complaint` case only.

## 5. How `refuse` opens a hand-over (`onyx/live.py:951-952`)

```
handed = self.coordinator.hand_over(self._step("care", "refused", ""), REFUSED_BY_STAFF)
self._case("handover", *handed.pending, f"{handed.inject}-coordinator")
```

`Coordinator.hand_over(step, why)` (`onyx/coordinator.py:861-867`): needs a step (from `self._step`) and a reason string; returns a `StepResult` whose `pending` is `(proposal, verdict)`. Its docstring: "release a step and hand it to a person in plain code, with no model call". It builds an `escalate_to_human` proposal and sends it to the gate as a pending proposal (`_handover`, `:869-886`); no model is called and nothing is said to the customer (saying is done by the caller, `refuse` adds sentence `refused`). It can be called from `say` when a person has the chat: nothing in it reads `with_staff` or `staff_has_chat`.

## 6. Replay, and `scripts/gate_stops.py`

- Replay: `replay_session` (`onyx/live.py:~1060-1117`) builds a `LiveSession` from `run_start` (`one_handover=bool(config.get("one_handover"))`, `:1099`), then walks every `session_call` event: `say`, `submit_otp`, `release`/`refuse` (`call["case"], call["approver"], call["reason"]`), `staff_reply`, `ask_adviser`, else `getattr(session, name)()`. `close_case` joins the `release`/`refuse` shape: `close_case(call["case"], call["approver"], call["note"])`.
- `REPLAYED` / the 131: `docs/report-back/order37-suite/replay_check.py` (uses `scripts/rerecord_order35.py`'s `replay_equal`); 38b printed `ALL: 131 logs, 131 whole and equal, 0 not`. Run on this head: see `replay-base.log`.
- `gate_stops.py --list` counts every `return` in `onyx/gate.py` that names HOLD, BLOCK or INSUFFICIENT. Now: **`stopping points in onyx/gate.py: 59`**. The close does not touch `onyx/gate.py`.

## 7. Staff page keys

Every key the staff page uses (its `data-text` nodes and `Onyx.T(...)` calls, plus its notices) has `en` only: `adviser_label, ask_adviser, case_heading, cases_heading, chat_heading, name_label, no_cases, passcode_label, reply, reply_label, sign_in, sign_in_heading, sign_out, signed_in_as, staff_demo_line, staff_title, field_kind, field_act, field_verdict, field_reasons, field_clauses, field_proposal_quote, release, refuse, reason_label, reason_needed, no_decision_handover, no_release_block, no_release_customer_step, open_case, gate_refused, done, adviser_abstained, adviser_nothing, adviser_answer, adviser_says, adviser_code_reasons, adviser_reasoning, adviser_verdict_allow, adviser_verdict_hold, adviser_verdict_block, case_not_open, route_refused`, each `['en']`. The one exception the checks file names, `adviser_gap_beside`, follows the chat's language. `tests/test_server_25a.py:531` pins this (staff-only keys carry no `ar`).

## Stop conditions

- `hand_over` can be called as `refuse` calls it: yes.
- A log event has its own time: yes (`ts`).
- Disagreement with `demo-ruling-section-4-checks-2026-12-02-opus.md`: none in substance. Line numbers: the checks file gives `onyx/server.py:303` for the server passing `one_handover`; on this head it is `:289` (the checks file's 298-303 range covers `_snap`). Not a stop.
