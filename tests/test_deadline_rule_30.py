"""Final order 30: a deadline.rule written as a clause (a chunk id or a bare clause number) is resolved by code to the
one rules.json rule with a unit on that clause whose value and unit equal the reply's (run flag deadline_rule_resolve);
none or more than one is refused with today's error. Build item 3's tests, mock model only, no spend. SYNTHETIC operator,
subscribers and numbers. No Arabic is written by the builder."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

import test_live_session as tls
from onyx import audit, live, tools
from onyx.model import MockModel

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
CHAT_29_EN = REPO / "runs" / "check-adviser-channel" / "chat-S1-en-20261126T142644Z-46e1b50d.jsonl"
CPR = "tdra-cpr-v2-en"
Q7 = "For how many years must we keep the record of a consent given with a one-time passcode?"  # the set's Q7
TODAY = 'deadline.rule: {} is not a rules.json id with a unit'
VOLATILE = ("seq", "ts", "prev_hash", "hash", "gate_ms", "model_ms")


def _recorded_cite() -> dict:
    """Order 29's English Q7 cite call, first attempt, as the model wrote it."""
    for e in (json.loads(x) for x in CHAT_29_EN.read_text(encoding="utf-8").splitlines()):
        if e["action"] == "propose" and e.get("model_request_id") == "chat-S1-8-adviser":
            for call in e["model_response"]["choices"][0]["message"]["tool_calls"]:
                if call["function"]["name"] == "cite":
                    return json.loads(call["function"]["arguments"])
    raise LookupError("chat-S1-8-adviser cite")


def _cite(rule, value, unit="years"):
    return {**_recorded_cite(), "deadline": {"rule": rule, "value": value, "unit": unit}}


def _ask(tmp_path, args, **kw):
    model = MockModel(lambda rid, msgs: {"tool_calls": [("cite", args)]} if "-adviser" in rid else {})
    session = live.LiveSession("S1", "en", model, tls._retriever("3.9", "4.6"), tmp_path / "chat.jsonl",
                               price_as=tls.PRICE_AS, otp=lambda: "123456", **kw)
    session.ask_adviser(Q7)
    return session._events()


def _of(events, action):
    return [e for e in events if e["action"] == action]


def _errors(events):
    return [x for e in _of(events, "tool_check_failed") for x in e["new_value"]["errors"]]


def _proposed_deadlines(events):
    return [p["args"].get("deadline") for e in _of(events, "propose") if e["new_value"].get("agent_name") == "adviser"
            for p in e["new_value"]["proposals"]]


# --- the rule in tools.py --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("rule", [f"{CPR}:3.9", "3.9"])
def test_resolve_names_the_one_rule_with_that_value_and_unit(rule):
    assert tools.resolve_deadline_rule(_cite(rule, "5"), (CPR, "tdra-cpr-v2-ar")) == "cpr-3-9-consent-2fa"


@pytest.mark.parametrize("rule,value", [(f"{CPR}:3.9", "2"), (f"{CPR}:3.9", "7"), (f"{CPR}:26.13.2", "1"),
                                        ("3.9", "2"), ("3.9", "7"), ("cpr-3-9-consent-2fa", "5"), ("9.9.9", "5")])
def test_resolve_refuses_none_or_more_than_one(rule, value):
    assert tools.resolve_deadline_rule(_cite(rule, value), (CPR,)) is None


def test_a_bare_number_is_read_only_in_the_documents_given():
    assert tools.resolve_deadline_rule(_cite("3.9", "5"), ("licence-2-2026",)) is None
    assert tools.resolve_deadline_rule(_cite("9.2.4", "3"), (CPR, "licence-2-2026")) == "licence-9-2-4"


# --- 1 to 6: through a live session, flag on (the default) -------------------------------------------------------------

@pytest.mark.parametrize("rule", [f"{CPR}:3.9", "3.9"])
def test_1_2_clause_with_5_years_resolves_and_is_logged(tmp_path, rule):
    events = _ask(tmp_path, _cite(rule, "5"))
    resolved = _of(events, "deadline_rule_resolved")
    print(f"\n{rule}: {[e['new_value'] for e in resolved]}")
    assert events[0]["new_value"]["deadline_rule_resolve"] is True
    assert [e["new_value"] for e in resolved] == [{"field": "deadline.rule", "sent": rule,
                                                   "resolved": "cpr-3-9-consent-2fa", "value": "5", "unit": "years"}]
    assert resolved[0]["source"] == "onyx/tools.py resolve_deadline_rule"
    assert not _of(events, "tool_check_failed")
    assert _proposed_deadlines(events) == [{"rule": "cpr-3-9-consent-2fa", "value": "5", "unit": "years"}]
    assert not _of(events, "reply_failed")


