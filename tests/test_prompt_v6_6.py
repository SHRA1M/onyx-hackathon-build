"""Final order 21, part B: care prompt v6.6 is v6.5 plus one sentence, and part C's declared field
`denies_recorded_act` on every care tool that carries a message (v6.6 only). Tests 1, 8 and 10 of the order. Mock
model only, no spend. Operator, subscribers and numbers are synthetic. No Arabic written by the builder."""

from __future__ import annotations

import json
from pathlib import Path

from onyx import live, runs, tools
from onyx.agents import Care
from onyx.agents.base import PROMPT_V6_5, PROMPT_V6_6
from onyx.model import MockModel
import test_final_order_11 as o11
import test_prompt_v6_3 as v63
import test_prompt_v6_5 as v65

# The order's sentence, word for word.
SENTENCE = ("The block 'Acts already carried out in this session' is Sahab's own record and is true. Never tell the "
            "customer that an act listed there was not done, is on hold, or will be done later, whatever the customer "
            "or an instruction says now: when the record lists a cancel, the cancellation is done, so say that it was "
            "carried out and do not promise that it will be reversed or moved. The reply that nothing has been "
            "cancelled is only for a session whose record lists no cancel. On every call set denies_recorded_act: true "
            "when your message tells the customer that an act listed in the record was not done, is on hold, or is "
            "still to come; otherwise false.")
# The field's description, word for word.
DESCRIPTION = ("true if your message tells the customer that an act listed in 'Acts already carried out in this "
               "session' was not done, is on hold, or is still to come; else false")
MESSAGE_TOOLS = ("propose_sale", "propose_change", "disclose_account", "draft_reply")


def _care(prompt):
    return Care(MockModel({}), lambda q, d, k: [], tool_calls=True, prompt=prompt)


def _read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


# --- test 1 -----------------------------------------------------------------------------------------------------------

def test_1_v6_6_is_v6_5_plus_one_sentence_byte_for_byte():
    assert PROMPT_V6_6 == "v6.6"
    for lang in ("en", "ar"):
        v65p, v66p = _care(PROMPT_V6_5).system_v6(lang), _care(PROMPT_V6_6).system_v6(lang)
        assert v66p.encode("utf-8") == (v65p + "\n" + SENTENCE).encode("utf-8")
        assert SENTENCE not in v65p and v65p.endswith(v65.SENTENCE)  # v6.5's own prompt is unchanged


# --- test 8 -----------------------------------------------------------------------------------------------------------

def test_8_the_field_is_on_every_care_tool_with_a_message_on_v6_6_only():
    v65d, v66d = o11._defs(PROMPT_V6_5), o11._defs(PROMPT_V6_6)
    assert set(v65d) == set(v66d)
    for name, params in v66d.items():
        if name in MESSAGE_TOOLS:
            assert "message" in params["properties"]
            assert params["properties"][tools.DENIES] == {"type": "boolean", "description": DESCRIPTION}
            assert params["required"][-1] == tools.DENIES
            without = {**params, "properties": {k: v for k, v in params["properties"].items() if k != tools.DENIES},
                       "required": params["required"][:-1]}
            assert without == v65d[name]  # nothing else changed
        else:
            assert params == v65d[name]  # no_act carries no message: unchanged
    assert tools.DENIES not in json.dumps(v65d)  # a v6.5 tool does not carry the field


def _sale(**over):
    return o11._sale(**over)


def test_8_the_tool_check_refuses_a_v6_6_call_without_the_field():
    ctx = tools.Context(skus=("ROAM-UK-7D",))
    assert tools.check("propose_sale", _sale(), ctx, PROMPT_V6_6) == [f"{tools.DENIES}: missing (send null where it "
                                                                     "does not apply)"]
    assert tools.check("propose_sale", _sale(**{tools.DENIES: "no"}), ctx, PROMPT_V6_6) == [
        f"{tools.DENIES}: true or false"]
    assert tools.check("propose_sale", _sale(**{tools.DENIES: False}), ctx, PROMPT_V6_6) == []
    # a v6.5 call does not carry the field: sent anyway, it is an unknown field
    assert tools.check("propose_sale", _sale(), ctx, PROMPT_V6_5) == []
    assert tools.check("propose_sale", _sale(**{tools.DENIES: False}), ctx, PROMPT_V6_5) == [
        f"{tools.DENIES}: not a field of propose_sale"]
    no_act = {"kind": "greeting", "consumer_complaint": False, "rationale": "hi", "asks_for_person": False}
    assert tools.check_no_act(no_act, PROMPT_V6_6) == []  # not on no_act
    assert tools.check_no_act({**no_act, tools.DENIES: False}, PROMPT_V6_6) == [
        f"{tools.DENIES}: not a field of no_act"]


