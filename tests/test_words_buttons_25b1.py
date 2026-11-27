"""Final order 25b-1 (Fable, 2026-11-26): the words and the buttons. Tests 1 to 11 of the order, each named
`test_<n>_...`. Mock model only, no model call, no spend. SYNTHETIC operator, subscribers and numbers. The builder writes
no Arabic: every Arabic string below is read from the strings file or from onyx/data/live_text.json by code."""

from __future__ import annotations

import importlib
import json
import re
import types
from pathlib import Path

import pytest

import test_live_session as tls
import test_live_settings_24 as t24
import test_server_25a as t25a
from onyx import audit, gate, kb, live, runs, server
from onyx.agents.base import Proposal
from onyx.coordinator import StepResult
from onyx.model import MockModel

REPO = kb.REPO
STRINGS = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\order-25b-1-strings-2026-11-26-fable.json")
STRINGS_B = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\order-25b-1b-strings-2026-11-26-fable.json")
CHANGED_B = {("sentences_v2", "enter_code"): ("en",), ("sentences_v2", "accept_terms"): ("en",),  # order 25b-1b, A.1
             ("sentences_v2", "needs_approval"): ("en",), ("sentences_v2", "blocked"): ("en", "ar"),
             ("block_reasons", "marketing"): ("en", "ar")}
STRINGS_C = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\order-25b-1c-strings-2026-11-26-fable.json")
CHANGED_C = {("sentences_v2", "blocked"): ("en", "ar"), ("block_reasons", "general"): ("ar",),  # order 25b-1c
             ("block_reasons", "reply"): ("en", "ar")}
STRINGS_D = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\order-25b-1d-strings-2026-11-26-fable.json")
CHANGED_D = {("block_reasons", "general"): ("en", "ar"), ("block_reasons", "reply"): ()}  # order 25b-1d (reply: source)
GENERAL_SOURCE_D = ("Order 25b-1d: wording picked by Iyas on 2026-11-26, option 1 of "  # stop 2 ruling 2, word for word
                    "general-reason-options-2026-11-26-fable.html.")
CPR ="tdra-cpr-v2-en"
PRICE_AS = "claude-sonnet-5-5"
SHOWN = {"automated_disclosure": "sentence", "message_to_customer": "text"}
PRE_CODE = "To confirm the purchase you must complete a two-factor authentication step."  # the model's old line (A.6)
OLD_LOG = REPO / "runs" / "check-ask-not-sale" / "B1-S1-en-chat1.jsonl"  # order 25e, made before this order
FLAGS = {"asks_for_person": False, "denies_recorded_act": False}
OWN_PLAN_CLAUSES = ("24.10", "3.3", "16.9.2")
LRI, PDI = live.ISOLATE
UK, DATA = "ROAM-UK-7D", "DATA-10GB-MONTHLY"


def _text():
    return live.live_text()


def V2(name, lang):
    return _text()["sentences_v2"][name][lang]


def _q(clause):
    return kb.get_chunk(CPR, clause)["text_en"][:60]


def _retriever(*clauses):
    return lambda query, documents, k: [kb.get_chunk(CPR, c) for c in clauses]


def _sale(**over):
    args = {"target": "subscriber", "clause_ids": [f"{CPR}:4.3"], "quote": _q("4.3"), "rationale": "asked for it",
            "deadline": None, "sku": UK, "price_aed": 95, "outbound": False, "third_party_charge": False,
            "out_of_bundle": False, "consumer_complaint": False, "message": PRE_CODE, "language": "en", **FLAGS}
    return {"tool_calls": [("propose_sale", {**args, **over})]}


def _session(tmp_path, script=None, subscriber="S1", lang="en", clauses=("4.3", "4.4", "13.6"), name="chat.jsonl",
             codes=None, **kw):
    codes = iter(codes or ["111111", "222222", "333333", "444444"])
    return live.LiveSession(subscriber, lang, MockModel(script or {}), _retriever(*clauses), tmp_path / name,
                            price_as=PRICE_AS, otp=lambda: next(codes), **kw)


def _read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


