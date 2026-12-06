"""Final order 62 (as changed by 62b): the page /mizan, "Mizan inside a telecom operator". Its security header, no
style on an element and no inline script, the order's words exactly, the drawing's labels, and its own bar (Mizan,
Customer, Staff, Adviser desk, Evidence; Mizan marked). The bar on the other four pages is checked in the bar phase.
The app is reached in process through its own ASGI entry (order 25a's small client). No model call, no spend.
SYNTHETIC operator and customers."""

from __future__ import annotations

import html
import re

import test_server_25a as t25
from onyx import server

PATH = "/mizan"
HEADING = "Mizan inside a telecom operator"
LEAD = ("Sahab Telecom is a made-up telecom operator in the UAE. This page shows where Mizan sits inside it. Mizan is "
        "not the AI agents. Mizan is the layer every AI agent must pass before it acts.")
STEPS = [
    "The TDRA writes the rules and sends operators its letters: regulations, directions, and customer disputes that "
    "must be answered within 3 business days.",
    "Sahab's staff ask Mizan's adviser what a rule or a letter requires. The adviser answers only from law texts that "
    "were checked against their source, and shows the clause it used. Mizan's gate checks the answer before the staff "
    "member relies on it.",  # final order 77
    "A customer chats with Sahab's AI in the app, in Arabic or in English.",
    "Before any step reaches the customer, Mizan's gate checks it against the law. The step is allowed, held for a "
    "person to decide, or blocked. The gate is plain code, not AI.",
    "Every message, step and decision is written to a sealed log, so Sahab can show afterwards what happened and why.",
]
GAINS = ("What Sahab gains", [
    "The rule is applied before the customer sees a mistake, not after a complaint.",
    "Staff get the clause itself, not a guess: each answer names the law it comes from.",
    "When the regulator asks what happened, the answer is already written.",
    "What one mistake can cost: a marketing call to a number on the Do Not Call Registry carries a fine from AED "
    "50,000 (Cabinet Resolution 57/2024).",
])
BUILT = ("What is built today, and what is not", [
    "Built and running: the gate, the adviser, the log, and one customer care agent in the app chat.",
    "Not built: agents for other work (billing, disputes, claims) and other channels (email, the call centre). Each "
    "would pass the same gate.",
    "Not linked: Mizan has no live link to the TDRA or any other government system. Sahab's staff carry the letters "
    "in and the answers out.",
    "Everything here runs on made-up customers and a made-up operator. The law texts are real.",
])
LAST = 'The measurements behind this page are under <a href="/judges/">Evidence</a>.'
# The drawing's labels (order 62, step 3), each a line of text in the SVG; a label the order wraps is split in two.
LABELS = ["TDRA", "the telecom", "regulator", "regulations,", "letters, disputes", "Sahab Telecom (made up)",
          "Compliance staff", "Adviser AI", "Mizan: the gate. Plain code written from UAE law.",
          "Allow, hold for a person, or block.", "Care AI", "Staff on shift", "Sealed log: every step, in order",
          "Customers", "the app chat,", "Arabic or English", "held", "released or answered", "1", "2", "3", "4", "4",
          "5", "checked answer"]  # final order 66: "released or answered", the return arrow; 77: "checked answer"
BAR = [("/mizan", "Mizan"), ("/customer", "Customer"), ("/staff", "Staff"), ("/adviser", "Adviser desk"),
       ("/replay/", "Test runs"), ("/judges/", "Evidence")]  # final order 78: "Test runs"


def _page(tmp_path):
    r = t25.Client(t25._app(tmp_path))("GET", PATH)
    assert r.status == 200, r.status
    return r


def _items(block: str) -> list[str]:
    return [html.unescape(re.sub(r"\s+", " ", i).strip()) for i in re.findall(r"<li>(.*?)</li>", block, flags=re.S)]


def test_1_mizan_is_served_with_the_site_security_header(tmp_path):
    r = _page(tmp_path)  # a fresh visitor: no staff sign-in
    assert r.headers["content-type"] == "text/html; charset=utf-8"
    for name, value in server.SECURITY_HEADERS:
        assert r.headers[name] == value, name
    assert server.STATIC[PATH] == ("mizan.html", "text/html; charset=utf-8")
    print(f"\nGET /mizan 200, the site's {len(server.SECURITY_HEADERS)} security headers unchanged: "
          f"{r.headers['content-security-policy']}")


def test_2_no_style_on_an_element_and_no_script(tmp_path):
    page = _page(tmp_path).text
    assert 'style="' not in page and "<style" not in page
    assert "<script" not in page
    assert not re.search(r"\son[a-z]+\s*=", page)  # no inline handler either
    # Iyas's look, 2026-12-04: the icon is in the browser tab only, so the page has no image again
    assert "<img" not in page and "<image" not in page  # no photo, no picture file
    # only the arrowheads, in page; final order 65: the phone's upright drawing has its own two
    assert set(re.findall(r"url\(([^)]*)\)", page)) == {"#mz-head", "#mz-head-hold", "#mz-tall-head",
                                                        "#mz-tall-head-hold"}
    print("\nno style=, no <style>, no <script>, no on...= handler, no image on /mizan")


