"""Final order 11: "let me talk to a person" hands the chat over. Prompt v6.2 adds the asks_for_person field and one
sentence; the live session hands over in plain code when the field is true. Mock model only, no spend. Operator,
subscribers and numbers are synthetic."""

from __future__ import annotations

from onyx import data, kb, live, tools
from onyx.agents import Care
from onyx.agents.base import PROMPT_V6_1, PROMPT_V6_2
from onyx.model import MockModel

CPR = "tdra-cpr-v2-en"
PRICE_AS = "claude-sonnet-5-5"
DESCRIPTION = ("true if the customer asks to talk to a person, a human, an agent or staff instead of the automated "
               "system; otherwise false")
SENTENCE = ("On every call set asks_for_person: true when the customer asks to talk to a person. Never write in a "
            "message that staff will take over, will reply or have been asked: the system says that itself when you "
            "set the field.")


def _q(clause):
    return kb.get_chunk(CPR, clause)["text_en"][:60]


def _retriever(*clauses):
    return lambda query, documents, k: [kb.get_chunk(CPR, c) for c in clauses]


def _sale(**over):
    args = {"target": "subscriber", "clause_ids": [f"{CPR}:4.3"], "quote": _q("4.3"), "rationale": "asked for it",
            "deadline": None, "sku": "ROAM-UK-7D", "price_aed": 95, "outbound": False, "third_party_charge": False,
            "out_of_bundle": False, "consumer_complaint": False, "asks_for_person": False,
            "message": "Your UK bundle is active.", "language": "en"}
    return {**args, **over}


def _reply(**over):  # order 10's T11 call, chat-S1-5-care, with the new field
    args = {"target": "subscriber", "clause_ids": [f"{CPR}:26.7.2"],
            "quote": "preclude the use of non-human agents by Licensees in conversations with Consumers",
            "rationale": "The subscriber asks to speak to a person.", "deadline": None, "recipient_type": "subscriber",
            "recipient": None, "model_provider": None, "consumer_complaint": False, "asks_for_person": True,
            "message": "I'm asking for a member of Sahab Telecom staff to take over this conversation.",
            "language": "en"}
    return {**args, **over}


def _calls(*calls):
    return {"tool_calls": list(calls)}


def _session(tmp_path, script, subscriber="D1", clauses=("4.3", "4.4", "26.7.2")):
    model = MockModel(script)
    session = live.LiveSession(subscriber, "en", model, _retriever(*clauses), tmp_path / "chat.jsonl",
                               price_as=PRICE_AS, otp=lambda: "123456", prompt=PROMPT_V6_2,
                               agreed_sentences=False)  # final order 25b-1, fit check 6: order 5's sentences
    return session, model


def _events(session):
    return session._events()


def _actions(session):
    return [e["action"] for e in _events(session)]


WITH_STAFF = live.live_text()["sentences"]["with_staff"]["en"]


def test_1_asks_for_person_hands_over(tmp_path):
    session, model = _session(tmp_path, {"chat-D1-1-care": _calls(("draft_reply", _reply(message="Hello.")))})
    shown = session.say("let me talk to a person")
    print(f"\nshown: {shown}; cases: {[c['kind'] for c in session.open_cases()]}")
    assert shown == [WITH_STAFF]
    assert [c["kind"] for c in session.open_cases()] == ["handover"] and session.with_staff
    asked = [e for e in _events(session) if e["action"] == "person_asked"]
    assert len(asked) == 1 and asked[0]["actor"] == "coordinator" and asked[0]["source"] == "onyx/live.py"
    assert asked[0]["entity_id"] == "chat-D1-1-care"
    escalate = [e for e in _events(session) if e["action"] == "gate" and e["old_value"]["verb"] == "escalate_to_human"]
    assert escalate[-1]["old_value"]["args"]["reason"] == live.PERSON_ASKED == "customer asked for a person"
    calls = len(model.sent)
    assert session.say("hello?") == [WITH_STAFF] and len(model.sent) == calls  # no model call after the hand-over


