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
PAGES = ("/mizan", "/customer", "/staff", "/adviser", "/judges/")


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
        assert len(tall["words"]) == 25 and sorted(tall["words"]) == sorted(wide["words"])
        assert tall["smallest_px"] >= least, tall
        assert not tall["touches"], tall["touches"]
        assert tall["sideways"] == 0


# --- helpers for the five pages ---------------------------------------------------------------------------------------

def _cards(page):
    """Customer page, the cards. A chat already open stays open (order 44 v2): "Change customer" goes back."""
    _open(page, "/customer")
    page.wait_for_function("() => !document.querySelector('#chat').hidden || "
                           "document.querySelectorAll('#cards .card').length === 6")
    if not page.evaluate("() => document.querySelector('#chat').hidden"):
        page.click("#change")
    page.wait_for_selector("#cards .card")


def _chat(page, lang="en"):
    """Customer page: Maryam's card, the language, "Start the chat", one message and its answer."""
    _cards(page)
    if lang != "en":
        page.select_option("#lang", lang)
    page.click("#cards .card[data-id=S2]")
    page.click("#start-form button[type=submit]")
    page.wait_for_selector("#chat:not([hidden])")
    page.fill("#message", SAY)
    page.click("#send")
    page.wait_for_function("() => document.querySelectorAll('#lines li').length >= 2 && "
                           "document.querySelector('#busy').hidden")


def _staff(page, open_case=True):
    _open(page, "/staff")
    page.wait_for_function("() => !document.querySelector('#who').hidden || "
                           "document.querySelectorAll('#name option').length > 0")
    if page.evaluate("() => document.querySelector('#who').hidden"):  # not signed in yet
        page.select_option("#name", t25a.H01)
        page.fill("#passcode", t25a.PASS)
        page.click("#sign-in-form button[type=submit]")
    page.wait_for_selector("#who:not([hidden])")
    if open_case:
        page.wait_for_selector("#cases li button")
        page.locator("#cases li button").last.click()
        page.wait_for_selector("#staff-lines li")
        page.evaluate("() => document.querySelectorAll('#case-details details').forEach((d) => { d.open = true; })")


def _adviser(page, ask=True):
    page.click("nav.tabs a:text-is('Adviser desk')")
    page.wait_for_selector("#desk-chat:not([hidden])")
    if ask:
        page.fill("#question", SAY)
        page.click("#ask")
        page.wait_for_selector("#thread .desk-answer")
        page.wait_for_timeout(200)


def _judges_sections(page):
    _open(page, "/judges/")
    return page.evaluate("() => window.JUDGES.sections.map((s) => s.id)")


def _judges(page, sid):
    page.evaluate(f"() => {{ location.hash = '{sid}'; }}")
    page.wait_for_function(f"() => document.querySelector('#items a[data-id={sid}]').getAttribute('aria-current') === 'true'")
    page.click("#pane button.ctl >> nth=0")  # "Open all": every fold open, every table shown


# --- 3: no sideways scroll on a phone ---------------------------------------------------------------------------------

def test_3_no_page_scrolls_sideways_on_a_phone(browser, base):
    for width, height in PHONES:
        seen = {}
        ctx, page = _page(browser, base, width, height)
        _open(page, "/mizan")
        seen["/mizan"] = page.evaluate(SIDEWAYS)
        for lang in ("en", "ar"):
            _cards(page)
            if lang != "en":
                page.select_option("#lang", lang)
                page.wait_for_function("() => document.documentElement.lang === 'ar'")
            seen[f"/ cards {lang}"] = page.evaluate(SIDEWAYS)
            _chat(page, lang)
            seen[f"/ chat {lang}"] = page.evaluate(SIDEWAYS)
        _staff(page, open_case=False)
        seen["/staff no case"] = page.evaluate(SIDEWAYS)
        _staff(page)
        seen["/staff case open, fold open"] = page.evaluate(SIDEWAYS)
        _adviser(page, ask=False)
        seen["/adviser empty"] = page.evaluate(SIDEWAYS)
        _adviser(page)
        seen["/adviser answer"] = page.evaluate(SIDEWAYS)
        for sid in _judges_sections(page):
            _judges(page, sid)
            seen[f"/judges/#{sid}"] = page.evaluate(SIDEWAYS)
        ctx.close()
        print(f"\n{width}x{height} sideways px: {seen}")
        assert set(seen.values()) == {0}, seen
        assert len(seen) == 9 + 9  # final order 71: the Evidence page has 9 sections (was 10)


# --- 4: text sizes -----------------------------------------------------------------------------------------------------

SIZES = """() => ({base: parseFloat(getComputedStyle(document.documentElement).fontSize),
  fields: [...document.querySelectorAll('textarea, input:not([type=hidden]), select')].map((e) => parseFloat(getComputedStyle(e).fontSize))})"""


