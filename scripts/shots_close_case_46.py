"""Final order 46, check 11: the staff page before a reply, after the reply, after the close, and the customer page
after the close, into docs/report-back/order46-shots/. The real server (onyx/server.py, the live settings: one_handover
and case_close on) behind the mock model of scripts/shots_bigger_pages_38.py, as scripts/shots_handover_38b.py runs it.
S2 in English; the customer presses the complaint button, so the one open case is the complaint. Chromium through
Playwright, 1920 x 1080. No model call, no spend; logs go to a folder outside the repo. SYNTHETIC data. No Arabic.

    uv run --with playwright==1.57.0 python -X utf8 scripts/shots_close_case_46.py --logs <folder outside the repo>

Per shot it prints what the order asks to see; at the end, every console message of level error and every page error.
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

SHOTS = REPO / "docs" / "report-back" / "order46-shots"
WIDTH, HEIGHT, PORT = 1920, 1080, 8791
REPLY = "We have removed the 45 AED charge from your October invoice."
NOTE = "Refund of 45 AED agreed with the customer; premium content removed (synthetic)."

STAFF_CHECK = """() => {
  const q = (s) => document.querySelector(s);
  const text = (s) => [...document.querySelectorAll(s)].map((e) => e.textContent.trim());
  return {cases_listed: text('#cases li').length, case_list: text('#cases li').map((t) => t.replace(/\\s+Open$/, '')),
          no_cases_shown: !q('#no-cases').hidden,
          close_button: text('#case-details form.close-form button'), closing_note_label: text('#case-details form.close-form label'),
          case_lines: text('#case-details article > p'),
          closed_heading: text('#closed-cases h3'), closed_lines: text('#closed-cases li'),
          notice: q('#notice').textContent,
          staff_labels: text('#staff-lines .from-staff .who')};
}"""

CUSTOMER_CHECK = """() => ({lines: [...document.querySelectorAll('#lines li')].map((e) => e.textContent.trim()),
  closed_text_on_page: document.body.textContent.includes('Closed cases') || document.body.textContent.includes('Case closed'),
  with_staff_class: document.body.className})"""


def walk() -> list[str]:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    taken: list[str] = []
    errors: list[str] = []

    def watch(page, who):
        page.on("console", lambda m: m.type == "error" and errors.append(f"{who} console: {m.text}"))
        page.on("pageerror", lambda e: errors.append(f"{who} pageerror: {e}"))
        page.on("response", lambda r: r.status >= 400 and errors.append(f"{who} response {r.status} {r.url}"))

    def shot(page, name, check):
        page.wait_for_timeout(1800)  # two polls
        path = SHOTS / f"{name}.png"
        page.screenshot(path=str(path))
        taken.append(path.name)
        print(f"shot {path.relative_to(REPO).as_posix()}: {json.dumps(page.evaluate(check), ensure_ascii=False)}",
              flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        b36.PORT, b36.BASE = PORT, f"http://127.0.0.1:{PORT}"
        b36.serve(LOGS[0] / f"{WIDTH}x{HEIGHT}")
        viewport = {"width": WIDTH, "height": HEIGHT}
        staff = browser.new_context(viewport=viewport).new_page()
        watch(staff, "staff")
        staff.goto(b36.BASE + "/staff")
        staff.wait_for_selector("#name option", state="attached")
        staff.select_option("#name", r27.STAFF_C)
        staff.fill("#passcode", w.PASS)
        staff.click("#sign-in-form button[type=submit]")
        staff.wait_for_selector("#desk:not([hidden])")
        page = browser.new_context(viewport=viewport).new_page()
        watch(page, "customer")
        page.goto(b36.BASE + "/customer")
        page.wait_for_selector("#subscriber option", state="attached")
        page.select_option("#subscriber", "S2")
        page.select_option("#lang", "en")
        page.click("#start-form button[type=submit]")
        page.wait_for_selector("#chat:not([hidden])")
        s38.MODE[0] = "handover"
        page.click("#complain")  # the complaint case, the only open case
        page.wait_for_timeout(900)
        staff.wait_for_timeout(1800)
        staff.locator("#cases li button").last.click()
        staff.wait_for_selector("#case-view:not([hidden])")
        staff.locator("#case-details article > p").last.scroll_into_view_if_needed()  # the new line in sight
        shot(staff, "1-staff-complaint-before-reply", STAFF_CHECK)
        staff.fill("#reply-text", REPLY)
        staff.press("#reply-text", "Enter")
        staff.wait_for_selector("#case-details form.close-form")
        staff.locator("#case-details form.close-form").scroll_into_view_if_needed()  # the button in sight
        shot(staff, "2-staff-after-reply-close-shown", STAFF_CHECK)
        staff.fill("#case-details form.close-form input", NOTE)
        staff.click("#case-details form.close-form button")
        staff.wait_for_selector("#closed-cases li")
        shot(staff, "3-staff-after-close", STAFF_CHECK)
        shot(page, "4-customer-after-close", CUSTOMER_CHECK)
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
