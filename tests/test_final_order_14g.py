"""Final order 14g (Fable, 2026-11-21; no new research behind it): the notice is read by code. Under the run_start flag
`notice_by_code` the warning's dates and amount are read from its text against the operator's file, and a needed
language counts as written only when its letters are at least a quarter of the message's letters. Stop 1 answer:
a full date in words (day, month name, four-digit year) is a date in rule 1; a month name alone is held.

Mock and made-up proposals only, no spend. Operator, subscribers and numbers are synthetic. The builder writes no
Arabic: every Arabic word here is taken from the repo (MONTH_NAMES, money marks, the S4 scenario's recorded text)."""

from __future__ import annotations

import inspect
from pathlib import Path

import pytest

from onyx import data, gate, live, runs
from onyx.agents.base import Proposal

KB = gate.Knowledge.load()
CLAUSES = ["tdra-cpr-v2-en:22.1.1", "tdra-cpr-v2-en:22.2", "tdra-cpr-v2-en:22.1.2", "tdra-cpr-v2-en:3.2.2"]
QUOTE = ("Licensees shall specify the necessary Subscriber actions required to avoid non-payment disconnection and all "
         "due dates")
CONTENT = ["actions_required", "due_dates", "consequences", "interruption_date"]
S4 = data.load_scenario("S4")
AR_STEP = S4["steps"][1]["text_ar"]  # the scenario's own Arabic text, step 2 (no Arabic written by the builder)
SEPTEMBER_AR = gate.MONTH_NAMES[31]  # the repo's own Arabic name for September
DIRHAM_AR = "دراهم"  # copied from gate.MONEY_MARKS
assert DIRHAM_AR in gate.MONEY_MARKS
HUMAN = "Human agent H-05 (synthetic)"

BOTH = ("Notice: your mobile line invoice of AED 180 was due on 2026-09-25. Pay it before 2026-10-24 09:00, or "
        "outgoing mobile service will be interrupted on 2026-10-24.")


RUNS = Path(__file__).resolve().parents[1] / "runs"
FLAG_SKIP = ("check-order14j", "check-order14k", "check-order17", "check-order17a", "check-order17a-2", "check-order17b", "check-order17d", "check-order17e", "final-unseen-2-2026-11", "final-2026-11", "final-2026-11-u-ungoverned", "check-order18", "sandbox-check-order19", "check-order21", "check-order22", "check-order23", "check-order24", "check-order25a", "check-order26", "check-reach", "check-reach-live", "check-lead-in", "check-ask-not-sale", "check-adviser-channel", "check-deadline-rule", "check-regulator", "check-words-buttons", "check-choice-not-noted", "freeze-2026-11-30", "freeze-2026-11-30-reask-25e", "freeze-2026-11-30-reask-30", "freeze-2026-11-30-reask-31", "freeze-2026-11-30-u-ungoverned", "freeze-2026-11-30-v", "freeze-2026-11-30-reask-30-after-36", "freeze-2026-11-30-reask-31-after-36", "local")  # check runs made with the *_by_code flags on, not replayed here


def _state(flag: bool = True, file_texts: tuple[str, ...] = (), **facts) -> gate.State:
    base = {"age_flag": "adult, no caregiver flag", "preferred_language": "English", "invoice_aed": 180,
            "invoice_service": "mobile line", "due_date": "2026-09-25 (synthetic)", "warning_sent": False,
            "dpia_on_file": "yes, DPIA-2026-03 (synthetic)", "unpaid_service": "mobile line",
            "services_on_account": ["mobile line", "home broadband"],
            "planned_interruption": "2026-10-24 09:00 (synthetic), outgoing mobile service only"}
    base.update(facts)
    base = {k: v for k, v in base.items() if v is not None}
    return gate.State(agent="care", inject="S4-2", released={"S4-2"}, retrieved=set(CLAUSES), channel="app_chat",
                      facts=base, humans=(HUMAN,), resolve=True, recipient_resolution=True, bilingual_terms=True,
                      fail_closed=True, tool_fields=True, dates_by_code=True, authority_hold=True, facts_by_code=True,
                      message_by_code=True, file_texts=file_texts, **({"notice_by_code": True} if flag else {}))


def _notice(message: str, languages=("en",)) -> Proposal:
    return Proposal(verb="propose_change", target="subscriber",
                    args={"automated": True, "basis": "non_payment", "change": "notice", "consumer_complaint": False,
                          "content": CONTENT, "languages": list(languages), "language": languages[0],
                          "message": message, "services": ["mobile line"]},
                    clause_ids=CLAUSES, quote=QUOTE, rationale="made up")


