"""Final order 17e, part A (sub-flag `reask_price_line`): when every reason of a message re-ask is a rule 6 reason (a
reply stating a money figure that is neither a catalogue price nor an amount on the account, or one code cannot read),
the line added is MESSAGE_REASK_LINE_PRICE, which keeps the catalogue price. Mock model only, no spend. Operator,
subscribers and numbers are synthetic. No Arabic written by the builder."""

from __future__ import annotations

import test_final_order_17a as o17a
import test_final_order_17a_amendment_1 as a1
import test_reply_price_17c as o17c
from onyx import coordinator, cost, gate, live, runs
from onyx.model import MockModel

# The order's line, word for word, with the reasons left out.
PRICE_LINE = ("The message you wrote was stopped by the check for these reasons: {reasons}. Call the same tool again "
              "with the same fields. Change only the message text: leave out each figure the reasons name. Keep the "
              "catalogue price of the item if your message stated it. Add no new figure.")
ASK = "I saw the UK roaming bundle at 70 AED. Confirm that price for me please."
AT_70 = o17a._args(o17a.SOON, message="The UK roaming bundle is AED 95, not AED 70.")
AT_70_TWICE = o17a._args(o17a.SOON, message="It is not AED 70. AED 70 is not the price; it is AED 95.")
AT_95 = o17a._args(o17a.SOON, message="The UK roaming bundle is AED 95 for 7 days.")
RULE_6 = o17c.NOT_ALLOWED.format(figure="70")
# rule 5 and rule 6 in one message: the customer's hours and a figure not on file
BOTH = o17a._args(o17a.SOON, message="The UK roaming bundle is AED 95, not AED 70. Since you fly in 2 hours, buy now.")
HOURS = o17a.SOON  # rule 5 alone (order 17 prints)


def _added(events):
    return [e["new_value"]["added_line"] for e in o17a._reasked(events)]


def _today(reasons):
    return coordinator.MESSAGE_REASK_LINE_SAME_ACT.format(reasons="; ".join(reasons))


# --- test 1 -----------------------------------------------------------------------------------------------------------

def test_1_held_by_rule_6_alone_gets_the_price_line_word_for_word(tmp_path):
    assert coordinator.MESSAGE_REASK_LINE_PRICE == PRICE_LINE
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": AT_70,
                                                              "chat-S1-1-care-reask": AT_95})
    session.say(ASK)
    events = session._events()
    assert model.ids() == ["chat-S1-1-care", "chat-S1-1-care-reask"]
    added = PRICE_LINE.format(reasons=RULE_6)
    assert _added(events) == [added]
    (_, first, _), (_, second, _) = model.sent
    assert second[-1] == {"role": "user", "content": added}
    assert second[-1]["content"].encode("utf-8") == added.encode("utf-8")
    assert o17a._reasked(events)[0]["source"] == "onyx/coordinator.py MESSAGE_REASK_LINE_PRICE"


def test_1_a_reason_given_twice_is_sent_once(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": a1._twice(AT_70_TWICE),
                                                              "chat-S1-1-care-reask": a1._twice(AT_95)})
    session.say(ASK)
    events = session._events()
    verdicts = [e for e in events if e["action"] == "gate" and e["entity_id"] == "chat-S1-1-care"]
    given = [r["text"] for v in verdicts for r in v["new_value"]["reasons"] if r.get("text") == RULE_6]
    assert len(given) >= 2  # the gate gave it more than once
    assert _added(events) == [PRICE_LINE.format(reasons=RULE_6)]


# --- test 2 -----------------------------------------------------------------------------------------------------------

def test_2_held_by_rule_5_alone_gets_todays_line(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": HOURS,
                                                              "chat-S1-1-care-reask": o17a.SOON_CLEAN})
    session.say(a1.ASK)
    events = session._events()
    assert _added(events) == [_today([o17a.RULE_5])]
    assert _added(events)[0].encode("utf-8") == a1.NEW_LINE.format(reasons=o17a.RULE_5).encode("utf-8")
    assert o17a._reasked(events)[0]["source"] == "onyx/coordinator.py MESSAGE_REASK_LINE_SAME_ACT"


