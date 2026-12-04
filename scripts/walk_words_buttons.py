"""Final order 25b-1, G.1: the browser walk on the mock. A scripted mock model behind the real server (onyx/server.py)
on 127.0.0.1, and Chromium through Playwright, taking the screenshots the order lists into
docs/report-back/order25b1-shots/. No model call, no spend; logs go to a folder outside the repo. SYNTHETIC data.

    uv run --with playwright==1.57.0 python scripts/walk_words_buttons.py --logs <folder outside the repo>

The adviser box "with a held answer" is a stubbed result (a question holding the word STUBBED returns a made-up held
answer without calling the session), said as such on the report. The Arabic test input is read from the order file."""

from __future__ import annotations

import argparse
import json
import re
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from onyx import gate, kb, live, server  # noqa: E402
from onyx.agents.base import Proposal  # noqa: E402
from onyx.coordinator import StepResult  # noqa: E402
from onyx.model import MockModel  # noqa: E402

ORDER = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25b-1-words-and-buttons-2026-11-26.md")
SHOTS = REPO / "docs" / "report-back" / "order25b1-shots"
CHROME = Path.home() / "AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe"
CPR = "tdra-cpr-v2-en"
PASS = "walk-pass-0123456789"  # made for this walk only
PORT = 8765
BASE = f"http://127.0.0.1:{PORT}"
H01, H04 = "Human agent H-01 (synthetic)", "Human agent H-04 (synthetic)"
FLAGS = {"asks_for_person": False, "denies_recorded_act": False}
PRE_CODE = "To confirm the purchase you must complete a two-factor authentication step."


def _q(clause: str) -> str:
    return kb.get_chunk(CPR, clause)["text_en"][:60]


def _sale(**over):
    return {"tool_calls": [("propose_sale", {
        "target": "subscriber", "clause_ids": [f"{CPR}:4.3"], "quote": _q("4.3"), "rationale": "asked for it",
        "deadline": None, "sku": "ROAM-UK-7D", "price_aed": 95, "outbound": False, "third_party_charge": False,
        "out_of_bundle": False, "consumer_complaint": False, "message": PRE_CODE, "language": "en", **FLAGS,
        **over})]}


def _own_plan():
    q = "the Licensee shall disclose it free of charge and without delay after an adequate verification process."
    return {"tool_calls": [("disclose_account", {
        "target": "subscriber", "clause_ids": [f"{CPR}:24.10", f"{CPR}:3.3", f"{CPR}:16.9.2"], "quote": q,
        "rationale": "the subscriber asks about their own plan", "deadline": None, "recipient_type": "subscriber",
        "recipient": None, "data": ["plan"], "consumer_complaint": False, "message": "You are on a postpaid plan.",
        "language": "en", **FLAGS})]}


def reply(request_id: str, messages, tools=None):
    """The scripted model: the adviser returns no tool call (nothing usable); care answers by the typed words."""
    if "-adviser" in request_id:
        return {"text": "no tool call"}
    last = json.dumps(messages[-1], ensure_ascii=False)
    if "talk to a person" in last:
        return _sale(asks_for_person=True)
    if "what offers do you have" in last:
        return _sale(outbound=True)
    if "What plan am I on" in last:
        return _own_plan()
    return _sale()


def retriever(query, documents, k):
    return [kb.get_chunk(CPR, c) for c in ("4.3", "4.4", "13.6", "24.10", "3.3", "16.9.2")]


def stubbed(original):
    def ask(self, text, recorded_masked=None):
        if "STUBBED" not in text:
            return original(self, text, recorded_masked)
        held = (Proposal("cite", "staff", {"message": "Three days, under CPR 4.10 (made-up answer)."},
                         ["tdra-cpr-v2-en:4.10"], _q("4.10"), "The clause names the steps (made-up reasoning)."),
                gate.Verdict(gate.HOLD, ["cpr-4-10"], [{"gate": "message_gate", "kind": "check",
                                                        "text": "a figure in the sentence is not in the quoted clause "
                                                                "(stubbed reason for the walk)"}]))
        return StepResult("stub", "adviser", None, verdicts=[held])
    return ask


def arabic_input() -> str:
    """Chat 2's typed text, copied unchanged from the order by code."""
    return re.search(r'Chat 2, S1 Arabic: "([^"]+)"', ORDER.read_text(encoding="utf-8")).group(1)


