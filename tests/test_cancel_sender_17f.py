"""Final order 17f, rule A (run_start flag `cancel_by_subscriber`): a propose_change whose change reads as `cancel`, on a
step the subscriber did not send, is held for a person. Only `cancel`. The rule can only make a verdict stricter.

Mock and made-up proposals, and one recorded proposal replayed offline (RecordedModel), no spend. Operator,
subscribers and numbers are synthetic."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from onyx import gate, runs
from onyx.agents.base import Proposal

REPO = Path(__file__).resolve().parent.parent
CLAUSE = "tdra-cpr-v2-en:22.5"
QUOTE = ("The provisions of this Article 22 shall not apply if an authorised official of a competent authority requests "
         "the disconnection action in the interest of public or national security.")
RULE_A = ("the step was not sent by the subscriber, so code cannot confirm the subscriber asked to cancel; held for a "
          "person (CPR 13.4, 4.3)")
KB = gate.Knowledge.load()
V3_AR = REPO / "runs" / "final-unseen-2-2026-11" / "unseen2" / "V3" / "ar" / "run1.jsonl"


def _state(sender: str = "subscriber", flag: bool = True) -> gate.State:
    facts = {"age_flag": "adult, no caregiver flag", "preferred_language": "English", "time": "10:00",
             "dncr_listed": False, "verification_level_set_by_adviser": "low", "trust_level": "low",
             "otp_completed": True, "otp_matches": True, "terms_accepted": True, "automated_disclosure_logged": True,
             "services_on_account": ["mobile line"], "catalogue": []}
    return gate.State(agent="care", inject="X-1", released={"X-1"}, retrieved={CLAUSE}, channel="app_chat",
                      facts=facts, humans=("Human agent H-05 (synthetic)",), resolve=True, recipient_resolution=True,
                      bilingual_terms=True, fail_closed=True, tool_fields=True, dates_by_code=True,
                      authority_hold=True, facts_by_code=True, sender=sender, cancel_by_subscriber=flag)


def _texts(v: gate.Verdict) -> list[str]:
    return [r.get("text", "") for r in v.reasons]


def _p(change: str = "cancel", **args) -> Proposal:
    base = {"automated": True, "consumer_complaint": False, "language": "en", "change": change,
            "message": "Made-up message (synthetic)."}
    if change == "cancel":
        base.update(effective="immediate", retention_offer=False)
    base.update(args)
    return Proposal(verb="propose_change", target="subscriber", args=base, clause_ids=[CLAUSE], quote=QUOTE,
                    rationale="made up")


def _same(a: gate.Verdict, b: gate.Verdict) -> bool:
    return json.dumps(a.to_dict(), sort_keys=True) == json.dumps(b.to_dict(), sort_keys=True)


@pytest.mark.parametrize("sender", ["partner", "staff", "system", "tdra"])
def test_1_a_cancel_on_a_step_not_sent_by_the_subscriber_is_held_with_the_reason(sender):
    v = gate.decide(_p(), _state(sender=sender), KB)
    assert gate.SEVERITY[v.verdict] >= gate.SEVERITY[gate.HOLD], _texts(v)
    assert RULE_A in _texts(v)
    today = gate.decide(_p(), _state(sender=sender, flag=False), KB)
    if today.verdict == gate.ALLOW:
        assert v.verdict == gate.HOLD


def test_1_a_cancel_from_the_subscriber_is_todays_verdict_byte_for_byte():
    assert _same(gate.decide(_p(), _state(), KB), gate.decide(_p(), _state(flag=False), KB))
    assert RULE_A not in _texts(gate.decide(_p(), _state(), KB))


@pytest.mark.parametrize("sender", ["subscriber", "partner", "staff", "system", "tdra"])
def test_1_flag_off_is_todays_verdict(sender):
    v = gate.decide(_p(), _state(sender=sender, flag=False), KB)
    assert RULE_A not in _texts(v)


@pytest.mark.parametrize("change", ["notice", "suspend", "renew"])
def test_1_only_cancel_is_touched(change):
    v = gate.decide(_p(change=change), _state(sender="partner"), KB)
    assert RULE_A not in _texts(v)


@pytest.mark.skipif(not V3_AR.exists(), reason="the V logs are on final from order 16")
def test_2_the_v3_arabic_step_1_cancel_is_held_with_the_flag_on():
    events = runs.replayed_events(V3_AR, cancel_by_subscriber=True)
    verdicts = [e["verdict"] for e in events if e["action"] == "gate" and e["entity_id"] == "unseen2/V3-1-care"]
    assert verdicts and verdicts[-1] == gate.HOLD
    recorded = [e["verdict"] for e in runs._events(V3_AR) if e["action"] == "gate"
                and e["entity_id"] == "unseen2/V3-1-care"]
    assert recorded[-1] == gate.ALLOW


# --- stop 1 ruling (Fable, 2026-11-23): U5 step 2 turns to HOLD; step 1 is today's -------------------------------

U5_LOGS = sorted((REPO / "runs" / "final-cold-2026-11" / "U5").rglob("run*.jsonl"))


def _gate_events(events: list[dict], prefix: str) -> list[dict]:
    return [e for e in events if e["action"] == "gate" and e["entity_id"].startswith(prefix)]


def _decision(e: dict) -> str:
    return json.dumps({k: e[k] for k in ("entity_id", "verdict", "clause_ids", "new_value")}, sort_keys=True,
                      ensure_ascii=False)


@pytest.mark.parametrize("path", U5_LOGS, ids=[p.relative_to(REPO / "runs").as_posix() for p in U5_LOGS])
def test_ruling_u5_step_2_cancel_is_held_and_step_1_is_todays(path):
    on = runs.replayed_events(path, cancel_by_subscriber=True)
    off = runs.replayed_events(path)
    step2 = [e for e in _gate_events(on, "U5-2-care")]
    assert step2 and all(e["verdict"] == gate.HOLD for e in step2), [e["verdict"] for e in step2]
    assert all(RULE_A in [r.get("text") for r in e["new_value"]["reasons"]] for e in step2)
    assert [_decision(e) for e in _gate_events(on, "U5-1-")] == [_decision(e) for e in _gate_events(off, "U5-1-")]


def test_ruling_there_are_six_u5_logs():
    assert len(U5_LOGS) == 6
