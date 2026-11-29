"""Final order 34 (Fable, 2026-11-28): Enter sends the message on the customer page. Read from the file; the six
browser results run by scripts in the order's report-back (Playwright, mock model)."""

from __future__ import annotations

import re

from onyx import server


def _chat_js() -> str:
    return (server.PAGES / "chat.js").read_text(encoding="utf-8")


def _handler() -> str:
    """The body of the one keydown handler on the message box, up to its closing `});`."""
    js = _chat_js()
    start = js.find('$("message").addEventListener("keydown"')
    assert start != -1, "no keydown handler on the message box"
    end = js.find("\n    });", start)
    assert end != -1
    return js[start:end]


def test_one_keydown_handler_on_the_message_box_only():
    js = _chat_js()
    assert js.count('addEventListener("keydown"') == 1
    assert _handler()
    print('\none keydown handler, on $("message")')


def test_enter_alone_shift_ctrl_alt_meta_let_through():
    h = _handler()
    assert re.search(r'event\.key\s*!==\s*"Enter"', h)
    for key in ("shiftKey", "ctrlKey", "altKey", "metaKey"):
        assert f"event.{key}" in h, key
    print("\nchecks Enter, Shift, Ctrl, Alt, Meta")


def test_nothing_sent_while_a_word_is_being_composed():
    h = _handler()
    assert "event.isComposing" in h
    assert "event.keyCode === 229" in h
    print("\nchecks isComposing and key code 229")


def test_nothing_sent_when_send_is_disabled_or_hidden():
    h = _handler()
    assert '$("send").disabled' in h
    assert '$("send").hidden' in h
    print("\nchecks Send disabled and hidden")


def test_submits_the_form_and_never_calls_say_directly():
    h = _handler()
    assert 'event.preventDefault()' in h
    assert '$("say-form").requestSubmit($("send"))' in h
    assert not re.search(r"\bsay\s*\(", h)
    print("\nstops the default, submits the form through Send, never calls say")


def test_staff_page_has_no_enter_to_send():
    staff = (server.PAGES / "staff.js").read_text(encoding="utf-8")
    assert "keydown" not in staff
    assert "requestSubmit" not in staff
    print("\nstaff.js: no keydown, no requestSubmit")
