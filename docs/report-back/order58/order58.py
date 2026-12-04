"""Order 58: the order of each section's parts, and (with --shots) shots and sideways overflow, served from the mock."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BROWSER = "C:/Users/SUPER/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe"
BASE = sys.argv[1]  # e.g. http://127.0.0.1:8058/judges/ or file:///.../index.html
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None

PARTS = """() => [...document.getElementById('pane').children].map(c => {
  if (c.tagName === 'H2') return 'heading';
  if (c.classList.contains('short')) return 'short line';
  if (c.classList.contains('lead')) return 'lead';
  if (c.classList.contains('tiles')) return 'tiles(' + c.children.length + ')';
  if (c.classList.contains('map')) return 'map drawing';
  if (c.classList.contains('drawing')) return 'Y.3172 drawing';
  if (c.classList.contains('controls')) return 'Open all / Close all';
  if (c.classList.contains('fold')) return 'fold "' + c.querySelector('.fold-name').textContent + '"';
  return c.tagName.toLowerCase() + '.' + c.className;
})"""

MEASURE = """() => {
  const d = document.documentElement, pane = document.getElementById('pane');
  const ctl = document.querySelector('.controls').getBoundingClientRect();
  const short = document.querySelector('.short'), cs = getComputedStyle(short);
  const b = short.querySelector('b');
  return {page_overflow: d.scrollWidth - d.clientWidth, pane_overflow: pane.scrollWidth - pane.clientWidth,
          body_overflow: document.body.scrollWidth - document.body.clientWidth,
          buttons_in_window: ctl.left >= 0 && ctl.right <= innerWidth,
          short_size: cs.fontSize, short_weight: cs.fontWeight, short_colour: cs.color,
          bold_numbers: [...short.querySelectorAll('b')].map(x => x.textContent).join(' | ')};
}"""

with sync_playwright() as p:
    br = p.chromium.launch(executable_path=BROWSER)
    pg = br.new_page(viewport={"width": 1366, "height": 768})
    pg.goto(BASE)
    pg.wait_for_selector("#items a")
    ids = pg.eval_on_selector_all("#items a", "as => as.map(a => [a.dataset.id, a.textContent])")
    if not SHOTS:
        for sid, menu in ids:
            pg.goto(BASE + "#" + sid)
            pg.wait_for_timeout(150)
            print(f"{menu}: " + " > ".join(pg.evaluate(PARTS)), flush=True)
    else:
        out = Path(SHOTS)
        out.mkdir(parents=True, exist_ok=True)
        want = {"standards": "standards", "gaps": "gaps", "kb": "knowledge-base", "agents": "agents"}
        for w, h in [(1920, 1080), (1366, 768), (390, 844)]:
            pg.set_viewport_size({"width": w, "height": h})
            for sid, menu in ids:
                pg.goto(BASE + "#" + sid)
                pg.wait_for_timeout(250)
                m = pg.evaluate(MEASURE)
                line = (f"{w}x{h} {menu}: page overflow {m['page_overflow']} px, pane {m['pane_overflow']} px, "
                        f"buttons in window {m['buttons_in_window']}, short {m['short_size']}/{m['short_weight']}")
                if sid in want:
                    f = out / f"{want[sid]}-{w}x{h}.png"
                    pg.screenshot(path=str(f))
                    line += f", shot {f.name}"
                print(line, flush=True)
    br.close()
