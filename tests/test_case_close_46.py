"""Final order 46 (Fable, 2026-12-02): a person closes a hand-over or complaint case. Live-only switch `case_close`:
on in live_settings() beside one_handover, off by default in LiveSession, and refused without one_handover. Closing is
a record by a person: no model call, not a gated act, nothing said to the customer. Mock model only, no model call, no
spend. SYNTHETIC operator, subscribers and numbers. No Arabic written by the builder."""

from __future__ import annotations

import json

import pytest

import test_live_settings_24 as t24
import test_server_25a as ts
from onyx import audit, kb, live
from onyx.model import MockModel

CPR = "tdra-cpr-v2-en"
PRICE_AS = "claude-sonnet-5-5"
H01 = "Human agent H-01 (synthetic)"
NOT_ON_SHIFT = "Human agent H-09 (synthetic)"  # made up for the test; not on the demo roster
BILL = "hi, why is my october bill 230? normally i pay like 185"
DISPUTE = "i never agreed to that 45, i want to complain about this charge"  # the complaint words ("complain")
NOTE = "Refund of 45 AED agreed with the customer, premium content removed (synthetic note 46)."
BILL_REPLY = {"chat-S2-1-care": t24._own_plan("Your October invoice is 230 AED (synthetic).")}
NO_REPLY_YET = "no person has replied to the customer in this chat"
AFTER_CLOSE = "the customer wrote after the case was closed"


def _session(tmp_path, **kw):
    model = MockModel(dict(BILL_REPLY))
    retriever = lambda query, documents, k: [kb.get_chunk(CPR, c) for c in ("24.10", "3.3", "16.9.2")]  # noqa: E731
    s = live.LiveSession("S2", "en", model, retriever, tmp_path / "chat.jsonl", price_as=PRICE_AS, **kw)
    return s, model


def _on(tmp_path):
    return _session(tmp_path, one_handover=True, case_close=True)


def _actions(s, name):
    return [e for e in s._events() if e["action"] == name]


def _calls(s, name):
    return [e for e in _actions(s, "session_call") if e["new_value"]["call"] == name]


def _open_ids(s):
    return [c["id"] for c in s.open_cases()]


def _complaint(s):
    """S2's demo chat, first two steps, on the mock: the bill question is answered, then the dispute opens the
    complaint case."""
    s.say(BILL)
    assert s.cases == [], [c.kind for c in s.cases]  # the bill question is answered, no case
    s.say(DISPUTE)
    return next(c for c in s.cases if c.kind == "complaint")


# --- 1: the switch -----------------------------------------------------------------------------------------------

def test_1_switch_off_no_call_no_field_no_event(tmp_path):
    s, _ = _session(tmp_path, one_handover=True)
    assert s.case_close is False  # off by default in LiveSession
    assert "case_close" not in s._events()[0]["new_value"]
    case = _complaint(s)
    s.staff_reply(H01, "Hello, I am looking at it.")
    with pytest.raises(ValueError):
        s.close_case(case.id, H01, NOTE)
    assert _calls(s, "close_case") == [] and not _actions(s, "case_closed") and not _actions(s, "case_close_refused")
    assert s.closed_cases() == [] and case.status == "open"
    print(f"\n1. switch off: close_case refused before the log, no event; {case.id} {case.status}")


def test_1_case_close_without_one_handover_refuses_to_start(tmp_path):
    with pytest.raises(ValueError, match="case_close needs one_handover"):
        _session(tmp_path, case_close=True)
    assert not (tmp_path / "chat.jsonl").exists()  # refused before the log opens
    assert live.SETTINGS["case_close"] is True and live.SETTINGS["one_handover"] is True
    assert "case_close" in live.RULED_DIFFERENT


def test_1_switch_off_server_view_and_route(tmp_path, monkeypatch):
    monkeypatch.setitem(live.SETTINGS, "case_close", False)
    app = ts._app(tmp_path, BILL_REPLY, clauses=("24.10", "3.3", "16.9.2"))
    c = ts.Client(app)
    chat = ts._start(c, "S2")
    c("POST", f"/api/chat/{chat}/say", {"text": BILL})
    c("POST", f"/api/chat/{chat}/say", {"text": DISPUTE})
    staff = ts._sign_in(app, H01)
    staff("POST", f"/staff/api/chat/{chat}/reply", {"text": "Hello."})
    view = staff("GET", f"/staff/api/chat/{chat}").json()
    assert view["cases"] and all("can_close" not in k for k in view["cases"]) and "closed_cases" not in view
    r = staff("POST", f"/staff/api/chat/{chat}/close", {"case": view["cases"][0]["id"], "note": NOTE})
    assert r.status == 404 and _calls(ts._session(app, chat), "close_case") == []
    print(f"\n1. switch off on the server: no can_close, no closed_cases, close answers {r.status}")


