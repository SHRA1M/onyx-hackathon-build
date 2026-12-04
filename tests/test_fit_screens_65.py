"""Final order 65: every page fits its screen. /mizan uses a wide PC screen; all five pages work on a phone. Mock only,
Playwright, no model call, no spend. Each test prints its measure. SYNTHETIC operator, subscribers and numbers.

The server is order 40c's in-test server (mock model, a passcode made for tests). The browser is the walk scripts'
Chromium; the test skips when it is not on this machine."""

from __future__ import annotations

import json
import socket
import threading
import time
from pathlib import Path

import pytest

import test_server_25a as t25a
from onyx import server
from onyx.model import MockModel

sync_api = pytest.importorskip("playwright.sync_api")
CHROME = Path.home() / "AppData/Local/ms-playwright/chromium-1243/chrome-win64/chrome.exe"  # as the walk scripts
WORDS = json.loads(server.PAGE_TEXT.read_text(encoding="utf-8"))
SAY = "I want to talk to a person"  # any text: the mock care step returns nothing, so the chat is handed to a person
PHONES = ((390, 844), (360, 740))
PAGES = ("/mizan", "/", "/staff", "/adviser", "/judges/")


def reply(request_id: str, messages, tools=None):
    if "-adviser" in request_id:
        return {"text": "no tool call"}
    return {}


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    import uvicorn

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    settings = server.Settings(out=tmp_path_factory.mktemp("logs"), mode="mock", visitor_chats=500,
                               visitor_messages=2000, day_chats=2000)
    app = server.App(settings, model_factory=lambda: MockModel(reply),
                     build_retriever=lambda: t25a.tls._retriever("4.3", "4.4", "4.10", "4.22.1"), passcode=t25a.PASS)
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", access_log=False, lifespan="on")
    srv = uvicorn.Server(config)
    threading.Thread(target=srv.run, daemon=True).start()
    for _ in range(100):
        if srv.started:
            break
        time.sleep(0.1)
    yield f"http://127.0.0.1:{port}"
    srv.should_exit = True


@pytest.fixture(scope="module")
def browser():
    if not CHROME.exists():
        pytest.skip("the walk scripts' Chromium is not on this machine")
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROME))
        yield b
        b.close()


def _page(browser, base, width, height, touch=False):
    ctx = browser.new_context(viewport={"width": width, "height": height}, base_url=base, has_touch=touch,
                              extra_http_headers={"origin": base})
    return ctx, ctx.new_page()


def _open(page, path):
    page.goto(path, wait_until="networkidle")
    page.evaluate("document.fonts.ready")


SIDEWAYS = "() => Math.max(0, document.documentElement.scrollWidth - innerWidth)"


# --- 1: /mizan on a PC -------------------------------------------------------------------------------------------------

MIZAN_PC = """() => {
  const q = (s) => document.querySelector(s), rem = parseFloat(getComputedStyle(document.documentElement).fontSize);
  const svg = q('svg.mz-draw:not(.mz-tall)').getBoundingClientRect();
  const tops = [...document.querySelectorAll('.mz-cols > *')].map((e) => Math.round(e.getBoundingClientRect().left));
  let longest = 0;
  for (const li of document.querySelectorAll('.mz-cols li, .mz-cols h2')) {
    const r = document.createRange(); r.selectNodeContents(li);
    for (const box of r.getClientRects()) longest = Math.max(longest, box.width);
  }
  return {drawing_w: Math.round(svg.width), drawing_h: Math.round(svg.height), drawing_bottom: Math.round(svg.bottom),
          window_h: innerHeight, columns: new Set(tops).size, longest_line_px: Math.round(longest),
          cap_px: 46 * rem, sideways: Math.max(0, document.documentElement.scrollWidth - innerWidth)};
}"""


def test_1_mizan_on_a_pc_the_drawing_grows_and_the_text_takes_columns(browser, base):
    want = {(1920, 1080): (1400, 3), (1920, 945): (1250, 3), (1366, 768): (0, 2)}
    for (width, height), (min_w, cols) in want.items():
        ctx, page = _page(browser, base, width, height)
        _open(page, "/mizan")
        m = page.evaluate(MIZAN_PC)
        ctx.close()
        print(f"\n/mizan {width}x{height}: {m}")
        assert m["drawing_w"] > min_w, m
        assert m["drawing_bottom"] <= height, m  # the foot of the drawing is inside the first view
        assert m["columns"] == cols, m
        assert m["longest_line_px"] < m["cap_px"], m
        assert m["sideways"] == 0, m


