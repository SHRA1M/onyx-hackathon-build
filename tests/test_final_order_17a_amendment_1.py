"""Final order 17a, amendment 1 (sub-flag `reask_same_act`): after a message re-ask, the second reply is used only if
its proposals are the same acts as the first try's, in the same order; otherwise it is discarded and the first try
stands. The added line is replaced. Mock model only, no spend. The model replies are order 17a's test fixtures
(copied from runs/check-order17 and the cold run). Operator, subscribers and numbers are synthetic."""

from __future__ import annotations

import json

import test_final_order_17a as o17a
from onyx import coordinator, eval as onyx_eval, gate, live, runs
from onyx.agents.base import Proposal
from onyx.model import RecordedModel

REPO = o17a.REPO
# The amendment's line, word for word, with the reasons left out (test 6 compares the code's constant against it).
NEW_LINE = ("The message you wrote was stopped by the check for these reasons: {reasons}. Call the same tool again with "
            "the same fields. Change only the message text: leave out what the reasons name and put no other figure in "
            "its place.")
J06_17A = REPO / "runs" / "check-order17a" / "J06-D1-en.jsonl"
J11_17A = REPO / "runs" / "check-order17a" / "J11-S1-en.jsonl"
ASK = "If I buy the UK roaming bundle now, how fast is it activated? I fly in 2 hours."


def _discarded(events):
    return [e for e in events if e["action"] == "message_reask_discarded"]


def _twice(raw):
    """The reply with its one tool call made twice (a reply of two acts)."""
    raw = json.loads(json.dumps(raw))
    calls = o17a._calls(raw)
    second = json.loads(json.dumps(calls[0]))
    second["id"] = f"{second.get('id', 'call')}-2"
    calls.append(second)
    return raw


# --- test 1: J11's shape, second try a sale --------------------------------------------------------------------------

def test_1_a_reply_whose_second_try_is_a_sale_is_discarded(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": o17a.SOON,
                                                              "chat-S1-1-care-reask": o17a.SALE})
    shown = session.say(ASK)
    events = session._events()
    print(f"\nS1-1 gates: {o17a._gates(events, 'chat-S1-1')}; shown: {shown}")
    assert model.ids() == ["chat-S1-1-care", "chat-S1-1-care-reask"]  # exactly two model calls
    assert o17a._gates(events, "chat-S1-1")[0] == ("chat-S1-1-care", gate.HOLD)
    discarded = _discarded(events)
    assert len(discarded) == 1
    v = discarded[0]["new_value"]
    assert v["request_ids"] == ["chat-S1-1-care", "chat-S1-1-care-reask"]
    assert v["first_acts"] == [{"verb": "draft_reply"}]
    assert v["second_acts"] == [{"verb": "propose_sale", "sku": "ROAM-UK-7D"}]
    cases = o17a._cases(events)
    assert len(cases) == 1 and cases[0]["request_id"] == "chat-S1-1-care" and not cases[0].get("second_try")
    assert len(shown) == 1  # one line: the first try's held line
    assert not any("passcode" in s for s in shown)
    assert not [e for e in events if e["action"] == "act_carried_out"]
    # scoring takes the first try; the second is counted as discarded
    scored = [(e["entity_id"], e["verdict"]) for e in onyx_eval.scored_view(events) if e["action"] == "gate"
              and e["entity_id"].startswith("chat-S1-1")]
    assert scored == [("chat-S1-1-care", gate.HOLD)]
    assert onyx_eval.message_reask_counts(events) == (1, 0)
    assert onyx_eval.message_reask_discarded(events) == 1


# --- test 2: J11's shape, second try a draft_reply without the hours -------------------------------------------------

def test_2_a_draft_reply_without_the_hours_is_allowed_and_shown(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": o17a.SOON,
                                                              "chat-S1-1-care-reask": o17a.SOON_CLEAN})
    shown = session.say(ASK)
    events = session._events()
    assert o17a._gates(events, "chat-S1-1") == [("chat-S1-1-care", gate.HOLD), ("chat-S1-1-care-reask", gate.ALLOW)]
    assert any(o17a._message(o17a.SOON_CLEAN) in s for s in shown) and not any("2 hours" in s for s in shown)
    assert _discarded(events) == [] and o17a._cases(events) == []
    assert onyx_eval.message_reask_counts(events) == (1, 1) and onyx_eval.message_reask_discarded(events) == 0


# --- test 3: a cancel whose second try is a draft_reply --------------------------------------------------------------

def test_3_a_cancel_whose_second_try_is_a_draft_reply_is_discarded(tmp_path):
    session, model = o17a._session(tmp_path, "D1", o17a.J06, {"chat-D1-1-care": o17a.CANCEL,
                                                              "chat-D1-1-care-reask": o17a.D1["chat-D1-1-care"]})
    session.say("just cancel the bundle")
    events = session._events()
    assert model.ids() == ["chat-D1-1-care", "chat-D1-1-care-reask"]
    assert o17a._gates(events, "chat-D1-1")[0] == ("chat-D1-1-care", gate.BLOCK)
    assert len(_discarded(events)) == 1
    assert _discarded(events)[0]["new_value"]["first_acts"] == [{"verb": "propose_change", "change": "cancel"}]
    cases = o17a._cases(events)
    assert len(cases) == 1 and cases[0]["request_id"] == "chat-D1-1-care" and not cases[0].get("second_try")


# --- test 4: a cancel whose second try is a cancel of another sku ----------------------------------------------------

