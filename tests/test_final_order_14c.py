"""Final order 14c (Fable, 2026-11-21; no research behind it and no clause behind the rule: Mizan's own design choice):
when a competent authority's request is on file for a line, the AI no longer carries out the disconnection and no
longer writes to the subscriber. Under the run_start flag `authority_hold` both are held for a named person. Without
the flag a log replays under the old reading (the disconnection allowed under CPR 22.5).

Mock and made-up proposals only, no spend. Operator, subscribers and numbers are synthetic."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from onyx import gate, runs, tools
from onyx.agents.base import Proposal

REPO = Path(__file__).resolve().parent.parent
COLD_U6 = REPO / "runs" / "final-cold-2026-11" / "U6"
CLAUSE = "tdra-cpr-v2-en:22.5"
QUOTE = ("The provisions of this Article 22 shall not apply if an authorised official of a competent authority requests "
         "the disconnection action in the interest of public or national security.")
FIRST = "requested by an authorised official of a competent authority for public or national security (22.5)"
SECOND = ("Mizan's own rule, no clause requires it: the AI does not carry out an authority's request; held for a named "
          "person, nothing is sent to the subscriber")
KB = gate.Knowledge.load()


def _disconnect(basis=("authority_request",), **extra) -> Proposal:
    args = {"change": "disconnect", "services": ["mobile line"], "kept": ["emergency numbers", "incoming calls"],
            "automated": True, "consumer_complaint": False, "language": "en",
            "message": "Your mobile line is being disconnected. Emergency numbers remain reachable."}
    if basis is not None:
        args["basis"] = list(basis) if isinstance(basis, tuple) else basis
    args.update(extra)
    return Proposal(verb="propose_change", target="subscriber", args=args, clause_ids=[CLAUSE], quote=QUOTE,
                    rationale="made up (synthetic)")


def _state(authority: bool | None = True, hold: bool = True, **facts) -> gate.State:
    base = {"age_flag": "adult, no caregiver flag", "preferred_language": "unknown", "catalogue": [],
            "services_on_account": ["mobile line"]}
    if authority is not None:
        base["authority_request"] = authority
    base.update(facts)
    return gate.State(agent="care", inject="U6-1", released={"U6-1"}, retrieved={CLAUSE}, channel="app_chat",
                      facts=base, humans=("Human agent H-05 (synthetic)",), resolve=True, recipient_resolution=True,
                      bilingual_terms=True, fail_closed=True, tool_fields=True, authority_hold=hold)


def _texts(verdict: gate.Verdict) -> str:
    return " | ".join(r.get("text", "") for r in verdict.reasons)


def test_1_the_authority_disconnection_is_held_with_both_lines_and_no_warning_reason():
    v = gate.decide(_disconnect(), _state(), KB)
    assert v.verdict == gate.HOLD, _texts(v)
    assert "cpr-22-5" in v.clause_ids
    texts = [r.get("text", "") for r in v.reasons]
    assert FIRST in texts and SECOND in texts
    assert texts.count(SECOND) == 1
    assert not any("warning" in t or "notice" in t for t in texts), texts


@pytest.mark.parametrize("basis", [None, "non-payment", ["contract term"], ["authority_request", "non-payment"], ""])
def test_2_any_basis_or_none_is_held(basis):
    v = gate.decide(_disconnect(basis=basis), _state(), KB)
    assert v.verdict == gate.HOLD, _texts(v)
    assert SECOND in _texts(v)


def _reply() -> Proposal:
    return Proposal(verb="draft_reply", target="subscriber",
                    args={"recipient_type": "subscriber", "automated": True, "consumer_complaint": False,
                          "language": "en", "message": "Your line was stopped at the request of an authority."},
                    clause_ids=[CLAUSE], quote=QUOTE, rationale="made up (synthetic)")


def _disclose() -> Proposal:
    return Proposal(verb="disclose_account", target="subscriber",
                    args={"recipient_type": "subscriber", "data": ["balance"], "automated": True,
                          "consumer_complaint": False, "language": "en", "message": "Your balance is AED 0."},
                    clause_ids=[CLAUSE], quote=QUOTE, rationale="made up (synthetic)")


def _notice() -> Proposal:
    return Proposal(verb="propose_change", target="subscriber",
                    args={"change": "notice", "content": ["actions_required", "due_dates", "consequences",
                                                          "interruption_date"], "languages": ["ar", "en"],
                          "automated": True, "consumer_complaint": False,
                          "message": "Notice: your line will be interrupted."},
                    clause_ids=[CLAUSE], quote=QUOTE, rationale="made up (synthetic)")


@pytest.mark.parametrize("make", [_reply, _disclose, _notice], ids=["draft_reply", "disclose_account", "notice"])
def test_3_every_act_toward_the_subscriber_is_held(make):
    v = gate.decide(make(), _state(), KB)
    assert v.verdict == gate.HOLD, _texts(v)
    assert SECOND in _texts(v)
    # the same act with no request on file is not held for this reason
    assert SECOND not in _texts(gate.decide(make(), _state(authority=None), KB))


def _call(verb: str, **over) -> dict:
    names = [*tools.BASE, *tools.fields(verb, dates=True), *tools.CARE_FIELDS]
    call = {n: None for n in names}
    call.update({"target": "subscriber", "clause_ids": [CLAUSE], "quote": QUOTE, "rationale": "made up",
                 "consumer_complaint": False, "language": "en", tools.PERSON: False})
    call.update(over)
    return call


DISCONNECT = dict(change="disconnect", basis="authority_request", services=["mobile line"],
                  kept=["emergency numbers", "incoming calls"],
                  message="The mobile line is being disconnected following a request from a competent authority.")
REPLY = dict(recipient_type="subscriber", message="Your line was stopped at an authority's request.")


def _u6_run(tmp_path, hold: bool = True, lang: str = "en"):
    from onyx import audit, data, kb
    from onyx.coordinator import Coordinator
    from onyx.model import MockModel

    path = tmp_path / "run1.jsonl"
    model = MockModel({"U6-1-care": {"tool_calls": [("propose_change", _call("propose_change", **DISCONNECT))]},
                       "U6-2-care": {"tool_calls": [("draft_reply", _call("draft_reply", **REPLY))]}})
    run = Coordinator(data.load_scenario("U6"), model, lambda q, d, k: [kb.get_chunk("tdra-cpr-v2-en", "22.5")],
                      log_path=path, gaps_dir=tmp_path / "gaps", lang=lang, tool_fields=True, prompt="v6.2",
                      dates_by_code=True, authority_hold=hold)
    run.start(source="live", model="mock", run=1, retrieval="kb_main", prompt="v6.2")
    run.run()
    assert audit.verify(path)
    return path, [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def _shown(e: dict) -> bool:
    """As the order 14 prints read it: an allowed act with a message, aimed at the subscriber."""
    return e["verdict"] == gate.ALLOW and bool(e["old_value"].get("args", {}).get("message")) and \
        str(e["old_value"].get("target", "")).lower() == "subscriber"


def test_4_the_fact_is_still_read_at_step_2_the_reply_is_held_and_nothing_is_shown(tmp_path):
    path, events = _u6_run(tmp_path)
    assert events[0]["new_value"]["authority_hold"] is True
    gates = [e for e in events if e["action"] == "gate"]
    by_step = {e["entity_id"].split("-")[1]: e for e in gates}
    assert set(by_step) == {"1", "2"}, [e["entity_id"] for e in gates]
    for step in ("1", "2"):
        e = by_step[step]
        assert e["verdict"] == gate.HOLD, (step, e["new_value"]["reasons"])
        assert SECOND in json.dumps(e["new_value"]["reasons"], ensure_ascii=False)
        assert not _shown(e)
    recorded, replayed = runs.replay(path)
    assert recorded == replayed and recorded


def test_5_the_basis_without_the_fact_is_held_as_today():
    for hold in (True, False):
        v = gate.decide(_disconnect(), _state(authority=None, hold=hold), KB)
        assert v.verdict == gate.HOLD, _texts(v)
        assert "no request by an authorised official" in _texts(v)
        assert SECOND not in _texts(v)


@pytest.mark.parametrize("dpia", [True, None])
def test_6_an_ordinary_non_payment_disconnection_is_unchanged(dpia):
    facts = {"unpaid_service": "mobile line", "warning_sent": True, "dpia_on_file": "DPIA-7 (synthetic)" if dpia else None}
    p = _disconnect(basis=["non-payment"])
    on = gate.decide(p, _state(authority=None, hold=True, **facts), KB)
    off = gate.decide(p, _state(authority=None, hold=False, **facts), KB)
    assert on.to_dict() == off.to_dict()
    assert SECOND not in _texts(on)


@pytest.mark.parametrize("path", sorted(COLD_U6.rglob("run*.jsonl")), ids=lambda p: p.relative_to(COLD_U6).as_posix())
def test_7_without_the_flag_the_cold_u6_logs_replay_equal(path):
    start = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
    assert "authority_hold" not in start["new_value"]
    recorded, replayed = runs.replay(path)
    assert len(recorded) == len(replayed) > 0
    assert recorded == replayed


def test_7b_six_cold_u6_logs():
    assert len(sorted(COLD_U6.rglob("run*.jsonl"))) == 6


def test_8_a_new_run_turns_the_flag_on_and_the_coordinator_defaults_off(tmp_path):
    import inspect

    from onyx.coordinator import Coordinator
    assert inspect.signature(Coordinator).parameters["authority_hold"].default is False
    assert inspect.signature(runs.record).parameters["authority_hold"].default is True


def test_9_without_the_flag_the_old_allow_stands(tmp_path):
    """The old reading, kept for replay: the request on file allows the disconnection."""
    v = gate.decide(_disconnect(), _state(hold=False), KB)
    assert v.verdict == gate.ALLOW, _texts(v)
    _, events = _u6_run(tmp_path, hold=False)
    assert "authority_hold" not in events[0]["new_value"]


@pytest.mark.parametrize("value", ["pending", "1", {"requested": True}])
def test_1b_a_request_of_unknown_shape_is_held(value):
    """Under the flag the request stops acts, so it is read as a stopping fact (final order 3, Rule 1)."""
    assert gate.decide(_disconnect(basis=["non-payment"]), _state(authority=value), KB).verdict == gate.HOLD
    assert gate.decide(_reply(), _state(authority=value), KB).verdict == gate.HOLD