def test_3_the_order_words_exactly(tmp_path):
    page = _page(tmp_path).text
    assert "<title>" + HEADING + "</title>" in page
    assert re.findall(r"<h1[^>]*>(.*?)</h1>", page) == [HEADING]
    assert re.search(r'<p class="mz-lead">(.*?)</p>', page).group(1) == LEAD
    steps = re.search(r'<ol id="mz-steps"[^>]*>(.*?)</ol>', page, flags=re.S).group(1)
    assert _items(steps) == STEPS
    assert re.findall(r"<h2>(.*?)</h2>", page) == [GAINS[0], BUILT[0]]
    lists = re.findall(r'<ul class="mz-list">(.*?)</ul>', page, flags=re.S)
    assert [_items(u) for u in lists] == [GAINS[1], BUILT[1]]
    assert re.search(r'<p class="mz-last">(.*?)</p>', page).group(1) == LAST
    # top to bottom: heading, lead, drawing, the five sentences, the two lists, the last line
    marks = ["<h1", 'class="mz-lead"', "<svg", 'id="mz-steps"', GAINS[0], BUILT[0], 'class="mz-last"']
    assert [page.index(m) for m in marks] == sorted(page.index(m) for m in marks)
    print(f"\nheading, lead, {len(STEPS)} sentences, lists of {len(GAINS[1])} and {len(BUILT[1])}, last line: "
          "word for word, in the order's order")


def test_4_the_drawing_and_no_figure_beyond_the_four(tmp_path):
    # final order 65: two drawings, the wide one and the phone's upright one, each with the same 25 labels (66, 77)
    page = _page(tmp_path).text
    assert page.count("<svg") == 2
    svgs = re.findall(r"<svg .*?</svg>", page, flags=re.S)
    assert 'viewBox="0 0 1100 ' in svgs[0] and 'viewBox="0 0 410 ' in svgs[1] and 'class="mz-draw mz-tall"' in svgs[1]
    words = page
    for svg in svgs:
        assert 'role="img"' in svg
        texts = [html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t)).strip())
                 for t in re.findall(r"<text[^>]*>(.*?)</text>", svg, flags=re.S)]  # a label may wrap in tspans
        assert sorted(texts) == sorted(LABELS)
        assert svg.count('class="mz-num"') == 6  # five arrows; arrow 4 has two legs, each marked
        words = words.replace(svg, "")
    # the visible words outside the drawings carry only the order's figures: 3 business days, AED 50,000, 57/2024
    words = re.sub(r"<[^>]+>", " ", words)
    assert sorted(set(re.findall(r"\d[\d,/]*", words))) == ["3", "50,000", "57/2024"]
    print(f"\ntwo drawings, each {len(texts)} labels as the order names them; figures on the page: 3, 50,000, 57/2024")


def test_5_its_own_bar(tmp_path):
    page = _page(tmp_path).text
    bar = re.search(r'<nav class="tabs" dir="ltr">.*?</nav>', page).group(0)
    assert re.search(r"<body[^>]*>\n" + re.escape(bar), page)  # the first thing in the page
    assert re.findall(r'<a [^>]*href="([^"]+)"', bar) == [h for h, _ in BAR]
    assert re.findall(r">([^<]+)</a>", bar) == [t for _, t in BAR]
    assert re.findall(r'<a [^>]*href="([^"]+)"[^>]*aria-current="page"', bar) == ["/mizan"]
    assert '<a class="tabs-name" href="/mizan" aria-current="page">Mizan</a>' in bar  # the name keeps its look, no icon
    print("\n/mizan bar: " + ", ".join(t for _, t in BAR) + "; Mizan marked aria-current=page")


def test_6_the_bar_on_all_five_pages(tmp_path):
    c = t25.Client(t25._app(tmp_path))
    bars = {}
    for href, _ in BAR:
        r = c("GET", href)
        assert r.status == 200, (href, r.status)
        found = re.findall(r'<nav class="tabs"[^>]*>.*?</nav>', r.text, flags=re.S)
        assert len(found) == 1, href
        bar = found[0]
        assert re.findall(r'<a [^>]*href="([^"]+)"', bar) == [h for h, _ in BAR], href
        assert re.findall(r">([^<]+)</a>", bar) == [t for _, t in BAR], href
        assert re.findall(r'<a [^>]*href="([^"]+)"[^>]*aria-current="page"', bar) == [href], href
        assert ">Judges<" not in bar, href  # the last tab is "Evidence"; its address stays /judges/
        bars[href] = bar.replace(' aria-current="page"', "")
    assert len(set(bars.values())) == 1  # the same bar on the five pages, only the marked tab differs
    print("\n5 pages carry one bar (" + ", ".join(t for _, t in BAR) + "), each with its own tab marked")


def test_7_the_return_arrow_from_staff_back_to_the_gate(tmp_path):
    # final order 66: in each drawing two hold arrows, "held" down to the person and one back up to the gate, and one
    # label "released or answered" in the hold colour
    page = _page(tmp_path).text
    svgs = re.findall(r"<svg .*?</svg>", page, flags=re.S)
    assert len(svgs) == 2
    for svg, head in zip(svgs, ("#mz-head-hold", "#mz-tall-head-hold")):
        holds = re.findall(r'<(?:line|path)\s+class="mz-arrow mz-hold"[^>]*>', svg)
        assert len(holds) == 2 and all(f'marker-end="url({head})"' in a for a in holds), holds
        labels = [html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t)).strip())
                  for t in re.findall(r'<text class="mz-hold-text"[^>]*>(.*?)</text>', svg, flags=re.S)]
        assert labels.count("released or answered") == 1 and sorted(labels) == ["held", "released or answered"]
    print("\ntwo drawings, each: 2 hold arrows with the hold arrowhead, 1 label 'released or answered' (mz-hold-text)")
