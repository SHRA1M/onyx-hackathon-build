"""Final order 13: a log recorded on care prompt v6.2 replays, for a live chat and for a scored run. The replay takes
the care prompt version from the log it replays, never from a default; a version the code does not know is refused.
Recorded logs and the mock model only, no spend. Operator, subscribers and numbers are synthetic."""

from __future__ import annotations

import json

import pytest

from onyx import audit, data, kb, live, runs
from onyx.agents.base import PROMPT_V6_1, PROMPT_V6_2
from onyx.coordinator import Coordinator
from onyx.model import MockModel

RUNS = kb.REPO / "runs"
T11 = RUNS / "check-order11" / "typed-2026-11-21" / "T11-S1-en.jsonl"  # order 11, v6.2
T02_V62 = RUNS / "check-order12" / "typed-2026-11-21" / "T02-S1-en.jsonl"  # order 12, v6.2
T02_V61 = RUNS / "check-order10" / "typed-2026-11-20" / "T02-S1-en.jsonl"  # order 10, v6.1
CPR = "tdra-cpr-v2-en"
PRICE_AS = "claude-sonnet-5-5"
SHOWN = {"automated_disclosure": "sentence", "message_to_customer": "text"}


def _read(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def _shown(events):
    """What the customer saw, in order: the opening line and every message to the customer."""
    return [e["new_value"][SHOWN[e["action"]]] for e in events if e["action"] in SHOWN]


def _cases(events):
    """Every case event the log wrote (opened, withdrawn, released, refused...), without times or hashes."""
    return [(e["entity_id"], e["action"], e.get("verdict"), json.dumps(e["new_value"], sort_keys=True))
            for e in events if e["entity_type"] == "case"]


def _replay_live(path, tmp_path):
    session = live.replay_session(path, tmp_path / "replay.jsonl")
    return _read(path), session._events(), session


def _assert_live_equal(path, tmp_path):
    recorded, replayed, session = _replay_live(path, tmp_path)
    assert audit.verify(path)
    assert runs.decisions_of(recorded) and runs.decisions_of(replayed) == runs.decisions_of(recorded)
    assert _shown(recorded) and _shown(replayed) == _shown(recorded)
    # final order 24, C.1: case_superseded is new; a log made before it holds none, so its replay's are left out here
    new = {"case_superseded"} - {e["action"] for e in recorded}
    assert [c for c in _cases(replayed) if c[1] not in new] == _cases(recorded)
    assert live.replay(path)[0] == live.replay(path)[1]
    return session


def test_1_order_11_t11_replays_equal(tmp_path):
    session = _assert_live_equal(T11, tmp_path)
    assert session.coordinator.agents["care"].prompt == PROMPT_V6_2


def test_2_order_12_t02_replays_equal_with_c2_withdrawn(tmp_path):
    session = _assert_live_equal(T02_V62, tmp_path)
    assert session.coordinator.agents["care"].prompt == PROMPT_V6_2
    # superseded is set without a log event (order 12's report), so the statuses come from the session's state
    assert {c.id: c.status for c in session.cases}["C-2"] == "withdrawn"


def _sale(**over):
    args = {"target": "subscriber", "clause_ids": [f"{CPR}:4.3"], "quote": kb.get_chunk(CPR, "4.3")["text_en"][:60],
            "rationale": "the subscriber asked", "deadline": None, "sku": "ROAM-UK-7D", "price_aed": 95,
            "outbound": False, "third_party_charge": False, "out_of_bundle": False, "consumer_complaint": False,
            "message": "Here is the UK bundle.", "language": "en"}
    return {**args, **over}


def _scored(tmp_path, prompt, sale, name="run1.jsonl"):
    """S1 recorded as runs.record writes a tool_fields run: the care prompt on run_start as `prompt`."""
    scenario = data.load_scenario("S1")
    y3172 = kb.get_chunk("itu-t-y3172", "8.1")["text_en"][:40]
    gap = {"target": "gap-2", "clause_ids": ["itu-t-y3172:8.1"], "quote": y3172, "deadline": None,
           "rationale": "step 1 shows it", "gap": "gap-2"}
    script = {f"S1-{s['n']}-care": {"tool_calls": [("propose_sale", sale)]} for s in scenario["steps"]
              if s["to"] == "care"}
    script["S1-6-adviser"] = {"tool_calls": [("flag_gap", gap)], "text": "INSUFFICIENT_EVIDENCE"}
    path = tmp_path / name
    run = Coordinator(scenario, MockModel(script), lambda q, d, k: [kb.get_chunk(CPR, "4.3")], log_path=path,
                      gaps_dir=tmp_path / "gaps", tool_fields=True, prompt=prompt, adviser_reads_all=True)
    run.start(source="live", model="mock", run=1, retrieval="kb_main", prompt=prompt)
    run.run()
    return path


def test_3_a_mock_scored_run_on_v6_2_replays_equal(tmp_path):
    path = _scored(tmp_path, PROMPT_V6_2, _sale(asks_for_person=False))
    start = _read(path)[0]["new_value"]
    assert (start["prompt"], start["tool_fields"], start["adviser_reads_all"]) == ("v6.2", True, True)
    assert not any(e["entity_id"].endswith("-retry") for e in _read(path))  # the recording asked no retry
    recorded, replayed = runs.replay(path)
    assert recorded and replayed == recorded
    seen = [e["new_value"].get("seen") for e in _read(path) if e["action"] == "release_event"]
    assert [e["new_value"].get("seen") for e in runs.replayed_events(path) if e["action"] == "release_event"] == seen


def test_4_order_10_t02_on_v6_1_still_replays_equal(tmp_path):
    """Same verdicts and shown lines, on the log's own v6.1. Its cases differ as they did before this order: the
    log predates order 12, whose allowed cancel now withdraws the waiting sale C-2 (one hold_withdrawn the recording
    never had; the session's behaviour, which this order does not touch)."""
    recorded, replayed, session = _replay_live(T02_V61, tmp_path)
    assert session.coordinator.agents["care"].prompt == PROMPT_V6_1
    assert runs.decisions_of(recorded) and runs.decisions_of(replayed) == runs.decisions_of(recorded)
    assert _shown(recorded) and _shown(replayed) == _shown(recorded)
    extra = [c for c in _cases(replayed) if c not in _cases(recorded)]
    # final order 24, C.1: the C-1 superseded by C-2 is now a log event too
    assert [c[:2] for c in extra] == [("C-1", "case_superseded"), ("C-2", "hold_withdrawn")]
    assert [c for c in _cases(replayed) if c not in extra] == _cases(recorded)
    assert live.replay(T02_V61)[0] == live.replay(T02_V61)[1]


def test_5_an_unknown_recorded_version_is_refused_by_name(tmp_path):
    chat = tmp_path / "chat.jsonl"
    live.LiveSession("S1", "en", MockModel({}), lambda q, d, k: [], chat, price_as=PRICE_AS, prompt="v6.9")
    assert audit.verify(chat) and _read(chat)[0]["new_value"]["prompt_version"] == "v6.9"
    with pytest.raises(ValueError, match=r"care prompt 'v6\.9'"):
        live.replay(chat)
    scored = _scored(tmp_path, "v6.9", _sale(), name="scored.jsonl")
    assert audit.verify(scored) and _read(scored)[0]["new_value"]["prompt"] == "v6.9"
    with pytest.raises(ValueError, match=r"care prompt 'v6\.9'"):
        runs.replay(scored)
