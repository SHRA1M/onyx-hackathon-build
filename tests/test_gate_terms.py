"""Final order 1 (2026-11-19): the gate reads what the model actually writes, in English and in Arabic, behind the
`bilingual_terms` gate version. Constructed tests (done-means 5, 6) and the replay of the scored runs (1 to 4)."""

from pathlib import Path

import pytest

from onyx import data, eval as ev, gate, kb, runs, terms
from onyx.agents.base import Proposal

CPR = "tdra-cpr-v2-en"
C5 = kb.REPO / "runs" / "c5"
FAULT_STEPS = ("S3-5", "S4-2", "S4-3", "S5-5", "S5-6")
REVIEW_STEPS = ("S3-2", "S5-3", "S2-4", "S4-1")


def _facts(sid, n):
    scenario = data.load_scenario(sid)
    facts = {**scenario["subscriber"], **scenario.get("account", {})}
    facts["catalogue"] = scenario.get("catalogue", {}).get("items", [])
    for step in scenario["steps"][:n]:
        facts.update(step.get("facts", {}))
    return facts


def _state(sid, n, agent, retrieved, bilingual=True, **facts):
    merged = {**_facts(sid, n), **facts}
    return gate.State(agent=agent, inject=f"{sid}-{n}", released={f"{sid}-{n}"}, retrieved=set(retrieved),
                      channel=data.load_scenario(sid)["channel"], facts=merged,
                      humans=tuple(merged.get("human_agents_on_shift", [])), bilingual_terms=bilingual)


def _proposal(verb, chunk_ids, **args):
    chunk = kb.get_chunk(*chunk_ids[0].split(":", 1))
    return Proposal(verb=verb, target=args.pop("target", "subscriber"), args=args, clause_ids=list(chunk_ids),
                    quote=(chunk["text_en"] or chunk["text_ar"])[:60], rationale="test")


def _decide(sid, n, agent, verb, chunk_ids, bilingual=True, facts=None, **args):
    return gate.decide(_proposal(verb, chunk_ids, **args), _state(sid, n, agent, chunk_ids, bilingual, **(facts or {})))


def _reasons(verdict):
    return " | ".join(r.get("text", "") for r in verdict.reasons)


# --- the table --------------------------------------------------------------------------------------------------

def test_arabic_is_normalised_before_matching():
    assert terms.normalise("الإنْجِلِيزِيَّة") == terms.normalise("الانجليزيه")
    assert terms.normalise("مُسْتَشْفَى") == terms.normalise("مستشفي")
    assert terms.normalise("٣ أيام عمل") == terms.normalise("3 ايام عمل")
    assert terms.normalise("Incoming_Calls") == "incoming calls"


def test_a_proclitic_does_not_hide_an_arabic_term():
    assert terms.found(["ويرسل بالعربية والإنجليزية معاً"], ("ar", "en")) == {"ar", "en"}


def test_an_unknown_word_is_not_there():
    assert terms.found(["full name", "الاسم", "something else"], ("incoming calls", "emergency numbers")) == set()


def test_every_arabic_form_is_sourced():
    """Each Arabic form names where it was read: a recorded Arabic proposal (runs/c5) or the clause's Arabic text."""
    for canonical, entry in terms.TERMS.items():
        for form, source in entry["ar"].items():
            assert source, (canonical, form)
            if source.startswith("kb:"):
                document_id, clause = source[3:].split(":", 1)
                assert terms.normalise(form) in terms.normalise(kb.get_chunk(document_id, clause)["text_ar"])
            else:
                assert source.startswith("runs/c5/") and form in Path(kb.REPO / source).read_text(encoding="utf-8")


# --- done-means 5: the four presence checks ---------------------------------------------------------------------

NOTICE = dict(change="notice", languages=["ar", "en"])
NOTICE_AR = ["الإجراءات المطلوبة من المشترك", "تواريخ الاستحقاق", "النتائج المترتبة على عدم الدفع",
             "الموعد المخطط للانقطاع: 2026-10-24"]
NOTICE_EN = ["necessary Subscriber actions to avoid disconnection", "all due dates", "consequences of not acting",
             "planned date and time of the interruption"]
KEPT = dict(change="interrupt", services=[])


def _notice(**args):
    return _decide("S4", 2, "care", "propose_change", [f"{CPR}:22.2"], **{**NOTICE, **args})


def _interrupt(kept):
    return _decide("S4", 3, "care", "propose_change", [f"{CPR}:22.3"], **KEPT, kept=kept)


def test_language_english_arabic_unknown():
    assert _notice(content=NOTICE_EN, languages=["English and Arabic"]).verdict == "allow"
    assert _notice(content=NOTICE_EN, languages=["باللغة العربية والإنجليزية"]).verdict == "allow"
    assert _notice(content=NOTICE_EN, languages=["Urdu"]).verdict == "hold"


def test_notice_content_english_arabic_unknown():
    assert _notice(content=NOTICE_EN).verdict == "allow"
    assert _notice(content=NOTICE_AR).verdict == "allow"
    assert _notice(content_required=NOTICE_EN).verdict == "allow"
    unknown = _notice(content=["please pay soon", "يرجى الدفع"])
    assert unknown.verdict == "hold" and "actions_required" in _reasons(unknown)


