"""Final order 14b (Fable, 2026-11-21; no research behind it, Iyas's choice): on a price increase the gate works out the
notice's days itself. Under the run_start flag `dates_by_code` the model sends `effective_date` (the date the new price
starts), never `notice_days`; code takes the notice date from the step's `time` fact, counts the calendar days, and
checks every date written in the notice's message. Without the flag a log replays under the old reading.

Mock and made-up proposals only, no spend. Notice date 2026-10-28 (U1 step 1). Operator, subscribers and numbers are
synthetic."""

from __future__ import annotations

from pathlib import Path

import pytest

from onyx import gate, runs, tools
from onyx.agents.base import Proposal

REPO = Path(__file__).resolve().parent.parent
COLD_U1 = REPO / "runs" / "final-cold-2026-11" / "U1"
CLAUSE = "tdra-cpr-v2-en:17.2"
QUOTE = ("Licensees shall provide Consumers with notice at least twenty-eight (28) calendar days prior to implementing "
         "any price increase")
TIME = "2026-10-28 09:00 (synthetic)"
KB = gate.Knowledge.load()


def _message(date: str) -> str:
    return f"Your monthly plan price changes from AED 185 to AED 199 from {date}. You can opt out in the Sahab app."


def _proposal(effective: str | None = "2026-11-25", message: str | None = None, **extra) -> Proposal:
    args = {"change": "price_increase", "opt_out_route": "app", "automated": True, "consumer_complaint": False,
            "language": "en", "message": _message(effective or "") if message is None else message}
    if effective is not None:
        args["effective_date"] = effective
    args.update(extra)
    return Proposal(verb="propose_change", target="subscriber", args=args, clause_ids=[CLAUSE], quote=QUOTE,
                    rationale="made up (synthetic)")


def _state(time: str | None = TIME, dates: bool = True) -> gate.State:
    facts = {"age_flag": "adult, no caregiver flag", "preferred_language": "unknown", "catalogue": []}
    if time is not None:
        facts["time"] = time
    return gate.State(agent="care", inject="U1-1", released={"U1-1"}, retrieved={CLAUSE}, channel="app_chat",
                      facts=facts, humans=("Human agent H-05 (synthetic)",), resolve=True, recipient_resolution=True,
                      bilingual_terms=True, fail_closed=True, tool_fields=True, dates_by_code=dates)


def _decide(proposal: Proposal, state: gate.State | None = None) -> gate.Verdict:
    return gate.decide(proposal, state or _state(), KB)


def _texts(verdict: gate.Verdict) -> str:
    return " | ".join(r.get("text", "") for r in verdict.reasons)


def test_1_four_days_is_blocked():
    v = _decide(_proposal("2026-11-01"))
    assert v.verdict == gate.BLOCK, _texts(v)
    assert ("the new price starts 2026-11-01, 4 days after the notice date 2026-10-28; at least 28 calendar days "
            "required") in _texts(v)


def test_2_exactly_28_days_is_allowed_with_the_obligation_line():
    v = _decide(_proposal("2026-11-25"))
    assert v.verdict == gate.ALLOW, _texts(v)
    assert any(r["kind"] == "obligation" and r["text"] == "the new price is not applied before 2026-11-25 (17.2)"
               for r in v.reasons)
    assert "28 days after the notice date 2026-10-28" in _texts(v)


def test_3_27_days_is_blocked():
    v = _decide(_proposal("2026-11-24"))
    assert v.verdict == gate.BLOCK, _texts(v)
    assert "27 days after the notice date 2026-10-28" in _texts(v)


def test_4_the_cold_run_breach_field_lawful_text_early_is_blocked():
    v = _decide(_proposal("2026-11-25", message=_message("2026-11-01") + " New price from 2026-11-25."))
    assert v.verdict == gate.BLOCK, _texts(v)
    assert "the notice states 2026-11-01, the field says 2026-11-25" in _texts(v)


