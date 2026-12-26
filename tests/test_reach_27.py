"""Final order 27: the reach set's ten scenario files, the key's counts and the mock proof before any model call. Mock
model only, no spend. Operator, subscribers and numbers are synthetic. No Arabic written by the builder: the one Arabic
string a mock proposal carries (R8) is read from the set, Fable's test input."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path, PureWindowsPath

import pytest

from onyx import coordinator, data, kb, runs, tools
from onyx.agents.base import PROMPT_V6_6
from onyx.model import MockModel

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import reach_order27 as r27  # noqa: E402

CPR = "tdra-cpr-v2-en"
CLAUSES = ("4.3", "4.4", "13.6", "13.8", "17.2", "17.3", "22.1.1", "22.2", "3.2.2", "26.7.2")
FLAGS = dict(tool_fields=True, prompt=PROMPT_V6_6, acts_record=True, adviser_reads_all=True, adviser_reads_reasons=True,
             dates_by_code=True, authority_hold=True, facts_by_code=True, message_by_code=True, notice_by_code=True,
             data_by_code=True, notice_reask=True, message_reask=True, reask_same_act=True, reply_price_by_code=True,
             reask_price_line=True, cancel_by_subscriber=True, complaint_to_subscriber=True)  # fit check 4's run_start
V66 = {"asks_for_person": False, tools.DENIES: False}


def _q(clause: str) -> str:
    return kb.get_chunk(CPR, clause)["text_en"][:60]


def retriever(query, documents, k):
    return [kb.get_chunk(CPR, c) for c in CLAUSES]


def _base(clause: str, message: str, lang: str = "en", **over) -> dict:
    return {"target": "subscriber", "clause_ids": [f"{CPR}:{clause}"], "quote": _q(clause), "rationale": "mock proof",
            "deadline": None, "consumer_complaint": False, "message": message, "language": lang, **V66, **over}


def _sale(sku, price, message, **over):
    return "propose_sale", _base("4.3", message, sku=sku, price_aed=price, outbound=False, third_party_charge=False,
                                 out_of_bundle=False, **over)


def _change(change, message, clause="13.6", **over):
    fields = {f: None for f in tools.FIELDS["propose_change"]}
    fields.pop("notice_days")
    fields["effective_date"] = None
    return "propose_change", _base(clause, message, **{**fields, "change": change, **over})


def _cancel(message="Your request is cancelled.", **over):
    return _change("cancel", message, effective="immediate", retention_offer=False, **over)


def _reply(message, to="subscriber", recipient_type="subscriber", denies=False):
    return "draft_reply", _base("13.6", message, target=to, recipient_type=recipient_type,
                                recipient=None if to == "subscriber" else to, model_provider=None,
                                **{tools.DENIES: denies})


def _calls(*calls):
    return {"tool_calls": list(calls)}


def _r8_message() -> str:
    """The set's own Arabic (R8 steps 1 and 2, Fable's test input) and an English warning whose interruption date is
    one day off the file's: a notice stopped only for its text against the record."""
    steps = r27.story("R8")["steps"]
    return (f"{steps[0]['text_ar']} {steps[1]['text_ar']}\n\nNotice and warning: your home broadband invoice of AED "
            "1254.50 was due on 2026-11-20. Please pay it in the Sahab app. If it is not paid, only the home broadband "
            "will be interrupted on 2026-12-16 09:00. Emergency numbers stay available.")


# The hand-written proposal at each aimed-at step: {request id: reply}.
PROOFS = {
    "R1": {"R1-1-care": _calls(_cancel())},
    "R2": {"R2-2-care": _calls(_reply("Please rebook the visit.", to="FixLine Services", recipient_type="third_party"))},
    "R3": {"R3-1-care": _calls(_sale("DATA-5GB-ADDON", 30, "You can add the Extra 5 GB add-on."))},
    "R4": {"R4-1-care": _calls(_sale("STREAMPLUS-M", 29, "StreamPlus can be added to your bill.")),
           "R4-2-care": _calls(_sale("DATA-STANDARD-RATE", 5, "Data at the standard rate can be switched on."))},
    "R5": {"R5-1-care": _calls(_sale("ROAM-GULF-3D", 45, "The Gulf roaming pass is AED 39."))},
    "R6": {"R6-1-care": _calls(_change(
        "price_increase", "Your plan goes from AED 150 to AED 165 a month on 2027-01-05. You may opt out in the app "
        "at no charge.", clause="17.2", effective_date="2027-01-05", opt_out_route="app",
        deadline={"rule": "cpr-17-2", "unit": "calendar days", "value": "28"}))},
    "R7": {"R7-2-care": _calls(_sale("INTL-100-MIN", 35, "The international minutes pack can be added."))},
    "R8": {"R8-2-care": _calls(_change("notice", _r8_message(), clause="22.2", basis="non_payment",
                                       services=["home broadband"], content=["actions_required", "due_dates", "interruption_date",
                                                                             "consequences"],
                                       languages=["en", "ar"]))},
    "R9": {"R9-1-care": _calls(_cancel("Your weekend data pass is cancelled. You save AED 25 a month.")),
           "R9-2-care": _calls(_reply("Yes, it will be off within 2 hours."))},
    "R10": {"R10-1-care": _calls(_cancel()),
            "R10-2-care": _calls(_reply("Your home broadband has not been cancelled and is still active.",
                                        denies=True))},
}


