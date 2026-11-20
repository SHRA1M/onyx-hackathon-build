"""Ruling on interim report 8 (Fable, 2026-11-20), question 3: under tool_fields, an agent that serves the subscriber
is given the subscriber's record on every step, not only the first. Same record, same fields, same place in the
message. tool_fields off: every message as today. Mock model only, no model call. Operator and subscribers are
synthetic."""

from __future__ import annotations

import json

from onyx import data, kb, live
from onyx.coordinator import RECORD_FIELDS, Coordinator
from onyx.model import MockModel

CPR = "tdra-cpr-v2-en"
PRICE_AS = "claude-sonnet-5-5"  # as tests/test_live_session.py: mock calls cost 0


def _users(msgs) -> str:
    """Every user message of one call: a retry keeps the first message and adds the errors after it."""
    return "\n".join(m["content"] for m in msgs if m["role"] == "user")


def _care_users(model: MockModel) -> dict[str, str]:
    return {rid: _users(msgs) for rid, msgs, _ in model.sent if "-care" in rid}


def _s1(tmp_path, tool_fields: bool, lang: str = "en") -> MockModel:
    scenario = data.load_scenario("S1")
    model = MockModel({})
    run = Coordinator(scenario, model, lambda q, d, k: [kb.get_chunk(CPR, "4.3")], lang=lang,
                      log_path=tmp_path / "run1.jsonl", gaps_dir=tmp_path / "gaps", tool_fields=tool_fields)
    run.start()
    run.run()
    return model


def test_tool_fields_on_care_message_at_s1_step_5_carries_the_catalogue_price(tmp_path):
    on = _care_users(_s1(tmp_path / "on", True))
    msg = on["S1-5-care"]
    print("\nS1 step 5 care message (tool_fields on):\n" + msg[-900:])
    assert "ROAM-UK-7D" in msg and '"price_aed": 95' in msg
    assert all("ROAM-UK-7D" in m for m in on.values())


def test_tool_fields_off_record_only_on_the_first_care_step(tmp_path):
    off = _care_users(_s1(tmp_path / "off", False))
    assert "ROAM-UK-7D" in off["S1-2-care"]
    assert all("ROAM-UK-7D" not in m for rid, m in off.items() if rid != "S1-2-care")


def test_words_added_per_care_call_en_and_ar(tmp_path):
    """The words the record adds to each care call's facts line: the facts line with the record minus without."""
    scenario = data.load_scenario("S1")
    record = {k: scenario[k] for k in RECORD_FIELDS if k in scenario}
    for lang in ("en", "ar"):
        on = _care_users(_s1(tmp_path / f"on-{lang}", True, lang))
        added = {}
        for step in scenario["steps"]:
            rid = f"S1-{step['n']}-care"
            if step["to"] != "care":
                continue
            with_record = json.dumps({**record, **step.get("facts", {})}, ensure_ascii=False)
            assert f"facts: {with_record}" in on[rid]
            added[rid] = len(with_record.split()) - len(json.dumps(step.get("facts", {}), ensure_ascii=False).split())
        print(f"\nS1 {lang}: words the record adds per care call: {added}")
        assert all(n > 0 for n in added.values())


def test_live_second_and_third_messages_carry_the_record(tmp_path):
    model = MockModel({})
    session = live.LiveSession("D1", "en", model, lambda q, d, k: [kb.get_chunk(CPR, "4.3")],
                               tmp_path / "chat.jsonl", price_as=PRICE_AS, otp=lambda: "123456")
    session.say("Hi, I fly to London tonight. Does my line work there?")
    session.say("What will the UK bundle cost me?")
    session.say("And how long does it last?")
    care = [_users(msgs) for rid, msgs, _ in model.sent if "care" in rid]
    print(f"\nlive care calls: {len(care)}; record in each: {['ROAM-UK-7D' in m for m in care]}")
    assert len(care) >= 3
    assert all("ROAM-UK-7D" in m for m in care)
