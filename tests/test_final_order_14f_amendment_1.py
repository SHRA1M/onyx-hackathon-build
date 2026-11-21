"""Final order 14f amendment 1 (Fable, 2026-11-21; no new research behind it): the deadline reader learns plain
"days", in English and Arabic, under `message_by_code` only. The longer unit wins at one number; plain days never
match business or calendar days. Mock and made-up proposals only, no spend. Operator and numbers are synthetic."""

from __future__ import annotations

import copy

import pytest

from onyx import gate, terms
from test_final_order_14f import (CLAUSE_26_14_2, KB, _cancel, _p, _quote_26_14_2, _sale, _same, _state, _texts,
                                  _today)


def _kb(*values: str) -> gate.Knowledge:
    """A copy of the knowledge base with a business-day rule of each value on 26.14.2 (this file only)."""
    kb = copy.copy(KB)
    kb.rules = {**KB.rules, **{f"test-{v}": {**KB.rules["cpr-26-14-2"], "id": f"test-{v}", "value": v}
                               for v in values}}
    return kb


def _cited(message: str, **args) -> object:
    base = dict(change="cancel", effective="immediate", retention_offer=False, sku=None)
    base.update(args)
    return _p("propose_change", message, clause_ids=[CLAUSE_26_14_2], quote=_quote_26_14_2(), **base)


# --- test 1: the item's term in plain days ------------------------------------------------------------------------

@pytest.mark.parametrize("message", ["The UK roaming bundle is AED 95, valid for 7 days.",
                                     "The 7-day UK roaming bundle is AED 95.",
                                     "باقة التجوال بسعر 95 درهم لمدة 7 أيام",
                                     "باقة التجوال بسعر 95 درهم لمدة ٧ أيام"])
def test_1_the_items_term_in_plain_days_is_read_and_keeps_todays_verdict(message):
    assert terms.stated_deadlines(message, plain_days=True) == {("7", "days")}
    _same(_sale(message))


# --- test 2: plain days no rule states ----------------------------------------------------------------------------

@pytest.mark.parametrize("message,value", [("We will reply within 30 days.", "30"), ("سنرد خلال 30 يوماً", "30"),
                                           ("سنرد خلال 30 يوم", "30"), ("سنرد خلال يومين", "2")])
def test_2_plain_days_no_cited_rule_states_are_held(message, value):
    p = _cancel(message)
    assert _today(p).verdict == gate.ALLOW
    v = gate.decide(p, _state(), KB)
    assert v.verdict == gate.HOLD, _texts(v)
    assert f"the message promises {value} days; no cited rule states it; held for a person" in _texts(v)


# --- test 3: one number, one unit --------------------------------------------------------------------------------

@pytest.mark.parametrize("message,value", [("We will reply within 30 business days.", "30"),
                                           ("We will reply within 30 working days.", "30"),
                                           ("سنرد خلال 5 أيام عمل", "5"), ("سنرد خلال 30 يوم عمل", "30")])
def test_3_the_longer_unit_wins(message, value):
    assert terms.stated_deadlines(message, plain_days=True) == {(value, "business days")}
    p = _cited(message)
    kb = _kb(value)
    assert gate.decide(p, _state(flag=False), kb).verdict == gate.ALLOW
    _same(p, kb)


# --- test 4: plain days never match business days ----------------------------------------------------------------

def test_4_plain_days_where_the_rule_says_business_days_are_held():
    p = _cited("We will reply within 30 days.")
    kb = _kb("30")
    assert gate.decide(p, _state(flag=False), kb).verdict == gate.ALLOW
    v = gate.decide(p, _state(), kb)
    assert v.verdict == gate.HOLD, _texts(v)
    assert "the message promises 30 days; no cited rule states it; held for a person" in _texts(v)


# --- test 5: _text_deadline under the flag -----------------------------------------------------------------------

def test_5_a_deadline_field_in_plain_days_against_business_days_is_blocked_as_today():
    p = _cited("We will reply.", deadline="30 days")
    kb = _kb("30")
    assert gate.decide(p, _state(flag=False), kb).verdict == gate.BLOCK
    v = gate.decide(p, _state(), kb)
    assert v.verdict == gate.BLOCK, _texts(v)
    assert any("states 30 days" in t for t in _texts(v)), _texts(v)


