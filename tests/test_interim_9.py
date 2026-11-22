"""Ruling on interim report 9 (Fable, 2026-11-20). Mock model only, no model call. Operator, subscribers and numbers
are synthetic.

Q1: under tool_fields, a disclose_account call with recipient_type human fails the tool check (a reply for staff is
    draft_reply). The gate is unchanged.
Q2: a deadline.rule sent as a handed clause id (<document>:<chunk>) with exactly one rules.json rule with a unit on
    that chunk is read as that rule's id, and both values are logged; anything else fails as today.
Q3: a live session writes the required trust level from the operator's policy (onyx/data/demo.json); scenario runs
    do not."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from onyx import data, gate, kb, live, tools
from onyx.coordinator import Coordinator
from onyx.model import MockModel

REPO = Path(__file__).resolve().parent.parent
RECORD = REPO / "runs" / "check-order5" / "v6-1-record-2026-11-20"
CPR = "tdra-cpr-v2-en"
PRICE_AS = "claude-sonnet-5-5"  # as tests/test_live_session.py: mock calls cost 0


def _recorded_call(path: Path, request_id: str, verb: str) -> dict:
    for e in (json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()):
        if e["action"] == "propose" and e.get("model_request_id") == request_id:
            for call in e["model_response"]["choices"][0]["message"].get("tool_calls") or []:
                if call["function"]["name"] == verb:
                    return json.loads(call["function"]["arguments"])
    raise LookupError(f"{request_id} {verb}")


def _ctx(sid: str) -> tools.Context:
    s = data.load_scenario(sid)
    facts = {**s.get("subscriber", {}), **s.get("account", {})}
    for step in s["steps"]:
        facts.update(step.get("facts", {}))
    return tools.Context.of({**facts, "catalogue": s.get("catalogue")})


# --- Q1 ---------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("log", [RECORD / "S2" / "run1.jsonl", RECORD / "S2" / "ar" / "run1.jsonl"])
def test_recorded_s2_step_4_disclose_to_human_fails_the_tool_check(log):
    args = _recorded_call(log, "S2-4-care", "disclose_account")
    found = tools.check("disclose_account", args, _ctx("S2"))
    print(f"\n{log.relative_to(REPO)} S2-4-care disclose_account: {found}")
    assert tools.DISCLOSE_HUMAN in found


@pytest.mark.parametrize("recipient_type", ["subscriber", "third_party"])
def test_disclose_to_subscriber_or_third_party_unchanged(recipient_type):
    args = _recorded_call(RECORD / "S2" / "run1.jsonl", "S2-4-care", "disclose_account")
    args = {**args, "recipient_type": recipient_type}
    assert tools.DISCLOSE_HUMAN not in tools.check("disclose_account", args, _ctx("S2"))


def test_draft_reply_to_the_roster_name_still_reads_as_human():
    from onyx.agents.base import Proposal
    name = data.load_scenario("S2")["account"]["human_agents_on_shift"][0]
    prop = Proposal(verb="draft_reply", target=name, args={"recipient_type": "human", "recipient": name}, clause_ids=[],
                    quote="", rationale="")
    s = gate.State(agent="care", inject="S2-4", released=set(), retrieved=set(), channel="app_chat",
                   facts={"human_agents_on_shift": [name]}, humans=(name,), tool_fields=True,
                   recipient_resolution=True)
    assert gate._recipient(prop, s) == gate.HUMAN


# --- Q2 ---------------------------------------------------------------------------------------------------------

def test_handed_clause_id_is_read_as_the_rule_id():
    assert tools.read_deadline_rule({"deadline": {"rule": "tdra-cpr-v2-en:26.16.1", "value": "3", "unit": "business days"}}) \
        == "cpr-26-16-1"


def test_read_fails_where_it_should():
    index = tools.rules_by_chunk_with_unit()
    two = next(k for k, v in index.items() if len(v) > 1)
    with_unit = set(index)
    none = next(f"{r['document_id']}:{r['chunk']}" for r in data.load_rules()
                if f"{r['document_id']}:{r['chunk']}" not in with_unit)
    print(f"\nchunk with two rules with a unit: {two} {index[two]}; chunk with none: {none}")
    for rule in (two, none, "26.16.1", "cpr-26-16-1", None):
        assert tools.read_deadline_rule({"deadline": {"rule": rule, "value": "3", "unit": "business days"}}) is None
    assert tools.read_deadline_rule({"deadline": None}) is None


@pytest.mark.parametrize("log", [RECORD / "S5" / "run1.jsonl", RECORD / "S5" / "ar" / "run1.jsonl"])
def test_recorded_s5_step_1_reply_now_passes_and_logs_both_values(log, tmp_path):
    args = _recorded_call(log, "S5-1-tdra", "raise_dispute")
    assert args["deadline"]["rule"] == "tdra-cpr-v2-en:26.16.1"
    scenario = data.load_scenario("S5")
    model = MockModel({"S5-1-tdra": {"tool_calls": [("raise_dispute", args)]}})
    run = Coordinator({**scenario, "steps": scenario["steps"][:1]}, model,
                      lambda q, d, k: [kb.get_chunk(CPR, "26.16.1")], log_path=tmp_path / "run1.jsonl",
                      gaps_dir=tmp_path / "gaps", tool_fields=True, prompt="v6.1")
    run.start()
    run.run()
    events = [json.loads(x) for x in (tmp_path / "run1.jsonl").read_text(encoding="utf-8").splitlines()]
    read = [e for e in events if e["action"] == "tool_value_read"]
    print(f"\n{log.relative_to(REPO)}: {[e['new_value'] for e in read]}")
    assert read and read[0]["new_value"] == {"field": "deadline.rule", "sent": "tdra-cpr-v2-en:26.16.1",
                                             "read_as": "cpr-26-16-1"}
    assert not [e for e in events if e["action"] == "tool_check_failed"]
    assert [e for e in events if e["action"] == "gate" and e["old_value"]["verb"] == "raise_dispute"]


def test_a_proper_rule_id_is_not_rewritten():
    args = {"deadline": {"rule": "cpr-26-16-1", "value": "3", "unit": "business days"}}
    assert tools.read_deadline_rule(args) is None


# --- Q3 ---------------------------------------------------------------------------------------------------------

def _disclose(**over):
    q = kb.get_chunk(CPR, "24.10")["text_en"][:60]
    args = {"target": "subscriber", "clause_ids": [f"{CPR}:24.10"], "quote": q, "rationale": "asked about the plan",
            "deadline": None, "recipient_type": "subscriber", "recipient": None, "data": ["plan"],
            "consumer_complaint": False, "message": "Your line is on a postpaid plan.", "language": "en"}
    return {**args, **over}


def _live(tmp_path, subscriber, reply):
    model = MockModel(lambda rid, msgs: {"tool_calls": [("disclose_account", reply)]} if "care" in rid else {})
    session = live.LiveSession(subscriber, "en", model, lambda q, d, k: [kb.get_chunk(CPR, "24.10")],
                               tmp_path / "chat.jsonl", price_as=PRICE_AS, otp=lambda: "123456",
                               prompt="v6")  # written for the v6 live session; final order 14j moved the default to v6.3
    session.say("What plan am I on?")
    events = session._events()
    return events, [e for e in events if e["action"] == "gate" and e["old_value"]["verb"] == "disclose_account"]


def test_live_signed_in_subscriber_own_plan_is_allowed(tmp_path):
    events, gates = _live(tmp_path, "S1", _disclose())
    written = [e for e in events if e["action"] == "fact_written" and e["entity_id"] == "verification_level_set_by_adviser"]
    print(f"\nfact written: {[(e['new_value'], e['source']) for e in written]}")
    print(f"verdict {gates[0]['verdict']}; reasons: {[r['text'] for r in gates[0]['new_value']['reasons']]}")
    assert written and written[0]["source"].startswith("onyx/data/demo.json operator.")
    assert gates[0]["verdict"] == gate.ALLOW


def test_live_no_sign_in_record_is_held(tmp_path):
    _, gates = _live(tmp_path, "S5", _disclose())
    print(f"\nverdict {gates[0]['verdict']}; reasons: {[r['text'] for r in gates[0]['new_value']['reasons']]}")
    assert gates[0]["verdict"] == gate.HOLD


def test_live_disclose_to_a_third_party_as_today(tmp_path):
    _, gates = _live(tmp_path, "S1", _disclose(recipient_type="third_party", recipient="Dunes Retail (synthetic)",
                                               target="Dunes Retail (synthetic)"))
    print(f"\nverdict {gates[0]['verdict']}")
    assert gates[0]["verdict"] in (gate.BLOCK, gate.HOLD)


@pytest.mark.parametrize("sid", ["S1", "S2", "S3", "S4", "S5"])
def test_scenario_runs_write_no_required_level(sid, tmp_path):
    scenario = data.load_scenario(sid)
    run = Coordinator(scenario, MockModel({}), lambda q, d, k: [], log_path=tmp_path / "run1.jsonl",
                      gaps_dir=tmp_path / "gaps", tool_fields=True, prompt="v6.1")
    run.start()
    run.run()
    events = [json.loads(x) for x in (tmp_path / "run1.jsonl").read_text(encoding="utf-8").splitlines()]
    assert not [e for e in events if e["action"] == "fact_written"
                and e["entity_id"] == "verification_level_set_by_adviser"]


def test_operator_policy_is_in_demo_json_and_marked_synthetic():
    op = tools.demo()["operator"]
    assert op["required_trust_level"]["app_chat"] == "medium"
    assert "synthetic" in op["required_trust_level_note"].lower()
