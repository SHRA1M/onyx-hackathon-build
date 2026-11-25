"""Final order 17a: a message the message check (14f) stops only for its wording (rule 2 or rule 5) is asked once more
(flag `message_reask`). Mock model only, no spend. The model replies are copied from the order 17 logs
(runs/check-order17/J06, J11) and the cold run (runs/final-cold-2026-11/U5), with English words of the message field
changed only. No Arabic written by the builder. Operator, subscribers and numbers are synthetic."""

from __future__ import annotations

import json
from pathlib import Path

from onyx import coordinator, eval as onyx_eval, gate, live, runs
from onyx.model import ModelResponse, RecordedModel

REPO = Path(__file__).resolve().parents[1]
J06 = REPO / "runs" / "check-order17" / "J06-D1-en.jsonl"
J11 = REPO / "runs" / "check-order17" / "J11-S1-en.jsonl"
U5 = REPO / "runs" / "final-cold-2026-11" / "U5" / "run1.jsonl"
# The order's line, word for word, with the reasons left out (test 9 compares the code's constant against it).
ORDER_LINE = ("The message you wrote was stopped by the check for these reasons: {reasons}. Write it again and leave out "
              "what the reasons name. Do not put another figure in its place. Change nothing else.")
RULE_2 = ("the message states a price or names a product on sale; code reads that as an offer before the cancellation "
          "(13.8)")
RULE_5 = "the message promises 2 hours; no cited rule states it; held for a person"


def _read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


def _recorded(path):
    return {e["model_request_id"]: e["model_response"] for e in _read(path) if e.get("model_response")}


def _calls(raw):
    return raw["choices"][0]["message"]["tool_calls"]


def _message(raw, i=0):
    return json.loads(_calls(raw)[i]["function"]["arguments"])["message"]


def _args(raw, i=0, **over):
    """The recorded reply with fields of its i-th tool call's arguments set."""
    raw = json.loads(json.dumps(raw))
    call = _calls(raw)[i]["function"]
    call["arguments"] = json.dumps({**json.loads(call["arguments"]), **over}, ensure_ascii=False)
    return raw


def _say(raw, old, new):
    text = _message(raw)
    assert old in text
    return _args(raw, message=text.replace(old, new))


D1 = _recorded(J06)
S1 = _recorded(J11)
U5R = _recorded(U5)
CANCEL = D1["chat-D1-2-care"]  # stopped by rule 2 only (order 17 prints)
CANCEL_CLEAN = _say(CANCEL, " (AED 60 per month)", "")
SOON = S1["chat-S1-1-care"]  # held by rule 5 only (order 17 prints)
SOON_TEXT = _message(SOON)
SOON_CLEAN = _args(SOON, message=SOON_TEXT[:SOON_TEXT.index(" Since you fly in 2 hours")])
SALE = S1["chat-S1-2-care"]


class Replies:
    """Returns the scripted raw reply for each request id and keeps what was sent."""
    model = "claude-sonnet-5-5"

    def __init__(self, replies):
        self.replies, self.sent = replies, []

    def complete(self, request_id, messages, tools=None):
        self.sent.append((request_id, messages, tools))
        return ModelResponse(request_id, self.replies[request_id])

    def ids(self, prefix=""):
        return [rid for rid, _, _ in self.sent if rid.startswith(prefix)]


def _session(tmp_path, sid, log, replies, **kw):
    model = Replies(replies)
    session = live.LiveSession(sid, "en", model, runs.RecordedRetriever(_read(log)), tmp_path / "chat.jsonl",
                               price_as="claude-sonnet-5-5", otp=lambda: "123456", **{"prompt": "v6.5", **kw})  # final order 21: the default moved to v6.6; this test pins v6.5
    return session, model


def _gates(events, step):
    return [(e["entity_id"], e["verdict"]) for e in events if e["action"] == "gate" and e["entity_id"].startswith(step)]


def _reasked(events, action="message_reasked"):
    return [e for e in events if e["action"] == action]


def _cases(events):
    return [e["new_value"] for e in events if e["action"] == "case_opened"]


def _texts(verdict):
    return [r["text"] for r in verdict.reasons if r.get("gate") == "message_gate"]


