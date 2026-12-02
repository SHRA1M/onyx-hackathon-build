"""Final order 43b, step 5: a walk by script through docs/player/index.html opened from the disk (file://, no server
running). Both runs: each part button, Next to the end, "Show the full record" opened once per kind of step that has
it (gate, propose); the console must hold no error and no file may fail to load. At 1366 x 768 no step may scroll
sideways. Shots at 1920 x 1080 (and one at 1366 x 768) land beside this file.

    uv run --with playwright==1.57.0 python docs/report-back/order43b-shots/walk_player_43b.py
"""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PAGE = (REPO / "docs" / "player" / "index.html").as_uri()
SHOTS = [  # (file, run, log line, width, height, record open, scroll to the proof box)
    ("en-first-block-closed.png", "en", 6, 1920, 1080, False, False),
    ("en-first-block-open.png", "en", 6, 1920, 1080, True, False),
    ("en-adviser.png", "en", 16, 1920, 1080, False, False),
    ("en-held.png", "en", 19, 1920, 1080, False, False),
    ("en-proof-box.png", "en", 19, 1920, 1080, False, True),
    ("ar-first-block.png", "ar", 5, 1920, 1080, False, False),
    ("en-first-block-1366.png", "en", 6, 1366, 768, False, False),
]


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


def proof(page):
    return page.inner_text("#proof")


def wide(page):
    return page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")


def main() -> int:
    problems: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")  # the installed Chrome, its own temporary profile
        page = open_page(browser, 1920, 1080, problems)
        for lang in ("en", "ar"):
            page.click(f"#switch button[data-lang='{lang}']")
            # 1. each part button goes to its part's first step
            buttons = page.locator("#parts button")
            for k in range(buttons.count()):
                buttons.nth(k).click()
                cur = page.locator("#parts button[aria-current='step']").inner_text()
                say(f"{lang}: part button {k + 1} -> '{page.inner_text('#count')}', '{page.inner_text('#part-count')}', "
                    f"caption '{page.inner_text('#caption')}', marked '{cur}'")
                if cur != buttons.nth(k).inner_text():
                    problems.append(f"{lang}: part {k + 1} not marked")
            # 2. Next to the end, from the first step; open the full record once per kind
            page.locator("#parts button").first.click()
            opened: set[str] = set()
            seen = []
            while True:
                seen.append(proof(page))
                kind = page.evaluate("DATA.runs[state.lang].steps[state.i].right.type")
                if kind not in opened and page.locator("#record-toggle").count():
                    if not page.is_hidden("#record"):
                        problems.append(f"{lang} {proof(page)}: record open on arrival")
                    page.click("#record-toggle")
                    label = page.inner_text("#record-toggle")
                    shown = page.is_visible("#record")
                    say(f"{lang}: full record opened at {kind} step ({proof(page)}): visible {shown}, control '{label}'")
                    if not shown or label != "Hide the full record":
                        problems.append(f"{lang}: record did not open at {kind}")
                    opened.add(kind)
                if page.is_disabled("#next"):
                    break
                page.click("#next")
            say(f"{lang}: {len(seen)} steps walked to '{page.inner_text('#count')}', '{page.inner_text('#part-count')}'; "
                f"last '{seen[-1]}'")
            if len(set(seen)) != len(seen):
                problems.append(f"{lang}: a step repeated")
            if opened != {"gate", "proposal"}:
                problems.append(f"{lang}: full record opened at {sorted(opened)}")
        page.close()
        # 3. no sideways scroll at 1366 x 768, every step of both runs, record closed and open
        page = open_page(browser, 1366, 768, problems)
        n_wide = 0
        for lang in ("en", "ar"):
            page.click(f"#switch button[data-lang='{lang}']")
            while True:
                if wide(page):
                    n_wide += 1
                    problems.append(f"{lang} {proof(page)}: sideways scroll at 1366")
                if page.locator("#record-toggle").count():
                    page.click("#record-toggle")
                    if wide(page):
                        n_wide += 1
                        problems.append(f"{lang} {proof(page)}: sideways scroll at 1366, record open")
                if page.is_disabled("#next"):
                    break
                page.click("#next")
        say(f"1366 x 768: steps with sideways scroll (record closed or open): {n_wide}")
        page.close()
        # 4. the shots
        for name, lang, line, w, h, open_record, to_foot in SHOTS:
            page = open_page(browser, w, h, problems)
            page.click(f"#switch button[data-lang='{lang}']")
            while f"log line {line} of" not in proof(page):
                if page.is_disabled("#next"):
                    problems.append(f"{name}: line {line} not reached")
                    break
                page.click("#next")
            if open_record:
                page.click("#record-toggle")
            if to_foot:
                page.locator("#foot").scroll_into_view_if_needed()
            page.wait_for_timeout(200)
            fonts = page.evaluate("document.fonts.check('20px \"IBM Plex Sans\"')")
            page.screenshot(path=str(HERE / name))
            say(f"shot docs/report-back/order43b-shots/{name} ({w} x {h}, {proof(page)}; Plex loaded: {fonts})")
            page.close()
        browser.close()
    for pr in problems:
        say(pr)
    say(f"walk done: {len(problems)} problems (console errors, failed loads, sideways scroll, parts, full record)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
