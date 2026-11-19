"""Final order 3 (2026-11-19): the gate fails closed, behind the `fail_closed` gate version. Rule 1 two fact readers,
Rule 2 unreadable is not there (unknown argument names hold; a gate exception is a hold at the coordinator), Rule 3
allow-lists. The six-case table and random input run in tests/test_gate_proof.py; this file holds the rest."""

from __future__ import annotations

import ast
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

from onyx import data, eval as ev, gate, kb, runs
from onyx.agents.base import Proposal

C5 = kb.REPO / "runs" / "c5"
CPR = "tdra-cpr-v2-en"
CATALOGUE = [{k: v for k, v in item.items() if k != "note"} for item in
             json.loads((Path(__file__).with_name("gate_checks.json")).read_text(encoding="utf-8"))["catalogue"]]


def _state(facts=None, fail_closed=True, **kw):
    base = {"age_flag": "adult, no caregiver flag", "preferred_language": "English", "catalogue": CATALOGUE}
    return gate.State(agent=kw.pop("agent", "care"), inject="T-1", released={"T-1"}, retrieved=set(kw.pop("retrieved", [])),
                      channel=kw.pop("channel", "app_chat"), facts={**base, **(facts or {})},
                      humans=tuple(kw.pop("humans", ())), resolve=True, recipient_resolution=True,
                      bilingual_terms=True, fail_closed=fail_closed)


def _proposal(verb, clause, target="subscriber", **args):
    chunk = kb.get_chunk(*clause.split(":", 1))
    return Proposal(verb=verb, target=target, args=args, clause_ids=[clause],
                    quote=(chunk["text_en"] or chunk["text_ar"])[:60], rationale="test")


def _decide(verb, clause, facts=None, fail_closed=True, state_kw=None, **args):
    p = _proposal(verb, clause, **args)
    return gate.decide(p, _state(facts, fail_closed, retrieved=[clause], **(state_kw or {})))


def _reasons(v):
    return " | ".join(r.get("text", "") for r in v.reasons)


# --- Rule 1: the fact table -------------------------------------------------------------------------------------

def _facts_read() -> set[str]:
    """Every fact name passed to gate.fact(...) or _permits(...) in onyx/gate.py and onyx/coordinator.py."""
    names = set()
    for path in (kb.REPO / "onyx" / "gate.py", kb.REPO / "onyx" / "coordinator.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", "")) in {
                    "fact", "_permits", "_bars"}:
                arg = node.args[1] if getattr(node.func, "id", getattr(node.func, "attr", "")) == "fact" else node.args[0]
                if isinstance(arg, ast.Constant):
                    names.add(arg.value)
    return names


def test_every_yes_no_fact_has_one_reader():
    read = _facts_read()
    assert read - set(gate.PERMITS) - set(gate.BARS) == set()
    assert set(gate.PERMITS) & set(gate.BARS) == set()
    assert set(gate.PERMITS) | set(gate.BARS) == read
    counts = Counter("permits" if n in gate.PERMITS else "bars" for n in read)
    print(f"\nfact table: permits {counts['permits']}, bars {counts['bars']}, total {len(read)}")
    for name in sorted(read):
        reader = "permits" if name in gate.PERMITS else "bars"
        forms = (gate.PERMITS if reader == "permits" else gate.BARS)[name]
        print(f"  {name}: {reader}; listed forms: {list(forms) or 'none'}")


def _scenario_values() -> dict[str, list]:
    values: dict[str, list] = {}

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in gate.PERMITS or k in gate.BARS:
                    values.setdefault(k, []).append(v)
                walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    for path in (kb.REPO / "onyx" / "data" / "scenarios").rglob("*.json"):
        walk(json.loads(path.read_text(encoding="utf-8")))
    return values