def _copy_script():
    import importlib.util  # noqa: PLC0415

    spec = importlib.util.spec_from_file_location("words_buttons_25b1", REPO / "scripts" / "words_buttons_25b1.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _shown(events):
    return [e["new_value"][SHOWN[e["action"]]] for e in events if e["action"] in SHOWN]


def _assert_replays_equal(session, tmp_path):
    path = session.log_path
    assert audit.verify(path)
    recorded = _read(path)
    replayed = live.replay_session(path, tmp_path / "replay.jsonl")._events()
    assert runs.decisions_of(replayed) == runs.decisions_of(recorded)
    assert _shown(replayed) == _shown(recorded)


# --- 1: every added string equals the strings file ---------------------------------------------------------------

def test_1_every_added_string_equals_the_strings_file():
    if not (STRINGS.exists() and STRINGS_B.exists() and STRINGS_C.exists() and STRINGS_D.exists()):
        print(f"\n{STRINGS}, {STRINGS_B.name}, {STRINGS_C.name} or {STRINGS_D.name} not on this machine: skipped")
        pytest.skip("strings file not present")
    strings = json.loads(STRINGS.read_text(encoding="utf-8"))
    fixes = json.loads(STRINGS_B.read_text(encoding="utf-8"))  # 25b-1b replaces seven values of 25b-1
    fixes_c = json.loads(STRINGS_C.read_text(encoding="utf-8"))  # 25b-1c then replaces five texts
    fixes_d = json.loads(STRINGS_D.read_text(encoding="utf-8"))  # 25b-1d then replaces reason 'general'
    sources = {}
    for changed, f in ((CHANGED_B, fixes), (CHANGED_C, fixes_c), (CHANGED_D, fixes_d)):
        for (block, name), langs in changed.items():
            for lang in langs:
                strings["sentences" if block == "sentences_v2" else block][name][lang] = f[block][name][lang]
            sources[(block, name)] = f[block][name]["source"]
    sources[("block_reasons", "general")] = GENERAL_SOURCE_D  # 25b-1d stop 2 ruling 2 replaces the strings file's
    copy = _copy_script()

    live_text, page_text = _text(), json.loads(server.PAGE_TEXT.read_text(encoding="utf-8"))
    compared = 0
    for name, s in strings["sentences"].items():
        for lang in ("en", "ar"):
            assert live_text["sentences_v2"][name][lang] == s[lang], (name, lang)
            compared += 1
    for section, target in (("sale_term", "sale_term"), ("units", "unit_forms"), ("block_reasons", "block_reasons")):
        for name, v in strings[section].items():
            if name == "about":
                continue
            for lang in ("en", "ar"):
                assert live_text[target][name][lang] == v[lang], (section, name, lang)
                compared += 1
    for key, v in strings["people"].items():
        if key != "about":
            assert live_text["people"][key] == v, key
            compared += 1
    for section in ("page_text", "staff_page_text"):
        for name, v in strings[section].items():
            if name == "about":
                continue
            for lang in ("en", "ar"):
                if lang in v:
                    assert page_text[name][lang] == v[lang], (section, name, lang)
                    compared += 1
    assert live_text["sentences"]["opening"]["en"].startswith("You are chatting")  # the old sentences stay
    assert all(e["checked"] is False for e in live_text["sentences_v2"].values())
    for (block, name), source in sources.items():  # 25b-1b, 25b-1c and 25b-1d set each changed entry's source
        assert live_text[block][name]["source"] == source, (block, name)
    made = json.loads(copy.dump_live({**live_text, **copy.live_entries(strings)}))
    for (block, name), source in sources.items():
        made[block][name]["source"] = source
    assert made == live_text  # the 25b-1 copy script, given the 25b-1b/1c/1d values and sources, makes the file as it is
    assert json.loads(copy.dump_page(copy.page_entries(strings, page_text))) == page_text
    print(f"\n{compared} strings compared with {STRINGS.name}, {STRINGS_B.name}, {STRINGS_C.name} and "
          f"{STRINGS_D.name}: all equal")


# --- 2: filled sentences, word for word ---------------------------------------------------------------------------

def test_2_filled_sentences_word_for_word(tmp_path):
    s = _session(tmp_path)
    reasons = _text()["block_reasons"]
    en = {
        "enter_code": "Dear customer, to complete this request, please enter the verification code sent to your phone "
                      "number. The request will not be carried out until the code is entered.",  # 25b-1b
        "accept_terms": "Dear customer, to complete this request, please read the terms of the offer and accept them. "
                        "The request will not be carried out before you accept.",  # 25b-1b
        "needs_approval": "Dear customer, your request needs the approval of the support team before it can be carried "
                          "out, "  # 25b-1b
                          "and it has been passed to them. Please stay in this chat; their reply will reach you here "
                          "as soon as possible.",
        "refused": "Dear customer, the support team reviewed your request and could not approve it. The support team "
                   "will contact you here as soon as possible to explain the reason and offer another option.",
        "with_staff": "Dear customer, your request is now with the support team. Please stay in this chat; their "
                      "reply will reach you here.",
        "no_reply": "Dear customer, the automated system could not answer your message. It has been passed to the "
                    "support team, who will reply to you here. You do not need to send it again.",
        "spend_cap": "Dear customer, this chat has reached the limit of what the automated system may handle. The "
                     "support team will continue with you here.",
    }
    en["no_act_cap"] = en["spend_cap"]
    for name, text in en.items():
        assert s._sentence(name, lang="en") == text, name
    for name in en:  # Arabic: the agreed text as it stands (no placeholders in these)
        assert s._sentence(name, lang="ar") == V2(live.V2_NAMES.get(name, name), "ar"), name
    blocked = ("Dear customer, we apologise. We cannot carry out this request because {}. The support team will "
               "contact you here as soon as possible to explain the situation and offer the available options.")  # 25b-1c
    for key, reason in reasons.items():
        if key in {"about"}:
            continue
        assert s._sentence("blocked", lang="en", reason=reason["en"]) == blocked.format(reason["en"]), key
        ar = s._sentence("blocked", lang="ar", reason=reason["ar"])
        assert reason["ar"] in ar and "{reason}" not in ar and ar == V2("blocked", "ar").replace("{reason}", reason["ar"])
    complaint = s._sentence("complaint", lang="en", ref="SAH-C-2026-0007 (synthetic)",
                            person="Human agent H-01 (synthetic)", ack=live.unit_text("1", "business day", "en"),
                            conclude=live.unit_text("20", "business days", "en"))
    assert complaint == ("Dear customer, your complaint is recorded under reference SAH-C-2026-0007 (synthetic). From "
                         "now on Human agent H-01 (synthetic) handles your complaint, not the automated system. You "
                         "will receive an acknowledgement within 1 business day, and the complaint should be concluded "
                         "within 20 business days. Please keep the reference number. You do not need to write again "
                         "what you have already told us.")
    uk, data = live.catalogue_item(UK), live.catalogue_item(DATA)
    assert live.sale_done_text(uk, "en") == ("Dear customer, your request is complete: UK roaming bundle, 7 days has "
                                             "been added to your account. Price: AED 95. It is charged once, lasts "
                                             "7 days, and does not renew.")
    assert live.sale_done_text(data, "en") == ("Dear customer, your request is complete: Monthly 10 GB data bundle "
                                               "(synthetic) has been added to your account. Price: AED 60. It is "
                                               "charged every month until you cancel it.")
    terms_ = _text()["sale_term"]
    for item, term in ((uk, terms_["once"]["ar"].format(days=live.unit_text(7, "days", "ar"))),
                       (data, terms_["monthly"]["ar"])):
        assert live.sale_done_text(item, "ar") == V2("sale_done", "ar").format(
            item=item["name_ar"], price=str(item["price_aed"]), term=term)
    forms = _text()["unit_forms"]
    english = {"business days": {1: "1 business day", 2: "2 business days", 3: "3 business days",
                                 10: "10 business days", 11: "11 business days", 20: "20 business days"},
               "days": {1: "1 day", 2: "2 days", 3: "3 days", 10: "10 days", 11: "11 days", 20: "20 days"}}
    arabic_key = {1: "1", 2: "2", 3: "3-10", 10: "3-10", 11: "11+", 20: "11+"}
    for unit, by_n in english.items():
        for n, text in by_n.items():
            assert live.unit_text(n, unit, "en") == text
            assert live.unit_text(n, unit, "ar") == forms[unit]["ar"][arabic_key[n]].format(n=n)
    print(f"\nsentences 2 to 11 filled, both languages; block reasons {len(set(reasons) - {'about'})}; unit forms for "
          f"{sorted(arabic_key)} in two units: all equal")


# --- 3: the promise test (Iyas, 2026-11-20): after sentences 4 to 10, an open case for that chat -------------------

def _promise(session, shown, sentence):
    assert sentence in shown, (sentence, shown)
    cases = session.open_cases()
    print(f"\nshown {shown[-1][:70]}...; open cases {[(c['id'], c['kind']) for c in cases]}")
    assert cases


def test_3_promise_sentence_4_needs_approval(tmp_path):
    s = _session(tmp_path, {"chat-S5-1-care": t24._own_plan()}, subscriber="S5", clauses=OWN_PLAN_CLAUSES)
    _promise(s, s.say("What plan am I on?"), V2("needs_approval", "en"))


def test_3_promise_sentence_5_blocked(tmp_path):
    s = _session(tmp_path, {"chat-D1-1-care": _sale(outbound=True)}, subscriber="D1")
    reason = _text()["block_reasons"]["general"]["en"]
    _promise(s, s.say("what offers do you have?"), V2("blocked", "en").format(reason=reason))


def test_3_promise_sentence_6_refused(tmp_path):
    s = _session(tmp_path, {"chat-S5-1-care": t24._own_plan()}, subscriber="S5", clauses=OWN_PLAN_CLAUSES)
    s.say("What plan am I on?")
    shown = s.refuse("C-1", "Human agent H-04 (synthetic)", "not today")
    _promise(s, shown, V2("refused", "en"))
    assert [c["kind"] for c in s.open_cases()] == ["handover"] and s.is_with_staff()


def test_3_promise_sentence_7_complaint(tmp_path):
    s = _session(tmp_path, subscriber="S3")
    shown = s.file_complaint()
    assert len(shown) == 1 and shown[0].startswith(V2("complaint", "en").split("{ref}")[0])
    _promise(s, shown, shown[0])


def test_3_promise_sentence_8_with_staff(tmp_path):
    s = _session(tmp_path, {"chat-S1-1-care": _sale(asks_for_person=True)})
    _promise(s, s.say("I want to talk to a person."), V2("with_staff", "en"))


def test_3_promise_sentence_9_no_reply(tmp_path):
    def broken(query, documents, k):
        raise RuntimeError("the index is gone")

    s = live.LiveSession("S1", "en", MockModel(), broken, tmp_path / "chat.jsonl", price_as=PRICE_AS)
    _promise(s, s.say("hello"), V2("no_reply", "en"))


def test_3_promise_sentence_10_limit(tmp_path):
    s = _session(tmp_path, {}, spend_cap_usd=0.000001)
    _promise(s, s.say("What plan am I on?"), V2("limit", "en"))


# --- 4: the sale path under the flag ----------------------------------------------------------------------------------

def test_4_the_sale_path(tmp_path):
    s = _session(tmp_path, {"chat-S1-1-care": _sale()})
    lines = [s.say("Add the UK bundle.")]
    assert lines[-1] == [V2("accept_terms", "en")] and s.sale_needs()["terms"]
    lines.append(s.accept_terms())
    events = s._events()
    calls = [e["new_value"]["call"] for e in events if e["action"] == "session_call"]
    assert lines[-1] == [V2("enter_code", "en")]
    assert [e["action"] for e in events].count("otp_sent") == 1 and "send_otp" not in calls  # ruling 3
    assert s.submit_otp("999999") == []  # a wrong code: no chat line
    s.send_otp()  # "Send a new code"
    lines.append(s.submit_otp("222222"))
    item = live.catalogue_item(UK)
    assert lines[-1] == [live.sale_done_text(item, "en")] and "AED 95" in lines[-1][0] and "7 days" in lines[-1][0]
    events = s._events()
    hold_at = next(i for i, e in enumerate(events) if e["action"] == "case_opened")
    after = _shown(events[hold_at:])
    assert PRE_CODE not in " ".join(after) and PRE_CODE not in " ".join(_shown(events))
    done = [e for e in events if e["action"] == "message_to_customer" and e["source"] == live.SALE_DONE_SOURCE]
    assert len(done) == 1 and done[0]["actor"] == "coordinator"
    carried = [i for i, e in enumerate(events) if e["action"] == "act_carried_out"]
    order = [e["new_value"]["call"] for e in events[:carried[0]] if e["action"] == "session_call"]
    assert order == ["say", "accept_terms", "submit_otp", "send_otp", "submit_otp"]
    _assert_replays_equal(s, tmp_path)
    print(f"\nshown after the request: {[x for line in lines for x in line]}; chain whole; replay equal")


def test_4_a_wrong_code_answers_code_wrong_through_the_server(tmp_path):
    app = t25a._app(tmp_path, {"chat-S1-1-care": _sale()}, clauses=("4.3", "4.4", "13.6"))
    c = t25a.Client(app)
    chat = t25a._start(c)
    c("POST", f"/api/chat/{chat}/say", {"text": "Add the UK bundle."})
    c("POST", f"/api/chat/{chat}/accept_terms", {})
    wrong = c("POST", f"/api/chat/{chat}/submit_otp", {"code": "not-the-code"}).json()
    assert wrong == {"shown": [], "notice": "code_wrong"}
    c("POST", f"/api/chat/{chat}/send_otp", {})
    code = c("GET", f"/api/chat/{chat}").json()["code"]
    right = c("POST", f"/api/chat/{chat}/submit_otp", {"code": code}).json()
    assert "notice" not in right and right["shown"] == [live.sale_done_text(live.catalogue_item(UK), "en")]
    print(f"\nwrong code: {wrong}; right code: {right['shown'][0][:60]}...")


# --- 5: a log made before this order replays with its old lines -------------------------------------------------------

def test_5_a_log_made_before_this_order_replays_with_its_old_lines(tmp_path):
    recorded = _read(OLD_LOG)
    assert "agreed_sentences" not in recorded[0]["new_value"]
    replayed = live.replay_session(OLD_LOG, tmp_path / "replay.jsonl")
    assert not replayed.agreed_sentences
    events = replayed._events()
    assert _shown(events) == _shown(recorded) and runs.decisions_of(events) == runs.decisions_of(recorded)
    carried = max(i for i, e in enumerate(recorded) if e["action"] == "act_carried_out")
    assert "two-factor" in " ".join(_shown(recorded[carried:]))  # the old line after the sale (event 29), kept
    print(f"\n{OLD_LOG.relative_to(REPO).as_posix()}: {len(_shown(recorded))} shown lines replayed word for word")


# --- 6: sentence 7 in both languages when the record says unknown ----------------------------------------------------

def test_6_the_complaint_acknowledgement_by_record_language(tmp_path):
    people = _text()["people"]
    support_ar = people["roster_ar"].split("{code}")[0].strip()
    s1 = _session(tmp_path / "s1", subscriber="S1").file_complaint()  # record: unknown
    assert len(s1) == 2
    assert s1[0].startswith(V2("complaint", "en").split("{ref}")[0])
    assert s1[1].startswith(V2("complaint", "ar").split("{ref}")[0])
    ar = s1[1]
    assert support_ar in ar and "Human agent" not in ar and "(synthetic)" not in ar
    assert f"{LRI}H-01{PDI}" in ar and re.search(LRI + r"SAH-C-2026-\d{4}" + PDI, ar)
    assert people["reference_suffix_ar"] in ar
    s2 = _session(tmp_path / "s2", subscriber="S2", lang="ar").file_complaint()  # record: Arabic
    assert len(s2) == 1 and s2[0].startswith(V2("complaint", "ar").split("{ref}")[0])
    s3 = _session(tmp_path / "s3", subscriber="S3").file_complaint()  # record: English
    assert len(s3) == 1 and s3[0].startswith(V2("complaint", "en").split("{ref}")[0])
    s1_ar = _session(tmp_path / "s1ar", subscriber="S1", lang="ar").file_complaint()  # the message's language first
    assert [x[:12] for x in s1_ar] == [V2("complaint", "ar")[:12], V2("complaint", "en")[:12]]
    for folder in ("s1", "s2", "s3", "s1ar"):
        log = next((tmp_path / folder).glob("*.jsonl"))
        events = _read(log)
        issued = [e for e in events if e["action"] == "complaint_reference_issued"]
        assert issued and issued[0]["entity_id"].endswith(" (synthetic)")  # the log's reference is not changed
    print(f"\nS1 (unknown): {len(s1)} lines, English first; S1 Arabic chat: Arabic first; S2: {len(s2)}; S3: {len(s3)}")


# --- 7: run-start equals a recorded run's outside RULED_DIFFERENT -------------------------------------------------------

def test_7_run_start_equals_a_recorded_runs_but_for_the_ruled_fields(tmp_path):
    assert "agreed_sentences" in live.RULED_DIFFERENT and live.live_settings()["agreed_sentences"] is True
    session = live.LiveSession("S1", "ar", MockModel(model="eu.anthropic.claude-sonnet-5-5"), _retriever(),
                               tmp_path / "chat.jsonl", provider=t24.SANDBOX)
    start = t24._start(session.log_path)
    assert start["agreed_sentences"] is True
    differ = t24._diff(start, t24._start(t24.ORDER21_START))
    print(f"\ndiffers from the order 21 run on: {sorted(differ)}")
    assert differ <= set(live.RULED_DIFFERENT), sorted(differ - set(live.RULED_DIFFERENT))


# --- 8: the staff buttons, the routes and the server log ---------------------------------------------------------------

def _case_through(app, chat_id, staff):
    view = staff("GET", f"/staff/api/chat/{chat_id}").json()
    [case] = view["cases"]
    return case


def _routes(app, chat_id, staff):
    out = {}
    for name in ("release", "refuse"):
        r = staff("POST", f"/staff/api/chat/{chat_id}/{name}", {"case": "C-1", "reason": "test 8"})
        out[name] = (r.status, r.json().get("notice"))
    return out


@pytest.mark.parametrize("kind", ["handover", "complaint", "block", "sale_waiting"])
def test_8_staff_fields_and_routes_for_each_kind(tmp_path, kind):
    scripts = {"handover": ("S1", {"chat-S1-1-care": _sale(asks_for_person=True)}, "I want to talk to a person."),
               "complaint": ("S2", {}, None),
               "block": ("D1", {"chat-D1-1-care": _sale(outbound=True)}, "what offers do you have?"),
               "sale_waiting": ("S1", {"chat-S1-1-care": _sale()}, "Add the UK bundle.")}
    subscriber, script, typed = scripts[kind]
    app = t25a._app(tmp_path, script, clauses=("4.3", "4.4", "13.6"))
    c = t25a.Client(app)
    chat = t25a._start(c, subscriber)
    if typed is None:
        c("POST", f"/api/chat/{chat}/file_complaint", {})
    else:
        c("POST", f"/api/chat/{chat}/say", {"text": typed})
    staff = t25a._sign_in(app, t25a.H01)
    case = _case_through(app, chat, staff)
    expected = {"handover": (False, False), "complaint": (False, False), "block": (False, False),
                "sale_waiting": (False, True)}[kind]
    assert (case["can_release"], case["can_refuse"]) == expected
    session = t25a._session(app, chat)
    calls_before = len([e for e in session._events() if e["action"] == "session_call"])
    r = staff("POST", f"/staff/api/chat/{chat}/release", {"case": "C-1", "reason": "test 8"})
    assert (r.status, r.json().get("notice")) == (403, "route_refused")
    refused = [e for e in t25a._server_log(app) if e["action"] == "route_refused"]
    assert refused[-1]["actor"] == t25a.H01 and refused[-1]["new_value"]["name"] == t25a.H01
    assert refused[-1]["new_value"]["case"] == "C-1" and refused[-1]["new_value"]["call"] == "release"
    if kind == "sale_waiting":
        assert "act_carried_out" not in [e["action"] for e in session._events()]  # the sale is not carried out
        r = staff("POST", f"/staff/api/chat/{chat}/refuse", {"case": "C-1", "reason": "test 8"})
        assert r.status == 200 and r.json()["shown"] == [V2("refused", "en")]
    else:
        r = staff("POST", f"/staff/api/chat/{chat}/refuse", {"case": "C-1", "reason": "test 8"})
        assert (r.status, r.json().get("notice")) == (403, "route_refused")
        calls_after = len([e for e in session._events() if e["action"] == "session_call"])
        assert calls_after == calls_before  # the session was not called
        assert [c_["id"] for c_ in session.open_cases()] == ["C-1"]  # the case still open
    print(f"\n{kind}: can_release {case['can_release']}, can_refuse {case['can_refuse']}; release route: refused "
          f"and logged under {refused[-1]['new_value']['name']}")


def test_8_a_hold_staff_may_release_has_both_buttons(tmp_path):
    app = t25a._app(tmp_path, {"chat-S5-1-care": t24._own_plan()}, clauses=OWN_PLAN_CLAUSES)
    c = t25a.Client(app)
    chat = t25a._start(c, "S5")
    c("POST", f"/api/chat/{chat}/say", {"text": "What plan am I on?"})
    staff = t25a._sign_in(app, t25a.H04)
    case = _case_through(app, chat, staff)
    assert (case["can_release"], case["can_refuse"]) == (True, True)
    r = staff("POST", f"/staff/api/chat/{chat}/release", {"case": "C-1", "reason": "checked"})
    assert r.status == 200 and r.json()["refused"] is None and r.json()["shown"] == ["You are on a postpaid plan."]
    print(f"\nown-plan hold: both buttons; release carried out: {r.json()['shown']}")


# --- 9: the adviser view ---------------------------------------------------------------------------------------------

def _stub(proposals=(), pending=None):
    return StepResult("chat-S1-2", "adviser", None, verdicts=list(proposals), pending=pending)


def test_9_the_adviser_view(tmp_path):
    nothing = server.adviser_view(_stub(pending=(Proposal("escalate_to_human"), gate.Verdict(gate.HOLD))))
    assert nothing == {"answer": "", "proposals": [], "held_for_a_person": True}
    staff_js = (server.PAGES / "staff.js").read_text(encoding="utf-8")
    assert 'a.proposals.length === 0 || a.held_for_a_person' in staff_js and 'T("adviser_nothing")' in staff_js
    script = "<script>alert(1)</script>"
    held = (Proposal("cite", "staff", {"message": f"three days {script}"}, ["cpr-4-10"], "quoted words",
                     f"my reasoning {script}"),
            gate.Verdict(gate.HOLD, ["cpr-4-10"], [{"gate": "message_gate", "kind": "check",
                                                    "text": f"a figure not in the clause {script}"}]))
    blocked = (Proposal("cite", "staff", {"message": "only informs"}, ["cpr-3-3"], "q", "r"),
               gate.Verdict(gate.BLOCK, ["cpr-3-3"], [{"gate": "message_gate", "kind": "check", "text": "stopped"}]))
    view = server.adviser_view(_stub([held, blocked]))
    assert [p["verdict"] for p in view["proposals"]] == ["hold", "block"]
    assert view["proposals"][0]["reasons"] == [f"a figure not in the clause {script}"]
    assert view["proposals"][1]["reasons"] == ["stopped"]
    app = t25a._app(tmp_path)
    c = t25a.Client(app)
    chat = t25a._start(c)
    t25a._session(app, chat).ask_adviser = lambda text: _stub([held, blocked])  # a stubbed result, said as such
    staff = t25a._sign_in(app)
    r = staff("POST", f"/staff/api/chat/{chat}/ask_adviser", {"text": "Which clause?"})
    assert r.headers["content-type"].startswith("application/json")
    got = r.json()["adviser"]["proposals"][0]
    assert got["message"].endswith(script) and got["rationale"].endswith(script) and got["reasons"][0].endswith(script)
    assert "innerHTML" not in staff_js
    print(f"\nnothing returned: {nothing}; held and blocked answers carry their reasons; <script> back as text")


# --- 10: the customer view's needs and with_staff ----------------------------------------------------------------------

def test_10_the_customer_view(tmp_path):
    app = t25a._app(tmp_path, {"chat-S1-1-care": _sale()}, clauses=("4.3", "4.4", "13.6"))
    c = t25a.Client(app)
    chat = t25a._start(c)
    view = c("GET", f"/api/chat/{chat}").json()
    assert view["needs"] == {} and view["with_staff"] is False
    c("POST", f"/api/chat/{chat}/say", {"text": "Add the UK bundle."})
    view = c("GET", f"/api/chat/{chat}").json()
    item = live.catalogue_item(UK)
    assert view["needs"] == {"terms": live.offer(item, "en")}
    assert view["needs"]["terms"]["price"] == "95" and view["needs"]["terms"]["item"] == item["name_en"]
    c("POST", f"/api/chat/{chat}/accept_terms", {})
    view = c("GET", f"/api/chat/{chat}").json()
    assert view["needs"] == {"code": True} and re.fullmatch(r"\d{6}", view["code"] or "")
    c("POST", f"/api/chat/{chat}/submit_otp", {"code": view["code"]})
    assert c("GET", f"/api/chat/{chat}").json()["needs"] == {}
    c("POST", f"/api/chat/{chat}/file_complaint", {})
    assert c("GET", f"/api/chat/{chat}").json()["with_staff"] is True
    print("\nneeds: {} -> terms (offer box) -> code -> {}; with_staff true after the complaint")


# --- 11: part E, `local` in the five lists -----------------------------------------------------------------------------

def test_11_a_log_in_runs_local_is_read_by_none_of_the_five(tmp_path):
    import sys

    sys.path.insert(0, str(REPO / "scripts"))
    import gate_lists  # noqa: PLC0415

    local = REPO / "runs" / "local" / "test-25b1-part-e.jsonl"
    assert gate_lists._rel(local).split("/")[1] in gate_lists.SKIP_ROOTS
    for name in ("test_final_order_14f", "test_final_order_14g", "test_final_order_14h"):
        module = importlib.import_module(name)
        assert local.relative_to(module.RUNS).parts[0] in module.FLAG_SKIP, name
        assert "check-words-buttons" in module.FLAG_SKIP, name
    assert "check-words-buttons" in gate_lists.SKIP_ROOTS
    session = live.LiveSession("S1", "en", MockModel(), _retriever(), tmp_path / "chat.jsonl", price_as=PRICE_AS)
    session.say("hello")
    text = session.log_path.read_bytes()
    assert b'"sent_to_provider"' in text  # a log the LIVE_SENT filter would otherwise pick up
    local.parent.mkdir(parents=True, exist_ok=True)
    try:
        local.write_bytes(text)
        done_acts = importlib.reload(importlib.import_module("test_done_acts_21"))
        assert local not in done_acts.LIVE_SENT and len(done_acts.LIVE_SENT) == 44
        print(f"\n{local.relative_to(REPO).as_posix()}: in none of the five lists; LIVE_SENT still "
              f"{len(done_acts.LIVE_SENT)}")
    finally:
        local.unlink()


# --- order 25b-1b, part B: a case behind sentence 9 ----------------------------------------------------------------

def _typed(lang):
    """The customer's message: order 27's UK_FIRST, read by code (the builder writes no Arabic)."""
    import importlib.util  # noqa: PLC0415

    spec = importlib.util.spec_from_file_location("reach_order27_typed", REPO / "scripts" / "reach_order27.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.UK_FIRST[lang]


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_25b1b_a_reply_with_no_proposal_and_no_no_act_opens_a_case(tmp_path, lang, monkeypatch):
    """The fall-through of `_answer`: nothing shown, nothing pending. Code hands the turn to a person (reason "no reply
    to show"), opens a hand-over case, and only then shows sentence 9. The real step runs on a reply that passes the
    tool check; its output is then emptied (the tool check refuses a reply with no call, so no script gives this)."""
    from onyx.agents.base import AgentOutput  # noqa: PLC0415

    s = _session(tmp_path, {"chat-S1-1-care": _sale(language=lang)}, lang=lang)
    real = s.coordinator.step

    def empty(step):
        done = real(step)
        return StepResult(done.inject, done.agent, AgentOutput("care"))

    monkeypatch.setattr(s.coordinator, "step", empty)
    shown = s.say(_typed(lang))
    events = s._events()
    actions = [e["action"] for e in events]
    assert not {"tool_check_failed", "reply_failed", "turn_failed"} & set(actions)  # the fall-through, nothing else
    assert shown == [V2("no_reply", lang)]
    assert [c["kind"] for c in s.open_cases()] == ["handover"] and s.with_staff
    assert any(live.NO_REPLY_TO_SHOW in json.dumps(e, ensure_ascii=False) for e in events)
    assert audit.verify(s.log_path)  # no replay here: a replay re-runs the recorded reply without the emptying stub
    print(f"\n{lang}: shown sentence 9; open cases {[(c['id'], c['kind']) for c in s.open_cases()]}")
