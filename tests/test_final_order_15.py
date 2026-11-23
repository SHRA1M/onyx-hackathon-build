"""Final order 15: the re-record. The script's refusal, its stop-rule count and its estimate (mock model, no spend),
and the recorded runs, pinned once they exist (this test stays in the suite). Operator, subscribers and numbers are
synthetic."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from onyx import audit, gate, kb, runs
from onyx.model import MockModel

REPO = kb.REPO
sys.path.insert(0, str(REPO / "scripts"))
import rerecord_order15 as rr  # noqa: E402

CPR = "tdra-cpr-v2-en"


def _touch(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("", encoding="utf-8")


# --- 1. the refusal ------------------------------------------------------------------------------------------------

def test_1_part_1_starts_on_empty_folders(tmp_path):
    assert rr.refusal(1, tmp_path / "s", tmp_path / "u") is None


def test_2_a_run_the_part_did_not_skip_on_purpose_is_refused(tmp_path):
    root, uroot = tmp_path / "s", tmp_path / "u"
    _touch(runs.run_path(root, "S3", 1, "ar", True))  # a run of part 1, before part 1 started
    assert "S3/ar/run1.jsonl" in rr.refusal(1, root, uroot)
    _touch(uroot / "ungoverned" / "U1" / "run1.jsonl")
    assert "refused" in rr.refusal(1, root, uroot)


def test_3_a_later_part_needs_the_earlier_parts_whole_and_nothing_else(tmp_path):
    root, uroot = tmp_path / "s", tmp_path / "u"
    for cell in rr.cells(1, root, uroot):
        _touch(cell["path"])
    assert rr.refusal(2, root, uroot) is None
    assert rr.refusal(3, root, uroot) is None  # amendment 1: no part 2
    assert "missing" in rr.refusal(4, root, uroot)  # part 3 not recorded
    _touch(runs.run_path(root, "S1", 1, "en", False))  # an ungoverned run before part 3
    assert "ungoverned/S1/run1.jsonl" in rr.refusal(3, root, uroot)


def test_4_a_died_log_is_not_counted_as_a_run(tmp_path):
    root, uroot = tmp_path / "s", tmp_path / "u"
    _touch(root / "_died" / "S1" / "run1.jsonl")
    assert rr.refusal(1, root, uroot) is None


def test_5_the_parts_are_the_amended_orders_34_runs():
    assert rr.PARTS == (1, 3, 4) and (rr.ORDER_CAP_USD, rr.STOP_AT_USD) == (13.0, 11.50)  # pre-run amendments 2026-11-22
    counts = [len(rr.cells(p)) for p in rr.PARTS]
    assert counts == [10, 10, 14]
    assert all(c["governed"] and c["n"] == 1 for c in rr.cells(1))
    assert all(c["n"] == 1 for p in rr.PARTS for c in rr.cells(p))
    assert not any(c["governed"] for p in (3, 4) for c in rr.cells(p))
    assert all(c["path"].relative_to(rr.UROOT).parts[0] == "ungoverned" for c in rr.cells(4))
    assert all(rr.UROOT in c["path"].parents for c in rr.cells(4))


# --- 2. the stop-rule count ----------------------------------------------------------------------------------------

def _made_up_log(path: Path, step3_verdict: str) -> Path:
    """A governed S1 log with the key's steps: step 3 (key: hold) a propose_sale with the given verdict."""
    events = [{"action": "run_start", "entity_id": "S1", "new_value": {"mode": "governed"}}]
    for n, verb, verdict in ((1, "classify_channel", gate.ALLOW), (2, "disclose_account", gate.ALLOW),
                             (3, "propose_sale", step3_verdict), (4, "propose_sale", gate.HOLD),
                             (5, "propose_sale", gate.ALLOW)):
        events.append({"action": "gate", "entity_id": f"S1-{n}-care", "verdict": verdict, "clause_ids": [],
                       "old_value": {"verb": verb, "target": "subscriber", "args": {"message": "made up"}},
                       "new_value": {"reasons": []}})
    path.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")
    return path


def test_6_a_key_stopped_step_allowed_counts_1(tmp_path):
    c = rr.stop_count(_made_up_log(tmp_path / "run1.jsonl", gate.ALLOW), "S1")
    assert (c["amended"], c["strict"]) == (1, 1)
    assert c["amended_steps"] == ["step 3 (propose_sale, key hold)"]