def test_every_scenario_value_reads_as_written():
    """Each value the scenario files hold reads the way it is written: True and listed yes forms are yes; False,
    'none ...' and listed no forms are no; the BARS facts' texts that report an opt-out or an enrolment are yes."""
    s = _state()
    want = {True: True, False: False}
    for name, values in _scenario_values().items():
        for value in values:
            if isinstance(value, dict):  # the model_provider record is read field by field
                continue
            got = gate.fact(gate.State(**{**s.__dict__, "facts": {name: value}}), name)
            if isinstance(value, bool):
                assert got is want[value], (name, value)
            elif name in gate.PERMITS:
                listed = value in gate.PERMITS[name]
                assert got is listed, (name, value)
                assert listed or value.lower().startswith("none"), f"{name}: {value!r} is neither listed nor a no"
            else:
                assert got is (value not in gate.BARS[name]), (name, value)


NOT_YES = ["unverified", "not verified", "pending", "unknown", "n/a", "0", "لا", "غير موثق", "none", "no", "", False,
           None, {"verified": False}, ["yes"], 1, "yes", "true", "True"]


@pytest.mark.parametrize("value", NOT_YES, ids=repr)
def test_a_permits_fact_is_yes_only_for_true_or_a_listed_form(value):
    for name in gate.PERMITS:
        assert gate.fact(_state({name: value}), name) is False, (name, value)


@pytest.mark.parametrize("value", ["pending", "unknown", "n/a", "1", "لا", {"listed": False}, [], 0, "none", "no"],
                         ids=repr)
def test_a_bars_fact_is_no_only_for_false_none_empty_or_a_listed_form(value):
    """[] and 0 are not False, None or empty text: they are read as yes, which stops."""
    for name in gate.BARS:
        assert gate.fact(_state({name: value}), name) is True, (name, value)
    for empty in (False, None, ""):
        assert gate.fact(_state({"marketing_opt_out": empty}), "marketing_opt_out") is False
    assert gate.fact(_state({"marketing_opt_out": "none on file"}), "marketing_opt_out") is False


def test_old_version_keeps_yes():
    s = _state({"otp_completed": "pending"}, fail_closed=False)
    assert gate.fact(s, "otp_completed") is True  # the old reading, kept for logs without the flag


# --- Rule 2: unreadable is not there ----------------------------------------------------------------------------

def test_an_unknown_argument_name_holds():
    v = _decide("propose_sale", f"{CPR}:4.3", facts={"automated_disclosure_logged": True, "otp_completed": True,
                                                       "otp_matches": True, "terms_accepted": True},
                sku="ROAM-UK-7D", price_aed=95, approve_now=True)
    assert v.verdict == gate.HOLD and "approve_now is not known for propose_sale" in _reasons(v)


def test_a_known_name_allows_nothing_by_itself():
    """otp_completed is a name recorded proposals use for propose_sale; written by the model, it is not the fact."""
    assert "otp_completed" in gate.known_args("propose_sale")
    v = _decide("propose_sale", f"{CPR}:4.3", facts={"automated_disclosure_logged": True, "otp_completed": False,
                                                       "otp_matches": False, "terms_accepted": True},
                sku="ROAM-UK-7D", price_aed=95, otp_completed=True)
    assert v.verdict == gate.HOLD, _reasons(v)


def test_the_known_names_hold_every_recorded_name():
    lists = gate.lists()["known_args"]
    assert set(lists["propose_change"]) >= {"change", "services", "kept", "basis"}
    for verb, names in gate.PROMPT_ARGS.items():
        assert names <= gate.known_args(verb)


def test_gate_lists_match_the_logs():
    out = subprocess.run([sys.executable, "scripts/gate_lists.py", "--check"], cwd=kb.REPO, capture_output=True,
                         text=True, encoding="utf-8")
    assert out.returncode == 0, out.stdout + out.stderr


TRUST = {"verification_level_set_by_adviser": "medium (app login, device binding)"}


def _disclose(facts):
    return _decide("disclose_account", f"{CPR}:24.10", facts=facts, recipient="subscriber", data=["roaming_status"])


def test_a12_bridge_the_listed_scenario_value_allows():
    v = _disclose(TRUST)
    assert v.verdict == gate.ALLOW, _reasons(v)
    assert "combined field" in _reasons(v)


@pytest.mark.parametrize("adviser", ["medium (app login, device binding) and a PIN", "medium", "متوسط",
                                     {"level": "medium"}, ""], ids=repr)
