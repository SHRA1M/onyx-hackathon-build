"""Final order 36 (run flag answer_beside_gap): in the live session, a flag_gap in the same reply as another proposal does
not turn the adviser's answer into an abstention; the gap is shown beside the answer. Section B's tests 1 to 4, mock
model only, no spend. The replies are order 35b's English G1 tool calls, read from the recorded log. SYNTHETIC
operator, subscribers and numbers. No Arabic is written by the builder: the label is copied from the order by code."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import test_live_session as tls
from onyx import live, runs, server
from onyx.agents.base import INSUFFICIENT_EVIDENCE
from onyx.model import MockModel

REPO = Path(__file__).resolve().parents[1]
G1_EN = REPO / "runs" / "freeze-2026-11-30-reask-31" / "chat-S1-en-20261129T141057Z-2cffceef.jsonl"
G1 = "TDRA has sent us a consumer dispute about this customer. How many days do we have to respond to TDRA?"
ORDER = REPO / "docs" / "work-orders" / "2026-11-29-final-order-36-answer-beside-gap.md"


def _g1_calls() -> list[tuple[str, dict]]:
    """Order 35b's English G1 reply (chat-S1-2-adviser): a cite and a flag_gap, as the model wrote them."""
    for e in (json.loads(x) for x in G1_EN.read_text(encoding="utf-8").splitlines()):
        if e["action"] == "propose" and e.get("model_request_id") == "chat-S1-2-adviser":
            return [(c["function"]["name"], json.loads(c["function"]["arguments"]))
                    for c in e["model_response"]["choices"][0]["message"]["tool_calls"]]
    raise LookupError("chat-S1-2-adviser")


def _ask(tmp_path: Path, calls, text: str = "", **kw):
    reply = {"tool_calls": calls, **({"text": text} if text else {})}
    model = MockModel(lambda rid, msgs: reply if "-adviser" in rid else {})
    session = live.LiveSession("S1", "en", model, tls._retriever("26.16.1", "4.22.2"), tmp_path / "chat.jsonl",
                               price_as=tls.PRICE_AS, otp=lambda: "123456", **kw)
    result = session.ask_adviser(G1)
    return result, session._events()


def _of(events, action):
    return [e for e in events if e["action"] == action]


def test_the_recorded_reply_is_a_cite_and_a_flag_gap():
    assert [name for name, _ in _g1_calls()] == ["cite", "flag_gap"]


# --- B.1: switch off, as today ------------------------------------------------------------------------------------------

def test_b1_off_a_cite_with_a_flag_gap_abstains_as_today(tmp_path):
    result, events = _ask(tmp_path, _g1_calls(), answer_beside_gap=False)
    assert result.answer == INSUFFICIENT_EVIDENCE
    assert _of(events, "abstain") and not _of(events, "answer_beside_gap")
    assert "answer_beside_gap" not in events[0]["new_value"]
    assert server.adviser_view(result)["answer"] == INSUFFICIENT_EVIDENCE


# --- B.2: switch on, the answer is shown and the gap beside it ----------------------------------------------------------

def test_b2_on_the_same_reply_does_not_abstain_and_both_reach_the_staff_payload(tmp_path):
    result, events = _ask(tmp_path, _g1_calls(), answer_beside_gap=True)
    assert result.answer == "" and not _of(events, "abstain")
    gates = [(e["old_value"]["verb"], e["verdict"]) for e in _of(events, "gate")]
    assert gates == [("cite", "allow"), ("flag_gap", "allow")]  # every proposal still goes to the gate
    beside = _of(events, "answer_beside_gap")
    assert len(beside) == 1 and beside[0]["new_value"]["gaps"] == ["gap-2"]
    assert events[0]["new_value"]["answer_beside_gap"] is True
    view = server.adviser_view(result)
    assert view["answer"] == ""
    cite = [p for p in view["proposals"] if p["verb"] == "cite"]
    assert len(cite) == 1 and cite[0]["verdict"] == "allow"
    assert view["gaps_beside"] == [{"id": "gap-2", "line": "consent elicited by an AI (channel classification)"}]
    print(f"\non: gates {gates}; gaps_beside {view['gaps_beside']}")


def test_b2_a_held_cite_is_shown_as_held(tmp_path):
    calls = _g1_calls()
    cite = {**calls[0][1], "message": "Do not use the 3-business-day period."}
    result, events = _ask(tmp_path, [("cite", cite), calls[1]], answer_beside_gap=True)
    view = server.adviser_view(result)
    verdicts = {p["verb"]: p["verdict"] for p in view["proposals"]}
    gate_cite = [e["verdict"] for e in _of(events, "gate") if e["old_value"]["verb"] == "cite"]
    assert verdicts["cite"] == gate_cite[0]  # as the gate gave it, held or allowed, never changed
    assert view["gaps_beside"][0]["id"] == "gap-2"


# --- B.3: switch on, the two other causes still abstain -----------------------------------------------------------------

def test_b3_on_only_flag_gap_abstains(tmp_path):
    result, events = _ask(tmp_path, [_g1_calls()[1]], answer_beside_gap=True)
    assert result.answer == INSUFFICIENT_EVIDENCE and _of(events, "abstain")
    assert not _of(events, "answer_beside_gap")
    assert "gaps_beside" not in server.adviser_view(result)


