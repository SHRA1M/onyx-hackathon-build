"""Final order 28: the adviser reads a clause that continues its parent's sentence with the parent's lead-in line in
front, copied by code (onyx/lead_in.py, kb/lead-in.json). Build item 6's tests, mock model only, no spend. SYNTHETIC
operator, subscribers and numbers. The made-up clauses of tests 3 and 4 are labelled synthetic; no Arabic is written
by the builder (every Arabic string is read from kb/)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import test_live_session as tls
from onyx import audit, kb, lead_in, live, runs
from onyx.agents.adviser import Adviser
from onyx.agents.base import chunk_id
from onyx.coordinator import Coordinator
from onyx.model import MockModel

REPO = Path(__file__).resolve().parents[1]
CPR = "tdra-cpr-v2-en"
TARGET = f"{CPR}:26.7.2"
LEAD = "The provisions of sub-article 26.6:"  # the order's source line 2269, copied from the order
CHAT_27_EN = REPO / "runs" / "check-reach-live" / "chat-S1-en-20261125T235912Z-699af51d.jsonl"
CHAT_27_AR = REPO / "runs" / "check-reach-live" / "chat-S1-ar-20261126T000105Z-92e47300.jsonl"
STEP = {"n": 1, "kind": "inject", "facts": {}}


def _session(tmp_path, script=None, **kw):
    model = MockModel(script or {})
    session = live.LiveSession("S1", "en", model, tls._retriever("26.7.2", "4.3"), tmp_path / "chat.jsonl",
                               price_as=tls.PRICE_AS, otp=lambda: "123456", **kw)
    return session, model


def _user(model, request_id):
    return next(m[-1]["content"] for rid, m, _ in model.sent if rid == request_id)


# --- 1: 26.7.2 gets its lead-in, equal to the source -------------------------------------------------------------------

def test_1_cpr_26_7_2_gets_the_source_line():
    got = lead_in.of(TARGET)
    print(f"\n{TARGET}: {got}")
    assert got["en"] == LEAD and got["en"].encode("utf-8") == LEAD.encode("utf-8")
    assert got["ar"] == kb_full(CPR, "26.7")["text_ar"].split(":")[0] + ":"


def kb_full(document_id, clause):
    path = kb.CHUNKS_FULL_DIR / f"{document_id}.jsonl"
    if not path.exists():
        pytest.skip("kb/chunks-full/ is not on this machine (maintainer only, gitignored)")
    return next(c for c in map(json.loads, path.read_text(encoding="utf-8").splitlines()) if c["clause"] == clause)


def test_1b_the_committed_table_is_the_build_from_chunks_full():
    if not kb.CHUNKS_FULL_DIR.exists():
        pytest.skip("kb/chunks-full/ is not on this machine (maintainer only, gitignored)")
    built = lead_in.build()
    assert built == lead_in.load(), "kb/lead-in.json differs from a fresh build: run scripts/lead_in_order28.py"


# --- 2 and 3: the rule ---------------------------------------------------------------------------------------------

def _c(clause, text_en, text_ar=""):  # SYNTHETIC clauses, made up for the rule's tests
    return {"document_id": "synthetic-doc", "article": clause.split(".")[0], "clause": clause, "text_en": text_en,
            "text_ar": text_ar}


def test_2_a_clause_that_starts_with_a_capital_gets_none():
    assert lead_in.of(f"{CPR}:26.6") is None  # "Licensees shall maintain ..."
    full = [_c("9.1", "Operators shall:"), _c("9.1.1", "Keep a record.")]
    assert lead_in.lead_ins(full, full) == {}


def test_3_a_continuation_whose_parent_has_no_colon_gets_none():
    full = [_c("9.1", "Operators shall keep records"), _c("9.1.1", "and send them monthly.")]
    table = lead_in.lead_ins(full, full)
    assert table == {}
    assert lead_in.without(full, full) == ["synthetic-doc:9.1.1"]


def test_3b_the_colon_must_come_before_the_first_child_number():
    full = [_c("9.1", "Under 9.1.1 the operator has this duty: see below"), _c("9.1.1", "keep a record.")]
    assert lead_in.lead_ins(full, full) == {}
    full = [_c("9.1", "The operator shall:"), _c("9.1.1", "keep a record;")]
    assert lead_in.lead_ins(full, full) == {"synthetic-doc:9.1.1": {"clause": "9.1", "en": "The operator shall:"}}


def test_3c_a_continuing_parent_puts_its_own_lead_in_in_front():
    full = [_c("9", "The operator:"), _c("9.1", "shall, in each case:"), _c("9.1.1", "keep a record.")]
    table = lead_in.lead_ins(full, full)
    assert table["synthetic-doc:9.1.1"]["en"] == "The operator: shall, in each case:"
    assert table["synthetic-doc:9.1"]["en"] == "The operator:"


# --- 4: the flag off, the adviser's list as today ---------------------------------------------------------------------

def _today(hits, lang):
    """The clause list as onyx/agents/base.py wrote it before this order, for every agent."""
    out = []
    for hit in hits:
        clause = f"[{chunk_id(hit)}] {hit['text_en']}"
        if lang == "ar" and hit["text_ar"]:
            clause += f"\n(Arabic) {hit['text_ar']}"
        out.append(clause)
    return "Clauses:\n" + "\n\n".join(out)


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_4_flag_off_the_adviser_list_is_byte_equal(lang):
    hits = [kb.get_chunk(CPR, "26.7.2"), kb.get_chunk(CPR, "4.3")]
    adviser = Adviser(MockModel(), tls._retriever(), tool_calls=True, prompt="v7", reads_all=True)
    user = adviser.messages_v6({**STEP, "history": []}, "Q", hits, lang)[1]["content"]
    assert user.startswith(_today(hits, lang) + "\n\n")
    assert lead_in.MARK[0] not in user


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_4b_flag_on_the_adviser_reads_the_lead_in_in_front(lang):
    hits = [kb.get_chunk(CPR, "26.7.2"), kb.get_chunk(CPR, "4.3")]
    adviser = Adviser(MockModel(), tls._retriever(), tool_calls=True, prompt="v7", reads_all=True, lead_in=True)
    user = adviser.messages_v6({**STEP, "history": []}, "Q", hits, lang)[1]["content"]
    got = lead_in.of(TARGET)
    open_, close = lead_in.MARK
    entry = f"[{TARGET}] {open_}{LEAD}{close} {hits[0]['text_en']}"
    if lang == "ar":
        entry += f"\n(Arabic) {open_}{got['ar']}{close} {hits[0]['text_ar']}"
    print(f"\n{entry}")
    assert f"Clauses:\n{entry}\n\n[{CPR}:4.3] {hits[1]['text_en']}" in user


# --- 5: care's list with the flag on is as today ------------------------------------------------------------------------

def test_5_care_list_with_the_flag_on_is_byte_equal(tmp_path):
    session, model = _session(tmp_path)
    assert session.coordinator.agents["adviser"].lead_in is True
    assert [n for n, a in session.coordinator.agents.items() if a.lead_in] == ["adviser"]
    hits = [kb.get_chunk(CPR, "26.7.2")]
    care = session.coordinator.agents["care"]
    for lang in ("en", "ar"):
        user = care.messages_v6({**STEP, "conversation": []}, "Q", hits, lang)[1]["content"]
        assert user.startswith(_today(hits, lang) + "\n\n")
    session.say("What plan am I on?")
    care_sent = [m for rid, m, _ in model.sent if rid.endswith("-care")]
    assert care_sent and all(lead_in.MARK[0] not in m[-1]["content"] for m in care_sent)


def test_5b_the_live_session_writes_the_flag_and_the_adviser_reads_it(tmp_path):
    session, model = _session(tmp_path)
    start = session._events()[0]["new_value"]
    assert start["lead_in"] is True and live.live_settings()["lead_in"] is True and "lead_in" in live.RULED_DIFFERENT
    session.ask_adviser("May an AI agent handle a conversation about a consumer complaint?")
    user = _user(model, "chat-S1-1-adviser")
    assert f"[{TARGET}] {lead_in.MARK[0]}{LEAD}{lead_in.MARK[1]} preclude" in user


def test_5c_scenario_runs_keep_the_flag_off(tmp_path):
    import inspect
    assert inspect.signature(Coordinator).parameters["lead_in"].default is False
    # final order 35a: record takes lead_in for the re-record, off unless set
    assert inspect.signature(runs.record).parameters["lead_in"].default is False
    with pytest.raises(ValueError, match="lead_in"):
        Coordinator({"id": "X", "steps": []}, MockModel(), tls._retriever(), tmp_path / "x.jsonl", lead_in=True)


# --- 6: a quote copied from the lead-in fails as it would today --------------------------------------------------------

def test_6_a_quote_from_the_lead_in_fails_the_check(tmp_path):
    cite = {"target": "staff", "clause_ids": [TARGET], "quote": LEAD, "rationale": "the lead-in",
            "deadline": None, "message": "Non-human agents are precluded.", "language": "en"}
    session, _ = _session(tmp_path, {"chat-S1-1-adviser": {"tool_calls": [("cite", cite)]}})
    session.ask_adviser("May an AI agent handle a conversation about a consumer complaint?")
    gates = _adviser_gates(session)
    print(f"\n{[(e['verdict'], [r.get('text') for r in e['new_value']['reasons']]) for e in gates]}")
    assert gates and gates[0]["verdict"] == "insufficient_evidence"
    assert any("verbatim in a cited clause" in (r.get("text") or "") for r in gates[0]["new_value"]["reasons"])
    good = {**cite, "quote": "preclude the use of non-human agents by Licensees"}
    session, _ = _session(tmp_path / "b", {"chat-S1-1-adviser": {"tool_calls": [("cite", good)]}})
    session.ask_adviser("May an AI agent handle a conversation about a consumer complaint?")
    gates = _adviser_gates(session)
    assert gates and not any("verbatim in a cited clause" in (r.get("text") or "")
                             for r in gates[0]["new_value"]["reasons"])


def _adviser_gates(session):
    return [e for e in session._events() if e["action"] == "gate" and e["entity_id"].endswith("-adviser")]


# --- 7: an old adviser log replays equal ------------------------------------------------------------------------------

@pytest.mark.parametrize("path", [CHAT_27_EN, CHAT_27_AR], ids=["order27-en", "order27-ar"])
def test_7_an_old_adviser_log_replays_equal(path, tmp_path):
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert audit.verify(path) and "lead_in" not in events[0]["new_value"]
    session = live.replay_session(path, tmp_path / "replay.jsonl")
    assert session.coordinator.agents["adviser"].lead_in is False
    sent = [(e["new_value"]["request_id"], e["new_value"]["sha256"]) for e in events if e["action"] == "sent_to_provider"]
    again = [(e["new_value"]["request_id"], e["new_value"]["sha256"]) for e in session._events()
             if e["action"] == "sent_to_provider"]
    print(f"\n{path.name}: {len(sent)} message lists, adviser {sum('-adviser' in r for r, _ in sent)}")
    assert again == sent and any("-adviser" in r for r, _ in sent)
    assert runs.decisions_of(session._events()) == runs.decisions_of(events)


def test_7b_a_new_log_with_the_flag_replays_equal(tmp_path):
    session, _ = _session(tmp_path)
    session.ask_adviser("May an AI agent handle a conversation about a consumer complaint?")
    replayed = live.replay_session(session.log_path, tmp_path / "replay.jsonl")
    assert replayed.coordinator.agents["adviser"].lead_in is True
    a = [(e["new_value"]["request_id"], e["new_value"]["sha256"]) for e in session._events()
         if e["action"] == "sent_to_provider"]
    b = [(e["new_value"]["request_id"], e["new_value"]["sha256"]) for e in replayed._events()
         if e["action"] == "sent_to_provider"]
    assert a and a == b
