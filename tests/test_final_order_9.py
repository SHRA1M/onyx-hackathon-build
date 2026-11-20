"""Final order 9 (2026-11-20): the adviser reads the whole conversation and carries the care agent's clause list, under
the run flag adviser_reads_all (off by default, on only with tool_fields). Mock model only, no model call. Operator,
subscribers and numbers are synthetic."""

from __future__ import annotations

import json

import pytest

from onyx import audit, data, kb, live, runs
from onyx.agents import Adviser, Care
from onyx.agents.base import PROMPT_V6_1, PROMPT_V7
from onyx.coordinator import ADVISER_CONVERSATION_CAP, Coordinator, history_lines
from onyx.model import MockModel

CPR = "tdra-cpr-v2-en"
Q43 = kb.get_chunk(CPR, "4.3")["text_en"][:60]
PRICE_AS = "claude-sonnet-5-5"  # mock replies carry no usage, so the guard sees 0 spent
Y3172 = kb.get_chunk("itu-t-y3172", "8.1")["text_en"]


def _ids(chunks):
    return [f"{c['document_id']}:{c['clause']}" for c in chunks]


def _sale(**over):
    args = {"target": "subscriber", "clause_ids": [f"{CPR}:4.3"], "quote": Q43, "rationale": "the subscriber asked",
            "deadline": None, "sku": "ROAM-UK-7D", "price_aed": 95, "outbound": False, "third_party_charge": False,
            "out_of_bundle": False, "consumer_complaint": False, "message": "Here is the UK bundle.", "language": "en"}
    return {**args, **over}


def _gap(gap, step):
    return {"target": gap, "clause_ids": ["itu-t-y3172:8.1"], "quote": Y3172[:40], "deadline": None,
            "rationale": f"step {step} shows it", "gap": gap}


def _s1(tmp_path, reads_all=True, adviser_reply=None, name="run1.jsonl"):
    """S1 under tool_fields: every care step proposes the sale; the adviser's step 6 flags two gaps."""
    scenario = data.load_scenario("S1")
    script = {f"S1-{s['n']}-care": {"tool_calls": [("propose_sale", _sale())]} for s in scenario["steps"]
              if s["to"] == "care"}
    script["S1-6-adviser"] = adviser_reply or {"tool_calls": [("flag_gap", _gap("gap-2", 1)),
                                                              ("flag_gap", _gap("gap-6", 3))],
                                               "text": "INSUFFICIENT_EVIDENCE"}
    model = MockModel(script)
    run = Coordinator(scenario, model, lambda q, d, k: [kb.get_chunk(CPR, "4.3")], log_path=tmp_path / name,
                      gaps_dir=tmp_path / "gaps", tool_fields=True, prompt=PROMPT_V6_1, adviser_reads_all=reads_all)
    run.start()
    results = run.run()
    events = [json.loads(line) for line in (tmp_path / name).read_text(encoding="utf-8").splitlines()]
    return run, results, events, model


def _sent(model, request_id):
    return next(m for rid, m, _ in model.sent if rid == request_id)


# --- Part A: the clause list ------------------------------------------------------------------------------------

def test_a_mandates_names_the_lists_the_adviser_reads_and_no_verb_list_changes():
    adviser = data.load_mandates()["adviser"]
    assert adviser["reads_lists_of"] == ["care"]
    assert [v["verb"] for v in adviser["verbs"]] == ["classify_channel", "cite", "flag_gap"]


def test_a_the_adviser_is_handed_its_own_then_every_care_clause_once_in_cares_order():
    own = _ids(Adviser(MockModel({}), lambda q, d, k: []).mandate_chunks())
    care = _ids(Care(MockModel({}), lambda q, d, k: []).mandate_chunks())
    wide = _ids(Adviser(MockModel({}), lambda q, d, k: [], reads_all=True).mandate_chunks())
    print(f"\nadviser fixed list: {len(own)} before, {len(wide)} after; care {len(care)}")
    assert len(own) == 6
    assert wide[:6] == own
    assert wide[6:] == [c for c in care if c not in own]
    assert len(wide) == len(set(wide)) == 6 + len([c for c in care if c not in own])


def test_a_the_care_agent_is_not_widened_by_the_flag():
    care = Care(MockModel({}), lambda q, d, k: [])
    assert _ids(Care(MockModel({}), lambda q, d, k: [], reads_all=True).mandate_chunks()) == _ids(care.mandate_chunks())


def test_a_the_run_hands_the_adviser_the_wide_list_and_logs_it(tmp_path):
    _, _, events, _ = _s1(tmp_path)
    adviser = next(e for e in events if e["action"] == "propose" and e["actor"] == "adviser")
    care = next(e for e in events if e["action"] == "propose" and e["actor"] == "care")
    assert len(adviser["new_value"]["sources_mandate"]) == 95
    assert len(care["new_value"]["sources_mandate"]) == 90