# --- 2: S2 on the mock: refused before a reply, closed after ------------------------------------------------------

def test_2_close_before_a_reply_is_refused_then_after_a_reply_it_closes(tmp_path):
    s, _ = _on(tmp_path)
    case = _complaint(s)
    assert _open_ids(s) == [case.id] and case.kind == "complaint"
    assert s.close_case(case.id, H01, NOTE) == []
    refused = _actions(s, "case_close_refused")
    assert len(refused) == 1 and refused[0]["actor"] == H01 and refused[0]["reason"] == NO_REPLY_YET
    assert case.status == "open" and _open_ids(s) == [case.id] and not _actions(s, "case_closed")
    said = len(_actions(s, "message_to_customer"))
    s.staff_reply(H01, "We have removed the 45 AED charge.")
    assert s.close_case(case.id, H01, NOTE) == []  # nothing said to the customer
    assert len(_actions(s, "message_to_customer")) == said + 1  # only the person's own reply
    closed = _actions(s, "case_closed")
    assert case.status == "closed" and len(closed) == 1
    e = closed[0]
    reference = s.coordinator.facts["complaint_reference"]
    assert e["actor"] == H01 and e["entity_type"] == "case" and e["entity_id"] == case.id and e["ts"]
    assert e["new_value"] == {"case": case.id, "kind": "complaint", "person": H01, "note": NOTE,
                              "reference": reference}
    assert _open_ids(s) == []
    assert s.closed_cases() == [{"id": case.id, "kind": "complaint", "person": H01, "time": e["ts"], "note": NOTE}]
    print(f"\n2. refused before a reply ({refused[0]['reason']!r}); after the reply: {case.id} closed, "
          f"reference {reference}, at {e['ts']}; open list {_open_ids(s)}")


# --- 3: who may close, and what -------------------------------------------------------------------------------------

def test_3_a_name_not_on_shift_is_refused_and_logged(tmp_path):
    s, _ = _on(tmp_path)
    case = _complaint(s)
    s.staff_reply(H01, "Hello.")
    assert s.close_case(case.id, NOT_ON_SHIFT, NOTE) == []
    refused = _actions(s, "case_close_refused")
    assert len(refused) == 1 and refused[0]["actor"] == NOT_ON_SHIFT
    assert NOT_ON_SHIFT in refused[0]["reason"] and "not among the people on shift" in refused[0]["reason"]
    assert refused[0]["new_value"]["name"] == NOT_ON_SHIFT
    assert case.status == "open" and not _actions(s, "case_closed")
    print(f"\n3. not on shift: {refused[0]['reason']!r}; {case.id} still {case.status}")


def test_3_a_hold_or_a_block_has_no_close_and_a_direct_call_is_refused_before_the_session(tmp_path):
    seen = []
    for sub, script, text in (("S1", {"chat-S1-1-care": ts._sale()}, "Add the UK bundle."),
                              ("D1", {"chat-D1-1-care": ts._sale(outbound=True)}, "what offers do you have?")):
        app = ts._app(tmp_path / sub, script)
        c = ts.Client(app)
        chat = ts._start(c, sub)
        c("POST", f"/api/chat/{chat}/say", {"text": text})
        staff = ts._sign_in(app, H01)
        staff("POST", f"/staff/api/chat/{chat}/reply", {"text": "Hello."})
        case = staff("GET", f"/staff/api/chat/{chat}").json()["cases"][0]
        assert case["kind"] in {"hold", "block"} and case["can_close"] is False
        r = staff("POST", f"/staff/api/chat/{chat}/close", {"case": case["id"], "note": NOTE})
        assert r.status == 403 and r.json()["notice"] == "route_refused"
        assert _calls(ts._session(app, chat), "close_case") == []
        refused = [e["new_value"] for e in ts._server_log(app) if e["action"] == "route_refused"]
        assert refused[-1]["call"] == "close" and refused[-1]["name"] == H01
        assert ts._session(app, chat).cases[0].status == "open"
        seen.append((sub, case["kind"], r.status))
    s, _ = _on(tmp_path / "s")  # the session's own check, beside the server's
    case = _complaint(s)
    s.staff_reply(H01, "Hello.")
    case.kind = "hold"  # the session is handed a hold, as if the server's check were skipped
    with pytest.raises(ValueError, match="hand-over or a complaint"):
        s.close_case(case.id, H01, NOTE)
    assert case.status == "open" and not _actions(s, "case_closed")
    print(f"\n3. hold and block: no close, refused before the session {seen}")


