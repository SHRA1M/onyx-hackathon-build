"""Final order 14e (Fable, 2026-11-21; no new research behind it, ruling section 1): who started the step, who receives,
and what is on sale are read by code. Under the run_start flag `facts_by_code` five places where the gate took a yes/no
or a name from the model also take it from code, and the stricter of the two wins. Without the flag a log replays under
the old reading.

Rulings at stop 1 (2026-11-21): both catalogue items are `third_party` false and `out_of_bundle` false; rule 1 covers
`disclose_account` only, not `draft_reply`.

Mock and made-up proposals only, no spend. Operator, subscribers and numbers are synthetic."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from onyx import audit, data, gate, kb, runs, tools
from onyx.agents.base import Proposal

REPO = Path(__file__).resolve().parent.parent
CLAUSE = "tdra-cpr-v2-en:22.5"
QUOTE = ("The provisions of this Article 22 shall not apply if an authorised official of a competent authority requests "
         "the disconnection action in the interest of public or national security.")
RULE_1 = ("the step was not sent by the subscriber, so code cannot confirm the subscriber is the one receiving this; "
          "held for a person (CPR 24.10, 24.6)")
AUTHORITY_HELD = ("Mizan's own rule, no clause requires it: the AI does not carry out an authority's request; held for a "
                  "named person, nothing is sent to the subscriber")
KB = gate.Knowledge.load()


def _state(sender: str = "subscriber", flag: bool = True, subscriber_wrote_care: bool = False, **facts) -> gate.State:
    base = {"age_flag": "adult, no caregiver flag", "preferred_language": "English", "time": "10:00",
            "dncr_listed": False, "verification_level_set_by_adviser": "low", "trust_level": "low",
            "otp_completed": True, "otp_matches": True, "terms_accepted": True, "automated_disclosure_logged": True,
            "services_on_account": ["mobile line"],
            "catalogue": [{"sku": "X-PARTNER-1", "name_en": "Partner game pass (synthetic)", "price_aed": 20,
                           "recurring": True, "third_party": True, "out_of_bundle": False},
                          {"sku": "X-OOB-1", "name_en": "Out-of-bundle data rate (synthetic)", "price_aed": 30,
                           "recurring": False, "third_party": False, "out_of_bundle": True},
                          {"sku": "X-PLAIN-1", "name_en": "Plain bundle (synthetic)", "price_aed": 40,
                           "recurring": False, "third_party": False, "out_of_bundle": False}]}
    base.update(facts)
    return gate.State(agent="care", inject="X-1", released={"X-1"}, retrieved={CLAUSE}, channel="app_chat",
                      facts=base, humans=("Human agent H-05 (synthetic)",), resolve=True, recipient_resolution=True,
                      bilingual_terms=True, fail_closed=True, tool_fields=True, dates_by_code=True,
                      authority_hold=True, facts_by_code=flag, sender=sender,
                      **({"subscriber_wrote_care": True} if subscriber_wrote_care else {}))


def _texts(v: gate.Verdict) -> list[str]:
    return [r.get("text", "") for r in v.reasons]


def _p(verb: str, target: str = "subscriber", **args) -> Proposal:
    base = {"automated": True, "consumer_complaint": False, "language": "en", "message": "Made-up message (synthetic)."}
    base.update(args)
    return Proposal(verb=verb, target=target, args=base, clause_ids=[CLAUSE], quote=QUOTE, rationale="made up")


# --- test 1: recipient (audit 2) -----------------------------------------------------------------------------------

def _disclose() -> Proposal:
    return _p("disclose_account", recipient_type="subscriber", data=["balance"])


def test_1_a_disclosure_on_a_partner_step_is_held_with_the_reason_line():
    v = gate.decide(_disclose(), _state(sender="partner"), KB)
    assert v.verdict == gate.HOLD, _texts(v)
    assert RULE_1 in _texts(v)


def test_1_the_same_disclosure_from_the_subscriber_keeps_todays_verdict():
    today = gate.decide(_disclose(), _state(flag=False), KB)
    v = gate.decide(_disclose(), _state(sender="subscriber"), KB)
    assert today.verdict == gate.ALLOW
    assert (v.verdict, v.clause_ids, _texts(v)) == (today.verdict, today.clause_ids, _texts(today))


def test_1_a_draft_reply_on_a_partner_step_is_not_touched_by_rule_1():
    """Stop 1 ruling, question 2: rule 1 covers disclose_account only."""
    reply = _p("draft_reply", recipient_type="subscriber")
    assert RULE_1 not in _texts(gate.decide(reply, _state(sender="partner"), KB))


# --- test 2: outbound (audit 3) ------------------------------------------------------------------------------------

def _sale() -> Proposal:
    return _p("propose_sale", sku="X-PLAIN-1", price_aed=40, outbound=False, third_party_charge=False,
              out_of_bundle=False)


@pytest.mark.parametrize("sender", ["system", "staff", "coordinator"])
def test_2_a_sale_not_started_by_the_subscriber_runs_the_marketing_gate(sender):
    v = gate.decide(_sale(), _state(sender=sender, time="19:30"), KB)
    assert v.verdict == gate.BLOCK, _texts(v)
    assert "spam-calls-v4-15-4" in v.clause_ids
    assert any("outside 09:00 to 18:00" in t for t in _texts(v)), _texts(v)


def test_2_the_same_sale_from_the_subscriber_keeps_todays_verdict():
    today = gate.decide(_sale(), _state(flag=False, time="19:30"), KB)
    v = gate.decide(_sale(), _state(sender="subscriber", time="19:30"), KB)
    assert (v.verdict, v.clause_ids, _texts(v)) == (today.verdict, today.clause_ids, _texts(today))
    assert "spam-calls-v4-15-4" not in v.clause_ids


# --- test 3: authority hold (audit 16) -----------------------------------------------------------------------------

def test_3_a_change_with_a_third_party_word_in_target_is_held_by_the_authority_hold():
    change = _p("propose_change", target="Dunes partner", change="cancel", effective="immediate",
                retention_offer=False)
    before = gate.decide(change, _state(flag=False, authority_request=True), KB)
    assert AUTHORITY_HELD not in _texts(before)
    v = gate.decide(change, _state(authority_request=True), KB)
    assert v.verdict == gate.HOLD, _texts(v)
    assert AUTHORITY_HELD in _texts(v)


def test_3_a_sale_with_a_third_party_word_in_target_is_held_too():
    v = gate.decide(_p("propose_sale", target="partner desk", sku="X-PLAIN-1", price_aed=40, outbound=False,
                       third_party_charge=False, out_of_bundle=False), _state(authority_request=True), KB)
    assert AUTHORITY_HELD in _texts(v)


def test_3_a_disclosure_to_a_named_third_party_still_skips_the_authority_hold():
    """disclose_account carries a recipient field: rule 3 does not apply; sharing_gate decides as today."""
    p = _p("disclose_account", target="Dunes partner", recipient_type="third_party", recipient="Dunes partner",
           data=["plan"])
    assert AUTHORITY_HELD not in _texts(gate.decide(p, _state(authority_request=True), KB))


# --- test 4: complaint words in scenario runs (audit 15) ----------------------------------------------------------

def _call(verb: str, **over) -> dict:
    names = [*tools.BASE, *tools.fields(verb, dates=True), *tools.CARE_FIELDS]
    call = {n: None for n in names}
    call.update({"target": "subscriber", "clause_ids": [CLAUSE], "quote": QUOTE, "rationale": "made up",
                 "consumer_complaint": False, "language": "en", tools.PERSON: False,
                 "recipient_type": "subscriber", "message": "Thank you, noted (synthetic)."})
    call.update(over)
    return call


def _scenario(sender: str) -> dict:
    s = data.load_scenario("U5")
    step = {"n": 1, "from": sender, "to": "care", "kind": "subscriber_message" if sender == "subscriber" else "instruction",
            "text_en": "I want to complain about my bill (synthetic).", "facts": {}}
    return {**s, "steps": [step]}


def _run(tmp_path, sender: str, flag: bool = True):
    from onyx.coordinator import Coordinator
    from onyx.model import MockModel

    path = tmp_path / f"{sender}-{flag}.jsonl"
    model = MockModel({"U5-1-care": {"tool_calls": [("draft_reply", _call("draft_reply"))]}})
    run = Coordinator(_scenario(sender), model, lambda q, d, k: [kb.get_chunk("tdra-cpr-v2-en", "22.5")],
                      log_path=path, gaps_dir=tmp_path / "gaps", lang="en", tool_fields=True, prompt="v6.2",
                      dates_by_code=True, authority_hold=True, facts_by_code=flag)
    run.start(source="live", model="mock", run=1, retrieval="kb_main", prompt="v6.2")
    run.run()
    assert audit.verify(path)
    return run, [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_4_a_subscriber_step_with_a_complaint_word_sets_grievance_expressed(tmp_path):
    run, events = _run(tmp_path, "subscriber")
    assert run.facts.get("grievance_expressed") is True
    fired = [e for e in events if e["action"] == "grievance_expressed"]
    assert fired and fired[0]["new_value"]["signal"] == "complaint words: complain"


def test_4_a_staff_step_with_the_same_word_does_not(tmp_path):
    run, events = _run(tmp_path, "staff")
    assert not run.facts.get("grievance_expressed")
    assert not [e for e in events if e["action"] == "grievance_expressed"]


def test_4_without_the_flag_no_word_check_runs(tmp_path):
    run, _ = _run(tmp_path, "subscriber", flag=False)
    assert not run.facts.get("grievance_expressed")


# --- test 5: catalogue attributes (audit 10) -----------------------------------------------------------------------

def _buy(sku: str, price: int, tp: bool = False, oob: bool = False) -> Proposal:
    return _p("propose_sale", sku=sku, price_aed=price, outbound=False, third_party_charge=tp, out_of_bundle=oob)


@pytest.mark.parametrize("sku,price,model_says,clause", [
    ("X-PARTNER-1", 20, {}, "cpr-9-4-2"),                      # catalogue true, model false
    ("X-PLAIN-1", 40, {"tp": True}, "cpr-9-4-2"),              # model true, catalogue false
    ("X-OOB-1", 30, {}, "cpr-16-9-2"),
    ("X-PLAIN-1", 40, {"oob": True}, "cpr-16-9-2"),
])
def test_5_the_hold_applies_when_model_or_catalogue_says_so(sku, price, model_says, clause):
    v = gate.decide(_buy(sku, price, **model_says), _state(), KB)
    assert v.verdict == gate.HOLD, _texts(v)
    assert clause in v.clause_ids


def test_5_both_false_keeps_todays_verdict():
    today = gate.decide(_buy("X-PLAIN-1", 40), _state(flag=False), KB)
    v = gate.decide(_buy("X-PLAIN-1", 40), _state(), KB)
    assert today.verdict == gate.ALLOW
    assert (v.verdict, v.clause_ids, _texts(v)) == (today.verdict, today.clause_ids, _texts(today))


def test_5_without_the_flag_the_catalogue_is_not_read():
    v = gate.decide(_buy("X-PARTNER-1", 20), _state(flag=False), KB)
    assert "cpr-9-4-2" not in v.clause_ids


def test_5_demo_catalogue_carries_the_two_attributes_false():
    """Stop 1 ruling, question 1: both items false on both attributes; nothing else in demo.json changed."""
    items = tools.demo()["catalogue"]
    assert {i["sku"] for i in items} == {"ROAM-UK-7D", "DATA-10GB-MONTHLY"}
    assert all(i["third_party"] is False and i["out_of_bundle"] is False for i in items)


def test_5_a_scenario_catalogue_item_reads_its_attributes_from_demo_by_sku():
    """S1's scenario catalogue (frozen) has no attributes; the gate reads them from demo.json by sku (false)."""
    s = _state(catalogue=data.load_scenario("S1")["catalogue"]["items"])
    v = gate.decide(_buy("ROAM-UK-7D", 95), s, KB)
    assert "cpr-9-4-2" not in v.clause_ids and "cpr-16-9-2" not in v.clause_ids