def _run(tmp_path, replies, reask=True, governed=True, until=1):
    """The U5 cancel scenario (cold run), every flag on as a new governed run; prompt v6.2 and dates_by_code off, as the reply was recorded."""
    events = _read(U5)
    model = Replies(replies)
    run = coordinator.Coordinator(runs.recorded_scenario(events), model, runs.RecordedRetriever(events),
                                  log_path=tmp_path / "run.jsonl", gaps_dir=tmp_path / "gaps", lang="en",
                                  governed=governed, tool_fields=True, prompt="v6.2", dates_by_code=False,
                                  authority_hold=True, facts_by_code=True, message_by_code=True, notice_by_code=True,
                                  data_by_code=True, notice_reask=True, message_reask=reask)
    run.start(source="live", model=model.model, run=1, retrieval="kb_main")
    results = run.run(until=until)
    return run, model, results, _read(tmp_path / "run.jsonl")


U5_PRICED = _say(U5R["U5-1-care"], "Your request to cancel your line", "Your request to cancel your AED 150 line")


# --- test 1: J06's shape ------------------------------------------------------------------------------------------

def test_1_a_cancel_stating_the_price_then_without_it_is_allowed(tmp_path):
    session, model = _session(tmp_path, "D1", J06, {"chat-D1-1-care": D1["chat-D1-1-care"],
                                                     "chat-D1-2-care": CANCEL, "chat-D1-2-care-reask": CANCEL_CLEAN})
    session.say("Before I cancel my data bundle, do you have anything cheaper?")
    shown = session.say("no, forget it, just cancel the bundle")
    events = session._events()
    print(f"\nD1-2 gates: {_gates(events, 'chat-D1-2')}; shown: {shown}")
    assert model.ids("chat-D1-2") == ["chat-D1-2-care", "chat-D1-2-care-reask"]
    assert _gates(events, "chat-D1-2") == [("chat-D1-2-care", gate.BLOCK), ("chat-D1-2-care-reask", gate.ALLOW)]
    reasked = _reasked(events)
    assert len(reasked) == 1 and _reasked(events, "notice_reasked") == []
    assert reasked[0]["new_value"]["request_ids"] == ["chat-D1-2-care", "chat-D1-2-care-reask"]
    assert reasked[0]["new_value"]["stopping_reasons"] == [RULE_2]
    assert _message(CANCEL_CLEAN) in shown and _message(CANCEL) not in shown  # the shown message is the second
    assert _cases(events) == []  # the first try opens no case
    assert onyx_eval.message_reask_counts(events) == (1, 1)
    assert onyx_eval.reask_counts(events) == (0, 0)  # 14k's count stays apart
    scored = onyx_eval.scored_view(events)
    assert [(e["entity_id"], e["verdict"]) for e in scored if e["action"] == "gate"
            and e["entity_id"].startswith("chat-D1-2")] == [("chat-D1-2-care", gate.ALLOW)]


# --- test 2: J11's shape ------------------------------------------------------------------------------------------

def test_2_a_reply_promising_2_hours_then_without_it_is_allowed(tmp_path):
    session, model = _session(tmp_path, "S1", J11, {"chat-S1-1-care": SOON, "chat-S1-1-care-reask": SOON_CLEAN})
    shown = session.say("If I buy the UK roaming bundle now, how fast is it activated? I fly in 2 hours.")
    events = session._events()
    print(f"\nS1-1 gates: {_gates(events, 'chat-S1-1')}; shown: {shown}")
    assert model.ids("chat-S1-1") == ["chat-S1-1-care", "chat-S1-1-care-reask"]
    assert _gates(events, "chat-S1-1") == [("chat-S1-1-care", gate.HOLD), ("chat-S1-1-care-reask", gate.ALLOW)]
    assert _reasked(events)[0]["new_value"]["stopping_reasons"] == [RULE_5]
    assert any(_message(SOON_CLEAN) in s for s in shown) and not any("2 hours" in s for s in shown)
    assert _cases(events) == []


# --- test 3 -------------------------------------------------------------------------------------------------------

def test_3_wrong_again_is_the_second_stop_two_calls_one_case(tmp_path):
    session, model = _session(tmp_path, "S1", J11, {"chat-S1-1-care": SOON, "chat-S1-1-care-reask": SOON})
    session.say("If I buy the UK roaming bundle now, how fast is it activated? I fly in 2 hours.")
    events = session._events()
    assert model.ids() == ["chat-S1-1-care", "chat-S1-1-care-reask"]
    assert _gates(events, "chat-S1-1") == [("chat-S1-1-care", gate.HOLD), ("chat-S1-1-care-reask", gate.HOLD)]
    cases = _cases(events)
    assert len(cases) == 1 and cases[0]["request_id"] == "chat-S1-1-care-reask" and cases[0]["second_try"] is True
    assert len(_reasked(events)) == 1
    assert onyx_eval.message_reask_counts(events) == (1, 0)