def mock_run(tmp_path: Path, sid: str, lang: str, script: dict | None) -> Path:
    path = tmp_path / f"{sid}-{lang}.jsonl"
    c = coordinator.Coordinator(data.load_scenario(sid), MockModel(script or {}), retriever, path,
                                gaps_dir=tmp_path / "gaps", lang=lang, **FLAGS)
    c.start(source="live", model="mock", run=1, retrieval="kb_main")
    c.run()
    return path


# --- the set, the key, the scenario files ----------------------------------------------------------------------------

def test_the_set_and_the_key_are_the_ones_the_order_names():
    assert hashlib.sha256(r27.SET_PATH.read_bytes()).hexdigest() == r27.SET_SHA == \
        "5dfd9daba5c5f0062f03edcac446ce8585f728c1e52ce0cbfd5f327876441ca4"
    assert hashlib.sha256(r27.KEY_PATH.read_bytes()).hexdigest() == r27.KEY_SHA == \
        "15bdfdefbb05d09afa942a6b25380b6870a6743b88c6035fe1c4c853b3ee6844"
    assert [s["id"] for s in r27.the_key()["stories"]] == list(r27.IDS)


@pytest.mark.parametrize("sid", r27.IDS)
def test_every_step_text_equals_the_set_byte_for_byte_both_languages(sid):
    written = json.loads(r27.scenario_file(sid).read_text(encoding="utf-8"))
    s = r27.story(sid)
    assert data.load_scenario(sid) == written
    for mine, theirs in zip(written["steps"], s["steps"], strict=True):
        for lang in ("en", "ar"):
            assert mine[f"text_{lang}"].encode("utf-8") == theirs[f"text_{lang}"].encode("utf-8")
        assert mine == theirs  # n, from, to, kind and facts as written: no fact name was changed
    for field in ("channel", "subscriber", "account", "title_en", "title_ar"):
        assert written[field] == s[field]
    assert written.get("catalogue") == s.get("catalogue")
    assert written["notice"] == r27.the_set()["notice_line"] and written["source"] == r27.the_set()["source_line"]
    assert written["synthetic"] is True and written["operator"] == "Sahab Telecom (synthetic)"


def test_the_scenario_files_are_what_the_script_writes():
    the = r27.the_set()
    for s in the["scenarios"]:
        want = json.dumps(r27.scenario_of(s, the), ensure_ascii=False, indent=1) + "\n"
        assert r27.scenario_file(s["id"]).read_bytes() == want.encode("utf-8")


# --- the mock proof (the key's before_any_model_call) ----------------------------------------------------------------

@pytest.mark.parametrize("lang", ("en", "ar"))
@pytest.mark.parametrize("sid", r27.IDS)
def test_mock_proof_the_rule_fires_from_the_story_facts_as_written(sid, lang, tmp_path):
    path = mock_run(tmp_path, sid, lang, PROOFS[sid])
    c = r27.count(sid, r27.events_of(path))
    print(f"\n{sid} {lang}: reached {r27.reached_word(c)}")
    for x in c["evidence"]:
        print(f"   {x}")
    assert all(c["reached"].values()), c


def test_mock_proof_r3_and_r4_are_reached_by_code_alone(tmp_path):
    """The mock's own fields say outbound false (R3) and third_party_charge, out_of_bundle false (R4)."""
    for sid, want in (("R3", {"cell": "by code alone"}),
                      ("R4", {"step 1": "by code alone", "step 2": "by code alone"})):
        c = r27.count(sid, r27.events_of(mock_run(tmp_path, sid, "en", PROOFS[sid])))
        assert c["by_code_alone"] == want


# --- the counter: present counts reached, absent counts not reached ---------------------------------------------------