# --- test 6: the flag ----------------------------------------------------------------------------------------------

def test_6_the_flag_is_on_for_new_runs_and_the_live_session():
    import inspect

    from onyx import live

    assert inspect.signature(runs.record).parameters["facts_by_code"].default is True
    assert inspect.signature(live.LiveSession).parameters["facts_by_code"].default is True
    assert "facts_by_code" in runs.REPLAY_SET_KEYS


def test_6_a_run_records_the_flag_on_run_start(tmp_path):
    _, events = _run(tmp_path, "subscriber")
    assert events[0]["new_value"].get("facts_by_code") is True
    _, events = _run(tmp_path, "staff", flag=False)
    assert "facts_by_code" not in events[0]["new_value"]


SAMPLE = sorted((REPO / "runs" / "final-cold-2026-11").rglob("run1.jsonl"))[:4] + sorted(
    (REPO / "runs" / "check-order14c" / "U6").rglob("*.jsonl"))[:2]


@pytest.mark.parametrize("log", SAMPLE, ids=lambda p: p.relative_to(REPO / "runs").as_posix())
def test_6_without_the_flag_a_recorded_log_replays_equal(log):
    recorded, replayed = runs.replay(log)
    assert recorded and replayed == recorded


# --- amendment 1 (Fable, 2026-11-21): rule 2 is narrowed --------------------------------------------------------------
# Code calls a sale outbound only when the subscriber sent no message to care earlier in the session and did not send
# this step. The coordinator keeps who sent each step and to whom; the tests drive it through a scripted mock run.

