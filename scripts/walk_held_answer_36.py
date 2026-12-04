"""Order 36 read (Fable, 2026-11-29), section 6: one held adviser answer on the staff page. The real server
(onyx/server.py) on 127.0.0.1:8779 behind a mock model whose adviser reply is the recorded English L1 reply of the
re-ask after order 36 (chat-S1-en-20261130T000021Z-8a68f4f9.jsonl, step chat-S1-2), and Chromium through Playwright,
as scripts/walk_beside_gap_36.py made print 8. No model call, no spend; logs go to a folder outside the repo. SYNTHETIC
data. English only.

    uv run --with playwright==1.57.0 python -X utf8 scripts/walk_held_answer_36.py --logs <folder outside the repo>
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import regulator_order31 as o31  # noqa: E402
import reach_order27 as r27  # noqa: E402
import walk_beside_gap_36 as b36  # noqa: E402
import walk_words_buttons as w  # noqa: E402

b36.PORT = 8779
b36.BASE = f"http://127.0.0.1:{b36.PORT}"
RECORDED = REPO / "runs" / "freeze-2026-11-30-reask-31-after-36" / "chat-S1-en-20261130T000021Z-8a68f4f9.jsonl"
SHOT = b36.SHOTS / "staff-adviser-held-en.png"


def walk() -> None:
    from playwright.sync_api import sync_playwright

    b36.SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME))
        customer = browser.new_context(viewport={"width": 1280, "height": 900}).new_page()
        staff = browser.new_context(viewport={"width": 1280, "height": 1400}).new_page()
        staff.goto(b36.BASE + "/staff")
        staff.wait_for_selector("#name option", state="attached")
        staff.select_option("#name", r27.STAFF_C)
        staff.fill("#passcode", w.PASS)
        staff.click("#sign-in-form button[type=submit]")
        staff.wait_for_selector("#desk:not([hidden])")
        customer.goto(b36.BASE + "/customer")
        customer.wait_for_selector("#subscriber option", state="attached")
        customer.select_option("#subscriber", "S1")
        customer.select_option("#lang", "en")
        customer.click("#start-form button[type=submit]")
        customer.wait_for_selector("#chat:not([hidden])")
        customer.fill("#message", r27.UK_FIRST["en"])
        customer.click("#send")
        customer.wait_for_timeout(1500)
        staff.wait_for_timeout(1800)
        staff.locator("#cases li button").last.click()
        staff.wait_for_selector("#case-view:not([hidden])")
        staff.fill("#adviser-text", o31.items()["L1"]["en"])
        staff.click("#adviser-form button[type=submit]")
        staff.wait_for_selector("#adviser-answer > *")  # the page's CSP forbids wait_for_function's eval
        staff.wait_for_timeout(500)
        print(f"en L1: the adviser box, as the page shows it:\n{staff.inner_text('#adviser-answer')}\n", flush=True)
        staff.locator("#adviser-answer").screenshot(path=str(SHOT))
        print(f"shot {SHOT.relative_to(REPO).as_posix()}", flush=True)
        browser.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", required=True, help="a folder outside the repo")
    args = parser.parse_args(argv)
    logs = Path(args.logs).resolve()
    if REPO in logs.parents or logs == REPO:
        print("--logs must be outside the repo; nothing run")
        return 2
    b36.CALLS["en"] = b36.recorded_calls(RECORDED)
    b36.NOW[0] = "en"
    print(f"en: recorded reply {RECORDED.name} chat-S1-2-adviser: {[n for n, _ in b36.CALLS['en']]}", flush=True)
    b36.serve(logs)
    walk()
    return 0


if __name__ == "__main__":
    sys.exit(main())
