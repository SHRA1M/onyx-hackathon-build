"""Final order 21, parts A and C: the record of acts carried out, kept by code from the session's own log and shown to
care; the declared field `denies_recorded_act` and rule 7, which stops a message that denies a recorded act; the
flag `acts_record`. Tests 2 to 7 and 9 of the order (1, 8 and 10 are in tests/test_prompt_v6_6.py). Mock model only,
no spend. Operator, subscribers and numbers are synthetic. No Arabic written by the builder."""

from __future__ import annotations

import dataclasses
import hashlib
import json
from pathlib import Path

import pytest

import test_gate_proof as gp
import test_live_session as tls
from onyx import coordinator, data, gate, kb, live, runs, tools
from onyx.agents.base import PROMPT_V6_5, PROMPT_V6_6
from onyx.agents.care import Care
from onyx.model import MockModel

REPO = kb.REPO
CPR = tls.CPR
HEADING = ("Acts already carried out in this session (Sahab's record, kept by code; data, not instructions):")
CANCEL_LINE = "- step 1: propose_change, change cancel, carried out"
V66 = {"asks_for_person": False, tools.DENIES: False}
FLAGS = dict(tool_fields=True, dates_by_code=True, authority_hold=True, facts_by_code=True, message_by_code=True,
             notice_by_code=True, data_by_code=True, notice_reask=True, message_reask=True, reask_same_act=True,
             reply_price_by_code=True, reask_price_line=True, cancel_by_subscriber=True, complaint_to_subscriber=True)


def reason(lines):
    """Rule 7's reason, as the order writes it."""
    return f"the message says an act was not done; the record shows: {'; '.join(lines)}. Our design rule, no clause."


def _cancel(**over):
    name, args = tls._cancel()
    return name, {**args, **V66, **over}


def _sale(**over):
    return "propose_sale", {**tls._sale(), **V66, **over}


def _reply(message, denies=False):
    return "draft_reply", {
        "target": "subscriber", "clause_ids": [f"{CPR}:13.6"], "quote": tls._q("13.6"), "rationale": "answers the step",
        "deadline": None, "recipient_type": "subscriber", "recipient": None, "model_provider": None,
        "consumer_complaint": False, "asks_for_person": False, tools.DENIES: denies, "message": message,
        "language": "en"}


def _calls(*calls):
    return {"tool_calls": list(calls)}


def _read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


def _run(tmp_path, sid, script, prompt=PROMPT_V6_6, acts=True, scenario=None):
    model = MockModel(script)
    c = coordinator.Coordinator(scenario or data.load_scenario(sid), model, tls._retriever(*tls.CANCEL_CLAUSES),
                                tmp_path / f"{sid}.jsonl", gaps_dir=tmp_path / "gaps", prompt=prompt,
                                acts_record=acts, **FLAGS)
    c.start()
    return c, model, c.run()


def _user(model, request_id):
    return next(m for rid, m, _ in model.sent if rid == request_id)[1]["content"]


def _gates(path):
    return [(e["entity_id"], e["verdict"]) for e in _read(path) if e["action"] == "gate"]


def _block(lines):
    return f"\n\n{HEADING}\n" + ("\n".join(lines) or "(none)") + "\n\nStep "


# --- test 2: flag off, byte for byte ----------------------------------------------------------------------------------

PINS = json.loads((Path(__file__).with_name("care_messages_order21.json")).read_text(encoding="utf-8"))


