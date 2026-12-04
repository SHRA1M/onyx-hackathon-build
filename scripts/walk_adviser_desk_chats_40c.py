"""Final order 40c, step 3 checks 2 and 3: the adviser desk's list of open customer chats, walked on the mock, and the
shots into docs/report-back/order40c-shots/ at 1920 x 1080 and 1366 x 768. The real server behind order 36's mock
(walk_beside_gap_36.serve): care returns no tool call, so a customer chat is handed to a person and has a case; the
adviser reply is order 35b's recorded English G1 reply, as order 40's shots use. One fresh server per size. No model
call, no spend; logs go to a folder outside the repo. SYNTHETIC data. The builder writes no page word and no question:
the customer's text is order 27's UK_FIRST, the two desk questions order 31's G1 and L1, all read by code.

    uv run --with playwright==1.57.0 python -X utf8 scripts/walk_adviser_desk_chats_40c.py --logs <folder outside the repo>

Per size: sign in on /adviser (shot: no chats); a customer chat on S2 to its hand-over; /adviser shows the count line
and the row (shot); "Open" lands on /staff with that chat and its case (shot); back on /adviser, two questions with no
case get their answers. Every shot prints the page's measured heights.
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
import regulator_order31 as o31  # noqa: E402
import walk_beside_gap_36 as b36  # noqa: E402
import walk_words_buttons as w  # noqa: E402
from onyx import server  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order40c-shots"
SIZES = ((1920, 1080, 8785), (1366, 768, 8786))
WORDS = json.loads(server.PAGE_TEXT.read_text(encoding="utf-8"))

MEASURE = """() => {
  const d = document.documentElement, q = (s) => document.querySelector(s);
  const h = (s) => { const e = q(s); return e && !e.hidden && e.offsetParent !== null ? Math.round(e.getBoundingClientRect().height) : 0; };
  return {window_h: innerHeight, page_h: d.scrollHeight, page_taller_than_window: d.scrollHeight > innerHeight,
          sideways: d.scrollWidth > d.clientWidth, thread_px: h('#thread'), chats_px: h('#desk-chats'),
          staff_lines_px: h('#staff-lines')};
}"""

DESK = """() => {
  const q = (s) => document.querySelector(s), shown = (s) => !!q(s) && !q(s).hidden;
  return {count: shown('#desk-chats-count') ? q('#desk-chats-count').textContent : null,
          none: shown('#desk-no-chats') ? q('#desk-no-chats').textContent : null,
          rows: [...document.querySelectorAll('#desk-cases li')].map((e) => e.firstChild.textContent.trim()),
          answers: document.querySelectorAll('#thread .desk-answer').length,
          customer_messages: document.querySelectorAll('#staff-lines, #desk-chats .line').length};
}"""

STAFF = """() => ({address: location.pathname + location.hash, case_view: !document.querySelector('#case-view').hidden,
  cases: [...document.querySelectorAll('#case-details h3')].map((e) => e.textContent),
  customer_lines: [...document.querySelectorAll('#staff-lines .said, #staff-lines p')].map((e) => e.textContent.slice(0, 50))})"""


def walk(logs: Path) -> tuple[list[str], list[str]]:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    taken: list[str] = []
    lines: list[str] = []
    items = o31.items()
    questions = [items["G1"]["en"], items["L1"]["en"]]

    def say(text):
        print(text, flush=True)
        lines.append(text)

    def shot(page, name, check):
        page.wait_for_timeout(600)
        path = SHOTS / f"{name}.png"
        page.screenshot(path=str(path))  # the window as seen
        taken.append(path.name)
        say(f"shot {path.relative_to(REPO).as_posix()}: {json.dumps(page.evaluate(check), ensure_ascii=False)} "
            f"measured {json.dumps(page.evaluate(MEASURE))}")

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        for width, height, port in SIZES:
            b36.PORT, b36.BASE = port, f"http://127.0.0.1:{port}"
            b36.serve(logs / f"{width}x{height}")
            size = f"{width}x{height}"
            say(f"--- {size}, port {port}")
            page = browser.new_context(viewport={"width": width, "height": height}).new_page()
            page.goto(b36.BASE + "/adviser")
            page.wait_for_selector("#name option", state="attached")
            page.select_option("#name", r27.STAFF_C)
            page.fill("#passcode", w.PASS)
            page.click("#sign-in-form button[type=submit]")
            page.wait_for_selector("#desk-chats:not([hidden])")
            page.wait_for_selector("#desk-no-chats:not([hidden])")
            say(f"1 signed in on /adviser as {r27.STAFF_C}")
            shot(page, f"desk-no-chats-{size}", DESK)

            customer = browser.new_context(viewport={"width": 1280, "height": 900}).new_page()
            customer.goto(b36.BASE + "/customer")
            customer.wait_for_selector("#subscriber option", state="attached")
            customer.select_option("#subscriber", "S2")
            customer.select_option("#lang", "en")
            customer.click("#start-form button[type=submit]")
            customer.wait_for_selector("#chat:not([hidden])")
            customer.fill("#message", r27.UK_FIRST["en"])
            customer.click("#send")
            customer.wait_for_timeout(1500)
            say("2 a customer chat on S2 sent order 27's UK_FIRST; care returned nothing, so it is handed to a person")

            page.locator("#desk-cases li").first.wait_for(timeout=8000)
            got = page.evaluate(DESK)
            assert got["count"] == WORDS["desk_chats_count_one"]["en"] and len(got["rows"]) == 1, got
            say(f"3 /adviser shows {got['count']!r} and the row {got['rows']}")
            shot(page, f"desk-one-row-{size}", DESK)

            page.locator("#desk-cases li button").first.click()
            page.wait_for_url("**/staff", timeout=8000)
            page.wait_for_selector("#case-view:not([hidden])")
            page.wait_for_function("() => document.querySelectorAll('#case-details article').length > 0")
            page.wait_for_function(f"() => document.querySelector('#staff-lines').textContent.includes("
                                   f"{json.dumps(r27.UK_FIRST['en'][:30])})")
            got = page.evaluate(STAFF)
            assert got["address"] == "/staff" and got["case_view"] and got["cases"], got
            say(f"4 Open landed on {got['address']} with the case view open, cases {got['cases']}")
            shot(page, f"staff-from-open-{size}", STAFF)

            page.goto(b36.BASE + "/adviser")
            page.wait_for_selector("#desk-chat:not([hidden])")
            page.wait_for_selector("#subscriber option", state="attached")
            page.select_option("#subscriber", "S1")
            for n, text in enumerate(questions, 1):
                page.fill("#question", text)
                page.press("#question", "Enter")
                page.locator("#thread .desk-answer").nth(n - 1).wait_for(timeout=15000)
            got = page.evaluate(DESK)
            assert got["answers"] == 2, got
            say(f"5 back on /adviser: two questions with no case, {got['answers']} answers; the list still "
                f"{got['count']!r}")
            page.context.close()
            customer.context.close()
        browser.close()
    return taken, lines


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", required=True, help="a folder outside the repo")
    args = parser.parse_args(argv)
    logs = Path(args.logs).resolve()
    if REPO in logs.parents or logs == REPO:
        print("--logs must be outside the repo; nothing run")
        return 2
    _, path = b36.RECORDED["en"]
    b36.CALLS["en"] = b36.recorded_calls(path)
    b36.NOW[0] = "en"
    print(f"adviser reply: {path.name} chat-S1-2-adviser: {[n for n, _ in b36.CALLS['en']]}", flush=True)
    taken, _ = walk(logs)
    print(f"done: {len(taken)} shots in {SHOTS.relative_to(REPO).as_posix()}, walk passed at both sizes", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