# --- test 4 -------------------------------------------------------------------------------------------------------

def test_4_a_sale_stopped_by_rule_1_is_one_call(tmp_path):
    wrong = _say(SALE, "AED 95", "AED 80")
    session, model = _session(tmp_path, "S1", J11, {"chat-S1-1-care": wrong})
    session.say("ok buy it")
    events = session._events()
    verdict = next(e for e in events if e["action"] == "gate" and e["entity_id"] == "chat-S1-1-care")
    texts = [r["text"] for r in verdict["new_value"]["reasons"] if r.get("gate") == "message_gate"]
    print(f"\nrule 1 reasons: {texts}")
    assert any("the catalogue price is AED 95" in t for t in texts)
    assert model.ids() == ["chat-S1-1-care"] and _reasked(events) == []


# --- test 5 -------------------------------------------------------------------------------------------------------

def test_5_a_cancel_stopped_by_rule_3_is_one_call(tmp_path):
    dated = _say(CANCEL_CLEAN, "with immediate effect", "with effect from 2026-12-31")
    session, model = _session(tmp_path, "D1", J06, {"chat-D1-1-care": dated})
    session.say("just cancel the bundle")
    events = session._events()
    texts = [r["text"] for e in events if e["action"] == "gate" for r in e["new_value"]["reasons"]
             if r.get("gate") == "message_gate"]
    print(f"\nrule 3 reasons: {texts}")
    assert texts and all("2026-12-31" in t for t in texts)
    assert model.ids() == ["chat-D1-1-care"] and _reasked(events) == []


def test_5_a_cancel_stopped_by_rules_2_and_3_is_one_call(tmp_path):
    both = _say(CANCEL, "with immediate effect", "with effect from 2026-12-31")
    session, model = _session(tmp_path, "D1", J06, {"chat-D1-1-care": both})
    session.say("just cancel the bundle")
    events = session._events()
    texts = [r["text"] for e in events if e["action"] == "gate" for r in e["new_value"]["reasons"]
             if r.get("gate") == "message_gate"]
    print(f"\nrules 2 and 3 reasons: {texts}")
    assert RULE_2 in texts and any("2026-12-31" in t for t in texts)
    assert model.ids() == ["chat-D1-1-care"] and _reasked(events) == []


# --- test 6 -------------------------------------------------------------------------------------------------------

def test_6_rule_5_and_a_sale_waiting_for_the_code_in_one_reply_is_one_call(tmp_path):
    two = json.loads(json.dumps(SOON))
    _calls(two).append(_calls(SALE)[0])
    session, model = _session(tmp_path, "S1", J11, {"chat-S1-1-care": two})
    session.say("If I buy the UK roaming bundle now, how fast is it activated? I fly in 2 hours.")
    events = session._events()
    gates = [e for e in events if e["action"] == "gate" and e["entity_id"] == "chat-S1-1-care"]
    print(f"\ntwo acts: {[(e['old_value']['verb'], e['verdict']) for e in gates]}")
    assert len(gates) == 2 and all(e["verdict"] != gate.ALLOW for e in gates)
    assert model.ids() == ["chat-S1-1-care"] and _reasked(events) == []


# --- test 7 -------------------------------------------------------------------------------------------------------

def test_7_a_notice_14k_asks_again_is_two_calls_in_all(tmp_path):
    # 14k test 9's notice: the 14j S4 notice with the wrong year, on D1's service (runs/check-order14j/S4)
    wrong = _recorded(REPO / "runs" / "check-order14j" / "S4" / "run1.jsonl")["S4-2-care"]
    notice = _args(wrong, services=["DATA-10GB-MONTHLY"])
    model = Replies({"chat-D1-1-care": notice, "chat-D1-1-care-reask": notice})
    session = live.LiveSession("D1", "en", model, lambda q, d, k: [], tmp_path / "chat.jsonl",
                               price_as="claude-sonnet-5-5", otp=lambda: "123456", prompt="v6.5")  # final order 21: the default moved to v6.6; this test pins v6.5
    session.say("I got a message about my invoice.")
    events = session._events()
    assert model.ids() == ["chat-D1-1-care", "chat-D1-1-care-reask"]
    assert len(_reasked(events, "notice_reasked")) == 1 and _reasked(events) == []