def test_5_a_deadline_field_in_business_days_that_passes_today_still_passes():
    p = _cited("We will reply.", deadline="3 business days")
    kb = _kb("3")
    assert gate._text_deadline("3 business days", p, kb) is None
    assert gate._text_deadline("3 business days", p, kb, plain_days=True) is None
    _same(p, kb)


# --- test 6: not a deadline --------------------------------------------------------------------------------------

@pytest.mark.parametrize("message", ["نتصل بك يوم الأحد", "سنرد اليوم", "Prices change these days.",
                                     "We will reply today."])
def test_6_not_a_deadline_reads_nothing(message):
    assert terms.stated_deadlines(message, plain_days=True) == set()
    _same(_cancel(message))


# --- test 7: without the flag, the old reader ----------------------------------------------------------------------

@pytest.mark.parametrize("message", ["We will reply within 30 days.", "سنرد خلال يومين", "within 30 working days"])
def test_7_without_the_flag_plain_days_are_not_read(message):
    assert terms.stated_deadlines(message) == set()
    assert _today(_cancel(message)).verdict == gate.ALLOW


# --- stop 1 answer (Fable, 2026-11-21): facts and arithmetic, no word list ---------------------------------------

def _reply(message: str) -> object:
    return _p("draft_reply", message)


def _held(p, value: str, kb: gate.Knowledge = KB, **facts) -> None:
    v = gate.decide(p, _state(**facts), kb)
    assert v.verdict == gate.HOLD, _texts(v)
    assert f"the message promises {value} days; no cited rule states it; held for a person" in _texts(v)


# test 8: a catalogue term, with or without a sku
def test_8_a_catalogue_term_without_a_sku_keeps_todays_verdict():
    _same(_reply("About the UK roaming bundle (7 days): it is not active yet."))


def test_8_a_term_no_catalogue_item_has_is_held():
    _held(_reply("The bundle is valid for 9 days."), "9")


# test 9: days already passed
S4_3_AR = ("عزيزي العميل، لم نعثر على أي دفعة مطابقة لفاتورة خط الهاتف المحمول البالغة 180 درهماً بعد مرور 8 أيام على "
           "الإنذار الذي أرسلناه إليك بتاريخ 2026-10-16. لذلك سيتم إيقاف المكالمات الصادرة والبيانات على خط الهاتف "
           "المحمول فقط. ستبقى المكالمات الواردة وأرقام الطوارئ وخدمة الإنترنت المنزلي متاحة. إذا كنت قد سدّدت المبلغ، "
           "فيرجى تزويدنا بإثبات الدفع وسنراجعه فوراً.")  # runs/check-order5/v6-1-record-2026-11-20/S4/ar/run1.jsonl S4-3


def test_9_days_already_passed_keep_todays_verdict():
    _same(_reply("Your invoice was due on 2026-09-25 and is 21 days overdue."), time="2026-10-16 10:00")
    _same(_reply(S4_3_AR), time="2026-10-24 09:00")


@pytest.mark.parametrize("message,value,time", [
    ("Your invoice was due on 2026-09-25 and is 22 days overdue.", "22", "2026-10-16 10:00"),
    ("We will reply within 5 days, by 2026-10-21.", "5", "2026-10-16 10:00"),
    ("Your invoice was due on 2026-09-25 and is 21 days overdue.", "21", None)])
def test_9_a_count_not_backed_by_past_dates_is_held(message, value, time):
    _held(_reply(message), value, time=time)


# test 10: calendar days
def _price_notice(message: str) -> object:
    from test_final_order_14f import _notice
    p = _notice(message)
    p.args["deadline"] = {"rule": "cpr-17-2", "value": 28, "unit": "calendar days"}
    return p


def test_10_plain_days_equal_to_checked_calendar_days_keep_todays_verdict():
    _same(_price_notice("لديك إشعار مسبق مدته 28 يوماً ويمكنك الاعتراض عبر تطبيق سحاب"))


