"""Order 64, step 4 and done means 3 and 6: shots from the mock's /judges/ at three sizes, sideways overflow for each,
and the quote check of fit check 4 run again on the built page (the seven "Who ITU's report names:" lines as drawn).

    python shots64.py http://127.0.0.1:8058/judges/ docs/report-back/order64-shots
"""
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BROWSER = ("C:/Users/SUPER/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/"
           "chrome-headless-shell.exe")
ITU = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\standards-text\itu-ai-readiness-report-2-0-2026-01.txt")
BASE, OUT = sys.argv[1], Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

OVER = """() => { const d = document.documentElement, p = document.getElementById('pane');
  return [d.scrollWidth - d.clientWidth, document.body.scrollWidth - document.body.clientWidth,
          p.scrollWidth - p.clientWidth]; }"""

OPEN = """name => { const b = [...document.querySelectorAll('.fold-btn')].find(x => x.textContent === name);
  if (!b) return false; if (b.getAttribute('aria-expanded') !== 'true') b.click();
  b.scrollIntoView({block: 'start'}); return true; }"""

# the table holding a header cell, scrolled so its top or its bottom is in view; its own frame's sideways scroll
TABLE = """([head, where]) => { const th = [...document.querySelectorAll('th')].find(x => x.textContent === head);
  const t = th.closest('table'); t.scrollIntoView({block: where});
  const f = t.parentElement; return [t.scrollWidth, f.clientWidth, getComputedStyle(f).overflowX]; }"""

WHO = """() => [...document.querySelectorAll('td .who')].map(w => ({text: w.textContent,
  row: w.closest('tr').firstChild.textContent, display: getComputedStyle(w).display,
  size: getComputedStyle(w).fontSize, style_attr: w.hasAttribute('style')}))"""

norm = lambda s: re.sub(r"\s+", " ", s).strip()  # noqa: E731
itu = norm(ITU.read_text(encoding="utf-8"))

with sync_playwright() as p:
    br = p.chromium.launch(executable_path=BROWSER)
    pg = br.new_page()
    errors = []
    pg.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") else None)
    for w, h in [(1920, 1080), (1366, 768), (390, 844)]:
        pg.set_viewport_size({"width": w, "height": h})
        shots = [("Mapping with ITU-T Y.3172, Readiness 2.0 Report, and domain-specific policies", None, "standards-mapping"),
                 ("Mapping with ITU-T Y.3172, Readiness 2.0 Report, and domain-specific policies",
                  ("Step (ITU Y.3172)", "start"), "standards-mapping-table"),
                 ("All 13 Readiness 2.0 dimensions", ("where Mizan stands today", "start"), "standards-13-rows-top"),
                 ("All 13 Readiness 2.0 dimensions", ("where Mizan stands today", "end"), "standards-13-rows-bottom")]
        for fold, table, name in shots:
            pg.goto(BASE + "#standards")
            pg.reload()
            pg.wait_for_selector(".short")
            assert pg.evaluate(OPEN, fold), fold
            frame = ""
            if table:
                tw, fw, ox = pg.evaluate(TABLE, list(table))
                frame = f", table {tw} px in a frame of {fw} px (overflow-x {ox})"
            pg.wait_for_timeout(250)
            o = pg.evaluate(OVER)
            f = OUT / f"{name}-{w}x{h}.png"
            pg.screenshot(path=str(f))
            print(f"{w}x{h} {name}: sideways overflow page {o[0]} px, body {o[1]} px, pane {o[2]} px{frame}, shot {f.name}",
                  flush=True)
            if name == "standards-13-rows-top" and w == 1920:
                who = pg.evaluate(WHO)
                print(f"  'Who ITU's report names:' lines drawn: {len(who)}, rows {[x['row'] for x in who]}, "
                      f"display {sorted({x['display'] for x in who})}, size {sorted({x['size'] for x in who})}, "
                      f"style attribute on any: {any(x['style_attr'] for x in who)}", flush=True)
                found = missed = 0
                for x in who:
                    parts = x["text"].split('"')  # the odd parts are the quoted fragments; the page is the next one
                    for i in range(1, len(parts), 2):
                        frag, page = parts[i], re.search(r"\(page (\d+)\)", '"'.join(parts[i + 1:])).group(1)
                        ok = norm(frag) in itu
                        found += ok
                        missed += not ok
                        print(f"  row {x['row']}: \"{frag}\" (page {page}) in ITU's text: {ok}", flush=True)
                print(f"  quote check on the built page: {found} found, {missed} missed", flush=True)
    print(f"console errors and warnings: {len(errors)}" + (f": {errors[:3]}" if errors else ""), flush=True)
    br.close()
