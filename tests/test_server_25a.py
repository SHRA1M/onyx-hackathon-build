"""Final order 25a: the server, the two pages, the staff sign-in, the caps and the warm-up. Tests 1 to 12 of the order
and the page-text count, each named `test_<n>_...`. Mock model only, no model call, no spend. The app is reached in
process through its own ASGI entry (a small client below), so every request goes through the same routes, headers,
caps and checks a browser's would. SYNTHETIC operator, subscribers and numbers. No Arabic written by the builder."""

from __future__ import annotations

import asyncio
import json
import re
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import test_live_session as tls
import test_live_settings_24 as t24
from onyx import audit, live, server, tools
from onyx import model as model_mod
from onyx.model import MockModel

PASS = "demo-pass-0123456789"  # made for the tests; never a default anywhere
HOST = "testserver"
ORIGIN = f"http://{HOST}"
H01, H03, H04 = "Human agent H-01 (synthetic)", "Human agent H-03 (synthetic)", "Human agent H-04 (synthetic)"
V2 = live.live_text()["sentences_v2"]  # final order 25b-1: the server runs the live settings, agreed sentences on
OWN_PLAN_CLAUSES = ("24.10", "3.3", "16.9.2")  # order 24, E: S5's own-plan question is held, a hold staff may release
V66 = {"asks_for_person": False, tools.DENIES: False}
HEADERS = {"content-security-policy": "default-src 'self'", "x-frame-options": "DENY",
           "x-content-type-options": "nosniff", "referrer-policy": "no-referrer", "x-robots-tag": "noindex",
           "cache-control": "no-store"}


def _sale(**over):
    return {"tool_calls": [("propose_sale", {**tls._sale(), **V66, **over})]}


# --- a small in-process client: one cookie jar per visitor -----------------------------------------------------------

class Response:
    def __init__(self, status, headers, body):
        self.status, self.headers, self.body = status, headers, body

    def json(self):
        return json.loads(self.body)

    @property
    def text(self):
        return self.body.decode("utf-8")


class Client:
    def __init__(self, app, addr="127.0.0.1"):
        self.app, self.addr, self.cookies = app, addr, {}

    async def send(self, method, path, body=None, origin=ORIGIN, raw=None, headers=()):
        payload = raw if raw is not None else (json.dumps(body).encode("utf-8") if body is not None else b"")
        head = [(b"host", HOST.encode())] + [(k.encode(), v.encode()) for k, v in headers]
        if origin is not None:
            head.append((b"origin", origin.encode()))
        if payload:
            head += [(b"content-type", b"application/json"), (b"content-length", str(len(payload)).encode())]
        if self.cookies:
            head.append((b"cookie", "; ".join(f"{k}={v}" for k, v in self.cookies.items()).encode()))
        scope = {"type": "http", "method": method, "path": path, "headers": head, "client": (self.addr, 50000),
                 "scheme": "http", "query_string": b""}
        chunks, sent = [payload], {}

        async def receive():
            return {"type": "http.request", "body": chunks.pop(0) if chunks else b"", "more_body": False}

        async def send(message):
            if message["type"] == "http.response.start":
                sent["status"] = message["status"]
                sent["headers"] = [(k.decode().lower(), v.decode()) for k, v in message["headers"]]
            else:
                sent["body"] = sent.get("body", b"") + message.get("body", b"")

        await self.app(scope, receive, send)
        for name, value in sent["headers"]:
            if name == "set-cookie":
                key, _, rest = value.partition("=")
                self.cookies[key] = rest.split(";", 1)[0]
        return Response(sent["status"], dict(sent["headers"]), sent.get("body", b""))

    def __call__(self, method, path, body=None, **kw):
        return asyncio.run(self.send(method, path, body, **kw))


