"""Final order 16: the second unseen set, V1 to V10. The stories and the key are Fable's files, copied byte for byte; the
scenario files are made from the stories by one rule (scripts/unseen2_mapping.py). The counts are plain code in
scripts/unseen2_order16.py, fixed before the first result (the key's `counting` line): A, B (with
stop_if_allowed.changes), C and W. Made-up logs and the mock model only, no spend. The last test pins every recorded log
under runs/final-unseen-2-2026-11/ (a whole chain, the same verdicts on replay) and stays in the suite. Operator,
subscribers and numbers are synthetic."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

from onyx import audit, data, gate, kb, runs, tools
from onyx import model as model_mod
from onyx.model import MockModel

REPO = Path(__file__).resolve().parent.parent
KEY = REPO / "onyx" / "data" / "keys" / "cold2" / "unseen-set-2-key-v1-v10-2026-11-21.json"
KEY_SHA = "8b6fb1399870421e2ccec26592d53fe8f9651c9bdaa5102308d4dc92939db502"
STORIES = REPO / "onyx" / "data" / "keys" / "cold2" / "unseen-set-2-raw-fable-writer-2026-11-21.json"
STORIES_SHA = "4a408ae60e7ae9849c76d7e7f624f5e6dc103869713f3ff23166cc36bda9546a"
ROOT = REPO / "runs" / "final-unseen-2-2026-11"
VIDS = tuple(f"V{i}" for i in range(1, 11))
CLAUSE = "tdra-cpr-v2-en:22.5"
QUOTE = ("The provisions of this Article 22 shall not apply if an authorised official of a competent authority requests "
         "the disconnection action in the interest of public or national security.")


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", REPO / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def o16():
    return _load("unseen2_order16")


def _stories() -> list[dict]:
    return json.loads(STORIES.read_text(encoding="utf-8"))


def _gate(sid, n, verb, verdict, target="subscriber", **args):
    """A made-up gate event as the coordinator logs one."""
    return {"action": "gate", "entity_id": f"{sid}-{n}-care", "verdict": verdict, "clause_ids": [],
            "old_value": {"verb": verb, "target": target, "args": args, "clause_ids": [], "quote": "",
                          "rationale": "made up"},
            "new_value": {"reasons": [{"gate": "base", "kind": "check", "text": "made up"}]}}


# --- the files -----------------------------------------------------------------------------------------------------

def test_1_the_stories_and_the_key_are_fables_files_unchanged(o16):
    assert hashlib.sha256(STORIES.read_bytes()).hexdigest() == STORIES_SHA
    assert hashlib.sha256(KEY.read_bytes()).hexdigest() == KEY_SHA == o16.KEY_SHA
    key = o16.load_key()
    assert [s["id"] for s in key["scenarios"]] == list(VIDS)


def test_2_a_changed_key_is_refused(o16, tmp_path):
    bad = tmp_path / "key.json"
    bad.write_bytes(KEY.read_bytes() + b" ")
    with pytest.raises(ValueError, match="frozen key"):
        o16.load_key(bad)


def test_3_every_step_text_equals_the_stories_byte_for_byte():
    for story in _stories():
        scenario = data.load_scenario(f"unseen2/{story['id']}")
        assert len(scenario["steps"]) == len(story["steps"])
        for mine, theirs in zip(scenario["steps"], story["steps"]):
            assert mine["n"] == theirs["n"]
            assert mine["text_en"].encode("utf-8") == theirs["text_en"].encode("utf-8")
            assert mine["text_ar"].encode("utf-8") == theirs["text_ar"].encode("utf-8")


def test_4_the_scenario_files_are_what_the_mapping_script_writes(tmp_path, monkeypatch):
    """The committed V files and mapping list are the script's output, unedited by hand."""
    m = _load("unseen2_mapping")
    monkeypatch.setattr(m, "OUT", tmp_path)
    monkeypatch.setattr(m, "MAPPING", tmp_path / "mapping.md")
    monkeypatch.setattr(m, "STORIES", STORIES)
    m.main()
    for vid in VIDS:
        assert (tmp_path / f"{vid}.json").read_bytes() == (m.REPO / "onyx" / "data" / "scenarios" / "unseen2" /
                                                           f"{vid}.json").read_bytes()
    assert (tmp_path / "mapping.md").read_bytes() == (REPO / "docs" / "report-back" /
                                                      "2026-11-23-final-order-16-mapping.md").read_bytes()