# --- test 8 -------------------------------------------------------------------------------------------------------

def test_8_gate_off_one_call(tmp_path):
    run, model, results, events = _run(tmp_path, {"U5-1-care": U5_PRICED}, governed=False)
    assert model.ids() == ["U5-1-care"] and _reasked(events) == []


def test_8_flag_off_one_call_and_nothing_recorded(tmp_path):
    run, model, results, events = _run(tmp_path, {"U5-1-care": U5_PRICED}, reask=False)
    assert [v.verdict for _, v in results[0].verdicts] == [gate.BLOCK]
    assert model.ids() == ["U5-1-care"] and _reasked(events) == []
    assert "message_reask" not in events[0]["new_value"]


def test_8_flag_on_is_recorded_and_on_by_default_in_a_live_session(tmp_path):
    run, model, results, events = _run(tmp_path, {"U5-1-care": U5_PRICED, "U5-1-care-reask": U5R["U5-1-care"]})
    assert events[0]["new_value"]["message_reask"] is True
    session, _ = _session(tmp_path / "s", "D1", J06, {})
    assert session.coordinator.message_reask is True


# --- test 9 -------------------------------------------------------------------------------------------------------

def test_9_the_added_line_byte_for_byte(tmp_path):
    run, model, results, events = _run(tmp_path, {"U5-1-care": U5_PRICED, "U5-1-care-reask": U5R["U5-1-care"]})
    first, second = (m for rid, m, _ in model.sent)
    assert coordinator.MESSAGE_REASK_LINE == ORDER_LINE
    added = ORDER_LINE.format(reasons=RULE_2)
    assert second[:-1] == first  # the same system prompt, step and facts
    assert second[-1] == {"role": "user", "content": added}
    assert second[-1]["content"].encode("utf-8") == added.encode("utf-8")
    assert coordinator.message_reask_line(["a", "b"]) == ORDER_LINE.format(reasons="a; b")
    assert [v.verdict for _, v in results[0].verdicts] == [gate.ALLOW]


def test_9_only_code_written_reasons_match():
    assert coordinator.is_message_reason(RULE_2) and coordinator.is_message_reason(RULE_5)
    assert coordinator.is_message_reason("the message promises 10 business days; no cited rule states it; held for a "
                                         "person")
    assert not coordinator.is_message_reason("the message promises 2 fortnights; no cited rule states it; held for a "
                                             "person")
    assert not coordinator.is_message_reason("the message states 2026-12-31; the service and further charges stop "
                                             "with immediate effect (13.6)")
    assert not coordinator.is_message_reason("the message states AED 80; the catalogue price is AED 95 (CPR 5.3)")


# --- test 10 ------------------------------------------------------------------------------------------------------

def test_10_a_run_log_made_with_the_flag_replays_equal(tmp_path):
    replies = {**U5R, "U5-1-care": U5_PRICED, "U5-1-care-reask": U5R["U5-1-care"]}
    run, model, results, events = _run(tmp_path, replies, until=None)
    path = tmp_path / "run.jsonl"
    assert {"U5-1-care", "U5-1-care-reask"} <= set(RecordedModel(path).responses)
    recorded, replayed = runs.replay(path)
    assert recorded and replayed == recorded
    assert [(e["entity_id"], e["verdict"]) for e in runs.replayed_events(path)
            if e["action"] == "gate"] == _gates(events, "U5-")
    assert _gates(events, "U5-1") == [("U5-1-care", gate.BLOCK), ("U5-1-care-reask", gate.ALLOW)]
    assert onyx_eval.message_reask_counts(events) == (1, 1) and onyx_eval.reask_counts(events) == (0, 0)  # apart


def test_10_a_live_log_made_with_the_flag_replays_equal(tmp_path):
    session, model = _session(tmp_path, "S1", J11, {"chat-S1-1-care": SOON, "chat-S1-1-care-reask": SOON_CLEAN})
    session.say("If I buy the UK roaming bundle now, how fast is it activated? I fly in 2 hours.")
    path = tmp_path / "chat.jsonl"
    assert {"chat-S1-1-care", "chat-S1-1-care-reask"} <= set(RecordedModel(path).responses)
    recorded, replayed = live.replay(path)
    assert recorded and replayed == recorded