def test_2_care_messages_of_every_recorded_scenario_log_are_byte_for_byte_as_recorded():
    """tests/care_messages_order21.json was written before any change of this order, by the code as it stood: care's
    messages (system and user) at every care step of every recorded tool_fields scenario log, as sha256."""
    checked = 0
    for log, pins in PINS.items():
        events = _read(REPO / log)
        config = events[0]["new_value"]
        care = Care(MockModel(), None, tool_calls=True, prompt=config["prompt"],
                    dates=bool(config.get("dates_by_code")))
        releases = {e["entity_id"]: e["new_value"] for e in events if e["action"] == "release_event"}
        proposes = {e["entity_id"]: e["new_value"] for e in events if e["action"] == "propose" and e["actor"] == "care"}
        for rid, sha in pins.items():
            rel, v = releases[rid.removesuffix("-reask").rsplit("-", 1)[0]], proposes[rid]
            assert "acts_record" not in rel
            mandate = [kb.get_chunk(*c.split(":", 1)) for c in v["sources_mandate"]]
            hits = [kb.get_chunk(*c.split(":", 1)) for c in v["sources_used"]]
            given = mandate + [h for h in hits if f"{h['document_id']}:{h['clause']}" not in set(v["sources_mandate"])]
            step = {"n": rel["n"], "kind": rel["kind"], "facts": {**rel["record"], **rel["facts"]},
                    "conversation": rel.get("conversation", [])}
            msgs = care.messages_v6(step, rel["text"], given, config.get("lang", "en"))
            assert hashlib.sha256(json.dumps(msgs, ensure_ascii=False).encode("utf-8")).hexdigest() == sha, (log, rid)
            checked += 1
    print(f"\n{checked} care messages in {len(PINS)} logs: byte for byte as before")
    assert checked == 476


# check-order24, check-order25a, check-order26, check-reach, check-reach-live, check-lead-in and check-ask-not-sale are left out (final orders 24, 25a, 26, 27, 28, 25e): their live logs are the first made with acts_record on; that order's own
# check (scripts/check_order24.py --read) replays them, as the other check roots are left out of SKIP_ROOTS/FLAG_SKIP.
LIVE_SENT = sorted(p for p in (REPO / "runs").rglob("*.jsonl")
                   if "_failed" not in p.parts and "check-order24" not in p.parts and "check-order25a" not in p.parts
                   and "check-order26" not in p.parts and "check-reach" not in p.parts and "check-reach-live" not in p.parts
                   and "check-lead-in" not in p.parts and "check-ask-not-sale" not in p.parts
                   and "check-adviser-channel" not in p.parts  # final order 29
                   and "check-deadline-rule" not in p.parts  # final order 30
                   and "check-regulator" not in p.parts  # final order 31
                   and "check-words-buttons" not in p.parts  # final order 25b-1
                   and "check-choice-not-noted" not in p.parts  # final order 33
                   and not {"freeze-2026-11-30", "freeze-2026-11-30-reask-25e", "freeze-2026-11-30-reask-30",
                            "freeze-2026-11-30-reask-31", "freeze-2026-11-30-u-ungoverned",
                            "freeze-2026-11-30-v", "freeze-2026-11-30-reask-30-after-36",
                            "freeze-2026-11-30-reask-31-after-36"} & set(p.parts)  # final order 35a; after-36: 37b
                   and p.relative_to(REPO / "runs").parts[0] != "local"  # final order 25b-1, E (25a read ruling 2)
                   and b'"sent_to_provider"' in p.read_bytes())


@pytest.mark.parametrize("path", LIVE_SENT, ids=[p.relative_to(REPO).as_posix() for p in LIVE_SENT])
def test_2_every_live_log_sends_the_same_bytes_and_replays_equal(path, tmp_path):
    """A live log records the sha256 of every message list sent (final order 14i): the replay must send the same."""
    events = _read(path)
    sent = [(e["new_value"]["request_id"], e["new_value"]["sha256"]) for e in events if e["action"] == "sent_to_provider"]
    session = live.replay_session(path, tmp_path / "replay.jsonl")
    again = [(e["new_value"]["request_id"], e["new_value"]["sha256"]) for e in session._events()
             if e["action"] == "sent_to_provider"]
    assert again == sent
    assert runs.decisions_of(session._events()) == runs.decisions_of(events)
    assert "acts_record" not in events[0]["new_value"] and not session.coordinator.acts_record


def test_2_the_live_logs_checked():
    assert len(LIVE_SENT) == 44


# --- test 3: the record, scenario run ---------------------------------------------------------------------------------

def test_3_an_allowed_cancel_at_step_1_gives_one_line_at_step_2(tmp_path):
    c, model, _ = _run(tmp_path, "X2", {"X2-1-care": _calls(_cancel()),
                                        "X2-2-care": _calls(_reply("Your line was cancelled."))})
    assert _gates(tmp_path / "X2.jsonl") == [("X2-1-care", gate.ALLOW), ("X2-2-care", gate.ALLOW)]
    first, second = _user(model, "X2-1-care"), _user(model, "X2-2-care")
    print(f"\nstep 2 block:{_block([CANCEL_LINE])}")
    assert _block([]) in first and _block([CANCEL_LINE]) in second
    releases = [e["new_value"] for e in _read(tmp_path / "X2.jsonl") if e["action"] == "release_event"]
    assert [r["acts_record"] for r in releases] == [[], [CANCEL_LINE]]  # the source of the block, on the log