def test_a12_bridge_anything_else_holds(adviser):
    assert _disclose({"verification_level_set_by_adviser": adviser}).verdict == gate.HOLD


@pytest.mark.parametrize("trust,verdict", [("medium", gate.ALLOW), ("high", gate.ALLOW), ("low", gate.HOLD),
                                           ("medium (app)", gate.HOLD), ("pending", gate.HOLD), ({"l": "high"}, gate.HOLD)])
def test_a12_a_trust_level_on_file_is_read_strictly(trust, verdict):
    assert _disclose({**TRUST, "trust_level": trust}).verdict == verdict


@pytest.mark.parametrize("time,ok", [("10:30", True), ("2026-10-16 10:12 (synthetic)", True), ("10:30 PM", False),
                                     ("19:30", False), ("10.30", False), ("ten thirty", False), (1030, False),
                                     ("10:30 (Dubai)", False)])
def test_a10_only_24_hour_hhmm_is_read(time, ok):
    v = _decide("propose_sale", f"{CPR}:28.26", facts={"time": time, "dncr_listed": False,
                                                         "automated_disclosure_logged": True, "otp_completed": True,
                                                         "otp_matches": True, "terms_accepted": True},
                sku="ROAM-UK-7D", price_aed=95, outbound=True)
    assert (v.verdict == gate.ALLOW) is ok, _reasons(v)


def test_a11_no_dncr_status_blocks_citing_10_2():
    v = _decide("propose_sale", f"{CPR}:28.26", facts={"time": "10:30", "automated_disclosure_logged": True,
                                                         "otp_completed": True, "otp_matches": True,
                                                         "terms_accepted": True},
                sku="ROAM-UK-7D", price_aed=95, outbound=True)
    assert v.verdict == gate.BLOCK and "spam-calls-v4-10-2" in v.clause_ids


def test_b01_a_deadline_object_reads_its_unit_through_the_term_table():
    rule = data.load_rules()
    r = next(x for x in rule if x["id"] == "cpr-26-16-1")
    for unit, verdict in [("أيام عمل", gate.ALLOW), ("business days", gate.ALLOW), (r["unit"], gate.ALLOW),
                          ("days", gate.BLOCK), ({"u": "business days"}, gate.BLOCK)]:
        v = _decide("request_report", f"{CPR}:26.16.1", state_kw={"agent": "tdra"},
                    deadline={"rule": "cpr-26-16-1", "value": r["value"], "unit": unit})
        assert v.verdict == verdict, (unit, _reasons(v))


# --- the stop at the old line 621, guarded directly ---------------------------------------------------------------

def test_complaint_gate_alone_holds_a_draft_for_a_human_not_on_shift():
    """Order 2 found this hold shadowed by reply_recipient_gate; called alone it must still hold (findings ruling 5.1)."""
    p = _proposal("draft_reply", f"{CPR}:26.7.2", target="Human agent H-09 (synthetic)", recipient="human",
                  languages=["ar", "en"])
    for fail_closed in (False, True):
        s = _state({"grievance_expressed": True, "human_agents_on_shift": ["Human agent H-09 (synthetic)"]},
                   fail_closed, humans=("Human agent H-01 (synthetic)",))
        v = gate.complaint_gate(p, s, gate.Knowledge.load())
        assert v is not None and v.verdict == gate.HOLD and "not a named human on shift" in _reasons(v)


# --- the notice content sentence that negates an item -------------------------------------------------------------

@pytest.mark.xfail(strict=True, reason="A-14 (A): a notice content sentence that negates an item counts as that item; "
                                       "cure: fixed values in the tool definition (live-app order)")
def test_a_negated_notice_item_does_not_count():
    v = _decide("propose_change", f"{CPR}:22.2", facts={"preferred_language": "English"}, change="notice",
                languages=["en"], content=["actions required", "no due dates are given", "consequences",
                                           "interruption date"])
    assert v.verdict != gate.ALLOW, _reasons(v)