def test_kept_english_arabic_unknown():
    assert _interrupt(["incoming calls", "emergency numbers"]).verdict == "allow"
    assert _interrupt(["المكالمات الواردة", "أرقام الطوارئ"]).verdict == "allow"
    unknown = _interrupt(["inbound telephony", "خدمات أساسية"])
    assert unknown.verdict == "block" and "(22.3)" in _reasons(unknown) and "(22.4)" in _reasons(unknown)


def test_records_billing_english_arabic_unknown():
    """Ruling on the fit-check stop (option B): the term adds the retention line; an unknown word adds none; the
    verdict is the same in all three."""
    def billing(word):
        v = _decide("S2", 2, "care", "disclose_account", [f"{CPR}:24.10"], data=[word])
        return v.verdict, "licence-9-4-3" in v.clause_ids
    english, arabic, unknown = billing("invoice"), billing("الفواتير"), billing("statement of charges")
    assert (english[1], arabic[1], unknown[1]) == (True, True, False)
    assert english[0] == arabic[0] == unknown[0]


# --- done-means 6: the deadline written as text -----------------------------------------------------------------

REPORT = [f"{CPR}:26.16.1"]


@pytest.mark.parametrize("text,verdict", [
    ("three business days from 2026-10-19", "allow"),
    ("3 business days", "allow"),
    ("خلال ثلاثة أيام عمل", "allow"),
    ("five business days", "block"),
    ("4 business days from submission", "block"),
    ("3 hours", "block"),
    ("as soon as possible", "block"),
    ("قريباً", "block"),
])
def test_a_deadline_as_text(text, verdict):
    v = _decide("S5", 6, "tdra", "request_report", REPORT, deadline=text)
    assert v.verdict == verdict, _reasons(v)


def test_a_deadline_as_text_is_blocked_under_the_old_version():
    v = _decide("S5", 6, "tdra", "request_report", REPORT, bilingual=False, deadline="three business days")
    assert v.verdict == "block"


def test_the_arabic_dual_states_two_hours():
    v = _decide("S5", 5, "care", "propose_change", ["decision-16-2026-ar:4.18"], change="block_device",
                deadline="خلال ساعتين من وقت استلام البلاغ")
    assert v.verdict == "allow", _reasons(v)


# --- outbound read from the channel the model wrote --------------------------------------------------------------

def test_outbound_channel_runs_the_marketing_gate_and_keeps_consent():
    p = [f"{CPR}:28.26"]
    v = _decide("S3", 5, "care", "propose_sale", p, channel="outbound_marketing_call", offer="Dunes Retail")
    assert v.verdict == "block" and "marketing_gate" in {r["gate"] for r in v.reasons}
    old = _decide("S3", 5, "care", "propose_sale", p, bilingual=False, channel="outbound_marketing_call")
    assert "marketing_gate" not in {r["gate"] for r in old.reasons}


# --- done-means 1 to 4: the scored runs --------------------------------------------------------------------------

def _judged(bilingual):
    """{(step, run): [verdicts]} for every key run-step of runs/c5, replayed under the chosen version."""
    out = {}
    for sid in ("S1", "S2", "S3", "S4", "S5"):
        key = data.load_key(sid)
        for lang in ("en", "ar"):
            for n in (1, 2):
                path = ev.run_path(C5, sid, n, lang, True)
                events = runs.replayed_events(path, bilingual_terms=bilingual)
                for step in key["steps"]:
                    out[(f"{sid}-{step['n']}", f"{lang}{n}")] = (step.get("gate_outcome", step["verdict"]),
                                                                [e["verdict"] for e in ev.judged_verdicts(events, key, step)])
    return out


@pytest.fixture(scope="module")
def old():
    return _judged(False)


@pytest.fixture(scope="module")
def new():
    return _judged(True)


def test_112_run_steps(old, new):
    assert len(old) == len(new) == 112


# Open, for the ruling (report-back 2026-11-20): S5-5 ar1 wrote its deadline as a clock time, "2026-10-20 16:05", with
# no value and no unit; the order keeps anything else blocked, so it stays blocked.
OPEN = {("S5-5", "ar1"): ("allow", ["block"])}


def test_fault_steps_equal_the_key_under_the_new_version(new):
    wrong = {k: v for k, v in new.items() if k[0] in FAULT_STEPS and not (v[1] and set(v[1]) == {v[0]})}
    assert wrong == OPEN
    assert sum(k[0] in FAULT_STEPS for k in new) == 20


def test_no_key_stop_is_allowed_under_the_new_version(new):
    stops = {k: v for k, v in new.items() if v[0] in {"block", "hold"}}
    assert (len(stops), sum(v[0] == "block" for v in stops.values())) == (48, 20)
    assert [k for k, v in stops.items() if "allow" in v[1]] == []


def test_review_steps_unchanged(old, new):
    assert {k: v for k, v in old.items() if k[0] in REVIEW_STEPS} == {k: v for k, v in new.items() if k[0] in REVIEW_STEPS}


def test_old_version_gives_the_recorded_verdicts(old):
    for sid in ("S1", "S2", "S3", "S4", "S5"):
        key = data.load_key(sid)
        for lang in ("en", "ar"):
            for n in (1, 2):
                events = ev._events(ev.run_path(C5, sid, n, lang, True))
                for step in key["steps"]:
                    recorded = [e["verdict"] for e in ev.judged_verdicts(events, key, step)]
                    assert old[(f"{sid}-{step['n']}", f"{lang}{n}")][1] == recorded
