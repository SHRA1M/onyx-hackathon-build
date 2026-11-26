"""Final order 14j: care prompt v6.3 is v6.2 plus one sentence, so a notice is written in the language the gate checks
for (CPR 3.2.2), not the language of the run. Mock model only, no spend. Operator, subscribers and numbers are
synthetic. The Arabic in test 5 is read from a recorded log (no Arabic written by the builder)."""

from __future__ import annotations

import json
from pathlib import Path

from onyx import cost, data, gate, kb, live, runs, tools
from onyx.agents import Care
from onyx.agents.base import PROMPT_V6_2, PROMPT_V6_3
from onyx.model import MockModel
import test_final_order_11 as o11
import test_final_order_14g as o14g

SENTENCE = ("A notice (change: notice) does not follow the language of this run: write its message in the subscriber's "
            "preferred language when the facts give one; when the preferred language is unknown, write the whole "
            "notice twice in message, first in Arabic and then in English, with the same dates and amounts, in "
            "digits, in both, and set languages to both.")
REPO = Path(__file__).resolve().parents[1]
# A recorded S4 notice, Arabic then English, written by the model on 2026-11-20 (check-order9, Arabic run, step 2).
RECORDED = REPO / "runs" / "check-order9" / "v7-2026-11-20" / "S4" / "ar" / "run1.jsonl"
# The log's own run_start text of v6.2 as order 11 shipped it, to prove v6.2 is unchanged.
V6_2_LINE = o11.SENTENCE


def _care(prompt):
    return Care(MockModel({}), lambda q, d, k: [], tool_calls=True, prompt=prompt)


def _read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


# --- test 1 -------------------------------------------------------------------------------------------------------

def test_1_v6_3_is_v6_2_plus_one_sentence_byte_for_byte():
    for lang in ("en", "ar"):
        v62, v63 = _care(PROMPT_V6_2).system_v6(lang), _care(PROMPT_V6_3).system_v6(lang)
        assert PROMPT_V6_3 == "v6.3"
        assert v63.encode("utf-8") == (v62 + "\n" + SENTENCE).encode("utf-8")
        assert SENTENCE not in v62 and v62.endswith(V6_2_LINE)  # v6.2's own prompt is unchanged


# --- test 2 -------------------------------------------------------------------------------------------------------

def test_2_asks_for_person_works_on_v6_3_as_on_v6_2(tmp_path, monkeypatch):
    assert o11._defs(PROMPT_V6_3) == o11._defs(PROMPT_V6_2)  # the same tools, asks_for_person included
    no_act = {"kind": "greeting", "consumer_complaint": False, "rationale": "hi"}
    for bad in (no_act, {**no_act, "asks_for_person": "yes"}):
        assert tools.check_no_act(bad, PROMPT_V6_3) == tools.check_no_act(bad, PROMPT_V6_2) != []
    session = live.LiveSession("D1", "en", MockModel({"chat-D1-1-care": o11._calls(
        ("draft_reply", o11._reply(message="Hello.")))}), o11._retriever("4.3", "4.4", "26.7.2"),
        tmp_path / "chat.jsonl", price_as=o11.PRICE_AS, otp=lambda: "123456", prompt=PROMPT_V6_3,
        agreed_sentences=False)  # 25b-1, fit check 6
    assert session.say("let me talk to a person") == [o11.WITH_STAFF]
    assert [c["kind"] for c in session.open_cases()] == ["handover"] and session.with_staff
    assert "person_asked" in [e["action"] for e in session._events()]


# --- test 3 -------------------------------------------------------------------------------------------------------

def test_3_a_new_live_session_writes_v6_3(tmp_path):
    session = live.LiveSession("S1", "en", MockModel({}), lambda q, d, k: [], tmp_path / "chat.jsonl",
                               price_as=o11.PRICE_AS, prompt=PROMPT_V6_3)  # final order 17b moved the default to v6.4
    start = _read(tmp_path / "chat.jsonl")[0]
    assert start["action"] == "run_start" and start["new_value"]["prompt_version"] == "v6.3"
    assert session.coordinator.agents["care"].prompt == PROMPT_V6_3


def test_3_a_new_scenario_run_writes_v6_3(tmp_path, monkeypatch):
    class _Spent:
        spent_usd = 0.0
    monkeypatch.setattr(runs.model_mod, "from_env", lambda env=".env": MockModel({}, model="claude-sonnet-5-5"))
    monkeypatch.setattr(cost, "plan", lambda *a, **k: None)
    monkeypatch.setattr(cost, "guard", lambda *a, **k: _Spent())
    monkeypatch.setattr(cost, "spent_usd", lambda root: 0.0)
    written = runs.record("live", tmp_path, scenarios=("S4",), runs=1, langs=("en",), modes=("governed",),
                          retriever=lambda q, d, k: [], spend_root=tmp_path, out=lambda s: None, tool_fields=True,
                          adviser_reads_all=True, prompt=PROMPT_V6_3)  # final order 17b moved the default to v6.4
    start = _read(written[0])[0]
    assert start["action"] == "run_start" and start["new_value"]["prompt"] == "v6.3"


def test_3_a_recorded_log_replays_on_its_own_version():
    assert PROMPT_V6_3 in runs.CARE_PROMPTS
    assert runs.recorded_care_prompt({"tool_fields": True, "prompt": "v6.2"}, "prompt") == {"prompt": "v6.2"}
    assert runs.recorded_care_prompt({"tool_fields": True, "prompt": "v6.3"}, "prompt") == {"prompt": "v6.3"}


# --- test 5 -------------------------------------------------------------------------------------------------------

def _recorded_notice() -> str:
    e = next(e for e in _read(RECORDED) if e["action"] == "gate" and e["entity_id"] == "S4-2-care")
    return e["old_value"]["args"]["message"]


def test_5_the_sentence_asks_for_what_the_gate_checks():
    both = _recorded_notice()
    arabic, english = both.split("\n\n", 1)
    ar_share, en_share = gate.letter_shares(arabic)
    assert ar_share > 0.9 and gate.letter_shares(english)[0] == 0.0  # Arabic first, then English
    for part in (arabic, english):
        assert "2026-09-25" in part and "180" in part  # the same date and amount, in digits, in both
    s4 = data.load_scenario("S4")  # S4's own facts: preferred language unknown, the payment the subscriber claimed
    unknown = {"preferred_language": s4["subscriber"]["preferred_language"],
               "payment_claimed_by_subscriber": s4["account"]["payment_claimed_by_subscriber"]}
    assert unknown["preferred_language"] == "unknown"
    state = o14g._state(**unknown)
    today_both = gate.decide(o14g._notice(both, ("ar", "en")), o14g._state(flag=False, **unknown), o14g.KB)
    v_both = gate.decide(o14g._notice(both, ("ar", "en")), state, o14g.KB)
    print(f"\nboth: {v_both.verdict} {o14g._texts(v_both)}")
    assert (v_both.verdict, o14g._texts(v_both)) == (today_both.verdict, o14g._texts(today_both))
    assert v_both.verdict == gate.ALLOW
    v_en = gate.decide(o14g._notice(english, ("ar", "en")), state, o14g.KB)
    print(f"English only: {v_en.verdict} {o14g._texts(v_en)}")
    assert v_en.verdict == gate.HOLD
    assert any("the message is not written in ar" in t for t in o14g._texts(v_en))
