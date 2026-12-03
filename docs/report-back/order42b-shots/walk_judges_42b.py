"""Final order 42b, step 5: the walk and the shots of docs/judges/index.html, opened from the file on disk.

Every section by click and by arrow key; in each, all folds closed when it opens, every fold opened and closed once
by click, one by Enter and one by Space, "Open all" and "Close all"; no console error; every request a file on disk;
a reload on #gaps stays. Shots: each section as it opens at 1920 x 1080; Agents and reuse and Standards at
1366 x 768 (and the map scrolled into view there); Figures with all folds open. No model call, no server.

    CHROMIUM=<chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 docs/report-back/order42b-shots/walk_judges_42b.py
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
      const btns = [...pane.querySelectorAll('.fold-btn')];
      return {hash: location.hash, h2: pane.querySelector('h2').textContent,
              current: cur.map(a => a.textContent), focus: document.activeElement.textContent,
              page_w: document.documentElement.scrollWidth, window_w: window.innerWidth,
              pane_sw: pane.scrollWidth, pane_cw: pane.clientWidth,
              folds: btns.length, open: btns.filter(b => b.getAttribute('aria-expanded') === 'true').length,
              shown: btns.filter(b => !document.getElementById(b.getAttribute('aria-controls')).hidden).length};
    }""")


def check(cond: bool, what: str, problems: list[str]) -> None:
    if not cond:
        problems.append(what)
        say(f"    PROBLEM: {what}")


def open_section(page, url: str, sid: str) -> dict:
    page.goto(url + f"#{sid}")
    page.reload()
    page.wait_for_load_state("load")
    page.evaluate("document.fonts.ready")
    return state(page)