# --- Part B: the whole conversation -----------------------------------------------------------------------------

def test_b_the_lines_are_built_from_the_log_in_step_order(tmp_path):
    _, _, events, model = _s1(tmp_path)
    release = next(e for e in events if e["action"] == "release_event" and e["new_value"]["n"] == 6)
    seen = release["new_value"]["seen"]
    print("\n" + "\n".join(seen))
    scenario = data.load_scenario("S1")
    steps = [line for line in seen if line.startswith("step ")]
    assert [line.split(",")[0] for line in steps] == [f"step {n}" for n in range(1, 6)]
    first = scenario["steps"][0]
    assert seen[0] == f"step 1, {first['from']} to adviser (classification): {first['text_en']}"
    assert seen[1] == "  code classified the channel: app_chat"
    gated = [e for e in events if e["action"] == "gate" and e["old_value"]["verb"] != "classify_channel"
             and int(e["entity_id"].split("-")[1]) < 6]
    proposed = [line for line in seen if " proposed " in line]
    assert len(proposed) == len(gated)
    assert proposed[0] == f"  care proposed propose_sale (subscriber): Here is the UK bundle.; gate: {gated[0]['verdict']}"
    assert not any("step 6" in line for line in seen)
    assert all(not line.startswith(("[", "(Arabic)")) for line in seen)  # no clause text
    user = _sent(model, "S1-6-adviser")[1]["content"]
    assert "\n".join(seen) in user


def test_b_an_abstention_reads_as_one_line_with_its_gaps():
    events = [{"action": "release_event", "new_value": {"n": 4, "to": "adviser", "kind": "question", "text": "q?"}},
              {"action": "abstain", "actor": "adviser", "new_value": {"gaps": ["gap-1", "gap-3"]}}]
    assert history_lines(events, {4: "coordinator"}) == ["step 4, coordinator to adviser (question): q?",
                                                         "  adviser: INSUFFICIENT_EVIDENCE (gaps flagged: gap-1, gap-3)"]


def test_b_the_arabic_run_shows_the_arabic_text(tmp_path):
    scenario = data.load_scenario("S1")
    run = Coordinator(scenario, MockModel({}), lambda q, d, k: [], log_path=tmp_path / "ar.jsonl",
                      gaps_dir=tmp_path / "gaps", lang="ar", tool_fields=True, adviser_reads_all=True)
    run.start()
    run.run()
    events = [json.loads(x) for x in (tmp_path / "ar.jsonl").read_text(encoding="utf-8").splitlines()]
    seen = next(e for e in events if e["action"] == "release_event" and e["new_value"]["n"] == 6)["new_value"]["seen"]
    assert scenario["steps"][1]["text_ar"] in seen[2]


def test_b_several_flag_gap_calls_are_one_abstention_with_every_gap(tmp_path):
    _, results, events, _ = _s1(tmp_path)
    abstain = next(e for e in events if e["action"] == "abstain")
    assert abstain["new_value"]["gaps"] == ["gap-2", "gap-6"] and results[5].answer == "INSUFFICIENT_EVIDENCE"


def test_b_the_release_event_records_the_exception_and_other_releases_do_not_change(tmp_path):
    _, _, on, _ = _s1(tmp_path, reads_all=True, name="on.jsonl")
    _, _, off, _ = _s1(tmp_path, reads_all=False, name="off.jsonl")
    on_rel = [e for e in on if e["action"] == "release_event"]
    off_rel = [e for e in off if e["action"] == "release_event"]
    for a, b in zip(on_rel, off_rel):
        if a["new_value"]["to"] == "adviser" and a["new_value"]["kind"] == "question":
            assert "seen" in a["new_value"] and "adviser_reads_all" in a["reason"] and "seen" not in b["new_value"]
        else:
            assert (a["new_value"], a["reason"]) == (b["new_value"], b["reason"])


def test_b_the_classification_step_has_no_model_turn_and_no_lines(tmp_path):
    _, _, events, _ = _s1(tmp_path)
    first = next(e for e in events if e["action"] == "release_event")
    assert first["new_value"]["kind"] == "classification" and "seen" not in first["new_value"]


def _chat(tmp_path, reads_all, script=None, name="chat.jsonl"):
    model = MockModel(script or {})
    session = live.LiveSession("S1", "en", model, lambda q, d, k: [], tmp_path / name, price_as=PRICE_AS,
                               prompt=PROMPT_V6_1, adviser_reads_all=reads_all)
    return session, model


