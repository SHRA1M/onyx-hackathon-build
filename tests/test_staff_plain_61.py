"""Final order 61: the staff page says why a case is there in one plain line, and each clause shown to staff opens its
source. A tile reads who, the plain line, then the case number; the case box leads with "Why this case is here", then
"The law behind it" (each clause id a link whose address is kb/manifest.csv's for its document), then the fields, then
the code's full reasons, word for word, in a fold that starts closed. A clause with no passing source is plain text.
An adviser answer's clause ids are links the same way. The real server (onyx/server.py) on a free local port behind a
mock model, the pages in the headless Chromium the walk scripts use (test_adviser_desk_chats_40c's fixtures). Mock
only, no model call, no spend. SYNTHETIC operator, subscribers and numbers. Every page word is read from
page_text.json by code.

Needs playwright: run with `uv run --with playwright==1.57.0 pytest`."""

from __future__ import annotations

import pytest

import test_adviser_desk_chats_40c as t40c
from onyx import data, gate, kb, live, server
from onyx.agents.base import Proposal

sync_api = pytest.importorskip("playwright.sync_api")
base = t40c.base
browser = t40c.browser
word = t40c.word

RULES = {r["id"]: r for r in data.load_rules()}


def _href(source: dict) -> str:
    return source["url"] + (f"#page={source['page']}" if source["page"] else "")


def _open_case(browser, url, app, token):
    chat = t40c._customer_case(browser, url, token)
    ctx = t40c._context(browser, url)
    page = ctx.new_page()
    t40c._sign_in(page, "/staff")
    page.wait_for_selector("#cases li")
    return ctx, page, chat


def test_1_every_source_the_server_sends_is_the_manifests():
    sources, failures = live.clause_source_check()
    manifest = kb.manifest_by_id()
    assert failures == {}, failures
    for rid, rule in RULES.items():
        assert sources[rid]["url"] == manifest[rule["document_id"]]["url"].strip()
        assert sources[rid]["title"] == manifest[rule["document_id"]]["title"]
    assert live.sources_for(["cpr-3-2-2", "no-such-id", 7]) == {"cpr-3-2-2": sources["cpr-3-2-2"]}
    assert live.sources_for("cpr-3-2-2") == {}  # a malformed field: no link, never an error
    print(f"\n{len(sources)} ids with a source, 0 failing; every rules.json id's url is its manifest row's")


def test_2_a_handover_tile_shows_three_lines_and_the_box_leads_with_why_and_the_law(base, browser):
    url, app = base
    ctx, page, chat = _open_case(browser, url, app, "token-61-box")
    case = app.chats[chat].snapshot["cases"][0]
    assert case["kind"] == "handover" and case["clause_ids"], case
    tile = page.evaluate("""() => [...document.querySelectorAll('#cases li')].map((e) =>
      [...e.children].map((c) => c.textContent))""")
    lines = next(t for t in tile if t[2] == word("case_number").replace("{n}", str(case["number"])))  # order 63
    assert lines[0] == "Maryam · Account S2 · English"
    assert lines[1] == word("case_why_handover") == ("Handed to a person. The AI has stopped; the customer is waiting "
                                                      "for you.")
    assert lines[2] == "Case " + str(case["number"]) and lines[3] == word("open_case")  # order 63
    assert "S2 en," not in " ".join(lines)  # the old code line is gone

    page.locator("#cases li button").last.click()
    page.wait_for_function("() => document.querySelectorAll('#case-details article').length > 0", timeout=5000)
    box = page.evaluate("""() => {
      const a = document.querySelector('#case-details article');
      const fold = a.querySelector('details.code-reasons');
      return {heads: [...a.querySelectorAll('h4')].map((e) => e.textContent),
              why: a.querySelector('.case-why p').textContent,
              links: [...a.querySelectorAll('.case-law a')].map((e) => ({text: e.textContent, href: e.getAttribute('href'),
                      title: e.title, target: e.target, rel: e.rel})),
              items: [...a.querySelectorAll('.case-law li')].map((e) => e.textContent),
              fold_open: fold.open, summary: fold.querySelector('summary').textContent,
              reasons: [...fold.querySelectorAll('li')].map((e) => e.textContent),
              reasons_seen: [...fold.querySelectorAll('li')].some((e) => e.checkVisibility()),
              order: [...a.children].map((e) => e.tagName + (e.className ? '.' + e.className : ''))};
    }""")
    assert box["heads"] == [word("case_why_heading"), word("case_law_heading")]
    assert box["why"] == word("case_why_handover")
    assert [x["text"] for x in box["links"]] == [c for c in case["clause_ids"] if c in case["sources"]]
    assert box["links"], "a handover case shows at least one clause link"
    manifest = kb.manifest_by_id()
    for link in box["links"]:
        source = case["sources"][link["text"]]
        row = manifest[RULES[link["text"]]["document_id"]]
        assert link["href"].split("#")[0] == row["url"] == source["url"]
        assert link["href"] == _href(source) and link["title"] == row["title"]
        assert link["target"] == "_blank" and link["rel"] == "noopener noreferrer"
    for cid, item in zip(case["clause_ids"], box["items"]):
        assert item == cid + (": " + case["quotes"][cid] if cid in case["quotes"] else "")
    assert box["fold_open"] is False and box["summary"] == word("case_code_reasons")
    assert box["reasons"] == case["reasons"] and not box["reasons_seen"]  # word for word, folded away
    assert box["order"][:4] == ["H3", "DIV.case-why", "DIV.case-law-box", "DL.fields"], box["order"]
    assert box["order"][4] == "DETAILS.code-reasons"
    print(f"\ntile {lines[:3]}; box heads {box['heads']}; links {[(x['text'], x['href']) for x in box['links']]}; "
          f"fold closed with {len(box['reasons'])} reasons equal to the server's")
    ctx.close()


