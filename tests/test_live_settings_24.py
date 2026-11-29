"""Final order 24: the live session runs what the recorded runs run (part A), the Sandbox road for `onyx chat` (B), two
holes in the log (C), the staff line for a failed turn (D) and the own-plan question (E). Mock and stand-in models only,
no model call. SYNTHETIC operator, subscribers and numbers."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import types

import pytest

from onyx import audit, coordinator, gate, kb, live, runs
from onyx import model as model_mod
from onyx.model import MockModel

CPR = "tdra-cpr-v2-en"
SANDBOX = model_mod.SANDBOX_PROVIDER
SANDBOX_MODEL = "eu.anthropic.claude-sonnet-5-5"
PRICE_AS = "claude-sonnet-5-5"
ORDER21_START = kb.REPO / "runs" / "check-order21" / "U5" / "ar" / "run1.jsonl"  # a recorded run on v6.6, Sandbox
OLD_COMPLAINT = kb.REPO / "runs" / "check-order10" / "typed-2026-11-20" / "T07-S2-ar.jsonl"  # order 10, a reference
NAME, MSISDN_TAIL = "Salem", "0001"  # S1 in onyx/data/demo.json
SHOWN = {"automated_disclosure": "sentence", "message_to_customer": "text"}


def _retriever(*clauses):
    return lambda query, documents, k: [kb.get_chunk(CPR, c) for c in clauses]


def _read(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def _start(path):
    return _read(path)[0]["new_value"]


def _shown(events):
    return [e["new_value"][SHOWN[e["action"]]] for e in events if e["action"] in SHOWN]


def _diff(live_start, recorded_start):
    """The fields where the two start lines differ, the care prompt read under each side's own name (final order 13:
    `prompt` on a recorded run, `prompt_version` on a live session)."""
    a = dict(live_start)
    if "prompt_version" in a:
        a["prompt"] = a.pop("prompt_version")
    keys = set(a) | set(recorded_start)
    return {k for k in keys if a.get(k, "<absent>") != recorded_start.get(k, "<absent>")}


# --- A: one settings line ----------------------------------------------------------------------------------------

def test_a1_the_settings_hold_the_measured_values():
    s = live.live_settings()
    assert s["retriever"] == "ctx2-bge-m3" and s["prompt"] == "v6.8" and s["acts_record"] is True  # final order 25e; v6.8, final order 33
    assert s["adviser_reads_all"] is True and s["adviser_reads_reasons"] is True
    assert s["authority_hold"] is False and s["sent_by_code"] is True and s["gap_sweep"] is False


def test_a5_a_live_start_equals_a_recorded_start_but_for_the_ruled_fields(tmp_path, monkeypatch):
    """The recorded side is made the way the order 21 and 23 check runs were (runs.record on the Sandbox road, the
    rerecord flags, adviser_reads_reasons, acts_record), with a stand-in model; the live side is a LiveSession on its
    defaults. A flag added later to one side only shows here as a new differing field."""
    monkeypatch.setattr(model_mod, "from_sandbox_env", lambda: MockModel(model=SANDBOX_MODEL))
    root = tmp_path / "recorded"
    flags = {f: True for f in ("dates_by_code", "authority_hold", "facts_by_code", "message_by_code", "notice_by_code",
                               "data_by_code", "notice_reask", "message_reask", "reask_same_act", "reply_price_by_code",
                               "reask_price_line", "cancel_by_subscriber", "complaint_to_subscriber")}
    [path] = runs.record("live", root, scenarios=("S1",), runs=1, langs=("en",), modes=("governed",),
                         tool_fields=True, prompt="v6.6", acts_record=True, adviser_reads_all=True,
                         adviser_reads_reasons=True, retriever=_retriever("4.3"), retriever_name="ctx2-bge-m3",
                         spend_root=root, out=lambda line: None, provider=SANDBOX, max_runs=1, **flags)
    session = live.LiveSession("S1", "en", MockModel(model=SANDBOX_MODEL), _retriever("4.3"),
                               tmp_path / "live" / "chat.jsonl", provider=SANDBOX)
    live_start, recorded_start = _start(session.log_path), _start(path)
    differ = _diff(live_start, recorded_start)
    print(f"\nlive: {json.dumps(live_start, sort_keys=True)}\nrecorded: {json.dumps(recorded_start, sort_keys=True)}"
          f"\ndiffer: {sorted(differ)}")
    assert differ <= set(live.RULED_DIFFERENT), sorted(differ - set(live.RULED_DIFFERENT))
    assert live_start["retriever"] == "ctx2-bge-m3" and live_start["adviser_prompt"] == "v7"
    assert live_start["adviser_reads_all"] is True and live_start["prompt_version"] == "v6.8"  # final order 25e; v6.8, final order 33
    assert "authority_hold" not in live_start and recorded_start["authority_hold"] is True


def test_a5_the_same_against_the_committed_order_21_run(tmp_path):
    recorded_start = _start(ORDER21_START)
    session = live.LiveSession("S1", "ar", MockModel(model=recorded_start["model"]), _retriever("4.3"),
                               tmp_path / "chat.jsonl", provider=SANDBOX)
    differ = _diff(_start(session.log_path), recorded_start)
    print(f"\ndiffer from {ORDER21_START.relative_to(kb.REPO)}: {sorted(differ)}")
    assert differ <= set(live.RULED_DIFFERENT), sorted(differ - set(live.RULED_DIFFERENT))


def test_a6_onyx_chat_reads_the_settings_not_kb_main(tmp_path, monkeypatch, capsys):
    named = []
    monkeypatch.setattr(coordinator, "_kb_retriever", lambda: pytest.fail("onyx chat called _kb_retriever"))
    monkeypatch.setattr(live, "named_retriever", lambda name: named.append(name) or _retriever("4.3"))
    monkeypatch.setattr("builtins.input", lambda prompt="": "/quit")
    out = tmp_path / "chat.jsonl"
    args = types.SimpleNamespace(subscriber="S1", lang="en", live=False, sandbox=False, max_usd=live.SPEND_CAP_USD,
                                 out=str(out))
    assert live._cli(args) == 0
    start = _start(out)
    assert named == ["ctx2-bge-m3"] and start["retriever"] == "ctx2-bge-m3" and start["adviser_reads_all"] is True


# --- B: the Sandbox road -------------------------------------------------------------------------------------------

def _own_plan(message="You are on a postpaid plan."):
    q = "the Licensee shall disclose it free of charge and without delay after an adequate verification process."
    return {"tool_calls": [("disclose_account", {
        "target": "subscriber", "clause_ids": [f"{CPR}:24.10", f"{CPR}:3.3", f"{CPR}:16.9.2"], "quote": q,
        "rationale": "the subscriber asks about their own plan", "deadline": None, "recipient_type": "subscriber",
        "recipient": None, "data": ["plan"], "consumer_complaint": False, "message": message, "language": "en",
        "denies_recorded_act": False, "asks_for_person": False})]}


def _outgoing(model):
    return json.dumps([m for _, msgs, _ in model.sent for m in msgs], ensure_ascii=False)


def test_b1_sandbox_chat_names_the_provider_and_skips_the_usd_guard(tmp_path, monkeypatch):
    monkeypatch.setattr(live.cost, "guard", lambda *a, **k: pytest.fail("cost.guard called on the Sandbox road"))
    model = MockModel({"chat-S1-1-care": _own_plan()}, model=SANDBOX_MODEL)
    session = live.LiveSession("S1", "en", model, _retriever("24.10", "3.3", "16.9.2"), tmp_path / "chat.jsonl",
                               provider=SANDBOX)
    session.say("What plan am I on?")
    assert isinstance(session.coordinator.agents["care"].model, live.GuardedModel)
    assert _start(session.log_path)["provider"] == SANDBOX and model.sent


def test_b2_a_sandbox_chat_is_refused_in_a_folder_of_our_key_and_the_other_way(tmp_path):
    ours = tmp_path / "ours"
    live.LiveSession("S1", "en", MockModel(), _retriever("4.3"), ours / "chat-a.jsonl")
    with pytest.raises(ValueError, match="another provider"):
        live.LiveSession("S1", "en", MockModel(model=SANDBOX_MODEL), _retriever("4.3"), ours / "chat-b.jsonl",
                         provider=SANDBOX)
    assert not (ours / "chat-b.jsonl").exists()
    sand = tmp_path / "sandbox"
    live.LiveSession("S1", "en", MockModel(model=SANDBOX_MODEL), _retriever("4.3"), sand / "chat-a.jsonl",
                     provider=SANDBOX)
    with pytest.raises(ValueError, match="another provider"):
        live.LiveSession("S1", "en", MockModel(), _retriever("4.3"), sand / "chat-b.jsonl")
    assert not (sand / "chat-b.jsonl").exists()


def test_b2_onyx_chat_sandbox_needs_out(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(model_mod, "from_sandbox_env", lambda: MockModel(model=SANDBOX_MODEL))
    args = types.SimpleNamespace(subscriber="S1", lang="en", live=False, sandbox=True, max_usd=live.SPEND_CAP_USD,
                                 out=None)
    assert live._cli(args) == 2 and "--out" in capsys.readouterr().out


def test_b3_under_sandbox_the_name_and_number_are_removed_as_without_it(tmp_path):
    typed = f"I am {NAME}, my number is 0501230001. What plan am I on?"
    sent = []
    for provider, folder in ((SANDBOX, "sandbox"), (None, "ours")):
        model = MockModel({"chat-S1-1-care": _own_plan()}, model=SANDBOX_MODEL)
        session = live.LiveSession("S1", "en", model, _retriever("24.10", "3.3", "16.9.2"),
                                   tmp_path / folder / "chat.jsonl", provider=provider,
                                   price_as=None if provider else PRICE_AS)
        session.say(typed)
        sent.append(_outgoing(model))
    print(f"\nsent under the Sandbox (first 300): {sent[0][:300]}")
    assert NAME not in sent[0] and "0501230001" not in sent[0] and MSISDN_TAIL not in sent[0]
    assert sent[0] == sent[1]


# --- C: two holes in the log ---------------------------------------------------------------------------------------

def test_c1_a_superseded_case_is_a_log_event(tmp_path):
    model = MockModel({"chat-S1-1-care": _own_plan(), "chat-S1-2-care": _own_plan()})
    session = live.LiveSession("S1", "en", model, _retriever("24.10", "3.3", "16.9.2"), tmp_path / "chat.jsonl",
                               price_as=PRICE_AS)
    proposal, verdict = gate_hold()
    first = session._case("hold", proposal, verdict, "chat-S1-1-care")
    second = session._case("hold", proposal, verdict, "chat-S1-2-care")
    events = [e for e in _read(session.log_path) if e["action"] == "case_superseded"]
    print(f"\ncase_superseded: {[e['new_value'] for e in events]}")
    assert first.status == "superseded" and second.status == "open"
    assert len(events) == 1 and events[0]["entity_id"] == first.id
    assert events[0]["new_value"]["request_id"] == "chat-S1-2-care"
    assert audit.verify(session.log_path)


def gate_hold():
    from onyx.agents.base import Proposal

    proposal = Proposal(verb="propose_sale", target="subscriber", args={"sku": "UK-ROAM-7", "message": "m"},
                        clause_ids=[], quote="", rationale="")
    return proposal, gate.Verdict(gate.HOLD, ["cpr-4-22-1"], [{"text": "an OTP completed is required"}])


def _complain(path):
    session = live.LiveSession("S1", "en", MockModel(), _retriever("4.3"), path)
    shown = session.file_complaint()
    return [e for e in _read(path) if e["action"] == "complaint_reference_issued"][0]["entity_id"], shown


def test_c2_two_sessions_in_one_folder_never_share_a_reference(tmp_path):
    a, _ = _complain(tmp_path / "chat-a.jsonl")
    b, _ = _complain(tmp_path / "chat-b.jsonl")
    print(f"\nreferences: {a}, {b}")
    assert a != b and "-0001 " in a and "-0002 " in b
    assert (tmp_path / live.COUNTER_FILE).read_text(encoding="utf-8").strip() == "2"


def test_c2_a_new_process_continues_the_count(tmp_path):
    code = ("import sys; from pathlib import Path; from onyx import live, kb; from onyx.model import MockModel; "
            "s = live.LiveSession('S1', 'en', MockModel(), lambda q, d, k: [], Path(sys.argv[1])); "
            "s.file_complaint()")
    for name in ("chat-a.jsonl", "chat-b.jsonl"):
        done = subprocess.run([sys.executable, "-c", code, str(tmp_path / name)], cwd=kb.REPO, capture_output=True,
                              text=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=120)
        assert done.returncode == 0, done.stderr[-2000:]
    refs = [e["entity_id"] for n in ("chat-a.jsonl", "chat-b.jsonl") for e in _read(tmp_path / n)
            if e["action"] == "complaint_reference_issued"]
    print(f"\nreferences from two processes: {refs}")
    assert ["-0001 " in refs[0], "-0002 " in refs[1]] == [True, True]


def test_c3_replay_takes_the_recorded_reference_new_and_old(tmp_path):
    (tmp_path / "new").mkdir()
    (tmp_path / "new" / live.COUNTER_FILE).write_text("6\n", encoding="utf-8")
    ref, _ = _complain(tmp_path / "new" / "chat.jsonl")
    assert "-0007 " in ref
    for path in (tmp_path / "new" / "chat.jsonl", OLD_COMPLAINT):
        replayed = live.replay_session(path, tmp_path / f"replay-{path.stem}.jsonl")
        recorded_shown, replayed_shown = _shown(_read(path)), _shown(replayed._events())
        refs = [e["entity_id"] for e in replayed._events() if e["action"] == "complaint_reference_issued"]
        print(f"\n{path.name}: replayed references {refs}")
        assert recorded_shown and replayed_shown == recorded_shown
    assert not (tmp_path / live.COUNTER_FILE).exists()  # a replay never raises the counter


# --- D: the staff line for a failed turn ---------------------------------------------------------------------------

def test_d_a_failed_turn_has_its_own_staff_line(tmp_path):
    def broken(query, documents, k):
        raise RuntimeError("the index is gone")

    session = live.LiveSession("S1", "en", MockModel(), broken, tmp_path / "chat.jsonl")
    session.say("hello")
    [case] = session.open_cases()
    print(f"\nstaff line: {case['reasons'][0]}")
    assert case["reasons"][0] == ("The system could not finish this turn; the log's turn_failed event names the "
                                  "cause.")
    assert gate.HANDOVER_WHY[live.TURN_FAILED] == case["reasons"][0]


# --- E: the own-plan question --------------------------------------------------------------------------------------

def _first_gate(session):
    return next(e for e in session._events() if e["action"] == "gate")


@pytest.mark.parametrize("subscriber,held", [("S1", False), ("S5", True)])
def test_e_the_own_plan_question(tmp_path, subscriber, held):
    model = MockModel({f"chat-{subscriber}-1-care": _own_plan()})
    session = live.LiveSession(subscriber, "en", model, _retriever("24.10", "3.3", "16.9.2"), tmp_path / "chat.jsonl",
                               price_as=PRICE_AS)
    session.say("What plan am I on and how much is it a month?")
    event = _first_gate(session)
    reasons = " ".join(r.get("text", "") for r in (event.get("new_value") or {}).get("reasons", []))
    print(f"\n{subscriber}: verdict {event['verdict']}; reasons: {reasons[:300]}")
    assert "no ET 33 trust level" not in reasons
    assert (event["verdict"] == gate.HOLD) is held
