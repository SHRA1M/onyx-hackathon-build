"""Final order 72, done means 4: the browser check on the local mock server. Two separate browsers (two Chromium
contexts, no shared cookies). The customer opens two chats (S5, whose own list lacks H-01, and S2) and writes the
complaint words in each. Browser 1 signs in as H-01 and replies in both. Browser 2 signs in as H-03 and replies in the
S5 chat. One screenshot after each reply. The staff passcode comes from ONYX_STAFF_PASSCODE and is never printed.
SYNTHETIC operator and subscribers. usage: python walk72.py <base url> <shots folder>"""

import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE, SHOTS = sys.argv[1], Path(sys.argv[2])
SHOTS.mkdir(parents=True, exist_ok=True)
H01, H03 = "Human agent H-01 (synthetic)", "Human agent H-03 (synthetic)"
DISPUTE = "i never agreed to that 45, i want to complain about this charge"
PASS = os.environ["ONYX_STAFF_PASSCODE"]
CHROME = Path.home() / "AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe"  # as the walk scripts


def post(page, path, body):
    return page.evaluate("""async ([path, body]) => { const r = await fetch(path, {method: 'POST',
        headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
        return {status: r.status, body: await r.json()}; }""", [path, body])


def sign_in(page, name):
    page.goto(f"{BASE}/staff")
    page.wait_for_selector("#sign-in-form:not([hidden])")
    page.select_option("#name", name)
    page.fill("#passcode", PASS)
    page.locator("#sign-in-form button[type=submit]").click()
    page.wait_for_selector("#who:not([hidden])")


def reply(page, chat, text, shot):
    page.goto("about:blank")
    page.goto(f"{BASE}/staff#chat={chat}")
    page.wait_for_selector("#case-view:not([hidden])")
    page.fill("#reply-text", text)
    with page.expect_response(lambda r: r.url.endswith(f"/staff/api/chat/{chat}/reply")) as got:
        page.click("#reply-send")
    answer = got.value.json()
    page.wait_for_timeout(1500)  # the page asks again about every 1.5 s
    page.screenshot(path=str(SHOTS / shot), full_page=True)
    return {"shot": shot, "answer": answer, "notice": page.inner_text("#notice"),
            "lines": page.eval_on_selector_all("#staff-lines li", "els => els.map(e => e.innerText)")}


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=str(CHROME))
    customer = browser.new_context().new_page()
    customer.goto(BASE + "/")
    chats = {}
    for sub in ("S5", "S2"):
        started = post(customer, "/api/chat", {"subscriber": sub, "lang": "en"})
        chats[sub] = started["body"]["id"]
        said = post(customer, f"/api/chat/{chats[sub]}/say", {"text": DISPUTE})
        print(f"customer: {sub} chat started ({started['status']}), complaint words sent ({said['status']})", flush=True)
    first = browser.new_context(viewport={"width": 1366, "height": 900}).new_page()
    sign_in(first, H01)
    out = [reply(first, chats["S5"], "Hello, this is H-01 on your S5 chat (synthetic).", "1-h01-reply-s5.png"),
           reply(first, chats["S2"], "Hello, this is H-01 on your S2 chat (synthetic).", "2-h01-reply-s2.png")]
    second = browser.new_context(viewport={"width": 1366, "height": 900}).new_page()  # a second browser: no cookie shared
    sign_in(second, H03)
    out.append(reply(second, chats["S5"], "Hello, this is H-03 on the S5 chat (synthetic).", "3-h03-reply-s5-refused.png"))
    for row in out:
        print(json.dumps(row, ensure_ascii=False), flush=True)
    browser.close()