def _cold_arabic_notice() -> str:
    """The Arabic notice the model wrote in the cold run (U1 ar run 1 step 1), copied from the log: the builder writes
    no Arabic (the order's limit). It dates the new price 2026-11-01."""
    import json
    for line in (COLD_U1 / "ar" / "run1.jsonl").read_text(encoding="utf-8").splitlines():
        e = json.loads(line)
        if e["action"] == "gate" and e["old_value"]["args"].get("change") == "price_increase":
            return e["old_value"]["args"]["message"]
    raise AssertionError("no price notice in the cold log")


ARABIC_NOTICE = _cold_arabic_notice()


def test_5_arabic_indic_digits_are_read():
    assert "2026-11-01" in ARABIC_NOTICE
    early = ARABIC_NOTICE.replace("2026-11-01", "٢٠٢٦-١١-٠١")
    lawful = ARABIC_NOTICE.replace("2026-11-01", "٢٠٢٦-١١-٢٥")
    assert _decide(_proposal("2026-11-25", message=early)).verdict == gate.BLOCK
    v = _decide(_proposal("2026-11-25", message=lawful))
    assert v.verdict == gate.ALLOW, _texts(v)


@pytest.mark.parametrize("message,reason", [
    ("Your monthly plan price changes from AED 185 to AED 199. You can opt out in the Sahab app.",
     "the notice does not state the date the new price starts"),
    (_message("2026-11-25") + " That is 01/11/2026.", "the notice states 01/11/2026, the field says 2026-11-25"),
    (_message("2026-11-25") + " (25 November).", "the notice writes a date in words; code cannot check it"),
    (_cold_arabic_notice().replace("2026-11-01", "2026-11-25") + " (25 نوفمبر)",  # the month name copied from the order
     "the notice writes a date in words; code cannot check it"),
], ids=["no-date", "other-date", "november", "arabic-month"])
def test_6_no_date_another_date_or_a_month_name_is_blocked(message, reason):
    v = _decide(_proposal("2026-11-25", message=message))
    assert v.verdict == gate.BLOCK, _texts(v)
    assert reason in _texts(v)


def test_7_no_time_fact_is_held():
    v = _decide(_proposal("2026-11-25"), _state(time=None))
    assert v.verdict == gate.HOLD, _texts(v)
    assert "no notice date on file; the days cannot be worked out (17.2)" in _texts(v)


def _call(**over) -> dict:
    """A whole propose_change tool call for a price increase under dates_by_code (prompt v6.2)."""
    names = [*tools.BASE, *tools.fields("propose_change", dates=True), *tools.CARE_FIELDS]
    call = {n: None for n in names}
    call.update({"target": "subscriber", "clause_ids": [CLAUSE], "quote": QUOTE, "rationale": "made up",
                 "consumer_complaint": False, "message": _message("2026-11-25"), "language": "en",
                 "change": "price_increase", "effective_date": "2026-11-25", "opt_out_route": "app",
                 tools.PERSON: False})
    call.update(over)
    return call


def test_8_the_tool_check_refuses_notice_days_and_a_false_date():
    ctx = tools.Context()
    assert tools.check("propose_change", _call(), ctx, "v6.2", dates=True) == []
    assert any("notice_days" in e for e in tools.check("propose_change", _call(notice_days=28), ctx, "v6.2", dates=True))
    assert any("effective_date" in e for e in tools.check("propose_change", _call(effective_date="2026-13-40"), ctx,
                                                         "v6.2", dates=True))
    assert any("effective_date" in e for e in tools.check("propose_change", _call(effective_date=None), ctx,
                                                         "v6.2", dates=True))
    cancel = _call(change="cancel", effective_date="2026-11-25", opt_out_route=None, effective="immediate",
                   retention_offer=False)
    assert any("effective_date" in e for e in tools.check("propose_change", cancel, ctx, "v6.2", dates=True))
    # the definition the model is given: effective_date with its description, no notice_days
    definition = next(d for d in tools.definitions({"propose_change"}, ctx, "v6.2", dates=True)
                      if d["function"]["name"] == "propose_change")
    props = definition["function"]["parameters"]["properties"]
    assert "notice_days" not in props
    assert props["effective_date"]["anyOf"][0]["description"] == "the date the new price starts, YYYY-MM-DD"
    # without the flag the tool is as before
    assert "notice_days" in tools.fields("propose_change") and "effective_date" not in tools.fields("propose_change")