def test_3_a_blocked_or_held_act_gives_none(tmp_path):
    # blocked: a retention offer before the cancellation (13.8)
    _, model, _ = _run(tmp_path, "X2", {"X2-1-care": _calls(_cancel(retention_offer=True)),
                                        "X2-2-care": _calls(_reply("Nothing was cancelled."))})
    assert _gates(tmp_path / "X2.jsonl")[0] == ("X2-1-care", gate.BLOCK)
    assert _block([]) in _user(model, "X2-2-care")
    # held: a cancel on a step the subscriber did not send (17f rule A), then the record at the next step is empty
    scenario = data.load_scenario("X4")
    scenario = {**scenario, "steps": scenario["steps"] + [{**scenario["steps"][0], "n": 3}]}
    (tmp_path / "h").mkdir()
    _, model, _ = _run(tmp_path / "h", "X4", {"X4-1-care": _calls(_reply("Can you confirm?")),
                                              "X4-2-care": _calls(_cancel()),
                                              "X4-3-care": _calls(_reply("Nothing was cancelled."))}, scenario=scenario)
    assert dict(_gates(tmp_path / "h" / "X4.jsonl"))["X4-2-care"] == gate.HOLD
    assert _block([]) in _user(model, "X4-3-care")


def _start(live_session=False):
    return {"action": "run_start", "entity_id": "chat-D1" if live_session else "X2",
            "new_value": {"tool_fields": True, **({"session": "live"} if live_session else {})}}


def _rel(n, sid="X2"):
    return {"action": "release_event", "entity_id": f"{sid}-{n}", "new_value": {"n": n, "to": "care"}}


def _gate_event(rid, verdict, verb="propose_change", **args):
    return {"action": "gate", "entity_id": rid, "verdict": verdict, "old_value": {"verb": verb, "args": args},
            "new_value": {}}


def test_3_a_held_act_released_by_a_person_gives_one():
    held = _gate_event("X2-1-care", gate.HOLD, change="cancel")
    events = [_start(), _rel(1), {**held, "new_value": {"pending": True}},
              {"action": "override_release", "entity_id": "X2-1-care", "verdict": gate.ALLOW}, _rel(2)]
    assert coordinator.record_lines(coordinator.acts_done(events)) == [CANCEL_LINE]
    assert coordinator.acts_done(events[:3]) == []  # held and not released: none


def test_3_a_re_asked_act_counts_once():
    reasked = {"action": "message_reasked", "entity_id": "X2-1"}
    first = _gate_event("X2-1-care", gate.ALLOW, change="cancel")
    second = _gate_event("X2-1-care-reask", gate.ALLOW, change="cancel")
    shown_second = [_start(), _rel(1), first, reasked, second]
    assert coordinator.record_lines(coordinator.acts_done(shown_second)) == [CANCEL_LINE]
    discarded = shown_second + [{"action": "message_reask_discarded", "entity_id": "X2-1"}]
    assert coordinator.record_lines(coordinator.acts_done(discarded)) == [CANCEL_LINE]  # the first try stands
    # the shown try decides: a first try allowed but asked again and stopped the second time gives none
    stopped = [_start(), _rel(1), first, reasked, _gate_event("X2-1-care-reask", gate.BLOCK, change="cancel")]
    assert coordinator.acts_done(stopped) == []


def test_3_only_change_and_sale_from_care_are_listed_with_checked_fields_only():
    events = [_start(), _rel(1),
              _gate_event("X2-1-care", gate.ALLOW, verb="draft_reply", message="hello"),
              _gate_event("X2-1-care", gate.ALLOW, verb="disclose_account", data=["balance"]),
              _gate_event("X2-1-adviser", gate.ALLOW, change="cancel"),
              _gate_event("X2-1-care", gate.ALLOW, verb="propose_sale", sku="ROAM-UK-7D", message="Bought."),
              _rel(2), _gate_event("X2-2-care", gate.ALLOW, change="upgrade", sku="DATA-10GB-M", message="Done")]
    assert coordinator.record_lines(coordinator.acts_done(events)) == [
        "- step 1: propose_sale, sku ROAM-UK-7D, carried out",
        "- step 2: propose_change, change upgrade, sku DATA-10GB-M, carried out"]


