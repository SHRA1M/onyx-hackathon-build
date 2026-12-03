"""Final order 40c: the adviser desk lists the open customer chats; "Open" goes to /staff#chat=<id>, where the staff page
opens that chat. The real server (onyx/server.py) on a free local port, a mock model whose care step returns no tool
call (so the step is handed to a person and the chat has a case, as walk_beside_gap_36.py does), and the pages in the
headless Chromium the walk scripts use. Mock only, no model call, no spend. SYNTHETIC operator, subscribers and numbers.
No page word is written here: every expected line is read from page_text.json by code.

Needs playwright: the suite runs this file with `uv run --with playwright==1.57.0 pytest` (order40c-suite/chunk.sh)."""

from __future__ import annotations

import json
import socket
import threading
import time
from pathlib import Path

import pytest

import test_server_25a as t25a
from onyx import server
from onyx.model import MockModel

sync_api = pytest.importorskip("playwright.sync_api")
CHROME = Path.home() / "AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe"  # as the walk scripts
WORDS = json.loads(server.PAGE_TEXT.read_text(encoding="utf-8"))
SAY = "I want to talk to a person"  # any text: the mock care step returns nothing, so the chat is handed to a person


def word(key: str) -> str:
    return WORDS[key]["en"]


def reply(request_id: str, messages, tools=None):
    if "-adviser" in request_id:
        return {"text": "no tool call"}
    return {}


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    import uvicorn

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    settings = server.Settings(out=tmp_path_factory.mktemp("logs"), mode="mock", visitor_chats=50,
                               visitor_messages=200, day_chats=200)
    app = server.App(settings, model_factory=lambda: MockModel(reply),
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
    if not CHROME.exists():
        pytest.skip("the walk scripts' Chromium is not on this machine")
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROME))
        yield b
        b.close()


def _context(browser, url):
    return browser.new_context(viewport={"width": 1366, "height": 768}, base_url=url,
                               extra_http_headers={"origin": url})


def _sign_in(page, path):
    page.goto(path)
    page.wait_for_selector("#name option", state="attached")
    page.select_option("#name", t25a.H01)
    page.fill("#passcode", t25a.PASS)
    page.click("#sign-in-form button[type=submit]")
    page.wait_for_selector("#who:not([hidden])")


def _customer_case(browser, url, token="") -> str:
    """A customer chat handed to a person: one open case. Returns its chat id. The token makes its line findable."""
    ctx = _context(browser, url)
    r = ctx.request.post("/api/chat", data={"subscriber": "S2", "lang": "en"})
    assert r.status == 200, r.text()
    chat = r.json()["id"]
    r = ctx.request.post(f"/api/chat/{chat}/say", data={"text": f"{SAY} {token}".strip()})
    assert r.status == 200, r.text()
    ctx.close()
    return chat


def _desk_state(page):
    return page.evaluate("""() => {
      const q = (s) => document.querySelector(s);
      const shown = (s) => { const e = q(s); return !!e && !e.hidden && e.offsetParent !== null; };
      return {block: shown('#desk-chats'), heading: q('#desk-chats h2') && q('#desk-chats h2').textContent,
              count: shown('#desk-chats-count') ? q('#desk-chats-count').textContent : null,
              none: shown('#desk-no-chats') ? q('#desk-no-chats').textContent : null,
              note: q('#desk-chats-note') && q('#desk-chats-note').textContent,
              rows: [...document.querySelectorAll('#desk-cases li')].map((e) => e.firstChild.textContent.trim()),
              buttons: [...document.querySelectorAll('#desk-cases li button')].map((e) => e.textContent),
              desk_chat: shown('#desk-chat')};
    }""")


def test_1_the_desk_list_is_empty_with_no_case_then_counts_chats_and_draws_one_row_per_case(base, browser):
    url, app = base
    ctx = _context(browser, url)
    page = ctx.new_page()
    _sign_in(page, "/adviser")
    page.wait_for_function("() => !document.querySelector('#desk-no-chats').hidden")
    empty = _desk_state(page)
    assert empty["block"] and empty["desk_chat"] and empty["heading"] == word("desk_chats_heading")
    assert empty["none"] == word("desk_no_chats") and empty["count"] is None and empty["rows"] == []
    assert empty["note"] == word("desk_chats_note")
    first = _customer_case(browser, url)
    page.wait_for_function("() => document.querySelectorAll('#desk-cases li').length === 1", timeout=5000)
    one = _desk_state(page)
    assert one["count"] == word("desk_chats_count_one") and one["none"] is None
    assert one["buttons"] == [word("open_case")]
    second = _customer_case(browser, url)
    page.wait_for_function("() => document.querySelectorAll('#desk-cases li').length === 2", timeout=5000)
    two = _desk_state(page)
    assert two["count"] == word("desk_chats_count").replace("{n}", "2")
    cases = [c for chat in (first, second) for c in app.chats[chat].snapshot["cases"]]
    assert len(two["rows"]) == len(cases) == 2
    print(f"\nno case: {empty['none']!r}, rows {empty['rows']}; one: {one['count']!r} {one['rows']}; "
          f"two: {two['count']!r} {two['rows']}")
    ctx.close()


