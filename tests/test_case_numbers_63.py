"""Final order 63 (Fable, 2026-12-03; Iyas's decision of the same day): every case a staff member sees carries its own
running number across all chats, in the order the cases opened: Case 1, Case 2, Case 3. The server gives the number,
in memory, the first time it sees a case, and sends it beside the session's own id as the field `number`. The number
is display only: release, refuse and close still send the session's id (C-1) with the chat's id; no log line, no file
and no request carries it. A closed case keeps its number. A desk chat takes none. Inside the fold "The code's full
reasons" a first line names the case's id in the chat's log. onyx/live.py is not touched. Mock model only, no model
call, no spend. SYNTHETIC operator, subscribers and numbers. Every page word is read from page_text.json by code.

The page part needs playwright: run with `uv run --with playwright==1.57.0 pytest`."""

from __future__ import annotations

import json
import threading

import pytest

import test_adviser_desk_chats_40c as t40c
import test_case_close_46 as t46
import test_live_settings_24 as t24
import test_server_25a as ts

word = t40c.word
SCRIPT = {**t46.BILL_REPLY, "chat-S5-1-care": t24._own_plan()}
CLOSE_NOTE = "Charge explained and removed (synthetic note 63)."


def _keys(value, found=None) -> set[str]:
    """Every key at any depth of one JSON value."""
    found = set() if found is None else found
    if isinstance(value, dict):
        for k, v in value.items():
            found.add(k)
            _keys(v, found)
    elif isinstance(value, list):
        for v in value:
            _keys(v, found)
    return found


def _two_chats(tmp_path):
    """Chat 1: S2's complaint (order 46's bill and dispute). Chat 2: S5's own-plan hold. Each opens its case C-1."""
    app = ts._app(tmp_path, SCRIPT, clauses=ts.OWN_PLAN_CLAUSES)
    c = ts.Client(app)
    first = ts._start(c, "S2")
    assert c("POST", f"/api/chat/{first}/say", {"text": t46.BILL}).status == 200
    assert c("POST", f"/api/chat/{first}/say", {"text": t46.DISPUTE}).status == 200
    second = ts._start(c, "S5")
    assert c("POST", f"/api/chat/{second}/say", {"text": "What plan am I on?"}).status == 200
    return app, c, first, second


# --- the server -------------------------------------------------------------------------------------------------------

def test_1_two_chats_one_case_each_carry_numbers_1_and_2_and_both_ids_are_c1(tmp_path):
    app, _, first, second = _two_chats(tmp_path)
    staff = ts._sign_in(app, ts.H01)
    rows = staff("GET", "/staff/api/cases").json()["cases"]
    got = [(r["chat"], r["id"], r["kind"], r["number"]) for r in rows]
    assert got == [(first, "C-1", "complaint", 1), (second, "C-1", "hold", 2)], got
    view = staff("GET", f"/staff/api/chat/{second}").json()
    assert [(x["id"], x["number"]) for x in view["cases"]] == [("C-1", 2)]
    again = staff("GET", "/staff/api/cases").json()["cases"]
    assert [r["number"] for r in again] == [1, 2]  # a number once given never changes
    print(f"\n1. rows {got}")


def test_2_a_release_with_the_second_chats_id_and_c1_acts_on_the_second_case(tmp_path):
    app, _, first, second = _two_chats(tmp_path)
    staff = ts._sign_in(app, ts.H04)  # S5's own roster: H-04 (onyx/data/demo.json)
    r = staff("POST", f"/staff/api/chat/{second}/release", {"case": "C-1", "reason": "checked by phone (synthetic)"})
    assert r.status == 200 and r.json()["refused"] is None, r.text
    assert [c.status for c in ts._session(app, second).cases] != ["open"]
    assert [c.status for c in ts._session(app, first).cases] == ["open"]  # the first chat's C-1 is untouched
    rows = staff("GET", "/staff/api/cases").json()["cases"]
    assert [(r["chat"], r["id"], r["number"]) for r in rows] == [(first, "C-1", 1)]
    def by_staff(chat):  # the release's act, carried out under the signed-in name
        return [e for e in ts._events(ts._session(app, chat).log_path)
                if e["action"] == "act_carried_out" and e["actor"] == ts.H04]
    assert by_staff(second) and not by_staff(first)
    print(f"\n2. release on chat 2, case C-1: carried out there; open rows now {[(r['id'], r['number']) for r in rows]}")


def test_3_a_closed_case_keeps_its_number_and_a_new_case_takes_the_next(tmp_path):
    app, c, first, second = _two_chats(tmp_path)
    staff = ts._sign_in(app, ts.H01)  # S2's roster: H-01
    staff("POST", f"/staff/api/chat/{first}/reply", {"text": "We have removed the 45 AED charge."})
    r = staff("POST", f"/staff/api/chat/{first}/close", {"case": "C-1", "note": CLOSE_NOTE})
    assert r.status == 200 and r.json()["notice"] == "case_closed", r.text
    view = staff("GET", f"/staff/api/chat/{first}").json()
    assert view["cases"] == [] and [(x["id"], x["number"]) for x in view["closed_cases"]] == [("C-1", 1)]
    assert [(r["id"], r["number"]) for r in staff("GET", "/staff/api/cases").json()["cases"]] == [("C-1", 2)]
    third = ts._start(c, "S2")
    c("POST", f"/api/chat/{third}/say", {"text": t46.BILL})
    c("POST", f"/api/chat/{third}/say", {"text": t46.DISPUTE})
    rows = staff("GET", "/staff/api/cases").json()["cases"]
    assert [(r["chat"], r["id"], r["number"]) for r in rows] == [(second, "C-1", 2), (third, "C-1", 3)]
    print(f"\n3. closed C-1 of chat 1 keeps number 1; chat 3's C-1 takes 3")


