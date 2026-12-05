import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

PAGE = Path(sys.argv[1]).as_uri()
CHROME = Path.home() / "AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=str(CHROME))
    ctx = b.new_context(java_script_enabled=False, viewport={"width": 1366, "height": 768})
    p = ctx.new_page(); p.goto(PAGE)
    shown = p.evaluate("() => Array.from(document.querySelectorAll('article.step')).filter(e => e.offsetParent !== null).length")
    print(f"scripts off: steps shown {shown} of {p.locator('article.step').count()}", flush=True)
    ctx.close()
    p = b.new_page(viewport={"width": 390, "height": 844}); p.goto(PAGE + "#S1-6")
    nav = p.evaluate("() => { const r = document.getElementById('stepnav').getBoundingClientRect(); return [r.bottom, innerHeight, document.documentElement.scrollHeight]; }")
    print(f"phone 390x844 #S1-6: bottom row bottom {nav[0]:.0f}, window {nav[1]}, page height {nav[2]}", flush=True)
    p.close()
    p = b.new_page(viewport={"width": 1366, "height": 768}); p.goto(PAGE)
    p.keyboard.press("p")
    st = p.evaluate("() => [document.body.classList.contains('story-open'), document.getElementById('pause').textContent, document.getElementById('count').textContent]")
    print(f"key p on the cards: story open {st[0]}, button {st[1]!r}, {st[2]!r}", flush=True)
    p.keyboard.press("p")
    print(f"key p again: button {p.locator('#pause').text_content()!r}", flush=True)
    p.keyboard.press("ArrowRight"); p.keyboard.press("ArrowRight")
    print(f"two right arrows: {p.locator('#count').text_content()!r}", flush=True)
    p.keyboard.press("Escape")
    print(f"Escape: story open {p.evaluate('() => document.body.classList.contains(\"story-open\")')}", flush=True)
    p.locator('button.pick[data-sid="S4"]').click()
    print(f"click S4 card: {p.locator('#count').text_content()!r}, title {p.locator('.scenario.on .storybar h2').text_content()!r}", flush=True)
    p.locator('.scenario.on button.back').click()
    print(f"All stories: story open {p.evaluate('() => document.body.classList.contains(\"story-open\")')}", flush=True)
    b.close()