def main() -> int:
    url = PAGE.as_uri()
    problems: list[str] = []
    errors: list[str] = []
    requests: list[str] = []
    with sync_playwright() as pw:
        exe = os.environ.get("CHROMIUM")
        browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.on("console", lambda m: errors.append(f"console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.on("requestfailed", lambda r: errors.append(f"requestfailed: {r.url}"))
        page.on("request", lambda r: requests.append(r.url))
        page.goto(url)
        page.wait_for_load_state("load")
        say(f"[open] {url}")

        say("[click] every section: folds closed on opening; each fold opened and closed; Open all; Close all")
        for i, (sid, name) in enumerate(zip(IDS, MENU)):
            page.click(f'nav a[data-id="{sid}"]')
            s = state(page)
            check(s["hash"] == f"#{sid}" and s["h2"] == name and s["current"] == [name], f"click {name}: {s}", problems)
            check(s["folds"] > 0 and s["open"] == 0 and s["shown"] == 0, f"folds not all closed on {name}: {s}", problems)
            n = s["folds"]
            for k in range(n):
                btn = page.locator("#pane .fold-btn").nth(k)
                btn.click()
                a = state(page)
                check(a["open"] == 1 and a["shown"] == 1, f"{name} fold {k + 1} did not open alone: {a}", problems)
                btn.click()
                b = state(page)
                check(b["open"] == 0 and b["shown"] == 0, f"{name} fold {k + 1} did not close: {b}", problems)
            page.click("#pane button.ctl >> nth=0")
            o = state(page)
            check(o["open"] == n and o["shown"] == n, f"Open all on {name}: {o}", problems)
            page.click("#pane button.ctl >> nth=1")
            c = state(page)
            check(c["open"] == 0 and c["shown"] == 0, f"Close all on {name}: {c}", problems)
            say(f"    {i + 1}. {name}: {n} folds closed on opening; each opened and closed once; Open all {o['open']}/"
                f"{n}; Close all {c['open']} open")

        say("[keys] Enter and Space on a fold")
        page.click('nav a[data-id="security"]')
        btn = page.locator("#pane .fold-btn").first
        btn.focus()
        page.keyboard.press("Enter")
        e1 = state(page)
        page.keyboard.press("Enter")
        e2 = state(page)
        page.keyboard.press("Space")
        e3 = state(page)
        page.keyboard.press("Space")
        e4 = state(page)
        check((e1["open"], e2["open"], e3["open"], e4["open"]) == (1, 0, 1, 0),
              f"Enter/Space: {[e1['open'], e2['open'], e3['open'], e4['open']]}", problems)
        say(f"    Enter opens ({e1['open']} open), Enter closes ({e2['open']}), Space opens ({e3['open']}), "
            f"Space closes ({e4['open']})")

        say("[keys] ArrowDown from the first section to the last, then ArrowUp back")
        page.click(f'nav a[data-id="{IDS[0]}"]')
        for i in range(1, len(IDS)):
            page.keyboard.press("ArrowDown")
            s = state(page)
            check(s["hash"] == f"#{IDS[i]}" and s["h2"] == MENU[i] and s["focus"] == MENU[i] and s["open"] == 0,
                  f"down to {MENU[i]}: {s}", problems)
            say(f"    down -> {s['h2']} (focus '{s['focus']}', folds open {s['open']})")
        for i in range(len(IDS) - 2, -1, -1):
            page.keyboard.press("ArrowUp")
            s = state(page)
            check(s["hash"] == f"#{IDS[i]}" and s["h2"] == MENU[i], f"up to {MENU[i]}: {s}", problems)
            say(f"    up -> {s['h2']}")

        say("[reload] on #gaps, with a fold open before it")
        page.goto(url + "#gaps")
        page.locator("#pane .fold-btn").first.click()
        page.reload()
        page.wait_for_load_state("load")
        s = state(page)
        check(s["hash"] == "#gaps" and s["h2"] == "Gaps in the law" and s["open"] == 0, f"reload on #gaps: {s}", problems)
        say(f"    after reload: hash {s['hash']}, heading '{s['h2']}', folds open {s['open']}")

        say("[shots] 1920 x 1080, each section as it opens")
        for n, (sid, name) in enumerate(zip(IDS, MENU)):
            s = open_section(page, url, sid)
            out = HERE / f"1920-{n + 1:02d}-{sid}.png"
            page.screenshot(path=str(out))
            check(s["page_w"] <= s["window_w"] and s["pane_sw"] <= s["pane_cw"], f"sideways at 1920 on {name}: {s}",
                  problems)
            say(f"    {out.relative_to(REPO).as_posix()}: page {s['page_w']} / window {s['window_w']}, pane "
                f"{s['pane_sw']} / {s['pane_cw']}, folds open {s['open']}")

        say("[shots] 1920 x 1080, Figures with all folds open")
        open_section(page, url, "figures")
        page.click("#pane button.ctl >> nth=0")
        s = state(page)
        out = HERE / "1920-figures-open.png"
        page.screenshot(path=str(out))
        say(f"    {out.relative_to(REPO).as_posix()}: folds open {s['open']} of {s['folds']}")

        say("[shots] 1366 x 768, Agents and reuse and Standards")
        page.set_viewport_size({"width": 1366, "height": 768})
        for sid in ["agents", "standards"]:
            s = open_section(page, url, sid)
            out = HERE / f"1366-{sid}.png"
            page.screenshot(path=str(out))
            check(s["page_w"] <= s["window_w"] and s["pane_sw"] <= s["pane_cw"], f"sideways at 1366 on {sid}: {s}",
                  problems)
            say(f"    {out.relative_to(REPO).as_posix()}: page {s['page_w']} / window {s['window_w']}, pane "
                f"{s['pane_sw']} / {s['pane_cw']}")
        open_section(page, url, "agents")
        page.evaluate("document.querySelector('.map').scrollIntoView({block: 'start'})")
        m = page.evaluate("""() => { const r = document.querySelector('.map svg').getBoundingClientRect();
          const p = document.getElementById('pane').getBoundingClientRect();
          return {left: r.left, right: r.right, top: r.top, bottom: r.bottom, pane_left: p.left, pane_right: p.right,
                  pane_bottom: p.bottom, window_h: window.innerHeight}; }""")
        whole = m["left"] >= m["pane_left"] and m["right"] <= m["pane_right"] and m["bottom"] <= m["pane_bottom"]
        check(whole, f"the map is not whole at 1366 x 768: {m}", problems)
        out = HERE / "1366-agents-map.png"
        page.screenshot(path=str(out))
        say(f"    {out.relative_to(REPO).as_posix()}: map {m['right'] - m['left']:.0f} x {m['bottom'] - m['top']:.0f}, "
            f"inside the pane: {whole}")
        browser.close()

    outside = [r for r in requests if not r.startswith("file://")]
    say(f"[network] requests {len(requests)}, not a file on disk: {len(outside)}")
    for r in outside:
        say(f"    {r}")
    say(f"[console] errors and warnings: {len(errors)}")
    for e in errors:
        say(f"    {e}")
    ok = not problems and not errors and not outside
    say(f"[walk] {'done' if ok else 'FAILED'}: {len(IDS)} sections by click and by arrow key, every fold opened and "
        f"closed, Open all and Close all, reload on #gaps kept, network requests outside disk {len(outside)}, console "
        f"errors {len(errors)}, problems {len(problems)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
