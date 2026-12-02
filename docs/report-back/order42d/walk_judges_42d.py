"""Final order 42d, check 5: the part "ITU's reference code" on the judges' page, English, 1920 x 1080.

Opens the page from the file on disk, opens the Standards fold that holds the part, shoots the whole open fold, heading
to full source line, prints the table and the source line as shown, every console error or warning, and every
request that is not a file on disk. No model call, no server.

    CHROMIUM=<chrome.exe> uv run --no-project --with playwright==1.57.0 python -X utf8 docs/report-back/order42d/walk_judges_42d.py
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
        page.goto(URL + "#standards")
        page.reload()
        page.wait_for_load_state("load")
        page.evaluate("document.fonts.ready")
        print(f"[lang] {page.evaluate('document.documentElement.lang')}", flush=True)
        body = page.locator("#fold-standards-3")
        btn = body.locator("xpath=..").locator("button.fold-btn")  # the fold's own heading button
        btn.click()
        body.wait_for(state="visible")
        h = body.locator("xpath=..").locator("h3").first  # the fold's heading, "ITU's reference code"
        print(f"[heading] {h.inner_text()}", flush=True)
        src = body.locator("p.src").last
        h.scroll_into_view_if_needed()
        body.locator("xpath=..").screenshot(path=str(HERE / "1920-itu-part.png"))  # the whole fold, open
        print("[shot] 1920-itu-part.png", flush=True)
        for r in body.locator("table").last.locator("tr").all():
            print(f"[row] {' | '.join(c.inner_text() for c in r.locator('td, th').all())}", flush=True)
        print(f"[source] {src.inner_text()}", flush=True)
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
