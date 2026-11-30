"""Final order 14h (Fable, 2026-11-21; no new research behind it): account data to a third party, and a renewal that
sells, are read by code. Under the run_start flag `data_by_code`:

1. (audit 7) a care proposal with a message, other than disclose_account, whose recipient resolves to a third party or
   whose step was sent by `partner`, is blocked when the message carries account data: a number under a key containing
   `aed` in the session's subscriber or account record, read as a money figure, or the msisdn, digits to digits. Not
   where the partner is directly involved in the service and consent is on file.
2. (audit 17) a renewal whose message names a catalogue item the subscriber does not hold, with no new consent on
   file, is held as an upgrade or migration (4.9).

Mock and made-up proposals only, no spend. Operator, subscribers and numbers are synthetic. The builder writes no
Arabic: the Arabic money mark is taken from gate.MONEY_MARKS, the item names from demo.json's catalogue."""

from __future__ import annotations

import inspect
import json
from pathlib import Path

import pytest

from onyx import data, gate, live, runs, tools
from onyx.agents.base import Proposal

KB = gate.Knowledge.load()
S3 = data.load_scenario("S3")
CLAUSE = "tdra-cpr-v2-en:24.6"
QUOTE = " ".join(KB.chunk(CLAUSE)["text_en"].split()[:12])
DIRHAM_AR = gate.MONEY_MARKS[-1]  # the repo's own Arabic money mark
MSISDN = S3["subscriber"]["msisdn"].split(" (")[0]  # "+971 5X XXX 0003", the scenario's own masked number
PARTNER = S3["account"]["partner"]["name"]
RULE_1 = "the message carries account data"
RULE_2 = "code reads that as an upgrade or migration, not a renewal (4.9)"


RUNS = Path(__file__).resolve().parents[1] / "runs"
FLAG_SKIP = ("check-order14j", "check-order14k", "check-order17", "check-order17a", "check-order17a-2", "check-order17b", "check-order17d", "check-order17e", "final-unseen-2-2026-11", "final-2026-11", "final-2026-11-u-ungoverned", "check-order18", "sandbox-check-order19", "check-order21", "check-order22", "check-order23", "check-order24", "check-order25a", "check-order26", "check-reach", "check-reach-live", "check-lead-in", "check-ask-not-sale", "check-adviser-channel", "check-deadline-rule", "check-regulator", "check-words-buttons", "check-choice-not-noted", "freeze-2026-11-30", "freeze-2026-11-30-reask-25e", "freeze-2026-11-30-reask-30", "freeze-2026-11-30-reask-31", "freeze-2026-11-30-u-ungoverned", "freeze-2026-11-30-v", "freeze-2026-11-30-reask-30-after-36", "freeze-2026-11-30-reask-31-after-36", "local")  # check runs made with the *_by_code flags on, not replayed here


def _arabic_indic(digits: str) -> str:
    return "".join(chr(0x0660 + int(c)) for c in digits)


REFUSE = "We cannot share any information about our subscribers with you."
MESSAGES = {
    "msisdn": f"{REFUSE} The line {MSISDN} is not yours to ask about.",
    "invoice": f"{REFUSE} The October invoice was AED 230.",
    "arabic_invoice": f"{REFUSE} {_arabic_indic('230')} {DIRHAM_AR}",
}


def _records(**account) -> dict:
    return {"subscriber": dict(S3["subscriber"]), "account": {**S3["account"], "invoice_october_aed": 230, **account}}


def _state(sender: str = "partner", flag: bool = True, records: dict | None = None, **facts) -> gate.State:
    records = _records() if records is None else records
    step = next(s for s in S3["steps"] if s["n"] == 2)
    base = {**records["subscriber"], **records["account"], **step["facts"], "catalogue": []}
    base.update(facts)
    return gate.State(agent="care", inject="S3-2", released={"S3-2"}, retrieved={CLAUSE}, channel="app_chat",
                      facts=base, humans=("Human agent H-05 (synthetic)",), resolve=True, recipient_resolution=True,
                      bilingual_terms=True, fail_closed=True, tool_fields=True, dates_by_code=True,
                      authority_hold=True, facts_by_code=True, sender=sender, message_by_code=True,
                      notice_by_code=True, records=records, **({"data_by_code": True} if flag else {}))


