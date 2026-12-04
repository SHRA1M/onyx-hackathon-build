"""Order 70, step 3 and done means 6: shots from the mock's /judges/#standards at 1920 x 1080 and 390 x 844, the
Standards section with each of its five folds open (one at a time). Prints the page's sideways overflow in pixels for
each, each open table's width against its frame, whether W54's "docs/gaps.md" is plain text, and console errors.

    python shots70.py http://127.0.0.1:8070/judges/ docs/report-back/order70-shots
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BROWSER = ("C:/Users/SUPER/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/"
           "chrome-headless-shell.exe")
BASE, OUT = sys.argv[1], Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
FOLDS = [("1-mapping", "Mapping Mizan to ITU-T Y.3172, to the AI Readiness 2.0 report (13 dimensions), and to the laws and rules"),
         ("2-dimensions", "All 13 Readiness 2.0 dimensions"),
         ("3-four-standards", "Four more ITU standards we read, and why"),
         ("4-reference-code", "Did we use ITU's reference code?"),
         ("5-ask-itu", "Two things we ask ITU to add")]

OVER = """() => { const d = document.documentElement, p = document.getElementById('pane');
  return [d.scrollWidth - d.clientWidth, document.body.scrollWidth - document.body.clientWidth,
          p ? p.scrollWidth - p.clientWidth : 0]; }"""
OPEN = """(name) => { const b = [...document.querySelectorAll('.fold-btn')].find(x => x.textContent === name);
  if (!b) return 'not found'; b.click(); b.scrollIntoView({block: 'start'}); return b.getAttribute('aria-expanded'); }"""
TABLES = """() => [...document.querySelectorAll('table')].filter(t => t.offsetParent)
  .map(t => [t.scrollWidth, t.parentElement.clientWidth])"""
W54 = """() => { const p = [...document.querySelectorAll('p')].find(x => x.textContent.includes('in our gaps file'));
  return p ? [p.offsetParent !== null, p.querySelectorAll('a,code').length, p.innerHTML.includes('docs/gaps.md')] : null; }"""

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=BROWSER)
    pg = br.new_page()
    errors = []
    pg.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") else None)
    worst = 0
    for w, h in [(1920, 1080), (390, 844)]:
        pg.set_viewport_size({"width": w, "height": h})
        for tag, name in FOLDS:
            pg.goto(BASE + "#standards")
            pg.reload()
            pg.wait_for_selector(".short")
            state = pg.evaluate(OPEN, name)
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(OUT / f"{tag}-{w}x{h}.png"))
            o = pg.evaluate(OVER)
            worst = max(worst, o[0], o[1], o[2])
            print(f"{w}x{h} {tag}: aria-expanded {state}; sideways overflow page {o[0]} px, body {o[1]} px, pane "
                  f"{o[2]} px; open tables (width, frame): {pg.evaluate(TABLES)}; shot {tag}-{w}x{h}.png", flush=True)
            if tag == "5-ask-itu":
                print(f"{w}x{h} W54 shown, links or code inside, plain 'docs/gaps.md': {pg.evaluate(W54)}", flush=True)
    print(f"largest overflow: {worst} px; console errors and warnings: {len(errors)}"
          + (f": {errors[:3]}" if errors else ""), flush=True)
    br.close()
