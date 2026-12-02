"""Final order 42 v2, step 5: the walk and the shots of docs/judges/index.html, opened from the file on disk.

Every menu item opened in turn, by click and by arrow key; no error in the console; a reload on #gaps stays on it.
Shots: each of the ten sections at 1920 x 1080; Standards and Figures at 1366 x 768, with the measured page width and
window width printed for each. Chromium through Playwright. No model call, no server.

    uv run --with playwright==1.57.0 python -X utf8 docs/report-back/order42-shots/walk_judges_42.py
    (CHROMIUM=<path to chrome.exe> picks an installed Chromium when the pinned build is not downloaded)
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PAGE = REPO / "docs" / "judges" / "index.html"
DATA = json.loads((REPO / "docs" / "judges" / "data.js").read_text(encoding="utf-8")[len("window.JUDGES = "):-2])
IDS = [s["id"] for s in DATA["sections"]]
MENU = [s["menu"] for s in DATA["sections"]]


def say(text: str) -> None:
    print(text, flush=True)


def state(page) -> dict:
    return page.evaluate("""() => {
      const pane = document.getElementById('pane');
      const cur = [...document.querySelectorAll('nav a')].filter(a => a.getAttribute('aria-current') === 'true');
      return {hash: location.hash, h2: pane.querySelector('h2').textContent,
              current: cur.map(a => a.textContent), focus: document.activeElement.textContent,
              page_w: document.documentElement.scrollWidth, window_w: window.innerWidth,
              page_h: document.documentElement.scrollHeight, window_h: window.innerHeight,
              pane_sw: pane.scrollWidth, pane_cw: pane.clientWidth,
              nav_top: document.querySelector('nav').getBoundingClientRect().top};
    }""")


def check(cond: bool, what: str, problems: list[str]) -> None:
    if not cond:
        problems.append(what)
        say(f"    PROBLEM: {what}")


def main() -> int:
    url = PAGE.as_uri()
    problems: list[str] = []
    errors: list[str] = []
    with sync_playwright() as pw:
        exe = os.environ.get("CHROMIUM")  # an installed Chromium, when the pinned one is not downloaded
        browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.on("console", lambda m: errors.append(f"console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.on("requestfailed", lambda r: errors.append(f"requestfailed: {r.url}"))
        page.goto(url)
        page.wait_for_load_state("load")
        say(f"[open] {url}")

        say("[click] every menu item in turn")
        for i, (sid, name) in enumerate(zip(IDS, MENU)):
            page.click(f'nav a[data-id="{sid}"]')
            s = state(page)
            check(s["hash"] == f"#{sid}" and s["h2"] == name and s["current"] == [name], f"click {name}: {s}", problems)
            say(f"    {i + 1}. {name}: hash {s['hash']}, heading '{s['h2']}', page {s['page_w']} / window {s['window_w']}")

        say("[keys] ArrowDown from the first item to the last, then ArrowUp back")
        page.click(f'nav a[data-id="{IDS[0]}"]')
        for i in range(1, len(IDS)):
            page.keyboard.press("ArrowDown")
            s = state(page)
            check(s["hash"] == f"#{IDS[i]}" and s["h2"] == MENU[i] and s["focus"] == MENU[i], f"down to {MENU[i]}: {s}",
                  problems)
            say(f"    down -> {s['h2']} (focus '{s['focus']}')")
        page.keyboard.press("ArrowDown")
        check(state(page)["hash"] == f"#{IDS[-1]}", "ArrowDown past the last item moved", problems)
        for i in range(len(IDS) - 2, -1, -1):
            page.keyboard.press("ArrowUp")
            s = state(page)
            check(s["hash"] == f"#{IDS[i]}" and s["h2"] == MENU[i], f"up to {MENU[i]}: {s}", problems)
            say(f"    up -> {s['h2']}")

        say("[reload] on #gaps")
        page.goto(url + "#gaps")
        page.reload()
        page.wait_for_load_state("load")
        s = state(page)
        check(s["hash"] == "#gaps" and s["h2"] == "Gaps in the law", f"reload on #gaps: {s}", problems)
        say(f"    after reload: hash {s['hash']}, heading '{s['h2']}'")

        say("[scroll] the right pane scrolls, the menu stays")
        page.goto(url + "#standards")
        page.reload()
        page.evaluate("document.getElementById('pane').scrollTop = 99999")
        s = state(page)
        check(s["page_h"] <= s["window_h"] and s["nav_top"] == page.evaluate(
            "document.querySelector('.banner').getBoundingClientRect().bottom"), f"page scrolled: {s}", problems)
        say(f"    page height {s['page_h']} / window {s['window_h']}; menu top {s['nav_top']}")

        shots = HERE
        say("[shots] 1920 x 1080, each section")
        for sid, name in zip(IDS, MENU):
            page.goto(url + f"#{sid}")
            page.reload()
            page.wait_for_load_state("load")
            page.evaluate("document.fonts.ready")
            s = state(page)
            out = shots / f"1920-{IDS.index(sid) + 1:02d}-{sid}.png"
            page.screenshot(path=str(out))
            check(s["page_w"] <= s["window_w"] and s["pane_sw"] <= s["pane_cw"], f"sideways at 1920 on {name}: {s}",
                  problems)
            say(f"    {out.relative_to(REPO).as_posix()}: page width {s['page_w']}, window width {s['window_w']}, "
                f"pane {s['pane_sw']} / {s['pane_cw']}")

        say("[shots] 1366 x 768, Standards and Figures")
        page.set_viewport_size({"width": 1366, "height": 768})
        for sid in ["standards", "figures"]:
            page.goto(url + f"#{sid}")
            page.reload()
            page.wait_for_load_state("load")
            page.evaluate("document.fonts.ready")
            s = state(page)
            out = shots / f"1366-{sid}.png"
            page.screenshot(path=str(out))
            check(s["page_w"] <= s["window_w"] and s["pane_sw"] <= s["pane_cw"], f"sideways at 1366 on {sid}: {s}",
                  problems)
            say(f"    {out.relative_to(REPO).as_posix()}: page width {s['page_w']}, window width {s['window_w']}, "
                f"pane {s['pane_sw']} / {s['pane_cw']}")
        browser.close()

    say(f"[console] errors and warnings: {len(errors)}")
    for e in errors:
        say(f"    {e}")
    ok = not problems and not errors
    say(f"[walk] {'done' if ok else 'FAILED'}: {len(IDS)} sections by click, {2 * (len(IDS) - 1)} arrow moves, reload on "
        f"#gaps kept, console errors {len(errors)}, problems {len(problems)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
