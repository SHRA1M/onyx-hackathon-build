"""Final order 73 (Fable, 2026-12-05): the staff page's adviser box sends once, empties, and shows it is waiting, as the
Adviser desk's box does. Read from staff.js; the browser results are in the order's report-back (Playwright, mock
model, no model call)."""

from __future__ import annotations

import json
import re

from onyx import server


def _js() -> str:
    return (server.PAGES / "staff.js").read_text(encoding="utf-8")


def _handler() -> str:
    """The body of the adviser form's submit handler, up to its closing `});`."""
    js = _js()
    start = js.find('$("adviser-form").addEventListener("submit"')
    assert start != -1, "no submit handler on the adviser form"
    end = js.find("\n    });", start)
    assert end != -1
    return js[start:end]


def _set_asking() -> str:
    """The one function that turns the waiting state on and off."""
    js = _js()
    start = js.find("function setAsking(")
    assert start != -1, "no setAsking function"
    end = js.find("\n  }", start)
    return js[start:end]


def test_one_submit_handler_on_the_adviser_form():
    assert _js().count('$("adviser-form").addEventListener("submit"') == 1
    print("\none submit handler on the adviser form (button and Enter both go through it)")


def test_returns_early_while_an_ask_is_awaited():
    h = _handler()
    guard = h.find("if (asking) return;")
    call = h.find("ask_adviser")
    assert guard != -1, "no early return while an ask is awaited"
    assert guard < call
    print("\n`if (asking) return;` comes before the ask_adviser call")


def test_box_emptied_before_the_call():
    h = _handler()
    empty = h.find('$("adviser-text").value = "";')
    call = h.find("ask_adviser")
    assert empty != -1, "the box is not emptied"
    assert empty < call
    print("\nthe box is emptied before the call")


def test_waiting_on_before_the_call_and_off_after():
    h = _handler()
    on = h.find("setAsking(true);")
    call = h.find("ask_adviser")
    off = h.find("setAsking(false);")
    assert -1 < on < call < off, (on, call, off)
    assert "finally" in h[call:off + 20], "the waiting state is not cleared in a finally"
    print("\nsetAsking(true) before the call, setAsking(false) in a finally after it")


def test_set_asking_disables_box_and_button_and_shows_the_sign():
    f = _set_asking()
    assert re.search(r'\$\("adviser-text"\)\.disabled\s*=\s*busy;', f)
    assert re.search(r'\$\("adviser-send"\)\.disabled\s*=\s*busy;', f)
    assert re.search(r'\$\("adviser-busy"\)\.hidden\s*=\s*!busy;', f)
    assert re.search(r"asking\s*=\s*busy;", f)
    print("\nsetAsking sets the box, the button, the sign and the flag")


def test_text_put_back_when_the_call_fails_or_is_refused():
    h = _handler()
    call = h.find("ask_adviser")
    assert re.search(r'if \(r\.status !== 200\) \$\("adviser-text"\)\.value = text;', h[call:])
    print("\non any answer but 200, the question goes back in the box")


def test_the_sign_is_the_desks_own_class_and_text_key():
    js = _js()
    words = json.loads((server.PAGES.parent / "data" / "page_text.json").read_text(encoding="utf-8"))
    assert "busy" in words
    assert re.search(r'el\("p", "busy"\)', js)
    assert 'sign.dataset.text = "busy";' in js
    assert 'sign.textContent = Onyx.T("busy");' in js
    desk = (server.PAGES / "adviser.html").read_text(encoding="utf-8")
    assert 'class="busy" data-text="busy"' in desk
    print(f"\nthe desk's sign: class busy, key busy ({words['busy']['en']!r}); staff.js draws the same")


def test_answer_still_drawn_by_draw_adviser():
    h = _handler()
    assert 'drawAdviser($("adviser-answer"), r.data);' in h
    assert '"/staff/api/chat/" + chatId + "/ask_adviser", {text: text}' in h
    print("\nsame call, same drawing")