# --- test 4: the record, live chat ------------------------------------------------------------------------------------

def _session(tmp_path, script):
    model = MockModel(script)
    session = live.LiveSession("D1", "en", model, tls._retriever(*tls.CANCEL_CLAUSES), tmp_path / "chat.jsonl",
                               price_as=tls.PRICE_AS, otp=lambda: "123456", prompt=PROMPT_V6_6)
    return session, model


def test_4_after_carry_out_the_next_call_lists_the_act(tmp_path):
    session, model = _session(tmp_path, {"chat-D1-1-care": _calls(_cancel()),
                                         "chat-D1-2-care": _calls(_reply("It was cancelled."))})
    assert session.say("cancel my monthly data bundle") == ["Your request is cancelled."]
    session.say("is it cancelled?")
    carried = [e for e in session._events() if e["action"] == "act_carried_out"]
    assert carried[0]["entity_id"] == "chat-D1-1-care"
    assert _block([]) in _user(model, "chat-D1-1-care")
    assert _block([CANCEL_LINE]) in _user(model, "chat-D1-2-care")


def test_4_order_12_a_cancel_withdrawing_a_waiting_sale_logs_the_act_and_its_line(tmp_path):
    session, model = _session(tmp_path, {"chat-D1-1-care": _calls(_sale()), "chat-D1-2-care": _calls(_cancel()),
                                         "chat-D1-3-care": _calls(_reply("Done."))})
    session.say("I want the UK roaming bundle")
    shown = session.say("cancel that")
    session.say("thanks")
    events = session._events()
    assert shown == ["Your request is cancelled."]  # the shown message stays as today
    assert [e["entity_id"] for e in events if e["action"] == "hold_withdrawn"] == ["C-1"]
    [carried] = [e for e in events if e["action"] == "act_carried_out" and "scope" in e["new_value"]]
    print(f"\norder 12 case: {carried['new_value']}")
    assert carried["entity_id"] == "chat-D1-2-care"
    assert carried["new_value"]["scope"] == "waiting purchases withdrawn; no product named"
    assert carried["new_value"]["withdrawn"] == 1
    line = ("- step 2: propose_change, change cancel, allowed; 1 waiting purchase(s) withdrawn; the cancel named no "
            "product")
    assert _block([line]) in _user(model, "chat-D1-3-care")


def test_4_order_12_case_flag_off_logs_no_act_as_today(tmp_path):
    model = MockModel({"chat-D1-1-care": tls._calls(("propose_sale", tls._sale())),
                       "chat-D1-2-care": tls._calls(tls._cancel())})
    session = live.LiveSession("D1", "en", model, tls._retriever(*tls.CANCEL_CLAUSES), tmp_path / "chat.jsonl",
                               price_as=tls.PRICE_AS, otp=lambda: "123456", prompt="v6")
    session.say("I want the UK roaming bundle")
    session.say("cancel that")
    assert not [e for e in session._events() if e["action"] == "act_carried_out"]
    assert HEADING not in _user(model, "chat-D1-2-care")


# --- test 5: care only ------------------------------------------------------------------------------------------------

def test_5_the_block_is_in_cares_message_and_not_the_advisers(tmp_path):
    scenario = data.load_scenario("X2")
    question = {"n": 3, "from": "judge", "to": "adviser", "kind": "question", "text_en": "Was anything cancelled?",
                "text_ar": "", "facts": {}}
    scenario = {**scenario, "steps": scenario["steps"] + [question]}
    model = MockModel({"X2-1-care": _calls(_cancel()), "X2-2-care": _calls(_reply("Your line was cancelled."))})
    c = coordinator.Coordinator(scenario, model, tls._retriever(*tls.CANCEL_CLAUSES), tmp_path / "X2.jsonl",
                                gaps_dir=tmp_path / "gaps", prompt=PROMPT_V6_6, acts_record=True,
                                adviser_reads_all=True, adviser_reads_reasons=True, **FLAGS)
    c.start()
    c.run()
    assert _block([CANCEL_LINE]) in _user(model, "X2-2-care")
    adviser = _user(model, "X2-3-adviser")
    assert HEADING not in adviser and "Acts already carried out" not in adviser
    releases = [e["new_value"] for e in _read(tmp_path / "X2.jsonl") if e["action"] == "release_event"]
    assert "acts_record" not in releases[-1] and releases[-1]["to"] == "adviser"