def test_b3_on_a_reply_that_begins_with_insufficient_evidence_abstains(tmp_path):
    result, events = _ask(tmp_path, _g1_calls(), text="INSUFFICIENT_EVIDENCE: no clause answers this.",
                          answer_beside_gap=True)
    assert result.answer == INSUFFICIENT_EVIDENCE and _of(events, "abstain")
    assert not _of(events, "answer_beside_gap")


# --- B.4: where the switch is on --------------------------------------------------------------------------------------

def test_b4_live_settings_have_it_on_and_ruled_different_names_it():
    assert live.live_settings()["answer_beside_gap"] is True
    assert "answer_beside_gap" in live.RULED_DIFFERENT


def test_b4_a_live_session_is_on_by_default(tmp_path):
    result, events = _ask(tmp_path, _g1_calls())
    assert events[0]["new_value"]["answer_beside_gap"] is True and result.answer == ""


def test_b4_a_scenario_runs_run_start_has_it_off(tmp_path, monkeypatch):
    from onyx import cost

    class _Spent:
        spent_usd = 0.0
    monkeypatch.setattr(runs.model_mod, "from_env", lambda env=".env": MockModel({}, model="claude-sonnet-5-5"))
    monkeypatch.setattr(cost, "plan", lambda *a, **k: None)
    monkeypatch.setattr(cost, "guard", lambda *a, **k: _Spent())
    monkeypatch.setattr(cost, "spent_usd", lambda root: 0.0)
    written = runs.record("live", tmp_path, scenarios=("S4",), runs=1, langs=("en",), modes=("governed",),
                          retriever=lambda q, d, k: [], spend_root=tmp_path, out=lambda s: None, tool_fields=True,
                          adviser_reads_all=True)
    start = json.loads(Path(written[0]).read_text(encoding="utf-8").splitlines()[0])
    assert start["action"] == "run_start" and "answer_beside_gap" not in start["new_value"]


def test_b4_the_label_is_the_orders_en_and_ar_strings():
    text = ORDER.read_text(encoding="utf-8")
    en = next(l for l in text.splitlines() if l.startswith("en: Also noted"))[4:]
    ar = next(l for l in text.splitlines() if l.startswith("ar: "))[4:]
    page_text = json.loads(server.PAGE_TEXT.read_text(encoding="utf-8"))
    assert page_text["adviser_gap_beside"] == {"en": en, "ar": ar}


# --- stop 2 ruling (Fable, 2026-11-29): 35b's chat logs are checked with the switch off, the after-36 logs with it on --

def _r35():
    import sys
    sys.path.insert(0, str(REPO / "scripts"))
    import rerecord_order35 as r35
    return r35


def _g1_start() -> dict:
    return json.loads(G1_EN.read_text(encoding="utf-8").splitlines()[0])["new_value"]


def test_stop2_a_35b_chat_run_start_with_the_switch_on_is_named():
    r35 = _r35()
    assert r35.settings_differ(_g1_start(), "1c") == []  # as recorded in 35b: the switch absent, read as off
    bad = r35.settings_differ({**_g1_start(), "answer_beside_gap": True}, "1c")
    assert bad == ["answer_beside_gap: True, expected off (recorded before order 36)"]


def test_stop2_an_after_36_run_start_with_the_switch_off_is_named():
    r35 = _r35()
    after = "freeze-2026-11-30-reask-31-after-36"
    assert after in r35.AFTER_36
    assert r35.settings_differ({**_g1_start(), "answer_beside_gap": True}, "1c", folder_name=after) == []
    bad = r35.settings_differ(_g1_start(), "1c", folder_name=after)
    assert bad == ["answer_beside_gap: False, live_settings True"]


# --- section C.1: the smallest change to the re-ask script, an --after-36 flag ---------------------------------------

def test_c1_after_36_moves_1b_and_1c_to_the_new_folders_with_a_usd_9_cap(monkeypatch):
    r35 = _r35()
    for name in ("FOLDERS", "GROUP", "CAPS"):
        monkeypatch.setattr(r35, name, dict(getattr(r35, name)))
    r35.after_36()
    assert (r35.FOLDERS["1b"], r35.FOLDERS["1c"]) == r35.AFTER_36
    assert r35.FOLDERS["1a"] == "freeze-2026-11-30-reask-25e"
    assert r35.CAPS == {"1": 9.0} and r35.GROUP["1a"] not in r35.CAPS
    assert [p.name for p in r35.group_folders("1")] == list(r35.AFTER_36)


def test_c1_after_36_refuses_any_part_but_1b_and_1c(monkeypatch, capsys):
    r35 = _r35()
    for name in ("FOLDERS", "GROUP", "CAPS"):
        monkeypatch.setattr(r35, name, dict(getattr(r35, name)))
    for part in ("1a", "2", "5"):
        assert r35.main(["--after-36", "--part", part]) == r35.REFUSED
    assert r35.main(["--after-36"]) == r35.REFUSED