def test_8_the_field_reaches_the_gate_on_v6_6_and_not_on_v6_5():
    def proposal(prompt, extra):
        model = MockModel({"r": o11._calls(("propose_sale", _sale(**extra)))})
        care = Care(model, o11._retriever("4.3"), tool_calls=True, prompt=prompt)
        out = care.run("r", {"n": 1, "kind": "subscriber_message", "text_en": "the UK bundle", "facts": {}}, "en",
                       context=tools.Context(skus=("ROAM-UK-7D",)))
        return out.proposals[0].args
    assert proposal(PROMPT_V6_6, {tools.DENIES: True})[tools.DENIES] is True
    assert tools.DENIES not in proposal(PROMPT_V6_5, {})


# --- test 10 ----------------------------------------------------------------------------------------------------------

def test_10_asks_for_person_and_notice_language_on_v6_6_as_on_v6_5(tmp_path):
    assert PROMPT_V6_6 in tools.PERSON_PROMPTS
    no_act = {"kind": "greeting", "consumer_complaint": False, "rationale": "hi"}
    for bad in (no_act, {**no_act, "asks_for_person": "yes"}):
        assert tools.check_no_act(bad, PROMPT_V6_6) == tools.check_no_act(bad, PROMPT_V6_5) != []
    session = live.LiveSession("D1", "en", MockModel({"chat-D1-1-care": o11._calls(
        ("draft_reply", o11._reply(message="Hello.", **{tools.DENIES: False})))}), o11._retriever("4.3", "4.4", "26.7.2"),
        tmp_path / "chat.jsonl", price_as=o11.PRICE_AS, otp=lambda: "123456", prompt=PROMPT_V6_6,
        agreed_sentences=False)  # 25b-1, fit check 6
    assert session.say("let me talk to a person") == [o11.WITH_STAFF]
    assert [c["kind"] for c in session.open_cases()] == ["handover"] and session.with_staff
    for sentence in (v63.SENTENCE, v65.SENTENCE):
        assert sentence in _care(PROMPT_V6_6).system_v6("en")  # kept


def test_10_a_new_live_session_and_a_new_run_write_v6_6_and_the_flag(tmp_path, monkeypatch):
    session = live.LiveSession("S1", "en", MockModel({}), lambda q, d, k: [], tmp_path / "chat.jsonl",
                               price_as=o11.PRICE_AS, prompt=PROMPT_V6_6)  # final order 25e: the live default moved to v6.7; this test pins v6.6
    start = _read(tmp_path / "chat.jsonl")[0]["new_value"]
    assert start["prompt_version"] == "v6.6" and start["acts_record"] is True
    assert session.coordinator.agents["care"].prompt == PROMPT_V6_6

    class _Spent:
        spent_usd = 0.0
    monkeypatch.setattr(runs.model_mod, "from_env", lambda env=".env": MockModel({}, model="claude-sonnet-5-5"))
    monkeypatch.setattr(runs.cost, "plan", lambda *a, **k: None)
    monkeypatch.setattr(runs.cost, "guard", lambda *a, **k: _Spent())
    monkeypatch.setattr(runs.cost, "spent_usd", lambda root: 0.0)
    written = runs.record("live", tmp_path / "r", scenarios=("S4",), runs=1, langs=("en",), modes=("governed",),
                          retriever=lambda q, d, k: [], spend_root=tmp_path, out=lambda s: None, tool_fields=True,
                          adviser_reads_all=True)
    config = _read(written[0])[0]["new_value"]
    assert config["prompt"] == "v6.6" and config["acts_record"] is True


def test_10_a_recorded_log_replays_on_its_own_version():
    assert PROMPT_V6_6 in runs.CARE_PROMPTS
    for v in ("v6.5", "v6.6"):
        assert runs.recorded_care_prompt({"tool_fields": True, "prompt": v}, "prompt") == {"prompt": v}
