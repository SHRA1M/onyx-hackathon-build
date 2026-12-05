"""Final order 50 v2 (Fable, 2026-12-04): the judges' QR link. GET /j/<ONYX_JUDGE_KEY> signs a phone in as "Judge N"
(a staff session made as sign_in makes one) and lands it on /mizan; the live-only session switch `guest_staff` counts
the judge names as on shift in every chat, and no model reads it. Tests 1 to 10 of the order's step 5, each printing
what it measured. Mock model only, no model call, no spend. The app is reached in process through its own ASGI entry
(order 25a's small client), so every request goes through the same door a browser's would. SYNTHETIC operator,
subscribers and numbers. The key below is made up for these tests and built at run time; never a default anywhere."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

import test_case_close_46 as t46
import test_server_25a as ts
import test_site_passcode_41 as t41
from onyx import audit, kb, live, server
from onyx.model import MockModel

KEY = "made-up-judge-key-" + "k" * 16  # 34 characters, for the tests only
FULL = "All judge places are taken. Ask the team."
QR_LIB = "segno==1.6.6"


class Models:
    """The model factory: every MockModel the server makes, kept, so a test can read every request sent."""

    def __init__(self, script=None):
        self.script, self.made = script or {}, []

    def __call__(self):
        model = MockModel(self.script)
        self.made.append(model)
        return model

    def sent(self):
        return [(rid, messages) for m in self.made for rid, messages, _ in m.sent]


def _app(tmp_path, judges=2, key=KEY, site=None, models=None, clauses=("4.3", "4.4", "4.10", "4.22.1")):
    settings = server.Settings(out=tmp_path / "app")
    return server.App(settings, model_factory=models or Models(), build_retriever=lambda: ts.tls._retriever(*clauses),
                      passcode=ts.PASS, site_passcode=site, judges=judges, judge_key=key)


def _actions(app, action):
    return [e for e in ts._server_log(app) if e["action"] == action]


class Phone(ts.Client):
    """The order 25a client that also keeps every reply body and each reply's set-cookie lines."""

    def __init__(self, app, addr="127.0.0.1"):
        super().__init__(app, addr)
        self.bodies, self.set = [], []

    async def send(self, method, path, body=None, **kw):
        before = dict(self.cookies)
        r = await super().send(method, path, body, **kw)
        self.bodies.append(r.body)
        self.set.append(sorted(k for k in self.cookies if before.get(k) != self.cookies[k]))
        return r


# --- 1: --judges 0, nothing of this order exists ---------------------------------------------------------------------

def test_1_judges_0_no_address_no_field(tmp_path):
    app = _app(tmp_path, judges=0)
    c = Phone(app)
    r = c("GET", f"/j/{KEY}")
    other = c("GET", "/j/anything")
    assert r.status == other.status == 404 and c.cookies == {}
    jar = dict(c.cookies)
    chat = ts._start(c)
    start = ts._session(app, chat)._events()[0]
    # final order 72: the roster names are passed in every live chat; with --judges 0 no judge name is among them
    assert start["action"] == "run_start" and start["new_value"]["guest_staff"] == server.roster()
    assert "judges" not in ts._server_log(app)[0]["new_value"] and app.judge_names == ()
    assert ts._session(app, chat).guest_staff == tuple(server.roster())
    print(f"\n1. --judges 0: /j/<key> {r.status}, /j/anything {other.status}, cookies {jar}; run_start fields "
          f"{len(start['new_value'])}, guest_staff in run_start: no; server_start judges: absent")


# --- 2: each "not started" case ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("judges, key, site, line", [
    (2, None, None, "--judges needs ONYX_JUDGE_KEY set (24 characters or more); not started"),
    (2, "k" * 23, None, "--judges needs ONYX_JUDGE_KEY set (24 characters or more); not started"),
    (2, ts.PASS + "-staff-and-judge", None,
     "--judges needs ONYX_JUDGE_KEY different from ONYX_STAFF_PASSCODE; not started"),
    (2, "s" * 30, "s" * 30, "--judges needs ONYX_JUDGE_KEY different from ONYX_SITE_PASSCODE; not started"),
    (31, KEY, None, "--judges must be 0 to 30; not started")],
    ids=["key unset", "key 23 characters", "key is the staff passcode", "key is the site passcode", "judges 31"])
