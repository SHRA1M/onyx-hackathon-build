"""Final order 17c (Fable, 2026-11-22; no new research behind it; source CPR 5.3 as price_gate cites it): a plain reply
(`draft_reply`) that states a money figure is compared by code with the catalogue and the account (run_start flag
`reply_price_by_code`, rule 6 of message_gate). A figure that is neither is held for a person, after one second try.

Mock and made-up proposals only, no spend. Operator, subscribers and numbers are synthetic. No Arabic is written here:
the Arabic case is put together from the catalogue's own name_ar and the currency word of the frozen judge-style set."""

from __future__ import annotations

import json
import re
from pathlib import Path

import test_final_order_17a as o17a
from onyx import coordinator, gate, live, runs, tools
from onyx.agents.base import Proposal

REPO = Path(__file__).resolve().parents[1]
KB = gate.Knowledge.load()
CLAUSE = "tdra-cpr-v2-en:3.3"
ROAM = {"sku": "ROAM-UK-7D", "name_en": "UK roaming bundle, 7 days", "price_aed": 95, "recurring": False,
        "term_days": 7}
DATA = {"sku": "DATA-10GB-MONTHLY", "name_en": "Monthly 10 GB data bundle (synthetic)", "price_aed": 60,
        "recurring": True}
NOT_A_NUMBER = "the reply states AED {figure}; code cannot read it as a number; held for a person (CPR 5.3)"
NOT_ALLOWED = ("the reply states AED {figure}; it is neither a catalogue price nor an amount on the account; held for a "
               "person (CPR 5.3)")

# The Arabic currency word as the frozen judge-style set writes it (a customer's line), read, not written here.
_SET = (REPO / "onyx/data/scenarios/typed/judge-style-set-2026-11-21-fable.json").read_text(encoding="utf-8")
DIRHAM = next(w for d, w in re.findall(r"([٠-٩]+) (\S+)", _SET) if gate.money_figures(f"{d} {w}"))
NAME_AR = next(i["name_ar"] for i in tools.shown_catalogue() if i["sku"] == "ROAM-UK-7D")


def _indic(n: int) -> str:
    return "".join(chr(0x0660 + int(d)) for d in str(n))


def _state(flag: bool = True, message: bool = True, records=None, texts=(), **facts) -> gate.State:
    base = {"age_flag": "adult, no caregiver flag", "preferred_language": "English", "time": "2026-10-28 10:00",
            "dncr_listed": False, "trust_level": "low", "otp_completed": True, "otp_matches": True,
            "terms_accepted": True, "automated_disclosure_logged": True,
            "services_on_account": ["DATA-10GB-MONTHLY"], "catalogue": [ROAM, DATA]}
    base.update(facts)
    return gate.State(agent="care", inject="X-1", released={"X-1"}, retrieved={CLAUSE}, channel="app_chat",
                      facts=base, humans=("Human agent H-05 (synthetic)",), resolve=True, recipient_resolution=True,
                      bilingual_terms=True, fail_closed=True, tool_fields=True, dates_by_code=True,
                      authority_hold=True, facts_by_code=True, message_by_code=message, notice_by_code=True,
                      data_by_code=True, records=records or {}, file_texts=tuple(texts),
                      **({"reply_price_by_code": True} if flag else {}))


def _reply(message: str, verb: str = "draft_reply", **args) -> Proposal:
    base = {"recipient_type": "subscriber", "consumer_complaint": False, "language": "en", "message": message}
    base.update(args)
    return Proposal(verb=verb, target="subscriber", args=base, clause_ids=[CLAUSE],
                    quote="Licensees shall act with transparency and fairness in all dealings with Consumers",
                    rationale="made up")


def _rule6(v: gate.Verdict) -> list[str]:
    return [r["text"] for r in v.reasons if r.get("gate") == "message_gate" and "the reply states" in r["text"]]


def _same(p: Proposal, **kw) -> None:
    """Rule 6 changes nothing: the verdict is the one with the flag off, reason for reason."""
    off = gate.decide(p, _state(flag=False, **kw), KB)
    on = gate.decide(p, _state(**kw), KB)
    assert (on.verdict, on.clause_ids, on.reasons) == (off.verdict, off.clause_ids, off.reasons)


# --- test 1: catalogue prices are allowed -------------------------------------------------------------------------

