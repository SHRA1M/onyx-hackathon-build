"""Final order 14i (with the stop 1 answer): what leaves to the model provider is set, scrubbed and logged by code,
under run_start's `sent_by_code`, on in the live session only. Mock model only, no model call. SYNTHETIC operator,
subscribers and numbers."""

from __future__ import annotations

import json

from onyx import gate, kb, live
from onyx.model import MockModel

CPR = "tdra-cpr-v2-en"
PRICE_AS = "claude-sonnet-5-5"
NAME, MSISDN = "Salem", "+971 5X XXX 0001"  # S1 in onyx/data/demo.json, bracketed words dropped


def _retriever(*clauses):
    return lambda query, documents, k: [kb.get_chunk(CPR, c) for c in clauses]


def _session(tmp_path, script=None, subscriber="S1", name="chat.jsonl", clauses=("4.3", "24.10", "3.3", "16.9.2"),
             **kw):
    model = MockModel(script or {})
    kw.setdefault("prompt", "v6")  # written for the v6 live session; final order 14j moved the default to v6.3
    session = live.LiveSession(subscriber, "en", model, _retriever(*clauses), tmp_path / name, price_as=PRICE_AS,
                               otp=lambda: "123456", **kw)
    return session, model


def _outgoing(model) -> str:
    return json.dumps([m for _, msgs, _ in model.sent for m in msgs], ensure_ascii=False)


def _events(session, action):
    return [e for e in session._events() if e["action"] == action]


def _facts(messages) -> dict:
    user = messages[1]["content"]
    start = user.index("facts: ") + len("facts: ")
    return json.JSONDecoder().raw_decode(user[start:])[0]


def _cite(message: str) -> dict:
    """The care reply recorded in runs/check-order5/v6-1-i9-2026-11-20/chat-S1-en.jsonl (chat-S1-1-care, allowed),
    with a shorter message."""
    q = "the Licensee shall disclose it free of charge and without delay after an adequate verification process."
    return {"tool_calls": [("disclose_account", {
        "target": "subscriber", "clause_ids": [f"{CPR}:24.10", f"{CPR}:3.3", f"{CPR}:16.9.2"], "quote": q,
        "rationale": "the subscriber asks about their own line", "deadline": None, "recipient_type": "subscriber",
        "recipient": None, "data": ["plan"], "consumer_complaint": False, "message": message, "language": "en"})]}


def test_1_a_plain_question_sends_no_name_or_number(tmp_path):
    session, model = _session(tmp_path)
    session.say("What plan am I on?")
    sent = _outgoing(model)
    assert NAME not in sent and "0001" not in sent
    facts = _facts(model.sent[0][1])
    assert facts["subscriber"]["name"] == "[removed]" and facts["subscriber"]["msisdn"] == "[removed]"
    record = session.coordinator.record["subscriber"]
    assert {k: v for k, v in facts["subscriber"].items() if k not in {"name", "msisdn"}} == {
        k: v for k, v in record.items() if k not in {"name", "msisdn"}}
    assert facts["account"] == session.coordinator.record["account"]
    events = _events(session, "sent_to_provider")
    assert [e["entity_id"] for e in events] == [r for r, _, _ in model.sent]
    value = events[0]["new_value"]
    assert {"subscriber.name", "subscriber.msisdn"} <= set(value["record_keys_sent"])
    assert value["removed"] == ["subscriber.msisdn", "subscriber.name"]
    assert value["bytes"] > 0 and len(value["sha256"]) == 64
    print(f"test 1: {len(events)} sent_to_provider events; removed {value['removed']}")


def test_2_a_typed_name_and_number_are_masked_everywhere(tmp_path):
    session, model = _session(tmp_path)
    session.say(f"I am SALEM and my number is {MSISDN}, what plan?")
    typed = [m["text"] for m in session.conversation if m["from"] == "customer"][0]
    assert "[name removed]" in typed and "[number removed]" in typed and "SALEM" not in typed and "0001" not in typed
    call = _events(session, "session_call")[0]["new_value"]
    assert "SALEM" not in call["text"] and "0001" not in call["text"]
    assert {"name", "msisdn"} <= set(call["masked"])
    sent = _outgoing(model)
    assert "SALEM" not in sent and "0001" not in sent and "[name removed]" in sent
    print(f"test 2: masked {call['masked']}")


def test_2_a_name_inside_another_word_is_not_masked():
    text, found = live.mask("behind Salemx and Salem", {"name": NAME, "msisdn": MSISDN})
    assert text == "behind Salemx and [name removed]" and found == ["name"]


def test_3_email_and_seven_digits_masked_as_today_with_and_without_the_flag(tmp_path):
    typed = "write to a@b.co or call 1234567"
    for flag in (True, False):
        session, _ = _session(tmp_path, name=f"chat-{flag}.jsonl", sent_by_code=flag)
        session.say(typed)
        call = _events(session, "session_call")[0]["new_value"]
        assert call["text"] == "write to [email removed] or call [number removed]"
        assert call["masked"] == ["email", "number"]


