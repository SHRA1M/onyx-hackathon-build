"""Order 68, step 3 and done means 6: shots from the mock's /judges/#foreign at 1920 x 1080 and 390 x 844 with the
new fold open: the top and the bottom of its table, one close shot of a quote, the gap under it and its plain line,
and P0 above the first table. Prints the page's sideways overflow in pixels, the gap in pixels and the console errors.

    python shots68.py http://127.0.0.1:8058/judges/ docs/report-back/order68-shots
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BROWSER = ("C:/Users/SUPER/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/"
           "chrome-headless-shell.exe")
BASE, OUT = sys.argv[1], Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
H1 = "Three global AI frameworks: what each asks, and what Mizan does"

OVER = """() => { const d = document.documentElement, p = document.getElementById('pane');
  return [d.scrollWidth - d.clientWidth, document.body.scrollWidth - document.body.clientWidth,
          p ? p.scrollWidth - p.clientWidth : 0]; }"""
OPEN = """(name) => { const b = [...document.querySelectorAll('.fold-btn')].find(x => x.textContent === name);
  b.click(); return b.getAttribute('aria-expanded'); }"""
OPEN_FIRST = """() => { const b = document.querySelector('.fold-btn'); b.click(); return b.textContent; }"""
CELLS = """() => { const t = [...document.querySelectorAll('table')].filter(t => t.offsetParent).pop();
  return [...t.querySelectorAll('tbody tr')].map(tr => { const td = tr.children[1];
    const q = td.querySelector('.quote'), x = td.querySelector('.plain');
    return [tr.children.length, q.textContent.slice(0, 1), q.textContent.slice(-1),
            x.previousElementSibling === q, x.parentElement === td,
            Math.round(x.getBoundingClientRect().top - q.getBoundingClientRect().bottom),
            getComputedStyle(x).display, x.textContent.startsWith('In plain words:'), x.hasAttribute('style'),
            tr.children[0].querySelector('a') ? tr.children[0].querySelector('a').target : ''];
  }); }"""
TABLE = """() => { const t = [...document.querySelectorAll('table')].filter(t => t.offsetParent).pop();
  return [t.scrollWidth, t.parentElement.clientWidth]; }"""
ABOVE = """() => { const t = document.querySelector('table.rules'); const p = t.previousElementSibling;
  return [p.tagName, p.textContent.slice(0, 60)]; }"""

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=BROWSER)
    pg = br.new_page()
    errors = []
    pg.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") else None)
    worst = 0
    for w, h in [(1920, 1080), (390, 844)]:
        pg.set_viewport_size({"width": w, "height": h})
        pg.goto(BASE + "#foreign")
        pg.reload()
        pg.wait_for_selector(".short")
        print(f"{w}x{h} new fold opened: aria-expanded {pg.evaluate(OPEN, H1)}", flush=True)
        pg.wait_for_timeout(300)
        cells = pg.evaluate(CELLS)
        for n, c in enumerate(cells, 1):
            print(f"{w}x{h} row {n}: cells {c[0]}; quote marks {c[1]}...{c[2]}; plain line follows the quote "
                  f"{c[3]}, same cell {c[4]}; gap {c[5]} px; display {c[6]}; begins 'In plain words:' {c[7]}; "
                  f"style attribute {c[8]}; link target {c[9]!r}", flush=True)
        tw = pg.evaluate(TABLE)
        rows = pg.locator("table:not(.rules) tbody tr")
        rows.nth(0).scroll_into_view_if_needed()
        pg.locator(f".fold-btn:has-text('{H1[:30]}')").scroll_into_view_if_needed()
        pg.screenshot(path=str(OUT / f"table-top-{w}x{h}.png"))
        rows.nth(8).evaluate("e => e.scrollIntoView({block: 'end'})")
        pg.screenshot(path=str(OUT / f"table-bottom-{w}x{h}.png"))
        rows.nth(0).locator("td").nth(1).screenshot(path=str(OUT / f"quote-close-{w}x{h}.png"))
        o = pg.evaluate(OVER)
        worst = max(worst, o[0])
        print(f"{w}x{h}: sideways overflow page {o[0]} px, body {o[1]} px, pane {o[2]} px; table {tw[0]} px in a frame "
              f"of {tw[1]} px; shots table-top, table-bottom, quote-close", flush=True)
        pg.goto(BASE + "#foreign")
        pg.reload()
        pg.wait_for_selector(".short")
        pg.evaluate(OPEN_FIRST)
        pg.wait_for_timeout(300)
        print(f"{w}x{h}: right above the first table: {pg.evaluate(ABOVE)}", flush=True)
        pg.locator("table.rules").evaluate("e => e.previousElementSibling.scrollIntoView({block: 'start'})")
        pg.screenshot(path=str(OUT / f"p0-{w}x{h}.png"))
    print(f"largest page overflow: {worst} px; console errors and warnings: {len(errors)}"
          + (f": {errors[:3]}" if errors else ""), flush=True)
    br.close()
