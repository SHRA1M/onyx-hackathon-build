"""Final order 79: "This chat's log", a page a judge can read. Tests (a) to (h) of the order, each named
`test_<letter>_...`. Mock model only, no model call, no spend. The app is reached in process through its own ASGI entry
(order 25a's small client); the browser test uses the walk scripts' Chromium and skips when it is not on this machine.
SYNTHETIC operator, subscribers and numbers. The passcode is made for the tests."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

import test_server_25a as t25
from onyx import audit, server

REPO = Path(__file__).resolve().parent.parent
WORDS = json.loads((REPO / "onyx" / "data" / "log_words.json").read_text(encoding="utf-8"))
SCRIPT = (REPO / "onyx" / "pages" / "log.js").read_text(encoding="utf-8")

# every action the helper file lists, sections 1.1 to 1.28 (hq log-page-read-2026-12-05-opus.md)
HELPER_ACTIONS = (
    "run_start", "fact_written", "automated_disclosure", "turn_language", "session_call", "message_to_customer",
    "case_opened", "act_carried_out", "otp_sent", "person_asked", "complaint_reference_issued", "hold_refused",
    "turn_failed", "not_carried_out", "hold_withdrawn", "handover_already_open", "case_superseded", "cap_hit",
    "override_refused", "case_close_refused", "case_closed", "case_owner_cleared", "staff_reply_refused",
    "case_owner_set", "staff_has_chat", "release_event", "sent_to_provider", "propose", "gate", "no_act",
    "grievance_expressed", "abstain", "answer_beside_gap", "reply_failed", "notice_reasked", "message_reasked",
    "message_reask_discarded", "reask_skipped", "gate_error", "model_unavailable", "tool_value_read",
    "deadline_rule_resolved", "tool_check_failed", "override_release", "reject_proposal", "classify_channel")

# the order's table: action (with the call for session_call): (headline, main)
TABLE = {
    "run_start": ("The chat's log starts. The settings in force are written down.", True),
    "fact_written": ("A fact about the account was written down: {entity_id}.", False),
    "automated_disclosure": ("Code told the customer they are talking to an automated system.", True),
    "turn_language": ("Code read the language of the message: {language}.", False),
    "session_call say": ("The customer wrote a message.", True),
    "session_call ask_adviser": ("A staff member asked the adviser.", True),
    "session_call": ("A button was used: {call}.", True),
    "release_event": ("Code handed the step to an agent: {agent}.", False),
    "sent_to_provider": ("What left for the AI provider was written down, with what was removed first.", True),
    "propose": ("The AI ({actor}) proposed its step.", True),
    "gate": ("The gate decided: {verdict}.", True),
    "no_act": ("The AI proposed no act; code sent a fixed sentence.", True),
    "message_to_customer": ("A message was shown to the customer.", True),
    "case_opened": ("A case was opened for staff: {entity_id}.", True),
    "grievance_expressed": ("Code read the message as a complaint.", True),
    "complaint_reference_issued": ("A complaint reference was issued: {entity_id}.", True),
    "person_asked": ("The customer asked for a person; code handed the chat over.", True),
    "act_carried_out": ("The allowed step was carried out.", True),
    "not_carried_out": ("The step was not carried out.", True),
    "otp_sent": ("A one-time passcode was sent. The code itself is never logged.", True),
    "abstain": ("The adviser found no law that answers this, and said so.", True),
    "answer_beside_gap": ("The adviser answered and also flagged a gap in the rules.", True),
    "override_release": ("A staff member released a held step: {actor}.", True),
    "hold_refused": ("A staff member refused a held step: {actor}.", True),
    "override_refused": ("The gate refused a staff action.", True),
    "staff_reply_refused": ("The gate refused a staff action.", True),
    "case_close_refused": ("The gate refused a staff action.", True),
    "case_closed": ("A staff member closed the case.", True),
    "tool_check_failed": ("The AI's reply failed the format check; nothing from it reached the gate.", True),
    "reply_failed": ("The AI's reply failed the format check; nothing from it reached the gate.", True),
    "model_unavailable": ("Something stopped here: {action}.", True),
    "gate_error": ("Something stopped here: {action}.", True),
    "turn_failed": ("Something stopped here: {action}.", True),
    "cap_hit": ("Something stopped here: {action}.", True),
}


def _chat_with_one_message(tmp_path, text="Hello, what plan am I on?"):
    app = t25._app(tmp_path)
    customer = t25.Client(app)
    chat = t25._start(customer)
    assert customer("POST", f"/api/chat/{chat}/say", {"text": text}).status == 200
    return app, chat


def _log_reads(app):
    return [e for e in t25._server_log(app) if e["action"] == "log_viewed"]


# --- a: a staff sign-in is needed; an unknown chat id answers 404 -------------------------------------------------

def test_a_401_without_a_staff_sign_in_and_404_for_an_unknown_chat(tmp_path):
    app, chat = _chat_with_one_message(tmp_path)
    r = t25.Client(app, "127.0.0.5")("GET", f"/staff/api/chat/{chat}/log")
    assert r.status == 401 and r.json() == {"notice": "not_signed_in"}, r.text
    staff = t25._sign_in(app)
    r = staff("GET", f"/staff/api/chat/{'0' * 32}/log")
    assert r.status == 404 and r.json() == {"notice": "not_found"}, r.text
    assert _log_reads(app) == []
    print(f"\nno sign-in: 401; unknown chat id: 404; log_viewed lines: {len(_log_reads(app))}")


# --- b: every line of the file, in file order, and the chain flag ------------------------------------------------

def test_b_the_entries_are_the_file_lines_in_order_and_the_chain_checks(tmp_path):
    app, chat = _chat_with_one_message(tmp_path)
    path = app.chats[chat].session.log_path
    lines = path.read_text(encoding="utf-8").splitlines()
    r = t25._sign_in(app)("GET", f"/staff/api/chat/{chat}/log")
    assert r.status == 200, r.text
    body = r.json()
    assert body["file"] == path.name and body["count"] == len(lines) == len(body["entries"])
    assert body["entries"] == [json.loads(line) for line in lines]
    assert [e["seq"] for e in body["entries"]] == list(range(1, len(lines) + 1))
    assert body["chain_ok"] is True and body["broken_at"] is None
    assert "path" not in body and str(path.parent) not in r.text  # the file's name only, never its folder
    read = _log_reads(app)
    assert len(read) == 1 and read[0]["actor"] == t25.H01 and read[0]["new_value"]["log"] == path.name
    print(f"\n{path.name}: {len(lines)} lines in the file, {body['count']} entries returned, chain ok; "
          f"actions: {[e['action'] for e in body['entries']]}")


def test_b_a_desk_chat_returns_its_own_log(tmp_path):
    app = t25._app(tmp_path)
    staff = t25._sign_in(app)
    desk = staff("POST", "/staff/api/desk", {"subscriber": "S1", "lang": "en"}).json()["id"]
    r = staff("GET", f"/staff/api/chat/{desk}/log")
    assert r.status == 200 and r.json()["file"].startswith("desk-S1-en-"), r.text


# --- c: one byte changed: the flag is false and the broken entry's number is returned ------------------------------

def test_c_one_changed_byte_breaks_the_chain_at_that_entry(tmp_path):
    app, chat = _chat_with_one_message(tmp_path, "Hello, what plan am I on?")
    path = app.chats[chat].session.log_path
    raw = path.read_bytes()
    at = raw.index(b"what plan")
    path.write_bytes(raw[:at] + b"W" + raw[at + 1:])  # one byte: w becomes W
    seq = next(i for i, line in enumerate(path.read_bytes().splitlines(), 1) if b"What plan" in line)
    body = t25._sign_in(app)("GET", f"/staff/api/chat/{chat}/log").json()
    assert body["chain_ok"] is False and body["broken_at"] == seq == audit.first_break(path)
    assert body["count"] == len(path.read_bytes().splitlines())
    print(f"\none byte changed in line {seq}: chain_ok {body['chain_ok']}, broken_at {body['broken_at']}")


# --- d: no file name or path is ever taken from the request ---------------------------------------------------------

def test_d_dots_or_a_file_name_in_the_id_read_no_file(tmp_path, monkeypatch):
    app, chat = _chat_with_one_message(tmp_path)
    staff = t25._sign_in(app)
    name = app.chats[chat].session.log_path.name
    calls = []
    real = server.App.chat_log
    monkeypatch.setattr(server.App, "chat_log", lambda self, *a: calls.append(a) or real(self, *a))
    asked = ["/staff/api/chat/../log", "/staff/api/chat/..%2F..%2Fserver/log", f"/staff/api/chat/{name}/log",
             f"/staff/api/chat/{name.removesuffix('.jsonl')}/log", "/staff/api/chat/..\\app/log",
             f"/staff/api/chat/{chat}/../log", f"/staff/api/chat/{chat}/log/{name}"]
    for path in asked:
        r = staff("GET", path)
        assert r.status == 404 and r.json() == {"notice": "not_found"}, (path, r.status, r.text)
    assert calls == [] and _log_reads(app) == []
    print(f"\n{len(asked)} addresses with dots or a file name: all 404, no file read")


# --- e: reading the log changes nothing in it -------------------------------------------------------------------------

def test_e_reading_the_log_adds_no_line_to_it(tmp_path):
    app, chat = _chat_with_one_message(tmp_path)
    path = app.chats[chat].session.log_path
    before = path.read_bytes()
    staff = t25._sign_in(app)
    for _ in range(3):
        assert staff("GET", f"/staff/api/chat/{chat}/log").status == 200
    assert path.read_bytes() == before
    assert len(_log_reads(app)) == 3
    print(f"\nthree reads: the chat's log {len(before)} bytes before and after; 3 log_viewed lines in the server log")


# --- f: every action the helper file lists has a headline or falls to "Another entry" -----------------------------------

def test_f_every_listed_action_has_a_headline_or_falls_to_another_entry():
    heads = WORDS["headlines"]
    for key, (text, main) in TABLE.items():
        assert heads[key] == {"text": text, "main": main}, key
    assert set(heads) == set(TABLE), sorted(set(heads) ^ set(TABLE))
    assert WORDS["other"] == {"text": "Another entry: {action}.", "main": False}
    named = [a for a in HELPER_ACTIONS if a in heads]
    other = [a for a in HELPER_ACTIONS if a not in heads]
    assert set(named) | set(other) == set(HELPER_ACTIONS)
    assert WORDS["verdicts"] == {"allow": "allow (goes ahead)", "hold": "hold (waits for a person)",
                                 "block": "block (stopped)",
                                 "insufficient_evidence": "insufficient_evidence (no law found to rest on)"}
    assert WORDS["labels"] == {"text": "Text:", "why": "Why:", "clauses": "Clauses:", "act": "Proposed act:",
                               "took": "Took:", "ms": "{n} ms"}
    assert not re.search(r"The chat's log starts|A fact about the account|Another entry", SCRIPT)  # words in data
    print(f"\n{len(HELPER_ACTIONS)} listed actions: {len(named)} with their own headline, "
          f"{len(other)} to 'Another entry': {other}")


# --- g: the page script never puts log values on the page as markup ----------------------------------------------------

def test_g_the_page_script_never_uses_inner_html():
    for word in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval("):
        assert word not in SCRIPT, word
    html = (REPO / "onyx" / "pages" / "log.html").read_text(encoding="utf-8")
    assert not re.search(r"<script(?![^>]*\bsrc=)", html) and not re.search(r"\son\w+\s*=", html)
    assert not re.search(r"<style", html) and 'style="' not in html
    print("\nlog.js: no innerHTML, outerHTML, insertAdjacentHTML, document.write or eval; log.html: no inline script")


def test_g_the_page_its_files_and_its_words_are_served(tmp_path):
    c = t25.Client(t25._app(tmp_path))
    for path, kind in (("/log", "text/html"), ("/static/log.js", "text/javascript"),
                       ("/static/log.css", "text/css"), ("/log_words.json", "application/json")):
        r = c("GET", path)
        assert r.status == 200 and r.headers["content-type"].startswith(kind), (path, r.status)
        assert "default-src 'self'" in r.headers["content-security-policy"]
    page = c("GET", "/log").text
    bar = re.search(r'<nav class="tabs"[^>]*>.*?</nav>', page, flags=re.S).group(0)
    staff_bar = re.search(r'<nav class="tabs"[^>]*>.*?</nav>', c("GET", "/staff").text, flags=re.S).group(0)
    assert bar == staff_bar.replace(' aria-current="page"', "") and "aria-current" not in bar


# --- h: a message holding <script> shows as text, in a browser ------------------------------------------------------

try:  # the browser test needs Playwright (run with uv's --with playwright)
    import test_fit_screens_65 as fit
    base, browser = fit.base, fit.browser
except pytest.skip.Exception:
    fit = None

    @pytest.fixture
    def base():
        pytest.skip("Playwright is not installed in this environment")

    browser = base

TYPED = '<script>window.hacked = 1</script><img src=x onerror="window.hacked = 2"> I never ordered premium content'


def test_h_a_message_holding_script_shows_as_text(browser, base):
    ctx, page = fit._page(browser, base, 1280, 800)
    seen = []
    page.on("pageerror", lambda e: seen.append(str(e)))
    req = ctx.request
    chat = req.post("/api/chat", data={"subscriber": "S2", "lang": "en"}).json()["id"]
    assert req.post(f"/api/chat/{chat}/say", data={"text": TYPED}).ok
    assert req.post("/staff/api/sign_in", data={"name": t25.H01, "passcode": t25.PASS}).ok
    count = req.get(f"/staff/api/chat/{chat}/log").json()["count"]
    page.goto(f"/log#chat={chat}", wait_until="networkidle")
    page.wait_for_selector(".log-row")
    assert page.evaluate("() => window.hacked") is None
    texts = page.locator(".log-row .detail").all_inner_texts()
    assert any("<script>window.hacked = 1</script>" in t for t in texts), texts
    assert page.locator(".log-rows script, .log-rows img").count() == 0
    page.get_by_role("button", name=re.compile(r"^All entries")).click()
    assert page.locator(".log-row:visible").count() == count
    assert page.get_by_role("button", name=re.compile(r"^All entries")).inner_text() == f"All entries ({count})"
    page.get_by_role("button", name="Main steps").click()
    shown = page.locator(".log-row:visible").count()
    assert 0 < shown < count
    assert not seen, seen
    print(f"\n/log: {count} entries under All entries, {shown} under Main steps; the typed <script> shown as text")
    ctx.close()


def test_h_the_case_address_marks_the_case_row_and_a_phone_has_no_sideways_scroll(browser, base):
    ctx, page = fit._page(browser, base, 390, 844, touch=True)
    req = ctx.request
    chat = req.post("/api/chat", data={"subscriber": "S2", "lang": "en"}).json()["id"]
    assert req.post(f"/api/chat/{chat}/say", data={"text": "I want to talk to a person"}).ok
    assert req.post("/staff/api/sign_in", data={"name": t25.H01, "passcode": t25.PASS}).ok
    page.goto(f"/log#chat={chat}&case=C-1", wait_until="networkidle")
    page.wait_for_selector(".log-row.marked")
    assert page.locator(".log-row.marked").count() == 1
    assert "C-1" in page.locator(".log-row.marked .headline").inner_text()
    page.locator(".log-row.marked summary").click()
    assert page.evaluate(fit.SIDEWAYS) == 0
    ctx.close()


def test_h_without_a_sign_in_the_page_says_so(browser, base):
    ctx, page = fit._page(browser, base, 1280, 800)
    page.goto(f"/log#chat={'0' * 32}", wait_until="load")  # a 401 never lets the network count as idle
    page.wait_for_selector("#log-notice a[href='/staff']")
    assert "Sign in on the Staff page" in page.locator("#log-notice").inner_text()
    assert page.locator(".log-row").count() == 0
    ctx.close()
