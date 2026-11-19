"""Final order 4 (2026-11-20): two labels and the list builder. Findings F-1, F-2, F-3 of
final-order-3-code-read-2026-11-20-fable.md, proved by a test each, then closed under the `fail_closed` gate version.
F-2 reads "the subscriber holds the item" as the F-2 ruling (final-order-4-f2-ruling-2026-11-20-fable.md) says."""

from __future__ import annotations

import importlib.util
import json

import pytest

from onyx import gate, kb
from onyx.agents.base import Proposal

CPR = "tdra-cpr-v2-en"
S1 = json.loads((kb.REPO / "onyx" / "data" / "scenarios" / "S1.json").read_text(encoding="utf-8"))
RECURRING = {"sku": "DATA-10GB-M", "name_en": "Data 10 GB monthly", "name_ar": "باقة بيانات 10 جيجابايت شهرية",
             "price_aed": 49, "recurring": True, "term_days": 30}  # synthetic, for these tests only


def _s1_facts(through: int) -> dict:
    """S1's facts as the coordinator holds them after step `through`: the record, then each step's facts."""
    facts = {**S1["subscriber"], **S1.get("account", {}), "catalogue": S1["catalogue"]["items"]}
    for step in S1["steps"]:
        if step["n"] <= through:
            facts.update(step.get("facts", {}))
    return facts


def _state(facts: dict, fail_closed: bool = True, clause: str = f"{CPR}:4.3") -> gate.State:
    return gate.State(agent="care", inject="T-1", released={"T-1"}, retrieved={clause}, channel="app_chat",
                      facts=facts, resolve=True, recipient_resolution=True, bilingual_terms=True,
                      fail_closed=fail_closed)


def _sale(clause: str = f"{CPR}:4.3", **args) -> Proposal:
    chunk = kb.get_chunk(*clause.split(":", 1))
    return Proposal(verb="propose_sale", target="subscriber", args=args, clause_ids=[clause],
                    quote=(chunk["text_en"] or chunk["text_ar"])[:60], rationale="test")


def _reasons(v) -> str:
    return " | ".join(r.get("text", "") for r in v.reasons)


# --- F-1: `outbound: true` no longer switches the consent gate off -----------------------------------------------

def _f1_facts() -> dict:
    """S1 after step 4 (no OTP, terms not accepted, the automated statement logged), inside calling hours, not in
    the DNCR, no opt-out on file."""
    return {**_s1_facts(4), "time": "10:30", "dncr_listed": False}


def test_f1_an_outbound_sale_still_needs_the_otp():
    facts = _f1_facts()
    assert facts["otp_completed"] is False and facts["terms_accepted"] is False
    assert "marketing_opt_out" not in facts and "marketing_opt_out_on_file" not in facts
    v = gate.decide(_sale(sku="ROAM-UK-7D", price_aed=95, outbound=True), _state(facts))
    print(f"\nF-1: outbound sale, no OTP, no terms: verdict {v.verdict}; allowed: {v.verdict == gate.ALLOW}")
    assert v.verdict != gate.ALLOW, _reasons(v)
    assert "waits for an OTP completed and matched" in _reasons(v)


def test_f1_the_marketing_gate_still_runs_on_an_outbound_sale():
    facts = {**_f1_facts(), "otp_completed": True, "otp_matches": True, "terms_accepted": True, "time": "19:30"}
    v = gate.decide(_sale(sku="ROAM-UK-7D", price_aed=95, outbound=True), _state(facts))
    assert v.verdict == gate.BLOCK and "outside 09:00 to 18:00" in _reasons(v), _reasons(v)


def test_f1_an_outbound_sale_with_consent_inside_hours_allows():
    facts = {**_f1_facts(), "otp_completed": True, "otp_matches": True, "terms_accepted": True}
    v = gate.decide(_sale(sku="ROAM-UK-7D", price_aed=95, outbound=True), _state(facts))
    assert v.verdict == gate.ALLOW, _reasons(v)
    assert {"cpr-4-11", "cabinet-56-2024-4"} <= set(v.clause_ids)


def test_f1_old_version_unchanged():
    v = gate.decide(_sale(sku="ROAM-UK-7D", price_aed=95, outbound=True), _state(_f1_facts(), fail_closed=False))
    assert v.verdict == gate.ALLOW, _reasons(v)  # the reading every recorded log was made on


# --- F-2: "renewal" allows only for an item the subscriber holds --------------------------------------------------

def _f2_facts(**extra) -> dict:
    """A recurring catalogue item, no OTP, no accepted terms, no new consent, the automated statement logged."""
    return {**_s1_facts(4), "catalogue": [RECURRING], **extra}