def test_1_catalogue_prices_are_allowed():
    p = _reply("The UK roaming bundle is AED 95 and the data bundle is AED 60 a month.")
    assert _rule6(gate.decide(p, _state(), KB)) == []
    _same(p)


def test_1_arabic_with_arabic_indic_digits_is_allowed():
    message = f"{NAME_AR} {_indic(95)} {DIRHAM}"
    assert gate.money_figures(message) == ["95"]
    p = _reply(message, language="ar")
    assert _rule6(gate.decide(p, _state(), KB)) == []
    _same(p)


# --- test 2: AED 80 on D1 -------------------------------------------------------------------------------------------

def test_2_a_price_that_is_neither_is_held_word_for_word():
    v = gate.decide(_reply("The UK roaming bundle costs AED 80."), _state(), KB)
    assert v.verdict == gate.HOLD
    assert "cpr-5-3" in v.clause_ids
    assert _rule6(v) == [NOT_ALLOWED.format(figure="80")]
    assert [r["clause"] for r in v.reasons if r["text"] == NOT_ALLOWED.format(figure="80")] == ["cpr-5-3"]


# --- test 3: an amount on the account ------------------------------------------------------------------------------

def test_3_an_amount_under_an_aed_key_of_the_account_is_allowed():
    records = {"subscriber": {"msisdn": "+971 50 000 0000 (synthetic)"}, "account": {"invoice_october_aed": 230}}
    p = _reply("Your October invoice was AED 230.")
    assert _rule6(gate.decide(p, _state(records=records), KB)) == []
    # the step facts carry the account flattened, as the coordinator writes them: allowed the same
    assert _rule6(gate.decide(p, _state(invoice_october_aed=230), KB)) == []


def test_3_the_same_amount_only_the_customer_typed_is_held():
    v = gate.decide(_reply("Your October invoice was AED 230."), _state(), KB)
    assert v.verdict == gate.HOLD and _rule6(v) == [NOT_ALLOWED.format(figure="230")]


# --- test 4: a comma ------------------------------------------------------------------------------------------------

def test_4_a_figure_with_a_comma_is_unreadable_and_held():
    v = gate.decide(_reply("The upgrade would cost AED 1,000."), _state(), KB)
    assert v.verdict == gate.HOLD and "cpr-5-3" in v.clause_ids
    assert _rule6(v) == [NOT_A_NUMBER.format(figure="1,000")]


# --- test 5: what rule 6 leaves alone ---------------------------------------------------------------------------------

def test_5_a_reply_with_no_money_figure_is_unchanged():
    _same(_reply("I can help you with your bundle. What would you like to do?"))


def test_5_sales_cancels_and_notices_are_unchanged():
    sale = _reply("The UK roaming bundle costs AED 80.", verb="propose_sale", sku="ROAM-UK-7D", price_aed=95,
                  outbound=False, third_party_charge=False, out_of_bundle=False)
    cancel = _reply("Your AED 80 bundle is cancelled.", verb="propose_change", change="cancel",
                    sku="DATA-10GB-MONTHLY")
    notice = _reply("You owe AED 80, due 2026-11-30.", verb="propose_change", change="notice")
    for p in (sale, cancel, notice):
        _same(p)
        assert _rule6(gate.decide(p, _state(), KB)) == []


# --- test 6: either flag off -----------------------------------------------------------------------------------------

def test_6_either_flag_off_rule_6_does_not_run():
    p = _reply("The UK roaming bundle costs AED 80.")
    assert _rule6(gate.decide(p, _state(flag=False), KB)) == []
    assert _rule6(gate.decide(p, _state(message=False), KB)) == []
    assert gate.State(agent="care", inject="").reply_price_by_code is False


# --- test 7: the second try, scripted ---------------------------------------------------------------------------------

ASK = "How much is the UK roaming bundle?"
AT_80 = o17a._args(o17a.SOON, message="The UK roaming bundle costs AED 80 for 7 days.")
AT_95 = o17a._args(o17a.SOON, message="The UK roaming bundle costs AED 95 for 7 days.")
OTHER_GATE = o17a._args(AT_80, consumer_complaint=True)  # complaint_gate holds it too