def test_4_base_text_17_px_on_a_phone_20_px_on_a_pc_no_field_under_16(browser, base):
    for width, height, want in ((390, 844, 17), (360, 740, 17), (1366, 768, 20)):
        got = {}
        ctx, page = _page(browser, base, width, height)
        for path in PAGES:
            _open(page, path)
            got[path] = page.evaluate(SIZES)
        ctx.close()
        smallest = min(f for g in got.values() for f in g["fields"])
        print(f"\n{width}x{height}: base px {[g['base'] for g in got.values()]}, fields {sum(len(g['fields']) for g in got.values())}, smallest field {smallest} px")
        assert all(g["base"] == want for g in got.values()), got
        assert smallest >= 16, got


# --- 5: the cards on a phone: the Start row at the foot of the window; a tap picks, the button starts ---------------

START = """() => { const b = document.querySelector('#start-form button[type=submit]').getBoundingClientRect();
  const strip = document.querySelector('.start-go').getBoundingClientRect();
  const cards = [...document.querySelectorAll('#cards .card')], last = cards[cards.length - 1].getBoundingClientRect();
  return {button_top: Math.round(b.top), button_bottom: Math.round(b.bottom), window_h: innerHeight,
          strip_top: Math.round(strip.top), strip_h: Math.round(strip.height), last_card_bottom: Math.round(last.bottom),
          scroll: Math.round(scrollY), page_h: document.documentElement.scrollHeight}; }"""


def test_5_cards_on_a_phone_start_stays_in_the_window_and_a_tap_then_the_button_starts(browser, base):
    ctx, page = _page(browser, base, 390, 844, touch=True)
    _open(page, "/customer")
    page.wait_for_selector("#cards .card")
    top = page.evaluate(START)
    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    page.wait_for_timeout(200)
    end = page.evaluate(START)
    page.evaluate("window.scrollTo(0, 0)")
    page.tap("#cards .card[data-id=S2]")
    picked = page.evaluate("() => [document.querySelector('#chat').hidden, "
                           "document.querySelector('#cards .card[data-id=S2]').getAttribute('aria-pressed')]")
    page.tap("#start-form button[type=submit]")
    page.wait_for_selector("#chat:not([hidden])")
    whose = page.inner_text("#whose-name")
    ctx.close()
    print(f"\ncards 390x844: before scroll {top}; at the end {end}; after a tap on Maryam: chat hidden, pressed = "
          f"{picked}; after the tap on Start: chat of {whose}")
    for m in (top, end):
        assert 0 <= m["button_top"] and m["button_bottom"] <= m["window_h"], m
    assert top["strip_h"] <= 96, top
    assert end["last_card_bottom"] <= end["strip_top"], end  # the last card is not under the strip
    assert picked == [True, "true"] and whose == "Maryam"


# --- 6: the chat on a phone: the conversation gets the window --------------------------------------------------------

CHAT = """() => ({lines_h: Math.round(document.querySelector('#lines').getBoundingClientRect().height),
  page_h: document.documentElement.scrollHeight, window_h: innerHeight,
  buttons_rows: new Set([...document.querySelectorAll('.send-row button:not([hidden])')].map((b) => Math.round(b.getBoundingClientRect().top))).size})"""


def test_6_chat_on_a_phone_the_conversation_gets_the_window(browser, base):
    for (width, height), least in (((390, 844), 380), ((390, 664), 230), ((360, 740), 0)):
        for lang in ("en", "ar"):
            ctx, page = _page(browser, base, width, height)
            _chat(page, lang)
            m = page.evaluate(CHAT)
            m["sideways"] = page.evaluate(SIDEWAYS)
            ctx.close()
            print(f"\nchat {lang} {width}x{height}: {m}")
            assert m["lines_h"] >= least, m
            assert m["page_h"] == m["window_h"] and m["sideways"] == 0, m
            if width == 360:
                assert m["buttons_rows"] in (1, 2), m


# --- 7: the adviser desk on a phone ----------------------------------------------------------------------------------

def test_7_adviser_on_a_phone_the_answers_get_most_of_the_window(browser, base):
    ctx, page = _page(browser, base, 390, 844)
    _staff(page, open_case=False)
    _adviser(page)
    m = page.evaluate("""() => { const t = document.querySelector('#thread').getBoundingClientRect(),
      q = document.querySelector('#question').getBoundingClientRect(), c = document.querySelector('#desk-chats').getBoundingClientRect();
      return {thread_h: Math.round(t.height), window_h: innerHeight, share: Math.round(t.height / innerHeight * 100) / 100,
              box_h: Math.round(q.height), chats_under: c.top >= t.bottom}; }""")
    ctx.close()
    print(f"\nadviser 390x844 after an answer: {m}")
    assert m["share"] >= 0.55 and m["chats_under"], m


# --- 8: the Evidence page on a phone and on a PC ---------------------------------------------------------------------

