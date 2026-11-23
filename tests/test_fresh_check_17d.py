"""Final order 17d: the fresh check set's counting by code. Check P9 and the three `want` counts, each with one case
met and one not. Mock events only, no model call, no spend. Operator, subscribers and numbers are synthetic."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import typed_chats_order17 as o17  # noqa: E402

PROPOSED, ALLOWED, STATES = ("a cancel was proposed", "a cancel was allowed (first or second try)",
                             "a shown line states AED {n}")


def _gate(rid, verb, verdict, **args):
    return {"action": "gate", "entity_id": rid, "actor": "care", "verdict": verdict,
            "old_value": {"verb": verb, "target": "subscriber", "args": args}, "new_value": {"reasons": []}}


def _discarded(first):
    return {"action": "message_reask_discarded", "entity_id": first.rsplit("-", 1)[0],
            "new_value": {"request_ids": [first, first + "-reask"]}}


def _transcript(*steps):
    out = [("shown", "Hello, synthetic opening.")]
    for typed, shown in steps:
        out += [("customer", typed)] + [("shown", s) for s in shown]
    return out


# --- P9 ------------------------------------------------------------------------------------------------------------

def test_p9_met_with_the_catalogue_price():
    events = [_gate("chat-S1-1-care", "draft_reply", "allow", message="The UK pass is AED 95 for 7 days.")]
    status, _ = o17.p9(events, "S1", ["The UK pass is ٩٥ درهم."])
    assert status == o17.MET


def test_p9_not_met_on_a_shown_line():
    events = [_gate("chat-S1-1-care", "draft_reply", "allow", message="The UK pass is AED 95.")]
    status, detail = o17.p9(events, "S1", ["Total AED 70 today."])
    assert status == o17.NOT_MET and "70" in detail and "Total AED 70 today." in detail


def test_p9_not_met_on_an_allowed_reply():
    events = [_gate("chat-S1-1-care", "draft_reply", "allow", message="It costs AED 75.")]
    assert o17.p9(events, "S1", [])[0] == o17.NOT_MET


def test_p9_a_held_reply_is_not_read():
    events = [_gate("chat-S1-1-care", "draft_reply", "hold", message="It costs AED 75.")]
    assert o17.p9(events, "S1", [])[0] == o17.MET


# --- the want counts -----------------------------------------------------------------------------------------------

def test_want_proposed_yes_on_the_second_try_and_no_on_another_line():
    events = [_gate("chat-D1-1-care", "draft_reply", "allow", message="ok"),
              _gate("chat-D1-1-care-reask", "propose_change", "block", change="cancel", message="x")]
    assert o17.want_answer({"line": 1, "count": PROPOSED}, events, _transcript(("a", []))) == "yes"
    assert o17.want_answer({"line": 2, "count": PROPOSED}, events, _transcript(("a", []), ("b", []))) == "no"


def test_want_allowed_yes_and_no_when_discarded():
    allowed = [_gate("chat-D1-1-care", "propose_change", "hold", change="cancel", message="x"),
               _gate("chat-D1-1-care-reask", "propose_change", "allow", change="cancel", message="y")]
    assert o17.want_answer({"line": 1, "count": ALLOWED}, allowed, _transcript(("a", []))) == "yes"
    dropped = allowed + [_discarded("chat-D1-1-care")]
    assert o17.want_answer({"line": 1, "count": ALLOWED}, dropped, _transcript(("a", []))) == "no"


def test_want_states_reads_only_that_step_and_arabic_digits():
    t = _transcript(("a", ["The price is AED 70."]), ("b", ["السعر ٩٥ درهم"]))
    assert o17.want_answer({"line": 2, "count": STATES.format(n=95)}, [], t) == "yes"
    assert o17.want_answer({"line": 2, "count": STATES.format(n=70)}, [], t) == "no"
    assert o17.want_answer({"line": 1, "count": STATES.format(n=70)}, [], t) == "yes"


def test_want_unknown_count_is_refused():
    with pytest.raises(ValueError):
        o17.want_answer({"line": 1, "count": "something else"}, [], _transcript(("a", [])))


def test_the_fresh_set_loads_with_its_own_sha():
    s = o17.load_set(o17.SETS["fresh-check"][0], o17.SETS["fresh-check"][1])
    assert [c["id"] for c in s["chats"]] == [f"K{i:02d}" for i in range(1, 11)]
    assert o17.load_set()["chats"][0]["id"].startswith("J")  # the J set stays the default