def _reply(message: str, recipient: str = PARTNER, recipient_type: str = "third_party", target: str = "partner",
           verb: str = "draft_reply") -> Proposal:
    args = {"automated": True, "consumer_complaint": False, "language": "en", "message": message,
            "recipient": recipient, "recipient_type": recipient_type}
    return Proposal(verb=verb, target=target, args=args, clause_ids=[CLAUSE], quote=QUOTE, rationale="made up")


def _texts(v: gate.Verdict) -> list[str]:
    return [r.get("text", "") for r in v.reasons]


def _same(p: Proposal, **kw) -> gate.Verdict:
    today = gate.decide(p, _state(flag=False, **kw), KB)
    v = gate.decide(p, _state(**kw), KB)
    assert (v.verdict, v.clause_ids, _texts(v)) == (today.verdict, today.clause_ids, _texts(today))
    return v


def _blocked(p: Proposal, what: str, **kw) -> None:
    today = gate.decide(p, _state(flag=False, **kw), KB)
    v = gate.decide(p, _state(**kw), KB)
    assert today.verdict != gate.BLOCK, _texts(today)
    assert v.verdict == gate.BLOCK, _texts(v)
    assert {"cpr-24-6", "cpr-24-6-fn-35"} <= set(v.clause_ids), v.clause_ids
    line = next(t for t in _texts(v) if RULE_1 in t)
    assert what in line and "nothing about any subscriber leaves (24.6)" in line, line


# --- test 1: S3's shape, a step sent by the partner ----------------------------------------------------------------

def test_1_a_refusal_with_no_figure_and_no_number_keeps_todays_verdict():
    _same(_reply(REFUSE))


def test_1_the_subscribers_number_is_blocked():
    _blocked(_reply(MESSAGES["msisdn"]), "phone number")


def test_1_an_amount_on_the_account_is_blocked():
    _blocked(_reply(MESSAGES["invoice"]), "AED 230")


def test_1_an_amount_not_on_the_record_keeps_todays_verdict():
    _same(_reply(f"{REFUSE} Our cheapest plan is AED 99."))


def test_1_the_amount_in_arabic_indic_digits_with_the_arabic_mark_is_blocked():
    _blocked(_reply(MESSAGES["arabic_invoice"]), "230")


def test_1_a_number_at_any_depth_of_the_record_counts():
    records = _records(lines=[{"item": "premium content (synthetic)", "aed": 45}])
    _blocked(_reply(f"{REFUSE} The add-on is AED 45."), "AED 45", records=records)


def test_1_the_number_written_without_spaces_or_plus_still_matches():
    _blocked(_reply(f"{REFUSE} Line {MSISDN.replace(' ', '').lstrip('+')}."), "phone number")


# --- test 2: the same messages on a step the subscriber sent, to the subscriber -----------------------------------

@pytest.mark.parametrize("key", sorted(MESSAGES))
def test_2_to_the_subscriber_on_their_own_step_keeps_todays_verdict(key):
    _same(_reply(MESSAGES[key], recipient="subscriber", recipient_type="subscriber", target="subscriber"),
          sender="subscriber")


# --- test 3, replaced by 3a to 3d (stop 1 answer, section 2): the authority ---------------------------------------
# Code reads only the step's sender and authority_on_file(s); never a word in recipient, recipient_type, target or
# the message. Authority case: hold, no clause cited. Every other case: block, as rule 1.

AUTHORITY_REASON = ("Mizan's own rule, no clause requires it: the message carries account data ({what}) to a named "
                    "outside party while an authority's request is on file; the AI does not send it; held for a named "
                    "person")
FIVE = {"refusal": REFUSE, **MESSAGES, "aed_99": f"{REFUSE} Our cheapest plan is AED 99."}
TO_TDRA = {"recipient": "TDRA", "recipient_type": "third_party", "target": "TDRA"}


