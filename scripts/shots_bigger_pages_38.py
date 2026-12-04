"""Final order 38, done means 3: the two pages on the mock at 1920 x 1080 and 1366 x 768, into
docs/report-back/order38-shots/. The real server (onyx/server.py) behind the mock model of scripts/walk_beside_gap_36.py
(the adviser answers with a recorded order 35b or after-36 reply; care makes no tool call, so the chat goes to a person),
plus the sale of scripts/walk_words_buttons.py for the offer panel and the code box. Chromium through Playwright. No
model call, no spend; logs go to a folder outside the repo. SYNTHETIC data. The builder writes no Arabic and no page
word: every typed message is read by code from order 27's and order 31's sets.

    uv run --with playwright==1.57.0 python -X utf8 scripts/shots_bigger_pages_38.py --logs <folder outside the repo>

Per shot it prints what the order asks to see: the message list scrolls with a bar, the newest message is the last one
visible, the message box sits at the foot of the window, the page is no taller than the window, nothing is cut off.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import regulator_order31 as o31  # noqa: E402
import reach_order27 as r27  # noqa: E402
import walk_beside_gap_36 as b36  # noqa: E402
import walk_held_answer_36 as h36  # noqa: E402
import walk_words_buttons as w  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order38-shots"
SIZES = ((1920, 1080), (1366, 768))
b36.PORT = 8780
b36.BASE = f"http://127.0.0.1:{b36.PORT}"
MODE = ["handover"]  # "handover": care makes no tool call; "sale": care proposes the UK bundle (order 25b-1's walk)
ROUNDS = 6  # customer and staff lines each: 12 messages, plus the opening and the hand-over lines

CUSTOMER_CHECK = """() => {
  const lines = document.getElementById('lines'), form = document.getElementById('say-form');
  const last = lines.lastElementChild, lr = lines.getBoundingClientRect();
  const br = last ? last.getBoundingClientRect() : null, fr = form.getBoundingClientRect();
  return {messages: lines.children.length, overflow_y: getComputedStyle(lines).overflowY,
          scrolls: lines.scrollHeight > lines.clientHeight,
          newest_last_visible: !!br && br.bottom <= lr.bottom + 1 && br.top >= lr.top - 1,
          at_bottom: lines.scrollTop + lines.clientHeight >= lines.scrollHeight - 2,
          form_bottom_gap_px: Math.round(innerHeight - fr.bottom),
          page_taller_than_window: document.documentElement.scrollHeight > innerHeight,
          sideways: document.documentElement.scrollWidth > document.documentElement.clientWidth,
          dir: getComputedStyle(document.body).direction,
          said_px: last ? getComputedStyle(last.querySelector('.said') || last).fontSize : null,
          body_px: getComputedStyle(document.body).fontSize};
}"""

STAFF_CHECK = """() => {
  const v = document.getElementById('case-view'), l = document.getElementById('staff-lines');
  const a = document.getElementById('adviser-answer'), c = document.getElementById('cases');
  const cut = [...v.children].filter((e) => {
    const r = e.getBoundingClientRect(), p = v.getBoundingClientRect();
    return r.height > 0 && (r.bottom > p.bottom + 1 || r.top < p.top - 1);
  }).map((e) => e.id || e.tagName.toLowerCase());
  return {page_taller_than_window: document.documentElement.scrollHeight > innerHeight,
          sideways: document.documentElement.scrollWidth > document.documentElement.clientWidth,
          case_view_overflow: getComputedStyle(v).overflowY, case_view_cut: cut,
          case_view_scrolls: v.scrollHeight > v.clientHeight,
          lines_overflow_y: getComputedStyle(l).overflowY, lines_scroll: l.scrollHeight > l.clientHeight,
          answer_overflow_y: getComputedStyle(a).overflowY, answer_scroll: a.scrollHeight > a.clientHeight,
          cases_overflow_y: getComputedStyle(c).overflowY,
          body_px: getComputedStyle(document.body).fontSize,
          button_px: getComputedStyle(document.querySelector('#adviser-form button')).fontSize};
}"""


def reply(request_id: str, messages, tools=None):
    if "-adviser" in request_id:
        return {"tool_calls": b36.CALLS[b36.NOW[0]]}
    return w._sale() if MODE[0] == "sale" else {}


def texts(lang: str) -> list[str]:
    items = o31.items()
    return [items[k][lang] for k in sorted(items)][: ROUNDS * 2]


def walk(logs: Path) -> list[str]:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    taken: list[str] = []

    def shot(page, name, check):
        page.wait_for_timeout(1800)  # two polls
        path = SHOTS / f"{name}.png"
        page.screenshot(path=str(path))  # the window as seen, not the full page
        taken.append(path.name)
        print(f"shot {path.relative_to(REPO).as_posix()}: {json.dumps(page.evaluate(check))}", flush=True)

    with sync_playwright() as p:
        # Headless Chromium hides scroll bars unless told not to; the order asks to see them.
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        for width, height in SIZES:
            size = f"{width}x{height}"
            viewport = {"width": width, "height": height}
            staff = browser.new_context(viewport=viewport).new_page()
            staff.goto(b36.BASE + "/staff")
            staff.wait_for_selector("#name option", state="attached")
            staff.select_option("#name", r27.STAFF_C)
            staff.fill("#passcode", w.PASS)
            staff.click("#sign-in-form button[type=submit]")
            staff.wait_for_selector("#desk:not([hidden])")
            customer = browser.new_context(viewport=viewport)

            def start(lang):
                page = customer.new_page()
                page.goto(b36.BASE + "/customer")
                page.wait_for_selector("#subscriber option", state="attached")
                page.select_option("#subscriber", "S1")
                page.select_option("#lang", lang)
                page.click("#start-form button[type=submit]")
                page.wait_for_selector("#chat:not([hidden])")
                return page

            def say(page, text):
                page.fill("#message", text)
                page.click("#send")
                page.wait_for_timeout(900)

            def open_last():
                staff.wait_for_timeout(1800)
                staff.locator("#cases li button").last.click()
                staff.wait_for_selector("#case-view:not([hidden])")

            # 1, 2: a long chat in each language; then the staff page with the adviser's answer (gap line beside it).
            for lang in ("en", "ar"):
                MODE[0] = "handover"
                b36.NOW[0] = lang
                page = start(lang)
                said = texts(lang)
                say(page, r27.UK_FIRST[lang])
                open_last()
                for n in range(ROUNDS):
                    say(page, said[2 * n])
                    staff.fill("#reply-text", said[2 * n + 1])
                    staff.click("#reply-form button[type=submit]")
                    staff.wait_for_timeout(700)
                shot(page, f"customer-{lang}-long-chat-{size}", CUSTOMER_CHECK)
                staff.fill("#adviser-text", o31.items()[b36.RECORDED[lang][0]][lang])
                staff.click("#adviser-form button[type=submit]")
                staff.wait_for_selector("#adviser-answer .gap-beside")
                shot(staff, f"staff-{lang}-chat-and-adviser-gap-beside-{size}", STAFF_CHECK)
            # 3: the offer panel, then the code box (order 25b-1's rule decides which one shows).
            MODE[0] = "sale"
            page = start("en")
            say(page, "Add the UK bundle.")
            page.wait_for_selector("#offer:not([hidden])")
            shot(page, f"customer-en-offer-{size}", CUSTOMER_CHECK)
            page.click("#accept")
            page.wait_for_selector("#code-box:not([hidden])")
            shot(page, f"customer-en-code-box-{size}", CUSTOMER_CHECK)
            # 4: the held answer of scripts/walk_held_answer_36.py.
            MODE[0] = "handover"
            b36.NOW[0] = "held"
            page = start("en")
            say(page, r27.UK_FIRST["en"])
            open_last()
            staff.fill("#adviser-text", o31.items()["L1"]["en"])
            staff.click("#adviser-form button[type=submit]")
            staff.wait_for_selector("#adviser-answer > *")
            shot(staff, f"staff-en-held-answer-{size}", STAFF_CHECK)
            customer.close()
            staff.context.close()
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
    for lang, (_, path) in b36.RECORDED.items():
        b36.CALLS[lang] = b36.recorded_calls(path)
    b36.CALLS["held"] = b36.recorded_calls(h36.RECORDED)
    b36.reply = reply  # the server below takes its model from b36.reply
    b36.serve(logs)
    taken = walk(logs)
    print(f"done: {len(taken)} shots in {SHOTS.relative_to(REPO).as_posix()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
