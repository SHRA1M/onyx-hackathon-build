"""Final order 41 v2 (with order 41): one passcode at the door of the whole site, and a 30-day door pass once a person
is in. Tests 1 to 12 of the two orders, each named `test_<n>_...`, each printing one line. Mock model only, no model
call, no spend. The app is reached in process through its own ASGI entry (order 25a's small client), so every request
goes through the same door a browser's would. SYNTHETIC operator, subscribers and numbers. The passcodes are made for
these tests only; never a default anywhere."""

from __future__ import annotations

import base64
import hashlib
import hmac
from datetime import datetime, timedelta, timezone

import pytest

import test_live_session as tls
import test_server_25a as t25
from onyx import server
from onyx.model import MockModel

SITE = "site-pass-0123"  # made for the tests; 14 characters
REALM = 'Basic realm="Mizan demo", charset="UTF-8"'
PATHS = ("/customer", "/staff", "/static/page.css", "/api/options", "/staff/api/me")


def _basic(passcode, user="judge"):
    return ("authorization", "Basic " + base64.b64encode(f"{user}:{passcode}".encode("utf-8")).decode("ascii"))


def _pass_for(passcode):
    return hmac.new(passcode.encode("utf-8"), b"onyx-door-v1", hashlib.sha256).hexdigest()


class Clock:
    def __init__(self):
        self.now = datetime(2026, 12, 2, 10, 0, tzinfo=timezone.utc)

    def __call__(self):
        return self.now


def _app(tmp_path, site=SITE, public=False, clock=None, out=None):
    settings = server.Settings(out=out or tmp_path / "app", public=public)
    kw = {"clock": clock} if clock else {}
    return server.App(settings, model_factory=lambda: MockModel({}),
                      build_retriever=lambda: tls._retriever("4.3", "4.4", "4.10", "4.22.1"), passcode=t25.PASS,
                      site_passcode=site, **kw)


def _log_text(app):
    return app.server_log.path.read_text(encoding="utf-8")


def _actions(app, action):
    return [e["new_value"] for e in t25._server_log(app) if e["action"] == action]


def _door(client, passcode=SITE):
    """One request with the passcode: the reply sets the pass, kept in the client's jar."""
    r = client("GET", "/customer", headers=[_basic(passcode)])
    assert r.status == 200, r.text
    return r


# --- 1: no site passcode, not public: as today ----------------------------------------------------------------------

def test_1_unset_and_not_public_every_path_as_today(tmp_path):
    app = _app(tmp_path, site=None)
    c = t25.Client(app)
    page, api = c("GET", "/customer"), c("GET", "/api/options")
    assert page.status == 200 and "<html" in page.text.lower()
    assert api.status == 200 and "subscribers" in api.json()
    assert "onyx_door" not in c.cookies and "www-authenticate" not in page.headers
    start = t25._server_log(app)[0]["new_value"]
    assert start["site_passcode_set"] is False
    print(f"\nunset: / {page.status}, /api/options {api.status}, no door cookie, server_start site_passcode_set False")


# --- 2: set, no header: 401 with the browser's box on every kind of path --------------------------------------------

def test_2_set_and_no_header_gives_401_on_every_kind_of_path(tmp_path):
    app = _app(tmp_path)
    c = t25.Client(app)
    got = []
    for path in PATHS:
        r = c("GET", path)
        assert r.status == 401, (path, r.status)
        assert r.headers["www-authenticate"] == REALM
        assert r.headers["content-type"].startswith("text/plain") and len(r.text.strip().splitlines()) == 1
        got.append(r.status)
    assert t25._server_log(app)[0]["new_value"]["site_passcode_set"] is True
    assert _actions(app, "site_refused") == []  # no header is not a wrong try
    print(f"\nset, no header: {dict(zip(PATHS, got))}, each with {REALM}")


# --- 3: the right passcode with any user name passes; a wrong one is 401 ---------------------------------------------

def test_3_the_right_passcode_with_any_name_passes_and_a_wrong_one_is_401(tmp_path):
    app = _app(tmp_path)
    names = ("judge", "", "anyone at all")
    for name in names:
        r = t25.Client(app)("GET", "/api/options", headers=[_basic(SITE, name)])
        assert r.status == 200, (name, r.status)
    wrong = t25.Client(app, "127.0.0.2")("GET", "/api/options", headers=[_basic("not-the-passcode")])
    assert wrong.status == 401 and wrong.headers["www-authenticate"] == REALM
    refused = _actions(app, "site_refused")
    assert len(refused) == 1 and refused[0]["why"] == "wrong" and len(refused[0]["visitor"]) == 16
    entered = _actions(app, "site_entered")
    assert len(entered) == 1  # once per address per day: three right requests from one address
    print(f"\nright passcode with names {list(names)}: 200 each; wrong: 401; site_entered {len(entered)}, "
          f"site_refused {[x['why'] for x in refused]}")


