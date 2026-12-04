"""Final order 62, steps 4 and 5: the page /mizan in a browser at 1920 x 1080, 1366 x 768 and 390 x 844. For each size:
a shot of the top and of the bottom into docs/report-back/order62-shots/, the sideways overflow in pixels, where the
drawing's foot sits against the window, the smallest label's size on screen, and the console's messages. With --bar,
also a shot of the bar on / and on /judges/ at each size (the bar phase). It reads a server already running (the
order's start line, any port). No model call, no spend, no page word written here. SYNTHETIC data.

    uv run --no-project --python <repo python> --with playwright==1.57.0 python -X utf8 \
        scripts/walk_mizan_page_62.py --base http://127.0.0.1:8000 [--bar]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import walk_words_buttons as w  # noqa: E402  (the one browser every walk uses)
SHOTS = REPO / "docs" / "report-back" / "order62-shots"
SIZES = ((1920, 1080), (1366, 768), (390, 844))

MEASURE = """() => {
  const d = document.documentElement, q = (s) => document.querySelector(s);
  const svg = q('svg.mz-draw').getBoundingClientRect(), lead = q('.mz-lead').getBoundingClientRect();
  const scale = Math.min(svg.width / 1100, svg.height / 570);  // the drawing keeps its shape inside its box
  const sizes = [...document.querySelectorAll('svg.mz-draw text')].map((t) => parseFloat(getComputedStyle(t).fontSize));
  const steps = parseFloat(getComputedStyle(q('.mz-steps li')).fontSize);
  return {window: innerWidth + 'x' + innerHeight, sideways_px: Math.max(0, d.scrollWidth - innerWidth),
          lead_bottom: Math.round(lead.bottom), drawing_w: Math.round(svg.width), drawing_h: Math.round(svg.height),
          drawing_bottom: Math.round(svg.bottom), drawing_in_first_view: svg.bottom <= innerHeight,
          smallest_label_on_screen_px: Math.round(Math.min(...sizes) * scale * 10) / 10,
          sentence_text_px: steps, page_h: d.scrollHeight};
}"""

BAR = """() => [...document.querySelectorAll('nav.tabs a, nav.tabs span')].map((a) =>
  a.textContent + (a.getAttribute('aria-current') === 'page' ? ' [current]' : ''))"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8000")
    ap.add_argument("--bar", action="store_true")
    args = ap.parse_args()
    SHOTS.mkdir(parents=True, exist_ok=True)
    out: dict = {"sizes": {}, "console": []}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(w.CHROME), ignore_default_args=["--hide-scrollbars"])
        for wd, h in SIZES:
            page = browser.new_page(viewport={"width": wd, "height": h})
            page.on("console", lambda m: out["console"].append(f"{wd}x{h} on {page.url}: {m.type}: {m.text} {m.location.get('url', '')}"))
            page.on("pageerror", lambda e: out["console"].append(f"{wd}x{h} pageerror: {e}"))
            page.goto(args.base + "/mizan", wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            row = page.evaluate(MEASURE)
            row["bar"] = page.evaluate(BAR)
            page.screenshot(path=str(SHOTS / f"mizan-top-{wd}x{h}.png"))
            page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
            page.screenshot(path=str(SHOTS / f"mizan-bottom-{wd}x{h}.png"))
            if args.bar:
                for path, name in (("/customer", "customer"), ("/judges/", "judges")):
                    page.goto(args.base + path, wait_until="networkidle")
                    row[f"bar_{name}"] = page.evaluate(BAR)
                    row[f"sideways_px_{name}"] = page.evaluate(
                        "Math.max(0, document.documentElement.scrollWidth - innerWidth)")
                    page.screenshot(path=str(SHOTS / f"bar-{name}-{wd}x{h}.png"),
                                    clip={"x": 0, "y": 0, "width": wd, "height": min(h, 160)})
            out["sizes"][f"{wd}x{h}"] = row
            print(f"{wd}x{h}", json.dumps(row), flush=True)
            page.close()
        browser.close()
    mizan_console = [c for c in out["console"] if "/mizan:" in c]
    print("console messages on /mizan:", len(mizan_console), json.dumps(mizan_console))
    print("console messages on the other pages:", json.dumps([c for c in out["console"] if "/mizan:" not in c]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
