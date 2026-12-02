"""Final order 40: the adviser desk, a third page where a signed-in staff member asks the adviser alone. A desk chat is a
LiveSession with a customer file and no customer in it; the ask is the staff page's own ask_adviser, unchanged, so the
answer still passes the gate. Tests 1 to 7 of the order, each named `test_<n>_...`. Mock model only, no model call, no
spend. SYNTHETIC operator, subscribers and numbers. No Arabic written by the builder."""

from __future__ import annotations

import json
from datetime import datetime, timezone

import test_answer_beside_gap_36 as t36
import test_server_25a as t25a
from onyx import audit, live, server

Client, _app, _start, _sign_in, _events, _server_log = (t25a.Client, t25a._app, t25a._start, t25a._sign_in,
                                                       t25a._events, t25a._server_log)
H01 = t25a.H01
CITE = {"tool_calls": [c for c in t36._g1_calls() if c[0] == "cite"]}  # order 35b's recorded English cite
CLAUSES = ("26.16.1", "4.22.2")  # the clauses that reply was given


def _desk(staff, subscriber="S1", lang=None):
    body = {"subscriber": subscriber} if lang is None else {"subscriber": subscriber, "lang": lang}
    return staff("POST", "/staff/api/desk", body)


def _desk_id(staff, subscriber="S1"):
    r = _desk(staff, subscriber)
    assert r.status == 200, r.text
    return r.json()["id"]


# --- 1: not signed in -------------------------------------------------------------------------------------------------

def test_1_not_signed_in_the_page_is_served_and_the_desk_is_refused(tmp_path):
    app = _app(tmp_path)
    nobody = Client(app)
    page = nobody("GET", "/adviser")
    script = nobody("GET", "/static/adviser.js")
    assert page.status == 200 and page.headers["content-type"].startswith("text/html")
    assert 'id="sign-in-form"' in page.text and "/static/adviser.js" in page.text
    assert script.status == 200 and script.headers["content-type"].startswith("text/javascript")
    r = _desk(nobody)
    assert r.status == 401 and r.json() == {"notice": "not_signed_in"}
    assert not app.chats
    print(f"\nGET /adviser {page.status}, GET /static/adviser.js {script.status}; "
          f"POST /staff/api/desk not signed in: {r.status} {r.json()}")


# --- 2: signed in, a desk chat and an ask -----------------------------------------------------------------------------

def test_2_signed_in_a_desk_chat_starts_and_an_ask_returns_the_adviser_view(tmp_path):
    app = _app(tmp_path, {"chat-S1-1-adviser": CITE}, clauses=CLAUSES)
    staff = _sign_in(app)
    r = _desk(staff)
    assert r.status == 200, r.text
    desk = r.json()["id"]
    chat = app.chats[desk]
    assert chat.desk and chat.session.subscriber_id == "S1" and chat.session.lang == "en"
    assert chat.session.log_path.name.startswith("desk-S1-en-")
    assert chat.session.spend_cap_usd == app.settings.chat_usd
    assert chat.session.one_handover == live.SETTINGS["one_handover"]
    assert "onyx_visitor" not in staff.cookies and chat.owner not in staff.cookies.values()
    a = staff("POST", f"/staff/api/chat/{desk}/ask_adviser", {"text": "Which clause covers a bundle sale?"})
    assert a.status == 200, a.text
    view = a.json()["adviser"]
    assert view["answer"] == "" and [p["verb"] for p in view["proposals"]] == ["cite"]
    assert view["proposals"][0]["verdict"] in {"allow", "hold", "block"}
    events = _events(chat.session.log_path)
    calls = [e["new_value"]["call"] for e in events if e["action"] == "session_call"]
    assert calls == ["ask_adviser"]  # no customer say in a desk chat
    assert not [line for line in chat.session.conversation if line["from"] == "customer"]
    assert any(e["action"] == "gate" for e in events)
    [started] = [e for e in _server_log(app) if e["action"] == "desk_started"]
    assert started["actor"] == H01 and started["new_value"] == {"log": chat.session.log_path.name,
                                                                 "subscriber": "S1", "lang": "en"}
    print(f"\ndesk chat {chat.session.log_path.name}: session calls {calls}; adviser proposals "
          f"{[(p['verb'], p['verdict']) for p in view['proposals']]}; server event {started['new_value']} "
          f"actor {started['actor']}")


# --- 3: not on the staff page's list, and no other staff call ---------------------------------------------------------

def test_3_the_desk_chat_is_not_listed_and_reply_release_refuse_are_refused(tmp_path):
    app = _app(tmp_path)
    customer_chat = _start(Client(app, "127.0.0.21"))
    staff = _sign_in(app)
    desk = _desk_id(staff)
    listed = staff("GET", "/staff/api/cases").json()
    assert desk not in listed["chats"] and customer_chat in listed["chats"]
    assert all(c["chat"] != desk for c in listed["cases"])
    answers = {}
    for name, body in (("reply", {"text": "hello"}), ("release", {"case": "C-1", "reason": "r"}),
                       ("refuse", {"case": "C-1", "reason": "r"})):
        r = staff("POST", f"/staff/api/chat/{desk}/{name}", body)
        assert r.status == 404 and r.json() == {"notice": "not_found"}, (name, r.text)
        answers[name] = r.status
    calls = [e for e in _events(app.chats[desk].session.log_path) if e["action"] == "session_call"]
    assert calls == []  # refused before the session was called
    print(f"\n/staff/api/cases chats {len(listed['chats'])} (the customer's only); desk refused: {answers}")