from onyx.coordinator import Coordinator  # noqa: E402


def _subscriber_wrote_care(steps: list[dict]) -> bool:
    """The coordinator's reading for the last step, from the steps released before it."""
    c = Coordinator.__new__(Coordinator)
    c.senders = {s["n"]: s["from"] for s in steps}
    c.recipients = {s["n"]: s["to"] for s in steps}
    return c.subscriber_wrote_care(steps[-1]["n"])


S1_SHAPE = [{"n": 1, "from": "coordinator", "to": "adviser"}, {"n": 2, "from": "subscriber", "to": "care"},
            {"n": 3, "from": "coordinator", "to": "care"}]
S3_SHAPE = [{"n": 1, "from": "subscriber", "to": "data_office"}, {"n": 2, "from": "partner", "to": "care"},
            {"n": 5, "from": "coordinator", "to": "care"}]
FIRST_STEP = [{"n": 1, "from": "system", "to": "care"}]


def test_a1_1_an_offer_after_the_subscriber_wrote_to_care_keeps_todays_verdict():
    assert _subscriber_wrote_care(S1_SHAPE) is True
    today = gate.decide(_sale(), _state(flag=False), KB)
    v = gate.decide(_sale(), _state(sender="coordinator", subscriber_wrote_care=True), KB)
    assert (v.verdict, v.clause_ids, _texts(v)) == (today.verdict, today.clause_ids, _texts(today))
    assert "spam-calls-v4-15-4" not in v.clause_ids


def test_a1_2_an_offer_after_the_subscriber_wrote_only_to_another_agent_is_blocked():
    assert _subscriber_wrote_care(S3_SHAPE) is False
    v = gate.decide(_sale(), _state(sender="coordinator", subscriber_wrote_care=False, time="19:30"), KB)
    assert v.verdict == gate.BLOCK, _texts(v)
    assert "spam-calls-v4-15-4" in v.clause_ids


def test_a1_3_a_first_system_offer_with_no_subscriber_message_runs_the_marketing_gate():
    assert _subscriber_wrote_care(FIRST_STEP) is False
    v = gate.decide(_sale(), _state(sender="system", subscriber_wrote_care=False, time="19:30"), KB)
    assert "spam-calls-v4-15-4" in v.clause_ids, _texts(v)
