"""Final order 57: the staff page and the adviser desk use the whole window. Page only: the adviser desk shows two new
lines and keeps its "Customer file" box in the page, out of sight; a desk chat still starts on the box's untouched
account through the same route; the link lines under the banner are gone; a case tile is led by a bold line built from
the account card's name key. The real server (onyx/server.py) on a free local port behind a mock model, the pages in
the headless Chromium the walk scripts use (test_adviser_desk_chats_40c's fixtures). Mock only, no model call, no
spend. SYNTHETIC operator, subscribers and numbers. Every expected word is read from page_text.json by code.

Needs playwright: run with `uv run --with playwright==1.57.0 pytest`."""

from __future__ import annotations

import pytest

import test_adviser_desk_chats_40c as t40c
from onyx import server

sync_api = pytest.importorskip("playwright.sync_api")
base = t40c.base
browser = t40c.browser
word = t40c.word
UNTOUCHED = "S1"  # fit check 3: the box's first account, what the desk sent before this order


def test_1_the_desk_holds_the_two_new_lines_and_the_box_out_of_sight(base, browser):
    url, _ = base
    ctx = t40c._context(browser, url)
    page = ctx.new_page()
    t40c._sign_in(page, "/adviser")
    page.wait_for_selector("#desk-chat:not([hidden])")
    got = page.evaluate("""() => {
      const q = (s) => document.querySelector(s), box = q('#subscriber'), r = box.closest('label').getBoundingClientRect();
      const shown = (s) => { const e = q(s); return !!e && !e.hidden && getComputedStyle(e).display !== 'none'; };
      return {about: q('#desk-about').textContent, empty: q('#desk-empty').textContent, empty_shown: shown('#desk-empty'),
              aria_hidden: box.getAttribute('aria-hidden'), tabindex: box.getAttribute('tabindex'),
              display: getComputedStyle(box.closest('label')).display, w: r.width, h: r.height,
              clip: getComputedStyle(box.closest('label')).clipPath};
    }""")
    assert got["about"] == word("adviser_desk_about")
    assert got["about"] == ("Ask about any rule in the knowledge base, or paste a letter from an authority. For a question "
                            "about one customer's case, open the case on the Staff page: there the adviser reads that "
                            "customer's chat.")
    assert got["empty"] == word("adviser_desk_empty") == "Your questions and the adviser's answers appear here."
    assert got["empty_shown"]
    assert got["aria_hidden"] == "true" and got["tabindex"] == "-1"
    assert got["display"] != "none" and got["w"] <= 1 and got["h"] <= 1 and "inset" in got["clip"]  # clipped, not removed
    print(f"\n/adviser: about {got['about'][:40]!r}..., empty line {got['empty']!r} shown; box aria-hidden "
          f"{got['aria_hidden']}, tabindex {got['tabindex']}, label {got['w']}x{got['h']} px, {got['clip']}")
    ctx.close()


def test_2_a_desk_chat_with_the_box_untouched_starts_on_the_same_account_through_the_same_route(base, browser):
    url, app = base
    ctx = t40c._context(browser, url)
    page = ctx.new_page()
    posts = []
    page.on("request", lambda r: posts.append(r.url.split(url)[-1]) if r.method == "POST" else None)
    t40c._sign_in(page, "/adviser")
    page.wait_for_selector("#desk-chat:not([hidden])")
    page.wait_for_selector("#subscriber option", state="attached")
    assert page.input_value("#subscriber") == UNTOUCHED
    page.fill("#question", "What does the knowledge base say about roaming?")
    page.click("#ask")
    page.wait_for_selector("#thread .desk-answer")
    desk = [p for p in posts if p.startswith("/staff/api/")]
    assert desk[-2] == "/staff/api/desk"
    chat_id = desk[-1].split("/")[4]
    assert desk[-1] == f"/staff/api/chat/{chat_id}/ask_adviser"
    chat = app.chats[chat_id]
    assert chat.desk and chat.session.subscriber_id == UNTOUCHED and chat.session.lang == "en"
    assert not page.is_visible("#desk-empty")  # the grey line goes once the thread has a question
    print(f"\ndesk chat {chat_id[:8]} on {chat.session.subscriber_id} ({chat.session.lang}); posts {desk[-2:]}")
    ctx.close()


def test_3_neither_page_holds_the_removed_link_line():
    for name, key in (("staff.html", "link_adviser_desk"), ("adviser.html", "link_cases")):
        page = (server.PAGES / name).read_text(encoding="utf-8")
        assert 'class="page-link"' not in page and f'data-text="{key}"' not in page, name
    print("\nstaff.html and adviser.html: no page-link line")


def test_4_the_tile_bold_line_comes_from_the_card_name_key(base, browser):
    url, _ = base
    ctx = t40c._context(browser, url)
    page = ctx.new_page()
    t40c._sign_in(page, "/staff")
    case = {"id": "C1", "kind": "handover", "verb": "draft_reply", "chat": "x"}
    got = page.evaluate("""(c) => [{...c, subscriber: 'S2', lang: 'en'}, {...c, subscriber: 'S5', lang: 'ar'},
                                   {...c, subscriber: 'X9', lang: 'en'}].map((one) => {
      const row = Onyx.caseRow(one, () => {});
      return [row.querySelector('strong.case-who').textContent, row.childNodes[1].textContent];
    })""", case)
    dot = " · "
    assert got[0][0] == dot.join([word("card_s2_name"), word("card_account") + " S2", word("lang_en")])
    assert got[0][0] == "Maryam · Account S2 · English"
    assert got[1][0] == dot.join([word("card_s5_name"), word("card_account") + " S5", word("case_lang_ar")])
    assert got[1][0] == "Noura · Account S5 · Arabic"
    assert got[2][0] == "Account X9 · English"  # no card_x9_name key: the name is left out
    assert got[0][1] == word("case_why_handover")  # final order 61: the plain line replaced the code line
    print(f"\nbold lines: {[g[0] for g in got]}; the line under S2's: {got[0][1]!r}")
    ctx.close()
