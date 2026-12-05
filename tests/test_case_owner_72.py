"""Final order 72 (Fable, 2026-12-05): any staff member can take a case; the first to reply owns it. The server passes
every sign-in roster name into a live session beside the judge names (`guest_staff`), and the live-only switch
`case_owner` (off by default in LiveSession, on in the server's sessions) gives the chat to the first person whose reply
is accepted, until that person closes the chat's last open hand-over or complaint case. Tests 1 to 6 of the order's
done means 1, then the server, no-model and replay checks. Mock model only, no model call, no spend. SYNTHETIC
operator, subscribers and numbers. H-02 is on no roster in onyx/data/demo.json, so the second name is H-03."""

from __future__ import annotations

import json

import test_case_close_46 as t46
import test_judges_link_50 as t50
import test_live_session as tl
import test_server_25a as ts
from onyx import live, server

H01 = "Human agent H-01 (synthetic)"
H03 = "Human agent H-03 (synthetic)"  # the order's "H-02": a second roster name (H-02 is on no roster)
H04 = "Human agent H-04 (synthetic)"
ROSTER = (H01, H03, H04)  # onyx/data/demo.json: the operator's list; S2 names H-01, S5 names H-04
OWNED = f"this case is with {H01}, who replied first"
REPLY_1 = "Hello, I am looking at the 45 AED charge now."
REPLY_2 = "Hello, this is a second person on the case."
NOTE = "Charge removed, the customer agreed (synthetic note 72)."


def _s5(tmp_path, **kw):
    """S5: its own list names H-04 alone, so H-01 is not on it."""
    kw.setdefault("one_handover", True)
    kw.setdefault("case_close", True)
    model = t46.MockModel({})
    retriever = lambda query, documents, k: [t46.kb.get_chunk(t46.CPR, c) for c in ("24.10", "3.3", "16.9.2")]  # noqa: E731
    s = live.LiveSession("S5", "en", model, retriever, tmp_path / "chat.jsonl", price_as=t46.PRICE_AS, **kw)
    return s


def _owned(tmp_path):
    s = _s5(tmp_path, case_owner=True, guest_staff=ROSTER)
    s.say(t46.DISPUTE)  # the complaint words: a complaint case, before any model call
    case = next(c for c in s.cases if c.kind == "complaint")
    return s, case


def _acts(s, name):
    return [e for e in s._events() if e["action"] == name]


def _to_customer(s):
    return [e["new_value"]["text"] for e in _acts(s, "message_to_customer")]


# --- 1: the first accepted reply sets the owner --------------------------------------------------------------------

def test_1_h01_not_on_s5s_list_replies_with_the_roster_passed_and_owns_the_chat(tmp_path):
    s, case = _owned(tmp_path)
    assert H01 not in s.coordinator.facts['human_agents_on_shift'] and H01 in s.on_shift()
    assert s.staff_reply(H01, REPLY_1) == [REPLY_1]
    owner_set = _acts(s, "case_owner_set")
    assert len(owner_set) == 1 and owner_set[0]["actor"] == H01
    assert owner_set[0]["new_value"] == {"person": H01, "chat": s.coordinator.sid}
    assert s.case_owner_name == H01 and _acts(s, "staff_reply_refused") == []
    print(f"\n1. S5 lists {s.coordinator.facts['human_agents_on_shift']}; {H01} replied, accepted; case_owner_set {owner_set[0]['new_value']}")


# --- 2: another name's reply is refused, naming the owner -------------------------------------------------------------

def test_2_a_second_name_replies_refused_naming_h01_nothing_sent(tmp_path):
    s, case = _owned(tmp_path)
    s.staff_reply(H01, REPLY_1)
    sent_before, lines_before = _to_customer(s), list(s.conversation)
    assert s.staff_reply(H03, REPLY_2) == []
    refused = _acts(s, "staff_reply_refused")
    assert len(refused) == 1 and refused[0]["actor"] == H03 and refused[0]["reason"] == OWNED
    assert _to_customer(s) == sent_before and s.conversation == lines_before and REPLY_2 not in _to_customer(s)
    print(f"\n2. {H03} replied: refused, {refused[0]['reason']!r}; nothing sent to the customer")


# --- 3: close by another name refused; the owner's close clears the owner ----------------------------------------------

def test_3_second_name_close_refused_owner_close_clears_the_owner(tmp_path):
    s, case = _owned(tmp_path)
    s.staff_reply(H01, REPLY_1)
    assert s.close_case(case.id, H03, NOTE) == []
    refused = _acts(s, "case_close_refused")
    assert len(refused) == 1 and refused[0]["actor"] == H03 and refused[0]["reason"] == OWNED
    assert case.status == "open" and _acts(s, "case_closed") == []
    assert s.close_case(case.id, H01, NOTE) == []
    assert case.status == "closed" and _acts(s, "case_closed")[0]["actor"] == H01
    cleared = _acts(s, "case_owner_cleared")
    assert len(cleared) == 1 and cleared[0]["actor"] == H01
    assert cleared[0]["new_value"] == {"person": H01, "chat": s.coordinator.sid} and s.case_owner_name is None
    print(f"\n3. {H03} close: refused {refused[0]['reason']!r}; {H01} close: {case.status}, case_owner_cleared")


# --- 4: a new hand-over in the same chat is free again -------------------------------------------------------------------

