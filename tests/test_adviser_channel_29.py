"""Final order 29: on a staff question the adviser is handed the session's channel as a fact (run flag
adviser_channel). Build item 4's tests, mock model only, no spend. SYNTHETIC operator, subscribers and numbers. No
Arabic is written by the builder."""

from __future__ import annotations

import json
import re
from pathlib import Path

import test_live_session as tls
from onyx import audit, live, tools
from onyx.agents.adviser import CHANNELS
from onyx.model import MockModel

REPO = Path(__file__).resolve().parents[1]
CHAT_28_EN = REPO / "runs" / "check-lead-in" / "chat-S1-en-20261126T113734Z-ad57253e.jsonl"
Q2 = "Must the customer accept the terms and conditions before a purchase is completed?"  # the set's Q2, as order 28 printed it


def _session(tmp_path, **kw):
    model = MockModel({})
    session = live.LiveSession("S1", "en", model, tls._retriever("4.22.2", "4.3"), tmp_path / "chat.jsonl",
                               price_as=tls.PRICE_AS, otp=lambda: "123456", **kw)
    return session, model


def _releases(session, to):
    return [e["new_value"] for e in session._events() if e["action"] == "release_event" and e["new_value"]["to"] == to]


def _sent(model, suffix):
    return [m for rid, m, _ in model.sent if rid.endswith(suffix)]


def test_1_flag_on_the_adviser_is_handed_the_channel_and_the_note(tmp_path):
    session, model = _session(tmp_path)
    session.ask_adviser(Q2)
    facts = _releases(session, "adviser")[-1]["facts"]
    note = tools.demo()["operator"]["channel_note"]
    print(f"\n{facts}")
    assert facts["channel"] == session.coordinator.channel == "app_chat"
    assert facts["channel_note"].encode("utf-8") == note.encode("utf-8")
    assert set(facts) == {"channel", "channel_note"}
    assert note in _sent(model, "-adviser")[-1][-1]["content"]


def test_2_flag_off_the_adviser_release_is_as_today(tmp_path):
    session, model = _session(tmp_path, adviser_channel=False)
    session.ask_adviser(Q2)
    assert _releases(session, "adviser")[-1]["facts"] == {}
    assert "adviser_channel" not in session._events()[0]["new_value"]
    assert tools.demo()["operator"]["channel_note"] not in _sent(model, "-adviser")[-1][-1]["content"]


def test_3_flag_on_care_release_is_byte_equal(tmp_path):
    out = []
    for flag in (True, False):
        session, model = _session(tmp_path / str(flag), adviser_channel=flag)
        session.ask_adviser(Q2)  # a staff question first: care's next release must not carry its facts
        session.say("What plan am I on?")
        out.append((json.dumps(_releases(session, "care"), sort_keys=True),
                    json.dumps(_sent(model, "-care"), sort_keys=True), dict(session.coordinator.facts)))
    assert out[0] == out[1]


def test_4_the_clause_numbers_in_the_note_equal_channels_app_chat():
    note = tools.demo()["operator"]["channel_note"]
    after = note.split("code applies", 1)[1]
    assert tuple(re.findall(r"\d+\.\d+", after)) == CHANNELS["app_chat"]


def test_5_run_start_writes_the_flag_and_an_order_28_log_replays_equal(tmp_path):
    session, _ = _session(tmp_path)
    assert session._events()[0]["new_value"]["adviser_channel"] is True
    assert live.live_settings()["adviser_channel"] is True and "adviser_channel" in live.RULED_DIFFERENT
    events = [json.loads(x) for x in CHAT_28_EN.read_text(encoding="utf-8").splitlines()]
    assert audit.verify(CHAT_28_EN) and "adviser_channel" not in events[0]["new_value"]
    recorded, replayed = live.replay(CHAT_28_EN)
    assert recorded and recorded == replayed
    (tmp_path / "r").mkdir()
    again = live.replay_session(CHAT_28_EN, tmp_path / "r" / "replay.jsonl")
    assert all(r["facts"] == {} for r in _releases(again, "adviser"))


def test_6_the_customer_is_shown_nothing_new_on_a_staff_question(tmp_path):
    shown = []
    for flag in (True, False):
        session, _ = _session(tmp_path / str(flag), adviser_channel=flag)
        session.ask_adviser(Q2)
        shown.append(([e["new_value"] for e in session._events() if e["action"] == "message_to_customer"],
                      list(session.conversation)))
    assert shown[0] == shown[1]
