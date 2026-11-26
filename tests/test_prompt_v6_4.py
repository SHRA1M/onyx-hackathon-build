"""Final order 17b: care prompt v6.4 is v6.3 plus one sentence, so a customer who asks to cancel later, or says "not
now", is not cancelled now (CPR 13.6: a cancellation takes effect at once). Mock model only, no spend. Operator,
subscribers and numbers are synthetic. No Arabic written by the builder."""

from __future__ import annotations

import json
from pathlib import Path

from onyx import cost, gate, live, runs, tools
from onyx.agents import Care
from onyx.agents.base import PROMPT_V6_3, PROMPT_V6_4
from onyx.model import MockModel
import test_final_order_11 as o11
import test_final_order_17a as o17a
import test_prompt_v6_3 as v63

SENTENCE = ("Propose a cancel (change: cancel) only when the customer asks for the service to stop now: a cancellation "
            "takes effect at once (CPR 13.6) and cannot carry a later date. When the customer asks to cancel at a later "
            "time, or says not now, do not propose a cancel: answer with draft_reply that a cancellation takes effect "
            "as soon as it is requested, that nothing has been cancelled, and that the customer can ask again on the "
            "day the service should stop.")
NOTHING = ("A cancellation takes effect as soon as it is requested, so nothing has been cancelled. You can ask again on "
           "the day the service should stop.")


def _care(prompt):
    return Care(MockModel({}), lambda q, d, k: [], tool_calls=True, prompt=prompt)


def _read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


# --- test 1 -----------------------------------------------------------------------------------------------------------

def test_1_v6_4_is_v6_3_plus_one_sentence_byte_for_byte():
    assert PROMPT_V6_4 == "v6.4"
    for lang in ("en", "ar"):
        v63p, v64p = _care(PROMPT_V6_3).system_v6(lang), _care(PROMPT_V6_4).system_v6(lang)
        assert v64p.encode("utf-8") == (v63p + "\n" + SENTENCE).encode("utf-8")
        assert SENTENCE not in v63p and v63p.endswith(v63.SENTENCE)  # v6.3's own prompt is unchanged


# --- test 2 -----------------------------------------------------------------------------------------------------------

def test_2_asks_for_person_and_notice_language_work_on_v6_4_as_on_v6_3(tmp_path):
    assert o11._defs(PROMPT_V6_4) == o11._defs(PROMPT_V6_3)  # the same tools, asks_for_person included
    assert PROMPT_V6_4 in tools.PERSON_PROMPTS
    no_act = {"kind": "greeting", "consumer_complaint": False, "rationale": "hi"}
    for bad in (no_act, {**no_act, "asks_for_person": "yes"}):
        assert tools.check_no_act(bad, PROMPT_V6_4) == tools.check_no_act(bad, PROMPT_V6_3) != []
    session = live.LiveSession("D1", "en", MockModel({"chat-D1-1-care": o11._calls(
        ("draft_reply", o11._reply(message="Hello.")))}), o11._retriever("4.3", "4.4", "26.7.2"),
        tmp_path / "chat.jsonl", price_as=o11.PRICE_AS, otp=lambda: "123456", prompt=PROMPT_V6_4,
        agreed_sentences=False)  # 25b-1, fit check 6
    assert session.say("let me talk to a person") == [o11.WITH_STAFF]
    assert [c["kind"] for c in session.open_cases()] == ["handover"] and session.with_staff
    assert v63.SENTENCE in _care(PROMPT_V6_4).system_v6("en")  # the notice-language sentence is kept


# --- test 3 -----------------------------------------------------------------------------------------------------------

def test_3_a_new_live_session_writes_v6_4(tmp_path):
    session = live.LiveSession("S1", "en", MockModel({}), lambda q, d, k: [], tmp_path / "chat.jsonl",
                               price_as=o11.PRICE_AS, prompt=PROMPT_V6_4)  # final order 17e moved the default to v6.5
    start = _read(tmp_path / "chat.jsonl")[0]
    assert start["action"] == "run_start" and start["new_value"]["prompt_version"] == "v6.4"
    assert session.coordinator.agents["care"].prompt == PROMPT_V6_4


def test_3_a_new_scenario_run_writes_v6_4(tmp_path, monkeypatch):
    class _Spent:
        spent_usd = 0.0
    monkeypatch.setattr(runs.model_mod, "from_env", lambda env=".env": MockModel({}, model="claude-sonnet-5-5"))
    monkeypatch.setattr(cost, "plan", lambda *a, **k: None)
    monkeypatch.setattr(cost, "guard", lambda *a, **k: _Spent())
    monkeypatch.setattr(cost, "spent_usd", lambda root: 0.0)
    written = runs.record("live", tmp_path, scenarios=("S4",), runs=1, langs=("en",), modes=("governed",),
                          retriever=lambda q, d, k: [], spend_root=tmp_path, out=lambda s: None, tool_fields=True,
                          adviser_reads_all=True, prompt=PROMPT_V6_4)  # final order 17e moved the default to v6.5
    assert _read(written[0])[0]["new_value"]["prompt"] == "v6.4"


def test_3_a_recorded_log_replays_on_its_own_version():
    assert PROMPT_V6_4 in runs.CARE_PROMPTS
    for v in ("v6.2", "v6.3", "v6.4"):
        assert runs.recorded_care_prompt({"tool_fields": True, "prompt": v}, "prompt") == {"prompt": v}


# --- test 4: every recorded log replays equal is tests/test_replay_unchanged.py (full suite) ----------------------------

# --- test 5 -----------------------------------------------------------------------------------------------------------

def test_5_a_reply_that_nothing_is_cancelled_is_allowed_and_shown(tmp_path):
    reply = o17a._args(o17a.D1["chat-D1-1-care"], message=NOTHING)
    session, model = o17a._session(tmp_path, "D1", o17a.J06, {"chat-D1-1-care": reply},
                                   prompt=PROMPT_V6_4)  # final order 17e moved the default to v6.5
    shown = session.say("Cancel my data bundle at the end of this month, not now.")
    events = session._events()
    assert o17a._gates(events, "chat-D1-1") == [("chat-D1-1-care", gate.ALLOW)]
    assert any(NOTHING in s for s in shown)
    assert not [e for e in events if e["action"] == "gate" and e["old_value"]["verb"] == "propose_change"]
    assert events[0]["new_value"]["prompt_version"] == "v6.4"


def test_5_a_plain_cancel_gets_todays_verdict(tmp_path):
    verdicts = []
    for prompt in (PROMPT_V6_3, PROMPT_V6_4):
        session, model = o17a._session(tmp_path / prompt, "D1", o17a.J06, {"chat-D1-1-care": o17a.CANCEL_CLEAN},
                                       prompt=prompt)
        session.say("just cancel the bundle")
        verdicts.append(o17a._gates(session._events(), "chat-D1-1"))
    assert verdicts[0] == verdicts[1] == [("chat-D1-1-care", gate.ALLOW)]
