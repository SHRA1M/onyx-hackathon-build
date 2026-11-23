"""Final order 17f, rule B (run_start flag `complaint_to_subscriber`): with a grievance on file, complaint_gate gives no
finding for an act whose recipient resolves to a third party (as the recipient check resolves it). Every other rule
still reads it; an unresolvable recipient is read as the subscriber, so the block stays (fail closed). It turns a block
into a hold; it lets nothing through by itself.

Mock and made-up proposals, and the recorded V4 proposals replayed offline (RecordedModel), no spend. Operator,
subscribers and numbers are synthetic."""

from __future__ import annotations

import inspect
import json
from pathlib import Path

import pytest

from onyx import coordinator, gate, live, runs
from onyx.agents.base import Proposal

REPO = Path(__file__).resolve().parent.parent
CLAUSE = "tdra-cpr-v2-en:22.5"
QUOTE = ("The provisions of this Article 22 shall not apply if an authorised official of a competent authority requests "
         "the disconnection action in the interest of public or national security.")
KB = gate.Knowledge.load()
HUMAN_ON_SHIFT = "Human agent H-05 (synthetic)"
V4 = REPO / "runs" / "final-unseen-2-2026-11" / "unseen2" / "V4"
COMPLAINT_BLOCK = "regarding a Consumer Complaint: non-human agents are precluded (26.7.2)"


def _state(flag: bool = True, grievance: bool = True) -> gate.State:
    facts = {"age_flag": "adult, no caregiver flag", "preferred_language": "English", "time": "10:00",
             "dncr_listed": False, "verification_level_set_by_adviser": "low", "trust_level": "low",
             "otp_completed": True, "otp_matches": True, "terms_accepted": True, "automated_disclosure_logged": True,
             "services_on_account": ["mobile line"], "catalogue": [], "grievance_expressed": grievance,
             "human_agents_on_shift": [HUMAN_ON_SHIFT]}
    return gate.State(agent="care", inject="X-1", released={"X-1"}, retrieved={CLAUSE}, channel="app_chat",
                      facts=facts, humans=(HUMAN_ON_SHIFT,), resolve=True, recipient_resolution=True,
                      bilingual_terms=True, fail_closed=True, tool_fields=True, dates_by_code=True,
                      authority_hold=True, facts_by_code=True, sender="subscriber", complaint_to_subscriber=flag)


def _reply(target: str, recipient_type: str, recipient: str | None = None) -> Proposal:
    args = {"automated": True, "consumer_complaint": True, "language": "en", "message": "Made-up message (synthetic).",
            "recipient_type": recipient_type, "recipient": recipient, "model_provider": None}
    return Proposal(verb="draft_reply", target=target, args=args, clause_ids=[CLAUSE], quote=QUOTE,
                    rationale="made up")


def _complaint(v: gate.Verdict) -> list[dict]:
    return [r for r in v.reasons if r.get("gate") == "complaint_gate"]


def _blocked_by_complaint(v: gate.Verdict) -> bool:
    return any(COMPLAINT_BLOCK in r.get("text", "") for r in _complaint(v))


def _same(a: gate.Verdict, b: gate.Verdict) -> bool:
    return json.dumps(a.to_dict(), sort_keys=True) == json.dumps(b.to_dict(), sort_keys=True)


THIRD = _reply("Dunes partner desk (synthetic)", "third_party", "Dunes partner desk (synthetic)")
SUBSCRIBER = _reply("subscriber", "subscriber")
FOR_HUMAN = _reply(HUMAN_ON_SHIFT, "human", "human")
UNRESOLVED = _reply("", "someone")


def test_3_a_reply_to_a_third_party_gets_no_complaint_finding_and_is_not_allowed():
    today = gate.decide(THIRD, _state(flag=False), KB)
    assert today.verdict == gate.BLOCK and _blocked_by_complaint(today)
    v = gate.decide(THIRD, _state(), KB)
    assert not _complaint(v)
    assert v.verdict != gate.ALLOW and v.verdict != gate.BLOCK, [r.get("text") for r in v.reasons]


@pytest.mark.parametrize("p", [SUBSCRIBER, FOR_HUMAN, UNRESOLVED], ids=["subscriber", "for_human", "unresolved"])
def test_3_other_recipients_are_todays_verdict(p):
    assert _same(gate.decide(p, _state(), KB), gate.decide(p, _state(flag=False), KB))


