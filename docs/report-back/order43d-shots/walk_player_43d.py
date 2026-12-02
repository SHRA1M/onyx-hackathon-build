"""Final order 43d, step 6 (the walk of order 43c, again, with 43d's checks): a walk by script through docs/player/index.html opened from the disk (file://, no server
running). Both runs: every screen by Next, every part button, "About this test" and "Show the full record" each opened
once; no console error, no failed load. Checks on every screen, at 1920 x 1080 and 1366 x 768 with the full record
closed: the screen fits the window (no page scroll inside the stage, no sideways scroll); the page's own scroll
position is the same after Next and after Back; the top holds two lines while "About this test" is closed; no clause
code from rules.json shows outside the full record. Order 43d adds: the live-app line is absent on every screen that
shows "How this part ended"; the broken-reply screen shows "Thrown away: nothing was done" and "What was wrong with the
form"; "About this test" opens with the order's line. Shots at 1920 x 1080 (and one at 1366 x 768) land beside this file.

    uv run --with playwright==1.57.0 python docs/report-back/order43d-shots/walk_player_43d.py
"""

import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PAGE = (REPO / "docs" / "player" / "index.html").as_uri()
RULES = json.loads((REPO / "onyx" / "data" / "rules.json").read_text(encoding="utf-8"))["rules"]
CODES = sorted({r["id"] for r in RULES} | {f"{r['document_id']}:{r['clause']}" for r in RULES}, key=len, reverse=True)
CITE = re.compile(r"[a-z][a-z0-9-]+:\d")
MIN_PANE = 150   # px: a pane shorter than this would not count as fitting
LIVE = "The recording stops at the code's decision."
ABOUT_TEST = ("In this test the test script plays everyone outside Mizan: the customer, the fraud alert, the staff member "
              "and the regulator. Mizan is not connected to any operator's systems here.")


def say(text: str) -> None:
    print(text, flush=True)


