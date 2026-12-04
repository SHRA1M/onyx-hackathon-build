"""Final order 65: shots of the five pages on the mock, for the PC check (step 1.3 and done means 6) and the phone shots
(step 6). The real server behind order 36's mock (walk_beside_gap_36.serve): care returns no tool call, so a customer
chat is handed to a person and has a case; the adviser's reply is order 35b's recorded English G1 reply. No model call,
no spend; logs go to a folder outside the repo. SYNTHETIC data. No page word and no message is written here: the
customer's text is order 27's UK_FIRST, the desk question order 31's G1, each read by code.

    uv run --no-project --python <repo python> --with playwright==1.57.0 python -X utf8 scripts/shots_fit_screens_65.py \
        --mode pc|phone --out <folder> --logs <folder outside the repo>

pc: at 1920 x 1080 and 1366 x 768: cards, Maryam's chat after her first answer, staff with a case open, the adviser
desk after one answer, Evidence top. phone: /mizan top and bottom at five sizes; at 390 x 844 cards top and scrolled
to the end, the chat in English and in Arabic, staff with a case open, the adviser after an answer, an Evidence table
section and the map. One line per shot, flushed, with the page's sideways overflow and height.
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

PORT = 8865
PC = ((1920, 1080), (1366, 768))
MIZAN = ((1920, 1080), (1920, 945), (1366, 768), (390, 844), (360, 740))
PHONE = (390, 844)

MEASURE = """() => ({window: innerWidth + 'x' + innerHeight,
  sideways_px: Math.max(0, document.documentElement.scrollWidth - innerWidth),
  page_h: document.documentElement.scrollHeight})"""


def main(argv=None) -> int:
    from playwright.sync_api import sync_playwright

    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("pc", "phone"), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--logs", required=True, help="a folder outside the repo")
    args = ap.parse_args(argv)
    out, logs = Path(args.out).resolve(), Path(args.logs).resolve()
    if REPO in logs.parents or logs == REPO:
        print("--logs must be outside the repo; nothing run")
        return 2
    out.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []

    b36.PORT, b36.BASE = PORT, f"http://127.0.0.1:{PORT}"
    b36.NOW[0] = "en"
    b36.CALLS["en"] = b36.recorded_calls(b36.RECORDED["en"][1])
    b36.serve(logs)
    base = b36.BASE
    question = o31.items()["G1"]["en"]

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])

        def context(width, height):
            ctx = browser.new_context(viewport={"width": width, "height": height})
            return ctx, ctx.new_page()

        def watch(pg):
            pg.on("console", lambda m: errors.append(f"{m.type}: {m.text} at {m.location.get('url', '')}")
                  if m.type == "error" else None)
            pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))

        def shot(pg, name, size, full=False):
            pg.wait_for_timeout(400)
            path = out / f"{name}-{size}.png"
            pg.screenshot(path=str(path), full_page=full)
            print(f"shot {path.name}: {json.dumps(pg.evaluate(MEASURE))}", flush=True)

        def chat(pg, lang="en"):
            pg.goto(base + "/customer")
            pg.wait_for_selector("#cards .card")
            if lang != "en":
                pg.select_option("#lang", lang)
            pg.click("#cards .card[data-id=S2]")
            pg.click("#start-form button[type=submit]")
            pg.wait_for_selector("#chat:not([hidden])")
            pg.fill("#message", r27.UK_FIRST[lang])
            pg.click("#send")
            pg.wait_for_function("() => document.querySelectorAll('#lines li').length >= 2 && "
                                 "document.querySelector('#busy').hidden")
            pg.wait_for_timeout(300)
            pg.evaluate("() => { const l = document.querySelector('#lines'); l.scrollTop = l.scrollHeight; }")

        def staff_case(ctx, pg):
            helper = ctx.new_page()
            chat(helper)
            helper.close()
            pg.goto(base + "/staff")
            pg.wait_for_selector("#name option", state="attached")
            pg.select_option("#name", r27.STAFF_C)
            pg.fill("#passcode", w.PASS)
            pg.click("#sign-in-form button[type=submit]")
            pg.wait_for_selector("#who:not([hidden])")
            pg.wait_for_selector("#cases li button")
            pg.locator("#cases li button").last.click()
            pg.wait_for_selector("#case-view:not([hidden])")
            pg.wait_for_selector("#staff-lines li")
            fold = pg.locator("#case-details details.code-reasons")
            if fold.count():
                fold.first.evaluate("(d) => { d.open = true; }")

        def adviser(pg):
            pg.click("nav.tabs a:text-is('Adviser desk')")
            pg.wait_for_selector("#desk-chat:not([hidden])")
            pg.fill("#question", question)
            pg.click("#ask")
            pg.wait_for_selector("#thread .desk-answer")

        if args.mode == "pc":
            for width, height in PC:
                size = f"{width}x{height}"
                ctx, pg = context(width, height)
                watch(pg)
                pg.goto(base + "/customer")
                pg.wait_for_selector("#cards .card")
                shot(pg, "cards", size)
                chat(pg)
                shot(pg, "chat-maryam", size)
                staff_case(ctx, pg)
                shot(pg, "staff-case-open", size)
                adviser(pg)
                shot(pg, "adviser-answer", size)
                pg.goto(base + "/judges/")
                pg.wait_for_selector("#pane h2")
                shot(pg, "evidence-top", size)
                ctx.close()
        else:
            for width, height in MIZAN:
                size = f"{width}x{height}"
                ctx, pg = context(width, height)
                watch(pg)
                pg.goto(base + "/mizan", wait_until="networkidle")
                pg.evaluate("document.fonts.ready")
                shot(pg, "mizan-top", size)
                pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
                shot(pg, "mizan-bottom", size)
                ctx.close()
            width, height = PHONE
            size = f"{width}x{height}"
            ctx, pg = context(width, height)
            watch(pg)
            pg.goto(base + "/customer")
            pg.wait_for_selector("#cards .card")
            shot(pg, "cards-top", size)
            pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
            shot(pg, "cards-end", size)
            chat(pg)
            shot(pg, "chat-en", size)
            ar = ctx.new_page()  # a tab keeps its open chat, so the Arabic chat gets its own tab
            watch(ar)
            chat(ar, "ar")
            shot(ar, "chat-ar", size)
            ar.close()
            staff_case(ctx, pg)
            shot(pg, "staff-case-open", size)
            adviser(pg)
            shot(pg, "adviser-answer", size)
            pg.goto(base + "/judges/#standards")
            pg.wait_for_selector("#pane h2")
            pg.click("#pane button.ctl >> nth=0")  # open every fold: the tables show
            pg.locator("#pane table").first.scroll_into_view_if_needed()
            pg.evaluate("document.querySelector('#pane table').scrollIntoView({block: 'start'})")
            shot(pg, "evidence-table", size)
            pg.goto(base + "/judges/#agents")
            pg.wait_for_selector("#pane .map")
            pg.evaluate("document.querySelector('#pane .map').scrollIntoView({block: 'start'})")
            shot(pg, "evidence-map", size)
            ctx.close()
        browser.close()
    known = [e for e in errors if "favicon.ico" in e or "/staff/api/me" in e]
    other = [e for e in errors if e not in known]
    print(f"console errors: {len(errors)}; excused (favicon 404, /staff/api/me 401) {len(known)}; other {len(other)} "
          f"{other}", flush=True)
    return 1 if other else 0


if __name__ == "__main__":
    sys.exit(main())
