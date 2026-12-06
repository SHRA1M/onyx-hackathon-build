"""Final order 77: the adviser's answer drawn through the gate. On /mizan, in both drawings, the staff ask the adviser
(one head, at the adviser), the adviser's answer goes down to the gate, and the gate sends the checked answer to the
staff; step 2 says the gate checks the answer. On the Evidence page map the arrow between the adviser and the staff
page is "asks", one head, and a new arrow "the checked answer" runs from the gates to the staff page. No model call,
no spend. SYNTHETIC operator and customers."""

from __future__ import annotations

import html
import re
from pathlib import Path

import test_server_25a as t25

ROOT = Path(__file__).resolve().parents[1]
STEP_2 = ("Sahab's staff ask Mizan's adviser what a rule or a letter requires. The adviser answers only from law texts "
          "that were checked against their source, and shows the clause it used. Mizan's gate checks the answer before "
          "the staff member relies on it.")
# Each drawing's three adviser arrows, as (x1, y1, x2, y2) of their first and last points: (a) staff to the adviser,
# (b) the adviser down to the gate band, (c) the gate band up to the compliance staff.
WIDE = {"a": (380, 140, 552, 140), "b": (660, 172, 660, 206), "c": (430, 214, 374, 160)}
TALL = {"a": (276, 298, 188, 298), "b": (115, 334, 115, 376), "c": (228, 384, 278, 330)}


def _svgs(tmp_path):
    r = t25.Client(t25._app(tmp_path))("GET", "/mizan")
    assert r.status == 200, r.status
    svgs = re.findall(r"<svg .*?</svg>", r.text, flags=re.S)
    assert len(svgs) == 2
    return r.text, svgs


def _ends(el: str) -> tuple[int, ...]:
    if el.startswith("<line"):
        return tuple(int(re.search(rf'{k}="(-?\d+)"', el).group(1)) for k in ("x1", "y1", "x2", "y2"))
    nums = [int(n) for n in re.findall(r"-?\d+", re.search(r'd="([^"]+)"', el).group(1))]
    # an M x y V y H x path: the first point, then the last x and y the path sets
    d = re.search(r'd="([^"]+)"', el).group(1)
    x, y = nums[0], nums[1]
    for cmd, val in re.findall(r"([VH])\s*(-?\d+)", d):
        x, y = (int(val), y) if cmd == "H" else (x, int(val))
    return nums[0], nums[1], x, y


def _label(svg: str) -> list[str]:
    return [html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t)).strip())
            for t in re.findall(r"<text[^>]*>(.*?)</text>", svg, flags=re.S)]


def test_1_no_two_headed_arrow_and_the_three_adviser_arrows(tmp_path):
    _, svgs = _svgs(tmp_path)
    for svg, want, head in zip(svgs, (WIDE, TALL), ("#mz-head", "#mz-tall-head")):
        arrows = re.findall(r'<(?:line|path) class="mz-arrow[^"]*"[^>]*/>', svg)
        both = [a for a in arrows if "marker-start" in a and "marker-end" in a]
        assert not both, both
        assert not any("marker-start" in a for a in arrows)
        ends = {_ends(a): a for a in arrows}
        for k, e in want.items():
            assert e in ends, (k, e, list(ends))
            assert f'marker-end="url({head})"' in ends[e], ends[e]
        print(f"\n{head}: {len(arrows)} arrows, none two-headed; (a) {want['a']}, (b) {want['b']}, (c) {want['c']}")


def test_2_the_label_checked_answer_in_each_drawing(tmp_path):
    _, svgs = _svgs(tmp_path)
    for svg in svgs:
        assert _label(svg).count("checked answer") == 1, _label(svg)
    print("\n'checked answer' once in each of the two drawings")


def test_3_step_2_gains_the_sentence(tmp_path):
    page, _ = _svgs(tmp_path)
    steps = re.search(r'<ol id="mz-steps"[^>]*>(.*?)</ol>', page, flags=re.S).group(1)
    items = [html.unescape(re.sub(r"<[^>]+>", "", li)).strip() for li in re.findall(r"<li>(.*?)</li>", steps, re.S)]
    assert items[1] == STEP_2
    print(f"\nstep 2: {items[1]}")


def test_4_the_evidence_map(tmp_path):
    data = (ROOT / "docs" / "judges" / "data.js").read_text(encoding="utf-8")
    assert "asks / answers" not in data
    assert ">the checked answer<" in data and ">asks<" in data
    gen = (ROOT / "scripts" / "build_judges_42.py").read_text(encoding="utf-8")
    assert "asks / answers" not in gen and 'marker-start="url(#ar)"' not in gen
    print("\ndata.js: 'asks / answers' gone, 'asks' and 'the checked answer' there; no two-headed arrow in the generator")