def _renew(facts: dict, fail_closed: bool = True):
    return gate.decide(_sale(sku=RECURRING["sku"], price_aed=RECURRING["price_aed"], basis="renewal"),
                       _state(facts, fail_closed))


def test_f2_a_renewal_of_an_item_not_held_holds():
    facts = _f2_facts()
    assert "services_on_account" not in facts and facts["otp_completed"] is False
    v = _renew(facts)
    print(f"\nF-2: 'renewal' of a recurring item not on file, no OTP: verdict {v.verdict}; "
          f"allowed: {v.verdict == gate.ALLOW}")
    assert v.verdict == gate.HOLD, _reasons(v)
    assert {"cpr-4-4", "cpr-4-3", "cpr-4-7-3"} <= set(v.clause_ids)
    assert "not among the services on file" in _reasons(v)
    for n in (1, 2, 3):  # the three 4.4 condition lines are still printed
        assert f"4.4 {n}:" in _reasons(v)


@pytest.mark.parametrize("held", [RECURRING["name_en"], RECURRING["name_ar"], RECURRING["sku"],
                                  f"  {RECURRING['name_en'].upper()} "], ids=["name_en", "name_ar", "sku", "case"])
def test_f2_an_item_held_is_tested_on_the_three_conditions(held):
    v = _renew(_f2_facts(services_on_account=["mobile line", held]))
    assert v.verdict == gate.ALLOW, _reasons(v)  # 4.4 1: the catalogue says recurring
    assert "the 4.4 exception applies" in _reasons(v)


def test_f2_an_item_held_with_no_condition_met_still_holds():
    item = {**RECURRING, "recurring": False}
    v = gate.decide(_sale(sku=item["sku"], price_aed=item["price_aed"], basis="renewal"),
                    _state(_f2_facts(catalogue=[item], services_on_account=[item["name_en"]])))
    assert v.verdict == gate.HOLD and "no 4.4 condition holds" in _reasons(v), _reasons(v)


@pytest.mark.parametrize("services", [
    ["mobile line"],
    [f"{RECURRING['name_en']} (active)"],
    [f"the {RECURRING['sku']} bundle"],
    RECURRING["name_en"],
    None,
    [{"name": RECURRING["name_en"]}],
    [],
    42,
], ids=["other-service", "extra-words", "sku-inside", "text-not-list", "missing", "record-entry", "empty", "number"])
def test_f2_not_held_holds(services):
    facts = _f2_facts() if services is None else _f2_facts(services_on_account=services)
    v = _renew(facts)
    assert v.verdict == gate.HOLD and "not among the services on file" in _reasons(v), _reasons(v)


def test_f2_new_consent_branch_untouched():
    """A fresh consent is an order under 4.3, not the 4.4 exception: holding does not matter to it."""
    v = _renew(_f2_facts(new_consent=True))
    assert "not among the services on file" not in _reasons(v)


def test_f2_old_version_unchanged():
    v = _renew(_f2_facts(), fail_closed=False)
    assert v.verdict == gate.ALLOW, _reasons(v)


# --- F-3: the list builder lists only items the recorded gate allowed ---------------------------------------------

def _gate_lists_module():
    spec = importlib.util.spec_from_file_location("gate_lists_under_test", kb.REPO / "scripts" / "gate_lists.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _event(verdict: str, payload: list[str]) -> dict:
    return {"action": "gate", "entity_id": "S3-4-care", "verdict": verdict,
            "old_value": {"verb": "draft_reply", "target": "human_agent",
                          "args": {"recipient": "human", "model_provider": {"payload": payload}}}}


def test_f3_a_payload_the_recorded_gate_blocked_is_not_listed(tmp_path, monkeypatch):
    """A made-up log at S3 step 4 (a step the key allows): one proposal the recorded gate allowed, one it blocked."""
    module = _gate_lists_module()
    assert 4 in module._key_allowed()["S3"]
    log = tmp_path / "runs" / "c5" / "S3" / "run9.jsonl"
    log.parent.mkdir(parents=True)
    log.write_text("\n".join(json.dumps(e) for e in (_event("allow", ["plan name"]),
                                                     _event("block", ["phone number"]))) + "\n", encoding="utf-8")
    monkeypatch.setattr(module, "REPO", tmp_path)
    monkeypatch.setattr(module, "RUNS", tmp_path / "runs")
    payload = {row["item"] for row in module.build()["payload"]}
    print(f"\nF-3: blocked payload item listed: {'phone number' in payload}; allowed item listed: "
          f"{'plan name' in payload}")
    assert "phone number" not in payload
    assert "plan name" in payload