def test_2_judges_refuse_to_start(tmp_path, monkeypatch, capsys, judges, key, site, line):
    staff = key if "STAFF_PASSCODE" in line else ts.PASS
    monkeypatch.setattr(server, "staff_passcode", lambda: staff)
    monkeypatch.setattr(server, "site_passcode", lambda: site)
    monkeypatch.setattr(server, "judge_key", lambda: key)
    monkeypatch.setattr(server, "run_server", lambda *a, **k: pytest.fail("the server started"))
    assert server._cli(ts._args(public=False, out=str(tmp_path / "app"), judges=judges)) == 2
    assert capsys.readouterr().out.strip().splitlines() == [line]
    with pytest.raises(ValueError, match="not started"):  # the App refuses the same, for any other caller
        server.App(server.Settings(out=tmp_path / "app2"), model_factory=MockModel, passcode=staff,
                   build_retriever=lambda: ts.tls._retriever("4.3"), site_passcode=site, judges=judges, judge_key=key)
    print(f"\n2. {line}")


# --- 3: the right key ---------------------------------------------------------------------------------------------------

def test_3_the_right_key_signs_in_judge_1_then_judge_2_and_a_rescan_keeps_the_name(tmp_path):
    app = _app(tmp_path, judges=2, site=t41.SITE)
    one = Phone(app, "127.0.0.21")
    r = one("GET", f"/j/{KEY}")
    assert r.status == 303 and r.headers["location"] == "/mizan" and r.body == b""
    assert set(one.cookies) == {"onyx_staff", "onyx_door"}
    assert one.cookies["onyx_door"] == t41._pass_for(t41.SITE)
    page = one("GET", "/mizan")
    assert page.status == 200 and "www-authenticate" not in page.headers  # the door pass opens it, no passcode box
    assert one("GET", "/staff/api/me").json() == {"name": "Judge 1"}
    signed = _actions(app, "judge_signed_in")
    assert [(e["actor"], e["new_value"]["name"]) for e in signed] == [("Judge 1", "Judge 1")]
    assert len(signed[0]["new_value"]["visitor"]) == 16  # the hashed address, as every server log line has it
    two = Phone(app, "127.0.0.22")
    assert two("GET", f"/j/{KEY}").status == 303 and two("GET", "/staff/api/me").json() == {"name": "Judge 2"}
    token = one.cookies["onyx_staff"]
    again = one("GET", f"/j/{KEY}")
    assert again.status == 303 and one.cookies["onyx_staff"] == token and "onyx_staff" not in one.set[-1]
    assert one("GET", "/staff/api/me").json() == {"name": "Judge 1"}
    assert [e["new_value"]["name"] for e in _actions(app, "judge_signed_in")] == ["Judge 1", "Judge 2"]
    print(f"\n3. scan: {r.status} to {r.headers['location']}, cookies {sorted(one.cookies)}, /mizan {page.status} with no "
          f"passcode box, me Judge 1; second phone Judge 2; first phone again: {again.status}, same staff cookie, "
          f"still Judge 1; judge_signed_in lines {len(_actions(app, 'judge_signed_in'))}")


# --- 4: every place taken -------------------------------------------------------------------------------------------------

def test_4_a_third_phone_with_two_places_gets_the_plain_line_and_no_cookie(tmp_path):
    app = _app(tmp_path, judges=2)
    for addr in ("127.0.0.31", "127.0.0.32"):
        assert Phone(app, addr)("GET", f"/j/{KEY}").status == 303
    third = Phone(app, "127.0.0.33")
    r = third("GET", f"/j/{KEY}")
    assert r.status == 200 and r.text == FULL and r.headers["content-type"].startswith("text/plain")
    assert third.cookies == {} and "set-cookie" not in r.headers
    assert third("GET", "/staff/api/me").status == 401
    print(f"\n4. third phone: {r.status} {r.text!r}, cookies {third.cookies}, /staff/api/me 401")


# --- 5: a wrong key five times --------------------------------------------------------------------------------------------

def test_5_five_wrong_keys_wait_10_minutes_and_the_right_key_waits_too(tmp_path):
    clock = t41.Clock()
    app = _app(tmp_path, judges=2)
    app.clock = clock
    c = Phone(app, "127.0.0.41")
    wrong = [c("GET", f"/j/{KEY[:-1]}x") for _ in range(5)]
    assert [w.status for w in wrong] == [404] * 5 and all(w.body == b"" for w in wrong)
    right = c("GET", f"/j/{KEY}")
    assert right.status == 429 and c.cookies == {}
    clock.now = clock.now.replace(minute=11)  # past the 10-minute wait
    after = c("GET", f"/j/{KEY}")
    assert after.status == 303 and "onyx_staff" in c.cookies
    refused = [e for e in ts._server_log(app) if e["action"] == "judge_refused"]
    print(f"\n5. five wrong keys: {[w.status for w in wrong]}; the right key during the wait: {right.status}; after 10 "
          f"minutes: {after.status}; judge_refused lines {len(refused)}")


# --- 6: a judge answers and closes an S2 complaint ------------------------------------------------------------------------