# --- 4: five wrong inside 10 minutes: a 10-minute wait ---------------------------------------------------------------

def test_4_five_wrong_then_a_wait_then_the_door_opens_again(tmp_path):
    clock = Clock()
    app = _app(tmp_path, clock=clock)
    c = t25.Client(app, "127.0.0.3")
    statuses = []
    for _ in range(5):
        clock.now += timedelta(seconds=30)
        statuses.append(c("GET", "/customer", headers=[_basic("wrong-passcode")]).status)
    assert statuses == [401] * 5
    during = c("GET", "/customer", headers=[_basic(SITE)])
    assert during.status == 429 and during.headers["content-type"].startswith("text/plain")
    other = t25.Client(app, "127.0.0.4")("GET", "/customer", headers=[_basic(SITE)])
    assert other.status == 200  # the wait is per address
    clock.now += timedelta(seconds=599)
    assert c("GET", "/customer", headers=[_basic(SITE)]).status == 429
    clock.now += timedelta(seconds=2)
    after = c("GET", "/customer", headers=[_basic(SITE)])
    assert after.status == 200
    whys = [x["why"] for x in _actions(app, "site_refused")]
    assert whys == ["wrong"] * 5 + ["waiting"] * 2
    print(f"\nfive wrong {statuses}; right passcode during the wait {during.status}, at 599 s 429, "
          f"after 601 s {after.status}; another address 200; site_refused {whys}")


# --- 5: --public refuses to start without a fit site passcode --------------------------------------------------------

@pytest.mark.parametrize("site, line", [
    (None, "--public needs ONYX_SITE_PASSCODE set (8 characters or more); not started"),
    ("short7c", "--public needs ONYX_SITE_PASSCODE set (8 characters or more); not started"),
    (t25.PASS, "--public needs ONYX_SITE_PASSCODE different from ONYX_STAFF_PASSCODE; not started")])
def test_5_public_refuses_to_start_without_a_fit_site_passcode(monkeypatch, capsys, site, line):
    monkeypatch.setattr(server, "staff_passcode", lambda: t25.PASS)
    monkeypatch.setattr(server, "site_passcode", lambda: site)
    monkeypatch.setattr(server, "run_server", lambda *a, **k: pytest.fail("the server started"))
    assert server._cli(t25._args()) == 2
    out = capsys.readouterr().out.strip().splitlines()
    assert out == [line]
    print(f"\nsite passcode {'unset' if site is None else f'{len(site)} characters'}: {line}")


# --- 6: the passcode is in no log line ------------------------------------------------------------------------------

def test_6_the_site_passcode_and_its_header_are_in_no_log(tmp_path):
    clock = Clock()
    app = _app(tmp_path, clock=clock)
    c = t25.Client(app, "127.0.0.5")
    _door(c)
    other = t25.Client(app, "127.0.0.6")
    for _ in range(6):
        other("GET", "/api/options", headers=[_basic(SITE + "x")])
    assert [x["why"] for x in _actions(app, "site_refused")] == ["wrong"] * 5 + ["waiting"]
    text = _log_text(app)
    header = _basic(SITE)[1]
    for secret in (SITE, header, header.split(" ", 1)[1], SITE + "x"):
        assert secret not in text
    print(f"\nserver log {app.server_log.path.name}: {len(text.splitlines())} lines; the passcode, a wrong one and "
          f"the Basic header: in none")


# --- 7: the door is not a staff sign-in ------------------------------------------------------------------------------

def test_7_signed_in_as_staff_a_staff_route_still_needs_the_staff_cookie(tmp_path):
    app = _app(tmp_path)
    staff = t25.Client(app, "127.0.0.7")
    _door(staff)
    r = staff("POST", "/staff/api/sign_in", {"name": t25.H01, "passcode": t25.PASS})
    assert r.status == 200
    assert staff("GET", "/staff/api/me").json() == {"name": t25.H01}
    staff.cookies.pop("onyx_staff")
    without = staff("GET", "/staff/api/me")
    assert without.status == 401 and without.json() == {"notice": "not_signed_in"}
    print(f"\npast the door, signed in: /staff/api/me {t25.H01!r}; staff cookie dropped: {without.status} "
          f"{without.json()}")


