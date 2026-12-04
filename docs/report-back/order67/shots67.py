"""Order 67, step 11 and done means 6: shots from the mock's /judges/ at 1920 x 1080 and 390 x 844, each of the ten
sections with all its folds open (full page), and the page's sideways overflow in pixels for each. A table may scroll
inside its own frame; its widest table and frame are printed beside.

    python shots67.py http://127.0.0.1:8058/judges/ docs/report-back/order67-shots
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BROWSER = ("C:/Users/SUPER/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/"
           "chrome-headless-shell.exe")
BASE, OUT = sys.argv[1], Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
IDS = ["standards", "errors", "law", "foreign", "gaps", "limits", "figures", "security", "kb", "agents"]

OVER = """() => { const d = document.documentElement, p = document.getElementById('pane');
  return [d.scrollWidth - d.clientWidth, document.body.scrollWidth - document.body.clientWidth,
          p ? p.scrollWidth - p.clientWidth : 0]; }"""

OPEN_ALL = """() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent === 'Open all');
  if (b) b.click(); const f = [...document.querySelectorAll('.fold-btn')];
  return [f.length, f.filter(x => x.getAttribute('aria-expanded') === 'true').length]; }"""

TABLES = """() => [...document.querySelectorAll('table')].filter(t => t.offsetParent).map(t =>
  [t.scrollWidth, t.parentElement.clientWidth, getComputedStyle(t.parentElement).overflowX])"""

with sync_playwright() as p:
    br = p.chromium.launch(executable_path=BROWSER)
    pg = br.new_page()
    errors = []
    pg.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") else None)
    worst = 0
    for w, h in [(1920, 1080), (390, 844)]:
        pg.set_viewport_size({"width": w, "height": h})
        for sid in IDS:
            pg.goto(BASE + "#" + sid)
            pg.reload()
            pg.wait_for_selector(".short")
            folds, opened = pg.evaluate(OPEN_ALL)
            pg.wait_for_timeout(300)
            o = pg.evaluate(OVER)
            worst = max(worst, o[0])
            tabs = pg.evaluate(TABLES)
            wide = max(tabs, key=lambda t: t[0] - t[1]) if tabs else None
            f = OUT / f"{sid}-{w}x{h}.png"
            pg.screenshot(path=str(f), full_page=True)
            print(f"{w}x{h} {sid}: folds {folds}, open {opened}; sideways overflow page {o[0]} px, body {o[1]} px, "
                  f"pane {o[2]} px; tables shown {len(tabs)}"
                  + (f", widest {wide[0]} px in a frame of {wide[1]} px (overflow-x {wide[2]})" if wide else "")
                  + f"; shot {f.name}", flush=True)
    print(f"largest page overflow: {worst} px; console errors and warnings: {len(errors)}"
          + (f": {errors[:3]}" if errors else ""), flush=True)
    br.close()
