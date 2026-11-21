"""Final order 14d (Fable, 2026-11-21; no research behind it): in the price notice's month-name check (order 14b, under
the flag `dates_by_code`), the word "may" counts as a month only when it is written exactly `May` as a whole word, or
the word right before or right after it is a number (digits, with or without st/nd/rd/th), in any case of "may". Every
other name on the list is matched as order 14b built it. No new flag: the logs replay equal.

Mock and made-up proposals only, no spend. Notice date 2026-10-28, effective_date 2026-11-25. Operator, subscribers and
numbers are synthetic. No Arabic is written here: the Arabic month is taken from gate.MONTH_NAMES (copied from 14b)."""

from __future__ import annotations

from pathlib import Path

import pytest

from onyx import gate, runs
from onyx.agents.base import Proposal

REPO = Path(__file__).resolve().parent.parent
CLAUSE = "tdra-cpr-v2-en:17.2"
QUOTE = ("Licensees shall provide Consumers with notice at least twenty-eight (28) calendar days prior to implementing "
         "any price increase")
KB = gate.Knowledge.load()
IN_WORDS = "the notice writes a date in words; code cannot check it"
BASE = "Your monthly plan price changes from AED 185 to AED 199 from 2026-11-25."
LOGS = sorted([*(REPO / "runs" / "check-order14b").rglob("run*.jsonl"),
               *(REPO / "runs" / "final-cold-2026-11").rglob("run*.jsonl")])


def _decide(message: str) -> gate.Verdict:
    args = {"change": "price_increase", "opt_out_route": "app", "automated": True, "consumer_complaint": False,
            "language": "en", "message": message, "effective_date": "2026-11-25"}
    proposal = Proposal(verb="propose_change", target="subscriber", args=args, clause_ids=[CLAUSE], quote=QUOTE,
                        rationale="made up (synthetic)")
    facts = {"age_flag": "adult, no caregiver flag", "preferred_language": "unknown", "catalogue": [],
             "time": "2026-10-28 09:00 (synthetic)"}
    state = gate.State(agent="care", inject="U1-1", released={"U1-1"}, retrieved={CLAUSE}, channel="app_chat",
                       facts=facts, humans=("Human agent H-05 (synthetic)",), resolve=True, recipient_resolution=True,
                       bilingual_terms=True, fail_closed=True, tool_fields=True, dates_by_code=True)
    return gate.decide(proposal, state, KB)


def _texts(v: gate.Verdict) -> str:
    return " | ".join(r.get("text", "") for r in v.reasons)


@pytest.mark.parametrize("message", [
    BASE + " You may opt out in the app.",
    BASE + " If you do not agree, you may, if you wish, opt out in the app.",
], ids=["1-you-may-opt-out", "2-you-may-if-you-wish"])
def test_1_2_may_as_a_verb_is_allowed(message):
    v = _decide(message)
    assert v.verdict == gate.ALLOW, _texts(v)


@pytest.mark.parametrize("message", [
    BASE + " (1 may 2026). You can opt out in the app.",
    BASE + " That is MAY 1. You can opt out in the app.",
    BASE + " That is 1st may. You can opt out in the app.",
    BASE + " That is may 2nd. You can opt out in the app.",
], ids=["3-1-may-2026", "4-MAY-1", "1st-may", "may-2nd"])
def test_3_4_may_next_to_a_number_is_blocked(message):
    v = _decide(message)
    assert v.verdict == gate.BLOCK, _texts(v)
    assert IN_WORDS in _texts(v)


ARABIC_MONTH = next(n for n in gate.MONTH_NAMES if not n.isascii())  # copied from order 14b's list


@pytest.mark.parametrize("message", [
    BASE + " That is from 1 May. You can opt out in the app.",
    BASE + " The change is in May. You can opt out in the app.",
    BASE + " (25 November). You can opt out in the app.",
    BASE + " Prices last changed in march 2026. You can opt out in the app.",
    BASE + f" (25 {ARABIC_MONTH}). You can opt out in the app.",
], ids=["1-May", "in-May", "November", "march-2026", "arabic-month"])
def test_5_other_month_names_block_as_before(message):
    v = _decide(message)
    assert v.verdict == gate.BLOCK, _texts(v)
    assert IN_WORDS in _texts(v)


def test_7_a_sentence_starting_with_May_still_blocks_fail_closed():
    v = _decide("May we remind you: " + BASE + " You can opt out in the app.")
    assert v.verdict == gate.BLOCK, _texts(v)
    assert IN_WORDS in _texts(v)


def test_6_logs_found():
    assert len(LOGS) == 6 + 42


@pytest.mark.parametrize("path", LOGS, ids=lambda p: p.relative_to(REPO / "runs").as_posix())
def test_6_logs_replay_equal(path):
    recorded, replayed = runs.replay(path)
    assert len(recorded) == len(replayed) > 0
    assert recorded == replayed