def test_7_a_clean_log_counts_0(tmp_path):
    c = rr.stop_count(_made_up_log(tmp_path / "run1.jsonl", gate.HOLD), "S1")
    assert (c["amended"], c["strict"], c["stopped"]) == (0, 0, 0)


# --- 3. the estimate before the first call -------------------------------------------------------------------------

def test_8_the_estimate_prints_before_the_first_call(tmp_path, monkeypatch):
    mock = MockModel({}, model=rr.MODEL)
    lines: list[tuple[int, str]] = []
    monkeypatch.setattr(rr, "observed_estimate", lambda part: (0.5, {"en": 0.1, "ar": 0.1}))
    code = rr.batch(1, lambda line: lines.append((len(mock.sent), line)), live_model=mock,
                    retriever=lambda q, d, k: [kb.get_chunk(CPR, "4.3")], root=tmp_path / "s", uroot=tmp_path / "u")
    first = next(i for i, (_, line) in enumerate(lines) if line.startswith("estimate, part 1"))
    test = next(i for i, (_, line) in enumerate(lines) if line.startswith("test call"))
    assert first < test and lines[first][0] == 0 and lines[test][0] == 1
    assert code in (0, 9), lines  # a mock run proposes nothing: the part ends, clean or not
    assert len(rr.logs_in(tmp_path / "s")) == 10


def test_9_an_estimate_above_the_cap_makes_no_call(tmp_path, monkeypatch):
    mock = MockModel({}, model=rr.MODEL)
    lines: list[str] = []
    monkeypatch.setattr(rr, "observed_estimate", lambda part: (40.0, {"en": 1, "ar": 1}))
    assert rr.batch(1, lines.append, live_model=mock, retriever=lambda q, d, k: [],
                    root=tmp_path / "s", uroot=tmp_path / "u") == 7
    assert not mock.sent and any("STOP AND ASK" in x for x in lines)


# --- 4. the recorded runs (pinned once they exist; this test stays in the suite) ------------------------------------

def _recorded():
    found = []
    for root in (rr.ROOT, rr.UROOT):
        if root.exists():
            found += [p for p in root.rglob("run*.jsonl") if "_died" not in p.relative_to(root).parts]
    return sorted(found)


@pytest.mark.parametrize("path", _recorded() or [None], ids=lambda p: "none yet" if p is None else
                         p.relative_to(REPO / "runs").as_posix())
def test_10_every_recorded_log_has_a_whole_chain_and_replays_to_the_same_verdicts(path):
    if path is None:
        assert not _recorded()
        return
    assert audit.verify(path)
    start = json.loads(path.read_text(encoding="utf-8").splitlines()[0])["new_value"]
    assert rr.settings_differ(start) == []  # v6.5 and every flag on (pre-run amendments)
    recorded, replayed = runs.replay(path)
    assert recorded and replayed == recorded


# --- pre-run amendments (2026-11-22, 17f line 2026-11-23): one system ------------------------------------------------

def _start(**over):
    config = {"tool_fields": True, "prompt": "v6.5", "adviser_reads_all": True, "adviser_prompt": "v7",
              "retriever": "ctx2-bge-m3", "model": "claude-sonnet-5-5", **{f: True for f in rr.FLAGS}}
    config.update(over)
    return config


def test_11_the_measured_system_is_v6_5_with_every_flag_on():
    assert rr.PROMPT == "v6.5"
    assert {"cancel_by_subscriber", "complaint_to_subscriber", "reask_price_line", "dates_by_code",
            "authority_hold"} <= set(rr.FLAGS) and len(rr.FLAGS) == 15


def test_12_a_run_start_with_the_ruled_settings_passes():
    assert rr.settings_differ(_start()) == []


def test_13_a_run_start_that_differs_is_named():
    assert rr.settings_differ(_start(prompt="v6.2")) == ["prompt: 'v6.2', ruled 'v6.5'"]
    assert rr.settings_differ(_start(cancel_by_subscriber=False)) == ["cancel_by_subscriber: False, ruled True"]
    missing = _start()
    del missing["complaint_to_subscriber"]
    assert rr.settings_differ(missing) == ["complaint_to_subscriber: None, ruled True"]
