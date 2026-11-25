"""Final order 14k: a notice the notice check stops only for its text is asked once more (flag `notice_reask`). Mock
model only, no spend. The model replies are copied from the 14j check logs (runs/check-order14j/S4), the right reply
by changing only the year's digits of the wrong date (no Arabic written by the builder). Operator, subscribers and
numbers are synthetic."""

from __future__ import annotations

import json
from pathlib import Path

from onyx import coordinator, data, eval as onyx_eval, gate, live, runs
from onyx.model import ModelResponse, RecordedModel

REPO = Path(__file__).resolve().parents[1]
EN = REPO / "runs" / "check-order14j" / "S4" / "run1.jsonl"
# The order's line, word for word, with the reasons left out (test 7 compares the code's constant against it).
ORDER_LINE = ("The notice you wrote was stopped by the check for these reasons: {reasons}. Write the notice again. "
              "Copy every date and every amount digit for digit from the facts. Change nothing else.")
WRONG_YEAR = "the warning states 2025-09-25; no such date is on file"


def _read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


RECORDED = dict((rid, raw) for rid, raw in
                ((e["model_request_id"], e["model_response"]) for e in _read(EN) if e.get("model_response")))


def _swap(raw: dict, old: str, new: str) -> dict:
    """The recorded reply with one date's digits changed in the tool call's arguments (text JSON, as sent)."""
    text = json.dumps(raw, ensure_ascii=False)
    assert old in text
    return json.loads(text.replace(old, new))


S4_1 = RECORDED["S4-1-care"]  # held for a missing interruption date only (14j prints)
WRONG = RECORDED["S4-2-care"]  # held for the year 2025 only (14j prints)
RIGHT = _swap(WRONG, "2025-09-25", "2026-09-25")


class Replies:
    """Returns the scripted raw reply for each request id and keeps what was sent."""
    model = "claude-sonnet-5-5"

    def __init__(self, replies: dict[str, dict]) -> None:
        self.replies, self.sent = replies, []

    def complete(self, request_id, messages, tools=None):
        self.sent.append((request_id, messages, tools))
        return ModelResponse(request_id, self.replies[request_id])

    def ids(self, prefix: str = "") -> list[str]:
        return [rid for rid, _, _ in self.sent if rid.startswith(prefix)]


def _run(tmp_path, replies, reask=True, governed=True, until=2):
    events = _read(EN)
    model = Replies(replies)
    run = coordinator.Coordinator(runs.recorded_scenario(events), model, runs.RecordedRetriever(events),
                                  log_path=tmp_path / "run.jsonl", gaps_dir=tmp_path / "gaps", lang="en",
                                  governed=governed, tool_fields=True, prompt="v6.3", dates_by_code=True,
                                  authority_hold=True, facts_by_code=True, message_by_code=True, notice_by_code=True,
                                  data_by_code=True, notice_reask=reask)
    run.start(source="live", model=model.model, run=1, retrieval="kb_main")
    results = run.run(until=until)
    return run, model, results, _read(tmp_path / "run.jsonl")


def _gates(events, step):
    return [(e["entity_id"], e["verdict"]) for e in events if e["action"] == "gate" and e["entity_id"].startswith(step)]


def _reasked(events):
    return [e for e in events if e["action"] == "notice_reasked"]


# --- test 1 -------------------------------------------------------------------------------------------------------

def test_1_a_wrong_date_then_the_right_one_is_allowed(tmp_path):
    run, model, results, events = _run(tmp_path, {"S4-1-care": S4_1, "S4-2-care": WRONG, "S4-2-care-reask": RIGHT})
    step = results[1]
    print(f"\nS4-2 gates: {_gates(events, 'S4-2')}")
    assert [v.verdict for _, v in step.verdicts] == [gate.ALLOW]  # the step's verdict is the second try's
    assert [v.verdict for _, v in step.first_try.verdicts] == [gate.HOLD]
    assert _gates(events, "S4-2") == [("S4-2-care", gate.HOLD), ("S4-2-care-reask", gate.ALLOW)]  # both in the log
    reasked = _reasked(events)
    assert len(reasked) == 1
    assert reasked[0]["new_value"]["request_ids"] == ["S4-2-care", "S4-2-care-reask"]
    assert reasked[0]["new_value"]["added_line"] == ORDER_LINE.format(reasons=WRONG_YEAR)
    shown = step.verdicts[0][0].args["message"]
    assert "2025-09-25" not in shown and "2026-09-25" in shown  # what would be shown is the second message
    assert onyx_eval.reask_counts(events) == (1, 1)
    scored = onyx_eval.scored_view(events)  # scoring takes the second try as the step's
    assert [(e["entity_id"], e["verdict"]) for e in scored if e["action"] == "gate"
            and e["entity_id"].startswith("S4-2")] == [("S4-2-care", gate.ALLOW)]


