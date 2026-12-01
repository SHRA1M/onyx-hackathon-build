"""Final order 38b (Fable, 2026-11-30): one hand-over per chat, a person's reply takes the chat, the with-staff sentence
said once, the person's name on the page. Live-only switch `one_handover`: on in live_settings(), off by default in
LiveSession. Mock model only, no model call, no spend. SYNTHETIC operator, subscribers and numbers. No Arabic written by
the builder: every Arabic string is read from onyx/data/live_text.json by code."""

from __future__ import annotations

import json

import test_server_25a as ts
from onyx import audit, kb, live
from onyx.model import MockModel

CPR = "tdra-cpr-v2-en"
PRICE_AS = "claude-sonnet-5-5"
H01 = "Human agent H-01 (synthetic)"


def V2(name, lang="en"):
    return live.live_text()["sentences_v2"][name][lang]


def _session(tmp_path, subscriber="S1", lang="en", **kw):
    """A chat on the mock with no script: every reply has no tool call, fails the tool check and is handed over (the
    path Iyas saw on the mock: C-1, C-2, C-3)."""
    model = MockModel({})
    retriever = lambda query, documents, k: [kb.get_chunk(CPR, c) for c in ("4.3", "4.4")]  # noqa: E731
    s = live.LiveSession(subscriber, lang, model, retriever, tmp_path / "chat.jsonl", price_as=PRICE_AS, **kw)
    return s, model


def _actions(s, name):
    return [e for e in s._events() if e["action"] == name]


def _ids(s):
    return [c["id"] for c in s.open_cases()]


def test_1_switch_off_three_failed_replies_open_three_cases(tmp_path):
    s, _ = _session(tmp_path)
    s.staff_reply(H01, "Hello.")
    assert s.line_names() == {} and not _actions(s, "staff_has_chat")  # switch off: no name, the chat not taken
    assert s.one_handover is False  # off by default in LiveSession
    for text in ("hi", "again", "third"):
        assert s.say(text) == [V2("no_reply")]
    assert _ids(s) == ["C-1", "C-2", "C-3"] and not _actions(s, "handover_already_open")
    assert "one_handover" not in s._events()[0]["new_value"]
    print(f"\n1. switch off: open cases {_ids(s)} (today's behaviour)")


def test_2_switch_on_three_failed_replies_open_one_case(tmp_path):
    s, _ = _session(tmp_path, one_handover=True)
    for text in ("hi", "again", "third"):
        assert s.say(text) == [V2("no_reply")]  # the sentence that path says today is still said
    already = _actions(s, "handover_already_open")
    assert _ids(s) == ["C-1"] and len(already) == 2
    assert all(e["new_value"]["case"] == "C-1" and e["new_value"]["trigger"] for e in already)
    assert len(_actions(s, "case_opened")) == 1
    print(f"\n2. switch on: open cases {_ids(s)}; handover_already_open x{len(already)}, "
          f"trigger {already[0]['new_value']['trigger']!r}")


def test_3_after_a_staff_reply_the_next_message_calls_no_model_and_adds_no_line(tmp_path):
    s, model = _session(tmp_path, one_handover=True)
    s.say("hi")
    assert not s.with_staff  # ruling 4: a failed reply alone does not lock the chat
    assert s.staff_reply(H01, "Hello, I am looking at it.") == ["Hello, I am looking at it."]
    took = _actions(s, "staff_has_chat")
    assert s.with_staff and len(took) == 1 and took[0]["actor"] == H01
    sent, said = len(model.sent), len(_actions(s, "message_to_customer"))
    assert s.say("thank you, one more thing") == []
    assert len(model.sent) == sent and len(_actions(s, "message_to_customer")) == said
    assert s.conversation[-1] == {"from": "customer", "text": "thank you, one more thing"}
    print(f"\n3. after the staff reply: shown [], model calls {sent} -> {len(model.sent)}, with_staff {s.with_staff}")


def test_3b_a_reply_from_a_name_not_on_shift_changes_nothing(tmp_path):
    s, _ = _session(tmp_path, one_handover=True)
    s.say("hi")
    assert s.staff_reply("Someone else", "hi") == []
    assert not s.with_staff and not _actions(s, "staff_has_chat")
    print("\n3b. a name not on shift: refused, with_staff stays false")


