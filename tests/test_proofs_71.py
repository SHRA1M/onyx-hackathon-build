"""Final order 71: one "Policy gaps and foreign rules" section, every proof one click away, the replay served at
/replay/. Mock only, no model call, no spend. SYNTHETIC operator, subscribers and numbers. The passcodes are made for
the tests. The browser test uses the walk scripts' Chromium and skips when it is not on this machine."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

import test_judges_42 as t42
import test_server_25a as t25
import test_site_passcode_41 as t41
from onyx import replay_viewer, server

REPO = Path(__file__).resolve().parent.parent
SERVED = REPO / "docs" / "replay" / "served"
PAGE = t42.PAGE
W71 = t42.W71
REPLAY = {"/replay/": ("index.html", "text/html; charset=utf-8"),
          "/replay/replay.css": ("replay.css", "text/css; charset=utf-8"),
          "/replay/replay.js": ("replay.js", "text/javascript; charset=utf-8")}
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def _walk(x):
    """Every dict on the page, at any depth."""
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from _walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from _walk(v)


def _strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)


def _targets() -> list[str]:
    out = [d["url"] for d in _walk(PAGE["sections"]) if "url" in d and "text" in d and d["url"]]
    return out + [d["href"] for d in _walk(PAGE["sections"]) if d.get("t") == "link"]


def _codes() -> list[dict]:
    return [d["code"] for d in _walk(PAGE["sections"]) if isinstance(d.get("code"), dict)]


# --- 1: the three entries, the redirect, the door ---------------------------------------------------------------

def test_1_the_replay_is_served_with_its_types_and_every_security_header(tmp_path):
    c = t25.Client(t25._app(tmp_path))
    for path, (name, ctype) in REPLAY.items():
        r = c("GET", path)
        assert r.status == 200 and r.headers["content-type"] == ctype, path
        assert r.body == (SERVED / name).read_bytes(), path
        for header, value in t25.HEADERS.items():
            assert value in r.headers.get(header, ""), (path, header)
        assert r.headers["content-security-policy"] == dict(server.SECURITY_HEADERS)["content-security-policy"]
    r = c("GET", "/replay")
    assert r.status == 301 and r.headers["location"] == "/replay/"
    print(f"\n/replay/: {len((SERVED / 'index.html').read_bytes())} bytes; "
          f"csp: {r.headers['content-security-policy']}")


def test_1_with_a_site_passcode_each_answers_401_without_the_door(tmp_path):
    c = t25.Client(t41._app(tmp_path))
    for path in [*REPLAY, "/replay"]:
        assert c("GET", path).status == 401, path


# --- 2: the served page runs under the header as it is ------------------------------------------------------------

def test_2_the_served_page_has_no_inline_style_script_or_handler():
    html = (SERVED / "index.html").read_text(encoding="utf-8")
    assert "<style" not in html and 'style="' not in html
    assert re.findall(r"<script[^>]*>", html) == ['<script src="replay.js">']
    assert not re.search(r"\son[a-z]+\s*=", html)
    assert '<link rel="stylesheet" href="replay.css">' in html and 'id="events"' not in html
    assert ".md\"" not in html and "verify.html" not in html and "../" not in html
    assert (SERVED / "replay.js").read_text(encoding="utf-8") == replay_viewer.SERVED_JS  # final order 74: its own
    assert (SERVED / "replay.css").read_text(encoding="utf-8") == (replay_viewer.CSS + replay_viewer.CHAT_CSS
                                                                   + replay_viewer.SERVED_CSS)
    for bad in ("url(", "@import", "fetch(", "innerHTML", "eval("):
        assert bad not in (replay_viewer.SERVED_JS + replay_viewer.CSS + replay_viewer.CHAT_CSS
                           + replay_viewer.SERVED_CSS), bad
    assert "var sid = null" in replay_viewer.SERVED_JS and "SECS = 15" in replay_viewer.SERVED_JS


def test_2_the_served_copy_is_what_the_viewer_writes():
    for name, text in replay_viewer.render_served().items():
        assert (SERVED / name).read_text(encoding="utf-8") == text, name


# --- 3 --------------------------------------------------------------------------------------------------------------

def test_3_the_runs_link_is_the_served_replay():
    assert server.RUNS_LINK == "/replay/"


# --- 4: every target opens something ------------------------------------------------------------------------------

def _steps_in_served() -> dict[str, int]:
    html = (SERVED / "index.html").read_text(encoding="utf-8")
    out = {}
    for sid, body in re.findall(r'<div class="run" data-sid="([^"]+)" data-lang="en"[^>]*>(.*?)(?=<div class="run"|</section>)',
                                html, re.S):
        out[sid] = len(re.findall(r'<article class="step"', body))
    for sid in re.findall(r'<section class="(?:scenario|whatif)" data-sid="([^"]+)"', html):
        out.setdefault(sid, 0)
    return out


def test_4_every_target_names_a_story_and_step_an_id_or_a_served_page():
    steps = _steps_in_served()
    ids = {s["id"] for s in PAGE["sections"]} | set(PAGE["anchors"])
    ids |= {f"fold-{s['id']}-{n}" for s in PAGE["sections"] for n in range(len(s["folds"]))}
    targets = _targets()
    assert len(targets) >= 60
    for url in targets:
        if url.startswith("/replay/#"):
            m = re.fullmatch(r"/replay/#(.+?)(?:-(\d+))?", url)
            sid, n = (m.group(1), m.group(2)) if m.group(1) in steps else (url[len("/replay/#"):], None)
            assert sid in steps, url
            assert n is None or 1 <= int(n) <= steps[sid], url
        elif url.startswith("#"):
            assert url[1:] in ids, url
        elif url.startswith("/"):
            assert url in server.STATIC, url
        else:
            assert url.startswith("https://"), url
    rows = {d["gap"]["id"] for d in _walk(PAGE["sections"]) if isinstance(d.get("gap"), dict)}
    assert set(PAGE["anchors"]) == rows and len(rows) == 17


# --- 5: the words -------------------------------------------------------------------------------------------------

def test_5_every_text_of_the_order_is_on_the_page_and_the_old_ones_are_gone():
    text = "\n".join(_strings(PAGE["sections"]))
    links = {(d["text"], d["url"]) for d in _walk(PAGE["sections"]) if "url" in d and "text" in d}
    links |= {(d["text"], d["href"]) for d in _walk(PAGE["sections"]) if d.get("t") == "link"}
    for key, words in W71.items():
        for piece in words.split(" | "):
            plain = LINK.sub(lambda m: m.group(1), piece)
            assert plain in text, key
            for w, url in LINK.findall(piece):
                assert (w, url) in links or url.startswith("#fold:"), (key, w, url)
    for gone in (t42.W68["P1"], t42.W68["P2"], t42.W68["P3"], t42.W67["W43"], t42.W70["W42"]):
        assert gone not in text, gone[:60]
    new = [W71[k] for k in W71 if k[0] in "GFH" or k.split(":")[0] in ("miss", "who", "where")]
    assert [w for w in new if re.search(r"\btexts?\b", w, re.I)] == []
    print(f"\n{len(W71)} texts of the order on the page; 5 old lines gone")


# --- 6: the code buttons ------------------------------------------------------------------------------------------

def test_6_every_code_buttons_lines_equal_the_files_lines():
    codes = _codes()
    assert len(codes) >= 10
    for c in codes:
        lines = (REPO / c["path"]).read_text(encoding="utf-8").splitlines()
        assert c["lines"], c["path"]
        for n, line in c["lines"]:
            assert lines[n - 1] == line, (c["path"], n)
        if c["line"]:
            assert any(n == c["line"] for n, _ in c["lines"]), c["path"]
    print(f"\n{len(codes)} code buttons: " + ", ".join(f"{c['path']}:{c['line'] or 1}" for c in codes))


# --- the browser: one link of each kind, both screens -----------------------------------------------------------

try:  # the browser test needs Playwright (run with uv's --with playwright); tests 1 to 6 do not
    import test_fit_screens_65 as fit
    base, browser = fit.base, fit.browser
except pytest.skip.Exception:
    fit = None

    @pytest.fixture
    def base():
        pytest.skip("Playwright is not installed in this environment")

    browser = base


def _errors(page, seen: list[str] | None = None) -> list[str]:
    seen = [] if seen is None else seen
    page.on("console", lambda m: seen.append(m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: seen.append(str(e)))
    return seen


def _open_fold(page, name):
    page.locator(".fold-btn", has_text=name).first.click()


@pytest.mark.parametrize("width,height", [(1920, 1080), (390, 844)])
def test_7_one_link_of_each_kind_shows_its_target(browser, base, width, height):
    ctx, page = fit._page(browser, base, width, height, touch=width < 500)
    seen = _errors(page)
    page.goto("/judges/#gaps", wait_until="networkidle")
    # a "more" button
    _open_fold(page, W71["G0"])
    more = page.locator(".more-btn", has_text=W71["G3"])
    more.click()
    assert more.get_attribute("aria-expanded") == "true"
    assert page.locator(f"#{more.get_attribute('aria-controls')}").is_visible()
    # a code button
    _open_fold(page, W71["H0"])
    code = page.locator("button.code-btn").first
    code.click()
    box = page.locator(f"#{code.get_attribute('aria-controls')}")
    assert box.is_visible() and box.locator("pre").inner_text().strip()
    # a fold on the page
    page.get_by_role("link", name='Section "Error scenarios", the table "Unseen stories"').click()
    page.wait_for_function("location.hash === '#fold-errors-0'")
    assert page.locator("#fold-errors-0").is_visible()
    assert page.locator("h2").first.inner_text() == "Error scenarios"
    # a gap row from the replay's own link (/judges/#gap-1)
    page.goto("/judges/#gap-1", wait_until="networkidle")
    assert page.locator("#gap-1").is_visible()
    # a replay step, in a new tab; Prev and Next under the security header
    page.goto("/judges/#gaps", wait_until="networkidle")
    _open_fold(page, W71["G0"])
    with ctx.expect_page() as new:
        page.locator("#gap-1 a", has_text="Test story S2, step 3").click()
    replay = new.value
    _errors(replay, seen)
    replay.wait_for_load_state("networkidle")
    assert replay.url.endswith("/replay/#S2-3")
    on = replay.locator('.run.on[data-sid="S2"] .step.on')
    assert on.get_attribute("data-n") == "3" and on.is_visible()
    top = replay.evaluate("document.querySelector('.run.on .step.on').getBoundingClientRect().top")
    head = replay.evaluate("getComputedStyle(document.querySelector('header')).position === 'sticky' ? "
                           "document.querySelector('header').offsetHeight : 0")
    assert head < height / 2 and head - 1 <= top < height / 2 + head, (head, top)  # the step shows under the header
    replay.locator("#next").click()
    assert replay.locator('.run.on[data-sid="S2"] .step.on').get_attribute("data-n") == "4"
    replay.locator("#prev").click()
    replay.locator("#prev").click()
    assert replay.locator('.run.on[data-sid="S2"] .step.on').get_attribute("data-n") == "2"
    # the AI-off part steps, and the first lines of a run name the model
    replay.goto(base + "/replay/#model-down-S2", wait_until="networkidle")
    md = replay.locator('.run.on[data-sid="model-down-S2"] .step.on')
    first = md.get_attribute("data-n")
    replay.locator("#next").click()
    assert int(replay.locator('.run.on[data-sid="model-down-S2"] .step.on').get_attribute("data-n")) == int(first) + 1
    replay.goto(base + "/replay/#S1", wait_until="networkidle")
    # final order 80: order 74 moved these lines into the closed fold "About this run"; open it as a reader would
    replay.locator('.scenario.on details.about > summary').click()
    assert re.search(r"model \S+", replay.locator('.run-tech.on[data-sid="S1"]').inner_text())
    sideways = replay.evaluate(fit.SIDEWAYS)
    ctx.close()
    print(f"\n{width}x{height}: more, code, fold, gap row, replay S2-3 Prev/Next, model-down Next: shown; replay "
          f"sideways {sideways} px; console errors and warnings: {len(seen)}")
    assert seen == [] and sideways == 0