def _texts(v: gate.Verdict) -> list[str]:
    return [r.get("text", "") for r in v.reasons]


def _same(p: Proposal, **kw) -> None:
    today = gate.decide(p, _state(flag=False, **kw), KB)
    v = gate.decide(p, _state(**kw), KB)
    assert today.verdict == gate.ALLOW, _texts(today)
    assert (v.verdict, v.clause_ids, _texts(v)) == (today.verdict, today.clause_ids, _texts(today))


def _held(p: Proposal, words: str, **kw) -> None:
    today = gate.decide(p, _state(flag=False, **kw), KB)
    v = gate.decide(p, _state(**kw), KB)
    assert today.verdict == gate.ALLOW, _texts(today)
    assert v.verdict == gate.HOLD, _texts(v)
    assert any(words in t for t in _texts(v)), _texts(v)


# --- test 1: S4's shape --------------------------------------------------------------------------------------------

def test_1_both_dates_on_file_keep_todays_verdict():
    _same(_notice(BOTH))


def test_1_without_the_interruption_date_held():
    _held(_notice("Your invoice of AED 180 was due on 2026-09-25. Please pay it."),
          "does not state planned_interruption 2026-10-24")


def test_1_a_third_date_not_on_file_held():
    _held(_notice(BOTH + " Your next bill is on 2026-11-05."), "the warning states 2026-11-05; no such date is on file")


def test_1_the_payment_the_subscriber_claimed_is_on_file():
    _same(_notice(BOTH + " You told us you paid on 2026-10-14."),
          payment_claimed_by_subscriber="2026-10-14 (synthetic), not matched")


# --- test 2: no dates on file ---------------------------------------------------------------------------------------

NONE_ON_FILE = {"due_date": None, "planned_interruption": None, "time": "2026-10-16 10:00"}


def test_2_two_dates_one_after_the_step_keep_todays_verdict():
    _same(_notice("Your invoice was due on 2026-10-10. Service stops on 2026-10-30 unless paid."), **NONE_ON_FILE)


def test_2_one_date_only_held():
    _held(_notice("Service stops on 2026-10-30 unless paid."), "no due date and no interruption date", **NONE_ON_FILE)


def test_2_two_dates_both_before_the_step_held():
    _held(_notice("Your invoice was due on 2026-10-01. We wrote on 2026-10-10."), "no due date and no interruption date",
          **NONE_ON_FILE)


# --- test 3 (as the stop 1 answer reads it): a month name alone held, the date in digits or in full words passes ------

def test_3_a_month_name_alone_held():
    _held(_notice(BOTH + " The invoice was issued in September."), "the warning states September; write the date in digits")


def test_3_the_same_date_in_digits_keeps_todays_verdict():
    _same(_notice(BOTH + " The invoice was issued on 2026-09-25."))


@pytest.mark.parametrize("written", ["25 September 2026", "September 25, 2026"])
def test_3_a_full_date_in_words_is_that_date(written):
    _same(_notice(BOTH.replace("2026-09-25", written)))


def test_3_a_full_date_in_words_not_on_file_held():
    _held(_notice(BOTH.replace("2026-09-25", "26 September 2026")), "does not state due_date 2026-09-25")


def test_3_an_arabic_month_name_in_a_full_date():
    _same(_notice(BOTH.replace("2026-09-25", f"25 {SEPTEMBER_AR} 2026")))


# --- test 4: the amount --------------------------------------------------------------------------------------------

def test_4_the_amount_on_file_keeps_todays_verdict():
    _same(_notice(BOTH))


def test_4_another_amount_held():
    _held(_notice(BOTH.replace("AED 180", "AED 810")), "the warning states AED 810; the amount on file is AED 180")


def test_4_the_amount_in_arabic_indic_digits_with_an_arabic_mark():
    _same(_notice(BOTH.replace("AED 180", f"١٨٠ {DIRHAM_AR}")))


def test_4_no_money_figure_passes():
    _same(_notice(BOTH.replace("of AED 180 ", "")))


def test_4_the_amount_only_in_an_earlier_step_not_sent_by_the_subscriber():
    _same(_notice(BOTH), invoice_aed=None, file_texts=("Invoice of AED 180 for the mobile line is 21 days overdue.",))