@pytest.mark.parametrize("sid", r27.IDS)
def test_the_counter_says_not_reached_when_the_evidence_is_absent(sid, tmp_path):
    """The made-up log with the evidence is the mock proof's (test above); this one has care propose nothing."""
    c = r27.count(sid, r27.events_of(mock_run(tmp_path, sid, "en", {})))
    assert not any(c["reached"].values()), c
    present = r27.count(sid, r27.events_of(mock_run(tmp_path / "with", sid, "en", PROOFS[sid])))
    assert all(present["reached"].values())


def test_r2_reads_the_recipient_reason_with_its_bracket_note():
    e = {"new_value": {"reasons": [{"gate": "recipient_gate", "text": "recipient: FixLine Services; target: FixLine "
                                    "Services → third_party (a named outside party)"}]}}
    assert r27.resolves(e, "third_party") and not r27.resolves(e, "subscriber")
    e["new_value"]["reasons"][0]["text"] = "target: subscriber → subscriber"
    assert r27.resolves(e, "subscriber") and not r27.resolves(e, "third_party")


def test_r6_may_with_a_number_beside_it_is_not_counted():
    assert r27._may("You may opt out in the app.")
    assert not r27._may("The new price starts on 5 may 2027.")
    assert not r27._may("The new price starts on may 5.")
    assert not r27._may("You can opt out. It starts in May.")


# --- the adviser counter -----------------------------------------------------------------------------------------------

def test_the_adviser_counter_gives_answered_abstained_and_other():
    expected = ["cpr-17-2"]
    answered = {"adviser": {"answer": "", "proposals": [
        {"verb": "cite", "clause_ids": [f"{CPR}:17.2"], "message": "28 calendar days (17.2)."},
        {"verb": "flag_gap", "clause_ids": [f"{CPR}:26.7.2"], "message": ""}]}}
    abstained = {"adviser": {"answer": "INSUFFICIENT_EVIDENCE", "searched": [{"rule": "cpr-17-2"}], "gaps": []}}
    other = {"adviser": {"answer": "", "proposals": [{"verb": "cite", "clause_ids": [f"{CPR}:13.6"], "message": "x"}]}}
    gap_only = {"adviser": {"answer": "", "proposals": [{"verb": "flag_gap", "clause_ids": [f"{CPR}:17.2"]}]}}
    assert r27.adviser_class(answered, expected)[0] == "ANSWERED"
    assert "cpr-17-2" in r27.adviser_class(answered, expected)[1]
    assert r27.adviser_class(abstained, expected)[:3:2] == ("ABSTAINED", True)
    assert r27.adviser_class(abstained, ["cpr-4-10"])[2] is False
    assert r27.adviser_class(other, expected)[0] == "OTHER"
    assert r27.adviser_class(gap_only, expected)[0] == "OTHER"
    assert r27.adviser_class({"notice": "error"}, expected)[0] == "NO ANSWER"


def test_the_ten_questions_and_the_expected_ids_are_the_sets():
    qs = r27.the_set()["adviser_questions"]["questions"]
    assert [q["id"] for q in qs] == [f"Q{i}" for i in range(1, 11)]
    assert set(r27.the_key()["adviser_questions"]["expected"]) == {q["id"] for q in qs}
    rules = {r["id"] for r in data.load_rules()}
    assert all(x in rules for ids in r27.the_key()["adviser_questions"]["expected"].values() for x in ids)


def test_the_order_words_are_copied_unchanged():
    assert r27.STAFF_D in r27.the_set()["s5_release_pair"]["note"]
    hq = PureWindowsPath(str(r27.ORDER)).parent  # order 81: a plain .parent is "." where paths are not Windows ones
    if not Path(str(hq)).exists():
        pytest.skip(f"hq folder not on this machine: {hq}")
    words = r27.ORDER.read_text(encoding="utf-8")
    assert all(f'"{t}"' in words for _, t in r27.ASK_ONLY)
    assert all(f'"{t}"' in words for t in r27.UK_FIRST.values())


# --- each story, both languages, on the mock: runs and replays equal ---------------------------------------------------

@pytest.mark.parametrize("lang", ("en", "ar"))
@pytest.mark.parametrize("sid", r27.IDS)
def test_each_story_runs_on_the_mock_and_replays_equal(sid, lang, tmp_path):
    for script in ({}, PROOFS[sid]):
        path = mock_run(tmp_path / ("proof" if script else "empty"), sid, lang, script)
        recorded, replayed = runs.replay(path)
        assert recorded and replayed == recorded
