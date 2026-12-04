"""Final orders 41 and 41 v2: the walk with the site passcode set. The real server (onyx/server.py) on 127.0.0.1:8841 with
a site passcode and a staff passcode made for this walk only, behind a mock model whose care agent returns no tool call
(so the customer's step is handed to a person and the chat has a case), and Chromium through Playwright, as
scripts/walk_beside_gap_36.py does. No model call, no spend; logs and the browser profile go to a folder outside the
repo. SYNTHETIC data. The builder writes no page word: the customer's text is order 27's UK_FIRST, read by code.

    uv run --with playwright==1.57.0 python -X utf8 scripts/walk_site_door_41.py --logs <folder outside the repo>

1. A browser on a fresh profile, given the site passcode (Playwright's http_credentials, the browser's own box): the
   customer page opens, a chat on S2 starts, one message is sent and answered. Every 401 the browser met is counted.
2. The browser is closed and opened again on the same profile, with no passcode given: the customer page opens with
   no passcode box (status 200, the account list filled by the page script's own request), then the staff page, the
   staff sign-in (a POST) and the case of step 1. Every reply status the page scripts got is checked: no 401.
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

import reach_order27 as r27  # noqa: E402
import walk_words_buttons as w  # noqa: E402
from onyx import server  # noqa: E402
from onyx.model import MockModel  # noqa: E402

PORT = 8841
BASE = f"http://127.0.0.1:{PORT}"
SITE = "walk-site-0123"  # made for this walk only; not the staff one (w.PASS)
STAFF = r27.STAFF_C  # S2's account names H-01 alone on shift


def reply(request_id: str, messages, tools=None):
    return {}  # care: no tool call, so the step is handed to a person and the chat has a case


def serve(logs: Path) -> server.App:
    import uvicorn

    settings = server.Settings(out=logs / "app", mode="mock", visitor_chats=50, visitor_messages=200, day_chats=200)
    app = server.App(settings, model_factory=lambda: MockModel(reply), build_retriever=lambda: w.retriever,
                     passcode=w.PASS, site_passcode=SITE)
    config = uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="warning", access_log=False, lifespan="on")
    threading.Thread(target=uvicorn.Server(config).run, daemon=True).start()
    time.sleep(2)
    return app


def walk(logs: Path, app: server.App) -> str:
    from playwright.sync_api import sync_playwright

    profile = logs / "profile"
    statuses: list[tuple[int, int, str, bool]] = []  # (phase, status, path, the door's box asked) of every reply

    def watch(context, phase):
        context.on("response", lambda r: statuses.append((phase, r.status, r.url.replace(BASE, ""),
                                                          "www-authenticate" in r.headers)))

    def say(text):
        print(text, flush=True)

    with sync_playwright() as p:
        # 1: the passcode given once
        context = p.chromium.launch_persistent_context(str(profile), executable_path=str(w.CHROME),
                                                       http_credentials={"username": "judge", "password": SITE})
        watch(context, 1)
        page = context.new_page()
        first = page.goto(BASE + "/customer")
        page.wait_for_selector("#subscriber option", state="attached")
        page.select_option("#subscriber", "S2")
        page.select_option("#lang", "en")
        page.click("#start-form button[type=submit]")
        page.wait_for_selector("#chat:not([hidden])")
        page.fill("#message", r27.UK_FIRST["en"])
        page.click("#send")
        page.wait_for_function("() => document.querySelectorAll('#lines li').length >= 3", timeout=10000)
        lines = page.eval_on_selector_all("#lines li", "els => els.length")
        door = [c for c in context.cookies() if c["name"] == server.DOOR_COOKIE]
        assert len(door) == 1 and door[0]["value"] == server.door_pass(SITE), door
        days = round((door[0]["expires"] - time.time()) / 86400, 1)
        say(f"1 passcode given once: / {first.status}; chat on S2 started, one message sent, {lines} lines on the page; "
            f"door pass kept: httpOnly {door[0]['httpOnly']}, sameSite {door[0]['sameSite']}, {days} days left; "
            f"the door's 401s met in step 1: {[s[2] for s in statuses if s[3]]}")
        context.close()
        say("2 browser closed")

        # 2: the same profile again, no passcode given
        context = p.chromium.launch_persistent_context(str(profile), executable_path=str(w.CHROME))
        watch(context, 2)
        page = context.new_page()
        again = page.goto(BASE + "/customer")
        assert again.status == 200, again.status
        page.wait_for_selector("#subscriber option", state="attached")
        options = page.eval_on_selector_all("#subscriber option", "els => els.length")
        say(f"3 opened again on the same profile, no passcode given: / {again.status}, no passcode box; the account "
            f"list holds {options} accounts (the page script's own request passed by the pass)")
        staff = page
        staff.goto(BASE + "/staff")
        staff.wait_for_selector("#name option", state="attached")
        staff.select_option("#name", STAFF)
        staff.fill("#passcode", w.PASS)
        staff.click("#sign-in-form button[type=submit]")
        staff.wait_for_selector("#desk:not([hidden])")
        staff.locator("#cases li button").last.wait_for(timeout=8000)
        staff.locator("#cases li button").last.click()
        staff.wait_for_selector("#case-view:not([hidden])")
        staff.wait_for_function(f"() => document.querySelector('#staff-lines').textContent.includes("
                                f"{json.dumps(r27.UK_FIRST['en'])})", timeout=8000)
        say(f"4 staff page: signed in as {STAFF}, the case of step 1 opened, the customer's message shown")
        context.close()

    refused = [s for s in statuses if s[0] == 2 and (s[3] or s[1] == 429)]  # the door's; not the staff check's
    assert not refused, refused
    entered = [e["new_value"]["by"] for e in map(json.loads, app.server_log.path.read_text("utf-8").splitlines())
               if e["action"] == "site_entered"]
    text = app.server_log.path.read_text("utf-8")
    assert SITE not in text and server.door_pass(SITE) not in text
    phase2 = sorted({f"{s[1]} {s[2].split('?')[0]}" for s in statuses if s[0] == 2})
    return (f"WALK DONE: step 2 replies {phase2} (the 401 is the staff page's own not-signed-in check, no box); the door's "
            f"401 or 429 in step 2: none; site_entered {entered}; the passcode "
            f"and the pass in no server log line")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", required=True, help="a folder outside the repo")
    args = parser.parse_args(argv)
    logs = Path(args.logs).resolve()
    if REPO in logs.parents or logs == REPO:
        print("--logs must be outside the repo; nothing run")
        return 2
    if (logs / "profile").exists():
        print(f"{logs / 'profile'} exists: the walk needs a fresh profile; nothing run")
        return 2
    app = serve(logs)
    print(walk(logs, app), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
