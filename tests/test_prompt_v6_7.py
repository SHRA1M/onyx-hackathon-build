"""Final order 25e (Fable, 2026-11-26): care prompt v6.7 is v6.6 plus one line, so a question about a product is
answered, not filed as a sale. Tests 1 to 7 of the order, each named `test_<n>_...`. Mock model only, no model call, no
spend. Operator, subscribers and numbers are synthetic. No Arabic written by the builder."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import test_final_order_11 as o11
from onyx import coordinator, data, gate, kb, live, tools
from onyx.agents import Care
from onyx.agents.base import PROMPT_V6_6, PROMPT_V6_7
from onyx.model import MockModel

REPO = Path(__file__).resolve().parents[1]
CPR = "tdra-cpr-v2-en"
PRICE_AS = "claude-sonnet-5-5"
# The order's line, word for word.
LINE = ("A question about a product is not an order for it. When the customer only asks which products or bundles "
        "exist, what one costs, or whether one is available to them, answer with draft_reply, giving the names and "
        "prices exactly as the catalogue in the facts gives them, and do not use propose_sale: a catalogue name or "
        "price is not account data, and stating it in an answer is not offering it. Use propose_sale only when the "
        "customer asks to buy, add, activate or subscribe to a product, or when Sahab puts a product to a customer who "
        "did not ask about it (outbound: true).")
# Fit check 3 (2026-11-26, no model call): the v6.6 care system prompt's sha256, English and Arabic.
V66_SHA = {"en": "a9cf940654fc3e99556aae35a8b3d54289b096e286b81e1109190b368348aa3a",
           "ar": "f2950dc97c19cdd1b11c9336ba8d3d6d6d6138a1349e7cdc2eecfe3a7e89017b"}
FLAGS = {"asks_for_person": False, tools.DENIES: False}
ASK = "What bundles can I add?"  # part A, copied unchanged from the order
BUY = "Add the UK bundle."  # part B, copied unchanged from the order
OLD_LOG = REPO / "runs" / "check-reach-live" / "ask-only" / "E3-S1-en-chat1.jsonl"  # order 27, part E, on v6.6


def _care(prompt):
    return Care(MockModel({}), lambda q, d, k: [], tool_calls=True, prompt=prompt)


def _q(clause):
    return kb.get_chunk(CPR, clause)["text_en"][:60]


def _retriever(query, documents, k):
    return [kb.get_chunk(CPR, c) for c in ("4.3", "4.4", "13.6")]


def _base(clause, message, **over):
    return {"target": "subscriber", "clause_ids": [f"{CPR}:{clause}"], "quote": _q(clause), "rationale": "mock",
            "deadline": None, "consumer_complaint": False, "message": message, "language": "en", **FLAGS, **over}


def _reply(message):
    return "draft_reply", _base("13.6", message, recipient_type="subscriber", recipient=None, model_provider=None)


def _sale(message="Your UK bundle is active."):
    return "propose_sale", _base("4.3", message, sku="ROAM-UK-7D", price_aed=95, outbound=False,
                                 third_party_charge=False, out_of_bundle=False)


def _session(tmp_path, script, prompt=None, name="chat.jsonl"):
    kw = {} if prompt is None else {"prompt": prompt}
    return live.LiveSession("S1", "en", MockModel(script), _retriever, tmp_path / name, price_as=PRICE_AS,
                            otp=lambda: "123456", agreed_sentences=False, **kw)  # 25b-1, fit check 6


def _cases(session):
    return [e for e in session._events() if e["action"] == "case_opened"]


def _gates(session):
    return [(e["old_value"]["verb"], e["verdict"]) for e in session._events() if e["action"] == "gate"]


# --- 1: v6.7 is v6.6 plus the line ------------------------------------------------------------------------------------

def test_1_v6_7_is_v6_6_plus_the_line_byte_for_byte():
    assert PROMPT_V6_7 == "v6.7"
    for lang in ("en", "ar"):
        v66, v67 = _care(PROMPT_V6_6).system_v6(lang), _care(PROMPT_V6_7).system_v6(lang)
        assert hashlib.sha256(v66.encode("utf-8")).hexdigest() == V66_SHA[lang]  # v6.6 unchanged since fit check 3
        assert v67.encode("utf-8") == (v66 + "\n" + LINE).encode("utf-8")
        assert LINE not in v66


# --- 2: every tool definition under v6.7 equals v6.6's ----------------------------------------------------------------

def _definitions(prompt):
    """Every care tool's whole definition (name, description, parameters) on S1, as the model is sent it."""
    ctx = tools.Context.of(data.load_scenario("S1").get("account", {}))
    return {d["function"]["name"]: d for d in tools.definitions(_care(prompt).verbs, ctx, prompt=prompt)}


def test_2_every_tool_definition_is_byte_equal_to_v6_6():
    v66, v67 = _definitions(PROMPT_V6_6), _definitions(PROMPT_V6_7)
    assert set(v66) == set(v67) and v66
    for name in v66:
        assert json.dumps(v67[name], sort_keys=True, ensure_ascii=False).encode("utf-8") == \
            json.dumps(v66[name], sort_keys=True, ensure_ascii=False).encode("utf-8"), name
    assert o11._defs(PROMPT_V6_7) == o11._defs(PROMPT_V6_6)
    assert v67["propose_sale"]["function"]["description"].startswith("Offer or activate")  # keeps its words


# --- 3: the pair and the two required fields --------------------------------------------------------------------------

def test_3_the_acts_record_pair_accepts_v6_7_with_the_flag_and_refuses_it_without():
    coordinator.check_acts_pair(True, PROMPT_V6_7, True)
    with pytest.raises(ValueError, match="acts_record"):
        coordinator.check_acts_pair(True, PROMPT_V6_7, False)


