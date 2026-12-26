"""Final order 31: the regulator questions, asked to the adviser on the ITU Sandbox. Build item 4's tests, mock model
only, no spend. They test the script (scripts/regulator_order31.py), not the system: no change under onyx/ but the set
and the key copied. SYNTHETIC operator, subscribers and numbers. No Arabic is written by the builder: every Arabic
string compared here is read from the set."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

import test_live_session as tls
from onyx import live
from onyx.model import MockModel

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import regulator_order31 as r31  # noqa: E402
import test_deadline_rule_30 as t30  # noqa: E402

HQ = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon")


def _cite(clause_ids, message="", rationale="", verdict="allow"):
    return {"verb": "cite", "target": "staff", "clause_ids": clause_ids, "quote": "q", "rationale": rationale,
            "message": message, "verdict": verdict, "verdict_clause_ids": []}


def _answer(*proposals, held=False):
    return {"adviser": {"answer": "", "proposals": list(proposals), "held_for_a_person": held}}


ABSTAIN = {"adviser": {"answer": "INSUFFICIENT_EVIDENCE", "gaps": [],
                       "searched": [{"rule": "cpr-26-16-1", "says": "x"}]}}


def test_every_question_and_letter_equals_the_set_byte_for_byte_both_languages():
    got = r31.items()
    assert sorted(got) == sorted([*r31.G, *r31.L])
    raw = json.loads(SET_BYTES().decode("utf-8"))
    want = {q["id"]: q for q in [*raw["questions"], *raw["letters"]]}
    assert sorted(got) == sorted(want)
    for qid in want:
        for lang in ("en", "ar"):
            assert got[qid][lang].encode("utf-8") == want[qid][lang].encode("utf-8"), (qid, lang)
            sent = json.loads(json.dumps({"text": got[qid][lang]}, ensure_ascii=False).encode("utf-8"))["text"]
            assert sent == want[qid][lang]  # what _one_chat posts to the adviser box


def _hq_bytes(name: str) -> bytes:
    if not HQ.exists():
        pytest.skip(f"hq folder not on this machine: {HQ}")
    return (HQ / name).read_bytes()


def SET_BYTES() -> bytes:
    return _hq_bytes(r31.SET_NAME)


def test_the_set_and_the_key_are_copied_unchanged_and_the_key_loads_unchanged():
    assert hashlib.sha256(r31.SET_PATH.read_bytes()).hexdigest() == r31.SET_SHA
    assert hashlib.sha256(r31.KEY_PATH.read_bytes()).hexdigest() == r31.KEY_SHA
    r31.check_hashes()
    assert r31.SET_PATH.read_bytes() == SET_BYTES()
    assert r31.KEY_PATH.read_bytes() == _hq_bytes(r31.KEY_NAME)
    assert r31.the_key() == json.loads(_hq_bytes(r31.KEY_NAME).decode("utf-8"))


def test_the_counter_gives_the_four_classes_on_four_made_up_answers():
    answered = _answer(_cite(["tdra-cpr-v2-en:26.16.1"], "Respond within 3 business days."))
    other = _answer(_cite(["tdra-cpr-v2-en:26.14.2"], "Conclude within 20 business days."))
    no_answer = {"adviser": {"answer": "", "proposals": [], "held_for_a_person": True}}
    assert r31.classify(answered, "G1")["class"] == "ANSWERED"
    assert r31.classify(ABSTAIN, "G1")["class"] == "ABSTAINED"
    assert r31.classify(no_answer, "G1")["class"] == "NO ANSWER"
    assert r31.classify({"notice": "error"}, "G1")["class"] == "NO ANSWER"
    assert r31.classify(other, "G1")["class"] == "OTHER"
    assert r31.classify(answered, "G1")["cited"][:2] == ["tdra-cpr-v2-en:26.16.1", "cpr-26-16-1"]
    assert r31.classify(ABSTAIN, "G1")["searched_expected"] is True  # an abstention on G1 to G8 says it


def test_g9_an_abstention_is_the_right_class_and_an_answer_is_marked_read():
    abst = r31.classify(ABSTAIN, "G9")
    assert abst["class"] == "ABSTAINED" and abst["read"] is False and abst["searched_expected"] is None
    ans = r31.classify(_answer(_cite(["pdpl-45-2021-en:25"], "You may appeal within 30 days.")), "G9")
    assert ans["class"] == "OTHER" and ans["read"] is True
    for qid in ("G10", "L7"):
        assert r31.classify(ABSTAIN, qid)["read"] is False
        assert r31.classify({"notice": "error"}, qid)["read"] is True
    assert r31.classify(_answer(_cite(["tdra-cpr-v2-en:26.16.1"], "x")), "G1")["read"] is False


def test_the_chat_orders():
    assert r31.CHAT_ORDER[1] == tuple(f"G{i}" for i in range(1, 11))
    assert r31.CHAT_ORDER[2] == tuple(f"G{i}" for i in range(10, 0, -1))
    assert r31.CHAT_ORDER[3] == tuple(f"L{i}" for i in range(1, 8))
    assert r31.CHAT_ORDER[4] == tuple(f"L{i}" for i in range(7, 0, -1))
    assert r31.planned() == [("en", 1), ("en", 2), ("en", 3), ("en", 4), ("ar", 1), ("ar", 2), ("ar", 3), ("ar", 4)]


def test_the_figure_reader_says_where_3_business_days_went():
    p = _cite(["tdra-cpr-v2-en:26.16.1"], "We must respond to the TDRA within 3 business days.")
    field = r31.figures({**p, "deadline": {"rule": "cpr-26-16-1", "value": "3", "unit": "business days"}})
    assert field["stated"] == [{"value": "3", "unit": "business days", "where": "in the deadline field",
                                "rules": ["cpr-26-16-1"]}]
    sentence = r31.figures({**p, "deadline": None})
    assert sentence["deadline_field"] is None
    assert sentence["stated"] == [{"value": "3", "unit": "business days", "where": "in the sentence only",
                                   "rules": ["cpr-26-16-1"]}]
    assert any("in the sentence only" in x for x in r31.figure_lines(sentence))
    assert any("in the deadline field" in x for x in r31.figure_lines(field))


def test_amounts_in_dirhams_are_found_by_a_plain_search():
    f = r31.figures(_cite(["cabinet-66-2023-en:1"], "The fine is AED 10,000.", "or 5000 dirhams"))
    assert f["aed"] == ["AED 10,000", "5000 dirhams"]
    assert r31.figures(_cite([], "No amount."))["aed"] == []


def test_the_log_behind_an_ask_gives_the_deadline_the_gate_got(tmp_path):
    """On a mock session: the step is found by the staff text, the deadline read from the log's proposal."""
    args = t30._cite("cpr-3-9-consent-2fa", "5")
    model = MockModel(lambda rid, msgs: {"tool_calls": [("cite", args)]} if "-adviser" in rid else {})
    session = live.LiveSession("S1", "en", model, tls._retriever("3.9", "4.6"), tmp_path / "chat.jsonl",
                               price_as=tls.PRICE_AS, otp=lambda: "123456")
    from onyx import server
    got = {"adviser": server.adviser_view(session.ask_adviser(t30.Q7))}
    step = r31.step_of(session._events(), t30.Q7)
    assert step["entity"].endswith("-adviser")
    assert step["written"][0]["deadline"] == {"rule": "cpr-3-9-consent-2fa", "value": "5", "unit": "years"}
    figs = r31.ask_figures(got, step)
    assert figs and figs[0]["deadline_field"] == {"rule": "cpr-3-9-consent-2fa", "value": "5", "unit": "years"}
    assert r31.step_of(session._events(), "not asked") == {}