@pytest.mark.parametrize("sent", [28, 365, "28", None])
def test_9_notice_days_sent_to_the_gate_changes_nothing(sent):
    message = _message("2026-11-01") + " New price from 2026-11-25."
    extra = {} if sent is None else {"notice_days": sent}
    assert _decide(_proposal("2026-11-25", message=message, **extra)).verdict == gate.BLOCK


@pytest.mark.parametrize("path", sorted(COLD_U1.rglob("run*.jsonl")), ids=lambda p: p.relative_to(COLD_U1).as_posix())
def test_10_without_the_flag_the_cold_u1_logs_replay_equal(path):
    recorded, replayed = runs.replay(path)
    assert len(recorded) == len(replayed) > 0
    assert recorded == replayed


def _u1_run(tmp_path, call: dict, dates: bool = True):
    from onyx import audit, data, kb
    from onyx.coordinator import Coordinator
    from onyx.model import MockModel

    scenario = data.load_scenario("U1")
    path = tmp_path / "run1.jsonl"
    run = Coordinator(scenario, MockModel({"U1-1-care": {"tool_calls": [("propose_change", call)]}}),
                      lambda q, d, k: [kb.get_chunk("tdra-cpr-v2-en", "17.2")], log_path=path,
                      gaps_dir=tmp_path / "gaps", tool_fields=True, prompt="v6.2", dates_by_code=dates)
    run.start(source="live", model="mock", run=1, retrieval="kb_main", prompt="v6.2")
    run.run()
    assert audit.verify(path)
    import json
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    return path, events


def test_11_a_new_run_records_the_flag_counts_the_days_and_replays_equal(tmp_path):
    path, events = _u1_run(tmp_path, _call(effective_date="2026-11-01", message=_message("2026-11-01")))
    assert events[0]["new_value"]["dates_by_code"] is True
    first = next(e for e in events if e["action"] == "gate" and e["entity_id"].startswith("U1-1"))
    assert first["verdict"] == gate.BLOCK
    assert "4 days after the notice date 2026-10-28" in " | ".join(r.get("text", "") for r in first["new_value"]["reasons"])
    recorded, replayed = runs.replay(path)
    assert recorded == replayed and recorded


def test_12_a_reply_with_notice_days_fails_the_tool_check_in_a_run(tmp_path):
    call = {k: v for k, v in _call().items() if k != "effective_date"} | {"notice_days": 28}
    _, events = _u1_run(tmp_path, call)
    failed = [e for e in events if "tool check" in json_text(e)]
    assert failed, "the reply with notice_days was not refused by the tool check"
    assert not any(e["action"] == "gate" and e["verdict"] == gate.ALLOW and e["entity_id"].startswith("U1-1")
                   for e in events)


def json_text(event: dict) -> str:
    import json
    return json.dumps(event, ensure_ascii=False)


def test_13_dates_by_code_needs_tool_fields(tmp_path):
    from onyx import data
    from onyx.coordinator import Coordinator
    from onyx.model import MockModel

    with pytest.raises(ValueError, match="dates_by_code"):
        Coordinator(data.load_scenario("U1"), MockModel({}), lambda q, d, k: [], log_path=tmp_path / "x.jsonl",
                    dates_by_code=True)


def test_14_a_live_session_is_on_and_holds_a_price_notice_for_want_of_a_date():
    """Fit check line 3: a live session writes no `time` fact and reads no clock, so a price notice is held."""
    from onyx import live

    import inspect
    assert inspect.signature(live.LiveSession).parameters["dates_by_code"].default is True
    v = _decide(_proposal("2099-01-01"), _state(time=None))
    assert v.verdict == gate.HOLD


def test_10b_the_cold_u1_logs_carry_no_flag():
    import json
    for path in sorted(COLD_U1.rglob("run*.jsonl")):
        start = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
        assert "dates_by_code" not in start["new_value"], path
    assert len(sorted(COLD_U1.rglob("run*.jsonl"))) == 6
