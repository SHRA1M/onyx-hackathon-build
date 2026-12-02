"""Final order 49, step 4: the judges' page in a browser, English, 1920 x 1080. One shot of the Standards table (its fold
opened), one of the map with "How to read the map" open. Prints the Documents cells as shown with each link's target,
the map's numbered lines, every console error or warning, and every request that is not a file on disk.

    CHROMIUM=<chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 docs/report-back/order49/walk_judges_49.py
"""
from __future__ import annotations

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
URL = (REPO / "docs" / "judges" / "index.html").as_uri()


def main() -> int:
    errors: list[str] = []
    requests: list[str] = []
    with sync_playwright() as pw:
        exe = os.environ.get("CHROMIUM")
        browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.on("console", lambda m: errors.append(f"console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.on("request", lambda r: requests.append(r.url))

        page.goto(URL + "#standards"); page.reload(); page.wait_for_load_state("load"); page.evaluate("document.fonts.ready")
        table = page.locator("table", has=page.locator("th", has_text="Documents")).first
        body = table.locator("xpath=ancestor::div[contains(@class,'fold-body')]")
        if body.count() and body.first.get_attribute("hidden") is not None:
            body.first.locator("xpath=..").locator("button.fold-btn").first.click()
        table.wait_for(state="visible")
        table.scroll_into_view_if_needed()
        table.screenshot(path=str(HERE / "1920-standards-table.png"))
        print("[shot] 1920-standards-table.png", flush=True)
        for r in table.locator("tbody tr").all():
            td = r.locator("td").nth(3)
            links = [f"{a.inner_text()} -> {a.get_attribute('href')} (target {a.get_attribute('target')}, rel {a.get_attribute('rel')})"
                     for a in td.locator("a").all()]
            print(f"[cell] {td.inner_text()}", flush=True)
            for x in links:
                print(f"    [a] {x}", flush=True)

        page.goto(URL + "#agents"); page.reload(); page.wait_for_load_state("load"); page.evaluate("document.fonts.ready")
        fold = page.locator("#fold-agents-map")
        fold.locator("xpath=..").locator("button.fold-btn").first.click()
        fold.wait_for(state="visible")
        fig = page.locator("figure.drawing.map").first
        fig.scroll_into_view_if_needed()
        fig.locator("xpath=..").screenshot(path=str(HERE / "1920-map.png"))
        print("[shot] 1920-map.png", flush=True)
        print(f"[map] dashed regulator box shown: {'Regulator agents' in fig.inner_html()}", flush=True)
        for i, li in enumerate(fold.locator("ol li").all(), 1):
            print(f"[map line {i}] {li.inner_text()}", flush=True)
        browser.close()
    off = [u for u in requests if not u.startswith("file:")]
    print(f"[console] errors or warnings: {len(errors)}", flush=True)
    for e in errors:
        print(f"  {e}", flush=True)
    print(f"[requests] not a file on disk: {len(off)}", flush=True)
    for u in off:
        print(f"  {u}", flush=True)
    return 1 if errors or off else 0


if __name__ == "__main__":
    raise SystemExit(main())