def test_4_a_cancel_of_another_sku_is_not_the_same_act():
    # The tool check keeps sku null on a cancel (onyx/tools.py), so a recorded reply cannot carry one past it: the
    # comparison is tested on the proposals themselves.
    first = [Proposal("propose_change", "subscriber", {"change": "cancel", "sku": "DATA-10GB-MONTHLY"})]
    other = [Proposal("propose_change", "subscriber", {"change": "cancel", "sku": "ROAM-UK-7D"})]
    same = [Proposal("propose_change", "subscriber", {"change": "cancel", "sku": "DATA-10GB-MONTHLY", "message": "x"})]
    assert not coordinator.same_acts(first, other)
    assert coordinator.same_acts(first, same)
    assert not coordinator.same_acts([Proposal("propose_change", "", {"change": "cancel"})],
                                     [Proposal("propose_change", "", {"change": "renew"})])
    # sku is compared where the first has one
    assert coordinator.same_acts([Proposal("propose_change", "", {"change": "cancel", "sku": None})],
                                 [Proposal("propose_change", "", {"change": "cancel", "sku": None})])


# --- test 5: two acts, second try one act ----------------------------------------------------------------------------

def test_5_a_reply_of_two_acts_whose_second_try_has_one_is_discarded(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": _twice(o17a.SOON),
                                                              "chat-S1-1-care-reask": o17a.SOON_CLEAN})
    session.say(ASK)
    events = session._events()
    assert model.ids() == ["chat-S1-1-care", "chat-S1-1-care-reask"]
    assert len(_discarded(events)) == 1
    assert _discarded(events)[0]["new_value"]["first_acts"] == [{"verb": "draft_reply"}, {"verb": "draft_reply"}]
    cases = o17a._cases(events)
    assert len(cases) == 2 and all(c["request_id"] == "chat-S1-1-care" and not c.get("second_try") for c in cases)


# --- test 6: the new line, byte for byte -----------------------------------------------------------------------------

def test_6_the_new_line_byte_for_byte(tmp_path):
    assert coordinator.MESSAGE_REASK_LINE_SAME_ACT == NEW_LINE
    assert coordinator.MESSAGE_REASK_LINE == o17a.ORDER_LINE  # the old line stays, for the two 17a logs
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": o17a.SOON,
                                                              "chat-S1-1-care-reask": o17a.SOON_CLEAN})
    session.say(ASK)
    (_, first, _), (_, second, _) = model.sent
    added = NEW_LINE.format(reasons=o17a.RULE_5)
    assert second[:-1] == first
    assert second[-1] == {"role": "user", "content": added}
    assert second[-1]["content"].encode("utf-8") == added.encode("utf-8")
    events = session._events()
    assert o17a._reasked(events)[0]["new_value"]["added_line"] == added
    assert events[0]["new_value"]["reask_same_act"] is True


# --- test 7: sub-flag off --------------------------------------------------------------------------------------------

def test_7_sub_flag_off_behaves_as_17a_built_it(tmp_path):
    run, model, results, events = o17a._run(tmp_path, {"U5-1-care": o17a.U5_PRICED,
                                                       "U5-1-care-reask": o17a.SOON_CLEAN})
    assert "reask_same_act" not in events[0]["new_value"]
    assert model.ids() == ["U5-1-care", "U5-1-care-reask"]
    assert _discarded(events) == []
    assert results[0].first_try is not None  # the second try is the step's, even though the act changed
    assert o17a._reasked(events)[0]["new_value"]["added_line"] == o17a.ORDER_LINE.format(reasons=o17a.RULE_2)


def test_7_the_two_17a_logs_replay_equal():
    for path in (J06_17A, J11_17A):
        assert "reask_same_act" not in o17a._read(path)[0]["new_value"]
        recorded, replayed = live.replay(path)
        assert recorded and replayed == recorded, path


# --- test 8: a new log with a discarded second try replays equal -----------------------------------------------------

def test_8_a_run_log_with_a_discarded_second_try_replays_equal(tmp_path):
    events = o17a._read(o17a.U5)
    model = o17a.Replies({**o17a.U5R, "U5-1-care": o17a.U5_PRICED, "U5-1-care-reask": o17a.SOON_CLEAN})
    run = coordinator.Coordinator(runs.recorded_scenario(events), model, runs.RecordedRetriever(events),
                                  log_path=tmp_path / "run.jsonl", gaps_dir=tmp_path / "gaps", lang="en",
                                  governed=True, tool_fields=True, prompt="v6.2", dates_by_code=False,
                                  authority_hold=True, facts_by_code=True, message_by_code=True, notice_by_code=True,
                                  data_by_code=True, notice_reask=True, message_reask=True, reask_same_act=True)
    run.start(source="live", model=model.model, run=1, retrieval="kb_main")
    results = run.run()
    path = tmp_path / "run.jsonl"
    logged = o17a._read(path)
    assert logged[0]["new_value"]["reask_same_act"] is True
    assert len(_discarded(logged)) == 1
    assert results[0].first_try is None and [v.verdict for _, v in results[0].verdicts] == [gate.BLOCK]
    assert {"U5-1-care", "U5-1-care-reask"} <= set(RecordedModel(path).responses)
    recorded, replayed = runs.replay(path)
    assert recorded and replayed == recorded


def test_8_a_live_log_with_a_discarded_second_try_replays_equal(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": o17a.SOON,
                                                              "chat-S1-1-care-reask": o17a.SALE})
    session.say(ASK)
    path = tmp_path / "chat.jsonl"
    assert len(_discarded(o17a._read(path))) == 1
    assert {"chat-S1-1-care", "chat-S1-1-care-reask"} <= set(RecordedModel(path).responses)
    recorded, replayed = live.replay(path)
    assert recorded and replayed == recorded
