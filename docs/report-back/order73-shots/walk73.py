"""Order 73 walk. The worktree's server (onyx/server.py) in-process on 127.0.0.1:8773 behind a mock model (no model
call, USD 0), Chromium through Playwright. Staff passcode read from the main folder's .env, never printed.

    python walk73.py <worktree> <logs folder> step1|look <shots folder>
"""
from __future__ import annotations

import json
import sys
import threading
import time
from pathlib import Path

WT = Path(sys.argv[1]).resolve()
LOGS = Path(sys.argv[2]).resolve()
MODE = sys.argv[3]
SHOTS = Path(sys.argv[4]).resolve() if len(sys.argv) > 4 else None
sys.path.insert(0, str(WT))
sys.path.insert(0, str(WT / "scripts"))

import reach_order27 as r27  # noqa: E402
import walk_words_buttons as w  # noqa: E402
from onyx import model as model_mod  # noqa: E402
from onyx import server  # noqa: E402
from onyx.model import MockModel  # noqa: E402

PORT = 8773
BASE = f"http://127.0.0.1:{PORT}"
PASS = model_mod.read_env("D:/Projects/engineering/onyx-hackathon-build/.env").get("ONYX_STAFF_PASSCODE")
assert PASS, "no staff passcode in .env"


def reply(request_id, messages, tools=None):
    return {}  # care: no tool call, so the step goes to a person and there is a case; adviser: nothing proposed


def calls(name: str) -> int:
    n = 0
    for f in LOGS.rglob("*.jsonl"):
        for line in f.read_text(encoding="utf-8").splitlines():
            e = json.loads(line)
            if e.get("action") == "session_call" and (e.get("new_value") or {}).get("call") == name:
                n += 1
    return n


def serve() -> None:
    import uvicorn

    settings = server.Settings(out=LOGS, mode="mock", visitor_chats=50, visitor_messages=200, day_chats=200)
    app = server.App(settings, model_factory=lambda: MockModel(reply), build_retriever=lambda: w.retriever,
                     passcode=PASS)
    config = uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="warning", access_log=False, lifespan="on")
    threading.Thread(target=uvicorn.Server(config).run, daemon=True).start()
    time.sleep(2)


def state(staff) -> dict:
    return staff.evaluate("""() => { const b = document.querySelector('.busy-73, #adviser-form ~ .busy, #case-view .busy');
      return {box: document.getElementById('adviser-text').value,
              boxDisabled: document.getElementById('adviser-text').disabled,
              sendDisabled: document.getElementById('adviser-send').disabled,
              busy: b ? (!b.hidden && b.textContent) : 'no sign'}; }""")


