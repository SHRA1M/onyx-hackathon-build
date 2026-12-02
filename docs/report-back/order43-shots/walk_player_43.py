"""Final order 43 v2, step 4: a walk by script through docs/player/index.html opened from the disk (file://, no server
running). Both runs: Next to the end, Back once; the console must hold no error and no file may fail to load. At
1366 x 768 no step may scroll sideways. Shots at 1920 x 1080 (and one at 1366 x 768) land beside this file.

    uv run --with playwright==1.57.0 python docs/report-back/order43-shots/walk_player_43.py
"""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PAGE = (REPO / "docs" / "player" / "index.html").as_uri()
SHOTS = [  # (file, run, log line, width, height)
    ("en-complaint-block.png", "en", 6, 1920, 1080),
    ("en-broken-reply.png", "en", 9, 1920, 1080),
    ("en-adviser.png", "en", 16, 1920, 1080),
    ("en-regulator-notice-held.png", "en", 19, 1920, 1080),
    ("ar-complaint-block.png", "ar", 5, 1920, 1080),
    ("en-complaint-block-1366.png", "en", 6, 1366, 768),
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


def run_button(page, lang):
    page.click(f"#switch button[data-lang='{lang}']")


def proof(page):
    return page.inner_text("#proof")


def main() -> int:
    problems: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")  # the installed Chrome, its own temporary profile
        # 1. the walk: both runs, Next to the end, Back once, at 1920 x 1080
        page = open_page(browser, 1920, 1080, problems)
        for lang in ("en", "ar"):
            run_button(page, lang)
            seen = [proof(page)]
            while not page.is_disabled("#next"):
                page.click("#next")
                seen.append(proof(page))
            last = page.inner_text("#count")
            page.click("#back")
            after_back = page.inner_text("#count")
            page.keyboard.press("ArrowRight")
            after_key = page.inner_text("#count")
            say(f"{lang}: {len(seen)} steps walked; last '{last}'; Back -> '{after_back}'; right arrow -> '{after_key}'; "
                f"first '{seen[0]}', last '{seen[-1]}'")
            if len(set(seen)) != len(seen):
                problems.append(f"{lang}: a step repeated")
        page.close()
        # 2. no sideways scroll at 1366 x 768, every step of both runs
        page = open_page(browser, 1366, 768, problems)
        wide = 0
        for lang in ("en", "ar"):
            run_button(page, lang)
            while True:
                if page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"):
                    wide += 1
                    problems.append(f"{lang} {proof(page)}: sideways scroll at 1366")
                if page.is_disabled("#next"):
                    break
                page.click("#next")
        say(f"1366 x 768: steps with sideways scroll: {wide}")
        page.close()
        # 3. the shots
        for name, lang, line, w, h in SHOTS:
            page = open_page(browser, w, h, problems)
            run_button(page, lang)
            while f"Log line {line} of" not in proof(page):
                if page.is_disabled("#next"):
                    problems.append(f"{name}: line {line} not reached")
                    break
                page.click("#next")
            page.wait_for_timeout(200)
            fonts = page.evaluate("document.fonts.check('20px \"IBM Plex Sans\"')")
            page.screenshot(path=str(HERE / name))
            say(f"shot docs/report-back/order43-shots/{name} ({w} x {h}, {proof(page)}; Plex loaded: {fonts})")
            page.close()
        browser.close()
    for pr in problems:
        say(pr)
    say(f"walk done: {len(problems)} problems (console errors, failed loads, sideways scroll)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