def _judge_chat(tmp_path, judges=2, models=None):
    models = models or Models(t46.BILL_REPLY)
    app = _app(tmp_path, judges=judges, models=models, clauses=("24.10", "3.3", "16.9.2"))
    c = Phone(app, "127.0.0.51")
    chat = ts._start(c, "S2")
    assert c("POST", f"/api/chat/{chat}/say", {"text": t46.BILL}).status == 200
    assert c("POST", f"/api/chat/{chat}/say", {"text": t46.DISPUTE}).status == 200
    judge = Phone(app, "127.0.0.52")
    assert judge("GET", f"/j/{KEY}").status == 303
    return app, c, chat, judge, models


REPLY = "We have removed the 45 AED charge from your October invoice."
CLOSE_NOTE = "Charge removed, the customer agreed (synthetic note 50)."


def test_6_judge_1_replies_and_closes_on_s2_and_off_the_switch_the_name_is_refused(tmp_path):
    app, c, chat, judge, _ = _judge_chat(tmp_path)
    s = ts._session(app, chat)
    # final order 72: the roster names first, then the judge names; S2's own H-01 counted once
    assert s.guest_staff == (*server.roster(), "Judge 1", "Judge 2")
    assert s.on_shift() == (*server.roster(), "Judge 1", "Judge 2") and s.on_shift()[0] == t46.H01
    assert s._events()[0]["new_value"]["guest_staff"] == [*server.roster(), "Judge 1", "Judge 2"]
    case = judge("GET", f"/staff/api/chat/{chat}").json()["cases"][0]
    assert case["kind"] == "complaint"
    said = judge("POST", f"/staff/api/chat/{chat}/reply", {"text": REPLY})
    assert said.status == 200 and said.json() == {"shown": [REPLY], "refused": None}
    done = judge("POST", f"/staff/api/chat/{chat}/close", {"case": case["id"], "note": CLOSE_NOTE, "name": t46.H01})
    assert done.status == 200 and done.json()["notice"] == "case_closed"
    events = s._events()
    reply = [e for e in events if e["action"] == "message_to_customer" and e["new_value"]["text"] == REPLY]
    closed = [e for e in events if e["action"] == "case_closed"]
    assert reply[0]["actor"] == "Judge 1" and closed[0]["actor"] == "Judge 1"
    assert closed[0]["new_value"]["person"] == "Judge 1"
    assert c("GET", f"/api/chat/{chat}").json()["names"] == {str(len(s.conversation) - 1): "Judge 1"}
    assert audit.verify(s.log_path)
    recorded, replayed = live.replay(s.log_path)
    assert recorded == replayed
    again = live.replay_session(s.log_path, tmp_path / "replay.jsonl")
    assert again.guest_staff == s.guest_staff and again.conversation == s.conversation
    # the switch off: the same name is refused, as a name not on shift is today
    (tmp_path / "off").mkdir()
    off, _ = t46._session(tmp_path / "off", one_handover=True, case_close=True)
    off.say(t46.BILL)
    off.say(t46.DISPUTE)
    assert off.staff_reply("Judge 1", REPLY) == []
    refused = [e for e in off._events() if e["action"] == "staff_reply_refused"]
    assert refused and refused[0]["actor"] == "Judge 1" and "not among the people on shift" in refused[0]["reason"]
    assert "guest_staff" not in off._events()[0]["new_value"]
    print(f"\n6. on: reply by {reply[0]['actor']}, close by {closed[0]['actor']} (body's name ignored), the customer sees "
          f"'Judge 1' beside the line; replay equal ({len(recorded)} decisions), guest_staff replayed; off: "
          f"{refused[0]['action']} for Judge 1")


# --- 7: no way in through the sign-in form -----------------------------------------------------------------------------

def test_7_judge_1_with_the_staff_passcode_is_refused_and_the_roster_has_no_judge(tmp_path):
    app = _app(tmp_path, judges=2)
    c = Phone(app, "127.0.0.71")
    r = c("POST", "/staff/api/sign_in", {"name": "Judge 1", "passcode": ts.PASS})
    assert r.status == 403 and r.json()["notice"] == "sign_in_unknown_name" and "onyx_staff" not in c.cookies
    names = c("GET", "/api/roster").json()["names"]
    assert names and not any("Judge" in n for n in names)
    print(f"\n7. sign-in form as Judge 1: {r.status} {r.json()['notice']}; /api/roster {len(names)} names, no judge")


# --- 8: the key is in no log line and no reply body -----------------------------------------------------------------------