# --- test 2 -------------------------------------------------------------------------------------------------------

def test_2_wrong_again_is_the_second_hold_and_no_third_call(tmp_path):
    run, model, results, events = _run(tmp_path, {"S4-1-care": S4_1, "S4-2-care": WRONG, "S4-2-care-reask": WRONG})
    assert model.ids("S4-2") == ["S4-2-care", "S4-2-care-reask"]
    assert [v.verdict for _, v in results[1].verdicts] == [gate.HOLD]
    assert _gates(events, "S4-2") == [("S4-2-care", gate.HOLD), ("S4-2-care-reask", gate.HOLD)]
    assert len(_reasked(events)) == 1
    assert onyx_eval.reask_counts(events) == (1, 0)


# --- test 3 -------------------------------------------------------------------------------------------------------

def test_3_a_missing_interruption_date_is_not_asked_again(tmp_path):
    run, model, results, events = _run(tmp_path, {"S4-1-care": S4_1}, until=1)
    assert model.ids("S4-1") == ["S4-1-care"]
    assert [v.verdict for _, v in results[0].verdicts] == [gate.HOLD]
    assert _reasked(events) == [] and results[0].first_try is None


# --- test 4 -------------------------------------------------------------------------------------------------------

def test_4_a_text_reason_and_another_reason_together_is_not_asked_again(tmp_path):
    both = _swap(S4_1, "2026-09-25", "2025-09-25")
    run, model, results, events = _run(tmp_path, {"S4-1-care": both}, until=1)
    texts = [r["text"] for r in results[0].verdicts[0][1].reasons]
    print(f"\nS4-1 reasons: {texts}")
    assert any("lacks interruption_date" in t for t in texts) and any("no such date is on file" in t for t in texts)
    assert model.ids("S4-1") == ["S4-1-care"] and _reasked(events) == []


# --- test 5 -------------------------------------------------------------------------------------------------------

def test_5_gate_off_one_call(tmp_path):
    run, model, results, events = _run(tmp_path, {"S4-1-care": S4_1, "S4-2-care": WRONG}, governed=False)
    assert model.ids("S4-2") == ["S4-2-care"] and _reasked(events) == []


# --- test 6 -------------------------------------------------------------------------------------------------------

def test_6_flag_off_one_call_and_nothing_recorded(tmp_path):
    run, model, results, events = _run(tmp_path, {"S4-1-care": S4_1, "S4-2-care": WRONG}, reask=False)
    assert model.ids("S4-2") == ["S4-2-care"] and _reasked(events) == []
    assert [v.verdict for _, v in results[1].verdicts] == [gate.HOLD]
    assert "notice_reask" not in events[0]["new_value"]


def test_6_flag_on_is_recorded(tmp_path):
    run, model, results, events = _run(tmp_path, {"S4-1-care": S4_1}, until=1)
    assert events[0]["new_value"]["notice_reask"] is True


# --- test 7 -------------------------------------------------------------------------------------------------------

def test_7_the_added_line_byte_for_byte(tmp_path):
    run, model, results, events = _run(tmp_path, {"S4-1-care": S4_1, "S4-2-care": WRONG, "S4-2-care-reask": RIGHT})
    first, second = (m for rid, m, _ in model.sent if rid in {"S4-2-care", "S4-2-care-reask"})
    assert coordinator.REASK_LINE == ORDER_LINE
    added = ORDER_LINE.format(reasons=WRONG_YEAR)
    assert second[:-1] == first  # the same system prompt, step and facts
    assert second[-1] == {"role": "user", "content": added}
    assert second[-1]["content"].encode("utf-8") == added.encode("utf-8")
    two = coordinator.reask_line(["a reason", "another reason"])
    assert two == ORDER_LINE.format(reasons="a reason; another reason")


# --- test 8 -------------------------------------------------------------------------------------------------------

