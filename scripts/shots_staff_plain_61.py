"""Final order 61, step 5: the shots into docs/report-back/order61-shots/ at 1920 x 1080, 1366 x 768 and 390 x 844, each
with its sideways overflow: staff with no case open; a case open with the code's reasons folded, then unfolded; the
adviser desk with one answer. The same server and mock as walk_staff_adviser_57.py (walk_beside_gap_36.serve: care
returns no tool call, so a customer chat is handed to a person; the adviser's reply is order 35b's recorded English G1
reply). No model call, no spend; logs go to a folder outside the repo. SYNTHETIC data; no page word is written here.

    uv run --no-project --python <repo python> --with playwright==1.57.0 python -X utf8 scripts/shots_staff_plain_61.py \
        --logs <folder outside the repo>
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

SHOTS = REPO / "docs" / "report-back" / "order61-shots"
SIZES = ((1920, 1080), (1366, 768), (390, 844))
PORT = 8861

MEASURE = """() => {
  const d = document.documentElement, q = (s) => document.querySelector(s);
  const fold = q('#case-details details.code-reasons');
  return {window: innerWidth + 'x' + innerHeight, sideways_px: Math.max(0, d.scrollWidth - innerWidth),
          tiles: [...document.querySelectorAll('#cases li, #desk-cases li')].filter((e) => e.offsetParent !== null)
                   .slice(0, 2).map((e) => [...e.children].slice(0, 3).map((c) => c.textContent)),
          why: q('#case-details .case-why p') && q('#case-details .case-why p').offsetParent !== null
               ? q('#case-details .case-why p').textContent : null,
          clause_links: [...document.querySelectorAll('#case-details .case-law a, #thread a.clause-link')]
                          .map((a) => a.textContent),
          fold_open: fold ? fold.open : null};
}"""


def shots(logs: Path) -> None:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []
    question = o31.items()["G1"]["en"]

    def watch(pg):
        pg.on("console", lambda m: errors.append(f"{m.type}: {m.text}") if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))

    b36.PORT, b36.BASE = PORT, f"http://127.0.0.1:{PORT}"
    b36.NOW[0] = "en"
    path = b36.RECORDED["en"][1]
    b36.CALLS["en"] = b36.recorded_calls(path)
    print(f"adviser reply: {path.name}: {[n for n, _ in b36.CALLS['en']]}", flush=True)
    b36.serve(logs)
    base = b36.BASE
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        for width, height in SIZES:
            size = f"{width}x{height}"
            ctx = browser.new_context(viewport={"width": width, "height": height})
            pg = ctx.new_page()
            watch(pg)

            def shot(name):
                pg.wait_for_timeout(500)
                out = SHOTS / f"{name}-{size}.png"
                pg.screenshot(path=str(out))
                print(f"shot {out.relative_to(REPO).as_posix()}: {json.dumps(pg.evaluate(MEASURE), ensure_ascii=False)}",
                      flush=True)

            for subscriber in ("S2", "S4"):  # two chats handed to a person, through the customer page
                c = ctx.new_page()
                c.goto(base + "/customer")
                c.wait_for_selector("#cards .card")
                c.click(f"#cards .card[data-id={subscriber}]")
                c.click("#start-form button[type=submit]")
                c.wait_for_selector("#chat:not([hidden])")
                c.fill("#message", r27.UK_FIRST["en"])
                c.click("#send")
                c.wait_for_function(f"() => document.querySelector('#lines').textContent.includes("
                                    f"{json.dumps(r27.UK_FIRST['en'][:30])})")
                c.close()
            pg.goto(base + "/staff")
            pg.wait_for_selector("#name option", state="attached")
            pg.select_option("#name", r27.STAFF_C)
            pg.fill("#passcode", w.PASS)
            pg.click("#sign-in-form button[type=submit]")
            pg.wait_for_selector("#who:not([hidden])")
            pg.wait_for_function("() => document.querySelectorAll('#cases li').length >= 2")
            shot("staff-no-case")
            pg.locator("#cases li button").first.click()
            pg.wait_for_selector("#case-details article")
            pg.locator("#case-details article h3").first.scroll_into_view_if_needed()
            shot("staff-case-open-fold-closed")
            pg.locator("#case-details details.code-reasons summary").first.click()
            pg.locator("#case-details details.code-reasons").first.scroll_into_view_if_needed()
            shot("staff-case-open-fold-open")
            pg.click("nav.tabs a:text-is('Adviser desk')")
            pg.wait_for_selector("#desk-chat:not([hidden])")
            pg.wait_for_selector("#desk-cases li")
            pg.fill("#question", question)
            pg.click("#ask")
            pg.wait_for_selector("#thread .desk-answer")
            shot("adviser-answer")
            ctx.close()
        browser.close()
    known = [e for e in errors if "404" in e or "401" in e]  # /favicon.ico and /staff/api/me (order 44 v2 stop 2)
    print(f"console errors: {len(errors)}; 401/404 (excused) {len(known)}; any other: {len(errors) - len(known)} "
          f"{[e for e in errors if e not in known]}", flush=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", required=True, help="a folder outside the repo")
    logs = Path(parser.parse_args(argv).logs).resolve()
    if REPO in logs.parents or logs == REPO:
        print("--logs must be outside the repo; nothing run")
        return 2
    shots(logs)
    print(f"done: 12 shots in {SHOTS.relative_to(REPO).as_posix()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
