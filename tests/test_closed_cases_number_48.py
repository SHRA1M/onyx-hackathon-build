"""Final order 48 (Fable, 2026-12-02): on the staff page the closed cases of the open chat show as a button that
carries their number ("Closed cases: N"). One closed case: its line shows under the button. Two or more: the lines
are folded away until the button is clicked; a second click folds them again. The fold survives the page's own
refresh and resets when another chat is opened. Page only: the server's closed_cases list is drawn as sent.

The real server (onyx/server.py) on a free local port with a mock model whose care step returns no tool call (so each
customer message is handed to a person, as tests/test_adviser_desk_chats_40c.py does), the cases replied to and closed
through the staff routes, and the page in the headless Chromium the walk scripts use. Mock only, no model call, no
spend. SYNTHETIC operator, subscribers and numbers. No page word is written here: every expected line is read from
page_text.json by code.

Needs playwright: run with `uv run --with playwright==1.57.0 pytest` (docs/report-back/order48/chunk48.sh)."""

from __future__ import annotations

import socket
import threading
import time

import pytest

import test_adviser_desk_chats_40c as t40c
import test_server_25a as t25a
from onyx import server
from onyx.model import MockModel

sync_api = pytest.importorskip("playwright.sync_api")
NOTE = "Closed in the order 48 test (synthetic note)."
REFRESH = 1700  # ms: one of the page's 1.5 s refreshes, and a little


def count_line(n: int) -> str:
    return t40c.word("closed_cases_count").replace("{n}", str(n))


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    import uvicorn

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    settings = server.Settings(out=tmp_path_factory.mktemp("logs"), mode="mock", visitor_chats=50,
                               visitor_messages=200, day_chats=200)
    app = server.App(settings, model_factory=lambda: MockModel(t40c.reply),
                     build_retriever=lambda: t25a.tls._retriever("4.3", "4.4", "4.10", "4.22.1"), passcode=t25a.PASS)
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", access_log=False, lifespan="on")
    srv = uvicorn.Server(config)
    threading.Thread(target=srv.run, daemon=True).start()
    for _ in range(100):
        if srv.started:
            break
        time.sleep(0.1)
    yield f"http://127.0.0.1:{port}", app
    srv.should_exit = True


@pytest.fixture(scope="module")
def browser():
    if not t40c.CHROME.exists():
        pytest.skip("the walk scripts' Chromium is not on this machine")
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(t40c.CHROME))
        yield b
        b.close()


class Chat:
    """One S2 customer chat, kept open so the customer can write again after a close."""

    def __init__(self, browser, url):
        self.ctx = t40c._context(browser, url)
        r = self.ctx.request.post("/api/chat", data={"subscriber": "S2", "lang": "en"})
        assert r.status == 200, r.text()
        self.id = r.json()["id"]

    def say(self, text: str):
        r = self.ctx.request.post(f"/api/chat/{self.id}/say", data={"text": text})
        assert r.status == 200, r.text()


def _close_open_case(staff, chat: Chat):
    """The signed-in person replies, then closes the chat's one open case with a note."""
    r = staff.request.post(f"/staff/api/chat/{chat.id}/reply", data={"text": "We have looked at it (synthetic)."})
    assert r.status == 200, r.text()
    open_cases = [c for c in staff.request.get(f"/staff/api/chat/{chat.id}").json()["cases"] if c["can_close"]]
    assert len(open_cases) == 1, open_cases
    r = staff.request.post(f"/staff/api/chat/{chat.id}/close", data={"case": open_cases[0]["id"], "note": NOTE})
    assert r.status == 200 and r.json()["notice"] == "case_closed", r.text()


def _chat_with_closed(browser, url, staff, n: int, open_after: bool) -> Chat:
    chat = Chat(browser, url)
    for i in range(n):
        chat.say(f"{t40c.SAY} ({i + 1})")
        _close_open_case(staff, chat)
    if open_after:
        chat.say("one more thing (synthetic)")  # a new hand-over: the chat is listed again
    return chat


def _open(page, staff, chat: Chat):
    """Clicks "Open" on the chat's row in the page's own case list (the rows follow GET /staff/api/cases)."""
    page.wait_for_timeout(REFRESH)
    listed = staff.request.get("/staff/api/cases").json()["cases"]
    row = [c["chat"] for c in listed].index(chat.id)
    page.locator("#cases li button").nth(row).click()
    page.wait_for_selector("#case-view:not([hidden])")
    page.wait_for_timeout(REFRESH)


def _closed(page):
    return page.evaluate("""() => {
      const box = document.querySelector('#closed-cases');
      const button = box.querySelector('button');
      const seen = (e) => !e.hidden && e.offsetParent !== null;
      return {button: button && button.textContent, expanded: button && button.getAttribute('aria-expanded'),
              type: button && button.type, lines: [...box.querySelectorAll('li')].length,
              visible: [...box.querySelectorAll('li')].filter(seen).map((e) => e.textContent)};
    }""")