EVIDENCE = """() => {
  const cells = [], bad = [];
  document.querySelectorAll('#pane table.cols').forEach((t) => {
    const heads = [...t.querySelectorAll('thead th')].map((h) => h.textContent);
    t.querySelectorAll('tbody tr').forEach((tr) => [...tr.children].forEach((td, i) => {
      const w = td.getBoundingClientRect().width; cells.push(w);
      if (td.getAttribute('data-col') !== heads[i]) bad.push(heads[i]); }));
  });
  const all = [...document.querySelectorAll('#pane table')];
  const hint = document.querySelector('#pane .map-hint'), svg = document.querySelector('#pane .map svg'),
        frame = document.querySelector('#pane .map-frame');
  return {tables: all.length, cols_tables: document.querySelectorAll('#pane table.cols').length,
          table_display: [...new Set(all.map((t) => getComputedStyle(t).display))],
          narrowest_cell: cells.length ? Math.round(Math.min(...cells)) : null, cells: cells.length, misnamed: bad,
          hint: hint ? [hint.textContent, getComputedStyle(hint).display !== 'none'] : null,
          map_w: svg ? Math.round(svg.getBoundingClientRect().width) : null,
          frame_w: frame ? Math.round(frame.getBoundingClientRect().width) : null, window_w: innerWidth};
}"""


def test_8_evidence_tables_become_blocks_and_the_map_slides_on_a_phone(browser, base):
    for width, height in ((390, 844), (1366, 768)):
        ctx, page = _page(browser, base, width, height)
        rows, n_cols, n_cells = {}, 0, 0
        for sid in _judges_sections(page):
            _judges(page, sid)
            m = page.evaluate(EVIDENCE)
            rows[sid] = m
            n_cols += m["cols_tables"]
            n_cells += m["cells"]
            assert not m["misnamed"], (sid, m)
            if width == 390:
                assert m["narrowest_cell"] is None or m["narrowest_cell"] >= 280, (sid, m)
                assert m["table_display"] in ([], ["block"], ["block", "table"], ["table", "block"]), (sid, m)
            else:
                assert m["table_display"] in ([], ["table"]), (sid, m)
        ctx.close()
        a = rows["agents"]
        print(f"\nEvidence {width}x{height}: {n_cols} tables of three columns or more, {n_cells} cells, narrowest "
              f"{min((r['narrowest_cell'] for r in rows.values() if r['narrowest_cell']), default=None)} px; hint "
              f"{a['hint']}; map {a['map_w']} px in a box {a['frame_w']} px, window {a['window_w']}")
        assert n_cols == 22  # final order 71: 20 since order 68, plus the Kind table and the AI-off table
        if width == 390:
            assert a["hint"] == ["Swipe sideways to see the whole drawing.", True]
            assert a["map_w"] == 900 and a["frame_w"] <= a["window_w"]
        else:
            assert a["hint"][1] is False and a["map_w"] <= a["frame_w"]


# --- 9: every button and bar link at least 40 px tall on a phone ------------------------------------------------------

TALL_ENOUGH = """() => [...document.querySelectorAll('button, nav.tabs a')].filter((e) => e.offsetParent !== null
  && getComputedStyle(e).visibility !== 'hidden' && e.getBoundingClientRect().width > 1)
  .map((e) => [(e.id || e.className || e.tagName) + ':' + e.textContent.trim().slice(0, 24), Math.round(e.getBoundingClientRect().height * 10) / 10])"""


def test_9_every_button_and_bar_link_is_40_px_tall_on_a_phone(browser, base):
    ctx, page = _page(browser, base, 390, 844)
    seen = {}
    _open(page, "/mizan")
    seen["/mizan"] = page.evaluate(TALL_ENOUGH)
    _open(page, "/customer")
    page.wait_for_selector("#cards .card")
    seen["/ cards"] = page.evaluate(TALL_ENOUGH)
    _chat(page)
    seen["/ chat"] = page.evaluate(TALL_ENOUGH)
    _staff(page)
    seen["/staff"] = page.evaluate(TALL_ENOUGH)
    _adviser(page)
    seen["/adviser"] = page.evaluate(TALL_ENOUGH)
    _judges_sections(page)
    _judges(page, "agents")
    seen["/judges/"] = page.evaluate(TALL_ENOUGH)
    ctx.close()
    ctx, page = _page(browser, base, 360, 740)
    _open(page, "/mizan")
    lines = page.evaluate("() => new Set([...document.querySelectorAll('nav.tabs a')].map((a) => Math.round(a.getBoundingClientRect().top))).size")
    ctx.close()
    print(f"\nthe bar at 360 x 740: {lines} lines")
    assert lines <= 2
    short = {k: [b for b in v if b[1] < 40] for k, v in seen.items()}
    least = min(h for v in seen.values() for _, h in v)
    print(f"\n390x844: {sum(len(v) for v in seen.values())} buttons and bar links on 6 views, shortest {least} px; "
          f"under 40: {short}")
    assert not any(short.values()), short
