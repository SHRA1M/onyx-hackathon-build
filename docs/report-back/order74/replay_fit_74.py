"""Final order 74, done means 2 to 5: words on screen, fit, addresses, screenshots. Reads the built page
docs/replay/served/index.html from disk (file://), Playwright's Chromium, every fold closed. No server, no model call.
usage: uv run --no-project --with playwright==1.57.0 python docs/report-back/order74/replay_fit_74.py
Prints one line per story as it goes. SYNTHETIC operator, subscribers and numbers."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[3]
PAGE = (REPO / "docs" / "replay" / "served" / "index.html").as_uri()
SHOTS = REPO / "docs" / "report-back" / "order74-shots"
CHROME = Path.home() / "AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe"
SIZES = ((1366, 768), (1920, 1080))
STORIES = ("S1", "S2", "S3", "S4", "S5", "model-down-S2")
LIMIT = 120

MEASURE = """() => {
  const words = document.body.innerText.split(/\\s+/).filter(Boolean).length;
  const doc = document.documentElement, H = window.innerHeight, W = window.innerWidth;
  const step = document.querySelector('.scenario.on .run.on .step.on');
  const bubble = step && step.querySelector('.bubble.in');
  const nav = document.getElementById('stepnav').getBoundingClientRect();
  const about = document.querySelector('.scenario.on details.about').getBoundingClientRect();
  const kids = step ? Array.from(step.children).map(e => e.getBoundingClientRect().bottom) : [0];
  const count = el => el ? el.innerText.split(/\\s+/).filter(Boolean).length : 0;
  const part = sel => step ? Array.from(step.querySelectorAll(sel)).reduce((a, e) => a + count(e), 0) : 0;
  const parts = {sentence: part(':scope > .plain-step') + part(':scope > .written'), message: part(':scope > .chat.said'),
                 decisions: part(':scope > .decisions') + part(':scope > .handover')};
  parts.rest = words - parts.sentence - parts.message - parts.decisions;
  return {parts, words, page: doc.scrollHeight, H, wide: doc.scrollWidth > W,
          stepBottom: Math.max(...kids), aboutTop: about.top, aboutBottom: about.bottom, navTop: nav.top,
          navBottom: nav.bottom, bubble: bubble ? bubble.scrollHeight > bubble.clientHeight + 1 : false,
          n: step ? step.dataset.n : null, open: document.querySelectorAll('details[open]').length};
}"""


def say(line: str) -> None:
    print(line, flush=True)


def main() -> int:
    worst, checked, fits, scrolls, misfits, over = (0, ""), 0, 0, [], [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=str(CHROME) if CHROME.exists() else None)
        for w, h in SIZES:
            page = browser.new_page(viewport={"width": w, "height": h})
            for sid in STORIES:
                line = []
                for lang in ("en", "ar"):
                    page.goto("about:blank")
                    page.goto(f"{PAGE}#{sid}")
                    page.locator(f'.scenario.on .langs button[data-lang="{lang}"]').click()
                    total = page.locator(".scenario.on .run.on .step").count()
                    for i in range(total):
                        m = page.evaluate(MEASURE)
                        where = f"{sid} step {i + 1} {lang} {w}x{h}"
                        assert m["n"] == str(i + 1) and m["open"] == 0, (where, m)
                        checked += 1
                        ok = (m["page"] <= m["H"] and not m["wide"] and m["stepBottom"] <= m["aboutTop"] + 1
                              and m["aboutBottom"] <= m["navTop"] + 1 and m["navBottom"] <= m["H"] + 1)
                        fits += ok
                        if not ok:
                            misfits.append(f"{where}: {m}")
                        if m["bubble"]:
                            scrolls.append(where)
                        if m["words"] > worst[0]:
                            worst = (m["words"], where)
                        if m["words"] > LIMIT and w == SIZES[0][0]:
                            over.append(f"{sid} step {i + 1} {lang}: {m['words']} words ({m['parts']})")
                        line.append(f"{lang}{i + 1}:{m['words']}{'' if ok else '!'}{'s' if m['bubble'] else ''}")
                        page.keyboard.press("ArrowRight")
                say(f"{w}x{h} {sid}: " + " ".join(line))
            page.close()
        say(f"largest: {worst[0]} words, {worst[1]} (target {LIMIT} or fewer)")
        say(f"over {LIMIT}: {len(over)}" + "".join(f"\n  {o}" for o in over))
        say(f"steps checked: {checked}, fit: {fits}, do not fit: {len(misfits)}, bubble scrolls: {len(scrolls)}")
        for line in misfits:
            say(f"  NOT FIT {line}")
        for line in scrolls:
            say(f"  bubble scrolls: {line}")

        # 4: addresses
        page = browser.new_page(viewport={"width": 1366, "height": 768})

        def opened(ending: str) -> tuple[str | None, str | None]:
            page.goto("about:blank")
            page.goto(f"{PAGE}#{ending}")
            return page.evaluate("""() => {
              const on = document.querySelector('.scenario.on, .whatif.on');
              const step = document.querySelector('.scenario.on .run.on .step.on');
              return [document.body.classList.contains('story-open') && on ? on.dataset.sid : null,
                      step ? step.dataset.n : null];
            }""")

        named = {"S1-3": ["S1", "3"], "S2-3": ["S2", "3"], "S5-6": ["S5", "6"], "model-down-S2": ["model-down-S2", "1"],
                 "whatif-S2-gap-1": ["whatif-S2-gap-1", None], "S9-1": [None, None], "nonsense": [None, None],
                 "S1-99": ["S1", "6"]}
        for ending, want in named.items():
            got = opened(ending)
            say(f"address #{ending}: {got} {'ok' if got == want else 'WRONG, want ' + str(want)}")
            assert got == want, ending
        links = set()
        for f in (REPO / "docs" / "judges").glob("*"):
            links |= set(re.findall(r"/replay/#([A-Za-z0-9_-]+)", f.read_text(encoding="utf-8")))
        bad = []
        for ending in sorted(links):
            got = opened(ending)
            m = re.fullmatch(r"(.+)-(\d+)", ending)
            sid, n = (m.group(1), m.group(2)) if m and m.group(1) in STORIES else (ending, "1")
            if got[0] != sid or (got[1] is not None and got[1] != n):
                bad.append(f"{ending} -> {got}")
        say(f"judges-page replay links checked: {len(links)}, open their step: {len(links) - len(bad)}, wrong: {bad}")

        # 5: screenshots
        SHOTS.mkdir(parents=True, exist_ok=True)
        page.goto("about:blank"); page.goto(PAGE)
        page.screenshot(path=str(SHOTS / "1-cards-1366x768.png"))
        for w, h in SIZES:
            page.set_viewport_size({"width": w, "height": h})
            page.goto("about:blank"); page.goto(f"{PAGE}#S1-3")
            page.screenshot(path=str(SHOTS / f"2-S1-step3-en-{w}x{h}.png"))
        page.set_viewport_size({"width": 1366, "height": 768})
        page.goto("about:blank"); page.goto(f"{PAGE}#S2-3")
        page.locator('.scenario.on .langs button[data-lang="ar"]').click()
        page.screenshot(path=str(SHOTS / "3-S2-step3-ar-1366x768.png"))
        page.goto("about:blank"); page.goto(f"{PAGE}#S1-3")
        page.locator(".scenario.on .run.on .step.on details.fold.reasons > summary").click()
        page.screenshot(path=str(SHOTS / "4-S1-step3-first-fold-open-1366x768.png"))
        page.goto("about:blank"); page.goto(f"{PAGE}#whatif-S2-gap-1")
        page.screenshot(path=str(SHOTS / "5-whatif-1366x768.png"))
        say(f"screenshots: {sorted(p.name for p in SHOTS.glob('*.png'))}")
        browser.close()
    return 1 if misfits or bad else 0


if __name__ == "__main__":
    sys.exit(main())