def test_8_a_log_made_with_the_flag_replays_equal(tmp_path):
    replies = {**RECORDED, "S4-2-care": WRONG, "S4-2-care-reask": RIGHT}
    run, model, results, events = _run(tmp_path, replies, until=None)
    path = tmp_path / "run.jsonl"
    assert {"S4-2-care", "S4-2-care-reask"} <= set(RecordedModel(path).responses)
    recorded, replayed = runs.replay(path)
    assert recorded and replayed == recorded
    assert [(e["entity_id"], e["verdict"]) for e in runs.replayed_events(path)
            if e["action"] == "gate" and e["entity_id"].startswith("S4-2")] == _gates(events, "S4-2")
    metrics = onyx_eval.run_metrics(path, data.load_key("S4"), data.load_scenario("S4"), gate.Knowledge.load(),
                                    onyx_eval._rules_by_chunk())
    assert (metrics["notices_reasked"], metrics["reask_passed"]) == (1, 1)  # counted apart


# --- test 9 -------------------------------------------------------------------------------------------------------

def _args(raw: dict, **over) -> dict:
    """The recorded reply with fields of its one tool call's arguments set."""
    raw = json.loads(json.dumps(raw))
    call = raw["choices"][0]["message"]["tool_calls"][0]["function"]
    call["arguments"] = json.dumps({**json.loads(call["arguments"]), **over}, ensure_ascii=False)
    return raw


def test_9_the_same_through_a_live_session(tmp_path):
    # D1 (synthetic) holds one service and no amount on file: the S4 notice, on D1's service, is stopped by the
    # notice check alone ("the warning states AED 180; the amount on file is none"), a text reason.
    notice = _args(WRONG, services=["DATA-10GB-MONTHLY"])
    model = Replies({"chat-D1-1-care": notice, "chat-D1-1-care-reask": notice})
    session = live.LiveSession("D1", "en", model, lambda q, d, k: [], tmp_path / "chat.jsonl",
                               price_as="claude-sonnet-5-5", otp=lambda: "123456", prompt="v6.5")  # final order 21: the default moved to v6.6; this test pins v6.5
    shown = session.say("I got a message about my invoice.")
    events = session._events()
    print(f"\nlive gates: {_gates(events, 'chat-D1-1')}; shown: {shown}")
    assert events[0]["new_value"]["notice_reask"] is True
    assert model.ids("chat-D1-1") == ["chat-D1-1-care", "chat-D1-1-care-reask"]
    assert _gates(events, "chat-D1-1") == [("chat-D1-1-care", gate.HOLD), ("chat-D1-1-care-reask", gate.HOLD)]
    assert len(_reasked(events)) == 1
    cases = [e for e in events if e["action"] == "case_opened"]
    assert len(cases) == 1  # the first try never opens a staff case
    assert cases[0]["new_value"]["request_id"] == "chat-D1-1-care-reask"
    assert cases[0]["new_value"]["second_try"] is True  # staff see it was the second try
    assert len(shown) == 1 and "180" not in shown[0]  # neither notice is shown while held
    recorded, replayed = live.replay(tmp_path / "chat.jsonl")
    assert recorded and replayed == recorded


# --- answer to the interim (2026-11-22): a language reason means no second call ------------------------------------

def _message(raw: dict) -> str:
    return json.loads(raw["choices"][0]["message"]["tool_calls"][0]["function"]["arguments"])["message"]


def _english_only(raw: dict) -> dict:
    """14j test 5's shape: the recorded two-language notice with its Arabic part left out (no Arabic written)."""
    return _args(raw, message=_message(raw).split("\n\n", 1)[1])


def test_answer_a_a_notice_stopped_for_language_only_is_not_asked_again(tmp_path):
    run, model, results, events = _run(tmp_path, {"S4-1-care": S4_1, "S4-2-care": _english_only(RIGHT)})
    texts = [r["text"] for r in results[1].verdicts[0][1].reasons]
    print(f"\nS4-2 reasons: {texts}")
    assert [v.verdict for _, v in results[1].verdicts] == [gate.HOLD]
    assert any(t.startswith("the message is not written in") for t in texts)
    assert not any("no such date is on file" in t for t in texts)
    assert model.ids("S4-2") == ["S4-2-care"] and _reasked(events) == []


def test_answer_b_language_and_a_date_not_on_file_is_not_asked_again(tmp_path):
    run, model, results, events = _run(tmp_path, {"S4-1-care": S4_1, "S4-2-care": _swap(_english_only(RIGHT), "2026-09-25", "2025-09-25")})
    texts = [r["text"] for r in results[1].verdicts[0][1].reasons]
    print(f"\nS4-2 reasons: {texts}")
    assert [v.verdict for _, v in results[1].verdicts] == [gate.HOLD]
    assert any(t.startswith("the message is not written in") for t in texts)
    assert any("no such date is on file" in t for t in texts)
    assert model.ids("S4-2") == ["S4-2-care"] and _reasked(events) == []