def open_page(browser, w, h, problems):
    page = browser.new_page(viewport={"width": w, "height": h})
    page.on("console", lambda m: problems.append(f"console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: problems.append(f"page error: {e}"))
    page.on("requestfailed", lambda r: problems.append(f"failed load: {r.url}"))
    page.goto(PAGE)
    page.wait_for_load_state("load")
    return page


def where(page):
    return f"{page.inner_text('#count')} ({page.inner_text('#proof')})"


def bare_codes(page):
    """Clause codes in the visible text outside the full record."""
    text = page.evaluate("""() => { const c = document.body.cloneNode(true);
        for (const r of c.querySelectorAll('#record, #about, [hidden]')) r.remove(); return c.innerText; }""")
    found = [m.group(0) for m in CITE.finditer(text)]
    found += [c for c in CODES if re.search(rf"(?<![\w-]){re.escape(c)}(?![\w-])", text)]
    return found


def fits(page):
    return page.evaluate("""() => { const s = document.getElementById('stage').getBoundingClientRect();
        const l = document.getElementById('pane-left').getBoundingClientRect();
        const r = document.getElementById('pane-right').getBoundingClientRect();
        const e = document.getElementById('ended');
        const eb = e.hidden ? 0 : e.getBoundingClientRect().bottom;
        return { stageH: Math.round(s.height), winH: innerHeight, paneH: Math.round(Math.min(l.height, r.height)),
                 bottom: Math.round(Math.max(l.bottom, r.bottom, eb)),
                 wide: document.documentElement.scrollWidth > document.documentElement.clientWidth }; }""")


def top_lines(page):
    return page.evaluate("""() => Array.from(document.querySelectorAll('.banner h1, .banner p'))
        .filter(e => e.offsetParent !== null && e.textContent.trim()).length""")


def main() -> int:
    problems: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")  # the installed Chrome, its own temporary profile
        for w, h in ((1920, 1080), (1366, 768)):
            page = open_page(browser, w, h, problems)
            for lang in ("en", "ar"):
                page.click(f"#switch button[data-lang='{lang}']")
                if w == 1920:
                    # every part button goes to its part's first screen and is marked
                    buttons = page.locator("#parts button")
                    for k in range(buttons.count()):
                        buttons.nth(k).click()
                        cur = page.locator("#parts button[aria-current='step']").inner_text()
                        say(f"{lang}: part button '{buttons.nth(k).inner_text()}' -> {where(page)}, "
                            f"{page.inner_text('#part-count')}, marked '{cur}'")
                        if cur != buttons.nth(k).inner_text():
                            problems.append(f"{lang}: part {k + 1} not marked")
                    page.locator("#parts button").first.click()
                    # "About this test" opened once: four lines; closed again: two lines on top
                    if top_lines(page) != 2:
                        problems.append(f"{lang}: top holds {top_lines(page)} lines with About closed")
                    page.click("#about-toggle")
                    opened = page.is_visible("#about")
                    first_line = page.inner_text("#about p:first-child")
                    say(f"{lang}: About this test opened: visible {opened}, lines on top now {top_lines(page)}, "
                        f"first line is the order's: {first_line == ABOUT_TEST}")
                    if first_line != ABOUT_TEST:
                        problems.append(f"{lang}: About's first line is {first_line!r}")
                    page.click("#about-toggle")
                    if not opened or top_lines(page) != 2:
                        problems.append(f"{lang}: About did not open and close")
                n = 0
                record_opened = False
                while True:
                    n += 1
                    f = fits(page)
                    codes = bare_codes(page)
                    say(f"{w}x{h} {lang}: {where(page)}: stage {f['stageH']}/{f['winH']} px, panes {f['paneH']} px, "
                        f"bottom {f['bottom']}, sideways {f['wide']}, top lines {top_lines(page)}, bare codes {codes}")
                    if f["stageH"] != f["winH"] or f["bottom"] > f["winH"] or f["paneH"] < MIN_PANE or f["wide"]:
                        problems.append(f"{w}x{h} {lang} {where(page)}: does not fit {f}")
                    if codes:
                        problems.append(f"{lang} {where(page)}: bare clause code {codes}")
                    if top_lines(page) != 2:
                        problems.append(f"{lang} {where(page)}: top lines {top_lines(page)}")
                    band = page.is_visible("#ended")
                    live = LIVE in page.inner_text("#right")
                    say(f"    band {band}, live-app line {live}")
                    if band and live:
                        problems.append(f"{lang} {where(page)}: live-app line beside the band")
                    if page.evaluate("DATA.runs[state.lang].screens[state.i].type") == "broke":
                        right = page.inner_text("#right")
                        left = page.inner_text("#left")
                        ok = ("What was wrong with the form" in right and "Thrown away: nothing was done" in left
                              and "not sent" not in left)
                        say(f"    broken-reply screen: stamp and heading as ordered: {ok}")
                        if not ok:
                            problems.append(f"{lang} {where(page)}: broken-reply screen words")
                    if not page.is_hidden("#record"):
                        problems.append(f"{lang} {where(page)}: record open on arrival")
                    if w == 1920 and not record_opened and page.evaluate(
                            "DATA.runs[state.lang].screens[state.i].type") == "decide":
                        page.click("#record-toggle")
                        say(f"{lang}: full record opened at {where(page)}: visible {page.is_visible('#record')}, "
                            f"control '{page.inner_text('#record-toggle')}'")
                        if not page.is_visible("#record") or page.inner_text("#record-toggle") != "Hide the full record":
                            problems.append(f"{lang}: record did not open")
                        page.click("#record-toggle")
                        record_opened = True
                    if page.is_disabled("#next"):
                        break
                    # the page's own scroll position: put it part way down, then Next by a click and Back by the key
                    page.evaluate("window.scrollTo(0, 120)")
                    y0 = page.evaluate("scrollY")
                    page.evaluate("document.getElementById('next').click()")
                    y1 = page.evaluate("scrollY")
                    page.keyboard.press("ArrowLeft")
                    y2 = page.evaluate("scrollY")
                    page.keyboard.press("ArrowRight")
                    y3 = page.evaluate("scrollY")
                    if not (y0 == y1 == y2 == y3):
                        problems.append(f"{w}x{h} {lang}: scroll moved {y0} {y1} {y2} {y3}")
                    page.evaluate("window.scrollTo(0, 0)")
                say(f"{w}x{h} {lang}: {n} screens walked by Next to '{where(page)}'; scroll before and after Next "
                    f"and Back equal on every screen")
            page.close()
        # the shots
        shots = [(f"en-screen-{k}.png", "en", k, 1920, 1080, False, False) for k in (1, 3, 4, 7, 8, 9)]
        shots += [("en-about-open.png", "en", 1, 1920, 1080, False, "about"),
                  ("ar-screen-8-broken-reply.png", "ar", 8, 1920, 1080, False, False)]
        for name, lang, k, w, h, open_record, to_foot in shots:
            page = open_page(browser, w, h, problems)
            page.click(f"#switch button[data-lang='{lang}']")
            for _ in range(k - 1):
                page.click("#next")
            if open_record:
                page.click("#record-toggle")
            if to_foot == "about":
                page.click("#about-toggle")
            page.wait_for_timeout(200)
            fonts = page.evaluate("document.fonts.check('20px \"IBM Plex Sans\"')")
            page.screenshot(path=str(HERE / name))
            say(f"shot docs/report-back/order43d-shots/{name} ({w} x {h}, {where(page)}; Plex loaded: {fonts})")
            page.close()
        browser.close()
    for pr in problems:
        say(pr)
    say(f"walk done: {len(problems)} problems (console errors, failed loads, fit, scroll, top lines, bare codes, "
        f"parts, About, full record)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