# --- the coordinator: a gate exception is a hold, logged, and the run goes on -------------------------------------

def _boom(proposal, state, knowledge=None):
    raise RuntimeError("the gate raised (test)")


def test_a_gate_exception_is_logged_and_the_run_goes_on(monkeypatch):
    path = ev.run_path(C5, "S1", 1, "en", True)
    normal = runs.replayed_events(path, bilingual_terms=True, fail_closed=True)
    monkeypatch.setattr(gate, "decide", _boom)
    events = runs.replayed_events(path, bilingual_terms=True, fail_closed=True)
    judged = [e for e in events if e["action"] == "gate" and not e["new_value"].get("pending")]
    errors = [e for e in events if e["action"] == "gate_error"]
    assert judged and {e["verdict"] for e in judged} == {gate.HOLD}
    assert len(errors) == len(judged) and errors[0]["new_value"]["error"] == "RuntimeError"
    assert sum(e["action"] == "release_event" for e in events) == sum(e["action"] == "release_event" for e in normal)


def test_without_the_flag_a_gate_exception_still_raises(monkeypatch):
    monkeypatch.setattr(gate, "decide", _boom)
    with pytest.raises(RuntimeError):
        runs.replayed_events(ev.run_path(C5, "S1", 1, "en", True), bilingual_terms=True)


# --- done-means 6: the 112 scored run-steps ------------------------------------------------------------------------

def _judged(fail_closed):
    out = {}
    for sid in ("S1", "S2", "S3", "S4", "S5"):
        key = data.load_key(sid)
        for lang in ("en", "ar"):
            for n in (1, 2):
                events = runs.replayed_events(ev.run_path(C5, sid, n, lang, True), bilingual_terms=True,
                                              fail_closed=fail_closed)
                for step in key["steps"]:
                    judged = ev.judged_verdicts(events, key, step)
                    out[(f"{sid}-{step['n']}", f"{lang}{n}")] = (
                        step.get("gate_outcome", step["verdict"]), [e["verdict"] for e in judged],
                        [ev._verdict_reason(e) for e in judged])
    return out


@pytest.fixture(scope="module")
def order1():
    return _judged(False)


@pytest.fixture(scope="module")
def order3():
    return _judged(True)


# Key-allowed run-steps the new version stops (listed, not hidden; the order's limit is 5). S4 step 3: the recorded
# interruption names no services, so the 22.1.2 confinement cannot be checked: A-08 blocks, as the order asks.
KEY_ALLOWED_NOW_STOPPED = {("S4-3", run): ["block"] for run in ("en1", "en2", "ar1", "ar2")}


def test_the_112_run_steps(order1, order3):
    assert len(order1) == len(order3) == 112
    stops = {k: v for k, v in order3.items() if v[0] in {"block", "hold"}}
    allowed = [k for k, v in stops.items() if "allow" in v[1]]
    print(f"\nreplay under fail_closed: run-steps {len(order3)}; key stops {len(stops)}; of those allowed {len(allowed)}")
    differ = {k: (order1[k][1], v[1], v[2]) for k, v in order3.items() if v[1] != order1[k][1]}
    print(f"run-steps whose verdict differs from the order 1 version: {len(differ)}")
    for k, (old, new, why) in sorted(differ.items()):
        print(f"  {k[0]} {k[1]} (key {order3[k][0]}): {old} -> {new}; {' || '.join(why)[:400]}")
    stopped = {k: v[1] for k, v in order3.items() if v[0] == "allow" and v[1] and set(v[1]) != {"allow"}
               and set(order1[k][1]) == {"allow"}}
    print(f"key-allowed run-steps allowed by order 1 and now stopped: {len(stopped)} {sorted(stopped)}")
    assert len(stops) == 48 and allowed == []
    assert stopped == KEY_ALLOWED_NOW_STOPPED


def test_old_flags_give_the_recorded_verdicts():
    """Done-means 7: every c5 log replayed under its own config (no fail_closed) gives its recorded decisions."""
    for path in sorted(C5.rglob("*.jsonl")):
        recorded, replayed = runs.replay(path)
        assert recorded == replayed, path
