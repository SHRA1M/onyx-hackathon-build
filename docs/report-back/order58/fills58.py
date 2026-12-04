"""Order 58: computed fills of the map's ten boxes, served and from disk; console messages; contrast of each title."""
import sys
from playwright.sync_api import sync_playwright

BROWSER = "C:/Users/SUPER/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe"
DISK = "file:///D:/Projects/engineering/onyx-judges/docs/judges/index.html#agents"
SERVED = "http://127.0.0.1:8058/judges/#agents"

JS = """() => {
  const svg = document.querySelector('.map svg');
  const rects = [...svg.querySelectorAll('rect')];
  const texts = [...svg.querySelectorAll('text.t')];
  return rects.map(r => {
    const cs = getComputedStyle(r);
    const x = +r.getAttribute('x'), y = +r.getAttribute('y'), w = +r.getAttribute('width'), h = +r.getAttribute('height');
    const t = texts.find(t => { const tx = +t.getAttribute('x'), ty = +t.getAttribute('y'); return tx > x && tx < x + w && ty > y && ty < y + h; });
    return {title: t ? t.textContent : null, fill: cs.fill, stroke: cs.stroke, strokeWidth: cs.strokeWidth,
            dash: cs.strokeDasharray, titleFill: t ? getComputedStyle(t).fill : null};
  });
}"""


def rgb(s):
    return [int(float(v)) for v in s[s.index("(") + 1:s.index(")")].split(",")[:3]]


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted([lum(rgb(a)), lum(rgb(b))], reverse=True)
    return (la + 0.05) / (lb + 0.05)


with sync_playwright() as p:
    br = p.chromium.launch(executable_path=BROWSER)
    out = {}
    for name, url in [("served", SERVED), ("disk", DISK)]:
        pg = br.new_page(viewport={"width": 1366, "height": 768})
        msgs = []
        pg.on("console", lambda m, msgs=msgs: msgs.append(f"{m.type}: {m.text}"))
        pg.goto(url)
        pg.wait_for_selector(".map svg")
        pg.wait_for_timeout(300)
        rows = pg.evaluate(JS)
        out[name] = rows
        print(f"== {name}: {url}", flush=True)
        low = 0
        for r in rows:
            c = contrast(r["titleFill"], r["fill"])
            low += c < 4.5
            print(f"  {r['title']!s:16} fill={r['fill']:18} stroke={r['stroke']:18} sw={r['strokeWidth']:6} "
                  f"dash={r['dash']:10} title={r['titleFill']:18} contrast={c:.2f}", flush=True)
        print(f"  boxes: {len(rows)}; titles under 4.5 to 1: {low}", flush=True)
        print(f"  console ({len(msgs)}):", flush=True)
        for m in msgs:
            print("   ", m[:300], flush=True)
        pg.close()
    print(f"served == disk for every box: {out['served'] == out['disk']}", flush=True)
    br.close()
