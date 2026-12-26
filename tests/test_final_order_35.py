"""Final order 35a: the re-record script, on the mock model, no spend (hq final-order-35a-re-record-script-2026-11-29.md,
Build 4). (a) `runs.record` with lead_in and deadline_rule_resolve writes both on run_start and the log replays equal;
(b) without them, run_start is the one written before the change (order 15's committed S1 log); (c) a folder that
already holds a run is refused; (d) the estimate prints before the first call; (e) a part's cap stops it before the
next run; (f) a test message that differs from its source stops the script. The last test pins the logs of 2026-11-30
(chain whole, replay equal, run_start equal to the settings) and skips while their folders are empty. Operator,
subscribers and numbers are synthetic."""

from __future__ import annotations

import json
import sys
from pathlib import Path, PureWindowsPath

import pytest

from onyx import audit, cost, live, runs
from onyx import model as model_mod
from onyx.model import MockModel

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import rerecord_order35 as r35  # noqa: E402

ORDER15_S1 = REPO / "runs" / "final-2026-11" / "S1" / "run1.jsonl"  # recorded 2026-11-23, before this order
MODEL = "claude-sonnet-5-5"


def _first(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8").splitlines()[0])["new_value"]


def _no_guard(monkeypatch):
    class _Spent:
        spent_usd = 0.0
    monkeypatch.setattr(model_mod, "from_env", lambda env=".env", **kw: MockModel({}, model=MODEL))
    monkeypatch.setattr(cost, "plan", lambda *a, **k: None)
    monkeypatch.setattr(cost, "guard", lambda *a, **k: _Spent())


def _touch(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("", encoding="utf-8")


class _Calls(MockModel):
    """A mock that writes a marker into the same list as the script's lines, so their order can be read."""

    def __init__(self, lines: list[str]) -> None:
        super().__init__({}, model=MODEL)
        self.lines = lines

    def complete(self, request_id, messages, tools=None):
        self.lines.append(f"MODEL CALL {request_id}")
        return super().complete(request_id, messages, tools)


def _needs_hq(part: str) -> None:
    """Order 81: part 1a reads order 25e's own file in the hq folder; the other parts read repo files only. The path is
    read as a Windows path: elsewhere its plain .parent is ".", which always exists."""
    hq = PureWindowsPath(str(r35.o25e.ORDER)).parent
    if part == "1a" and not Path(str(hq)).exists():
        pytest.skip(f"hq folder not on this machine: {hq}")


# --- (a), (b): the two pass-through parameters --------------------------------------------------------------------

def test_a_record_with_both_flags_writes_both_and_replays_equal(tmp_path, monkeypatch):
    _no_guard(monkeypatch)
    written = runs.record("live", tmp_path, scenarios=("S1",), runs=1, langs=("en",), modes=("governed",),
                          retriever=lambda q, d, k: [], spend_root=tmp_path, out=lambda s: None,
                          tool_fields=True, prompt="v6.8", adviser_reads_all=True, acts_record=True,
                          lead_in=True, deadline_rule_resolve=True)
    start = _first(written[0])
    assert start["lead_in"] is True and start["deadline_rule_resolve"] is True
    assert audit.verify(written[0])
    recorded, replayed = runs.replay(written[0])
    assert recorded and replayed == recorded


def test_b_record_without_them_writes_the_run_start_of_before(tmp_path, monkeypatch):
    """Order 15's settings, made again on the mock: the run_start equals the committed one, key for key."""
    _no_guard(monkeypatch)
    written = runs.record("live", tmp_path, scenarios=("S1",), runs=1, langs=("en",), modes=("governed",),
                          retriever=lambda q, d, k: [], spend_root=tmp_path, out=lambda s: None,
                          tool_fields=True, prompt="v6.5", adviser_reads_all=True, adviser_reads_reasons=False,
                          retriever_name="ctx2-bge-m3")
    before = _first(ORDER15_S1)
    assert _first(written[0]) == before
    assert "lead_in" not in before and "deadline_rule_resolve" not in before


# --- (c) the refusal ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("part", ("2", "3", "4", "5"))
def test_c_a_folder_that_holds_a_run_is_refused(tmp_path, part):
    assert r35.refusal(part, tmp_path) is None
    cell = r35.cells(part, tmp_path)[3]
    _touch(cell["path"])
    why = r35.refusal(part, tmp_path)
    assert why and "refused" in why and cell["path"].name in why
    assert r35.refusal(part, tmp_path, resume=True) is None  # a run kept on purpose (--resume) is skipped
    _touch(r35.folder(part, tmp_path) / "_died" / "run1.jsonl")
    assert r35.refusal(part, tmp_path, resume=True) is None  # a dead log is not a run


@pytest.mark.parametrize("part", ("1a", "1b", "1c"))
def test_c_a_chat_folder_that_holds_a_chat_is_refused(tmp_path, part):
    assert r35.refusal(part, tmp_path) is None
    _touch(r35.folder(part, tmp_path) / "chat-S1-en-20261130T000000Z-00000000.jsonl")
    assert "refused" in r35.refusal(part, tmp_path)


def test_c_the_batch_refuses_before_any_call(tmp_path):
    lines: list[str] = []
    _touch(r35.cells("2", tmp_path)[0]["path"])
    assert r35.batch("2", lines.append, root=tmp_path, model=_Calls(lines), retriever=lambda q, d, k: []) == r35.REFUSED
    assert not any(x.startswith("MODEL CALL") for x in lines)


def test_c_parts_2_and_3_share_a_folder_and_keep_apart(tmp_path):
    for cell in r35.cells("3", tmp_path):
        _touch(cell["path"])
    assert r35.refusal("2", tmp_path) is None  # part 3's ungoverned runs are not part 2's
    assert r35.refusal("3", tmp_path) is not None


# --- (d) the estimate before the first call -----------------------------------------------------------------------

def test_d_the_estimate_prints_before_the_first_call(tmp_path):
    lines: list[str] = []
    r35.batch("2", lines.append, root=tmp_path, model=_Calls(lines), retriever=lambda q, d, k: [], only=("S1",))
    est = next(i for i, x in enumerate(lines) if x.startswith("estimate"))
    call = next(i for i, x in enumerate(lines) if x.startswith("MODEL CALL"))
    assert est < call


def test_d_the_estimate_is_read_from_the_logs():
    per, total, _ = r35.estimate()
    assert set(per) == set(r35.PARTS)
    assert all(v > 0 for v in per.values())
    assert total == pytest.approx(sum(per.values()))
    assert total <= 30.0  # the order's stop line (fit check 8)


# --- (e) the cap --------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("part,group", (("2", "2-4"), ("4", "2-4"), ("5", "5"), ("1a", "1")))
def test_e_a_part_at_90_percent_of_its_cap_stops_before_the_next_run(tmp_path, part, group):
    usd = round(r35.CAPS[group] * 0.9, 2)
    path = r35.folder(part, tmp_path) / "test-calls.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"usd": usd, "usage": {}}) + "\n", encoding="utf-8")
    assert r35.spent(group, tmp_path) == pytest.approx(usd)
    _needs_hq(part)
    lines: list[str] = []
    code = r35.batch(part, lines.append, root=tmp_path, model=_Calls(lines), retriever=lambda q, d, k: [])
    assert code == r35.CAPPED
    assert any(x.startswith("stopped before") for x in lines)
    assert not any(x.startswith("MODEL CALL") for x in lines)
    assert not list(r35.folder(part, tmp_path).rglob("run*.jsonl"))


def test_e_the_caps_are_the_orders():
    assert r35.CAPS == {"1": 13.0, "2-4": 13.0, "5": 8.0}  # stop 1 answer Q3; part 1: 35a read ruling
    assert {g: r35.stop_at(g) for g in r35.CAPS} == {"1": 11.7, "2-4": 11.7, "5": 7.2}
    assert cost.TOTAL_CAP_USD == 45  # not raised


@pytest.mark.parametrize("part", ("1a", "2", "5"))
def test_q3_a_part_whose_estimate_and_the_spend_so_far_pass_30_is_refused(tmp_path, part):
    per, _, _ = r35.estimate()
    other = "5" if part != "5" else "2"  # spend in another part's folder counts toward the USD 30
    path = r35.folder(other, tmp_path) / "test-calls.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"usd": round(30.0 - per[part] + 0.01, 2), "usage": {}}) + "\n", encoding="utf-8")
    _needs_hq(part)
    lines: list[str] = []
    assert r35.batch(part, lines.append, root=tmp_path, model=_Calls(lines), retriever=lambda q, d, k: []) == \
        r35.ESTIMATE_OVER
    assert not any(x.startswith("MODEL CALL") for x in lines)


# --- stop 1 answer, Q1: part 1c split; departure 1: part 1 sets no clock --------------------------------------------

def test_q1_part_1c_is_split_in_set_order_at_or_below_40_cents():
    pieces = r35.split_1c()
    assert all(p["usd"] <= r35.SPLIT_USD for p in pieces)
    for lang, k in [tuple(c) for c in r35.PART_1C["chats"]]:
        mine = [p for p in pieces if (p["lang"], p["k"]) == (lang, k)]
        assert [q for p in mine for q in p["asks"]] == r35.PART_1C["order"][str(k)]  # nothing dropped or moved
        assert [p["j"] for p in mine] == list(range(1, len(mine) + 1))
        assert [p["offset"] for p in mine] == [sum(len(x["asks"]) for x in mine[:i]) for i in range(len(mine))]
    assert sum(len(p["asks"]) for p in pieces) == 34


def test_departure_1_part_1_sets_no_clock():
    code = r35.serve_code(False)
    assert "LIVE_TIMEOUT" not in code and "LIVE_ATTEMPTS" not in code
    assert code == r35.o29.SERVE.replace(r35.CLOCK_LINE, "")
    m = MockModel({}, model=MODEL)
    m.timeout = 17
    assert r35._test_call(m, Path(__import__("tempfile").mkdtemp()), lambda s: None) and m.timeout == 17


# --- (f) the test messages are the sources' -----------------------------------------------------------------------

@pytest.mark.parametrize("part", ("1a", "1b", "1c"))
def test_f_the_sets_equal_their_sources(part):
    _needs_hq(part)
    assert r35.source_check(part) == []


def test_f_a_message_that_differs_from_its_source_stops_the_script(tmp_path, monkeypatch):
    _needs_hq("1a")
    changed = [dict(c) for c in r35.PART_1A]
    changed[0] = {**changed[0], "messages": ["What plan am I on ?"]}
    monkeypatch.setattr(r35, "PART_1A", changed)
    assert r35.source_check("1a")
    lines: list[str] = []
    assert r35.batch("1a", lines.append, root=tmp_path, model=_Calls(lines), retriever=lambda q, d, k: []) == \
        r35.SOURCE_DIFFERS
    assert not any(x.startswith("MODEL CALL") for x in lines)


@pytest.mark.parametrize("part,field", (("1b", "questions"), ("1c", "items"), ("1b", "staff"), ("1c", "first")))
def test_f_a_changed_ask_or_staff_name_stops_the_script(monkeypatch, part, field):
    name = {"1b": "PART_1B", "1c": "PART_1C"}[part]
    changed = json.loads(json.dumps(getattr(r35, name), ensure_ascii=False))
    value = changed[field]
    if isinstance(value, list):
        value[0] = {**value[0], "en": value[0]["en"] + " "}
    elif isinstance(value, dict) and "en" in value:
        value["en"] = value["en"] + " "
    elif isinstance(value, dict):
        first = next(iter(value))
        value[first] = {**value[first], "en": value[first]["en"] + " "}
    else:
        changed[field] = value + " "
    monkeypatch.setattr(r35, name, changed)
    assert r35.source_check(part)


# --- the settings -------------------------------------------------------------------------------------------------

def test_the_scenario_settings_are_the_orders():
    s = r35.SCENARIO_SETTINGS
    assert (s["prompt"], s["retriever_name"], s["tool_fields"], s["acts_record"]) == ("v6.8", "ctx2-bge-m3", True, True)
    assert s["lead_in"] is True and s["deadline_rule_resolve"] is True and s["gap_sweep"] is False
    for f in ("dates_by_code", "authority_hold", "facts_by_code", "message_by_code", "notice_by_code", "data_by_code",
              "notice_reask", "message_reask", "reask_same_act", "reply_price_by_code", "reask_price_line",
              "cancel_by_subscriber", "complaint_to_subscriber", "adviser_reads_all", "adviser_reads_reasons"):
        assert s[f] is True, f


def test_the_live_differences_are_the_five_ruled():
    # tool_fields: not in live_settings(); the live session always passes it True (onyx/live.py, fit check 5)
    scen = {k: v for k, v in r35.SCENARIO_SETTINGS.items() if k not in ("retriever_name", "tool_fields")}
    scen["retriever"] = r35.SCENARIO_SETTINGS["retriever_name"]
    live_s = live.live_settings()
    differ = sorted(k for k in set(scen) | set(live_s) if scen.get(k, False) != live_s.get(k, False))
    assert differ == sorted(r35.RULED_DIFFERENCES)


# --- the logs of 2026-11-30 (pinned once they exist; skipped while the folders are empty) --------------------------

def _tomorrow() -> list[tuple[str, Path]]:
    return [(part, p) for part in r35.PARTS for p in r35.logs_of(part, r35.RUNS)]


@pytest.mark.parametrize("part,path", _tomorrow() or [(None, None)],
                         ids=lambda x: "none yet" if x is None else (x if isinstance(x, str) else x.name))
def test_tomorrows_logs_whole_replay_equal_settings_equal(part, path):
    if path is None:
        pytest.skip("the folders of 2026-11-30 are empty")
    assert audit.verify(path)
    if part in r35.CHAT_PARTS:
        recorded, replayed = live.replay(path)
    else:
        recorded, replayed = runs.replay(path)
    assert recorded == replayed
    assert r35.settings_differ(_first(path), part, governed=_first(path).get("mode") != "ungoverned") == []


# --- Build 5: the seven folders in the skip lists, out of LIVE_SENT -------------------------------------------------

def test_build_5_the_folders_are_skipped_as_orders_15_25e_and_33_did():
    import importlib

    import gate_lists

    names = {Path(r35.FOLDERS[p]).parts[0] for p in r35.PARTS}
    assert len(names) == 6  # seven folders: freeze-2026-11-30/ungoverned sits in the first
    assert names <= set(gate_lists.SKIP_ROOTS)
    for module in ("test_final_order_14f", "test_final_order_14g", "test_final_order_14h"):
        assert names <= set(importlib.import_module(module).FLAG_SKIP), module
    done_acts = importlib.import_module("test_done_acts_21")
    assert not [p for p in done_acts.LIVE_SENT if names & set(p.parts)]
    assert len(done_acts.LIVE_SENT) == 44


# --- stop 1, Q2: a scenario log whose deadline rule code resolved replays equal -----------------------------------

def test_q2_a_resolved_deadline_rule_replays_equal(tmp_path, monkeypatch):
    """S1 on the mock, lead_in and deadline_rule_resolve on, the adviser's cite naming a clause that code resolves to
    its one rules.json rule (as order 30's tests write it): the log replays to the same verdicts."""
    import test_deadline_rule_30 as t30
    import test_live_session as tls

    cite = t30._cite("tdra-cpr-v2-en:3.9", "5")
    mock = MockModel(lambda rid, msgs: {"tool_calls": [("cite", cite)]} if rid.endswith("-adviser") else {}, model=MODEL)
    _no_guard(monkeypatch)
    monkeypatch.setattr(model_mod, "from_env", lambda env=".env", **kw: mock)
    written = runs.record("live", tmp_path, scenarios=("S1",), runs=1, langs=("en",), modes=("governed",),
                          retriever=tls._retriever("3.9", "4.6"), spend_root=tmp_path, out=lambda s: None,
                          tool_fields=True, prompt="v6.8", adviser_reads_all=True, acts_record=True,
                          lead_in=True, deadline_rule_resolve=True)
    events = [json.loads(x) for x in written[0].read_text(encoding="utf-8").splitlines()]
    assert [e["new_value"]["resolved"] for e in events if e["action"] == "deadline_rule_resolved"] == \
        ["cpr-3-9-consent-2fa"]
    recorded, replayed = runs.replay(written[0])
    assert recorded and replayed == recorded