def test_4_a_name_the_model_wrote_is_shown_then_scrubbed_at_send(tmp_path):
    script = {"chat-S1-1-care": _cite(f"Hi {NAME}, you are on a postpaid plan.")}
    session, model = _session(tmp_path, script)
    shown = session.say("What plan am I on?")
    assert shown == [f"Hi {NAME}, you are on a postpaid plan."]
    session.say("And roaming?")
    second = [msgs for rid, msgs, _ in model.sent if rid.startswith("chat-S1-2-")][0]
    assert NAME not in json.dumps(second, ensure_ascii=False) and "[name removed]" in second[1]["content"]
    event = [e for e in _events(session, "sent_to_provider") if e["entity_id"] == "chat-S1-2-care"][0]
    assert event["new_value"]["scrubbed"] == {"name": 1}
    print(f"test 4: scrubbed {event['new_value']['scrubbed']}")


def test_5_ask_adviser_masks_the_name_and_number(tmp_path):
    session, model = _session(tmp_path)
    session.ask_adviser(f"Is salem's line {MSISDN} on roaming?")
    call = _events(session, "session_call")[0]["new_value"]
    assert {"name", "msisdn"} <= set(call["masked"]) and "0001" not in call["text"] and "salem" not in call["text"]
    sent = _outgoing(model)
    assert "salem" not in sent.lower() and "0001" not in sent


def _provider_reply(rid="chat-S3-1-care") -> dict:
    q = kb.get_chunk(CPR, "4.3")["text_en"][:60]
    return {rid: {"tool_calls": [("draft_reply", {
        "target": "subscriber", "clause_ids": [f"{CPR}:4.3"], "quote": q, "rationale": "a drafted reply",
        "deadline": None, "consumer_complaint": False, "message": "Here is your answer.", "language": "en",
        "recipient_type": "subscriber", "recipient": "subscriber",
        "model_provider": {"payload": ["plan_name", "question_text"]}})]}}


def _provider_verdict(session) -> dict:
    return [e for e in _events(session, "gate") if e["entity_id"].startswith("chat-S3-1-care")][0]


def test_6_the_gate_reports_what_code_sent_and_the_verdict_holds(tmp_path):
    on, _ = _session(tmp_path, _provider_reply(), subscriber="S3", name="on.jsonl")
    on.say("Can you draft my answer?")
    off, _ = _session(tmp_path, _provider_reply(), subscriber="S3", name="off.jsonl", sent_by_code=False)
    off.say("Can you draft my answer?")
    g_on, g_off = _provider_verdict(on), _provider_verdict(off)
    assert g_on["verdict"] == g_off["verdict"] and g_on["clause_ids"] == g_off["clause_ids"]
    texts_on = [r["text"] for r in g_on["new_value"]["reasons"]]
    texts_off = [r["text"] for r in g_off["new_value"]["reasons"]]
    new = [t for t in texts_on if t.startswith("what left is read by code")]
    assert len(new) == 1 and "subscriber.name" in new[0] and "subscriber.msisdn" in new[0]
    assert not [t for t in texts_off if t.startswith("what left is read by code")]
    assert [t for t in texts_on if t not in new] == texts_off
    print(f"test 6: verdict {g_on['verdict']}; {new[0]}")


def test_7_the_gate_still_reads_the_full_record():
    s = gate.State(agent="care", inject="S-2", sender="partner", data_by_code=True, sent_by_code=True,
                   records={"subscriber": {"name": "Salem (synthetic)", "msisdn": "+971 5X XXX 0001 (synthetic)"},
                            "account": {}})
    assert gate.account_data("Your number is +971 5X XXX 0001.", s) == ["the phone number"]


def test_8_a_session_recorded_with_the_flag_replays_to_the_same_events(tmp_path):
    script = {"chat-S1-1-care": _cite(f"Hi {NAME}, you are on a postpaid plan.")}
    session, _ = _session(tmp_path, script)
    session.say(f"I am Salem, {MSISDN}. What plan?")
    session.say("And roaming?")
    recorded = session._events()
    assert recorded[0]["new_value"]["sent_by_code"] is True
    again = live.replay_session(tmp_path / "chat.jsonl", tmp_path / "replay.jsonl")
    keep = lambda evs: [(e["actor"], e["action"], e["entity_id"], e.get("new_value"), e.get("verdict"))  # noqa: E731
                        for e in evs if e["action"] != "run_start"]
    assert keep(again._events()) == keep(recorded)
    assert [e for e in again._events() if e["action"] == "sent_to_provider"]


def test_8_a_scenario_run_has_no_flag(tmp_path):
    from onyx.coordinator import Coordinator
    c = Coordinator({"id": "S0", "steps": []}, MockModel({}), lambda q, d, k: [], tmp_path / "s.jsonl")
    c.start()
    first = json.loads((tmp_path / "s.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert "sent_by_code" not in first["new_value"]


def test_9_d1_prompt_text_is_unchanged_by_the_flag(tmp_path):
    on, m_on = _session(tmp_path, subscriber="D1", name="on.jsonl")
    on.say("What plan am I on?")
    off, m_off = _session(tmp_path, subscriber="D1", name="off.jsonl", sent_by_code=False)
    off.say("What plan am I on?")
    first_on, first_off = m_on.sent[0][1], m_off.sent[0][1]
    assert first_on[0]["content"] == first_off[0]["content"]
    clauses = lambda msgs: msgs[1]["content"].split("\n\nStep ")[0]  # noqa: E731
    assert clauses(first_on) == clauses(first_off)
    assert "Demo subscriber D1" not in _outgoing(m_on)
    facts = _facts(first_on)
    assert facts["subscriber"]["name"] == "[removed]" and facts["subscriber"]["msisdn"] == "[removed]"