# --- 8: the door pass and its attributes -----------------------------------------------------------------------------

@pytest.mark.parametrize("public", [False, True])
def test_8_the_right_passcode_sets_the_door_pass(tmp_path, public):
    app = _app(tmp_path, public=public)
    c = t25.Client(app)
    r = _door(c)
    cookie = r.headers["set-cookie"]
    parts = cookie.split("; ")
    assert parts[0] == f"onyx_door={_pass_for(SITE)}"
    assert set(parts[1:]) == {"Path=/", "HttpOnly", "SameSite=Lax", "Max-Age=2592000"} | ({"Secure"} if public else set())
    again = c("GET", "/static/page.css", headers=[_basic(SITE)])  # carries a valid pass: not set again
    assert again.status == 200 and "set-cookie" not in again.headers
    print(f"\npublic {public}: {cookie.replace(_pass_for(SITE), '<pass>')}; set once")


# --- 9: the pass alone opens the door, not the staff side -----------------------------------------------------------

def test_9_the_pass_alone_opens_the_door_but_is_no_staff_sign_in(tmp_path):
    app = _app(tmp_path)
    c = t25.Client(app)
    c.cookies["onyx_door"] = _pass_for(SITE)
    got = {path: c("GET", path).status for path in ("/customer", "/static/page.css", "/api/options")}
    assert set(got.values()) == {200}
    me = c("GET", "/staff/api/me")
    assert me.status == 401 and me.json() == {"notice": "not_signed_in"}
    chat = t25._start(c)  # a POST through the door by the pass alone
    print(f"\npass, no header: {got}; /staff/api/me {me.status} {me.json()}; a chat started ({len(chat)} chars id)")


# --- 10: a bad pass is no pass, and not a wrong try ------------------------------------------------------------------

def test_10_a_bad_pass_is_401_and_never_a_wrong_try(tmp_path):
    app = _app(tmp_path)
    good = _pass_for(SITE)
    bad = {"another passcode": _pass_for("another-pass-99"), "empty": "", "cut": good[:32]}
    c = t25.Client(app, "127.0.0.8")
    statuses = []
    for _ in range(2):
        for value in bad.values():
            c.cookies["onyx_door"] = value
            r = c("GET", "/customer")
            assert r.headers.get("www-authenticate") == REALM
            statuses.append(r.status)
    assert statuses == [401] * 6  # the sixth is still 401, not 429
    assert _actions(app, "site_refused") == []
    c.cookies.pop("onyx_door")
    assert c("GET", "/customer", headers=[_basic(SITE)]).status == 200
    print(f"\nbad passes {list(bad)}, twice each: {statuses}; none counted as a wrong try; the passcode then 200")


# --- 11: a restart keeps the pass; a new passcode ends it ------------------------------------------------------------

def test_11_a_restart_keeps_the_pass_and_a_new_passcode_ends_it(tmp_path):
    first = _app(tmp_path, out=tmp_path / "one")
    c = t25.Client(first)
    _door(c)
    old = c.cookies["onyx_door"]
    same = t25.Client(_app(tmp_path, out=tmp_path / "two"))
    same.cookies["onyx_door"] = old
    kept = same("GET", "/api/options").status
    changed = t25.Client(_app(tmp_path, site="a-new-site-pass", out=tmp_path / "three"))
    changed.cookies["onyx_door"] = old
    ended = changed("GET", "/api/options")
    assert kept == 200 and ended.status == 401 and ended.headers["www-authenticate"] == REALM
    print(f"\nrestart, same passcode: {kept}; restart, new passcode: {ended.status}")


# --- 12: the pass's value is in no log line --------------------------------------------------------------------------

def test_12_the_pass_is_in_no_log(tmp_path):
    app = _app(tmp_path)
    c = t25.Client(app, "127.0.0.9")
    _door(c)
    value = c.cookies["onyx_door"]
    for path in PATHS:
        c("GET", path)
    c.cookies["onyx_door"] = value[:40]
    c("GET", "/customer")
    text = _log_text(app)
    assert value not in text and value[:40] not in text
    entered = _actions(app, "site_entered")
    assert len(entered) == 1 and set(entered[0]) == {"visitor", "by"}
    print(f"\nserver log: {len(text.splitlines())} lines, the pass in none; site_entered once: {entered[0]['by']}")
