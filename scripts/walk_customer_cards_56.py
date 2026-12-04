"""Final order 56, step 5: the walk on the mock in a browser, and the shots into docs/report-back/order56-shots/ at
1920 x 1080, 1366 x 768 and 390 x 844 (the cards on the English page and the Arabic page, and the open chat), each
with its sideways overflow in pixels and whether the page scrolls. The real server behind order 36's mock
(walk_beside_gap_36.serve). No model call, no spend; logs go to a folder outside the repo. SYNTHETIC data. The
builder writes no page word and no message.

    uv run --no-project --python <repo python> --with playwright==1.57.0 python -X utf8 \
        scripts/walk_customer_cards_56.py --logs <folder outside the repo>

The walk (1920 x 1080): open /; the cards' grid is as wide as main and reaches the bottom row (measured); double
click Maryam: a chat opens and the top right line reads "Maryam · Account S2 · made-up customer"; Staff and back: the
chat and the line are there; "Change customer": six cards; one click on Rashid picks and starts nothing; "Start the
chat": a chat opens on D1; "Change customer", Enter on Salem's card: a chat opens on S1. Console: only the two
messages order 44 v2's stop 2 ruling excused.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import walk_beside_gap_36 as b36  # noqa: E402
import walk_words_buttons as w  # noqa: E402

SHOTS = REPO / "docs" / "report-back" / "order56-shots"
SIZES = ((1920, 1080), (1366, 768), (390, 844))
PORT = 8856
WHOSE = "Maryam · Account S2 · made-up customer"  # the order's words, step 4

# The start view, measured: the grid against main's content box, the grid's foot against the bottom row's top, the
# page against the window, and each card that scrolls inside itself.
FIT = """() => {
  const d = document.documentElement, q = (s) => document.querySelector(s), box = (s) => q(s).getBoundingClientRect();
  const main = q('main'), cs = getComputedStyle(main);
  const mainW = main.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
  const grid = box('#cards'), row = box('.start-row'), form = box('#start-form');
  const cols = getComputedStyle(q('#cards')).gridTemplateColumns.split(' ').length;
  const tops = [...new Set([...document.querySelectorAll('#cards .card')].map((c) => Math.round(c.getBoundingClientRect().top)))];
  const inner = [...document.querySelectorAll('#cards .card')].filter((c) => c.scrollHeight > c.clientHeight + 1)
    .map((c) => c.dataset.id);
  return {window: innerWidth + 'x' + innerHeight, main_content_w: Math.round(mainW), grid_w: Math.round(grid.width),
          form_w: Math.round(form.width), columns: cols, rows: tops.length,
          grid_bottom: Math.round(grid.bottom), bottom_row_top: Math.round(row.top), gap_px: Math.round(row.top - grid.bottom),
          form_bottom: Math.round(form.bottom), window_h: innerHeight,
          page_scrolls: d.scrollHeight > innerHeight + 1, sideways_px: Math.max(0, d.scrollWidth - innerWidth),
          cards_scrolling_inside: inner};
}"""

STATE = """() => ({chat_shown: !document.querySelector('#chat').hidden, form_shown: !document.querySelector('#start-form').hidden,
  cards: [...document.querySelectorAll('#cards .card')].map((c) => [c.dataset.id, c.getAttribute('aria-pressed')]),
  picked: document.querySelector('#subscriber').value,
  whose: document.querySelector('#whose').textContent, whose_bold: document.querySelector('#whose-name').textContent,
  kept: sessionStorage.getItem('onyx_chat')})"""

# The line's place: its right end against the row's right end, and "Change customer" on the left.
PLACE = """() => { const r = document.querySelector('#change-row').getBoundingClientRect(),
  s = document.querySelector('#whose').getBoundingClientRect(), b = document.querySelector('#change').getBoundingClientRect();
  return {row_right: Math.round(r.right), whose_right: Math.round(s.right), whose_left: Math.round(s.left),
          change_right: Math.round(b.right), same_line: Math.abs((s.top + s.bottom) / 2 - (b.top + b.bottom) / 2) < 12}; }"""

PAGE = """() => { const d = document.documentElement; return {sideways_px: Math.max(0, d.scrollWidth - innerWidth),
  page_scrolls: d.scrollHeight > innerHeight + 1, page_h: d.scrollHeight, window_h: innerHeight, dir: d.dir,
  cards_dir: getComputedStyle(document.querySelector('.cards-frame')).direction}; }"""


def walk(logs: Path) -> list[str]:
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    errors: list[str] = []
    failed: list[str] = []

    def say(text):
        print(text, flush=True)
        lines.append(text)

    def listen(pg):
        pg.on("console", lambda m: errors.append(f"{m.type}: {m.text} at {m.location.get('url', '').split(str(PORT))[-1]}") if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        pg.on("response", lambda r: failed.append(f"{r.status} {r.url.split(str(PORT))[-1]}") if r.status >= 400 else None)

    b36.PORT, b36.BASE = PORT, f"http://127.0.0.1:{PORT}"
    b36.serve(logs)
    base = b36.BASE
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        page = browser.new_context(viewport={"width": 1920, "height": 1080}).new_page()
        listen(page)

        page.goto(base + "/customer")
        page.wait_for_selector("#cards .card")
        fit = page.evaluate(FIT)
        say(f"1 / at 1920 x 1080, measured: {json.dumps(fit)}")
        assert fit["form_w"] == fit["main_content_w"] and fit["form_w"] - fit["grid_w"] <= 42, fit  # less the form's padding and border
        assert fit["columns"] == 3 and fit["rows"] == 2 and 0 <= fit["gap_px"] <= 24, fit
        assert not fit["page_scrolls"] and fit["sideways_px"] == 0, fit

        page.dblclick("#cards .card[data-id=S2]")
        page.wait_for_selector("#chat:not([hidden])")
        page.wait_for_function("() => document.querySelector('#whose').textContent.length > 0")
        got, place = page.evaluate(STATE), page.evaluate(PLACE)
        assert got["whose"] == WHOSE and got["whose_bold"] == "Maryam", got
        assert json.loads(got["kept"])["id"] and place["same_line"] and place["row_right"] - place["whose_right"] <= 2, place
        assert place["whose_left"] > place["change_right"], place
        first = json.loads(got["kept"])["id"]
        say(f"2 double click on Maryam: chat {first[:8]} opened; top right line '{got['whose']}' (bold '{got['whose_bold']}'); "
            f"placed {json.dumps(place)}")

        page.click("nav.tabs a:text-is('Staff')")
        page.wait_for_selector("#name option", state="attached")
        page.click("nav.tabs a:text-is('Customer')")
        page.wait_for_selector("#chat:not([hidden])")
        page.wait_for_function("() => document.querySelector('#whose').textContent.length > 0")
        got = page.evaluate(STATE)
        assert json.loads(got["kept"])["id"] == first and got["whose"] == WHOSE, got
        say(f"3 Staff and back: chat {first[:8]} is there; the line reads '{got['whose']}'")

        page.click("#change")
        page.wait_for_selector("#start-form:not([hidden])")
        got = page.evaluate(STATE)
        assert len(got["cards"]) == 6 and not got["chat_shown"] and got["kept"] is None and got["whose"] == "", got
        say(f"4 Change customer: {len(got['cards'])} cards {[c[0] for c in got['cards']]}; the line is empty")

        page.click("#cards .card[data-id=D1]")
        page.wait_for_timeout(1200)
        got = page.evaluate(STATE)
        assert got["picked"] == "D1" and got["form_shown"] and not got["chat_shown"] and got["kept"] is None, got
        assert dict(got["cards"])["D1"] == "true", got
        say("5 one click on Rashid: picked (D1 marked), no chat started")
        page.click("#start-form button[type=submit]")
        page.wait_for_selector("#chat:not([hidden])")
        page.wait_for_function("() => document.querySelector('#whose').textContent.length > 0")
        got = page.evaluate(STATE)
        second = json.loads(got["kept"])["id"]
        assert second != first and got["whose"] == "Rashid · Account D1 · made-up customer", got
        say(f"6 Start the chat: chat {second[:8]} opened on D1; the line reads '{got['whose']}'")

        page.click("#change")
        page.wait_for_selector("#start-form:not([hidden])")
        page.focus("#cards .card[data-id=S1]")
        page.keyboard.press("Enter")
        page.wait_for_selector("#chat:not([hidden])")
        page.wait_for_function("() => document.querySelector('#whose').textContent.length > 0")
        got = page.evaluate(STATE)
        assert got["whose"] == "Salem · Account S1 · made-up customer", got
        say(f"7 Change customer, Enter on Salem's card: chat {json.loads(got['kept'])['id'][:8]} opened; "
            f"the line reads '{got['whose']}'")
        page.context.close()

        for width, height in SIZES:
            size = f"{width}x{height}"
            ctx = browser.new_context(viewport={"width": width, "height": height})
            pg = ctx.new_page()
            listen(pg)

            def shot(name, full=False):
                pg.wait_for_timeout(500)
                path = SHOTS / f"{name}-{size}.png"
                pg.screenshot(path=str(path), full_page=full)
                measured = pg.evaluate(PAGE)
                if pg.is_visible("#start-form"):
                    measured["cards_scrolling_inside"] = pg.evaluate(FIT)["cards_scrolling_inside"]
                say(f"shot {path.relative_to(REPO).as_posix()}: {json.dumps(measured)}")
                return measured

            pg.goto(base + "/customer")
            pg.wait_for_selector("#cards .card")
            m = shot("customer-cards-en", full=width < 1024)
            if width >= 1024:
                assert not m["page_scrolls"] and m["sideways_px"] == 0, m
            assert m["sideways_px"] == 0, m
            pg.select_option("#lang", "ar")
            pg.wait_for_function("() => document.documentElement.dir === 'rtl'")
            m = shot("customer-cards-ar", full=width < 1024)
            assert m["sideways_px"] == 0 and m["cards_dir"] == "ltr" and (width < 1024 or not m["page_scrolls"]), m
            pg.select_option("#lang", "en")
            pg.wait_for_function("() => document.documentElement.dir === 'ltr'")
            pg.dblclick("#cards .card[data-id=S2]")
            pg.wait_for_selector("#chat:not([hidden])")
            pg.wait_for_function("() => document.querySelector('#whose').textContent.length > 0")
            m = shot("customer-chat")
            assert m["sideways_px"] == 0 and not m["page_scrolls"], m  # the chat keeps the window, as before the order
            ctx.close()
        browser.close()
    say(f"failed loads: {sorted(set(failed))} ({len(failed)} in all)")
    # Order 44 v2's stop 2 ruling excused two kinds: the browser's own ask for /favicon.ico (the site has no icon)
    # and the staff pages' "who is signed in" ask before a sign-in (GET /staff/api/me, 401).
    known = [e for e in errors if e.endswith(" at /favicon.ico") and "404" in e or e.endswith(" at /staff/api/me") and "401" in e]
    other = [e for e in errors if e not in known]
    say(f"console errors: {len(errors)}; excused by order 44 v2's stop 2 ruling {len(known)} "
        f"({sorted(set(e.split(' at ')[-1] for e in known))}); any other: {len(other)} {other}")
    assert not other, other
    return lines


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", required=True, help="a folder outside the repo")
    parser.add_argument("--shots", help="the shots' folder in the repo (order 60: docs/report-back/order60-shots)")
    args = parser.parse_args(argv)
    logs = Path(args.logs).resolve()
    if REPO in logs.parents or logs == REPO:
        print("--logs must be outside the repo; nothing run")
        return 2
    if args.shots:  # final order 60: same steps, its own shots folder
        global SHOTS
        SHOTS = (REPO / args.shots).resolve()
    walk(logs)
    print(f"done: order 56 walk passed; 9 shots in {SHOTS.relative_to(REPO).as_posix()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