def _server_lines(staff, chat: Chat) -> list[str]:
    """The closed cases as the server sent them, in its order, as the case numbers each page line starts with (final
    order 63: "Case 2")."""
    return ["Case " + str(c["number"]) for c in staff.request.get(f"/staff/api/chat/{chat.id}").json()["closed_cases"]]


@pytest.fixture(scope="module")
def staff_page(base, browser):
    url, _ = base
    ctx = t40c._context(browser, url)
    page = ctx.new_page()
    errors: list[str] = []
    page.on("console", lambda m: m.type == "error" and errors.append(m.text))
    page.on("pageerror", lambda e: errors.append(str(e)))
    t40c._sign_in(page, "/staff")
    page.wait_for_timeout(REFRESH)
    errors.clear()  # the page's own sign-in check answers 401 before the sign-in; only errors after it count
    yield ctx, page, errors
    ctx.close()


def test_1_no_closed_case_no_button(base, browser, staff_page):
    url, _ = base
    staff, page, errors = staff_page
    chat = _chat_with_closed(browser, url, staff, 0, open_after=True)
    _open(page, staff, chat)
    shown = _closed(page)
    assert shown == {"button": None, "expanded": None, "type": None, "lines": 0, "visible": []}
    assert page.locator("#case-details article").count() == 1 and errors == []
    print(f"\n1. no closed case: {shown}")


def test_2_one_closed_case_the_button_and_its_line_show(base, browser, staff_page):
    url, _ = base
    staff, page, errors = staff_page
    chat = _chat_with_closed(browser, url, staff, 1, open_after=True)
    _open(page, staff, chat)
    shown = _closed(page)
    assert shown["button"] == count_line(1) == "Closed cases: 1" and shown["type"] == "button"
    assert shown["expanded"] == "true" and len(shown["visible"]) == 1
    assert shown["visible"][0].startswith(_server_lines(staff, chat)[0] + ", ") and NOTE in shown["visible"][0]
    assert errors == []
    print(f"\n2. one closed case: {shown['button']!r}, aria-expanded {shown['expanded']}, line {shown['visible']}")


def test_3_three_closed_cases_fold_and_a_click_opens_then_folds(base, browser, staff_page):
    url, _ = base
    staff, page, errors = staff_page
    chat = _chat_with_closed(browser, url, staff, 3, open_after=True)
    _open(page, staff, chat)
    folded = _closed(page)
    assert folded["button"] == count_line(3) == "Closed cases: 3" and folded["expanded"] == "false"
    assert folded["lines"] == 3 and folded["visible"] == []
    page.locator("#closed-cases button").click()
    opened = _closed(page)
    ids = _server_lines(staff, chat)
    assert opened["expanded"] == "true" and len(opened["visible"]) == 3 == len(ids)
    assert [line.split(",")[0] for line in opened["visible"]] == ids  # in the order the server sent
    page.locator("#closed-cases button").click()
    again = _closed(page)
    assert again["expanded"] == "false" and again["visible"] == [] and errors == []
    print(f"\n3. three closed: {folded['button']!r} folded ({folded['visible']}); click: {opened['visible']}; "
          f"second click: {again['visible']}")


def test_4_the_fold_survives_refreshes_and_resets_on_another_chat(base, browser, staff_page):
    url, _ = base
    staff, page, errors = staff_page
    first = _chat_with_closed(browser, url, staff, 2, open_after=True)
    second = _chat_with_closed(browser, url, staff, 2, open_after=True)
    _open(page, staff, first)
    assert _closed(page)["expanded"] == "false"
    page.locator("#closed-cases button").click()
    page.wait_for_timeout(2 * REFRESH)  # two refreshes
    after_refresh = _closed(page)
    assert after_refresh["expanded"] == "true" and len(after_refresh["visible"]) == 2
    _close_open_case(staff, first)  # the case list changes: the page draws the closed cases again
    page.wait_for_function("() => document.querySelector('#closed-cases button').textContent.endsWith(': 3')",
                           timeout=5000)
    redrawn = _closed(page)
    assert redrawn["button"] == count_line(3) and redrawn["expanded"] == "true" and len(redrawn["visible"]) == 3
    _open(page, staff, second)
    other = _closed(page)
    assert other["button"] == count_line(2) and other["expanded"] == "false" and other["visible"] == []
    first.say("and another thing (synthetic)")  # listed again, so it can be opened again from the list
    _open(page, staff, first)
    back = _closed(page)
    assert back["button"] == count_line(3) and back["expanded"] == "false" and back["visible"] == []
    assert errors == []
    print(f"\n4. opened, two refreshes: {after_refresh['expanded']}; redrawn at 3: {redrawn['expanded']}; "
          f"another chat: {other['button']!r} {other['expanded']}; back to the first: {back['expanded']}")
