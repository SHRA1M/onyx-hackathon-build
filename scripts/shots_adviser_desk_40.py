"""Final order 40, step 4: the adviser desk on the mock at 1920 x 1080 and 1366 x 768, into
docs/report-back/order40-shots/. The real server (onyx/server.py, the live settings) behind a mock model whose adviser
reply is order 35b's recorded English G1 reply (a cite and a flag_gap, as walk_beside_gap_36.py replays it), so both
answers on the page are that one recorded reply, drawn by the staff page's own function. One fresh server per size. No
model call, no spend; logs go to a folder outside the repo. SYNTHETIC data. The builder writes no page word and no
question: the two questions are read by code from order 31's set (G1 and L1, English).

    uv run --with playwright==1.57.0 python -X utf8 scripts/shots_adviser_desk_40.py --logs <folder outside the repo>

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
import walk_beside_gap_36 as b36  # noqa: E402
import walk_words_buttons as w  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order40-shots"
SIZES = ((1920, 1080, 8783), (1366, 768, 8784))

DESK_CHECK = """() => {
  const q = (s) => document.querySelector(s), box = (e) => e.getBoundingClientRect();
  const shown = (s) => { const e = q(s); return !!e && !e.hidden && e.offsetParent !== null; };
  const thread = q('#thread'), form = q('#ask-form');
  return {signed_in_line: shown('#who'), sign_in_form: shown('#sign-in-form'), desk: shown('#desk-chat'),
          link: q('.page-link a') ? [q('.page-link a').textContent, q('.page-link a').getAttribute('href')] : null,
          customer_file: q('#subscriber') ? [q('#subscriber').value, q('#subscriber').disabled] : null,
          questions: [...document.querySelectorAll('#thread .from-desk .said')].map((e) => e.textContent.slice(0, 60)),
          answers: document.querySelectorAll('#thread .desk-answer').length,
          verdict_lines: [...document.querySelectorAll('#thread .verdict-line')].map((e) => e.textContent),
          gap_lines: document.querySelectorAll('#thread .gap-beside li').length,
          case_panel: !!q('#case-details'), customer_chat: !!q('#staff-lines'),
          thread_px: shown('#thread') ? Math.round(box(thread).height) : 0,
          form_bottom_gap_px: shown('#ask-form') ? Math.round(innerHeight - box(form).bottom) : null,
          page_taller_than_window: document.documentElement.scrollHeight > innerHeight,
          sideways: document.documentElement.scrollWidth > document.documentElement.clientWidth};
}"""

STAFF_CHECK = """() => ({link: document.querySelector('.page-link a') ? [document.querySelector('.page-link a').textContent,
                         document.querySelector('.page-link a').getAttribute('href')] : null,  // final order 57: gone
  desk_shown: !document.querySelector('#desk').hidden,
  cases_listed: document.querySelectorAll('#cases li').length,
  page_taller_than_window: document.documentElement.scrollHeight > innerHeight,
  sideways: document.documentElement.scrollWidth > document.documentElement.clientWidth})"""


def walk(logs: Path) -> list[str]:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    taken: list[str] = []
    items = o31.items()
    questions = [items["G1"]["en"], items["L1"]["en"]]

    def shot(page, name, check):
        page.wait_for_timeout(600)
        path = SHOTS / f"{name}.png"
        page.screenshot(path=str(path))  # the window as seen, not the full page
        taken.append(path.name)
        print(f"shot {path.relative_to(REPO).as_posix()}: {json.dumps(page.evaluate(check), ensure_ascii=False)}",
              flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        for width, height, port in SIZES:
            b36.PORT, b36.BASE = port, f"http://127.0.0.1:{port}"
            b36.serve(logs / f"{width}x{height}")
            size = f"{width}x{height}"
            page = browser.new_context(viewport={"width": width, "height": height}).new_page()
            page.goto(b36.BASE + "/adviser")
            page.wait_for_selector("#sign-in-form:not([hidden])")
            page.wait_for_selector("#name option", state="attached")
            shot(page, f"adviser-signed-out-{size}", DESK_CHECK)
            page.select_option("#name", r27.STAFF_C)
            page.fill("#passcode", w.PASS)
            page.click("#sign-in-form button[type=submit]")
            page.wait_for_selector("#desk-chat:not([hidden])")
            page.wait_for_selector("#subscriber option", state="attached")
            page.select_option("#subscriber", "S1")
            shot(page, f"adviser-signed-in-empty-{size}", DESK_CHECK)
            for n, text in enumerate(questions, 1):
                page.fill("#question", text)
                page.press("#question", "Enter")  # Enter alone sends
                page.locator("#thread .desk-answer").nth(n - 1).wait_for()
            shot(page, f"adviser-after-two-questions-{size}", DESK_CHECK)
            page.goto(b36.BASE + "/staff")
            page.wait_for_selector("#desk:not([hidden])")
            shot(page, f"staff-with-adviser-link-{size}", STAFF_CHECK)
            page.context.close()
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
    _, path = b36.RECORDED["en"]
    b36.CALLS["en"] = b36.recorded_calls(path)
    b36.NOW[0] = "en"
    print(f"adviser reply: {path.name} chat-S1-2-adviser: {[n for n, _ in b36.CALLS['en']]}", flush=True)
    taken = walk(logs)
    print(f"done: {len(taken)} shots in {SHOTS.relative_to(REPO).as_posix()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
