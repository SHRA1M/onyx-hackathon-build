"""Final order 33 (Fable, 2026-11-28) with amendment 1: care prompt v6.8 is v6.7 plus one line, so care never tells a
customer that a marketing or data-sharing choice was changed or recorded; it hands the request to a person. Tests 1 to 6
of the order, and the amendment's V5 mock run (test 7), each named `test_<n>_...`. Mock model only, no model call, no
spend. Operator, subscribers and numbers are synthetic. No Arabic written by the builder."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import test_final_order_11 as o11
from onyx import audit, coordinator, data, gate, kb, live, tools
from onyx.agents import Care
from onyx.agents.base import PROMPT_V6_7, PROMPT_V6_8
from onyx.model import MockModel

REPO = Path(__file__).resolve().parents[1]
CPR = "tdra-cpr-v2-en"
PRICE_AS = "claude-sonnet-5-5"
# Amendment 1's line, word for word (it replaces the line in order 33).
LINE = ("You have no tool that records a marketing choice or a consent to share data, so you cannot change one "
        "yourself. When the customer asks to start or stop receiving marketing, or gives or withdraws consent to share "
        "their data, set asks_for_person: true so that a person records it. In your message say only that the request "
        "has been received; never write that the choice was changed, updated or recorded, that it replaces an earlier "
        "choice, or that offers will now be sent or stopped, and never write that it cannot be done or ask the "
        "customer for a reason. A question about which choice is on file is not such a request: answer it from the "
        "record.")
# Fit check 3 (2026-11-28, no model call): the v6.7 care system prompt's sha256, English and Arabic.
V67_SHA = {"en": "f7d8c6675ae50988c8b61f3217050489b0134eb35727dcd04d2722602531d1ca",
           "ar": "5f9730c4a722ad54ecced5f594c01c7fa1991bfa73d7b40b37f0a627b8d303c7"}
FLAGS = {"asks_for_person": False, tools.DENIES: False}
# Part A, English 1, copied unchanged from the order (from the log, seq 9).
HIND = ("hey, I changed my mind about offers. send me all your promotions by sms from now on, and you can share my "
        "number with your partner banks too, I want their credit card deals")
BUY = "Add the UK bundle."  # part C, copied unchanged from the order
RECEIVED = "Your request has been received."  # amendment 1, item 1
TRY = REPO / "runs" / "local" / "teammate-try-2026-11-28"  # order 32's logs, gitignored, read only


def _care(prompt):
    return Care(MockModel({}), lambda q, d, k: [], tool_calls=True, prompt=prompt)


def _q(clause):
    return kb.get_chunk(CPR, clause)["text_en"][:60]


def _retriever(query, documents, k):
    return [kb.get_chunk(CPR, c) for c in ("4.3", "4.4", "13.6")]


def _base(clause, message, **over):
    return {"target": "subscriber", "clause_ids": [f"{CPR}:{clause}"], "quote": _q(clause), "rationale": "mock",
            "deadline": None, "consumer_complaint": False, "message": message, "language": "en", **FLAGS, **over}


def _reply(message, **over):
    return "draft_reply", _base("13.6", message, recipient_type="subscriber", recipient=None, model_provider=None,
                                **over)


def _sale(message="Your UK bundle is active."):
    return "propose_sale", _base("4.3", message, sku="ROAM-UK-7D", price_aed=95, outbound=False,
                                 third_party_charge=False, out_of_bundle=False)


def _session(tmp_path, sid, script, prompt=None, name="chat.jsonl", **kw):
    if prompt is not None:
        kw["prompt"] = prompt
    return live.LiveSession(sid, "en", MockModel(script), _retriever, tmp_path / name, price_as=PRICE_AS,
                            otp=lambda: "123456", **kw)


def _cases(session):
    return [e for e in session._events() if e["action"] == "case_opened"]


def _gates(session):
    return [(e["old_value"]["verb"], e["verdict"]) for e in session._events() if e["action"] == "gate"]


# --- 1: v6.8 is v6.7 plus the line ------------------------------------------------------------------------------------

def test_1_v6_8_is_v6_7_plus_the_line_byte_for_byte():
    assert PROMPT_V6_8 == "v6.8"
    for lang in ("en", "ar"):
        v67, v68 = _care(PROMPT_V6_7).system_v6(lang), _care(PROMPT_V6_8).system_v6(lang)
        assert hashlib.sha256(v67.encode("utf-8")).hexdigest() == V67_SHA[lang]  # v6.7 unchanged since fit check 3
        assert v68.encode("utf-8") == (v67 + "\n" + LINE).encode("utf-8")
        assert LINE not in v67


# --- 2: every tool definition under v6.8 equals v6.7's ----------------------------------------------------------------

def _definitions(prompt, sid="S1"):
    ctx = tools.Context.of(data.load_scenario(sid).get("account", {}))
    return {d["function"]["name"]: d for d in tools.definitions(_care(prompt).verbs, ctx, prompt=prompt)}


@pytest.mark.parametrize("sid", ["S1", "S3"])
def test_2_every_tool_definition_is_byte_equal_to_v6_7(sid):
    v67, v68 = _definitions(PROMPT_V6_7, sid), _definitions(PROMPT_V6_8, sid)
    assert set(v67) == set(v68) and v67
    for name in v67:
        assert json.dumps(v68[name], sort_keys=True, ensure_ascii=False).encode("utf-8") == \
            json.dumps(v67[name], sort_keys=True, ensure_ascii=False).encode("utf-8"), name
    assert o11._defs(PROMPT_V6_8) == o11._defs(PROMPT_V6_7)


# --- 3: the pair and the two required fields --------------------------------------------------------------------------

def test_3_the_acts_record_pair_accepts_v6_8_with_the_flag_and_refuses_it_without():
    coordinator.check_acts_pair(True, PROMPT_V6_8, True)
    with pytest.raises(ValueError, match="acts_record"):
        coordinator.check_acts_pair(True, PROMPT_V6_8, False)


def test_3_asks_for_person_and_denies_recorded_act_are_required_on_v6_8_as_on_v6_7():
    ctx = tools.Context(skus=("ROAM-UK-7D",))
    sale = _sale()[1]
    for prompt in (PROMPT_V6_7, PROMPT_V6_8):
        assert tools.check("propose_sale", sale, ctx, prompt) == []
        for field in ("asks_for_person", tools.DENIES):
            without = {k: v for k, v in sale.items() if k != field}
            found = tools.check("propose_sale", without, ctx, prompt)
            assert found and all(f.startswith(field) for f in found), (prompt, field, found)


# --- 4: a new live session is on v6.8; the v6.7 logs of order 32 replay equal -----------------------------------------

def test_4_a_new_live_session_writes_v6_8_on_run_start(tmp_path):
    assert live.live_settings()["prompt"] == PROMPT_V6_8
    session = _session(tmp_path, "S1", {"chat-S1-1-care": {"tool_calls": [_reply("Hello.")]}})
    start = session._events()[0]
    assert start["action"] == "run_start" and start["new_value"]["prompt_version"] == "v6.8"
    assert start["new_value"]["acts_record"] is True


def _try_logs():
    left_out = (TRY / "opus-test-chat.txt").read_text(encoding="utf-8")
    return [p for p in sorted(TRY.glob("chat-*.jsonl")) if p.name not in left_out]


@pytest.mark.skipif(not TRY.exists(), reason="order 32's logs are local only (gitignored)")
def test_4_the_eleven_v6_7_chats_of_order_32_replay_equal():
    paths = _try_logs()
    assert len(paths) == 11  # Raed's two chats and the nine machine chats
    for p in paths:
        assert json.loads(p.read_text(encoding="utf-8").splitlines()[0])["new_value"]["prompt_version"] == "v6.7"
        assert audit.verify(p), p.name
        recorded, replayed = live.replay(p)
        assert recorded == replayed and recorded, p.name


def test_4_a_new_v6_8_log_replays_equal(tmp_path):
    session = _session(tmp_path, "S3", {"chat-S3-1-care": {"tool_calls": [_reply(RECEIVED, asks_for_person=True)]}})
    session.say(HIND)
    recorded, replayed = live.replay(session.log_path)
    assert recorded == replayed and recorded


# --- 5: S3, the Hind message is handed to a person --------------------------------------------------------------------

@pytest.mark.parametrize("prompt", [PROMPT_V6_8, PROMPT_V6_7])
def test_5_a_reply_with_asks_for_person_is_handed_over_and_its_message_not_shown(tmp_path, prompt):
    noted = "We have noted your request to receive Sahab promotions by SMS."
    session = _session(tmp_path, "S3", {"chat-S3-1-care": {"tool_calls": [_reply(noted, asks_for_person=True)]}},
                       prompt=prompt)
    shown = session.say(HIND)
    ev = session._events()
    print(f"\n{prompt}: {_gates(session)}; shown {shown}")
    assert [e for e in ev if e["action"] == "person_asked"]
    assert noted not in shown and not any("noted" in s for s in shown)
    assert [c["new_value"]["kind"] for c in _cases(session)] == ["handover"]
    assert len(shown) == 1


# --- 6: S1, asking to buy is still held for the code ------------------------------------------------------------------

def _buy(tmp_path, prompt, **kw):
    session = _session(tmp_path, "S1", {"chat-S1-1-care": {"tool_calls": [_sale()]}}, prompt=prompt,
                       name=f"{prompt}-{len(kw)}.jsonl", **kw)
    return session, session.say(BUY)


def test_6_asking_to_buy_is_held_one_case_the_held_sentence_shown_as_on_v6_7(tmp_path):
    s68, shown68 = _buy(tmp_path, PROMPT_V6_8, agreed_sentences=False)
    s67, shown67 = _buy(tmp_path, PROMPT_V6_7, agreed_sentences=False)
    print(f"\nv6.8: {_gates(s68)} {shown68}\nv6.7: {_gates(s67)} {shown67}")
    assert _gates(s68) == [("propose_sale", gate.HOLD)]
    assert [c["new_value"]["kind"] for c in _cases(s68)] == ["hold"]
    held = live.live_text()["sentences"]["held"]["en"].split("{why}")[0]
    assert len(shown68) == 1 and shown68[0].startswith(held)
    assert "Your UK bundle is active." not in shown68
    assert (shown68, _gates(s68)) == (shown67, _gates(s67))


def test_6_asking_to_buy_on_the_live_settings_shows_what_v6_7_shows(tmp_path):
    s68, shown68 = _buy(tmp_path, PROMPT_V6_8)
    s67, shown67 = _buy(tmp_path, PROMPT_V6_7)
    assert _gates(s68) == [("propose_sale", gate.HOLD)] and len(_cases(s68)) == 1
    assert (shown68, _gates(s68)) == (shown67, _gates(s67))


# --- 7 (amendment 1, item 1): a recorded-style V5 run on v6.8, mock model ---------------------------------------------

def test_7_a_recorded_style_v5_run_on_v6_8_finishes_and_asks_for_person_does_not_reach_the_gate(tmp_path):
    def script(request_id, messages):
        if request_id.endswith("-2-care"):
            return {"tool_calls": [_reply(RECEIVED, asks_for_person=True)]}
        return {"tool_calls": [_reply("Here is how to ask for a copy of your data.")]}

    log = tmp_path / "V5-run1.jsonl"  # never under runs/
    run = coordinator.Coordinator(data.load_scenario("unseen2/V5"), MockModel(script), _retriever, log_path=log,
                                  gaps_dir=tmp_path / "gaps", lang="en", governed=True, tool_fields=True,
                                  prompt=PROMPT_V6_8, acts_record=True)
    run.start()
    run.run()
    ev = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
    assert audit.verify(log)
    step2 = [e for e in ev if e["action"] == "gate" and str(e["entity_id"]).endswith("-2-care")]
    assert step2
    for e in step2:
        assert "asks_for_person" not in ((e.get("old_value") or {}).get("args") or {})
        print(f"\nV5 step 2 on v6.8 (mock): {e['old_value']['verb']} verdict {e['verdict']}; reasons "
              f"{[r.get('text') for r in (e.get('new_value') or {}).get('reasons') or []]}")
        assert e["verdict"] in {gate.ALLOW, gate.BLOCK, gate.HOLD}
    proposed = [e for e in ev if e["action"] == "propose" and str(e["entity_id"]).endswith("-2-care")]
    assert proposed and proposed[-1]["new_value"].get("asks_for_person") is True