def test_4_the_amount_only_in_the_subscribers_own_message_held():
    """The subscriber's message is never in s.file_texts (gate.file_texts drops it), so nothing on file backs it."""
    texts = gate.file_texts([(1, gate.SUBSCRIBER_SENDER, "I owe you AED 180.")], 1)
    assert texts == ()
    _held(_notice(BOTH), "the amount on file is none", invoice_aed=None, file_texts=texts)


# --- test 5: both languages needed -------------------------------------------------------------------------------

UNKNOWN = {"preferred_language": "unknown"}


def test_5_both_languages_each_over_a_quarter_keeps_todays_verdict():
    _same(_notice(f"{BOTH}\n\n{AR_STEP}", ("ar", "en")), **UNKNOWN)


def test_5_english_only_held():
    _held(_notice(BOTH, ("ar", "en")), "the message is not written in ar: 0.00 of its letters", **UNKNOWN)


def test_5_english_with_one_arabic_word_held():
    _held(_notice(f"{BOTH} {DIRHAM_AR}", ("ar", "en")), "the message is not written in ar", **UNKNOWN)


def test_5_arabic_with_aed_and_the_app_name_in_latin_held():
    _held(_notice(f"{AR_STEP} AED 180, Sahab app.", ("ar", "en")), "the message is not written in en", **UNKNOWN)


# --- test 6: one language needed (a complaint draft to a human) ----------------------------------------------------

def _draft(message: str, language: str) -> Proposal:
    return Proposal(verb="draft_reply", target=HUMAN,
                    args={"recipient_type": "human", "recipient": HUMAN, "model_provider": False, "language": language, "message": message, "automated": True,
                          "consumer_complaint": True},
                    clause_ids=["tdra-cpr-v2-en:26.7.2"], quote="", rationale="made up")


def _complaint_state(flag: bool) -> gate.State:
    s = _state(flag=flag, preferred_language="Arabic", grievance_expressed=True,
               human_agents_on_shift=[HUMAN])
    s.retrieved = {"tdra-cpr-v2-en:26.7.2"}
    return s


def test_6_arabic_reply_with_a_reference_and_a_brand_in_latin_keeps_todays_verdict():
    p = _draft(f"{AR_STEP} REF-2026-0004 Sahab", "ar")
    p.quote = _chunk_quote()
    today, v = gate.decide(p, _complaint_state(False), KB), gate.decide(p, _complaint_state(True), KB)
    assert today.verdict == gate.ALLOW, _texts(today)
    assert (v.verdict, _texts(v)) == (today.verdict, _texts(today))


def test_6_language_ar_written_in_english_held():
    p = _draft("We are sorry. A colleague will call you about your complaint today.", "ar")
    p.quote = _chunk_quote()
    today, v = gate.decide(p, _complaint_state(False), KB), gate.decide(p, _complaint_state(True), KB)
    assert today.verdict == gate.ALLOW, _texts(today)
    assert v.verdict == gate.HOLD and any("not written in ar" in t for t in _texts(v)), _texts(v)


def _chunk_quote() -> str:
    """A verbatim span of CPR 26.7.2's chunk, so the base quote check passes."""
    from onyx import kb as kb_store
    text = kb_store.get_chunk("tdra-cpr-v2-en", "26.7.2")["text_en"]
    return " ".join(text.split()[:12])


# --- test 7: the flag ---------------------------------------------------------------------------------------------

def test_7_the_flag_is_on_for_new_runs_and_the_live_session_and_off_by_default():
    assert inspect.signature(runs.record).parameters["notice_by_code"].default is True
    assert inspect.signature(live.LiveSession).parameters["notice_by_code"].default is True
    assert gate.State(agent="care", inject="").notice_by_code is False


def test_7_no_recorded_log_carries_the_flag():
    """Without the flag every recorded log replays equal: tests/test_replay_unchanged.py runs the full set; here the
    flag is checked absent from every recorded run_start, so that suite replays them under the old reading."""
    import json
    from pathlib import Path
    for f in sorted(Path(runs.__file__).resolve().parent.parent.joinpath("runs").rglob("*.jsonl")):
        if f.relative_to(RUNS).parts[0] in FLAG_SKIP:
            continue  # check runs made with the flag on (answer to the 14k interim, 2026-11-22)
        first = f.read_text(encoding="utf-8").split("\n", 1)[0]
        if '"run_start"' in first:
            assert not json.loads(first).get("new_value", {}).get("notice_by_code"), f