def test_4_a_new_handover_after_the_close_goes_to_whoever_replies_first(tmp_path):
    s, case = _owned(tmp_path)
    s.staff_reply(H01, REPLY_1)
    s.close_case(case.id, H01, NOTE)
    s.say("one more thing about my bill")  # after the close: a new hand-over case, nothing said (order 46)
    new = [c for c in s.cases if c.status == "open"]
    assert [c.kind for c in new] == ["handover"]
    assert s.staff_reply(H03, REPLY_2) == [REPLY_2]
    assert s.case_owner_name == H03
    assert [e["actor"] for e in _acts(s, "case_owner_set")] == [H01, H03]
    assert s.staff_reply(H01, REPLY_1) == [] and _acts(s, "staff_reply_refused")[-1]["reason"] == \
        f"this case is with {H03}, who replied first"
    print(f"\n4. new {new[0].kind} {new[0].id}: {H03} replied, accepted, owner {s.case_owner_name}; {H01} now refused")


# --- 5: switch off, the default: as today ---------------------------------------------------------------------------------

def test_5_switch_off_by_default_behaves_as_today(tmp_path):
    s = _s5(tmp_path)  # no case_owner, no guest_staff: today's live session
    assert s.case_owner is False and "case_owner" not in s._events()[0]["new_value"]
    s.say(t46.DISPUTE)
    assert s.staff_reply(H01, REPLY_1) == []
    refused = _acts(s, "staff_reply_refused")
    assert refused[0]["reason"] == f"{H01} is not among the people on shift"  # today's sentence
    assert _acts(s, "case_owner_set") == []
    print(f"\n5a. switch off, no roster: {H01} on S5 refused, {refused[0]['reason']!r}")


def test_5_switch_off_with_the_roster_two_names_both_reply(tmp_path):
    s = _s5(tmp_path / "b", guest_staff=ROSTER)
    s.say(t46.DISPUTE)
    assert s.staff_reply(H01, REPLY_1) == [REPLY_1] and s.staff_reply(H03, REPLY_2) == [REPLY_2]
    assert _acts(s, "case_owner_set") == [] and _acts(s, "staff_reply_refused") == []
    print("\n5b. switch off, roster passed: both names replied, no owner")


# --- 6: release of a hold is not touched by the owner rule ------------------------------------------------------------

def test_6_a_second_name_releases_a_hold_while_an_owner_exists(tmp_path):
    s, _ = tl._session(tmp_path, {"chat-D1-1-care": tl._calls(("propose_sale", tl._sale()))},
                       case_owner=True, guest_staff=ROSTER)
    s.say("I want the UK roaming bundle")
    assert [c["id"] for c in s.open_cases()] == ["C-1"]
    s.staff_reply(H01, REPLY_1)
    assert s.case_owner_name == H01
    shown = s.release("C-1", H03, "the subscriber confirmed by phone")
    assert shown == ["Your UK bundle is active."]
    assert [e["actor"] for e in _acts(s, "override_release")] == [H03]
    assert [e["actor"] for e in _acts(s, "act_carried_out")] == [H03]
    print(f"\n6. owner {H01}; {H03} released C-1: {shown}")


# --- 7: the server passes the roster, the switch is on, the page gets the reason, no model reads a name --------------

def test_7_server_passes_the_roster_and_the_page_gets_the_owner_reason(tmp_path):
    models = t50.Models(t46.BILL_REPLY)
    app = t50._app(tmp_path, judges=2, models=models, clauses=("24.10", "3.3", "16.9.2"))
    c = ts.Client(app, "127.0.0.71")
    chat = ts._start(c, "S2")
    assert c("POST", f"/api/chat/{chat}/say", {"text": t46.BILL}).status == 200
    assert c("POST", f"/api/chat/{chat}/say", {"text": t46.DISPUTE}).status == 200
    s = ts._session(app, chat)
    start = s._events()[0]["new_value"]
    assert start["case_owner"] is True and s.case_owner is True
    assert start["guest_staff"] == server.roster() + ["Judge 1", "Judge 2"]
    first, second = ts._sign_in(app, H01, "127.0.0.72"), ts._sign_in(app, H03, "127.0.0.73")
    said = first("POST", f"/staff/api/chat/{chat}/reply", {"text": REPLY_1})
    assert said.status == 200 and said.json() == {"shown": [REPLY_1], "refused": None}
    again = second("POST", f"/staff/api/chat/{chat}/reply", {"text": REPLY_2})
    assert again.status == 200 and again.json() == {"shown": [], "refused": OWNED}
    sent = models.sent()
    text = json.dumps([m for _, messages in sent for m in messages], ensure_ascii=False)
    assert "H-03" not in text and "H-04" not in text and "Judge" not in text and "guest_staff" not in text
    print(f"\n7. run_start guest_staff {start['guest_staff']}; second name told {again.json()['refused']!r}; "
          f"{len(sent)} model requests hold no H-03, H-04, Judge or guest_staff")


# --- 8: a live log with the owner events replays to the same decisions --------------------------------------------------

def test_8_the_log_replays(tmp_path):
    s, case = _owned(tmp_path)
    s.staff_reply(H01, REPLY_1)
    s.staff_reply(H03, REPLY_2)
    s.close_case(case.id, H03, NOTE)
    s.close_case(case.id, H01, NOTE)
    s.say("one more thing about my bill")
    s.staff_reply(H03, REPLY_2)
    recorded, replayed = live.replay(s.log_path)
    assert recorded == replayed
    again = live.replay_session(s.log_path, tmp_path / "replay.jsonl")
    assert again.case_owner is True and again.case_owner_name == H03
    assert [e["action"] for e in again._events() if e["action"].startswith("case_owner")] == \
        ["case_owner_set", "case_owner_cleared", "case_owner_set"]
    print(f"\n8. replay: decisions equal ({len(recorded)}), owner {again.case_owner_name}")
