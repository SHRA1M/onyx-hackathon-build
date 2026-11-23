"""Final order 18 (run_start flag `adviser_reads_reasons`): under adviser_reads_all, the adviser's history also shows,
under each gate line, one indented line per reason the gate recorded, in the log's order:
`    reason (<gate>, <kind>[, <clause>]): <text>`. Off for every log recorded without it; on by default wherever
adviser_reads_all is on; set on without adviser_reads_all, it raises.

Mock model, made-up events and the recorded S1 log read offline, no spend. Operator, subscribers and numbers are
synthetic."""

from __future__ import annotations

import inspect
import json
from pathlib import Path

import pytest

from onyx import coordinator, live, runs
from onyx.coordinator import history_lines

REPO = Path(__file__).resolve().parent.parent
S1 = REPO / "runs" / "final-2026-11" / "S1" / "run1.jsonl"
FLAG = "adviser_reads_reasons"


def _read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


EVENTS = [
    {"action": "release_event", "new_value": {"n": 1, "to": "care", "kind": "subscriber_message", "text": "hi"}},
    {"action": "gate", "entity_id": "X-1-care", "verdict": "block",
     "old_value": {"verb": "send_message", "target": "subscriber", "args": {"message": "ok"}},
     "new_value": {"reasons": [{"gate": "base", "kind": "check", "text": "first"},
                               {"gate": "consent", "kind": "block", "clause": "c:1", "text": "second"}]}},
]


# --- test 1: one reason line per recorded reason, in order; off is today's -----------------------------------------

def test_1_flag_on_adds_reason_lines_in_order():
    off = history_lines(EVENTS, {1: "subscriber"})
    on = history_lines(EVENTS, {1: "subscriber"}, reasons=True)
    assert on == off + ["    reason (base, check): first", "    reason (consent, block, c:1): second"]


def test_1_flag_off_is_byte_for_byte_the_recorded_view():
    events = _read(S1)
    i = next(i for i, e in enumerate(events) if e["action"] == "release_event" and e["new_value"]["n"] == 6)
    senders = {s["n"]: str(s.get("from", "")) for s in json.loads(
        (REPO / "onyx" / "data" / "scenarios" / "S1.json").read_text(encoding="utf-8"))["steps"]}
    assert history_lines(events[:i], senders) == events[i]["new_value"]["seen"]


# --- test 2: the real S1 log, step 6, flag on ---------------------------------------------------------------------

def test_2_s1_step6_history_shows_the_step3_reason():
    events = _read(S1)
    i = next(i for i, e in enumerate(events) if e["action"] == "release_event" and e["new_value"]["n"] == 6)
    senders = {s["n"]: str(s.get("from", "")) for s in json.loads(
        (REPO / "onyx" / "data" / "scenarios" / "S1.json").read_text(encoding="utf-8"))["steps"]}
    text = "\n".join(history_lines(events[:i], senders, reasons=True))
    assert "an automated system is selling" in text


# --- test 3: the flag without adviser_reads_all raises -------------------------------------------------------------

def test_3_flag_without_reads_all_raises():
    scenario = json.loads((REPO / "onyx" / "data" / "scenarios" / "S1.json").read_text(encoding="utf-8"))
    with pytest.raises(ValueError, match="adviser_reads_reasons"):
        coordinator.Coordinator(scenario, None, None, log_path=Path("unused.jsonl"), tool_fields=True,
                                adviser_reads_reasons=True)


# --- test 4: new runs and sessions write it; old logs replay with it off ------------------------------------------

def test_4_defaults():
    for fn in (runs.record, live.LiveSession):
        assert inspect.signature(fn).parameters[FLAG].default is None  # follows adviser_reads_all
    assert inspect.signature(coordinator.Coordinator).parameters[FLAG].default is False
    assert FLAG in runs.REPLAY_SET_KEYS


def test_4_a_new_live_session_writes_the_flag(tmp_path):
    import test_final_order_17a as o17a
    session, _ = o17a._session(tmp_path, "S1", o17a.J11, {}, adviser_reads_all=True)
    assert session._events()[0]["new_value"][FLAG] is True
    assert session.coordinator.adviser_reads_reasons


def test_4_a_new_scenario_run_writes_the_flag(tmp_path, monkeypatch):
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
    assert _read(written[0])[0]["new_value"][FLAG] is True


def test_4_a_log_without_the_flag_replays_with_it_off():
    assert FLAG not in _read(S1)[0]["new_value"]
    recorded, replayed = runs.replay(S1)
    assert recorded and replayed == recorded
    events = runs.replayed_events(S1)
    assert FLAG not in events[0]["new_value"]
    seen = [e["new_value"]["seen"] for e in events if e["action"] == "release_event" and e["new_value"].get("seen")]
    assert seen and not any(line.startswith("    reason (") for s in seen for line in s)