def test_8_the_key_is_in_no_log_and_no_reply(tmp_path):
    app, c, chat, judge, _ = _judge_chat(tmp_path)
    judge("POST", f"/staff/api/chat/{chat}/reply", {"text": REPLY})
    extra = Phone(app, "127.0.0.81")
    extra("GET", f"/j/{KEY}")
    extra("GET", f"/j/{KEY}x")
    Phone(app, "127.0.0.82")("GET", f"/j/{KEY}")  # every place taken: the plain line
    bodies = [b for p in (c, judge, extra) for b in p.bodies]
    files = sorted(p for p in tmp_path.rglob("*") if p.is_file())
    assert files and bodies
    for path in files:
        assert KEY not in path.read_text(encoding="utf-8"), path
    assert not any(KEY.encode() in b for b in bodies)
    print(f"\n8. {len(files)} files written, {len(bodies)} reply bodies: the key in none")


# --- 9: no judge name reaches a model ----------------------------------------------------------------------------------------

def test_9_no_prompt_holds_a_judge_name_or_guest_staff(tmp_path):
    app, c, chat, judge, models = _judge_chat(tmp_path)
    case = judge("GET", f"/staff/api/chat/{chat}").json()["cases"][0]
    judge("POST", f"/staff/api/chat/{chat}/reply", {"text": REPLY})
    judge("POST", f"/staff/api/chat/{chat}/ask_adviser", {"text": "What does the rule say about a disputed charge?"})
    judge("POST", f"/staff/api/chat/{chat}/close", {"case": case["id"], "note": CLOSE_NOTE})
    sent = models.sent()
    assert len(sent) >= 2  # the bill answer and the adviser's call after the judge's reply
    text = json.dumps([m for _, messages in sent for m in messages], ensure_ascii=False)
    assert "Judge" not in text and "guest_staff" not in text
    logged = [e for e in ts._session(app, chat)._events() if e["action"] in ("sent_to_provider", "release_event")]
    assert not any("Judge" in json.dumps(e.get("new_value"), ensure_ascii=False) for e in logged)
    print(f"\n9. {len(sent)} model requests ({', '.join(r for r, _ in sent)}): no judge name, no guest_staff; "
          f"{len(logged)} logged requests and releases: none either")


# --- 10: the QR script --------------------------------------------------------------------------------------------------------

def _script(*args):
    uv = shutil.which("uv")
    assert uv, "uv not found"
    return subprocess.run([uv, "run", "--no-project", "--with", QR_LIB, "python", "scripts/make_judge_qr.py", *args],
                          cwd=kb.REPO, capture_output=True, text=True, timeout=180)


def test_10_the_script_writes_both_pictures_prints_no_key_and_refuses_the_repo(tmp_path):
    env, out = tmp_path / "test.env", tmp_path / "qr"
    env.write_text("ONYX_SITE_PASSCODE=made-up-site-for-test\n", encoding="utf-8")
    r = _script("--url", "https://mizan.example.test/", "--out", str(out), "--env", str(env))
    assert r.returncode == 0, r.stdout + r.stderr
    key = [line.partition("=")[2] for line in env.read_text(encoding="utf-8").splitlines()
           if line.startswith("ONYX_JUDGE_KEY=")][0]
    lines = r.stdout.strip().splitlines()
    assert len(key) == 32 and key not in r.stdout and key not in r.stderr
    assert lines == [str((out / "mizan-judges-qr.svg").resolve()), str((out / "mizan-judges-qr.png").resolve()),
                     "https://mizan.example.test/j/" + "*" * 32, "address in the picture: equal"]
    png = (out / "mizan-judges-qr.png").read_bytes()
    width = int.from_bytes(png[16:20], "big")
    assert width >= 1200 and (out / "mizan-judges-qr.svg").stat().st_size > 0
    assert len(list(tmp_path.glob("test.env.bak-*"))) == 1  # the .env was copied before the key was written
    again = _script("--url", "https://mizan.example.test", "--out", str(tmp_path / "qr2"), "--env", str(env))
    assert again.returncode == 0 and env.read_text(encoding="utf-8").count("ONYX_JUDGE_KEY=") == 1  # kept, not made
    inside = _script("--url", "https://mizan.example.test", "--out", str(kb.REPO / "docs" / "qr-test-50"),
                     "--env", str(env))
    assert inside.returncode == 2 and "inside the repo" in inside.stdout and not (kb.REPO / "docs" / "qr-test-50").exists()
    bad = _script("--url", "mizan.example.test", "--out", str(tmp_path / "qr3"), "--env", str(env))
    assert bad.returncode == 2 and not (tmp_path / "qr3").exists()
    print(f"\n10. {QR_LIB}: svg and png ({width} px) written, printed {lines[2:]}, key not printed; a second run kept "
          f"the key; --out inside the repo: refused (exit {inside.returncode}); no https: refused")