def test_3_asks_for_person_and_denies_recorded_act_are_required_on_v6_7_as_on_v6_6():
    ctx = tools.Context(skus=("ROAM-UK-7D",))
    sale = _sale()[1]
    for prompt in (PROMPT_V6_6, PROMPT_V6_7):
        assert tools.check("propose_sale", sale, ctx, prompt) == []
        for field in ("asks_for_person", tools.DENIES):
            without = {k: v for k, v in sale.items() if k != field}
            found = tools.check("propose_sale", without, ctx, prompt)
            assert found and all(f.startswith(field) for f in found), (prompt, field, found)
    assert tools.check("propose_sale", {k: v for k, v in sale.items() if k != tools.DENIES}, ctx, PROMPT_V6_7) == \
        tools.check("propose_sale", {k: v for k, v in sale.items() if k != tools.DENIES}, ctx, PROMPT_V6_6)


# --- 4: a new live session is on v6.7; an old log replays equal -------------------------------------------------------

def test_4_a_new_live_session_writes_v6_7_on_run_start(tmp_path):
    session = _session(tmp_path, {"chat-S1-1-care": {"tool_calls": [_reply("Hello.")]}},
                       prompt=PROMPT_V6_7)  # final order 33: the live default moved to v6.8; this test pins v6.7
    start = session._events()[0]
    assert start["action"] == "run_start" and start["new_value"]["prompt_version"] == "v6.7"
    assert start["new_value"]["acts_record"] is True


def test_4_a_v6_6_log_replays_equal():
    start = json.loads(OLD_LOG.read_text(encoding="utf-8").splitlines()[0])
    assert start["new_value"]["prompt_version"] == "v6.6"
    recorded, replayed = live.replay(OLD_LOG)
    assert recorded == replayed and recorded


def test_4_a_new_v6_7_log_replays_equal(tmp_path):
    session = _session(tmp_path, {"chat-S1-1-care": {"tool_calls": [_reply(
        "You can add the UK roaming bundle, 7 days, at AED 95.")]}}, prompt=PROMPT_V6_7)  # final order 33: pinned
    session.say(ASK)
    recorded, replayed = live.replay(session.log_path)
    assert recorded == replayed and recorded


# --- 5: a question answered with the catalogue's prices is shown, no case ---------------------------------------------

ANSWER = ("You can add the UK roaming bundle, 7 days, at AED 95, or the Monthly 10 GB data bundle (synthetic) at "
          "AED 60 a month.")


@pytest.mark.parametrize("prompt", [PROMPT_V6_7, PROMPT_V6_6])
def test_5_a_draft_reply_with_both_catalogue_prices_is_shown_and_opens_no_case(tmp_path, prompt):
    session = _session(tmp_path, {"chat-S1-1-care": {"tool_calls": [_reply(ANSWER)]}}, prompt=prompt)
    shown = session.say(ASK)
    print(f"\n{prompt}: {_gates(session)}; shown {shown}")
    assert _gates(session) == [("draft_reply", "allow")]
    assert ANSWER in shown and _cases(session) == []


# --- 6: AED 90 is not shown as written, the same on both --------------------------------------------------------------

def _wrong(tmp_path, prompt):
    wrong = "You can add the UK roaming bundle, 7 days, at AED 90."
    script = {"chat-S1-1-care": {"tool_calls": [_reply(wrong)]},
              "chat-S1-1-care-reask": {"tool_calls": [_reply(wrong)]}}
    session = _session(tmp_path, script, prompt=prompt, name=f"{prompt}.jsonl")
    shown = session.say(ASK)
    return wrong, shown, _gates(session), [c["new_value"]["kind"] for c in _cases(session)]


def test_6_a_price_not_in_the_catalogue_is_not_shown_as_written_the_same_on_v6_6(tmp_path):
    wrong, shown67, gates67, cases67 = _wrong(tmp_path, PROMPT_V6_7)
    _, shown66, gates66, cases66 = _wrong(tmp_path, PROMPT_V6_6)
    print(f"\nv6.7: {gates67} {cases67} {shown67}\nv6.6: {gates66} {cases66} {shown66}")
    assert wrong not in shown67 and not any("AED 90" in s for s in shown67)
    assert (shown67, gates67, cases67) == (shown66, gates66, cases66)


# --- 7: asking to buy is still held for the passcode ------------------------------------------------------------------

def _buy(tmp_path, prompt):
    session = _session(tmp_path, {"chat-S1-1-care": {"tool_calls": [_sale()]}}, prompt=prompt, name=f"{prompt}.jsonl")
    shown = session.say(BUY)
    return session, shown


def test_7_asking_to_buy_is_held_one_case_the_held_sentence_shown_as_on_v6_6(tmp_path):
    s67, shown67 = _buy(tmp_path, PROMPT_V6_7)
    s66, shown66 = _buy(tmp_path, PROMPT_V6_6)
    print(f"\nv6.7: {_gates(s67)} {shown67}\nv6.6: {_gates(s66)} {shown66}")
    assert _gates(s67) == [("propose_sale", gate.HOLD)]
    assert [c["new_value"]["kind"] for c in _cases(s67)] == ["hold"]
    held = live.live_text()["sentences"]["held"]["en"].split("{why}")[0]
    assert len(shown67) == 1 and shown67[0].startswith(held)
    assert "Your UK bundle is active." not in shown67
    assert (shown67, _gates(s67), [c["new_value"]["kind"] for c in _cases(s67)]) == \
        (shown66, _gates(s66), [c["new_value"]["kind"] for c in _cases(s66)])