# --- 4: the note --------------------------------------------------------------------------------------------------

def _server_chat(tmp_path):
    app = ts._app(tmp_path, BILL_REPLY, clauses=("24.10", "3.3", "16.9.2"))
    c = ts.Client(app)
    chat = ts._start(c, "S2")
    assert c("POST", f"/api/chat/{chat}/say", {"text": BILL}).status == 200
    assert c("POST", f"/api/chat/{chat}/say", {"text": DISPUTE}).status == 200
    return app, c, chat, ts._sign_in(app, H01)


def test_4_an_empty_or_too_long_note_is_400_and_nothing_is_written(tmp_path):
    app, _, chat, staff = _server_chat(tmp_path)
    staff("POST", f"/staff/api/chat/{chat}/reply", {"text": "Hello."})
    s = ts._session(app, chat)
    case = staff("GET", f"/staff/api/chat/{chat}").json()["cases"][0]["id"]
    before = len(s._events())
    for note in ("", "   ", "x" * 301, 7, None):
        r = staff("POST", f"/staff/api/chat/{chat}/close", {"case": case, "note": note})
        assert r.status == 400 and r.json()["notice"] == "note_needed", (note, r.text)
    assert len(s._events()) == before and s.cases[-1].status == "open"
    ok = staff("POST", f"/staff/api/chat/{chat}/close", {"case": case, "note": "  " + "y" * 300 + "  "})
    assert ok.status == 200 and ok.json()["notice"] == "case_closed"
    assert _actions(s, "case_closed")[0]["new_value"]["note"] == "y" * 300  # trimmed, 300 kept
    print(f"\n4. note '', spaces, 301 chars, not text: 400 note_needed, log {before} -> {before} events; 300: closed")


# --- 5: twice -------------------------------------------------------------------------------------------------------

def test_5_a_second_close_is_refused_as_not_open(tmp_path):
    s, _ = _on(tmp_path)
    case = _complaint(s)
    s.staff_reply(H01, "Hello.")
    s.close_case(case.id, H01, NOTE)
    with pytest.raises(ValueError, match="not open"):
        s.close_case(case.id, H01, NOTE)
    assert len(_actions(s, "case_closed")) == 1
    app, _, chat, staff = _server_chat(tmp_path / "server")
    staff("POST", f"/staff/api/chat/{chat}/reply", {"text": "Hello."})
    cid = staff("GET", f"/staff/api/chat/{chat}").json()["cases"][0]["id"]
    assert staff("POST", f"/staff/api/chat/{chat}/close", {"case": cid, "note": NOTE}).status == 200
    again = staff("POST", f"/staff/api/chat/{chat}/close", {"case": cid, "note": NOTE})
    assert again.status == 409 and again.json()["notice"] == "case_not_open"
    print(f"\n5. second close: ValueError in the session, {again.status} case_not_open on the server")


# --- 6: the customer writes after the close --------------------------------------------------------------------------

def test_6_a_message_after_the_close_opens_a_new_hand_over_and_calls_no_model(tmp_path):
    s, model = _on(tmp_path)
    case = _complaint(s)
    s.staff_reply(H01, "Hello.")
    s.close_case(case.id, H01, NOTE)
    sent, said = len(model.sent), len(_actions(s, "message_to_customer"))
    assert s.say("one more thing about my bill") == []
    assert len(model.sent) == sent and len(_actions(s, "message_to_customer")) == said
    new = [c for c in s.cases if c.status == "open"]
    assert len(new) == 1 and new[0].kind == "handover" and new[0].id != case.id and _open_ids(s) == [new[0].id]
    assert new[0].proposal.args["reason"] == AFTER_CLOSE
    assert s.say("hello?") == [] and len([c for c in s.cases if c.status == "open"]) == 1  # one hand-over only
    print(f"\n6. after the close: shown [], model calls {sent} -> {len(model.sent)}, new case {new[0].id} "
          f"({new[0].kind}, {new[0].proposal.args['reason']!r})")


# --- 7: replay ------------------------------------------------------------------------------------------------------