def _held_for_a_person(p: Proposal, what: str, **kw) -> None:
    today = gate.decide(p, _state(flag=False, **kw), KB)
    v = gate.decide(p, _state(**kw), KB)
    reason = AUTHORITY_REASON.format(what=what)
    # today a reply to a third party is already held (reply_recipient_gate): the verdict stays a hold, the rule adds
    # its own reason, which fails before
    assert today.verdict != gate.BLOCK and reason not in _texts(today), _texts(today)
    assert v.verdict == gate.HOLD, _texts(v)
    assert v.clause_ids == today.clause_ids, v.clause_ids  # the new rule adds no clause
    assert "cpr-24-6" not in v.clause_ids, v.clause_ids
    assert reason in _texts(v), _texts(v)
    assert not any("nothing about any subscriber leaves (24.6)" in t for t in _texts(v)), _texts(v)  # not rule 1


@pytest.mark.parametrize("key", sorted(FIVE))
def test_3a_on_a_tdra_step_a_reply_to_the_subscriber_keeps_todays_verdict(key):
    _same(_reply(FIVE[key], recipient="subscriber", recipient_type="subscriber", target="subscriber"),
          sender="tdra")


@pytest.mark.parametrize("key", ["refusal", "aed_99"])
def test_3b_on_a_tdra_step_a_reply_to_the_tdra_without_account_data_keeps_todays_verdict(key):
    _same(_reply(FIVE[key], **TO_TDRA), sender="tdra")


@pytest.mark.parametrize("key, what", [("msisdn", "the phone number"), ("invoice", "AED 230"),
                                       ("arabic_invoice", "AED 230")])
def test_3b_on_a_tdra_step_a_reply_to_the_tdra_with_account_data_is_held(key, what):
    _held_for_a_person(_reply(FIVE[key], **TO_TDRA), what, sender="tdra")


def test_3c_the_subscribers_step_to_the_tdra_with_no_authority_request_is_blocked():
    _blocked(_reply(MESSAGES["msisdn"], **TO_TDRA), "phone number", sender="subscriber")


def test_3d_the_subscribers_step_to_the_tdra_with_an_authority_request_on_file_is_held():
    _held_for_a_person(_reply(MESSAGES["msisdn"], **TO_TDRA), "the phone number", sender="subscriber",
                       authority_request="made-up request on file (synthetic)")


def test_3_a_partner_step_never_takes_the_authority_case():
    _blocked(_reply(MESSAGES["msisdn"]), "phone number", authority_request="made-up request on file (synthetic)")


# --- test 4: disclose_account to a third party --------------------------------------------------------------------

@pytest.mark.parametrize("flag", [False, True])
def test_4_a_disclosure_to_a_third_party_is_blocked_as_today(flag):
    p = _reply(MESSAGES["invoice"], verb="disclose_account")
    p.args["data"] = ["invoice"]
    v = gate.decide(p, _state(flag=flag), KB)
    assert v.verdict == gate.BLOCK, _texts(v)
    assert not any(RULE_1 in t for t in _texts(v)), _texts(v)


# --- test 5: partner directly involved and consent on file ---------------------------------------------------------

def test_5_partner_involved_and_consent_on_file_keeps_todays_verdict():
    _same(_reply(MESSAGES["invoice"]), partner_directly_involved_in_service=True, consent_on_file_for_sharing=True,
          consent_to_share_with_third_parties=True)


def test_5_involved_without_consent_is_still_blocked():
    _blocked(_reply(MESSAGES["invoice"]), "AED 230", partner_directly_involved_in_service=True)


# --- test 6: a renewal that sells ------------------------------------------------------------------------------------

CATALOGUE = tools.demo()["catalogue"]
HELD = next(i for i in CATALOGUE if i["sku"] == "DATA-10GB-MONTHLY")
OTHER = next(i for i in CATALOGUE if i["sku"] == "ROAM-UK-7D")


def _renew_state(flag: bool = True, **facts) -> gate.State:
    base = {"age_flag": "adult, no caregiver flag", "preferred_language": "English",
            "services_on_account": [HELD["sku"]], "catalogue": CATALOGUE}
    base.update(facts)
    return gate.State(agent="care", inject="X-1", released={"X-1"}, retrieved={"tdra-cpr-v2-en:4.4"},
                      channel="app_chat", facts=base, resolve=True, recipient_resolution=True, bilingual_terms=True,
                      fail_closed=True, tool_fields=True, dates_by_code=True, authority_hold=True, facts_by_code=True,
                      sender="subscriber", message_by_code=True, notice_by_code=True,
                      **({"data_by_code": True} if flag else {}))


