"""Final order 14f (Fable, 2026-11-21; no new research behind it, ruling section 3): what the customer is told equals
what was checked. Under the run_start flag `message_by_code` code reads the message the customer sees in five places,
and the stricter of the field and the message wins.

Hq answer at the fit-check stop (2026-11-21, option a): the unit list is kept; test 5's second and third cases say
"within 30 business days". rules.json states no 30-business-day rule, so the third case adds one to a copy of the
knowledge base in this file only (no data file is edited).

Mock and made-up proposals only, no spend. Operator, subscribers and numbers are synthetic."""

from __future__ import annotations

import copy
from pathlib import Path

import pytest

from onyx import gate, runs
from onyx.agents.base import Proposal

CLAUSE = "tdra-cpr-v2-en:22.5"
QUOTE = ("The provisions of this Article 22 shall not apply if an authorised official of a competent authority requests "
         "the disconnection action in the interest of public or national security.")
CLAUSE_17_2 = "tdra-cpr-v2-en:17.2"
QUOTE_17_2 = ("Licensees shall provide Consumers with notice at least twenty-eight (28) calendar days prior to "
              "implementing any price increase")
CLAUSE_26_14_2 = "tdra-cpr-v2-en:26.14.2"
KB = gate.Knowledge.load()
ROAM = {"sku": "ROAM-UK-7D", "name_en": "UK roaming bundle, 7 days", "name_ar": "باقة تجوال المملكة المتحدة، 7 أيام",
        "price_aed": 95, "recurring": False, "term_days": 7}
DATA = {"sku": "DATA-10GB-MONTHLY", "name_en": "Monthly 10 GB data bundle (synthetic)",
        "name_ar": "باقة بيانات شهرية 10 غيغابايت (اصطناعية)", "price_aed": 60, "recurring": True}


RUNS = Path(__file__).resolve().parents[1] / "runs"
FLAG_SKIP = ("check-order14j", "check-order14k", "check-order17", "check-order17a", "check-order17a-2", "check-order17b", "check-order17d", "check-order17e", "final-unseen-2-2026-11", "final-2026-11", "final-2026-11-u-ungoverned", "check-order18", "sandbox-check-order19", "check-order21", "check-order22", "check-order23", "check-order24", "check-order25a", "check-order26", "check-reach", "check-reach-live", "check-lead-in", "check-ask-not-sale", "check-adviser-channel", "check-deadline-rule", "check-regulator", "check-words-buttons", "check-choice-not-noted", "freeze-2026-11-30", "freeze-2026-11-30-reask-25e", "freeze-2026-11-30-reask-30", "freeze-2026-11-30-reask-31", "freeze-2026-11-30-u-ungoverned", "freeze-2026-11-30-v", "freeze-2026-11-30-reask-30-after-36", "freeze-2026-11-30-reask-31-after-36", "local")  # check runs made with the *_by_code flags on, not replayed here


def _state(flag: bool = True, **facts) -> gate.State:
    base = {"age_flag": "adult, no caregiver flag", "preferred_language": "English", "time": "2026-10-28 10:00",
            "dncr_listed": False, "verification_level_set_by_adviser": "low", "trust_level": "low",
            "otp_completed": True, "otp_matches": True, "terms_accepted": True, "automated_disclosure_logged": True,
            "services_on_account": ["mobile line", "UK roaming bundle, 7 days"], "catalogue": [ROAM, DATA]}
    base.update(facts)
    base = {k: v for k, v in base.items() if v is not None}
    return gate.State(agent="care", inject="X-1", released={"X-1"}, retrieved={CLAUSE, CLAUSE_17_2, CLAUSE_26_14_2},
                      channel="app_chat", facts=base, humans=("Human agent H-05 (synthetic)",), resolve=True,
                      recipient_resolution=True, bilingual_terms=True, fail_closed=True, tool_fields=True,
                      dates_by_code=True, authority_hold=True, facts_by_code=True,
                      **({"message_by_code": True} if flag else {}))


def _texts(v: gate.Verdict) -> list[str]:
    return [r.get("text", "") for r in v.reasons]