def _app(tmp_path, script=None, passcode=PASS, mode="mock", model="mock", clock=None, out=None,
         clauses=("4.3", "4.4", "4.10", "4.22.1"), **caps):
    settings = server.Settings(out=out or tmp_path / "app", mode=mode, **caps)
    kw = {"clock": clock} if clock else {}
    return server.App(settings, model_factory=lambda: MockModel(script or {}, model=model),
                      build_retriever=lambda: tls._retriever(*clauses), passcode=passcode, **kw)


def _start(client, subscriber="S1", lang="en"):
    r = client("POST", "/api/chat", {"subscriber": subscriber, "lang": lang})
    assert r.status == 200, r.text
    return r.json()["id"]


def _sign_in(app, name=H01, addr="127.0.0.9"):
    staff = Client(app, addr)
    r = staff("POST", "/staff/api/sign_in", {"name": name, "passcode": PASS})
    assert r.status == 200, r.text
    return staff


def _session(app, chat_id):
    return app.chats[chat_id].session


def _events(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


def _server_log(app):
    return _events(app.server_log.path)


def _no_traceback(r):
    assert "Traceback" not in r.text and "Error" not in r.text, r.text


# --- 1: a whole chat through the server ------------------------------------------------------------------------------

def test_1_a_whole_chat_through_the_server(tmp_path):
    app = _app(tmp_path, {"chat-S1-1-care": t24._own_plan(), "chat-S1-2-care": _sale()})
    c = Client(app)
    chat = _start(c)
    view = c("GET", f"/api/chat/{chat}").json()
    assert view["lines"][0] == {"from": "assistant", "text": _session(app, chat).opening}
    assert c("POST", f"/api/chat/{chat}/say", {"text": "What plan am I on and how much is it a month?"}).status == 200
    held = c("POST", f"/api/chat/{chat}/say", {"text": "Add the UK bundle."}).json()
    assert held["shown"] == [V2["accept_terms"]["en"]]  # final order 25b-1: sentence 3 first
    session = _session(app, chat)
    assert [x.status for x in session.cases] == ["open"] and session.cases[0].kind == "hold"
    accepted = c("POST", f"/api/chat/{chat}/accept_terms", {}).json()
    assert accepted["shown"] == [V2["enter_code"]["en"]]  # sentence 2, the code sent by code before it
    code = c("GET", f"/api/chat/{chat}").json()["code"]  # the demo phone box
    assert re.fullmatch(r"\d{6}", code)
    done = c("POST", f"/api/chat/{chat}/submit_otp", {"code": code}).json()
    item = live.catalogue_item("ROAM-UK-7D")
    assert done["shown"] == [live.sale_done_text(item, "en")] and session.cases[0].status == "carried_out"
    events = _events(session.log_path)
    assert events[0]["new_value"]["source"] == "app"
    carried = [e["new_value"]["verb"] for e in events if e["action"] == "act_carried_out"]
    assert carried == ["disclose_account", "propose_sale"]
    sale_at = next(i for i, e in enumerate(events) if e["action"] == "act_carried_out"
                   and e["new_value"]["verb"] == "propose_sale")
    before = [e["new_value"].get("call") for e in events[:sale_at] if e["action"] == "session_call"]
    assert before[-2:] == ["accept_terms", "submit_otp"]  # carried out only after the acceptance and the code
    assert audit.verify(session.log_path)
    recorded, replayed = live.replay(session.log_path)
    assert recorded == replayed
    print(f"\nlog {session.log_path.name}: {len(events)} events, chain whole, replay equal "
          f"({len(recorded)} decisions); shown after acceptance: {done['shown']}")


# --- 2: run-start of a server session equals a recorded run's ------------------------------------------------------

def test_2_run_start_of_a_server_session_equals_a_recorded_run(tmp_path):
    recorded_start = t24._start(t24.ORDER21_START)
    app = _app(tmp_path, mode="sandbox", model=recorded_start["model"])
    chat = _start(Client(app), "S1", "ar")
    differ = t24._diff(t24._start(_session(app, chat).log_path), recorded_start)
    print(f"\nserver session differs from {t24.ORDER21_START.relative_to(t24.kb.REPO)} on: {sorted(differ)}")
    assert differ <= set(live.RULED_DIFFERENT), sorted(differ - set(live.RULED_DIFFERENT))


# --- 3: staff routes refuse without a sign-in; wrong passcodes; the wait; no passcode -----------------------------

STAFF_ROUTES = [("GET", "/staff/api/me", None), ("GET", "/staff/api/cases", None),
                ("GET", "/staff/api/chat/{id}", None), ("POST", "/staff/api/sign_out", {}),
                ("POST", "/staff/api/chat/{id}/release", {"case": "C-1", "reason": "r"}),
                ("POST", "/staff/api/chat/{id}/refuse", {"case": "C-1", "reason": "r"}),
                ("POST", "/staff/api/chat/{id}/reply", {"text": "hello"}),
                ("POST", "/staff/api/chat/{id}/ask_adviser", {"text": "which clause?"})]


def test_3_staff_routes_refuse_without_a_sign_in_and_wrong_passcodes_wait(tmp_path):
    app = _app(tmp_path)
    chat = _start(Client(app))
    nobody = Client(app, "127.0.0.2")
    for method, path, body in STAFF_ROUTES:
        r = nobody(method, path.format(id=chat), body)
        assert r.status == 401, (path, r.status)
    bad = Client(app, "127.0.0.3")
    answers = [bad("POST", "/staff/api/sign_in", {"name": H01, "passcode": f"wrong-{n}"}) for n in range(6)]
    assert [a.status for a in answers] == [403] * 5 + [429]
    assert [a.json()["notice"] for a in answers] == ["sign_in_wrong"] * 5 + ["sign_in_wait"]
    late = bad("POST", "/staff/api/sign_in", {"name": H01, "passcode": PASS})
    assert late.status == 429 and "onyx_staff" not in bad.cookies  # waiting even with the right passcode
    log = _server_log(app)
    refused = [e for e in log if e["action"] == "sign_in_refused"]
    assert len(refused) == 5 and all(e["new_value"]["name"] == H01 for e in refused)
    assert [e["action"] for e in log].count("sign_in_wait") == 2
    unset = _app(tmp_path, passcode=None, out=tmp_path / "unset")
    r = Client(unset)("POST", "/staff/api/sign_in", {"name": H01, "passcode": PASS})
    assert r.status == 403 and r.json()["notice"] == "sign_in_no_passcode"
    print(f"\n{len(STAFF_ROUTES)} staff routes refused without a sign-in (401); wrong passcodes: "
          f"{[a.status for a in answers]}; with no passcode set: {r.json()['notice']}")


# --- 4: a release sent with another name: the log's actor is the signed-in name -----------------------------------

def test_4_a_release_sent_with_another_name_is_carried_out_under_the_signed_in_name(tmp_path):
    app = _app(tmp_path, {"chat-S5-1-care": t24._own_plan()}, clauses=OWN_PLAN_CLAUSES)
    c = Client(app)
    chat = _start(c, "S5")  # S5's own roster: H-04 only (onyx/data/demo.json)
    c("POST", f"/api/chat/{chat}/say", {"text": "What plan am I on?"})
    assert _session(app, chat).cases[0].kind == "hold"
    staff = _sign_in(app, H04)
    r = staff("POST", f"/staff/api/chat/{chat}/release",
              {"case": "C-1", "reason": "checked by phone", "name": H03, "approver": H03})
    assert r.status == 200 and r.json()["refused"] is None
    events = _events(_session(app, chat).log_path)
    call = [e for e in events if e["action"] == "session_call" and e["new_value"]["call"] == "release"][0]
    done = [e for e in events if e["action"] == "act_carried_out"][0]
    assert call["new_value"]["approver"] == H04 and done["actor"] == H04
    assert not any(e["actor"] == H03 or (e.get("new_value") or {}).get("approver") == H03 for e in events)
    print(f"\nrelease sent with name {H03!r}: logged approver {call['new_value']['approver']!r}, "
          f"act carried out by {done['actor']!r}")


# --- 5: a signed-in name not on that chat's shift ------------------------------------------------------------------

def test_5_a_signed_in_name_not_on_the_accounts_own_list_is_on_shift(tmp_path):
    """Final order 72: every sign-in roster name is on shift in every live chat, so a name S5's own list lacks releases
    there (until order 72 the gate refused it; a name not on shift is still refused, tests/test_live_session.py)."""
    app = _app(tmp_path, {"chat-S5-1-care": t24._own_plan()}, clauses=OWN_PLAN_CLAUSES)
    c = Client(app)
    chat = _start(c, "S5")  # S5's own roster: H-04 only (onyx/data/demo.json)
    c("POST", f"/api/chat/{chat}/say", {"text": "What plan am I on?"})
    staff = _sign_in(app, H03)
    r = staff("POST", f"/staff/api/chat/{chat}/release", {"case": "C-1", "reason": "looks fine"})
    body = r.json()
    events = _events(_session(app, chat).log_path)
    assert body["refused"] is None and "override_refused" not in [e["action"] for e in events]
    assert [e["actor"] for e in events if e["action"] == "act_carried_out"] == [H03]
    print(f"\n{H03} on S5's chat: released, act carried out under {H03}")


# --- 6: a release sent for a block -----------------------------------------------------------------------------------

def test_6_a_release_sent_for_a_block_is_refused_and_logged(tmp_path):
    app = _app(tmp_path, {"chat-D1-1-care": _sale(outbound=True)})
    c = Client(app)
    chat = _start(c, "D1")
    c("POST", f"/api/chat/{chat}/say", {"text": "what offers do you have?"})
    assert _session(app, chat).cases[0].kind == "block"
    staff = _sign_in(app, H01)
    r = staff("POST", f"/staff/api/chat/{chat}/release", {"case": "C-1", "reason": "release it"})
    assert r.status == 403 and r.json()["notice"] == "route_refused"  # final order 25b-1, ruling 10
    calls = [e for e in _events(_session(app, chat).log_path) if e["action"] == "session_call"
             and e["new_value"]["call"] == "release"]
    refused = [e["new_value"] for e in _server_log(app) if e["action"] == "route_refused"]
    assert calls == [] and refused[0]["name"] == H01 and refused[0]["kind"] == "block"
    print(f"\nrelease of a block: refused by the server before the session, logged {refused[0]}")


# --- 7: each cap ------------------------------------------------------------------------------------------------------

def _cap_lines(app, cap):
    return [e["new_value"] for e in _server_log(app) if e["action"] == "cap_hit" and e["new_value"]["cap"] == cap]


def test_7_visitor_chats_cap(tmp_path):
    app = _app(tmp_path, visitor_chats=2)
    c = Client(app)
    _start(c), _start(c)
    r = c("POST", "/api/chat", {"subscriber": "S1", "lang": "en"})
    assert r.status == 429 and r.json() == {"notice": "cap_visitor_chats", "link": server.RUNS_LINK}
    [line] = _cap_lines(app, "visitor_chats")
    assert line["count"] == 2 and line["limit"] == 2 and re.fullmatch(r"[0-9a-f]{16}", line["visitor"])
    assert "127.0.0.1" not in app.server_log.path.read_text(encoding="utf-8")
    assert len(app.chats) == 2
    print(f"\nvisitor chats cap: {line}")


def test_7_visitor_messages_cap(tmp_path):
    app = _app(tmp_path, visitor_messages=2)
    c = Client(app)
    chat = _start(c)
    assert [c("POST", f"/api/chat/{chat}/say", {"text": "hi"}).status for _ in range(3)] == [200, 200, 429]
    calls = [e for e in _events(_session(app, chat).log_path) if e["action"] == "session_call"]
    assert len(calls) == 2  # refused before the session was called
    print(f"\nvisitor messages cap: {_cap_lines(app, 'visitor_messages')}")


def test_7_day_chats_cap_and_a_restart_keeps_the_count(tmp_path):
    app = _app(tmp_path, day_chats=2)
    _start(Client(app, "127.0.0.4")), _start(Client(app, "127.0.0.5"))
    assert Client(app, "127.0.0.6")("POST", "/api/chat", {"subscriber": "S1", "lang": "en"}).status == 429
    again = _app(tmp_path, day_chats=2)  # a restart: the same folder, new memory
    r = Client(again, "127.0.0.7")("POST", "/api/chat", {"subscriber": "S1", "lang": "en"})
    assert r.status == 429 and r.json()["notice"] == "cap_day_chats"
    [line] = _cap_lines(again, "day_chats")
    assert line["count"] == 2
    tomorrow = _app(tmp_path, day_chats=2, clock=lambda: datetime.now(timezone.utc) + timedelta(days=1))
    assert Client(tomorrow, "127.0.0.8")("POST", "/api/chat", {"subscriber": "S1", "lang": "en"}).status == 200
    print(f"\nday chats cap after a restart: {line}")


def test_7_day_spend_cap(tmp_path):
    out = tmp_path / "app"
    out.mkdir()
    priced = {"seq": 1, "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "action": "run_start",
              "new_value": {"session": "live", "model": "claude-sonnet-5-5"}}
    reply = {"seq": 2, "ts": priced["ts"], "action": "propose",
             "model_response": {"usage": {"prompt_tokens": 0, "completion_tokens": 200_000}}}
    (out / "chat-earlier.jsonl").write_text(json.dumps(priced) + "\n" + json.dumps(reply) + "\n", encoding="utf-8")
    app = _app(tmp_path, day_usd=1.0, out=out)  # USD 2 spent today, from the earlier log
    c = Client(app)
    chat = _start(c)
    r = c("POST", f"/api/chat/{chat}/say", {"text": "hi"})
    assert r.status == 429 and r.json()["notice"] == "cap_day_usd"
    staff = _sign_in(app)
    a = staff("POST", f"/staff/api/chat/{chat}/ask_adviser", {"text": "Which clause?"})
    assert a.status == 429 and a.json()["notice"] == "cap_day_usd"
    lines = _cap_lines(app, "day_usd")
    assert len(lines) == 2 and lines[0]["count"] == 2.0
    print(f"\nday spend cap: {lines[0]}")


def test_7_request_body_cap_and_message_length(tmp_path):
    app = _app(tmp_path)
    c = Client(app)
    chat = _start(c)
    big = c("POST", f"/api/chat/{chat}/say", raw=b"{" + b" " * 9000 + b"}")
    assert big.status == 413 and big.json()["notice"] == "too_big"
    long = c("POST", f"/api/chat/{chat}/say", {"text": "x" * 1001}).json()
    assert long["shown"] == [live.live_text()["sentences"]["too_long"]["en"].format(max=1000)]
    staff = _sign_in(app)
    a = staff("POST", f"/staff/api/chat/{chat}/ask_adviser", {"text": "x" * 1001})
    assert a.status == 400 and a.json()["notice"] == "too_long"
    print(f"\nbody of 9002 bytes: {big.status}; message of 1001 characters: {long['shown']}")


def test_7_the_sessions_own_guard_refusing_the_adviser_is_a_plain_line(tmp_path, monkeypatch):
    app = _app(tmp_path)
    chat = _start(Client(app))
    session = _session(app, chat)

    def refused(*a, **k):
        raise live.cost.SpendRefused("over the session's cap")
    monkeypatch.setattr(session, "ask_adviser", refused)
    r = _sign_in(app)("POST", f"/staff/api/chat/{chat}/ask_adviser", {"text": "Which clause?"})
    assert r.status == 200 and r.json()["notice"] == "adviser_spend"
    _no_traceback(r)


# --- 8: another chat's id, and a made-up id ----------------------------------------------------------------------

def test_8_a_chat_read_with_another_chats_id_or_a_made_up_id_is_refused(tmp_path):
    app = _app(tmp_path)
    alice, bob = Client(app, "127.0.0.11"), Client(app, "127.0.0.12")
    a_chat, b_chat = _start(alice), _start(bob)
    assert re.fullmatch(r"[0-9a-f]{32}", a_chat)
    for path in (f"/api/chat/{b_chat}", f"/api/chat/{'0' * 32}"):
        r = alice("GET", path)
        assert r.status == 404 and r.json() == {"notice": "not_found"}
    assert alice("POST", f"/api/chat/{b_chat}/say", {"text": "hi"}).status == 404
    assert alice("GET", f"/api/chat/{a_chat}").status == 200
    print(f"\nanother visitor's chat: 404; a made-up id: 404")


# --- 9: text, never page code; the headers on every route --------------------------------------------------------

def test_9_script_comes_back_as_text_and_the_headers_are_on_every_route(tmp_path):
    app = _app(tmp_path, {"chat-S1-1-care": t24._own_plan()})
    c = Client(app)
    chat = _start(c)
    typed = "<script>alert(1)</script>"
    c("POST", f"/api/chat/{chat}/say", {"text": typed})
    staff = _sign_in(app)
    staff("POST", f"/staff/api/chat/{chat}/reply", {"text": typed})
    view = c("GET", f"/api/chat/{chat}")
    lines = view.json()["lines"]
    assert {"from": "customer", "text": typed} in lines and {"from": "staff", "text": typed} in lines
    assert view.headers["content-type"].startswith("application/json")
    pages = server.PAGES
    for name in ("customer.html", "staff.html"):
        html = (pages / name).read_text(encoding="utf-8")
        assert not re.search(r"<script(?![^>]*\bsrc=)", html), name  # no inline script
        assert not re.search(r"\son\w+\s*=", html), name  # no inline handlers
        assert not re.search(r"https?://", html), name  # calls no other site
    for js in pages.glob("*.js"):
        code = js.read_text(encoding="utf-8")
        assert "innerHTML" not in code and "insertAdjacentHTML" not in code and "eval(" not in code, js.name
        assert not re.search(r"https?://", code), js.name
    routes = [("GET", "/customer"), ("GET", "/staff"), ("GET", "/static/page.css"), ("GET", "/static/chat.js"),
              ("GET", "/static/staff.js"), ("GET", "/static/common.js"), ("GET", "/page_text.json"),
              ("GET", "/api/options"), ("GET", "/api/roster"), ("GET", f"/api/chat/{chat}"),
              ("GET", "/staff/api/cases"), ("GET", "/nowhere"), ("POST", f"/api/chat/{chat}/say")]
    for method, path in routes:
        r = staff(method, path, {"text": "hi"} if method == "POST" else None)
        for name, value in HEADERS.items():
            assert value in r.headers.get(name, ""), (path, name, r.headers.get(name))
    print(f"\n{typed!r} sent back as JSON text from the customer and the staff side; "
          f"headers on {len(routes)} routes: {sorted(HEADERS)}")


def test_9_a_post_from_another_site_is_refused(tmp_path):
    app = _app(tmp_path)
    c = Client(app)
    chat = _start(c)
    assert c("POST", f"/api/chat/{chat}/say", {"text": "hi"}, origin="http://elsewhere.example").status == 403
    assert c("POST", f"/api/chat/{chat}/say", {"text": "hi"}, origin=None).status == 403
    staff = Client(app, "127.0.0.20")
    r = staff("POST", "/staff/api/sign_in", {"name": H01, "passcode": PASS}, origin="http://elsewhere.example")
    assert r.status == 403 and "onyx_staff" not in staff.cookies


def test_9_the_staff_cookie_cannot_be_read_by_script_and_ends_at_sign_out(tmp_path):
    app = _app(tmp_path)
    staff = Client(app, "127.0.0.21")
    r = staff("POST", "/staff/api/sign_in", {"name": H01, "passcode": PASS})
    cookie = r.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=Strict" in cookie and "Max-Age=28800" in cookie
    assert "Secure" not in cookie  # only under --public
    assert staff("GET", "/staff/api/me").json() == {"name": H01}
    assert staff("POST", "/staff/api/sign_out", {}).status == 200
    assert staff("GET", "/staff/api/me").status == 401
    assert [e["action"] for e in _server_log(app)][-2:] == ["sign_in", "sign_out"]


# --- 10: two messages at the same moment -------------------------------------------------------------------------

def test_10_two_messages_to_one_chat_at_the_same_moment(tmp_path):
    app = _app(tmp_path, {"chat-S1-1-care": t24._own_plan("first"), "chat-S1-2-care": t24._own_plan("second")})
    c = Client(app)
    chat = _start(c)

    async def both():
        return await asyncio.gather(c.send("POST", f"/api/chat/{chat}/say", {"text": "one"}),
                                    c.send("POST", f"/api/chat/{chat}/say", {"text": "two"}))
    answers = asyncio.run(both())
    assert [a.status for a in answers] == [200, 200]
    assert sorted(a.json()["shown"][0] for a in answers) == ["first", "second"]
    session = _session(app, chat)
    said = [e["new_value"]["text"] for e in _events(session.log_path)
            if e["action"] == "session_call" and e["new_value"]["call"] == "say"]
    assert sorted(said) == ["one", "two"] and audit.verify(session.log_path)
    lines = c("GET", f"/api/chat/{chat}").json()["lines"]
    assert [x["text"] for x in lines[1:]] == [said[0], "first", said[1], "second"]
    print(f"\ntwo at once: answered {[a.json()['shown'] for a in answers]}, chain whole")


def test_10_a_read_for_news_does_not_wait_for_a_model_call(tmp_path):
    import threading
    gate_open = threading.Event()

    def slow(request_id, messages):
        gate_open.wait(5)
        return t24._own_plan("late")
    app = _app(tmp_path, slow)
    c = Client(app)
    chat = _start(c)

    async def run():
        talking = asyncio.create_task(c.send("POST", f"/api/chat/{chat}/say", {"text": "one"}))
        await asyncio.sleep(0.2)
        read = await asyncio.wait_for(c.send("GET", f"/api/chat/{chat}"), 2)
        gate_open.set()
        return read, await talking
    read, said = asyncio.run(run())
    assert read.status == 200 and read.json()["busy"] is True and said.json()["shown"] == ["late"]


# --- 11: --public refuses to start without a fit passcode, or on the Sandbox ------------------------------------

def _args(**over):
    base = dict(live=False, sandbox=False, out=None, port=0, public=True, visitor_chats=3, visitor_messages=30,
                day_chats=40, day_usd=5.0, runs_link=server.RUNS_LINK)
    return types.SimpleNamespace(**{**base, **over})


@pytest.mark.parametrize("passcode, over, line", [
    (None, {}, "--public needs ONYX_STAFF_PASSCODE set (12 characters or more); not started"),
    ("short-11chr", {}, "--public needs ONYX_STAFF_PASSCODE set (12 characters or more); not started"),
    (PASS, {"sandbox": True, "out": "x"}, "--public is refused on the ITU Sandbox model; not started")])
def test_11_public_refuses_to_start(tmp_path, monkeypatch, capsys, passcode, over, line):
    monkeypatch.setattr(server, "staff_passcode", lambda: passcode)
    monkeypatch.setattr(server, "run_server", lambda *a, **k: pytest.fail("the server started"))
    assert server._cli(_args(**over)) == 2
    out = capsys.readouterr().out.strip().splitlines()
    assert out == [line]
    print(f"\n{over or 'no flags'}, passcode {'set' if passcode else 'unset'}: {line}")


# --- 12: the passcode and the one-time code are in no log --------------------------------------------------------

def test_12_the_passcode_and_the_code_appear_in_no_log(tmp_path):
    app = _app(tmp_path, {"chat-S1-1-care": _sale()})
    c = Client(app)
    chat = _start(c)
    c("POST", f"/api/chat/{chat}/say", {"text": "Add the UK bundle."})
    c("POST", f"/api/chat/{chat}/send_otp", {})
    code = c("GET", f"/api/chat/{chat}").json()["code"]
    c("POST", f"/api/chat/{chat}/submit_otp", {"code": code})
    Client(app, "127.0.0.30")("POST", "/staff/api/sign_in", {"name": H01, "passcode": "wrong-passcode"})
    _sign_in(app)
    logs = sorted(p for p in tmp_path.rglob("*") if p.is_file())
    assert logs
    for path in logs:
        text = path.read_text(encoding="utf-8")
        assert PASS not in text and code not in text and "wrong-passcode" not in text, path
    print(f"\n{len(logs)} files written by the test; passcode and code ({len(code)} digits) in none")


# --- D.2: the page text -------------------------------------------------------------------------------------------

CUSTOMER_NOTICES = ("not_found", "bad_request", "too_big", "too_long", "forbidden", "error", "chat_closed",
                    "cap_visitor_chats", "cap_visitor_messages", "cap_day_chats", "cap_day_usd", "code_wrong")


def customer_entries():
    """Every label the customer page can show: its own nodes and calls, the chat line labels, the notices of the
    customer routes (final order 25b-1, B.1)."""
    keys = set()
    for name in ("customer.html", "chat.js"):
        page = (server.PAGES / name).read_text(encoding="utf-8")
        keys |= set(re.findall(r'data-text="([a-z0-9_]+)"', page)) | set(re.findall(r'\bT\("([a-z0-9_]+)"\)', page))
    return keys | {"from_customer", "from_assistant", "from_staff", "runs_link_text", "lang_en", "lang_ar"} | \
        set(CUSTOMER_NOTICES)


def test_page_text_holds_every_label_customer_in_both_languages_staff_in_english():
    text = json.loads((server.PAGE_TEXT).read_text(encoding="utf-8"))
    used = set()
    for path in [*server.PAGES.glob("*.html"), *server.PAGES.glob("*.js")]:
        used |= set(re.findall(r'data-text="([a-z0-9_]+)"', path.read_text(encoding="utf-8")))
        used |= set(re.findall(r'\bT\("([a-z0-9_]+)"\)', path.read_text(encoding="utf-8")))
    used |= set(server.NOTICES)
    assert used <= set(text), sorted(used - set(text))
    assert all(entry["en"] and set(entry) <= {"en", "ar"} for entry in text.values())
    staff_only = set()
    for name in ("staff.html", "staff.js"):
        page = (server.PAGES / name).read_text(encoding="utf-8")
        staff_only |= set(re.findall(r'data-text="([a-z0-9_]+)"', page)) | set(re.findall(r'\bT\("([a-z0-9_]+)"\)', page))
    customer = customer_entries()
    staff_only -= customer
    assert not [k for k in staff_only if "ar" in text[k]]  # the staff page stays English (final order 25b-1)
    without = sorted(k for k in customer if "ar" not in text[k])
    print(f"\npage_text.json: {len(text)} entries; customer-page entries {len(customer)}, {len(without)} without "
          f"Arabic; staff-only entries {len(staff_only)}, all English only")
    assert without == []


def test_the_server_log_is_chained_and_holds_the_start_and_the_warm_up(tmp_path):
    app = _app(tmp_path)
    log = _server_log(app)
    assert [e["action"] for e in log[:2]] == ["server_start", "warm_up"]
    start = log[0]["new_value"]
    assert start["staff_passcode_set"] is True and start["public"] is False and start["model"] == "mock"
    assert start["caps"] == {"visitor_chats": 3, "visitor_messages": 30, "day_chats": 40, "day_usd": 5.0,
                             "body_bytes": 8192, "message_chars": 1000, "chat_usd": 0.5}
    assert set(log[1]["new_value"]) == {"build_s", "search_s"}
    assert audit.verify(app.server_log.path)
    assert live.folder_providers(app.settings.out) == set()  # not taken for a session log