def test_4_a_desk_chat_takes_no_number(tmp_path):
    app, _, first, second = _two_chats(tmp_path)
    desk = app.start_desk("S2", "en", ts.H01, "visitor")
    staff = ts._sign_in(app, ts.H01)
    r = staff("POST", f"/staff/api/chat/{desk.id}/ask_adviser", {"text": "What does the rule say about refunds?"})
    assert r.status == 200, r.text
    assert desk.snapshot["cases"] == [] and not any(chat == desk.id for chat, _ in app.case_numbers)
    assert sorted(app.case_numbers.values()) == [1, 2]
    rows = staff("GET", "/staff/api/cases").json()["cases"]
    assert [r["number"] for r in rows] == [1, 2] and desk.id not in [r["chat"] for r in rows]
    print(f"\n4. desk chat: no case, no number; numbers given {sorted(app.case_numbers.values())}")


def test_5_no_log_carries_the_number_and_case_opened_still_reads_c1(tmp_path):
    app, _, first, second = _two_chats(tmp_path)
    staff = ts._sign_in(app, ts.H01)
    staff("GET", "/staff/api/cases")
    staff("POST", f"/staff/api/chat/{first}/reply", {"text": "We have removed the 45 AED charge."})
    staff("POST", f"/staff/api/chat/{first}/close", {"case": "C-1", "note": CLOSE_NOTE})
    for chat in (first, second):
        events = ts._events(ts._session(app, chat).log_path)
        assert not any("number" in _keys(e) for e in events), chat
        assert [e["entity_id"] for e in events if e["action"] == "case_opened"] == ["C-1"]
    server_lines = ts._server_log(app)
    assert server_lines and not any("number" in _keys(e) for e in server_lines)
    print(f"\n5. two session logs and {len(server_lines)} server log lines: no key 'number'; case_opened C-1 in each")


def test_6_two_chats_finishing_at_once_never_share_a_number(tmp_path):
    app = ts._app(tmp_path, SCRIPT, clauses=ts.OWN_PLAN_CLAUSES, visitor_chats=50, visitor_messages=200,
                  day_chats=200)
    clients = [ts.Client(app, f"127.0.1.{i}") for i in range(8)]
    chats = [ts._start(c, "S5") for c in clients]
    threads = [threading.Thread(target=c, args=("POST", f"/api/chat/{chat}/say", {"text": "What plan am I on?"}))
               for c, chat in zip(clients, chats)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    rows = ts._sign_in(app, ts.H04)("GET", "/staff/api/cases").json()["cases"]
    assert len(rows) == 8 and sorted(r["number"] for r in rows) == list(range(1, 9))
    print(f"\n6. eight chats at once: numbers {sorted(r['number'] for r in rows)}, none twice")


# --- the page (the mock, as test_staff_plain_61 does it) --------------------------------------------------------------

sync_api = pytest.importorskip("playwright.sync_api")
base = t40c.base
browser = t40c.browser


def test_7_the_page_shows_case_2_sends_c1_and_the_fold_names_c1(base, browser):
    url, app = base
    t40c._customer_case(browser, url, "token-63-first")
    second = t40c._customer_case(browser, url, "token-63-second")
    ctx = t40c._context(browser, url)
    page = ctx.new_page()
    t40c._sign_in(page, "/staff")
    page.wait_for_function("() => document.querySelectorAll('#cases li').length === 2", timeout=5000)
    tiles = page.evaluate("() => [...document.querySelectorAll('#cases li .case-number')].map((e) => e.textContent)")
    assert tiles == [word("case_number").replace("{n}", "1"), word("case_number").replace("{n}", "2")]
    assert tiles == ["Case 1", "Case 2"]
    assert [c["id"] for c in app.open_cases()] == ["C-1", "C-1"]

    page.locator("#cases li button").nth(1).click()
    page.wait_for_function("() => document.querySelectorAll('#case-details article').length > 0", timeout=5000)
    box = page.evaluate("""() => {
      const a = document.querySelector('#case-details article');
      const fold = a.querySelector('details.code-reasons');
      return {head: a.querySelector('h3').textContent,
              first: [...fold.children].map((e) => e.tagName + ':' + e.textContent)[1],
              reasons: [...fold.querySelectorAll('li')].map((e) => e.textContent)};
    }""")
    case = app.chats[second].snapshot["cases"][0]
    assert box["head"] == "Case 2"
    assert box["first"] == "P:" + word("case_log_id").replace("{id}", "C-1") == "P:In this chat's log this case is C-1."
    assert box["reasons"] == case["reasons"]  # the reasons list stays word for word

    r = page.request.post(f"/staff/api/chat/{second}/reply", data={"text": "We are on it (synthetic)."})
    assert r.status == 200, r.text()
    page.wait_for_selector("#case-details form.close-form", timeout=5000)
    page.fill("#case-details form.close-form input", CLOSE_NOTE)
    with page.expect_request(lambda q: q.url.endswith(f"/staff/api/chat/{second}/close")) as sent:
        page.click("#case-details form.close-form button")
    body = json.loads(sent.value.post_data)
    assert body == {"case": "C-1", "note": CLOSE_NOTE}
    page.wait_for_selector("#closed-cases li", timeout=5000)
    line = page.evaluate("() => document.querySelector('#closed-cases li').textContent")
    assert line.startswith("Case 2, handover: closed by ") and line.endswith(CLOSE_NOTE), line
    print(f"\n7. tiles {tiles}; box {box['head']!r}, fold first line {box['first']!r}; close sent {body}; "
          f"closed line {line!r}")
    ctx.close()
