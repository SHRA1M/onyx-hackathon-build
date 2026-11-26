"""Final order 26: the reply follows the language of the customer's message, read from its letters by code (ruling 3).
Tests 1 to 11 of the order, each named `test_<n>_...`. Mock model only, no model call, no spend. SYNTHETIC operator,
subscribers and numbers. The Arabic strings are Fable's test messages from the order's part D, copied unchanged; the
one Arabic word inside an English sentence (test 1) is the complaint word of chat C6, copied unchanged. No Arabic is
written by the builder."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest

import test_live_session as tls
from onyx import audit, gate, live, runs, tools
from onyx.model import MockModel

V66 = {"asks_for_person": False, tools.DENIES: False}
EN_PLAN, AR_PLAN = "What plan am I on?", "ما هي باقتي الحالية؟"  # C1 message 1, C2 message 1
AR_PRICE = "وكم سعرها الشهري؟"  # C1 message 2
EN_THANKS = "Thanks. What bundles can I add?"  # C1 message 4
AR_WITH_UK = "هل باقة UK متاحة لي؟"  # C2 message 4: an Arabic sentence naming an English product
EN_COMPLAINT, AR_COMPLAINT = "I want to make a complaint about my bill.", "أريد تقديم شكوى على الفاتورة."  # C5, C6
AR_WORD = "شكوى"  # the complaint word of C6, copied unchanged
AR_SALE = "أضف باقة المملكة المتحدة."  # C8 message 1
ADVISER_Q = "Which clause requires the passcode before a sale?"  # C1, the adviser question


def _greet():
    return {"tool_calls": [("no_act", {"kind": "greeting", "consumer_complaint": False, "rationale": "a greeting",
                                       "asks_for_person": False})]}


def _sale():
    return {"tool_calls": [("propose_sale", {**tls._sale(), **V66})]}


def _session(tmp_path, script=None, lang="en", subscriber="S1", name="chat.jsonl", **kw):
    model = MockModel(script or {})
    session = live.LiveSession(subscriber, lang, model, tls._retriever("4.3", "4.4"), tmp_path / name,
                               price_as=tls.PRICE_AS, otp=lambda: "123456",
                               **{"agreed_sentences": False, **kw})  # final order 25b-1, fit check 6
    return session, model


def _events(session):
    return session._events()


def _turns(session):
    return [e["new_value"] for e in _events(session) if e["action"] == "turn_language"]


def _system(model, request_id):
    return next(m[0]["content"] for rid, m, _ in model.sent if rid == request_id)


def _text():
    return live.live_text()


# --- 1: the rule ----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("typed, current, expected", [
    (EN_PLAN, "ar", "en"),
    (AR_PLAN, "en", "ar"),
    (AR_WITH_UK, "en", "ar"),
    (f"I want to file a {AR_WORD} about my bill today please", "ar", "en"),
    ("123456", "en", "en"),
    ("123456", "ar", "ar"),
    ("", "ar", "ar"),
    ("", "en", "en"),
])
def test_1_the_rule_on_fixed_strings(typed, current, expected):
    lang, arabic, latin = live.turn_language(typed, current)
    print(f"\n{typed!r} (before {current}): {lang}, Arabic {arabic:.2f}, Latin {latin:.2f}")
    assert lang == expected
    assert (arabic, latin) == gate.letter_shares(typed)
    if typed == AR_WITH_UK:
        assert latin > 0 and arabic >= gate.LANGUAGE_SHARE
    if AR_WORD in typed:
        assert 0 < arabic < gate.LANGUAGE_SHARE


# --- 2: the system prompt on a switched turn equals a started session's -------------------------------------------

@pytest.mark.parametrize("start, typed, other_start, other_typed", [
    ("en", AR_PLAN, "ar", AR_PLAN),
    ("ar", EN_PLAN, "en", EN_PLAN),
])
def test_2_the_system_prompt_is_byte_for_byte_the_started_one(tmp_path, start, typed, other_start, other_typed):
    switched, model = _session(tmp_path, {"chat-S1-1-care": _greet()}, lang=start, name="a.jsonl")
    switched.say(typed)
    started, other = _session(tmp_path, {"chat-S1-1-care": _greet()}, lang=other_start, name="b.jsonl")
    started.say(other_typed)
    a, b = _system(model, "chat-S1-1-care"), _system(other, "chat-S1-1-care")
    print(f"\nswitched ({start} start): {len(a.encode())} bytes; started ({other_start}): {len(b.encode())} bytes")
    assert a.encode("utf-8") == b.encode("utf-8")


# --- 3: three messages, the language follows each ----------------------------------------------------------------

def _spy(session, monkeypatch):
    steps, langs = [], []
    step = session.coordinator.step
    monkeypatch.setattr(session.coordinator, "step", lambda s: steps.append(s) or step(s))
    care = session.coordinator.agents["care"]
    run = care.run
    monkeypatch.setattr(care, "run", lambda rid, s, lang="en", **kw: langs.append(lang) or run(rid, s, lang, **kw))
    return steps, langs


def test_3_three_messages_english_arabic_english(tmp_path, monkeypatch):
    script = {f"chat-S1-{n}-care": _greet() for n in (1, 2, 3)}
    session, _ = _session(tmp_path, script)
    steps, langs = _spy(session, monkeypatch)
    shown = [session.say(t) for t in (EN_PLAN, AR_PRICE, EN_THANKS)]
    keys = [[k for k in s if k.startswith("text_")] for s in steps]
    turns = _turns(session)
    print(f"\nkeys {keys}\nlangs {langs}\nturns {turns}\nshown {shown}")
    assert keys == [["text_en"], ["text_ar"], ["text_en"]]
    assert langs == ["en", "ar", "en"]
    assert [t["language"] for t in turns] == ["en", "ar", "en"]
    assert [t["before"] for t in turns] == ["en", "en", "ar"]
    assert all(t["call"] == "say" and t["kept"] is False for t in turns)
    assert all(t["preferred_language"] == "unknown" for t in turns)
    greet = _text()["no_act"]["greeting"]
    assert shown == [[greet["en"]], [greet["ar"]], [greet["en"]]]
    assert _events(session)[0]["new_value"]["lang"] == "en"  # B.5: the run-start lang stays the start language


# --- 4: the fixed complaint sentence follows the message -----------------------------------------------------------

@pytest.mark.parametrize("start, typed, lang", [("en", AR_COMPLAINT, "ar"), ("ar", EN_COMPLAINT, "en")])
def test_4_the_complaint_sentence_is_in_the_message_language(tmp_path, start, typed, lang):
    session, model = _session(tmp_path, lang=start)
    [line] = session.say(typed)
    events = _events(session)
    ref = next(e["entity_id"] for e in events if e["action"] == "complaint_reference_issued")
    rules, units = session.coordinator.rules, _text()["units"]
    ack, conclude = rules[live.ACK_RULE], rules[live.CONCLUDE_RULE]
    person = next(c.proposal.target for c in session.cases if c.kind == "complaint")
    expected = _text()["sentences"]["complaint"][lang].format(
        ref=ref, ack=units[ack["unit"]][lang].format(n=ack["value"]),
        conclude=units[conclude["unit"]][lang].format(n=conclude["value"]), person=person)
    print(f"\n{start} start, {lang} message: {line}")
    assert line == expected and model.sent == []


# --- 5: a refusal with no new message is in the last message's language ---------------------------------------

def test_5_a_refusal_after_an_arabic_hold_is_arabic(tmp_path):
    session, _ = _session(tmp_path, {"chat-S1-1-care": _sale()})
    session.say(AR_SALE)
    [case] = [c for c in session.cases if c.status == "open"]
    staff = session.on_shift()[0]
    shown = session.refuse(case.id, staff, "test")
    print(f"\ncase {case.id} {case.kind}; shown {shown}")
    assert case.kind == "hold"
    assert shown == [_text()["sentences"]["refused"]["ar"]]


# --- 6 and 7: the adviser call takes the question's language, then the customer's comes back ----------------------

def test_6_an_english_adviser_question_after_an_arabic_message(tmp_path, monkeypatch):
    session, _ = _session(tmp_path, {"chat-S1-1-care": _sale()})
    session.say(AR_SALE)
    adviser = session.coordinator.agents["adviser"]
    run, seen = adviser.run, []
    monkeypatch.setattr(adviser, "run", lambda rid, s, lang="en", **kw: seen.append(lang) or run(rid, s, lang, **kw))
    session.ask_adviser(ADVISER_Q)
    assert seen == ["en"] and session.lang == "ar" and session.coordinator.lang == "ar"
    [case] = [c for c in session.cases if c.status == "open"]
    shown = session.refuse(case.id, session.on_shift()[0], "test")
    turns = _turns(session)
    print(f"\nadviser got {seen}; turns {turns}; next line {shown}")
    assert [(t["call"], t["language"], t["before"]) for t in turns] == [("say", "ar", "en"), ("ask_adviser", "en", "ar")]
    assert shown == [_text()["sentences"]["refused"]["ar"]]


def test_7_an_adviser_call_that_raises_puts_the_language_back(tmp_path, monkeypatch):
    session, _ = _session(tmp_path)
    session.say(AR_PLAN)

    def boom(*a, **kw):
        raise RuntimeError("adviser down")

    monkeypatch.setattr(session.coordinator, "step", boom)
    with pytest.raises(RuntimeError):
        session.ask_adviser(ADVISER_Q)
    print(f"\nafter the failed call: session {session.lang}, coordinator {session.coordinator.lang}")
    assert session.lang == "ar" and session.coordinator.lang == "ar"


# --- 8: the flag off is final as it was -----------------------------------------------------------------------------

def test_8_the_flag_off_behaves_as_before(tmp_path, monkeypatch):
    script = {f"chat-S1-{n}-care": _greet() for n in (1, 2, 3)}
    session, _ = _session(tmp_path, script, reply_follows_message=False)
    steps, langs = _spy(session, monkeypatch)
    shown = [session.say(t) for t in (EN_PLAN, AR_PRICE, EN_THANKS)]
    greet = _text()["no_act"]["greeting"]["en"]
    print(f"\nflag off: langs {langs}; shown {shown}")
    assert langs == ["en", "en", "en"] and shown == [[greet]] * 3
    assert [[k for k in s if k.startswith("text_")] for s in steps] == [["text_en"]] * 3
    assert _turns(session) == [] and "reply_follows_message" not in _events(session)[0]["new_value"]


# --- 9: replay -----------------------------------------------------------------------------------------------------

def _shown(events):
    return [e["new_value"].get("text") or e["new_value"].get("sentence") for e in events
            if e["action"] in {"message_to_customer", "automated_disclosure"}]


def test_9_a_new_log_under_the_flag_replays_equal(tmp_path):
    script = {"chat-S1-1-care": _greet(), "chat-S1-2-care": _sale(), "chat-S1-5-care": _greet()}
    session, _ = _session(tmp_path, script)
    session.say(EN_PLAN)
    session.say(AR_SALE)
    session.say("1234567")  # masked in the log: the replay reads the recorded language, not the logged text
    session.ask_adviser(ADVISER_Q)
    session.say("x" * (session.max_chars + 1))
    session.say(AR_COMPLAINT)
    start = _events(session)[0]["new_value"]
    assert start["reply_follows_message"] is True
    replayed = live.replay_session(session.log_path, tmp_path / "replay.jsonl")
    a, b = _events(session), replayed._events()
    print(f"\nturns {[(t['call'], t['language'], t['kept']) for t in _turns(session)]}")
    assert runs.decisions_of(a) == runs.decisions_of(b)
    assert _shown(a) == _shown(b)
    assert _turns(session) == _turns(replayed)
    assert [t["language"] for t in _turns(session)] == ["en", "ar", "ar", "en", "en", "ar"]


COMMITTED = live.REPO / "runs" / "check-order24" / "own-plan-S1-ar.jsonl"  # a live log made before this order


def test_9_a_committed_live_log_without_the_flag_replays_equal(tmp_path):
    """Every recorded log: tests/test_replay_unchanged.py and the order-13 tests. Here one live log of order 24."""
    assert "reply_follows_message" not in json.loads(COMMITTED.read_text(encoding="utf-8").splitlines()[0])["new_value"]
    replayed = live.replay_session(COMMITTED, tmp_path / "replay.jsonl")
    a = [json.loads(x) for x in COMMITTED.read_text(encoding="utf-8").splitlines()]
    b = replayed._events()
    print(f"\n{COMMITTED.name}: decisions {len(runs.decisions_of(a))}, shown {len(_shown(a))}")
    assert runs.decisions_of(a) == runs.decisions_of(b) and _shown(a) == _shown(b)
    assert _turns(replayed) == []


# --- 10: the flag is ruled different ---------------------------------------------------------------------------

def test_10_the_flag_is_on_and_ruled_different():
    assert live.live_settings()["reply_follows_message"] is True
    assert "reply_follows_message" in live.RULED_DIFFERENT


# --- 11: the event holds no text and the chain is whole --------------------------------------------------------

def test_11_the_event_holds_no_text_and_the_chain_is_whole(tmp_path):
    session, _ = _session(tmp_path, {"chat-S1-1-care": _greet()})
    session.say(AR_PLAN)
    session.ask_adviser(ADVISER_Q)
    events = [e for e in _events(session) if e["action"] == "turn_language"]
    keys = {k for e in events for k in e["new_value"]}
    print(f"\nturn_language fields: {sorted(keys)}")
    assert len(events) == 2
    assert keys == {"language", "arabic_share", "latin_share", "before", "kept", "call", "preferred_language"}
    blob = json.dumps(events, ensure_ascii=False)
    assert AR_PLAN not in blob and ADVISER_Q not in blob
    assert audit.verify(session.log_path)
