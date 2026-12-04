"""Final order 48: the staff page's closed cases as a number, three shots into docs/report-back/order48-shots/ at
1366 x 768. The real server (onyx/server.py, the live settings: one_handover and case_close on) behind the mock model
of scripts/shots_bigger_pages_38.py (care makes no tool call, so each message is handed to a person), as
scripts/shots_close_case_46.py runs it. S2 in English, signed in as H-01 (S2's account names H-01 alone on shift).

    1. the customer writes, the person replies and closes the case with a note: "Closed cases: 1" with its line;
    2. the customer writes again, the person replies and closes again: "Closed cases: 2", folded;
    3. after a click on the button: both lines.

No model call, no spend; logs go to a folder outside the repo. SYNTHETIC data. No Arabic.

    uv run --with playwright==1.57.0 python -X utf8 scripts/shots_closed_cases_48.py --logs <folder outside the repo>

Per shot it prints what the page shows; at the end, every console message of level error and every page error.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import reach_order27 as r27  # noqa: E402
import shots_bigger_pages_38 as s38  # noqa: E402
import walk_beside_gap_36 as b36  # noqa: E402
import walk_words_buttons as w  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order48-shots"
WIDTH, HEIGHT, PORT = 1366, 768, 8792
FIRST = "I was charged 45 AED for premium content I never ordered. I want to talk to a person."
AGAIN = "Thank you. One more thing: my roaming pack did not start on my last trip."
REPLIES = ["We have removed the 45 AED charge from your October invoice.",
           "We have started your roaming pack again and credited the missed day."]
NOTES = ["Refund of 45 AED agreed with the customer; premium content removed (synthetic).",
         "Roaming pack restarted, one day credited (synthetic)."]

CHECK = """() => {
  const box = document.querySelector('#closed-cases');
  const button = box.querySelector('button');
  const seen = (e) => !e.hidden && e.offsetParent !== null;
  return {button: button && button.textContent, aria_expanded: button && button.getAttribute('aria-expanded'),
          lines_drawn: box.querySelectorAll('li').length,
          lines_visible: [...box.querySelectorAll('li')].filter(seen).map((e) => e.textContent)};
}"""


def walk() -> list[str]:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    taken: list[str] = []
    errors: list[str] = []
    signed_in = [False]

    def watch(page, who):
        page.on("console", lambda m: m.type == "error" and signed_in[0] and errors.append(f"{who} console: {m.text}"))
        page.on("pageerror", lambda e: errors.append(f"{who} pageerror: {e}"))

    def shot(page, name):
        page.wait_for_timeout(1800)  # one refresh and a little
        page.locator("#closed-cases").scroll_into_view_if_needed()
        path = SHOTS / f"{name}.png"
        page.screenshot(path=str(path))
        taken.append(path.name)
        print(f"shot {path.relative_to(REPO).as_posix()}: {json.dumps(page.evaluate(CHECK), ensure_ascii=False)}",
              flush=True)

    def reply_and_close(staff, i):
        staff.fill("#reply-text", REPLIES[i])
        staff.press("#reply-text", "Enter")
        staff.wait_for_selector("#case-details form.close-form")
        staff.wait_for_timeout(1800)  # one refresh, so the case is not drawn again under the click
        staff.locator("#case-details form.close-form").scroll_into_view_if_needed()  # the button in sight
        staff.fill("#case-details form.close-form input", NOTES[i])
        staff.click("#case-details form.close-form button")
        staff.wait_for_function(f"() => document.querySelectorAll('#closed-cases li').length === {i + 1}")

    def customer_says(page, text):
        page.fill("#message", text)
        page.click("#say-form button[type=submit]")
        page.wait_for_timeout(900)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        b36.PORT, b36.BASE = PORT, f"http://127.0.0.1:{PORT}"
        b36.serve(LOGS[0] / f"{WIDTH}x{HEIGHT}")
        viewport = {"width": WIDTH, "height": HEIGHT}
        page = browser.new_context(viewport=viewport).new_page()
        watch(page, "customer")
        page.goto(b36.BASE + "/customer")
        page.wait_for_selector("#subscriber option", state="attached")
        page.select_option("#subscriber", "S2")
        page.select_option("#lang", "en")
        page.click("#start-form button[type=submit]")
        page.wait_for_selector("#chat:not([hidden])")
        s38.MODE[0] = "handover"
        customer_says(page, FIRST)
        staff = browser.new_context(viewport=viewport).new_page()
        watch(staff, "staff")
        staff.goto(b36.BASE + "/staff")
        staff.wait_for_selector("#name option", state="attached")
        staff.select_option("#name", r27.STAFF_C)
        staff.fill("#passcode", w.PASS)
        staff.click("#sign-in-form button[type=submit]")
        staff.wait_for_selector("#desk:not([hidden])")
        signed_in[0] = True  # the page's sign-in check answers 401 before the sign-in; only errors after it count
        staff.wait_for_timeout(1800)
        staff.locator("#cases li button").last.click()
        staff.wait_for_selector("#case-view:not([hidden])")
        reply_and_close(staff, 0)
        shot(staff, "1-one-closed-case-line-shown")
        customer_says(page, AGAIN)
        staff.wait_for_selector("#case-details form.decide, #case-details article", timeout=5000)
        staff.wait_for_timeout(1800)
        reply_and_close(staff, 1)
        shot(staff, "2-two-closed-cases-folded")
        staff.click("#closed-cases > button")
        shot(staff, "3-two-closed-cases-after-click")
        browser.close()
    print(f"console errors and page errors: {len(errors)} {errors}", flush=True)
    return taken


LOGS: list[Path] = []


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", required=True, help="a folder outside the repo")
    args = parser.parse_args(argv)
    logs = Path(args.logs).resolve()
    if REPO in logs.parents or logs == REPO:
        print("--logs must be outside the repo; nothing run")
        return 2
    LOGS.append(logs)
    b36.reply = s38.reply  # care: no tool call (hand-over); the adviser is not asked here
    taken = walk()
    print(f"done: {len(taken)} shots in {SHOTS.relative_to(REPO).as_posix()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