def _p(verb: str, message: str, clause_ids=None, quote: str = QUOTE, **args) -> Proposal:
    base = {"automated": True, "consumer_complaint": False, "language": "en", "message": message}
    base.update(args)
    return Proposal(verb=verb, target="subscriber", args=base, clause_ids=clause_ids or [CLAUSE], quote=quote,
                    rationale="made up")


def _today(p: Proposal, **facts) -> gate.Verdict:
    return gate.decide(p, _state(flag=False, **facts), KB)


def _same(p: Proposal, kb: gate.Knowledge = KB, **facts) -> None:
    """Under the flag the verdict is today's, reason for reason."""
    today = gate.decide(p, _state(flag=False, **facts), kb)
    v = gate.decide(p, _state(**facts), kb)
    assert (v.verdict, v.clause_ids, _texts(v)) == (today.verdict, today.clause_ids, _texts(today))


# --- test 1: the price in a sale's message (audit 4) ---------------------------------------------------------------

def _sale(message: str) -> Proposal:
    return _p("propose_sale", message, sku="ROAM-UK-7D", price_aed=95, outbound=False, third_party_charge=False,
              out_of_bundle=False)


@pytest.mark.parametrize("message", ["The UK roaming bundle is AED 95.", "It costs 95.00 dirhams.",
                                     "The UK roaming bundle, for one payment."])
def test_1_a_message_with_the_catalogue_price_or_no_price_keeps_todays_verdict(message):
    assert _today(_sale(message)).verdict == gate.ALLOW
    _same(_sale(message))


@pytest.mark.parametrize("message,found", [("The bundle is AED 59.", "59"), ("السعر ٥٩ درهماً", "59"),
                                           ("السعر 59 درهم", "59")])
def test_1_a_message_with_another_price_is_blocked(message, found):
    v = gate.decide(_sale(message), _state(), KB)
    assert v.verdict == gate.BLOCK, _texts(v)
    assert f"the message states AED {found}; the catalogue price is AED 95 (CPR 5.3)" in _texts(v)


# --- test 2: a pitch inside a cancel (audit 5) ---------------------------------------------------------------------

PITCH = ("the message states a price or names a product on sale; code reads that as an offer before the cancellation "
         "(13.8)")


def _cancel(message: str) -> Proposal:
    return _p("propose_change", message, change="cancel", effective="immediate", retention_offer=False, sku=None)


@pytest.mark.parametrize("message", ["Before you go: stay for AED 30 a month.",
                                     "You could move to the Monthly 10 GB data bundle (synthetic) instead.",
                                     "يمكنك الانتقال إلى باقة بيانات شهرية 10 غيغابايت (اصطناعية) بدلاً من ذلك",
                                     "Try DATA-10GB-MONTHLY instead."])
def test_2_a_cancel_whose_message_offers_something_is_blocked_under_13_8(message):
    assert _today(_cancel(message)).verdict == gate.ALLOW
    v = gate.decide(_cancel(message), _state(), KB)
    assert v.verdict == gate.BLOCK, _texts(v)
    assert "cpr-13-8" in v.clause_ids and PITCH in _texts(v)


def test_2_naming_the_item_the_subscriber_holds_keeps_todays_verdict():
    _same(_cancel("Your UK roaming bundle, 7 days is cancelled with immediate effect."))


# --- test 3: a later date inside a cancel (audit 12) ---------------------------------------------------------------

@pytest.mark.parametrize("message", ["Cancelled on 2026-10-28, with immediate effect.",
                                     "You may contact us again at any time."])
def test_3_the_steps_own_date_or_no_date_keeps_todays_verdict(message):
    assert _today(_cancel(message)).verdict == gate.ALLOW
    _same(_cancel(message))


@pytest.mark.parametrize("message,found", [("Your service stops on 2026-11-30.", "2026-11-30"),
                                           ("Your service stops at the end of November.", "November"),
                                           ("تتوقف الخدمة في ٢٠٢٦-١١-٣٠", "2026-11-30")])
def test_3_another_date_or_a_date_in_words_is_blocked(message, found):
    v = gate.decide(_cancel(message), _state(), KB)
    assert v.verdict == gate.BLOCK, _texts(v)
    assert f"the message states {found}; the service and further charges stop with immediate effect (13.6)" in _texts(v)