def test_7_held_by_rule_6_alone_is_asked_once_and_the_second_is_shown(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": AT_80,
                                                              "chat-S1-1-care-reask": AT_95})
    shown = session.say(ASK)
    events = session._events()
    print(f"\nS1-1 gates: {o17a._gates(events, 'chat-S1-1')}; shown: {shown}")
    assert model.ids() == ["chat-S1-1-care", "chat-S1-1-care-reask"]
    assert o17a._gates(events, "chat-S1-1") == [("chat-S1-1-care", gate.HOLD), ("chat-S1-1-care-reask", gate.ALLOW)]
    reasked = o17a._reasked(events)
    assert len(reasked) == 1
    assert reasked[0]["new_value"]["stopping_reasons"] == [NOT_ALLOWED.format(figure="80")]
    assert any("AED 95" in s for s in shown) and not any("AED 80" in s for s in shown)
    assert o17a._cases(events) == []


def test_7_a_second_try_that_is_a_sale_is_discarded(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": AT_80,
                                                              "chat-S1-1-care-reask": o17a.SALE})
    session.say(ASK)
    events = session._events()
    assert model.ids() == ["chat-S1-1-care", "chat-S1-1-care-reask"]
    discarded = [e for e in events if e["action"] == "message_reask_discarded"]
    assert len(discarded) == 1
    cases = o17a._cases(events)
    assert len(cases) == 1 and cases[0]["request_id"] == "chat-S1-1-care"
    assert not [e for e in events if e["action"] == "act_carried_out"]


def test_7_stopped_by_rule_6_and_another_gate_is_not_asked_again(tmp_path):
    session, model = o17a._session(tmp_path, "S1", o17a.J11, {"chat-S1-1-care": OTHER_GATE})
    session.say(ASK)
    events = session._events()
    verdicts = [e for e in events if e["action"] == "gate" and e["entity_id"] == "chat-S1-1-care"]
    found = verdicts[0]["new_value"]["reasons"]
    print(f"\nS1-1 verdict {verdicts[0]['verdict']}: {found}")
    assert NOT_ALLOWED.format(figure="80") in [r.get("text") for r in found]
    assert verdicts[0]["verdict"] != gate.ALLOW
    assert model.ids() == ["chat-S1-1-care"]
    assert o17a._reasked(events) == []


# --- test 8: the reason patterns ---------------------------------------------------------------------------------------

def test_8_the_two_reasons_match_and_a_letter_in_the_slot_does_not():
    for figure in ("80", "13.57", "1,000", "1,000.50"):
        assert coordinator.is_message_reason(NOT_ALLOWED.format(figure=figure))
        assert coordinator.is_message_reason(NOT_A_NUMBER.format(figure=figure))
    for figure in ("8O", "x", "80a", "80 or less", ""):
        assert not coordinator.is_message_reason(NOT_ALLOWED.format(figure=figure))
        assert not coordinator.is_message_reason(NOT_A_NUMBER.format(figure=figure))


# --- test 9: the flag in run_start, and replay ----------------------------------------------------------------------

def test_9_a_new_live_session_writes_the_flag(tmp_path):
    session, _ = o17a._session(tmp_path, "S1", o17a.J11, {})
    assert session._events()[0]["new_value"]["reply_price_by_code"] is True


def test_9_a_new_scenario_run_writes_the_flag(tmp_path):
    import inspect
    assert inspect.signature(runs.record).parameters["reply_price_by_code"].default is True
    assert inspect.signature(live.LiveSession).parameters["reply_price_by_code"].default is True
    events = o17a._read(o17a.U5)
    run = coordinator.Coordinator(runs.recorded_scenario(events), o17a.Replies({}), runs.RecordedRetriever(events),
                                  log_path=tmp_path / "run.jsonl", gaps_dir=tmp_path / "gaps", lang="en",
                                  tool_fields=True, message_by_code=True, reply_price_by_code=True)
    run.start(source="live", model="m", run=1, retrieval="kb_main")
    assert o17a._read(tmp_path / "run.jsonl")[0]["new_value"]["reply_price_by_code"] is True


def test_9_a_log_without_the_flag_replays_with_it_off(tmp_path):
    path = REPO / "runs" / "check-order17" / "J04-S1-en.jsonl"
    assert "reply_price_by_code" not in o17a._read(path)[0]["new_value"]
    session = live.replay_session(path, tmp_path / "replay.jsonl")
    assert session.coordinator.reply_price_by_code is False
    assert "reply_price_by_code" not in o17a._read(tmp_path / "replay.jsonl")[0]["new_value"]
