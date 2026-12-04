"""Final order 38b, step 4: the pages on the mock at 1920 x 1080 and 1366 x 768, into docs/report-back/order38b-shots/.
The real server (onyx/server.py, the live settings, one_handover on) behind the mock model of scripts/shots_bigger_pages_38.py
(care makes no tool call, so every reply is handed over; "sale" mode proposes the UK bundle for the offer panel). One
fresh server per size, so each size's case list holds that size's chats only. Chromium through Playwright. No model
call, no spend; logs go to a folder outside the repo. SYNTHETIC data. The builder writes no Arabic and no page word:
every typed message is read by code from order 27's and order 31's sets.

    uv run --with playwright==1.57.0 python -X utf8 scripts/shots_handover_38b.py --logs <folder outside the repo>

Per shot it prints what the order asks to see.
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
import shots_bigger_pages_38 as s38  # noqa: E402
import walk_beside_gap_36 as b36  # noqa: E402
import walk_words_buttons as w  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order38b-shots"
SIZES = ((1920, 1080, 8781), (1366, 768, 8782))

CUSTOMER_CHECK = """() => {
  const q = (s) => document.querySelector(s), box = (e) => e ? e.getBoundingClientRect() : null;
  const lines = q('#lines'), chat = q('#chat'), controls = q('.controls'), complain = q('#complain');
  const staff = [...document.querySelectorAll('#lines .from-staff .who')].map((e) => e.textContent);
  const lr = box(lines), cr = box(chat), fr = box(q('#say-form'));
  return {complain_in_send_row: complain.parentElement.classList.contains('send-row'),
          complain_shown: !complain.hidden && complain.offsetParent !== null,
          side_column_display: getComputedStyle(controls).display,
          offer_shown: !q('#offer').hidden, code_box_shown: !q('#code-box').hidden,
          lines_width_px: Math.round(lr.width), chat_inner_width_px: Math.round(cr.width - 2 * parseFloat(getComputedStyle(chat).paddingLeft)),
          staff_labels: staff, dir: getComputedStyle(document.body).direction,
          form_bottom_gap_px: Math.round(innerHeight - fr.bottom),
          page_taller_than_window: document.documentElement.scrollHeight > innerHeight,
          sideways: document.documentElement.scrollWidth > document.documentElement.clientWidth};
}"""

STAFF_CHECK = """() => {
  const q = (s) => document.querySelector(s), box = (e) => e.getBoundingClientRect();
  const v = q('#case-view'), details = q('#case-details'), lines = q('#staff-lines');
  const left = (e) => Math.round(box(e).left);
  const cut = [...v.children].filter((e) => {
    const r = box(e), p = box(v);
    return r.height > 0 && (r.bottom > p.bottom + 1 || r.top < p.top - 1);
  }).map((e) => e.id || e.tagName.toLowerCase());
  return {cases_listed: document.querySelectorAll('#cases li').length,
          case_list: [...document.querySelectorAll('#cases li')].map((e) => e.firstChild.textContent.trim()),
          chat_left_px: left(lines), reply_left_px: left(q('#reply-form')),
          details_left_px: left(details), adviser_form_left_px: left(q('#adviser-form')),
          details_on_adviser_side: left(details) === left(q('#adviser-form')) && left(details) > left(lines),
          details_above_adviser_form: box(details).bottom <= box(q('#adviser-form')).top + 1,
          case_view_cut: cut,
          staff_labels: [...document.querySelectorAll('#staff-lines .from-staff .who')].map((e) => e.textContent),
          page_taller_than_window: document.documentElement.scrollHeight > innerHeight,
          sideways: document.documentElement.scrollWidth > document.documentElement.clientWidth};
}"""

LIST_CHECK = """() => ({cases_listed: document.querySelectorAll('#cases li').length,
  case_list: [...document.querySelectorAll('#cases li')].map((e) => e.firstChild.textContent.trim()),
  page_taller_than_window: document.documentElement.scrollHeight > innerHeight,
  sideways: document.documentElement.scrollWidth > document.documentElement.clientWidth})"""


def walk() -> list[str]:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    taken: list[str] = []
    items = o31.items()
    said = {lang: [items[k][lang] for k in sorted(items)] for lang in ("en", "ar")}

    def shot(page, name, check):
        page.wait_for_timeout(1800)  # two polls
        path = SHOTS / f"{name}.png"
        page.screenshot(path=str(path))
        taken.append(path.name)
        print(f"shot {path.relative_to(REPO).as_posix()}: {json.dumps(page.evaluate(check), ensure_ascii=False)}",
              flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        for width, height, port in SIZES:
            b36.PORT, b36.BASE = port, f"http://127.0.0.1:{port}"
            b36.serve(LOGS[0] / f"{width}x{height}")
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

            def reply(text):
                staff.fill("#reply-text", text)
                staff.press("#reply-text", "Enter")  # point 5: Enter sends
                staff.wait_for_timeout(900)

            # English: three customer messages, each handed over: one case in the list; the complaint button in the row.
            s38.MODE[0] = "handover"
            page = start("en")
            for text in said["en"][:3]:
                say(page, text)
            shot(page, f"customer-en-complaint-in-row-{size}", CUSTOMER_CHECK)
            staff.wait_for_timeout(1800)
            shot(staff, f"staff-list-after-three-messages-one-case-{size}", LIST_CHECK)
            staff.locator("#cases li button").last.click()
            staff.wait_for_selector("#case-view:not([hidden])")
            reply(said["en"][3])
            say(page, said["en"][4])  # taken silently: no automated line after it
            shot(page, f"customer-en-after-staff-reply-{size}", CUSTOMER_CHECK)
            shot(staff, f"staff-en-chat-open-details-on-adviser-side-{size}", STAFF_CHECK)
            # Arabic: one message handed over, a staff reply, the name on the line.
            page = start("ar")
            say(page, r27.UK_FIRST["ar"])
            staff.wait_for_timeout(1800)
            staff.locator("#cases li button").last.click()
            staff.wait_for_selector("#case-view:not([hidden])")
            reply(said["ar"][3])
            shot(page, f"customer-ar-after-staff-reply-{size}", CUSTOMER_CHECK)
            # The offer showing: the side column back.
            s38.MODE[0] = "sale"
            page = start("en")
            say(page, "Add the UK bundle.")
            page.wait_for_selector("#offer:not([hidden])")
            shot(page, f"customer-en-offer-{size}", CUSTOMER_CHECK)
            customer.close()
            staff.context.close()
        browser.close()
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
    b36.reply = s38.reply  # care: no tool call (hand-over) or the UK sale; the adviser is not asked here
    taken = walk()
    print(f"done: {len(taken)} shots in {SHOTS.relative_to(REPO).as_posix()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
