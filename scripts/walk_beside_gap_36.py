"""Final order 36, print 8: the staff page with an adviser answer and a gap line under it, in an English chat and in an
Arabic chat. The real server (onyx/server.py) on 127.0.0.1:8778 behind a mock model whose adviser reply is a recorded
order 35b reply (cite plus flag_gap), and Chromium through Playwright, as scripts/walk_words_buttons.py does. No model
call, no spend; logs go to a folder outside the repo. SYNTHETIC data. The builder writes no Arabic: the customer's
first message and the staff questions are read from order 27's and order 31's sets by code.

    uv run --with playwright==1.57.0 python -X utf8 scripts/walk_beside_gap_36.py --logs <folder outside the repo>
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import regulator_order31 as o31  # noqa: E402
import reach_order27 as r27  # noqa: E402
import walk_words_buttons as w  # noqa: E402
from onyx import server  # noqa: E402
from onyx.model import MockModel  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order36-shots"
PORT = 8778
BASE = f"http://127.0.0.1:{PORT}"
R31 = REPO / "runs" / "freeze-2026-11-30-reask-31"
RECORDED = {"en": ("G1", R31 / "chat-S1-en-20261129T141057Z-2cffceef.jsonl"),
            "ar": ("G3", R31 / "chat-S1-ar-20261129T141510Z-16cb81d4.jsonl")}  # order 35b, step chat-S1-2, both
CALLS: dict[str, list] = {}
NOW = ["en"]


def recorded_calls(path: Path) -> list:
    for e in (json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()):
        if e["action"] == "propose" and e.get("model_request_id") == "chat-S1-2-adviser":
            return [(c["function"]["name"], json.loads(c["function"]["arguments"]))
                    for c in e["model_response"]["choices"][0]["message"]["tool_calls"]]
    raise LookupError(path.name)


def reply(request_id: str, messages, tools=None):
    if "-adviser" in request_id:
        return {"tool_calls": CALLS[NOW[0]]}
    return {}  # care: no tool call, so the step is handed to a person and the chat has a case to open


def serve(logs: Path) -> None:
    import uvicorn

    settings = server.Settings(out=logs, mode="mock", visitor_chats=50, visitor_messages=200, day_chats=200)
    app = server.App(settings, model_factory=lambda: MockModel(reply), build_retriever=lambda: w.retriever,
                     passcode=w.PASS)
    config = uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="warning", access_log=False, lifespan="on")
    threading.Thread(target=uvicorn.Server(config).run, daemon=True).start()
    time.sleep(2)


def walk() -> list[str]:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    items, taken = o31.items(), []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME))
        customer = browser.new_context(viewport={"width": 1280, "height": 900})
        staff = browser.new_context(viewport={"width": 1280, "height": 1400}).new_page()
        staff.goto(BASE + "/staff")
        staff.wait_for_selector("#name option", state="attached")
        staff.select_option("#name", r27.STAFF_C)
        staff.fill("#passcode", w.PASS)
        staff.click("#sign-in-form button[type=submit]")
        staff.wait_for_selector("#desk:not([hidden])")
        for lang in ("en", "ar"):
            NOW[0] = lang
            q, _ = RECORDED[lang]
            page = customer.new_page()
            page.goto(BASE + "/customer")
            page.wait_for_selector("#subscriber option", state="attached")
            page.select_option("#subscriber", "S1")
            page.select_option("#lang", lang)
            page.click("#start-form button[type=submit]")
            page.wait_for_selector("#chat:not([hidden])")
            page.fill("#message", r27.UK_FIRST[lang])
            page.click("#send")
            page.wait_for_timeout(1500)
            staff.wait_for_timeout(1800)
            staff.locator("#cases li button").last.click()
            staff.wait_for_selector("#case-view:not([hidden])")
            staff.fill("#adviser-text", items[q][lang])
            staff.click("#adviser-form button[type=submit]")
            staff.wait_for_selector("#adviser-answer .gap-beside")
            box = staff.inner_text("#adviser-answer")
            print(f"{lang}: the adviser box, as the page shows it:\n{box}\n", flush=True)
            path = SHOTS / f"staff-adviser-gap-beside-{lang}.png"
            staff.locator("#adviser-answer").screenshot(path=str(path))
            taken.append(path.name)
            print(f"shot {path.relative_to(REPO).as_posix()}", flush=True)
        browser.close()
    return taken


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", required=True, help="a folder outside the repo")
    args = parser.parse_args(argv)
    logs = Path(args.logs).resolve()
    if REPO in logs.parents or logs == REPO:
        print("--logs must be outside the repo; nothing run")
        return 2
    for lang, (_, path) in RECORDED.items():
        CALLS[lang] = recorded_calls(path)
        print(f"{lang}: recorded reply {path.name} chat-S1-2-adviser: {[n for n, _ in CALLS[lang]]}", flush=True)
    serve(logs)
    walk()
    return 0


if __name__ == "__main__":
    sys.exit(main())
