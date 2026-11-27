"""Final order 17e, part B: care prompt v6.5 is v6.4 plus one sentence, so care does not repeat the customer's number of
hours or days. Mock model only, no spend. Operator, subscribers and numbers are synthetic. No Arabic written by the
builder."""

from __future__ import annotations

import json
from pathlib import Path

from onyx import cost, live, runs, tools
from onyx.agents import Care
from onyx.agents.base import PROMPT_V6_4, PROMPT_V6_5
from onyx.model import MockModel
import test_final_order_11 as o11
import test_prompt_v6_3 as v63
import test_prompt_v6_4 as v64

SENTENCE = ("When the customer's message states a number of hours or days, do not repeat that number in your message: "
            "write 'by then' or 'in that time' instead. A number of hours or days may appear in your message only when "
            "the catalogue or a rule you cite states it.")


def _care(prompt):
    return Care(MockModel({}), lambda q, d, k: [], tool_calls=True, prompt=prompt)


def _read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


# --- test 6 -----------------------------------------------------------------------------------------------------------

def test_6_v6_5_is_v6_4_plus_one_sentence_byte_for_byte():
    assert PROMPT_V6_5 == "v6.5"
    for lang in ("en", "ar"):
        v64p, v65p = _care(PROMPT_V6_4).system_v6(lang), _care(PROMPT_V6_5).system_v6(lang)
        assert v65p.encode("utf-8") == (v64p + "\n" + SENTENCE).encode("utf-8")
        assert SENTENCE not in v64p and v64p.endswith(v64.SENTENCE)  # v6.4's own prompt is unchanged


# --- test 7 -----------------------------------------------------------------------------------------------------------

def test_7_asks_for_person_tools_and_notice_language_on_v6_5_as_on_v6_4(tmp_path):
    assert o11._defs(PROMPT_V6_5) == o11._defs(PROMPT_V6_4)  # the same tools, asks_for_person included
    assert PROMPT_V6_5 in tools.PERSON_PROMPTS
    no_act = {"kind": "greeting", "consumer_complaint": False, "rationale": "hi"}
    for bad in (no_act, {**no_act, "asks_for_person": "yes"}):
        assert tools.check_no_act(bad, PROMPT_V6_5) == tools.check_no_act(bad, PROMPT_V6_4) != []
    session = live.LiveSession("D1", "en", MockModel({"chat-D1-1-care": o11._calls(
        ("draft_reply", o11._reply(message="Hello.")))}), o11._retriever("4.3", "4.4", "26.7.2"),
        tmp_path / "chat.jsonl", price_as=o11.PRICE_AS, otp=lambda: "123456", prompt=PROMPT_V6_5,
        agreed_sentences=False)  # 25b-1, fit check 6
    assert session.say("let me talk to a person") == [o11.WITH_STAFF]
    assert [c["kind"] for c in session.open_cases()] == ["handover"] and session.with_staff
    assert v63.SENTENCE in _care(PROMPT_V6_5).system_v6("en")  # the notice-language sentence is kept


# --- test 8 -----------------------------------------------------------------------------------------------------------

def test_8_a_new_live_session_writes_v6_5(tmp_path):
    session = live.LiveSession("S1", "en", MockModel({}), lambda q, d, k: [], tmp_path / "chat.jsonl",
                               price_as=o11.PRICE_AS, prompt=PROMPT_V6_5)  # final order 21: the default moved to v6.6; this test pins v6.5
    start = _read(tmp_path / "chat.jsonl")[0]
    assert start["action"] == "run_start" and start["new_value"]["prompt_version"] == "v6.5"
    assert session.coordinator.agents["care"].prompt == PROMPT_V6_5


def test_8_a_new_scenario_run_writes_v6_5(tmp_path, monkeypatch):
    class _Spent:
        spent_usd = 0.0
    monkeypatch.setattr(runs.model_mod, "from_env", lambda env=".env": MockModel({}, model="claude-sonnet-5-5"))
    monkeypatch.setattr(cost, "plan", lambda *a, **k: None)
    monkeypatch.setattr(cost, "guard", lambda *a, **k: _Spent())
    monkeypatch.setattr(cost, "spent_usd", lambda root: 0.0)
    written = runs.record("live", tmp_path, scenarios=("S4",), runs=1, langs=("en",), modes=("governed",),
                          retriever=lambda q, d, k: [], spend_root=tmp_path, out=lambda s: None, tool_fields=True,
                          adviser_reads_all=True, prompt="v6.5")  # final order 21: the default moved to v6.6; this test pins v6.5
    assert _read(written[0])[0]["new_value"]["prompt"] == "v6.5"


def test_8_a_recorded_log_replays_on_its_own_version():
    assert PROMPT_V6_5 in runs.CARE_PROMPTS
    for v in ("v6.2", "v6.3", "v6.4", "v6.5"):
        assert runs.recorded_care_prompt({"tool_fields": True, "prompt": v}, "prompt") == {"prompt": v}
    path = Path(__file__).resolve().parents[1] / "runs" / "check-order17d" / "K10-S1-en.jsonl"
    assert _read(path)[0]["new_value"]["prompt_version"] == "v6.4"
    recorded, replayed = live.replay(path)
    assert recorded and replayed == recorded