# --- 2: /mizan on a phone: the upright drawing -------------------------------------------------------------------------

# Each label (an SVG <text>) against every other label, arrow and shape, in screen pixels. A shape whose box holds the
# label whole is the label's own (the TDRA building, the Sahab box, the band, a number's circle): not counted. An arrow
# is sampled every 2 units along its length; its stroke's half width is added to the 2 px. A number's gold circle is
# drawn over its own arrow: the part of the arrow under that circle is hidden, and not counted.
TALL = """(sel) => {
  const svg = document.querySelector(sel), shown = getComputedStyle(svg).display !== 'none';
  const k = svg.getBoundingClientRect().width / svg.viewBox.baseVal.width;
  const texts = [...svg.querySelectorAll('text')];
  const words = texts.map((t) => t.textContent.replace(/\s+/g, ' ').trim());
  const sizes = texts.map((t) => parseFloat(getComputedStyle(t).fontSize) * k);
  const box = (e) => e.getBoundingClientRect();
  const gap = (a, b) => Math.max(b.left - a.right, a.left - b.right, b.top - a.bottom, a.top - b.bottom);
  const inside = (a, b) => a.left >= b.left && a.right <= b.right && a.top >= b.top && a.bottom <= b.bottom;
  const shapes = [...svg.querySelectorAll('rect, circle, polygon, g.mz-person path, line.mz-paper-line')];
  const arrows = [...svg.querySelectorAll('.mz-arrow')];
  const touches = [];
  let least = Infinity;
  texts.forEach((t, i) => {
    const a = box(t);
    texts.forEach((u, j) => { if (j > i) { const g = gap(a, box(u)); least = Math.min(least, g);
      if (g < 2) touches.push(words[i] + ' / ' + words[j] + ' ' + g.toFixed(1)); } });
    shapes.forEach((s) => { const b = box(s); if (inside(a, b)) return; const g = gap(a, b); least = Math.min(least, g);
      if (g < 2) touches.push(words[i] + ' / ' + s.tagName + '.' + (s.getAttribute('class') || s.parentNode.getAttribute('class')) + ' ' + g.toFixed(1)); });
    const own = [...svg.querySelectorAll('.mz-num circle')].map(box).find((c) => inside(a, c));  // a number's circle
    arrows.forEach((s) => {
      const m = s.getScreenCTM(), half = parseFloat(getComputedStyle(s).strokeWidth) * k / 2, n = s.getTotalLength();
      for (let d = 0; d <= n; d += 2) {
        const p = s.getPointAtLength(d), x = m.a * p.x + m.c * p.y + m.e, y = m.b * p.x + m.d * p.y + m.f;
        if (own && x >= own.left && x <= own.right && y >= own.top && y <= own.bottom) continue;  // under the gold circle
        const g = Math.max(a.left - x, x - a.right, a.top - y, y - a.bottom) - half;
        least = Math.min(least, g);
        if (g < 2) { touches.push(words[i] + ' / arrow ' + (s.getAttribute('d') || s.getAttribute('x1')) + ' ' + g.toFixed(1)); break; }
      }
    });
  });
  return {shown, width: Math.round(svg.getBoundingClientRect().width), words, smallest_px: Math.round(Math.min(...sizes) * 10) / 10,
          least_gap_px: Math.round(least * 10) / 10, touches,
          sideways: Math.max(0, document.documentElement.scrollWidth - innerWidth)};
}"""


def test_2_mizan_on_a_phone_the_upright_drawing(browser, base):
    for (width, height), least in zip(PHONES, (12, 11)):
        ctx, page = _page(browser, base, width, height)
        _open(page, "/mizan")
        wide = page.evaluate(TALL, "svg.mz-draw:not(.mz-tall)")
        tall = page.evaluate(TALL, "svg.mz-tall")
        ctx.close()
        print(f"\n/mizan {width}x{height}: wide drawing shown {wide['shown']}; upright shown {tall['shown']}, "
              f"{tall['width']} px wide, {len(tall['words'])} labels, smallest {tall['smallest_px']} px, "
              f"least gap {tall['least_gap_px']} px, touches {tall['touches']}")
        assert not wide["shown"] and tall["shown"]
        assert len(tall["words"]) == 23 and sorted(tall["words"]) == sorted(wide["words"])
        assert tall["smallest_px"] >= least, tall
        assert not tall["touches"], tall["touches"]
        assert tall["sideways"] == 0
