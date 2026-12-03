"""Order 59, step 7: shots from the mock's /judges/ at three sizes, sideways overflow for each, and the map's fit checks.

    python shots59.py http://127.0.0.1:8000/judges/ docs/report-back/order59-shots
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BROWSER = ("C:/Users/SUPER/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/"
           "chrome-headless-shell.exe")
BASE, OUT = sys.argv[1], Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

OVER = """() => { const d = document.documentElement, p = document.getElementById('pane');
  return [d.scrollWidth - d.clientWidth, document.body.scrollWidth - document.body.clientWidth,
          p.scrollWidth - p.clientWidth]; }"""

OPEN = """name => { const b = [...document.querySelectorAll('.fold-btn')].find(x => x.textContent === name);
  if (!b) return false; if (b.getAttribute('aria-expanded') !== 'true') b.click();
  b.scrollIntoView({block: 'start'}); return true; }"""

# every text of the map inside its own box; no arrow segment passes through a box it does not start or end on
MAP = """() => {
  const svg = document.querySelector('.map svg'), rects = [...svg.querySelectorAll('rect')];
  const box = r => ({x: +r.getAttribute('x'), y: +r.getAttribute('y'), w: +r.getAttribute('width'), h: +r.getAttribute('height')});
  const out = {texts_outside: [], crossings: [], reg: null, row: []};
  for (const t of svg.querySelectorAll('text.t, text.s')) {
    const b = t.getBBox();
    const home = rects.map(box).find(r => b.x + b.width / 2 >= r.x && b.x + b.width / 2 <= r.x + r.w && b.y + b.height / 2 >= r.y && b.y + b.height / 2 <= r.y + r.h);
    if (!home || b.x < home.x + 2 || b.x + b.width > home.x + home.w - 2 || b.y < home.y || b.y + b.height > home.y + home.h)
      out.texts_outside.push(t.textContent + ' ' + JSON.stringify([Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height)]));
  }
  const segs = [];
  for (const l of svg.querySelectorAll('line.ln')) segs.push([[+l.getAttribute('x1'), +l.getAttribute('y1')], [+l.getAttribute('x2'), +l.getAttribute('y2')]]);
  for (const p of svg.querySelectorAll('path.ln')) {
    const pts = []; let x = 0, y = 0;
    for (const m of p.getAttribute('d').matchAll(/([MLHV])([\\d.]+)(?:,([\\d.]+))?/g)) {
      if (m[1] === 'M' || m[1] === 'L') { x = +m[2]; y = +m[3]; } else if (m[1] === 'H') x = +m[2]; else y = +m[2];
      pts.push([x, y]);
    }
    for (let i = 1; i < pts.length; i++) segs.push([pts[i - 1], pts[i]]);
  }
  for (const [a, b] of segs) for (const r of rects.map(box)) {
    // sample the segment's inner points (not its two ends, which sit on a box's edge by design)
    for (let k = 1; k < 20; k++) {
      const px = a[0] + (b[0] - a[0]) * k / 20, py = a[1] + (b[1] - a[1]) * k / 20;
      if (px > r.x + 1 && px < r.x + r.w - 1 && py > r.y + 1 && py < r.y + r.h - 1) {
        out.crossings.push(JSON.stringify([a, b]) + ' through ' + JSON.stringify(r)); break; }
    }
  }
  const reg = svg.querySelector('rect.reg'); out.reg = reg && [getComputedStyle(reg).strokeDasharray, getComputedStyle(reg).fill];
  out.row = rects.map(box).filter(r => r.y === 330).map(r => r.h);
  return out; }"""

Y3172 = """() => { const row = document.querySelector('.y3172'); const nodes = [...row.querySelectorAll('.node')];
  return {node_min_px: Math.min(...nodes.map(n => n.getBoundingClientRect().width)), rem_px: parseFloat(getComputedStyle(document.documentElement).fontSize),
          row_scrolls: row.scrollWidth > row.clientWidth, row_overflow_x: getComputedStyle(row).overflowX}; }"""

with sync_playwright() as p:
    br = p.chromium.launch(executable_path=BROWSER)
    pg = br.new_page()
    errors = []
    pg.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") else None)
    for w, h in [(1920, 1080), (1366, 768), (390, 844)]:
        pg.set_viewport_size({"width": w, "height": h})
        shots = [("standards", None, "standards-top"), ("standards", "All 13 Readiness 2.0 dimensions", "standards-13-rows"),
                 ("errors", None, "errors-top"), ("errors", "Unseen stories", "errors-letters"),
                 ("agents", None, "agents-map"), ("agents", "Where Mizan sits inside an operator", "agents-operator"),
                 ("agents", "One subscriber, seven moments.", "agents-seven-moments"),
                 ("agents", "One month inside Sahab", "agents-one-month")]
        for sid, fold, name in shots:
            pg.goto(BASE + "#" + sid)
            pg.reload()
            pg.wait_for_selector(".short")
            if fold:
                assert pg.evaluate(OPEN, fold), fold
                if name == "errors-letters":  # the new line W3, above the two copied lines
                    pg.evaluate("() => [...document.querySelectorAll('.fold-body p')].find(x => x.textContent.startsWith('How to read the letters')).scrollIntoView({block: 'center'})")
            pg.wait_for_timeout(250)
            o = pg.evaluate(OVER)
            f = OUT / f"{name}-{w}x{h}.png"
            pg.screenshot(path=str(f))
            line = f"{w}x{h} {name}: sideways overflow page {o[0]} px, body {o[1]} px, pane {o[2]} px, shot {f.name}"
            if name == "agents-map":
                m = pg.evaluate(MAP)
                line += (f"; map texts outside their box: {m['texts_outside'] or 0}; arrows through a box: "
                         f"{m['crossings'] or 0}; regulator box dash/fill {m['reg']}; row of four heights {m['row']}")
            if name == "standards-top":
                y = pg.evaluate(Y3172)
                line += (f"; Y.3172 boxes min {y['node_min_px']:.0f} px (7rem = {7 * y['rem_px']:.0f} px), row scrolls "
                         f"in its frame {y['row_scrolls']} ({y['row_overflow_x']})")
            print(line, flush=True)
    print(f"console errors and warnings: {len(errors)}" + (f": {errors[:3]}" if errors else ""), flush=True)
    br.close()