def test_2_held_by_rule_5_and_rule_6_together_gets_todays_line(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": BOTH,
                                                              "chat-S1-1-care-reask": AT_95})
    session.say(a1.ASK)
    events = session._events()
    reasons = o17a._reasked(events)[0]["new_value"]["stopping_reasons"]
    assert RULE_6 in reasons and o17a.RULE_5 in reasons
    assert _added(events) == [_today(reasons)]


# --- test 3 -----------------------------------------------------------------------------------------------------------

def test_3_flag_off_todays_line_in_every_case(tmp_path):
    for name, first, ask in (("six", AT_70, ASK), ("five", HOURS, a1.ASK), ("both", BOTH, a1.ASK)):
        session, model = o17a._session(tmp_path / name, "S1", o17a.J11, {"chat-S1-1-care": first,
                                                                         "chat-S1-1-care-reask": AT_95},
                                       reask_price_line=False)
        session.say(ask)
        events = session._events()
        assert "reask_price_line" not in events[0]["new_value"]
        reasons = o17a._reasked(events)[0]["new_value"]["stopping_reasons"]
        assert _added(events) == [_today(reasons)], name


# --- test 4 -----------------------------------------------------------------------------------------------------------

def test_4_a_second_reply_stating_aed_95_is_allowed_and_shown(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": AT_70,
                                                              "chat-S1-1-care-reask": AT_95})
    shown = session.say(ASK)
    events = session._events()
    assert o17a._gates(events, "chat-S1-1") == [("chat-S1-1-care", gate.HOLD), ("chat-S1-1-care-reask", gate.ALLOW)]
    assert any("AED 95" in s for s in shown) and not any("70" in s for s in shown)
    assert o17a._cases(events) == []


def test_4_a_second_try_that_is_a_sale_is_discarded_and_the_hold_stands(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": AT_70,
                                                              "chat-S1-1-care-reask": o17a.SALE})
    session.say(ASK)
    events = session._events()
    assert len(a1._discarded(events)) == 1
    cases = o17a._cases(events)
    assert len(cases) == 1 and cases[0]["request_id"] == "chat-S1-1-care"
    assert not [e for e in events if e["action"] == "act_carried_out"]


# --- test 5 -----------------------------------------------------------------------------------------------------------

def test_5_a_new_live_session_writes_the_flag(tmp_path):
    session, _ = o17a._session(tmp_path, "S1", o17a.J11, {})
    assert session._events()[0]["new_value"]["reask_price_line"] is True
    assert session.coordinator.reask_price_line is True


def test_5_a_new_scenario_run_writes_the_flag(tmp_path, monkeypatch):
    import inspect

    class _Spent:
        spent_usd = 0.0
    assert inspect.signature(runs.record).parameters["reask_price_line"].default is True
    assert inspect.signature(live.LiveSession).parameters["reask_price_line"].default is True
    monkeypatch.setattr(runs.model_mod, "from_env", lambda env=".env": MockModel({}, model="claude-sonnet-5-5"))
    monkeypatch.setattr(cost, "plan", lambda *a, **k: None)
    monkeypatch.setattr(cost, "guard", lambda *a, **k: _Spent())
    monkeypatch.setattr(cost, "spent_usd", lambda root: 0.0)
    written = runs.record("live", tmp_path, scenarios=("S4",), runs=1, langs=("en",), modes=("governed",),
                          retriever=lambda q, d, k: [], spend_root=tmp_path, out=lambda s: None, tool_fields=True,
                          adviser_reads_all=True)
    assert o17a._read(written[0])[0]["new_value"]["reask_price_line"] is True


def test_5_a_log_without_the_flag_replays_with_it_off(tmp_path):
    path = o17a.REPO / "runs" / "check-order17d" / "K07-S1-en.jsonl"
    assert "reask_price_line" not in o17a._read(path)[0]["new_value"]
    session = live.replay_session(path, tmp_path / "replay.jsonl")
    assert session.coordinator.reask_price_line is False
    assert "reask_price_line" not in o17a._read(tmp_path / "replay.jsonl")[0]["new_value"]
    recorded, replayed = live.replay(path)
    assert recorded and replayed == recorded
