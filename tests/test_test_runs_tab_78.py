"""Final order 78: a "Test runs" tab on every page's bar, leading to /replay/, and the same bar on /replay/ so there is
a way back. Mock only, no model call, no spend. SYNTHETIC operator, subscribers and numbers. The passcodes are made for
the tests. The browser tests use the walk scripts' Chromium and skip when it is not on this machine."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

import test_server_25a as t25
import test_site_passcode_41 as t41
from onyx import replay_viewer, server

REPO = Path(__file__).resolve().parent.parent
SERVED = REPO / "docs" / "replay" / "served"
# the order's bar, left to right (step 1)
BAR = [("/mizan", "Mizan"), ("/customer", "Customer"), ("/staff", "Staff"), ("/adviser", "Adviser desk"),
       ("/replay/", "Test runs"), ("/judges/", "Evidence")]
PAGES = [h for h, _ in BAR]  # the five pages and /replay/
NAV = re.compile(r'<nav class="tabs"[^>]*>.*?</nav>', flags=re.S)


def _bars(text: str) -> list[str]:
    return NAV.findall(text)


# --- a: one bar, six links in order, on the five pages and /replay/ ----------------------------------------------

def test_a_each_page_and_the_replay_carry_one_bar_with_the_six_links(tmp_path):
    c = t25.Client(t25._app(tmp_path))
    bars = {}
    for href in PAGES:
        r = c("GET", href)
        assert r.status == 200, (href, r.status)
        found = _bars(r.text)
        assert len(found) == 1, href
        bar = found[0]
        assert re.search(r"<body[^>]*>\n" + re.escape(bar), r.text), href  # the first thing in the page
        assert re.findall(r'<a [^>]*href="([^"]+)"', bar) == PAGES, href
        assert re.findall(r">([^<]+)</a>", bar) == [t for _, t in BAR], href
        assert 'dir="ltr"' in bar and "<img" not in bar and "data-text" not in bar, href  # English, left to right
        bars[href] = bar.replace(' aria-current="page"', "")
    assert len(set(bars.values())) == 1  # the same markup everywhere, only the open mark differs
    print("\n" + "\n".join(f"{h}: {_bars(c('GET', h).text)[0]}" for h in PAGES))


def test_a_the_label_is_exactly_test_runs_and_the_offline_page_has_no_bar():
    assert ">Test runs</a>" in replay_viewer.SITE_BAR and replay_viewer.SITE_BAR.count("<a ") == 6
    offline = (REPO / "docs" / "replay" / "index.html").read_text(encoding="utf-8")
    assert 'class="tabs"' not in offline and "Test runs" not in offline


# --- b: on /replay/ the "Test runs" link is the one marked open --------------------------------------------------

def test_b_on_the_replay_test_runs_is_marked_open(tmp_path):
    c = t25.Client(t25._app(tmp_path))
    for href in PAGES:
        bar = _bars(c("GET", href).text)[0]
        assert re.findall(r'<a [^>]*href="([^"]+)"[^>]*aria-current="page"', bar) == [href], href
    bar = _bars((SERVED / "index.html").read_text(encoding="utf-8"))[0]
    assert '<a href="/replay/" aria-current="page">Test runs</a>' in bar
    assert bar.count("aria-current") == 1


# --- c: the bar's rules in replay.css are page.css's -------------------------------------------------------------

def test_c_the_bar_rules_in_replay_css_equal_page_css():
    css = (server.PAGES / "page.css").read_text(encoding="utf-8")
    rules = re.search(r"\n(\.tabs \{.*?\n\.tabs a:focus-visible \{[^}]*\}\n)", css, flags=re.S).group(1)
    served = (SERVED / "replay.css").read_text(encoding="utf-8")
    assert served.count(rules) == 1
    assert replay_viewer.TABS_CSS == rules
    print(f"\nreplay.css holds page.css's {rules.count('{')} bar rules word for word")


# --- d: /replay/ still answers 401 without the door ---------------------------------------------------------------

def test_d_the_replay_answers_401_without_the_door(tmp_path):
    c = t25.Client(t41._app(tmp_path))
    for path in ("/replay/", "/replay/replay.css", "/replay/replay.js", "/replay"):
        assert c("GET", path).status == 401, path


# --- e, and the phone width: in a browser -------------------------------------------------------------------------

try:  # the browser tests need Playwright (run with uv's --with playwright); the tests above do not
    import test_fit_screens_65 as fit
    base, browser = fit.base, fit.browser
except pytest.skip.Exception:
    fit = None

    @pytest.fixture
    def base():
        pytest.skip("Playwright is not installed in this environment")

    browser = base


def _errors(page) -> list[str]:
    seen: list[str] = []
    page.on("console", lambda m: seen.append(m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: seen.append(str(e)))
    return seen


@pytest.mark.parametrize("sid", ["S5", "S3"])
def test_e_a_story_address_still_opens_its_story_under_the_bar(browser, base, sid):
    ctx, page = fit._page(browser, base, 1280, 800)
    seen = _errors(page)
    page.goto(f"/replay/#{sid}", wait_until="networkidle")
    assert page.locator(f'.run.on[data-sid="{sid}"]').is_visible()
    assert "story-open" in (page.locator("body").get_attribute("class") or "")
    tabs = page.locator("nav.tabs")
    assert tabs.count() == 1 and tabs.is_visible()
    assert tabs.locator('a[aria-current="page"]').inner_text() == "Test runs"
    assert not seen, seen
    ctx.close()


@pytest.mark.parametrize("width,height", [(1280, 800), (1920, 1080)])
def test_e_a_story_still_fills_the_window_under_the_bar(browser, base, width, height):
    """Order 74 F: with every fold closed a story fits the window; with the bar above, it fits what is left."""
    ctx, page = fit._page(browser, base, width, height)
    for sid in ("S1", "S2", "S3", "S4", "S5"):
        page.goto(f"/replay/#{sid}", wait_until="networkidle")
        page.reload(wait_until="networkidle")
        assert page.evaluate("() => document.documentElement.scrollHeight - innerHeight") == 0, sid
        assert page.locator("#stepnav").is_visible(), sid
    ctx.close()


@pytest.mark.parametrize("path", PAGES)
def test_phone_360_the_bar_fits_with_no_sideways_scroll(browser, base, path):
    ctx, page = fit._page(browser, base, 360, 740, touch=True)
    page.goto(path, wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    assert page.evaluate(fit.SIDEWAYS) == 0, path
    links = page.locator("nav.tabs a")
    assert links.count() == 6
    right = page.evaluate("() => Math.max(...[...document.querySelectorAll('nav.tabs a')]"
                          ".map(a => a.getBoundingClientRect().right))")
    assert right <= 360, (path, right)
    if path == "/replay/":  # the replay's root is 16 px; its bar takes the site pages' size, 0.9rem of a 20 px root
        size = page.evaluate("() => getComputedStyle(document.querySelector('nav.tabs a')).fontSize")
        assert size == "18px", size
    ctx.close()