# --- 4: a customer cookie cannot open the desk chat -------------------------------------------------------------------

def test_4_a_customer_cookie_cannot_open_the_desk_chat(tmp_path):
    app = _app(tmp_path)
    customer = Client(app, "127.0.0.22")
    own = _start(customer)
    desk = _desk_id(_sign_in(app))
    assert "onyx_visitor" in customer.cookies
    seen = [customer("GET", f"/api/chat/{desk}"), customer("POST", f"/api/chat/{desk}/say", {"text": "hi"})]
    assert [(r.status, r.json()) for r in seen] == [(404, {"notice": "not_found"})] * 2
    assert customer("GET", f"/api/chat/{own}").status == 200
    print(f"\na customer's cookie on the desk chat: {[r.status for r in seen]}; on its own chat: 200")


# --- 5: the counts, and the day's spend ---------------------------------------------------------------------------

def test_5_visitor_and_day_chats_are_not_raised_and_the_day_spend_check_refuses(tmp_path):
    app = _app(tmp_path, visitor_chats=1, day_chats=1)
    staff = _sign_in(app, addr="127.0.0.23")
    before = (app.day_chats(), dict(app.visitors))
    _desk_id(staff), _desk_id(staff)
    assert (app.day_chats(), dict(app.visitors)) == before == (0, {})
    assert Client(app, "127.0.0.23")("POST", "/api/chat", {"subscriber": "S1", "lang": "en"}).status == 200
    assert app.day_chats() == 1

    out = tmp_path / "spent"
    out.mkdir()
    ts = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    start = {"seq": 1, "ts": ts, "action": "run_start", "new_value": {"session": "live", "model": "claude-sonnet-5-5"}}
    reply = {"seq": 2, "ts": ts, "action": "propose",
             "model_response": {"usage": {"prompt_tokens": 0, "completion_tokens": 200_000}}}
    (out / "desk-earlier.jsonl").write_text(json.dumps(start) + "\n" + json.dumps(reply) + "\n", encoding="utf-8")
    spent = _app(tmp_path, day_usd=1.0, out=out)  # USD 2 spent today, all of it in a desk log
    assert spent.day_usd() == 2.0 and spent.day_chats() == 0  # priced, not counted as a chat
    r = _desk(_sign_in(spent))
    assert r.status == 429 and r.json()["notice"] == "cap_day_usd"
    assert not spent.chats
    [line] = t25a._cap_lines(spent, "day_usd")
    print(f"\ntwo desk chats: day chats {app.day_chats() - 1} raised, visitor counts {before[1]}; a desk log's "
          f"USD {spent.day_usd()} is in the day's spend; desk start over the day cap: {r.json()['notice']} {line}")


# --- 6: two asks in one desk chat -------------------------------------------------------------------------------------

def test_6_two_asks_in_one_desk_chat_are_in_one_log_in_order_and_replay_equal(tmp_path):
    app = _app(tmp_path, {"chat-S1-1-adviser": CITE, "chat-S1-2-adviser": CITE}, clauses=CLAUSES)
    staff = _sign_in(app)
    desk = _desk_id(staff)
    questions = ["Which clause covers a bundle sale?", "And how long may a refund take?"]
    for q in questions:
        assert staff("POST", f"/staff/api/chat/{desk}/ask_adviser", {"text": q}).status == 200
    path = app.chats[desk].session.log_path
    events = _events(path)
    asked = [e["new_value"]["text"] for e in events if e["action"] == "session_call"]
    assert asked == questions
    steps = [e["entity_id"] for e in events if e["action"] == "release_event"]
    assert steps == ["chat-S1-1", "chat-S1-2"]
    assert sorted(p.name for p in path.parent.glob("desk-*.jsonl")) == [path.name]  # one log
    assert audit.verify(path)
    recorded, replayed = live.replay(path)
    assert recorded == replayed
    print(f"\n{path.name}: asks {asked} at steps {steps}; chain whole, replay equal ({len(recorded)} decisions)")


# --- 7: a wrong subscriber ------------------------------------------------------------------------------------------

def test_7_a_wrong_subscriber_or_language_is_bad_request(tmp_path):
    app = _app(tmp_path)
    staff = _sign_in(app)
    answers = [_desk(staff, "S99"), _desk(staff, ""), _desk(staff, "S1", "fr")]
    assert [(r.status, r.json()) for r in answers] == [(400, {"notice": "bad_request"})] * 3
    assert not app.chats and not [e for e in _server_log(app) if e["action"] == "desk_started"]
    print(f"\nsubscriber S99, empty, language fr: {[r.status for r in answers]} bad_request; no chat started")