def test_3_a_clause_without_a_passing_source_is_plain_text(base, browser, monkeypatch):
    url, app = base
    seen = t40c._customer_case(browser, url, "token-61-first")  # a hand-over's clause ids, read before the change
    first = app.chats[seen].snapshot["cases"][0]["clause_ids"][0]
    sources = live.clause_source_check()[0]
    monkeypatch.setattr(live, "_SOURCES", {k: v for k, v in sources.items() if k != first})  # as if it failed
    chat = t40c._customer_case(browser, url, "token-61-plain")
    ctx = t40c._context(browser, url)
    page = ctx.new_page()
    t40c._sign_in(page, "/staff")
    page.goto("about:blank")
    page.goto(f"/staff#chat={chat}")
    page.wait_for_function("() => document.querySelectorAll('#case-details article').length > 0", timeout=5000)
    got = page.evaluate("""() => [...document.querySelectorAll('#case-details .case-law li')].map((e) =>
      ({text: e.textContent, link: e.querySelector('a') ? e.querySelector('a').textContent : null}))""")
    assert got[0]["link"] is None and got[0]["text"].startswith(first)
    assert all(g["link"] for g in got[1:])
    print(f"\n{first} without a source: plain text {got[0]['text'][:40]!r}; the others links")
    ctx.close()


def test_4_an_adviser_answers_clause_is_a_link(base, browser):
    url, _ = base
    cid = "tdra-cpr-v2-en:3.2.2"
    chunk = kb.get_chunk("tdra-cpr-v2-en", "3.2.2")
    proposal = Proposal(verb="cite", target="the knowledge base",
                        clause_ids=[cid, "no-such-doc:1"], quote=chunk["text_en"][:40], rationale="synthetic test",
                        args={"message": "The CPR says this."})
    verdict = gate.Verdict("allow", ["cpr-3-2-2"], [])

    class Result:
        answer, searched, gaps, pending = "", [], [], None
        verdicts = [(proposal, verdict)]

    view = server.adviser_view(Result())
    assert view["proposals"][0]["sources"] == {cid: live.clause_source_check()[0][cid]}
    ctx = t40c._context(browser, url)
    page = ctx.new_page()
    t40c._sign_in(page, "/adviser")
    got = page.evaluate("""(adviser) => {
      const box = document.createElement('div');
      Onyx.drawAdviser(box, {adviser: adviser});
      const dd = [...box.querySelectorAll('dt')].find((e) => e.textContent === Onyx.T('field_clauses')).nextElementSibling;
      return {text: dd.textContent, links: [...dd.querySelectorAll('a')].map((e) => ({text: e.textContent,
              href: e.getAttribute('href'), title: e.title, target: e.target, rel: e.rel}))};
    }""", view)
    source = view["proposals"][0]["sources"][cid]
    row = kb.manifest_by_id()["tdra-cpr-v2-en"]
    assert got["text"] == f"{cid}, no-such-doc:1"
    assert got["links"] == [{"text": cid, "href": _href(source), "title": row["title"], "target": "_blank",
                             "rel": "noopener noreferrer"}]
    assert got["links"][0]["href"].split("#")[0] == row["url"]
    print(f"\nadviser clauses {got['text']!r}; link {got['links'][0]['href']}")
    ctx.close()


@pytest.mark.parametrize("kind,verb,key,act", [
    ("hold", "propose_sale", "case_why_hold_sale", None),
    ("hold", "propose_change", "case_why_hold", "case_act_propose_change"),
    ("hold", "disclose_account", "case_why_hold", "case_act_disclose_account"),
    ("block", "draft_reply", "case_why_block", "case_act_draft_reply"),
    ("block", "escalate_to_human", "case_why_block", "case_act_escalate_to_human"),
    ("block", "route", "case_why_block", "route"),
    ("complaint", "draft_reply", "case_why_complaint", None),
])
def test_5_the_plain_line_by_kind_and_act(base, browser, kind, verb, key, act):
    url, _ = base
    ctx = t40c._context(browser, url)
    page = ctx.new_page()
    t40c._sign_in(page, "/staff")
    got = page.evaluate("""(c) => Onyx.caseRow(c, () => {}).querySelector('.case-why-line').textContent""",
                        {"id": "C-1", "kind": kind, "verb": verb, "chat": "x", "subscriber": "S2", "lang": "en"})
    want = word(key).replace("{act}", word(act) if act and act.startswith("case_act_") else (act or ""))
    assert got == want
    print(f"\n{kind} {verb}: {got!r}")
    ctx.close()