def test_2_a_desk_chat_never_appears_in_the_desk_list(base, browser):
    url, app = base
    ctx = _context(browser, url)
    page = ctx.new_page()
    _sign_in(page, "/adviser")
    page.wait_for_timeout(1700)  # one refresh
    before = _desk_state(page)["rows"]
    r = ctx.request.post("/staff/api/desk", data={"subscriber": "S1", "lang": "en"})
    assert r.status == 200, r.text()
    desk = r.json()["id"]
    page.wait_for_timeout(3200)  # two refreshes
    after = _desk_state(page)["rows"]
    listed = ctx.request.get("/staff/api/cases").json()
    assert after == before and desk not in listed["chats"] and all(c["chat"] != desk for c in listed["cases"])
    print(f"\ndesk chat {desk}: rows before {len(before)}, after {len(after)}; not in chats")
    ctx.close()


def test_3_staff_address_with_a_listed_chat_opens_it_and_the_fragment_is_removed(base, browser):
    url, app = base
    chat = _customer_case(browser, url, "token-listed")
    ctx = _context(browser, url)
    page = ctx.new_page()
    _sign_in(page, "/staff")
    page.goto("about:blank")  # the check runs on load; a fragment change alone does not reload the page
    page.goto(f"/staff#chat={chat}")
    page.wait_for_function("() => document.querySelector('#staff-lines').textContent.includes('token-listed')",
                           timeout=5000)
    page.wait_for_selector("#case-view:not([hidden])", timeout=5000)
    page.wait_for_function("() => document.querySelectorAll('#case-details article').length > 0", timeout=5000)
    shown = page.evaluate("""() => ({hash: location.hash, href: location.href,
      cases: [...document.querySelectorAll('#case-details h3')].map((e) => e.textContent)})""")
    expected = ["Case " + str(c["number"]) for c in app.chats[chat].snapshot["cases"]]  # final order 63
    assert shown["hash"] == "" and "#" not in shown["href"] and shown["cases"] == expected
    print(f"\n/staff#chat={chat}: case view open with {shown['cases']}; address now {shown['href']}")
    ctx.close()


def test_3_staff_address_with_an_unknown_chat_opens_nothing_and_says_so(base, browser):
    url, app = base
    ctx = _context(browser, url)
    page = ctx.new_page()
    _sign_in(page, "/staff")
    page.goto("about:blank")  # the check runs on load; a fragment change alone does not reload the page
    page.goto("/staff#chat=chat-made-up-0000")
    page.wait_for_function(f"() => document.querySelector('#notice').textContent === {json.dumps(word('desk_chat_gone'))}",
                           timeout=5000)
    shown = page.evaluate("() => ({hash: location.hash, view: !document.querySelector('#case-view').hidden})")
    assert shown == {"hash": "", "view": False}
    print(f"\n/staff#chat=chat-made-up-0000: nothing opened, notice {word('desk_chat_gone')!r}, address {shown}")
    ctx.close()


def test_3_not_signed_in_with_a_fragment_the_check_runs_after_a_good_sign_in(base, browser):
    url, app = base
    chat = _customer_case(browser, url)
    ctx = _context(browser, url)
    page = ctx.new_page()
    page.goto(f"/staff#chat={chat}")
    page.wait_for_selector("#sign-in-form:not([hidden])")
    assert page.evaluate("() => location.hash") == f"#chat={chat}"  # kept while the sign-in form shows
    page.wait_for_selector("#name option", state="attached")
    page.select_option("#name", t25a.H01)
    page.fill("#passcode", t25a.PASS)
    page.click("#sign-in-form button[type=submit]")
    page.wait_for_selector("#case-view:not([hidden])", timeout=5000)
    assert page.evaluate("() => location.hash") == ""
    print(f"\nsigned out at /staff#chat={chat}: sign-in form; after sign-in the chat opened and the fragment went")
    ctx.close()


def test_open_on_a_desk_row_goes_to_the_staff_page_with_that_chat(base, browser):
    url, app = base
    chat = _customer_case(browser, url, "token-open")
    ctx = _context(browser, url)
    page = ctx.new_page()
    _sign_in(page, "/adviser")
    page.wait_for_function("() => document.querySelectorAll('#desk-cases li').length > 0", timeout=5000)
    href = []
    page.on("request", lambda r: href.append(r.url) if f"/staff/api/chat/{chat}" in r.url else None)
    page.locator("#desk-cases li button").last.click()  # the newest chat's case is the last row
    page.wait_for_url("**/staff", timeout=5000)
    page.wait_for_selector("#case-view:not([hidden])", timeout=5000)
    page.wait_for_function("() => document.querySelectorAll('#case-details article').length > 0", timeout=5000)
    page.wait_for_function("() => document.querySelector('#staff-lines').textContent.includes('token-open')",
                           timeout=5000)
    assert page.evaluate("() => location.pathname + location.hash") == "/staff" and href
    print(f"\nOpen on the desk row for {chat}: landed on /staff with its case view open")
    ctx.close()