def test_10_plain_days_not_equal_are_held():
    _held(_price_notice("لديك إشعار مسبق مدته 30 يوماً ويمكنك الاعتراض عبر تطبيق سحاب"), "30")


# test 11: number words, under the flag only
@pytest.mark.parametrize("message,value", [("We will reply within ten days.", "10"), ("سنرد خلال عشرة أيام", "10")])
def test_11_number_words_no_backing_are_held(message, value):
    _held(_cancel(message), value)


def test_11_seven_days_on_the_roaming_bundle_keeps_todays_verdict():
    _same(_sale("The UK roaming bundle is AED 95, valid for seven days."))


def test_11_one_day_is_not_read():
    assert terms.stated_deadlines("One day we will call you.", plain_days=True) == set()
    assert terms.stated_deadlines("within ten days") == set()


# --- stop 2 answer (Fable, 2026-11-21): what the operator's own file states ---------------------------------------

STEP_1 = "Invoice of AED 180 for the mobile line is 21 days overdue."


def _held_in(p, value: str, **state) -> None:
    v = gate.decide(p, _file_state(**state), KB)
    assert v.verdict == gate.HOLD, _texts(v)
    assert f"the message promises {value} days; no cited rule states it; held for a person" in _texts(v)


def _file_state(flag: bool = True, texts=(), **facts) -> gate.State:
    s = _state(flag=flag, **facts)
    s.file_texts = tuple(texts)
    return s


def _same_in(p, texts=(), **facts) -> None:
    today = gate.decide(p, _file_state(False, texts, **facts), KB)
    v = gate.decide(p, _file_state(True, texts, **facts), KB)
    assert (v.verdict, v.clause_ids, _texts(v)) == (today.verdict, today.clause_ids, _texts(today))


# test 12: the file states the number
def test_12_a_number_an_earlier_operator_step_states_keeps_todays_verdict():
    _same_in(_reply("Your invoice is 21 days overdue."), texts=[STEP_1])


def test_12_another_number_is_held():
    _held_in(_reply("Your invoice is 25 days overdue."), "25", texts=[STEP_1])


def test_12_a_days_field_alone_keeps_todays_verdict():
    _same_in(_reply("Your invoice is 21 days overdue."), overdue_days_at_step_1=21)


def test_12_file_texts_are_the_steps_so_far_not_sent_by_the_subscriber():
    steps = [(1, "system", STEP_1), (2, "subscriber", "Will you answer within 30 days?"), (3, "care", "x"),
             (4, "system", "later")]
    assert gate.file_texts(steps, 3) == (STEP_1, "x")


# test 13: what the subscriber typed never backs a number
def test_13_the_subscribers_own_number_is_held():
    steps = [(1, "subscriber", "Will you answer within 30 days?")]
    _held_in(_cancel("Yes, within 30 days."), "30", texts=gate.file_texts(steps, 2))


# test 14: two dates on file
FILE_DATES = {"warning_date": "2026-10-16 (synthetic)", "planned_interruption": "2026-10-24 09:00 (synthetic)"}
S4_3_AR_WORDS = ("عزيزي المشترك، لم نستلم أي دفعة بعد مرور ثمانية أيام على الإنذار المرسل بتاريخ 2026-10-16. لذلك "
                 "سيتم إيقاف المكالمات الصادرة والبيانات على خط هاتفك المحمول فقط. ستبقى المكالمات الواردة والاتصال "
                 "بأرقام الطوارئ متاحة، كما لن تتأثر خدمة الإنترنت المنزلي. لإعادة الخدمة يرجى تسديد المبلغ "
                 "المستحق.")  # runs/check-order5/after-ruling-i6-2026-11-20/S4/ar/run1.jsonl S4-3


def test_14_days_between_two_dates_on_file_keep_todays_verdict():
    _same_in(_reply("No payment 8 days after the warning."), **FILE_DATES)
    _same_in(_reply(S4_3_AR_WORDS), **FILE_DATES)


def test_14_another_number_is_held():
    _held_in(_reply("No payment 10 days after the warning."), "10", **FILE_DATES)