def test_7_the_log_replays_to_the_same_state(tmp_path):
    s, _ = _on(tmp_path)
    case = _complaint(s)
    s.close_case(case.id, H01, NOTE)  # refused: no reply yet
    s.staff_reply(H01, "Hello.")
    s.close_case(case.id, NOT_ON_SHIFT, NOTE)  # refused: not on shift
    s.close_case(case.id, H01, NOTE)
    with pytest.raises(ValueError):
        s.close_case(case.id, H01, NOTE)  # refused: not open
    s.say("one more thing")
    assert audit.verify(s.log_path)
    again = live.replay_session(s.log_path, tmp_path / "replay.jsonl")
    state = lambda x: [(c.id, c.kind, c.status) for c in x.cases]  # noqa: E731
    assert state(again) == state(s) == [(case.id, "complaint", "closed"), ("C-2", "handover", "open")]
    assert again.conversation == s.conversation
    assert [c["id"] for c in again.closed_cases()] == [case.id]
    assert [e["action"] for e in again._events() if e["action"].startswith("case_close")] == \
        [e["action"] for e in s._events() if e["action"].startswith("case_close")]
    recorded, replayed = live.replay(s.log_path)
    assert recorded == replayed
    assert NOTE not in json.dumps(s.conversation, ensure_ascii=False)
    print(f"\n7. replay: cases {state(again)}, decisions equal ({len(recorded)})")


# --- 8: the note reaches no model -------------------------------------------------------------------------------------

def test_8_the_note_is_in_no_prompt(tmp_path):
    s, model = _on(tmp_path)
    case = _complaint(s)
    s.staff_reply(H01, "Hello.")
    s.close_case(case.id, H01, NOTE)
    s.ask_adviser("What does the rule say about refunds for a disputed charge?")
    sent = json.dumps([m for _, msgs, _ in model.sent for m in msgs], ensure_ascii=False)
    assert len(model.sent) >= 2  # the bill answer, and the adviser's call after the close
    assert sent.count(NOTE) == 0 and "synthetic note 46" not in sent
    assert NOTE not in json.dumps(s.conversation, ensure_ascii=False)
    print(f"\n8. {len(model.sent)} model requests, the note in 0 of them and not in the conversation")


# --- the server, end to end -----------------------------------------------------------------------------------------

def test_server_s2_close_through_the_staff_routes(tmp_path):
    app, c, chat, staff = _server_chat(tmp_path)
    view = staff("GET", f"/staff/api/chat/{chat}").json()
    case = view["cases"][0]
    assert case["kind"] == "complaint" and case["can_close"] is False and view["closed_cases"] == []
    early = staff("POST", f"/staff/api/chat/{chat}/close", {"case": case["id"], "note": NOTE})
    assert early.status == 403 and early.json()["notice"] == "route_refused"  # can_close false: before the session
    staff("POST", f"/staff/api/chat/{chat}/reply", {"text": "We have removed the 45 AED charge."})
    case = staff("GET", f"/staff/api/chat/{chat}").json()["cases"][0]
    assert case["can_close"] is True
    other = ts._sign_in(app, H01, addr="127.0.0.8")  # S2's record names H-01 alone on shift (demo.json)
    done = other("POST", f"/staff/api/chat/{chat}/close", {"case": case["id"], "note": NOTE, "name": ts.H03})
    assert done.status == 200 and done.json()["notice"] == "case_closed" and done.json()["shown"] == []
    closed = _actions(ts._session(app, chat), "case_closed")
    assert closed[0]["actor"] == H01  # the signed-in name; the body's name is never read
    assert staff("GET", "/staff/api/cases").json()["cases"] == []
    view = staff("GET", f"/staff/api/chat/{chat}").json()
    assert [x["id"] for x in view["closed_cases"]] == [case["id"]] and view["closed_cases"][0]["note"] == NOTE
    customer = c("GET", f"/api/chat/{chat}").json()
    assert "closed_cases" not in customer and NOTE not in json.dumps(customer)
    print(f"\nserver: refused before reply (403), closed by {H01}, open list empty, closed_cases {view['closed_cases']}")


def test_server_a_close_refused_by_the_session_is_shown_with_its_reason(tmp_path, monkeypatch):
    app, _, chat, staff = _server_chat(tmp_path)
    staff("POST", f"/staff/api/chat/{chat}/reply", {"text": "Hello."})
    cid = staff("GET", f"/staff/api/chat/{chat}").json()["cases"][0]["id"]
    s = ts._session(app, chat)
    monkeypatch.setattr(type(s), "on_shift", lambda self: ())  # the roster changed under the open page
    r = staff("POST", f"/staff/api/chat/{chat}/close", {"case": cid, "note": NOTE})
    assert r.status == 200 and "not among the people on shift" in r.json()["refused"] and "notice" not in r.json()
    assert s.cases[-1].status == "open"
    print(f"\nsession refusal shown: {r.json()['refused']!r}")