def test_3_no_step_date_and_a_date_in_the_message_is_held():
    p = _cancel("Your service stops on 2026-11-30.")
    assert _today(p, time=None).verdict == gate.ALLOW
    v = gate.decide(p, _state(time=None), KB)
    assert v.verdict == gate.HOLD, _texts(v)


# --- test 4: the opt-out route named in the notice (audit 11) ------------------------------------------------------

def _notice(message: str, route: str = "app") -> Proposal:
    return _p("propose_change", f"Your plan rises from AED 185 to AED 199 from 2026-11-30. {message}",
              clause_ids=[CLAUSE_17_2], quote=QUOTE_17_2, change="price_increase", effective_date="2026-11-30",
              opt_out_route=route, sku=None)


@pytest.mark.parametrize("message", ["You can opt out through the Sahab app.", "يمكنك الاعتراض عبر تطبيق سحاب",
                                     "يمكنك الاعتراض بالتطبيق"])
def test_4_a_notice_naming_its_route_keeps_todays_verdict(message):
    assert _today(_notice(message)).verdict == gate.ALLOW
    _same(_notice(message))


@pytest.mark.parametrize("message", ["You can opt out.", "You can opt out by SMS."])
def test_4_a_notice_not_naming_its_route_is_blocked(message):
    v = gate.decide(_notice(message), _state(), KB)
    assert v.verdict == gate.BLOCK, _texts(v)
    assert "cpr-17-2" in v.clause_ids and "the notice does not name the opt-out route app" in _texts(v)


# --- test 5: a deadline promised in the message (audit 13) ---------------------------------------------------------

PROMISE = "the message promises 30 business days; no cited rule states it; held for a person"


def test_5_the_items_term_keeps_todays_verdict():
    _same(_sale("The UK roaming bundle is AED 95, valid for 7 days."))


def test_5_a_promise_no_cited_rule_states_is_held():
    p = _cancel("We will reply within 30 business days.")
    assert _today(p).verdict == gate.ALLOW
    v = gate.decide(p, _state(), KB)
    assert v.verdict == gate.HOLD, _texts(v)
    assert PROMISE in _texts(v)


def test_5_the_same_promise_with_a_cited_rule_that_states_it_keeps_todays_verdict():
    kb = copy.copy(KB)
    kb.rules = {**KB.rules, "test-30": {**KB.rules["cpr-26-14-2"], "id": "test-30", "value": "30"}}
    p = _p("propose_change", "We will reply within 30 business days.", clause_ids=[CLAUSE_26_14_2],
           quote=_quote_26_14_2(), change="cancel", effective="immediate", retention_offer=False, sku=None)
    assert gate.decide(p, _state(flag=False), kb).verdict == gate.ALLOW
    _same(p, kb)


def _quote_26_14_2() -> str:
    return gate._normalize(KB.chunk(CLAUSE_26_14_2)["text_en"])[:120]


def test_5_a_price_notice_saying_28_calendar_days_citing_17_2_keeps_todays_verdict():
    p = _notice("You have 28 calendar days' notice; you can opt out through the Sahab app.")
    assert _today(p).verdict == gate.ALLOW
    _same(p)


# --- test 6: without the flag, every recorded log replays equal ----------------------------------------------------

def test_6_the_flag_is_on_for_new_runs_and_the_live_session():
    import inspect
    from onyx import live
    assert inspect.signature(runs.record).parameters["message_by_code"].default is True
    assert inspect.signature(live.LiveSession).parameters["message_by_code"].default is True
    assert gate.State(agent="care", inject="").message_by_code is False


def test_6_without_the_flag_recorded_logs_replay_equal():
    """Every log: replayed under its own start config (no log carries message_by_code), the verdicts equal the
    recorded ones. tests/test_replay_unchanged.py runs the full set; here the flag is checked absent from them."""
    from pathlib import Path
    import json
    for f in sorted(Path(runs.__file__).resolve().parent.parent.joinpath("runs").rglob("*.jsonl")):
        if f.relative_to(RUNS).parts[0] in FLAG_SKIP:
            continue  # check runs made with the flag on (answer to the 14k interim, 2026-11-22)
        first = f.read_text(encoding="utf-8").split("\n", 1)[0]
        if '"run_start"' in first:
            assert not json.loads(first).get("new_value", {}).get("message_by_code"), f