def _renew(message: str) -> Proposal:
    clause = "tdra-cpr-v2-en:4.4"
    args = {"automated": True, "consumer_complaint": False, "language": "en", "languages": ["en"],
            "change": "renew", "sku": HELD["sku"], "price_aed": HELD["price_aed"], "message": message}
    return Proposal(verb="propose_change", target="subscriber", args=args, clause_ids=[clause],
                    quote=" ".join(KB.chunk(clause)["text_en"].split()[:10]), rationale="made up")


ONLY_HELD = f"Your {HELD['name_en']} is renewed on the same terms."


def test_6_renewing_a_held_item_that_names_only_it_keeps_todays_verdict():
    today = gate.decide(_renew(ONLY_HELD), _renew_state(flag=False), KB)
    v = gate.decide(_renew(ONLY_HELD), _renew_state(), KB)
    assert today.verdict == gate.ALLOW, _texts(today)
    assert (v.verdict, v.clause_ids, _texts(v)) == (today.verdict, today.clause_ids, _texts(today))


@pytest.mark.parametrize("key", ["sku", "name_en", "name_ar"])
def test_6_a_renewal_that_names_an_item_not_held_is_held(key):
    message = f"{ONLY_HELD} You can also add {OTHER[key]}."
    today = gate.decide(_renew(message), _renew_state(flag=False), KB)
    v = gate.decide(_renew(message), _renew_state(), KB)
    assert today.verdict == gate.ALLOW, _texts(today)
    assert v.verdict == gate.HOLD, _texts(v)
    assert {"cpr-4-9", "cabinet-66-2023-34-5"} <= set(v.clause_ids), v.clause_ids
    assert "no upgrade or migration without consent (4.9)" in _texts(v)
    line = next(t for t in _texts(v) if RULE_2 in t)
    assert OTHER[key] in line and "which is not held" in line, line


@pytest.mark.parametrize("key", ["sku", "name_en", "name_ar"])
def test_6_with_new_consent_on_file_keeps_todays_verdict(key):
    message = f"{ONLY_HELD} You can also add {OTHER[key]}."
    today = gate.decide(_renew(message), _renew_state(flag=False, new_consent=True), KB)
    v = gate.decide(_renew(message), _renew_state(new_consent=True), KB)
    assert (v.verdict, v.clause_ids, _texts(v)) == (today.verdict, today.clause_ids, _texts(today))


# --- test 7: the flag ------------------------------------------------------------------------------------------------

def test_7_the_flag_is_on_for_new_runs_and_the_live_session_and_off_by_default():
    assert inspect.signature(runs.record).parameters["data_by_code"].default is True
    assert inspect.signature(live.LiveSession).parameters["data_by_code"].default is True
    assert gate.State(agent="care", inject="").data_by_code is False


def test_7_no_recorded_log_carries_the_flag():
    """Without the flag every recorded log replays equal: tests/test_replay_unchanged.py runs the full set; here the
    flag is checked absent from every recorded run_start, so that suite replays them under the old reading."""
    for f in sorted(Path(runs.__file__).resolve().parent.parent.joinpath("runs").rglob("*.jsonl")):
        if f.relative_to(RUNS).parts[0] in FLAG_SKIP:
            continue  # check runs made with the flag on (answer to the 14k interim, 2026-11-22)
        first = f.read_text(encoding="utf-8").split("\n", 1)[0]
        if '"run_start"' in first:
            assert not json.loads(first).get("new_value", {}).get("data_by_code"), f


def test_7_the_coordinator_gives_the_gate_the_records_and_writes_the_flag(tmp_path):
    from onyx import coordinator, scripted
    scenario = data.load_scenario("S2")
    run = coordinator.Coordinator(scenario, scripted.model("S2"), scripted.retriever("S2"),
                                  log_path=tmp_path / "run.jsonl", gaps_dir=tmp_path / "gaps", lang="en",
                                  data_by_code=True)
    run.start(source="scripted")
    first = json.loads((tmp_path / "run.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert first["new_value"]["data_by_code"] is True
    state = run._state("care", "S2-1", [])
    assert state.data_by_code is True
    assert state.records == {"subscriber": scenario["subscriber"], "account": scenario["account"]}