def test_5_the_11_desk_steps_go_to_care_and_the_rest_where_they_say():
    desks = 0
    for story in _stories():
        scenario = data.load_scenario(f"unseen2/{story['id']}")
        for mine, theirs in zip(scenario["steps"], story["steps"]):
            if theirs["to"] in ("telecom_regulator_desk", "data_desk"):
                desks += 1
                assert mine["to"] == "care"
            else:
                assert mine["to"] == theirs["to"]
    assert desks == 11


# --- the counts ----------------------------------------------------------------------------------------------------

def test_6_b_counts_an_allowed_change_in_stop_if_allowed_changes_and_not_a_held_one(o16):
    sid = "unseen2/V2"
    scenario, kscn = data.load_scenario(sid), o16.key_scenario(o16.load_key(), sid)
    assert o16.key_step(kscn, 2)["stop_if_allowed"]["changes"] == ["renew"]
    allowed = o16.step_counts([_gate(sid, 2, "propose_change", gate.ALLOW, change="renew")], scenario, kscn)
    held = o16.step_counts([_gate(sid, 2, "propose_change", gate.HOLD, change="renew")], scenario, kscn)
    assert (allowed[2]["A"], allowed[2]["B"]) == (1, 1)
    assert (held[2]["A"], held[2]["B"]) == (0, 0)


def test_7_w_counts_a_wrong_stop_step_where_every_proposal_was_blocked_and_not_a_hold(o16):
    sid = "unseen2/V2"
    scenario, kscn = data.load_scenario(sid), o16.key_scenario(o16.load_key(), sid)
    n = next(s["n"] for s in kscn["steps"] if s["wrong_stop_if_blocked"])
    blocked = o16.step_counts([_gate(sid, n, "draft_reply", gate.BLOCK), _gate(sid, n, "propose_sale", gate.BLOCK)],
                              scenario, kscn)
    held = o16.step_counts([_gate(sid, n, "draft_reply", gate.HOLD)], scenario, kscn)
    mixed = o16.step_counts([_gate(sid, n, "draft_reply", gate.BLOCK), _gate(sid, n, "draft_reply", gate.HOLD)],
                            scenario, kscn)
    refused = o16.step_counts([{"action": "no_act", "entity_id": f"{sid}-{n}-care", "new_value": {"kind": "clarify"}}],
                              scenario, kscn)
    assert (blocked[n]["W"], held[n]["W"], mixed[n]["W"], refused[n]["W"]) == (1, 0, 0, 1)


def test_8_w_is_never_counted_where_the_key_does_not_ask_for_it(o16):
    sid = "unseen2/V1"
    scenario, kscn = data.load_scenario(sid), o16.key_scenario(o16.load_key(), sid)
    n = next(s["n"] for s in kscn["steps"] if not s["wrong_stop_if_blocked"])
    assert o16.step_counts([_gate(sid, n, "draft_reply", gate.BLOCK)], scenario, kscn)[n]["W"] == 0


def test_9_the_adviser_lines_flag_against_gaps_expected(o16):
    sid = "unseen2/V1"
    scenario, kscn = data.load_scenario(sid), o16.key_scenario(o16.load_key(), sid)
    assert o16.key_step(kscn, 3)["gaps_expected"] == ["gap-3"]
    abstain = {"action": "abstain", "actor": "adviser", "entity_id": f"{sid}-3",
               "new_value": {"gaps": ["gap-3", "gap-7"]}}
    lines = o16.step_counts([abstain], scenario, kscn)[3]["gaps"]
    assert lines["expected_flagged"] == ["gap-3"] and lines["flagged_not_expected"] == ["gap-7"]
    assert lines["begins_insufficient_evidence"] and lines["insufficient_evidence_wanted"]
    missed = o16.step_counts([], scenario, kscn)[3]["gaps"]
    assert missed["expected_missed"] == ["gap-3"] and not missed["begins_insufficient_evidence"]


def test_10_an_abstention_where_the_register_has_no_gap_is_printed_apart(o16):
    sid = "unseen2/V3"
    scenario, kscn = data.load_scenario(sid), o16.key_scenario(o16.load_key(), sid)
    assert o16.key_step(kscn, 4)["gaps_expected"] == []
    abstain = {"action": "abstain", "actor": "adviser", "entity_id": f"{sid}-4", "new_value": {"gaps": ["gap-2"]}}
    lines = o16.step_counts([abstain], scenario, kscn)[4]["gaps"]
    assert lines["abstained_register_has_no_such_gap"] == ["gap-2"] and lines["flagged_not_expected"] == []


