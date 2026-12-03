"""Final order 44 v2, stop 2: the staff page at 1366 x 768 with a case open and the close form shown. Prints where each
part of #case-view lies, what lies over the close button, the thread's height and the sideways overflow. The real server
behind the mock of shots_bigger_pages_38.py, as shots_closed_cases_48.py runs it. S2 in English, signed in as H-01.
No model call, no spend; logs go to a folder outside the repo. SYNTHETIC data.

    uv run --no-project --python <repo .venv python> --with playwright==1.57.0 python -X utf8 measure_stop2.py --logs <dir>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "scripts")]

import reach_order27 as r27  # noqa: E402
import shots_bigger_pages_38 as s38  # noqa: E402
import walk_beside_gap_36 as b36  # noqa: E402
import walk_words_buttons as w  # noqa: E402

WIDTH, HEIGHT, PORT = 1366, 768, 8795
FIRST = "I was charged 45 AED for premium content I never ordered. I want to talk to a person."
REPLY = "We have removed the 45 AED charge from your October invoice."

MEASURE = """() => {
  const box = (e) => { if (!e) return null; const r = e.getBoundingClientRect();
    return [Math.round(r.top), Math.round(r.bottom), Math.round(r.height), e.scrollHeight]; };
  const view = document.querySelector('#case-view');
  const parts = {};
  parts['#case-view'] = box(view);
  for (const c of view.children) parts['#' + (c.id || c.tagName)] = box(c);
  const b = document.querySelector('#case-details form.close-form button');
  const r = b && b.getBoundingClientRect();
  const top = b && document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  return {rows: getComputedStyle(view).gridTemplateRows, parts, button: box(b),
          over_button: top && (top.id || top.tagName) + (top === b || b.contains(top) ? ' (the button)' : ''),
          thread_px: Math.round(document.querySelector('#staff-lines').getBoundingClientRect().height),
          sideways_px: document.documentElement.scrollWidth - document.documentElement.clientWidth,
          window: innerHeight};
}"""


def main(argv=None) -> int:
    from playwright.sync_api import sync_playwright

    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", required=True)
    logs = Path(parser.parse_args(argv).logs).resolve()
    b36.reply = s38.reply
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        b36.PORT, b36.BASE = PORT, f"http://127.0.0.1:{PORT}"
        b36.serve(logs)
        viewport = {"width": WIDTH, "height": HEIGHT}
        page = browser.new_context(viewport=viewport).new_page()
        page.goto(b36.BASE + "/")
        page.wait_for_selector("#subscriber option", state="attached")
        page.select_option("#subscriber", "S2")
        page.select_option("#lang", "en")
        page.click("#start-form button[type=submit]")
        page.wait_for_selector("#chat:not([hidden])")
        s38.MODE[0] = "handover"
        page.fill("#message", FIRST)
        page.click("#say-form button[type=submit]")
        page.wait_for_timeout(900)
        staff = browser.new_context(viewport=viewport).new_page()
        staff.goto(b36.BASE + "/staff")
        staff.wait_for_selector("#name option", state="attached")
        staff.select_option("#name", r27.STAFF_C)
        staff.fill("#passcode", w.PASS)
        staff.click("#sign-in-form button[type=submit]")
        staff.wait_for_selector("#desk:not([hidden])")
        staff.wait_for_timeout(1800)
        staff.locator("#cases li button").last.click()
        staff.wait_for_selector("#case-view:not([hidden])")
        print("case open:", json.dumps(staff.evaluate(MEASURE)), flush=True)
        staff.fill("#reply-text", REPLY)
        staff.press("#reply-text", "Enter")
        staff.wait_for_selector("#case-details form.close-form")
        staff.wait_for_timeout(1800)
        print("close form:", json.dumps(staff.evaluate(MEASURE)), flush=True)
        staff.locator("#case-details form.close-form").scroll_into_view_if_needed()
        print("after scroll:", json.dumps(staff.evaluate(MEASURE)), flush=True)
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