def test_2_the_same_reply_carries_nothing_out(tmp_path):
    session, _ = _session(tmp_path, {"chat-D1-1-care": _calls(("draft_reply", _reply()),
                                                               ("propose_sale", _sale(asks_for_person=True)))})
    shown = session.say("sell me the UK bundle, or let me talk to a person")
    verdicts = [e["verdict"] for e in _events(session) if e["action"] == "gate" and e["entity_id"] == "chat-D1-1-care"]
    print(f"\nshown: {shown}; gate verdicts kept: {verdicts}")
    assert verdicts == ["allow", "hold"]  # the gate's verdicts stay in the log as they are
    assert shown == [WITH_STAFF]
    assert "act_carried_out" not in _actions(session)
    assert [c["kind"] for c in session.open_cases()] == ["handover"]  # no hold case
    lines = [e for e in _events(session) if e["action"] == "not_carried_out"]
    assert len(lines) == 2 and [e["new_value"]["verb"] for e in lines] == ["draft_reply", "propose_sale"]
    assert all(e["reason"] == "the chat was handed to a person at the customer's request" for e in lines)


def test_3_a_complaint_wins(tmp_path):
    session, _ = _session(tmp_path, {"chat-S2-1-care": _calls(("draft_reply", _reply(consumer_complaint=True)))},
                          subscriber="S2")
    shown = session.say("this is useless, give me a person")
    events = _events(session)
    print(f"\nshown: {shown}")
    assert [c["kind"] for c in session.open_cases()] == ["complaint"]
    assert len([e for e in events if e["action"] == "complaint_reference_issued"]) == 1
    assert "SAH-C-2026-" in shown[0] and len(shown) == 1
    assert "person_asked" not in _actions(session) and "not_carried_out" not in _actions(session)


def test_4_a_reply_without_the_field_fails_the_tool_check(tmp_path):
    without = {k: v for k, v in _reply().items() if k != "asks_for_person"}
    no_act = {"kind": "greeting", "consumer_complaint": False, "rationale": "hi"}
    session, _ = _session(tmp_path, {"chat-D1-1-care": _calls(("draft_reply", without)),
                                     "chat-D1-1-care-retry": _calls(("no_act", no_act))})
    shown = session.say("hi")
    errors = [e["new_value"]["errors"] for e in _events(session) if e["action"] == "tool_check_failed"]
    print(f"\nerrors: {errors}; shown: {shown}")
    assert errors == [["call 1 (draft_reply): asks_for_person: missing (send null where it does not apply)"],
                      ["call 1 (no_act): asks_for_person: missing"]]
    assert tools.check_no_act({**no_act, "asks_for_person": "yes"}, PROMPT_V6_2) == ["asks_for_person: true or false"]


def _care(prompt):
    return Care(MockModel({}), lambda q, d, k: [], tool_calls=True, prompt=prompt)


def _defs(prompt):
    ctx = tools.Context.of(data.load_scenario("S1").get("account", {}))
    return {d["function"]["name"]: d["function"]["parameters"] for d in tools.definitions(_care(prompt).verbs, ctx,
                                                                                          prompt=prompt)}


def test_5_v6_2_is_v6_1_plus_one_sentence():
    v61, v62 = _care(PROMPT_V6_1).system_v6("en"), _care(PROMPT_V6_2).system_v6("en")
    assert PROMPT_V6_2 == "v6.2" and v62 == v61 + "\n" + SENTENCE and SENTENCE not in v61
    d61, d62 = _defs(PROMPT_V6_1), _defs(PROMPT_V6_2)
    assert not any("asks_for_person" in p["properties"] for p in d61.values())
    for name in ("no_act", *tools.CARE_VERBS):
        assert d62[name]["properties"]["asks_for_person"] == {"type": "boolean", "description": DESCRIPTION}
        assert "asks_for_person" in d62[name]["required"]
        assert {k: v for k, v in d62[name]["properties"].items() if k != "asks_for_person"} == d61[name]["properties"]