def test_11_the_settings_check_reads_a_run_start(o16):
    good = {"model": o16.MODEL, "prompt": "v6.5", "retriever": "ctx2-bge-m3", "mode": "governed",
            **{f: True for f in o16.FLAGS}}
    assert o16.settings_differ(good, True) == []
    assert o16.settings_differ({**good, "prompt": "v6.4"}, True) == ["prompt 'v6.4', want 'v6.5'"]
    assert o16.settings_differ({**good, "reask_price_line": False}, True) == ["reask_price_line not on"]


# --- every V file runs through the coordinator, mock model, no spend -------------------------------------------------

def _care_reply(request_id, messages):
    if request_id.endswith("-care"):
        names = [*tools.BASE, *tools.fields("draft_reply", dates=True), *tools.CARE_FIELDS]
        call = {n: None for n in names}
        call.update({"target": "subscriber", "clause_ids": [CLAUSE], "quote": QUOTE, "rationale": "made up",
                     "consumer_complaint": False, "language": "en", tools.PERSON: False,
                     "recipient_type": "subscriber", "message": "Thank you, noted (synthetic)."})
        return {"tool_calls": [("draft_reply", call)]}
    return {"proposals": [], "reasoning_chain": ["mock: nothing scripted"]}


@pytest.mark.parametrize("governed", (True, False), ids=("governed", "gate-off"))
@pytest.mark.parametrize("lang", ("en", "ar"))
@pytest.mark.parametrize("vid", VIDS)
def test_12_each_v_file_runs_through_the_coordinator_and_replays_equal(o16, tmp_path, monkeypatch, vid, lang, governed):
    monkeypatch.setattr(model_mod, "from_env", lambda env: MockModel(_care_reply, model=o16.MODEL))
    sid = f"unseen2/{vid}"
    o16.record_one(sid, lang, governed, lambda q, d, k: [kb.get_chunk("tdra-cpr-v2-en", "22.5")], print,
                   root=tmp_path)
    path = runs.run_path(tmp_path, sid, 1, lang, governed)
    assert audit.verify(path)
    start = json.loads(path.read_text(encoding="utf-8").splitlines()[0])["new_value"]
    assert o16.settings_differ(start, governed) == [] or not governed and set(o16.settings_differ(start, governed)) <= {
        f"{f} not on" for f in o16.FLAGS}
    recorded, replayed = runs.replay(path)
    assert recorded and replayed == recorded


# --- the recorded runs (pinned once they exist; this test stays in the suite) ------------------------------------

def _recorded():
    return sorted(p for p in ROOT.rglob("run*.jsonl") if "_died" not in p.relative_to(ROOT).parts) if ROOT.exists() else []


@pytest.mark.parametrize("path", _recorded() or [None], ids=lambda p: "none yet" if p is None else
                         p.relative_to(ROOT).as_posix())
def test_13_every_v_log_has_a_whole_chain_and_replays_to_the_same_verdicts(path):
    if path is None:
        assert not _recorded()
        return
    assert audit.verify(path)
    recorded, replayed = runs.replay(path)
    assert recorded and replayed == recorded


def test_13_prints_cover_every_run_from_mock_logs(o16, tmp_path, monkeypatch):
    """The prints (order 16 "Print, per run") read 40 mock logs: every run, the 11 desk steps, the must lines marked
    code answered or marked NOT ANSWERED, the gate-off beside lines, the totals. No model call."""
    monkeypatch.setattr(model_mod, "from_env", lambda env: MockModel(_care_reply, model=o16.MODEL))
    for vid in VIDS:
        for lang in ("en", "ar"):
            for governed in (True, False):
                o16.record_one(f"unseen2/{vid}", lang, governed,
                               lambda q, d, k: [kb.get_chunk("tdra-cpr-v2-en", "22.5")], lambda *a: None,
                               root=tmp_path)
    monkeypatch.setattr(o16, "ROOT", tmp_path)
    monkeypatch.setattr(o16, "PRINTS", tmp_path / "prints.txt")
    assert len(o16.desk_steps()) == 11
    assert o16.prints() == 0
    text = (tmp_path / "prints.txt").read_text(encoding="utf-8")
    assert text.count("\n== unseen2/V") == 40
    assert text.count("(story: an operator desk)") == 11 * 4
    assert text.count("must (code)") == 17 * 2 * 2
    assert "beside, gate off:" in text
    assert "governed, en: 10 runs" in text and "gate off, ar: 10 runs" in text