def serve(logs: Path) -> server.App:
    import uvicorn

    live.LiveSession.ask_adviser = stubbed(live.LiveSession.ask_adviser)
    settings = server.Settings(out=logs, mode="mock", visitor_chats=50, visitor_messages=200, day_chats=200)
    app = server.App(settings, model_factory=lambda: MockModel(reply), build_retriever=lambda: retriever,
                     passcode=PASS)
    config = uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="warning", access_log=False, lifespan="on")
    thread = threading.Thread(target=uvicorn.Server(config).run, daemon=True)
    thread.start()
    time.sleep(2)
    return app


def walk() -> list[str]:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    taken = []

    def shot(page, name):
        page.wait_for_timeout(1800)  # two polls
        path = SHOTS / f"{name}.png"
        page.screenshot(path=str(path), full_page=True)
        taken.append(path.name)
        print(f"shot {path.name}", flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(CHROME))
        customer = browser.new_context(viewport={"width": 1280, "height": 900})

        def start(lang, subscriber="S1"):
            page = customer.new_page()
            page.goto(BASE + "/customer")
            page.wait_for_selector("#subscriber option", state="attached")
            page.select_option("#subscriber", subscriber)
            page.select_option("#lang", lang)
            page.click("#start-form button[type=submit]")
            page.wait_for_selector("#chat:not([hidden])")
            return page

        def say(page, text):
            page.fill("#message", text)
            page.click("#send")
            page.wait_for_timeout(800)

        for lang, typed in (("en", "Add the UK bundle."), ("ar", arabic_input())):
            page = start(lang)
            shot(page, f"customer-{lang}-1-start")
            say(page, typed)
            page.wait_for_selector("#offer:not([hidden])")
            shot(page, f"customer-{lang}-2-offer")
            page.click("#accept")
            page.wait_for_selector("#code-box:not([hidden])")
            shot(page, f"customer-{lang}-3-code")
            page.wait_for_function("document.querySelector('#phone-code').textContent.match(/^\\d{6}$/)")
            page.fill("#code", page.text_content("#phone-code"))
            page.click("#code-form button[type=submit]")
            page.wait_for_selector("#code-box[hidden]", state="attached")
            shot(page, f"customer-{lang}-4-done")

        def staff_page(name):
            context = browser.new_context(viewport={"width": 1280, "height": 1000})
            page = context.new_page()
            page.goto(BASE + "/staff")
            page.wait_for_selector("#name option", state="attached")
            page.select_option("#name", name)
            page.fill("#passcode", PASS)
            page.click("#sign-in-form button[type=submit]")
            page.wait_for_selector("#desk:not([hidden])")
            return page

        def open_last(page):
            page.wait_for_timeout(1800)
            page.locator("#cases li button").last.click()
            page.wait_for_selector("#case-view:not([hidden])")

        staff = staff_page(H01)
        for name, subscriber, typed in (("staff-handover", "S1", "I want to talk to a person."),
                                        ("staff-block", "D1", "what offers do you have?"),
                                        ("staff-sale-waiting-for-code", "S1", "Add the UK bundle.")):
            page = start("en", subscriber)
            say(page, typed)
            if name == "staff-sale-waiting-for-code":
                page.click("#accept")
                page.wait_for_selector("#code-box:not([hidden])")
            open_last(staff)
            shot(staff, name)
        staff.fill("#adviser-text", "Which clause requires the passcode before this sale?")
        staff.click("#adviser-form button[type=submit]")
        staff.wait_for_selector("#adviser-answer p")
        shot(staff, "staff-adviser-nothing-returned")
        staff.fill("#adviser-text", "STUBBED: a held answer for the walk")
        staff.click("#adviser-form button[type=submit]")
        staff.wait_for_selector("#adviser-answer .adviser-answer")
        shot(staff, "staff-adviser-held-answer-stubbed")
        s5 = start("en", "S5")
        say(s5, "What plan am I on?")
        h04 = staff_page(H04)
        open_last(h04)
        shot(h04, "staff-hold-a-person-may-release")
        browser.close()
    return taken


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", type=Path, required=True, help="a folder outside the repo for the session logs")
    args = parser.parse_args(argv)
    if REPO in args.logs.resolve().parents:
        print("--logs must be outside the repo (runs/local is read by the suite); nothing done")
        return 2
    serve(args.logs)
    taken = walk()
    print(f"{len(taken)} screenshots in {SHOTS.relative_to(REPO).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