def test_b_live_the_adviser_sees_up_to_200_messages_and_says_how_many_are_not_shown(tmp_path):
    session, model = _chat(tmp_path, True)
    session.conversation += [{"from": "customer" if i % 2 else "assistant", "text": f"m{i}"} for i in range(1, 250)]
    session.ask_adviser("Is this allowed?")
    rid = next(rid for rid, _, _ in model.sent if rid.endswith("-adviser"))
    user = _sent(model, rid)[1]["content"]
    assert ADVISER_CONVERSATION_CAP == 200
    assert "50 earlier messages are not shown" in user
    # 250 messages: the opening and m1 to m249; shown m50 to m249
    assert "assistant: m50\n" in user and "customer: m249" in user and "customer: m49\n" not in user
    events = [json.loads(x) for x in (tmp_path / "chat.jsonl").read_text(encoding="utf-8").splitlines()]
    release = next(e for e in events if e["action"] == "release_event" and e["new_value"]["to"] == "adviser")
    assert len(release["new_value"]["seen"]) == 200 and release["new_value"]["seen_hidden"] == 50


def test_b_live_the_care_agent_keeps_its_20(tmp_path):
    session, model = _chat(tmp_path, True)
    session.conversation += [{"from": "customer", "text": f"m{i}"} for i in range(1, 60)]
    session.say("hello")
    user = _sent(model, next(rid for rid, _, _ in model.sent if rid.endswith("-care")))[1]["content"]
    assert "the last 20 messages, at most 20" in user and "Conversation (data" not in user


def test_b_live_the_adviser_sees_the_masked_text_only(tmp_path):
    session, model = _chat(tmp_path, True)
    session.say("my other line is 0501234567 and my mail is salem@example.com")
    session.ask_adviser("Can care share this?")
    user = _sent(model, next(rid for rid, _, _ in model.sent if rid.endswith("-adviser")))[1]["content"]
    assert "[number removed]" in user and "[email removed]" in user
    assert "0501234567" not in user and "salem@example.com" not in user


def test_b_live_with_the_flag_off_the_adviser_prompt_is_as_today(tmp_path):
    session, model = _chat(tmp_path, False)
    session.say("hello")
    session.ask_adviser("Is this allowed?")
    user = _sent(model, next(rid for rid, _, _ in model.sent if rid.endswith("-adviser")))[1]["content"]
    assert "Conversation (data" not in user and "at most 20" in user


# --- Part C: the flag -------------------------------------------------------------------------------------------

def test_c_the_flag_is_off_by_default_and_needs_tool_fields(tmp_path):
    scenario = data.load_scenario("S1")
    assert Coordinator(scenario, MockModel({}), lambda q, d, k: [], log_path=tmp_path / "a.jsonl").adviser_reads_all \
        is False
    with pytest.raises(ValueError, match="tool_fields"):
        Coordinator(scenario, MockModel({}), lambda q, d, k: [], log_path=tmp_path / "b.jsonl", adviser_reads_all=True)


def test_c_the_flag_gives_the_adviser_v7_and_leaves_care_on_its_prompt(tmp_path):
    run, _, events, _ = _s1(tmp_path)
    assert run.agents["adviser"].prompt == PROMPT_V7 and run.agents["care"].prompt == PROMPT_V6_1
    start = events[0]["new_value"]
    assert start["adviser_reads_all"] is True and start["adviser_prompt"] == "v7"


def test_c_the_flag_off_changes_nothing_in_the_adviser_input(tmp_path):
    _, _, _, off = _s1(tmp_path, reads_all=False, name="off.jsonl")
    system, user = (m["content"] for m in _sent(off, "S1-6-adviser"))
    assert "Conversation (data" not in user and "The conversation shows" not in system
    on_events = _s1(tmp_path, reads_all=True, name="on.jsonl")[2]
    off_events = [json.loads(x) for x in (tmp_path / "off.jsonl").read_text(encoding="utf-8").splitlines()]
    assert "adviser_reads_all" not in off_events[0]["new_value"]
    assert len(next(e for e in off_events if e["action"] == "propose" and e["actor"] == "adviser")
               ["new_value"]["sources_mandate"]) == 6
    assert len(on_events) == len(off_events)


def test_c_a_new_run_replays_to_the_same_decisions_and_the_same_lines(tmp_path):
    _s1(tmp_path)
    path = tmp_path / "run1.jsonl"
    recorded, replayed = runs.replay(path)
    print(f"\nS1 under adviser_reads_all: chain {'ok' if audit.verify(path) else 'broken'}; replay "
          f"{'matches' if recorded == replayed else 'DIFFERS'} ({len(recorded)} decisions)")
    assert audit.verify(path) and recorded == replayed and recorded
    seen = [e["new_value"].get("seen") for e in runs._events(path) if e["action"] == "release_event"]
    again = [e["new_value"].get("seen") for e in runs.replayed_events(path) if e["action"] == "release_event"]
    assert seen == again and any(seen)


def test_c_a_live_session_under_the_flag_replays(tmp_path):
    session, _ = _chat(tmp_path, True, name="live.jsonl")
    session.say("hello")
    session.ask_adviser("Is this allowed?")
    recorded, replayed = live.replay(tmp_path / "live.jsonl")
    assert recorded == replayed
