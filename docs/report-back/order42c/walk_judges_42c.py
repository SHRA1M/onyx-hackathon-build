"""Final order 42c, step 6 check 3: the judges' page opened from the file on disk, English, at 1920 x 1080.

Shots: the map (Agents and reuse), the foreign rules table with its fold open (gap-1, whose cell has more than six
lines, before and after "show all"), the top of Gaps in the law, the top of Knowledge base and search. Also at
1366 x 768: the map. Prints every console error or warning, every request that is not a file on disk, and that every
link in the foreign rules table opens in a new tab. No model call, no server.

    CHROMIUM=<chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 docs/report-back/order42c/walk_judges_42c.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
URL = (REPO / "docs" / "judges" / "index.html").as_uri()


def say(text: str) -> None:
    print(text, flush=True)


def go(page, sid: str) -> None:
    page.goto(URL + f"#{sid}")
    page.reload()
    page.wait_for_load_state("load")
    page.evaluate("document.fonts.ready")


def main() -> int:
    errors: list[str] = []
    requests: list[str] = []
    problems: list[str] = []
    with sync_playwright() as pw:
        exe = os.environ.get("CHROMIUM")
        browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.on("console", lambda m: errors.append(f"console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.on("request", lambda r: requests.append(r.url))

        go(page, "agents")
        page.locator(".map").scroll_into_view_if_needed()
        page.locator(".map").screenshot(path=str(HERE / "1920-agents-map.png"))
        say("[shot] 1920-agents-map.png")

        go(page, "gaps")
        page.screenshot(path=str(HERE / "1920-gaps-top.png"))
        tiles = page.evaluate("() => [...document.querySelectorAll('.tile')].map(t => t.innerText.replace(/\\n/g, ' | '))")
        say(f"[gaps] short line: {page.locator('.short').inner_text()}")
        say(f"[gaps] tiles: {tiles}")
        say("[shot] 1920-gaps-top.png")

        go(page, "kb")
        page.screenshot(path=str(HERE / "1920-kb-top.png"))
        say(f"[kb] short line: {page.locator('.short').inner_text()}")
        say("[shot] 1920-kb-top.png")

        go(page, "foreign")
        page.locator(".fold-btn").first.click()
        rules = page.locator("table.rules")
        first = rules.locator("tbody tr").first
        first.screenshot(path=str(HERE / "1920-foreign-gap-1.png"))
        info = page.evaluate("""() => {
          const t = document.querySelector('table.rules');
          const links = [...t.querySelectorAll('a')];
          const row = t.querySelector('tbody tr');
          const btns = [...t.querySelectorAll('button')].map(b => b.textContent);
          return {head: [...t.querySelectorAll('th')].map(h => h.textContent), rows: t.querySelectorAll('tbody tr').length,
                  links: links.length, blank: links.filter(a => a.target === '_blank').length,
                  buttons: btns, row1_hidden: [...row.querySelectorAll('li')].filter(l => l.hidden).length,
                  lead: t.previousElementSibling ? t.previousElementSibling.textContent : ''};
        }""")
        say(f"[foreign] {info}")
        if info["links"] != info["blank"]:
            problems.append("a link in the foreign rules table does not open in a new tab")
        more = first.locator("button")
        if more.count():
            say(f"[foreign] gap-1 buttons: {more.all_inner_texts()}")
            while first.locator("button").count():  # each long cell has its own button
                first.locator("button").first.click()
            first.screenshot(path=str(HERE / "1920-foreign-gap-1-all.png"))
            hidden = page.evaluate("() => [...document.querySelector('table.rules tbody tr').querySelectorAll('li')]"
                                   ".filter(l => l.hidden).length")
            say(f"[foreign] after 'show all': hidden lines in gap-1: {hidden}")
            if hidden:
                problems.append("'show all' left lines hidden")
        say("[shot] 1920-foreign-gap-1.png, 1920-foreign-gap-1-all.png")

        small = browser.new_page(viewport={"width": 1366, "height": 768})
        small.on("console", lambda m: errors.append(f"console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
        go(small, "agents")
        small.locator(".map").scroll_into_view_if_needed()
        small.screenshot(path=str(HERE / "1366-agents-map.png"))
        say("[shot] 1366-agents-map.png")
        browser.close()
    outside = [r for r in requests if not r.startswith("file://")]
    say(f"[network] requests {len(requests)}, not a file on disk: {len(outside)}")
    say(f"[console] errors and warnings: {len(errors)}")
    for e in errors:
        say(f"    {e}")
    problems += [f"network: {r}" for r in outside] + errors
    say(f"[walk] problems: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