def test_4_a_failed_reply_with_no_staff_reply_tries_the_model_again(tmp_path):
    s, model = _session(tmp_path, one_handover=True)
    s.say("hi")
    sent = len(model.sent)
    assert s.say("hello?") == [V2("no_reply")]
    assert len(model.sent) > sent and _ids(s) == ["C-1"]
    print(f"\n4. no staff reply yet: model calls {sent} -> {len(model.sent)}, open cases {_ids(s)}")


def test_5_complaint_then_two_messages_sentence_7_once_no_sentence_8(tmp_path):
    s, model = _session(tmp_path, subscriber="S3", one_handover=True)
    shown = s.file_complaint()
    seven = V2("complaint").split("{ref}")[0]
    assert len(shown) == 1 and shown[0].startswith(seven)
    sent = len(model.sent)
    assert s.say("any news?") == [] and s.say("hello?") == []
    texts = [e["new_value"]["text"] for e in _actions(s, "message_to_customer")]
    assert sum(t.startswith(seven) for t in texts) == 1 and V2("with_staff") not in texts
    assert len(model.sent) == sent and [c["kind"] for c in s.open_cases()] == ["complaint"]
    print(f"\n5. complaint: sentence 7 x1, sentence 8 x0, lines to the customer {len(texts)}, model calls unchanged")


def test_6_the_staff_line_carries_the_name_and_no_model_request_does(tmp_path):
    app = ts._app(tmp_path, model="mock")
    c = ts.Client(app)
    chat = ts._start(c, "S1", "ar")  # no customer message: an English one would turn the chat English (order 26)
    staff = ts._sign_in(app, H01)
    assert staff("POST", f"/staff/api/chat/{chat}/reply", {"text": "Hello from a person."}).status == 200
    s = ts._session(app, chat)
    assert s.one_handover is True  # the server passes the live setting
    name = live.display_person(H01, "ar")
    view = c("GET", f"/api/chat/{chat}").json()
    lines, names = view["lines"], view["names"]
    at = [str(i) for i, line in enumerate(lines) if line["from"] == "staff"]
    assert lines[int(at[0])] == {"from": "staff", "text": "Hello from a person."}  # the line itself as before
    assert names == {at[0]: name}  # its name beside it
    assert staff("GET", f"/staff/api/chat/{chat}").json()["names"] == names
    assert all(set(entry) == {"from", "text"} for entry in s.conversation)  # what a model is shown: no name in it
    before = len(s.coordinator.agents["care"].model.inner.sent)
    staff("POST", f"/staff/api/chat/{chat}/ask_adviser", {"text": "What can we offer?"})
    requests = s.coordinator.agents["care"].model.inner.sent
    assert len(requests) > before  # a model request made after the staff line
    assert name not in json.dumps(requests, ensure_ascii=False)
    print(f"\n6. the page's staff line: name {name!r}; {len(requests)} model requests, none carries the name")


def test_7_a_chat_recorded_with_the_switch_on_replays_equal(tmp_path):
    s, _ = _session(tmp_path, one_handover=True)
    s.say("hi")
    s.say("again")
    s.staff_reply(H01, "Hello, I have your chat.")
    s.say("thanks")
    s.file_complaint()
    assert s._events()[0]["new_value"]["one_handover"] is True and audit.verify(s.log_path)
    recorded, replayed = live.replay(s.log_path)
    again = live.replay_session(s.log_path, tmp_path / "replay.jsonl")
    assert recorded == replayed and again.one_handover is True
    assert again.conversation == s.conversation and again.line_names() == s.line_names() != {}
    assert [(c.id, c.kind, c.status) for c in again.cases] == [(c.id, c.kind, c.status) for c in s.cases]
    print(f"\n7. replay equal: {len(recorded)} decisions, {len(s.conversation)} lines, cases "
          f"{[(c.id, c.kind) for c in s.cases]}")


def test_the_switch_is_on_in_live_settings_and_ruled_different():
    assert live.live_settings()["one_handover"] is True and "one_handover" in live.RULED_DIFFERENT
    print("\none_handover: on in live_settings(), in RULED_DIFFERENT")
