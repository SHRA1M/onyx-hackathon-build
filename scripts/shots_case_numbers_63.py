"""Final order 63, step 4: the shots into docs/report-back/order63-shots/ at 1920 x 1080 and 1366 x 768: the staff page
with two cases from two chats (both C-1 in their logs, shown as Case 1 and Case 2); one case open with the fold "The
code's full reasons" open (its first line names the log's id); one closed case's line. The same server and mock as
shots_staff_plain_61.py (walk_beside_gap_36.serve: care returns no tool call, so a customer chat is handed to a person).
The two chats are made once, so both sizes show the same Case 1 and Case 2. No model call, no spend; logs go to a folder
outside the repo. SYNTHETIC data; no page word is written here.

    uv run --no-project --python <repo python> --with playwright==1.57.0 python -X utf8 scripts/shots_case_numbers_63.py \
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
import walk_beside_gap_36 as b36  # noqa: E402
import walk_words_buttons as w  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order63-shots"
SIZES = ((1920, 1080), (1366, 768))
PORT = 8863
NOTE = "Customer called back; the UK bundle question is answered (synthetic note 63)."

MEASURE = """() => {
  const d = document.documentElement, q = (s) => document.querySelector(s);
  const fold = q('#case-details details.code-reasons');
  const seen = (e) => e && e.offsetParent !== null;
  return {window: innerWidth + 'x' + innerHeight, sideways_px: Math.max(0, d.scrollWidth - innerWidth),
          tiles: [...document.querySelectorAll('#cases li')].filter(seen)
                   .map((e) => e.querySelector('.case-number').textContent),
          box: seen(q('#case-details article h3')) ? q('#case-details article h3').textContent : null,
          fold_open: fold ? fold.open : null,
          fold_first: fold && fold.open ? fold.querySelector('p.case-log-id').textContent : null,
          closed: [...document.querySelectorAll('#closed-cases li')].filter(seen).map((e) => e.textContent)};
}"""


def shots(logs: Path) -> None:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []

    def watch(pg):
        pg.on("console", lambda m: errors.append(f"{m.type}: {m.text}") if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))

    b36.PORT, b36.BASE = PORT, f"http://127.0.0.1:{PORT}"
    b36.NOW[0] = "en"
    b36.CALLS["en"] = b36.recorded_calls(b36.RECORDED["en"][1])
    b36.serve(logs)
    base = b36.BASE
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        setup = browser.new_context(viewport={"width": 1366, "height": 768})
        for subscriber in ("S2", "S4"):  # two chats handed to a person, through the customer page
            c = setup.new_page()
            watch(c)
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
        setup.close()

        def signed_in(width, height):
            ctx = browser.new_context(viewport={"width": width, "height": height})
            pg = ctx.new_page()
            watch(pg)
            pg.goto(base + "/staff")
            pg.wait_for_selector("#name option", state="attached")
            pg.select_option("#name", r27.STAFF_C)
            pg.fill("#passcode", w.PASS)
            pg.click("#sign-in-form button[type=submit]")
            pg.wait_for_selector("#who:not([hidden])")
            return ctx, pg

        def shot(pg, name, size):
            pg.wait_for_timeout(600)
            out = SHOTS / f"{name}-{size}.png"
            pg.screenshot(path=str(out))
            print(f"shot {out.relative_to(REPO).as_posix()}: {json.dumps(pg.evaluate(MEASURE), ensure_ascii=False)}",
                  flush=True)

        for width, height in SIZES:  # 1 and 2: the two cases, then the second one open with its fold open
            size = f"{width}x{height}"
            ctx, pg = signed_in(width, height)
            pg.wait_for_function("() => document.querySelectorAll('#cases li').length === 2")
            shot(pg, "1-staff-two-cases", size)
            pg.locator("#cases li button").nth(1).click()
            pg.wait_for_selector("#case-details article")
            pg.locator("#case-details details.code-reasons summary").first.click()
            pg.locator("#case-details details.code-reasons").first.scroll_into_view_if_needed()
            shot(pg, "2-case-2-open-fold-open", size)
            ctx.close()

        ctx, pg = signed_in(1366, 768)  # the first case (S2's chat, H-01 on its roster) is replied to and closed
        pg.wait_for_function("() => document.querySelectorAll('#cases li').length === 2")
        first = pg.request.get(base + "/staff/api/cases").json()["cases"][0]
        print(f"closing: chat {first['chat'][:8]}..., case {first['id']}, shown as Case {first['number']}", flush=True)
        pg.locator("#cases li button").first.click()
        pg.wait_for_selector("#case-details article")
        pg.fill("#reply-text", "We are looking at it now (synthetic).")
        pg.click("#reply-send")
        pg.wait_for_selector("#case-details form.close-form")
        pg.fill("#case-details form.close-form input", NOTE)
        with pg.expect_request(lambda q: q.url.endswith("/close")) as sent:
            pg.click("#case-details form.close-form button")
        print(f"close request body: {sent.value.post_data}", flush=True)
        pg.wait_for_selector("#closed-cases li")
        ctx.close()
        for width, height in SIZES:  # 3: the closed case's line, its chat opened by its address (order 40c)
            size = f"{width}x{height}"
            ctx, pg = signed_in(width, height)
            pg.goto("about:blank")
            pg.goto(base + "/staff#chat=" + first["chat"])
            pg.wait_for_selector("#case-view:not([hidden])")
            pg.wait_for_selector("#closed-cases li")
            pg.locator("#closed-cases").scroll_into_view_if_needed()
            shot(pg, "3-closed-case-line", size)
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
    print(f"done: shots in {SHOTS.relative_to(REPO).as_posix()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