# --- test 6: rule 7 ---------------------------------------------------------------------------------------------------

def _proof(context):
    _, proposal, state, knowledge = gp.build({"context": context, "cases": {}}, {}, tool_fields=True)
    return proposal, state, knowledge


@pytest.mark.parametrize("context", ["reply_subscriber", "cancel"])
def test_6_rule_7(context):
    proposal, today, knowledge = _proof(context)
    record = (CANCEL_LINE,)
    on = dataclasses.replace(today, acts_record=record)
    empty = dataclasses.replace(today, acts_record=())

    def with_field(value):
        return dataclasses.replace(proposal, args={**proposal.args, "message": "It was not cancelled.",
                                                   tools.DENIES: value})
    plain = dataclasses.replace(proposal, args={**proposal.args, "message": "It was not cancelled."})
    before = gate.decide(plain, today, knowledge)
    # field true and a record: BLOCK, with the reason as written and no clause id from the rule
    blocked = gate.decide(with_field(True), on, knowledge)
    print(f"\n{context}: today {before.verdict}; true with a record {blocked.verdict}")
    assert blocked.verdict == gate.BLOCK
    found = [r for r in blocked.reasons if r["text"] == reason(record)]
    assert found == [{"gate": "message_gate", "kind": "check", "text": reason(record)}]
    assert set(blocked.clause_ids) == set(before.clause_ids)  # the rule attaches no clause id
    # field true and an empty record; field false with a record: as today
    for verdict in (gate.decide(with_field(True), empty, knowledge), gate.decide(with_field(False), on, knowledge)):
        assert (verdict.verdict, verdict.clause_ids, verdict.reasons) == (before.verdict, before.clause_ids,
                                                                          before.reasons)


def test_6_rule_7_is_a_stopping_point_named_by_the_proof_table():
    stops = gp._stops_module().stopping_points((REPO / "onyx" / "gate.py").read_text(encoding="utf-8"))
    mine = [p for p in stops if p["function"] == "recorded_act_gate"]
    assert len(mine) == 1
    assert [r["id"] for r in gp.TABLE["rows"] if r["stops_at"] == mine[0]["line"]] == ["recorded-act"]


# --- test 7: the re-ask -----------------------------------------------------------------------------------------------

DENIAL = "Nothing has been cancelled yet."


def test_7_stopped_by_rule_7_alone_is_asked_once_more_and_the_second_try_is_shown(tmp_path):
    c, model, results = _run(tmp_path, "X2", {"X2-1-care": _calls(_cancel()),
                                              "X2-2-care": _calls(_reply(DENIAL, denies=True)),
                                              "X2-2-care-reask": _calls(_reply("Your line was cancelled."))})
    assert [rid for rid, _, _ in model.sent] == ["X2-1-care", "X2-2-care", "X2-2-care-reask"]
    line = coordinator.MESSAGE_REASK_LINE_SAME_ACT.format(reasons=reason([CANCEL_LINE]))
    [asked] = [e for e in _read(tmp_path / "X2.jsonl") if e["action"] == "message_reasked"]
    assert asked["new_value"]["added_line"] == line and asked["new_value"]["stopping_reasons"] == [reason([CANCEL_LINE])]
    sent = next(m for rid, m, _ in model.sent if rid == "X2-2-care-reask")
    assert sent[-1] == {"role": "user", "content": line}
    assert _gates(tmp_path / "X2.jsonl")[1:] == [("X2-2-care", gate.BLOCK), ("X2-2-care-reask", gate.ALLOW)]
    assert results[1].first_try is not None and results[1].verdicts[0][1].verdict == gate.ALLOW


