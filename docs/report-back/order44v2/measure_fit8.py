"""Final order 44 v2, fit check 8: the thread's height on /staff (a case open) and /adviser (signed in) at 1366 x 768,
today, before any edit. The real server behind the mock of shots_bigger_pages_38.py, as shots_closed_cases_48.py runs
it. S2 in English, signed in as H-01. No model call, no spend; logs go to a folder outside the repo. SYNTHETIC data.

    uv run --no-project --python <repo .venv python> --with playwright==1.57.0 python -X utf8 measure_fit8.py --logs <dir>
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

WIDTH, HEIGHT, PORT = 1366, 768, 8794
MEASURE = """(sel) => { const e = document.querySelector(sel), r = e.getBoundingClientRect();
  const rem = parseFloat(getComputedStyle(document.documentElement).fontSize);
  return {element: sel, height_px: Math.round(r.height), floor_6rem_px: Math.round(6 * rem),
          page_height: document.documentElement.scrollHeight, window_height: innerHeight,
          sideways_px: document.documentElement.scrollWidth - document.documentElement.clientWidth}; }"""


def main(argv=None) -> int:
    from playwright.sync_api import sync_playwright
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", required=True)
    logs = Path(parser.parse_args(argv).logs).resolve()
    if REPO in logs.parents or logs == REPO:
        print("--logs must be outside the repo; nothing run")
        return 2
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        b36.PORT, b36.BASE = PORT, f"http://127.0.0.1:{PORT}"
        b36.serve(logs / f"{WIDTH}x{HEIGHT}")
        viewport = {"width": WIDTH, "height": HEIGHT}
        page = browser.new_context(viewport=viewport).new_page()
        page.goto(b36.BASE + "/")
        page.wait_for_selector("#subscriber option", state="attached")
        page.select_option("#subscriber", "S2")
        page.select_option("#lang", "en")
        page.click("#start-form button[type=submit]")
        page.wait_for_selector("#chat:not([hidden])")
        s38.MODE[0] = "handover"
        page.fill("#message", "I was charged 45 AED for premium content I never ordered. I want to talk to a person.")
        page.click("#say-form button[type=submit]")
        page.wait_for_timeout(900)
        ctx = browser.new_context(viewport=viewport)
        staff = ctx.new_page()
        staff.goto(b36.BASE + "/staff")
        staff.wait_for_selector("#name option", state="attached")
        staff.select_option("#name", r27.STAFF_C)
        staff.fill("#passcode", w.PASS)
        staff.click("#sign-in-form button[type=submit]")
        staff.wait_for_selector("#desk:not([hidden])")
        staff.wait_for_timeout(1800)
        staff.locator("#cases li button").last.click()
        staff.wait_for_selector("#case-view:not([hidden])")
        staff.wait_for_timeout(800)
        print("staff:", json.dumps(staff.evaluate(MEASURE, "#staff-lines")), flush=True)
        adviser = ctx.new_page()
        adviser.goto(b36.BASE + "/adviser")
        adviser.wait_for_timeout(1500)
        if adviser.locator("#sign-in-form").is_visible():
            adviser.select_option("#name", r27.STAFF_C)
            adviser.fill("#passcode", w.PASS)
            adviser.click("#sign-in-form button[type=submit]")
        adviser.wait_for_timeout(1500)
        print("adviser:", json.dumps(adviser.evaluate(MEASURE, "#thread")), flush=True)
        browser.close()
    print("FIT8 DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
