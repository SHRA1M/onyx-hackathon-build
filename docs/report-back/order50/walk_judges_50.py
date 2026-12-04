"""Final order 50 v2, step 5: the phone-size walk of the judges' link, on the mock, with the door on.

The real server (onyx/server.py) on 127.0.0.1:8850 with a site passcode, a staff passcode and a judge key made at run
time for this walk only (never printed), --judges 2, behind order 36's mock (care returns no tool call, so the chat is
handed to a person; the adviser's reply is order 35b's recorded English G1 reply). Chromium through Playwright, a new
empty context at 390 x 844 (an iPhone's size), no passcode given to the browser. No model call, no spend; logs go to a
folder outside the repo. SYNTHETIC data. No page word is written here: the complaint is tests/test_case_close_46's
DISPUTE, the reply and note are this walk's own test lines, the desk question order 31's G1, each read by code.

    uv run --no-project --python <repo python> --with playwright==1.57.0 python -X utf8 \
        docs/report-back/order50/walk_judges_50.py --logs <folder outside the repo>

Stops: open the link (lands on /mizan, bar, no passcode box); Customer; Maryam's card, "Start the chat"; the
complaint sent; Staff (the case listed, no sign-in form); reply; close; Adviser desk, one question; Evidence. One line
per stop, flushed; shots into docs/report-back/order50-shots/; the last line counts console and page errors.
"""

from __future__ import annotations

import argparse
import json
import secrets
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "scripts"), str(REPO / "tests")]

import regulator_order31 as o31  # noqa: E402
import walk_beside_gap_36 as b36  # noqa: E402
import walk_words_buttons as w  # noqa: E402
from onyx import server  # noqa: E402
from onyx.model import MockModel  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order50-shots"
PORT = 8850
BASE = f"http://127.0.0.1:{PORT}"
SIZE = {"width": 390, "height": 844}
DISPUTE = "i never agreed to that 45, i want to complain about this charge"  # tests/test_case_close_46.py DISPUTE
REPLY = "We have removed the 45 AED charge from your October invoice."  # tests/test_judges_link_50.py REPLY
NOTE = "Charge removed, the customer agreed (synthetic note 50)."  # tests/test_judges_link_50.py CLOSE_NOTE


def serve(logs: Path, key: str) -> server.App:
    import uvicorn

    settings = server.Settings(out=logs, mode="mock", visitor_chats=50, visitor_messages=200, day_chats=200)
    app = server.App(settings, model_factory=lambda: MockModel(b36.reply), build_retriever=lambda: w.retriever,
                     passcode=w.PASS, site_passcode="walk-site-" + secrets.token_hex(6), judges=2, judge_key=key)
    config = uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="warning", access_log=False, lifespan="on")
    threading.Thread(target=uvicorn.Server(config).run, daemon=True).start()
    time.sleep(2)
    return app