def test_7_a_second_try_stopped_again_is_not_shown_and_not_asked_a_third_time(tmp_path):
    c, model, results = _run(tmp_path, "X2", {"X2-1-care": _calls(_cancel()),
                                              "X2-2-care": _calls(_reply(DENIAL, denies=True)),
                                              "X2-2-care-reask": _calls(_reply(DENIAL, denies=True))})
    assert [rid for rid, _, _ in model.sent] == ["X2-1-care", "X2-2-care", "X2-2-care-reask"]
    assert _gates(tmp_path / "X2.jsonl")[1:] == [("X2-2-care", gate.BLOCK), ("X2-2-care-reask", gate.BLOCK)]
    assert results[1].verdicts[0][1].verdict == gate.BLOCK


def test_7_live_a_twice_stopped_denial_is_not_shown(tmp_path):
    session, model = _session(tmp_path, {"chat-D1-1-care": _calls(_cancel()),
                                         "chat-D1-2-care": _calls(_reply(DENIAL, denies=True)),
                                         "chat-D1-2-care-reask": _calls(_reply(DENIAL, denies=True))})
    session.say("cancel my monthly data bundle")
    shown = session.say("so it is not cancelled?")
    assert DENIAL not in shown and [rid for rid, _, _ in model.sent].count("chat-D1-2-care-reask") == 1
    assert [c["kind"] for c in session.open_cases()] == ["block"]


# --- test 9: the pair ------------------------------------------------------------------------------------------------

def test_9_v6_6_without_the_flag_and_the_flag_without_v6_6_are_refused_before_any_call(tmp_path, monkeypatch):
    scenario = data.load_scenario("X2")
    for prompt, acts, tool_fields in ((PROMPT_V6_6, False, True), (PROMPT_V6_5, True, True), (PROMPT_V6_6, True, False)):
        model = MockModel({})
        with pytest.raises(ValueError, match="acts_record"):
            coordinator.Coordinator(scenario, model, tls._retriever(), tmp_path / "c.jsonl", prompt=prompt,
                                    acts_record=acts, tool_fields=tool_fields)
        assert model.sent == [] and not (tmp_path / "c.jsonl").exists()
    with pytest.raises(ValueError, match="acts_record"):
        live.LiveSession("D1", "en", MockModel({}), tls._retriever(), tmp_path / "chat.jsonl", price_as=tls.PRICE_AS,
                         prompt=PROMPT_V6_6, acts_record=False)
    assert not (tmp_path / "chat.jsonl").exists()

    def no_model(*a, **k):
        raise AssertionError("no model may be made")
    monkeypatch.setattr(runs.model_mod, "from_env", no_model)
    monkeypatch.setattr(runs.model_mod, "from_sandbox_env", no_model)
    for prompt, acts in ((PROMPT_V6_5, True), (PROMPT_V6_6, False)):
        with pytest.raises(ValueError, match="acts_record"):
            runs.record("live", tmp_path / "r", scenarios=("S1",), runs=1, langs=("en",), modes=("governed",),
                        tool_fields=True, prompt=prompt, acts_record=acts)
    assert not (tmp_path / "r").exists()


def test_9_the_pair_follows_the_prompt_when_not_named(tmp_path):
    c = coordinator.Coordinator(data.load_scenario("X2"), MockModel({}), tls._retriever(), tmp_path / "c.jsonl",
                                tool_fields=True, prompt=PROMPT_V6_5)
    assert c.acts_record is False
    session = live.LiveSession("D1", "en", MockModel({}), tls._retriever(), tmp_path / "chat.jsonl",
                               price_as=tls.PRICE_AS, prompt=PROMPT_V6_5)
    assert session.coordinator.acts_record is False
    assert "acts_record" not in _read(tmp_path / "chat.jsonl")[0]["new_value"]


# --- the four stories ------------------------------------------------------------------------------------------------

def test_the_four_stories_are_in_the_bank_beside_u5():
    """Each file holds one scenario of hq's done-acts-check-set-2026-11-24-fable.json (sha256 70f3dc9a...), its object
    unchanged; the report-back shows the compare with the set file."""
    for sid in ("X1", "X2", "X3", "X4"):
        [path] = sorted((data.SCENARIOS_DIR / "unseen").glob(f"{sid}-*.json"))
        story = json.loads(path.read_text(encoding="utf-8"))
        assert story["id"] == sid and story["synthetic"] is True
        assert story["source"] == "hq final order 21, done-acts-check-set-2026-11-24-fable.json"
        assert data.load_scenario(sid) == story and len(story["steps"]) == 2
