"""Final order 69: the Mizan icon (bar and browser tab), the Evidence tab title, and the plain address landing on
/mizan. GET / answers 303 to /mizan (Iyas, 2026-12-04, stop 1); /customer serves the Customer page; the icon is served
byte for byte at /static/mizan-icon.svg and /favicon.ico; every page carries the icon link in its head and the icon
inside the bar's tabs-name link; the Customer link in every bar is /customer. The app is reached in process through
its own ASGI entry (order 25a's small client). No model call, no spend. SYNTHETIC operator and customers."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

import test_server_25a as t25
from onyx import server

ROOT = Path(__file__).resolve().parents[1]
ICON = ROOT / "onyx" / "pages" / "mizan-icon.svg"
ICON_SHA = "9f73dc22014b8a508d5864487f1a46ad9abf1de92a585a7dd278e82f408aed76"
HEAD_LINK = '<link rel="icon" type="image/svg+xml" href="/static/mizan-icon.svg">'
BAR_NAME = re.compile(r'^<a class="tabs-name" href="/mizan"(?: aria-current="page")?>Mizan</a>$')
PAGES = ["/customer", "/staff", "/adviser", "/mizan", "/judges/"]


def _client(tmp_path):
    return t25.Client(t25._app(tmp_path))


def test_1_the_plain_address_lands_on_mizan_with_303(tmp_path):
    c = _client(tmp_path)
    r = c("GET", "/")
    assert r.status == 303, r.status
    assert r.headers["location"] == "/mizan" and r.body == b""
    assert c("GET", "/judges").status == 301  # the other fixed redirect keeps its code
    print(f"\nGET / -> {r.status} Location {r.headers['location']}; GET /judges -> 301")


def test_2_the_redirect_comes_after_the_door(tmp_path):
    import test_site_passcode_41 as t41
    c = t25.Client(t41._app(tmp_path))
    shut = c("GET", "/")
    assert shut.status == 401 and "location" not in shut.headers
    opened = c("GET", "/", headers=[t41._basic(t41.SITE)])
    assert opened.status == 303 and opened.headers["location"] == "/mizan"
    print(f"\nGET / with no site passcode: {shut.status}, no Location; with it: {opened.status} to /mizan")


def test_3_customer_serves_the_customer_page(tmp_path):
    r = _client(tmp_path)("GET", "/customer")
    assert r.status == 200
    assert r.headers["content-type"] == "text/html; charset=utf-8"
    assert r.body == (ROOT / "onyx" / "pages" / "customer.html").read_bytes()
    assert "/" not in server.STATIC
    print(f"\nGET /customer 200, {len(r.body)} bytes, the file customer.html")


@pytest.mark.parametrize("path", ["/static/mizan-icon.svg", "/favicon.ico"])
def test_4_the_icon_is_served_byte_for_byte(tmp_path, path):
    import hashlib
    r = _client(tmp_path)("GET", path)
    assert r.status == 200 and r.headers["content-type"] == "image/svg+xml"
    assert r.body == ICON.read_bytes()
    assert hashlib.sha256(r.body).hexdigest() == ICON_SHA
    print(f"\nGET {path} 200 image/svg+xml, sha256 {ICON_SHA[:12]}...")


@pytest.mark.parametrize("path", PAGES)
def test_5_each_page_has_the_icon_in_head_only_and_the_customer_link(tmp_path, path):
    r = _client(tmp_path)("GET", path)
    assert r.status == 200
    page = r.text
    head = page.split("</head>", 1)[0]
    assert head.count(HEAD_LINK) == 1
    bar = re.search(r'<nav class="tabs" dir="ltr">(.*?)</nav>', page, flags=re.S).group(1)
    name = re.search(r'<a class="tabs-name"[^>]*>(.*?)</a>', bar, flags=re.S).group(0)
    # Iyas's look, 2026-12-04: the icon belongs only in the browser tab, never in the bar
    assert BAR_NAME.match(name), name
    assert "<img" not in bar and "tabs-icon" not in page
    customer = re.findall(r'<a href="([^"]*)"(?: aria-current="page")?>Customer</a>', bar)
    assert customer == ["/customer"]
    assert 'href="/"' not in page
    print(f"\n{path}: icon link in head, plain Mizan in the bar, Customer -> /customer")


@pytest.mark.parametrize("sheet", ["onyx/pages/page.css", "docs/judges/judges.css", "scripts/build_judges_42.py"])
def test_6_no_bar_icon_rule_and_the_phone_gap_is_back(sheet):
    # Iyas's look, 2026-12-04: the bar icon's rule goes, and the phone tab gap returns to 0.9rem
    text = (ROOT / sheet).read_text(encoding="utf-8")
    assert "tabs-icon" not in text
    assert "  .tabs { padding: 0 0.75rem; column-gap: 0.9rem; align-items: stretch; }" in text
    assert "column-gap: 0.6rem" not in text


def test_7_the_judges_page_tab_title_is_evidence(tmp_path):
    page = _client(tmp_path)("GET", "/judges/").text
    assert re.findall(r"<title>(.*?)</title>", page) == ["Evidence"]
    assert "For the judges</title>" not in (ROOT / "scripts" / "build_judges_42.py").read_text(encoding="utf-8")