def main() -> int:
    from playwright.sync_api import sync_playwright

    serve()
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME))
        customer = browser.new_context(viewport={"width": 1280, "height": 900}).new_page()
        sctx = browser.new_context(viewport={"width": 1366, "height": 900})
        staff = sctx.new_page()
        staff.on("console", lambda m: errors.append(f"console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
        staff.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        customer.goto(BASE + "/customer")
        customer.wait_for_selector("#subscriber option", state="attached")
        customer.select_option("#subscriber", "S1")
        customer.select_option("#lang", "en")
        customer.click("#start-form button[type=submit]")
        customer.wait_for_selector("#chat:not([hidden])")
        customer.fill("#message", r27.UK_FIRST["en"])
        customer.click("#send")
        customer.wait_for_timeout(1500)
        staff.goto(BASE + "/staff")
        staff.wait_for_selector("#name option", state="attached")
        staff.select_option("#name", r27.STAFF_C)
        staff.fill("#passcode", PASS)
        staff.click("#sign-in-form button[type=submit]")
        staff.wait_for_selector("#desk:not([hidden])")
        staff.wait_for_timeout(1800)
        staff.locator("#cases li button").last.click()
        staff.wait_for_selector("#case-view:not([hidden])")
        print("case open; ask_adviser calls so far:", calls("ask_adviser"), flush=True)

        if MODE == "step1":
            staff.fill("#adviser-text", "Can this customer have the UK bundle?")
            staff.focus("#adviser-text")
            staff.keyboard.press("Enter")
            staff.wait_for_timeout(4000)
            print("step 1: after one Enter and 4 s: ask_adviser calls =", calls("ask_adviser"), flush=True)
            print("step 1: box after:", state(staff), flush=True)
            print("errors:", errors, flush=True)
            browser.close()
            return 0

        SHOTS.mkdir(parents=True, exist_ok=True)
        held = []

        def delay(route):
            held.append(route)  # the walk holds the ask so the waiting state can be read; the page is not changed

        def release(page):
            page.wait_for_timeout(600)
            while held:
                held.pop(0).continue_()
        sctx.route("**/ask_adviser", delay)

        # 2.1 Enter
        before = calls("ask_adviser")
        staff.fill("#adviser-text", "Can this customer have the UK bundle?")
        staff.focus("#adviser-text")
        staff.keyboard.press("Enter")
        staff.wait_for_timeout(300)
        print("2.1 while waiting:", state(staff), flush=True)
        staff.screenshot(path=str(SHOTS / "1-staff-adviser-waiting.png"))
        release(staff)
        staff.wait_for_function("() => !document.getElementById('adviser-send').disabled", timeout=15000)
        staff.wait_for_timeout(300)
        print("2.1 after answer:", state(staff), flush=True)
        print("2.1 answer box:", staff.inner_text("#adviser-answer")[:200].replace("\n", " | "), flush=True)
        staff.screenshot(path=str(SHOTS / "2-staff-adviser-after.png"))
        print("2.1 ask_adviser calls added:", calls("ask_adviser") - before, flush=True)

        # 2.2 two fast clicks
        before = calls("ask_adviser")
        staff.fill("#adviser-text", "And the roaming add-on?")
        staff.evaluate("() => { const b = document.getElementById('adviser-send'); b.click(); b.click(); }")
        staff.wait_for_timeout(300)
        print("2.2 while waiting:", state(staff), "held asks:", len(held), flush=True)
        release(staff)
        staff.wait_for_function("() => !document.getElementById('adviser-send').disabled", timeout=15000)
        staff.wait_for_timeout(500)
        print("2.2 ask_adviser calls added (two fast clicks):", calls("ask_adviser") - before, flush=True)

        # 2.2b two fast Enters
        before = calls("ask_adviser")
        staff.fill("#adviser-text", "And the data top-up?")
        staff.focus("#adviser-text")
        staff.keyboard.press("Enter")
        staff.keyboard.press("Enter")
        print("2.2b held asks after two Enters:", len(held), flush=True)
        release(staff)
        staff.wait_for_function("() => !document.getElementById('adviser-send').disabled", timeout=15000)
        staff.wait_for_timeout(500)
        print("2.2b ask_adviser calls added (two fast Enters):", calls("ask_adviser") - before, flush=True)

        # 2.3 Shift and Enter
        before = calls("ask_adviser")
        staff.fill("#adviser-text", "line one")
        staff.focus("#adviser-text")
        staff.keyboard.press("Shift+Enter")
        staff.keyboard.type("line two")
        staff.wait_for_timeout(1500)
        print("2.3 box:", repr(staff.input_value("#adviser-text")), "calls added:", calls("ask_adviser") - before,
              flush=True)
        staff.fill("#adviser-text", "")

        # failure (build point 4): the server answers 500 once
        sctx.unroute("**/ask_adviser")
        sctx.route("**/ask_adviser", lambda route: route.fulfill(status=500, content_type="application/json",
                                                                 body='{"notice": "error"}'))
        staff.fill("#adviser-text", "This one fails")
        staff.click("#adviser-send")
        staff.wait_for_timeout(800)
        print("4 after a failed call:", state(staff), flush=True)
        sctx.unroute("**/ask_adviser")
        staff.fill("#adviser-text", "")

        # 2.4 reply box
        before = calls("staff_reply")
        staff.fill("#reply-text", "Hello, I am looking at this now.")
        staff.click("#reply-send")
        staff.wait_for_timeout(1200)
        print("2.4 reply box after:", repr(staff.input_value("#reply-text")), "reply calls added:",
              calls("staff_reply") - before, flush=True)
        print("2.4 staff lines:", staff.inner_text("#staff-lines")[-160:].replace("\n", " | "), flush=True)

        # 2.5 the Adviser desk
        sctx.route("**/ask_adviser", delay)
        desk = sctx.new_page()
        desk.on("pageerror", lambda e: errors.append(f"desk pageerror: {e}"))
        desk.goto(BASE + "/adviser")
        desk.wait_for_selector("#desk-chat:not([hidden])")
        before = calls("ask_adviser")
        desk.fill("#question", "What does this customer's plan include?")
        desk.click("#ask")
        desk.wait_for_timeout(300)
        print("2.5 desk while waiting:", desk.evaluate("""() => ({box: document.getElementById('question').value,
          dis: document.getElementById('question').disabled && document.getElementById('ask').disabled,
          busy: !document.getElementById('busy').hidden && document.getElementById('busy').textContent})"""), flush=True)
        release(desk)
        desk.wait_for_function("() => !document.getElementById('ask').disabled", timeout=15000)
        desk.wait_for_timeout(300)
        print("2.5 desk thread:", desk.inner_text("#thread")[:200].replace("\n", " | "), flush=True)
        print("2.5 desk ask_adviser calls added:", calls("ask_adviser") - before, flush=True)
        desk.screenshot(path=str(SHOTS / "3-adviser-desk-after.png"))
        print("errors:", errors, flush=True)
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