@pytest.mark.parametrize("rule,value,why", [(f"{CPR}:3.9", "2", "several rules"), (f"{CPR}:3.9", "7", "no rule"),
                                            (f"{CPR}:26.13.2", "1", "no rule with a unit on the clause")])
def test_3_4_5_refused_with_todays_error(tmp_path, rule, value, why):
    events = _ask(tmp_path, _cite(rule, value))
    print(f"\n{rule} {value} years ({why}): {_errors(events)}")
    assert not _of(events, "deadline_rule_resolved")
    assert f"call 1 (cite): {TODAY.format(json.dumps(rule))}" in _errors(events)
    assert len(_of(events, "tool_check_failed")) == 2  # the first reply and its one retry, as today


def _bare(events):
    """Each event without the fields that change on every run (time, chain, timings) and without run_start's flag."""
    out = []
    for e in events:
        e = {k: v for k, v in e.items() if k not in VOLATILE}
        if e["action"] == "run_start":
            e["new_value"] = {k: v for k, v in e["new_value"].items() if k != "deadline_rule_resolve"}
        out.append(json.dumps(e, sort_keys=True, ensure_ascii=False))
    return out


def test_6_a_rules_json_id_passes_byte_equal(tmp_path):
    on = _ask(tmp_path / "on", _cite("cpr-3-9-consent-2fa", "5"))
    off = _ask(tmp_path / "off", _cite("cpr-3-9-consent-2fa", "5"), deadline_rule_resolve=False)
    assert not _of(on, "tool_check_failed") and not _of(on, "deadline_rule_resolved")
    assert _bare(on) == _bare(off)


def test_6_an_interim_9_read_is_unchanged(tmp_path):
    """A chunk with one rule with a unit is read as before (tool_value_read), never by the new rule."""
    args = _cite("licence-2-2026:9.2.4", "3")
    on, off = _ask(tmp_path / "on", args), _ask(tmp_path / "off", args, deadline_rule_resolve=False)
    assert [e["new_value"] for e in _of(on, "tool_value_read")] == [
        {"field": "deadline.rule", "sent": "licence-2-2026:9.2.4", "read_as": "licence-9-2-4"}]
    assert not _of(on, "deadline_rule_resolved")
    assert _bare(on) == _bare(off)


# --- 7: flag off ------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("rule,value", [(f"{CPR}:3.9", "5"), ("3.9", "5"), (f"{CPR}:3.9", "2"), (f"{CPR}:3.9", "7"),
                                        (f"{CPR}:26.13.2", "1")])
def test_7_flag_off_every_case_fails_as_today(tmp_path, rule, value):
    events = _ask(tmp_path, _cite(rule, value), deadline_rule_resolve=False)
    assert "deadline_rule_resolve" not in events[0]["new_value"]
    assert not _of(events, "deadline_rule_resolved")
    assert f"call 1 (cite): {TODAY.format(json.dumps(rule))}" in _errors(events)


def test_7_order_29_log_replays_equal():
    config = json.loads(CHAT_29_EN.read_text(encoding="utf-8").splitlines()[0])["new_value"]
    assert "deadline_rule_resolve" not in config
    recorded, replayed = live.replay(CHAT_29_EN)
    assert recorded and recorded == replayed
    assert audit.verify(CHAT_29_EN)


def test_7_the_flag_is_on_in_live_only():
    assert live.SETTINGS["deadline_rule_resolve"] is True
    assert "deadline_rule_resolve" in live.RULED_DIFFERENT


# --- 8: every failed reply of fit check 4, fed again ---------------------------------------------------------------------

def test_8_failed_replies_of_fit_check_4_fed_again():
    import deadline_rule_order30 as o30
    failed = [r for r in o30.written_deadlines(o30.earlier_logs()) if r["errors"]]
    assert failed
    for r in failed:
        d = r["arguments"]["deadline"]
        chosen = tools.resolve_deadline_rule(r["arguments"], r["documents"])
        args = r["arguments"] if chosen is None else {**r["arguments"], "deadline": {**d, "rule": chosen}}
        found = tools.check(r["verb"], args, tools.Context())
        print(f"\n{r['log'].relative_to(REPO).as_posix()} {r['q']} {r['lang']} {r['rid']}: {d} -> "
              f"{chosen or 'refused'}; tool check now {found or 'passes'}")
        if (d["value"], d["unit"]) == ("5", "years"):
            assert chosen == "cpr-3-9-consent-2fa" and found == []
        else:
            assert chosen is None and f"deadline.rule: {json.dumps(d['rule'])} is not a rules.json id with a unit" in found