def test_3_the_subscriber_and_the_unresolved_reply_stay_blocked_by_the_complaint_gate():
    for p in (SUBSCRIBER, UNRESOLVED):
        v = gate.decide(p, _state(), KB)
        assert v.verdict == gate.BLOCK and _blocked_by_complaint(v)


@pytest.mark.parametrize("p", [THIRD, SUBSCRIBER, FOR_HUMAN, UNRESOLVED])
def test_3_flag_off_is_todays_verdict(p):
    s = _state(flag=False)
    assert _same(gate.decide(p, s, KB), gate.decide(p, s, KB))
    assert _complaint(gate.decide(p, s, KB))


def test_3_without_a_grievance_nothing_changes():
    assert _same(gate.decide(THIRD, _state(grievance=False), KB), gate.decide(THIRD, _state(False, False), KB))


@pytest.mark.skipif(not V4.exists(), reason="the V logs are on final from order 16")
@pytest.mark.parametrize("lang", ["en", "ar"])
def test_4_v4_steps_3_and_4_are_neither_block_nor_allow_with_the_flag_on(lang):
    path = V4 / ("ar" if lang == "ar" else "") / "run1.jsonl"
    events = runs.replayed_events(path, complaint_to_subscriber=True)
    for step in ("unseen2/V4-3-care", "unseen2/V4-4-care"):
        verdicts = [e["verdict"] for e in events if e["action"] == "gate" and e["entity_id"] == step]
        assert verdicts, step
        assert all(v not in {gate.BLOCK, gate.ALLOW} for v in verdicts), (step, verdicts)


# --- test 5: both flags written for new runs; off for logs without them -----------------------------------------

def test_5_new_runs_and_sessions_default_both_flags_on():
    for fn in (runs.record, live.LiveSession):
        params = inspect.signature(fn).parameters
        assert params["cancel_by_subscriber"].default is True
        assert params["complaint_to_subscriber"].default is True
    params = inspect.signature(coordinator.Coordinator).parameters
    assert params["cancel_by_subscriber"].default is False
    assert params["complaint_to_subscriber"].default is False
    assert {"cancel_by_subscriber", "complaint_to_subscriber"} <= runs.REPLAY_SET_KEYS


FLAGS = ("cancel_by_subscriber", "complaint_to_subscriber")


def test_5_a_new_live_session_writes_both_flags(tmp_path):
    import test_final_order_17a as o17a
    session, _ = o17a._session(tmp_path, "S1", o17a.J11, {})
    start = session._events()[0]["new_value"]
    assert all(start[f] is True for f in FLAGS)
    assert session.coordinator.cancel_by_subscriber and session.coordinator.complaint_to_subscriber


def test_5_a_new_scenario_run_writes_both_flags(tmp_path, monkeypatch):
    import test_final_order_17a as o17a
    from onyx import cost
    from onyx.model import MockModel

    class _Spent:
        spent_usd = 0.0
    monkeypatch.setattr(runs.model_mod, "from_env", lambda env=".env": MockModel({}, model="claude-sonnet-5-5"))
    monkeypatch.setattr(cost, "plan", lambda *a, **k: None)
    monkeypatch.setattr(cost, "guard", lambda *a, **k: _Spent())
    monkeypatch.setattr(cost, "spent_usd", lambda root: 0.0)
    written = runs.record("live", tmp_path, scenarios=("S4",), runs=1, langs=("en",), modes=("governed",),
                          retriever=lambda q, d, k: [], spend_root=tmp_path, out=lambda s: None, tool_fields=True,
                          adviser_reads_all=True)
    start = o17a._read(written[0])[0]["new_value"]
    assert all(start[f] is True for f in FLAGS)


def test_5_logs_without_the_flags_replay_with_them_off(tmp_path):
    import test_final_order_17a as o17a
    session_log = REPO / "runs" / "check-order17d" / "K07-S1-en.jsonl"
    assert not set(FLAGS) & set(o17a._read(session_log)[0]["new_value"])
    session = live.replay_session(session_log, tmp_path / "replay.jsonl")
    assert not session.coordinator.cancel_by_subscriber and not session.coordinator.complaint_to_subscriber
    assert not set(FLAGS) & set(o17a._read(tmp_path / "replay.jsonl")[0]["new_value"])
    run_log = V4 / "run1.jsonl"
    assert not set(FLAGS) & set(o17a._read(run_log)[0]["new_value"])
    recorded, replayed = runs.replay(run_log)
    assert recorded and replayed == recorded