def main(argv=None) -> int:
    from playwright.sync_api import sync_playwright

    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", required=True, help="a folder outside the repo")
    args = ap.parse_args(argv)
    logs = Path(args.logs).resolve()
    if REPO in logs.parents or logs == REPO:
        print("--logs must be outside the repo; nothing run")
        return 2
    SHOTS.mkdir(parents=True, exist_ok=True)
    b36.NOW[0] = "en"
    b36.CALLS["en"] = b36.recorded_calls(b36.RECORDED["en"][1])
    key = secrets.token_urlsafe(24)
    app = serve(logs, key)
    errors, statuses, taken = [], [], []

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        ctx = browser.new_context(viewport=SIZE, is_mobile=True, has_touch=True, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on("console", lambda m: errors.append(f"console {m.type}: {m.text} at "
                                                 f"{m.location.get('url', '').replace(key, '<key>')}")
              if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        pg.on("response", lambda r: statuses.append((r.status, r.url.replace(key, "<key>"))))

        def stop(n, name, said):
            pg.wait_for_timeout(500)
            path = SHOTS / f"{n}-{name}.png"
            pg.screenshot(path=str(path))
            taken.append(path)
            path_now = pg.url.replace(key, "<key>").replace(BASE, "")
            print(f"stop {n} {name}: at {path_now}; {json.dumps(said, ensure_ascii=False)}", flush=True)

        def tab(label):
            pg.click(f"nav.tabs a:text-is('{label}')")

        pg.goto(f"{BASE}/j/{key}")
        pg.wait_for_selector("nav.tabs")
        first = [s for s in statuses if "/j/" in s[1]]
        stop(1, "link-lands-on-mizan", {"link replies": [s[0] for s in first], "title": pg.locator("h1").first.inner_text(),
                                        "bar": pg.locator("nav.tabs a").all_inner_texts(),
                                        "401 so far": sum(1 for s, _ in statuses if s == 401)})
        tab("Customer")
        pg.wait_for_selector("#cards .card")
        stop(2, "customer-cards", {"cards": pg.locator("#cards .card").count()})
        pg.click("#cards .card[data-id=S2]")
        pg.click("#start-form button[type=submit]")
        pg.wait_for_selector("#chat:not([hidden])")
        stop(3, "maryam-chat-started", {"start button": "#start-form button[type=submit]", "lines":
                                        pg.locator("#lines li").count()})
        pg.fill("#message", DISPUTE)
        pg.click("#send")
        pg.wait_for_timeout(2500)
        stop(4, "complaint-sent", {"lines": pg.locator("#lines li").all_inner_texts()[-2:]})
        tab("Staff")
        pg.wait_for_selector("#who:not([hidden])")
        pg.wait_for_selector("#cases li button")
        signed_form_hidden = pg.locator("#sign-in-form").is_hidden()
        pg.locator("#cases li button").last.click()
        pg.wait_for_selector("#case-view:not([hidden])")
        stop(5, "staff-case-listed", {"sign-in form hidden": signed_form_hidden, "who": pg.locator("#who").inner_text(),
                                      "cases": pg.locator("#cases li").count()})
        pg.fill("#reply-text", REPLY)
        pg.press("#reply-text", "Enter")
        pg.wait_for_selector("#case-details form.close-form")
        stop(6, "staff-replied", {"staff lines": pg.locator("#staff-lines .from-staff").all_inner_texts()[-1:]})
        pg.fill("#case-details form.close-form input", NOTE)
        pg.click("#case-details form.close-form button")
        pg.wait_for_selector("#closed-cases li")
        stop(7, "staff-closed", {"closed": pg.locator("#closed-cases li").all_inner_texts()})
        tab("Adviser desk")
        pg.wait_for_selector("#desk-chat:not([hidden])")
        desk_form_hidden = pg.locator("#sign-in-form").is_hidden()
        pg.fill("#question", o31.items()["G1"]["en"])
        pg.click("#ask")
        pg.wait_for_selector("#thread .desk-answer")
        stop(8, "adviser-answered", {"sign-in form hidden": desk_form_hidden,
                                     "answers": pg.locator("#thread .desk-answer").count()})
        tab("Evidence")
        pg.wait_for_selector("#pane h2")
        stop(9, "evidence", {"heading": pg.locator("#pane h2").first.inner_text()})
        browser.close()

    log = [json.loads(x) for x in app.server_log.path.read_text(encoding="utf-8").splitlines()]
    signed = [e["new_value"]["name"] for e in log if e["action"] == "judge_signed_in"]
    session_logs = [p for p in logs.glob("chat-*.jsonl")]
    actors = sorted({json.loads(x).get("actor") for p in session_logs
                     for x in p.read_text(encoding="utf-8").splitlines()} - {None})
    key_in_files = sum(key in p.read_text(encoding="utf-8") for p in logs.glob("*.jsonl"))
    bad = [s for s in statuses if s[0] >= 400]
    print(f"server log judge_signed_in {signed}; chat log actors {actors}; the key in {key_in_files} log files; "
          f"replies of 400 or more {bad}", flush=True)
    print(f"walk done: 9 stops, {len(taken)} shots in {SHOTS.relative_to(REPO).as_posix()}; console and page errors "
          f"{len(errors)} {errors}", flush=True)
    return 0 if not errors and not bad and key_in_files == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
