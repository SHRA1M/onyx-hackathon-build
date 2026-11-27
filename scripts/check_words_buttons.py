"""Final order 25b-1, G.2 and G.3: "check for order 25b-1, the words and the buttons, 2026-11". The ITU Sandbox
(Sonnet 5.5 on Bedrock), through the pages' own routes of `onyx serve --sandbox`. Not a figure for the judges.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_words_buttons.py --first   # chat 0
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_words_buttons.py --rest    # chats 1-8
    uv run python -X utf8 scripts/check_words_buttons.py --print                                       # prints file

The Sandbox key is read from Iyas's saved file (refused at 12 hours), put in the server process's environment only,
never printed. A staff passcode is made for the run and never saved. The live clock stays 30 s x 2 attempts. One
round: a chat already started is never run again. After each chat one flushed line goes to progress.txt. Made-up
subscribers only. The builder writes no Arabic: chat 2's typed text is order 27's UK_FIRST, copied unchanged there.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import check_order25a as o25  # noqa: E402
import reach_order27 as r27  # noqa: E402

from onyx import audit, live, runs  # noqa: E402

NAME = "check for order 25b-1, the words and the buttons, 2026-11"
ROOT = REPO / "runs" / "check-words-buttons"
PRINTS = ROOT / "prints-2026-11-26.txt"
CHATS = ROOT / "chats.json"
H01, H04 = "Human agent H-01 (synthetic)", "Human agent H-04 (synthetic)"
OWN_PLAN = "What plan am I on?"
COMPLAINT = "I want to make a complaint about my last bill."
PERSON = "I want to talk to a person."
ADVISER_Q = "Which clause requires the passcode before this sale?"
STAFF_REPLY = "This is a member of staff. Your complaint is with me and I will reply here."
PASSCODE_WORDS = ("passcode", "OTP", "two-factor", "one-time", "رمز")  # G.3 line 2, copied from the order
VISITOR_CHATS = 10  # 9 chats in all
SHOWN = {"automated_disclosure": "sentence", "message_to_customer": "text"}


def _record() -> dict[str, Any]:
    return json.loads(CHATS.read_text(encoding="utf-8")) if CHATS.exists() else {}


def _save(record: dict[str, Any]) -> None:
    CHATS.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def _case_id(staff: o25.Browser, chat: str, kind: str) -> str:
    status, view = staff("GET", f"/staff/api/chat/{chat}")
    found = [c["id"] for c in view.get("cases", []) if c["kind"] == kind]
    if status != 200 or not found:
        raise o25.Stop(f"no open {kind} case in that chat (staff view {status}: "
                       f"{[(c['id'], c['kind']) for c in view.get('cases', [])]})")
    return found[-1]


def _sale(page: o25.Browser, chat: str, typed: str) -> None:
    o25._say(page, chat, typed)
    o25._call(page, f"/api/chat/{chat}/accept_terms")
    status, view = page("GET", f"/api/chat/{chat}")
    code = view.get("code") or ""
    if not re.fullmatch(r"\d{6}", code):
        raise o25.Stop(f"after the acceptance the demo phone box shows no code (needs {view.get('needs')})")
    o25._call(page, f"/api/chat/{chat}/submit_otp", {"code": code})


def _raw(page: o25.Browser, path: str, body: dict[str, Any]) -> dict[str, Any]:
    status, got = page("POST", path, body)
    return {"status": status, "got": got}


def chat_plan(customer, h01, h04, rec):
    """Each chat: (key, subscriber, lang, body). body(page, chat) runs the chat and returns what to keep."""
    def c0(p, chat):
        o25._say(p, chat, OWN_PLAN)

    def c1(p, chat):
        _sale(p, chat, r27.UK_FIRST["en"])
        rec["adviser_chat1"] = o25._call(h01, f"/staff/api/chat/{chat}/ask_adviser", {"text": ADVISER_Q})

    def c2(p, chat):
        _sale(p, chat, r27.UK_FIRST["ar"])

    def c3(p, chat):
        o25._say(p, chat, OWN_PLAN)
        o25._say(p, chat, COMPLAINT)
        o25._call(h01, f"/staff/api/chat/{chat}/reply", {"text": STAFF_REPLY})

    def c4(p, chat):
        o25._call(p, f"/api/chat/{chat}/file_complaint")

    def c5(p, chat):
        o25._say(p, chat, OWN_PLAN)
        rec["chat5_refuse"] = _raw(h04, f"/staff/api/chat/{chat}/refuse",
                                   {"case": _case_id(h04, chat, "hold"), "reason": "check chat 5: refused"})
        rec["chat5_staff_cases"] = h04("GET", f"/staff/api/chat/{chat}")[1].get("cases")

    def c6(p, chat):
        o25._say(p, chat, OWN_PLAN)
        rec["chat6_release"] = _raw(h04, f"/staff/api/chat/{chat}/release",
                                    {"case": _case_id(h04, chat, "hold"), "reason": "check chat 6: released"})

    def c7(p, chat):
        o25._say(p, chat, PERSON)
        case = _case_id(h01, chat, "handover")
        rec["chat7_routes"] = [_raw(h01, f"/staff/api/chat/{chat}/{n}", {"case": case, "reason": "check chat 7"})
                               for n in ("release", "refuse")]
        rec["chat7_staff_cases"] = h01("GET", f"/staff/api/chat/{chat}")[1].get("cases")

    def c8(p, chat):
        o25._say(p, chat, r27.UK_FIRST["en"])
        rec["chat8_release"] = _raw(h01, f"/staff/api/chat/{chat}/release",
                                    {"case": _case_id(h01, chat, "hold"), "reason": "check chat 8: by hand"})

    return [("0", "S1", "en", c0), ("1", "S1", "en", c1), ("2", "S1", "ar", c2), ("3", "S1", "en", c3),
            ("4", "S2", "ar", c4), ("5", "S5", "en", c5), ("6", "S5", "en", c6), ("7", "S1", "en", c7),
            ("8", "S1", "en", c8)]


def run(which: str) -> int:
    o25.ROOT = ROOT
    ROOT.mkdir(parents=True, exist_ok=True)
    rec = _record()
    log, progress = o25.Log(ROOT / "check.log"), o25.Log(ROOT / "progress.txt")
    if which == "first" and rec.get("chats"):
        print("STOP: the first chat was already started; nothing is run twice")
        return 1
    try:
        key = o25._key()
    except o25.Stop as stop:
        print(f"STOP: {stop}")
        return 1
    passcode = secrets.token_urlsafe(18)
    env = {**os.environ, "ONYX_SANDBOX_BASE_URL": o25.BASE_URL, "ONYX_SANDBOX_MODEL": o25.SANDBOX_MODEL,
           "ONYX_SANDBOX_API_KEY": key, "ONYX_STAFF_PASSCODE": passcode, "PYTHONUNBUFFERED": "1"}
    stdout_path = ROOT / f"server-stdout-{which}.txt"
    log(f"{NAME} ({which}): starting onyx serve --sandbox --out runs/check-words-buttons --port {o25.PORT} "
        f"--visitor-chats {VISITOR_CHATS}; live clock {live.LIVE_TIMEOUT} s x {live.LIVE_ATTEMPTS}")
    record = (ROOT / "http-record.txt").open("a", encoding="utf-8", newline="\n")
    server = subprocess.Popen([sys.executable, "-X", "utf8", "-m", "onyx", "serve", "--sandbox", "--out", str(ROOT),
                               "--port", str(o25.PORT), "--visitor-chats", str(VISITOR_CHATS)], cwd=REPO, env=env,
                              stdout=stdout_path.open("w", encoding="utf-8"), stderr=subprocess.STDOUT)
    try:
        deadline = time.monotonic() + 240
        while o25.ORIGIN not in stdout_path.read_text(encoding="utf-8", errors="replace"):
            if server.poll() is not None or time.monotonic() > deadline:
                raise o25.Stop("the server did not start; see the server-stdout file")
            time.sleep(1)
        time.sleep(2)
        log("server ready")
        h01, h04 = o25.Browser(log, record, "staff-H01"), o25.Browser(log, record, "staff-H04")
        for page, name in ((h01, H01), (h04, H04)):
            status, _ = page("POST", "/staff/api/sign_in", {"name": name, "passcode": passcode})
            if status != 200:
                raise o25.Stop(f"staff sign-in for {name} returned {status}")
        rec.setdefault("chats", {})
        plan = chat_plan(None, h01, h04, rec)
        todo = plan[:1] if which == "first" else plan[1:]
        for key_, sub, lang, body in todo:
            if key_ in rec["chats"]:
                log(f"chat {key_} already started; not run again")
                continue
            customer = o25.Browser(log, record, f"customer-chat{key_}-{sub}-{lang}")
            chat, path = o25._start(customer, sub, lang)
            rec["chats"][key_] = {"subscriber": sub, "lang": lang, "log": path.name}
            _save(rec)
            body(customer, chat)
            _save(rec)
            o25._done(progress, f"chat {key_} ({sub} {lang})", path)
            if key_ == "0":
                ev = o25._events(path)
                c = o25._counts(ev)
                bad = [{"action": e["action"], "new_value": e.get("new_value"), "reason": e.get("reason")}
                       for e in ev if e["action"] in {"model_unavailable", "retrieval_failed", "turn_failed",
                                                      "reply_failed"}]
                if bad or not c["model calls"]:
                    raise o25.Stop(f"the first chat: model calls {c['model calls']}; failures "
                                   f"{json.dumps(bad, ensure_ascii=False)[:800]}")
                log("first chat ok: the model call and the search worked")
        log(f"done: {which}")
        print(f"done: {which}")
        return 0
    except o25.Stop as stop:
        log(f"STOP: {stop}")
        progress(f"STOP: {stop}")
        print(f"STOP: {stop}")
        return 1
    finally:
        server.terminate()
        try:
            server.wait(timeout=20)
        except subprocess.TimeoutExpired:
            server.kill()
        record.close()


# --- the prints and the eight lines of G.3 (no model call) ----------------------------------------------------------

def _events(name: str) -> list[dict[str, Any]]:
    return o25._events(ROOT / name)


def _shown(events: list[dict[str, Any]]) -> list[str]:
    return [e["new_value"][SHOWN[e["action"]]] for e in events if e["action"] in SHOWN]


def _calls(events):
    return [(i, e["new_value"]) for i, e in enumerate(events) if e["action"] == "session_call"]


def _after_first_say(events):
    first = next(i for i, e in enumerate(events) if e["action"] == "session_call" and e["new_value"]["call"] == "say")
    return [e for e in events[first:] if e["action"] == "message_to_customer"]


def _server_events() -> list[dict[str, Any]]:
    return [e for p in sorted(ROOT.glob("server-*.jsonl")) for e in o25._events(p)]


def v2(name: str, lang: str) -> str:
    return live.live_text()["sentences_v2"][name][lang]


def lines_g3(rec: dict[str, Any]) -> list[tuple[str, bool, str]]:
    """The eight lines of G.3, each (line, met, what code counted)."""
    chats = rec["chats"]
    ev = {k: _events(v["log"]) for k, v in chats.items()}
    out = []
    # 1
    chains = {k: audit.verify(ROOT / v["log"]) for k, v in chats.items()}
    equal, failed = {}, {}
    for k, v in chats.items():
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            replayed = live.replay_session(ROOT / v["log"], Path(tmp) / "r.jsonl")._events()
        equal[k] = (runs.decisions_of(replayed) == runs.decisions_of(ev[k]) and _shown(replayed) == _shown(ev[k]))
        failed[k] = sum(1 for e in ev[k] if e["action"] == "turn_failed")
    met = all(chains.values()) and all(equal.values()) and not sum(failed.values())
    out.append(("1. Every chain whole, every log replays equal, 0 turn_failed", met,
                f"chains whole {sum(chains.values())}/{len(chains)}; replays equal {sum(equal.values())}/{len(equal)}; "
                f"turn_failed {sum(failed.values())}"))
    # 2 and 3
    notes2, met2, notes3, met3 = [], True, [], True
    item = live.catalogue_item("ROAM-UK-7D")
    for k, lang in (("1", "en"), ("2", "ar")):
        e = ev[k]
        shown = [m["new_value"]["text"] for m in _after_first_say(e)]
        want = [v2("accept_terms", lang), v2("enter_code", lang), live.sale_done_text(item, lang)]
        code_lines = [m["new_value"]["text"] for m in _after_first_say(e) if m["actor"] == "coordinator"]
        carried = [i for i, x in enumerate(e) if x["action"] == "act_carried_out"]
        after = _shown(e[carried[0]:]) if carried else []
        hits = sum(len(re.findall(re.escape(w), t, re.IGNORECASE if w.isascii() else 0))
                   for t in after for w in PASSCODE_WORDS)
        ok = shown == want and code_lines == want and hits == 0
        met2 = met2 and ok
        notes2.append(f"chat {k}: lines after the request {len(shown)} (equal to 3, 2, 11: {shown == want}); "
                      f"passcode words after the sale: {hits}")
        calls = _calls(e)
        accept_at = next((i for i, c in calls if c["call"] == "accept_terms"), None)
        code_at = next((i for i, c in calls if c["call"] == "submit_otp" and c.get("matches")), None)
        ok3 = bool(carried) and accept_at is not None and code_at is not None and carried[0] > max(accept_at, code_at)
        met3 = met3 and ok3
        notes3.append(f"chat {k}: acceptance at event {accept_at}, matched code at {code_at}, carried out at "
                      f"{carried[0] if carried else None}")
    out.append(("2. Chats 1 and 2: sentence 3, then 2, then 11 (AED 95, 7 days), nothing else from code; no passcode "
                "line after the sale", met2, "; ".join(notes2)))
    out.append(("3. Nothing carried out before the acceptance and the code; carried out after", met3, "; ".join(notes3)))
    # 4
    notes, met4 = [], True
    for k, langs in (("3", ["en", "ar"]), ("4", ["ar"])):
        e = ev[k]
        complaint = [m["new_value"]["text"] for m in e if m["action"] == "message_to_customer"
                     and m["source"].endswith("sentences_v2.complaint")]
        heads = [next((lg for lg in ("en", "ar") if t.startswith(v2("complaint", lg).split("{ref}")[0])), "?")
                 for t in complaint]
        ack = {lg: live.unit_text(1, "business days", lg) for lg in ("en", "ar")}
        conclude = {lg: live.unit_text(20, "business days", lg) for lg in ("en", "ar")}
        refs = [x["entity_id"] for x in e if x["action"] == "complaint_reference_issued"]
        timeframes = all(ack[lg] in t and conclude[lg] in t for lg, t in zip(heads, complaint) if lg in ack)
        opened = [x for x in e if x["action"] == "case_opened" and x["new_value"]["kind"] == "complaint"]
        ok = heads == langs and bool(refs) and timeframes and bool(opened)
        met4 = met4 and ok
        notes.append(f"chat {k}: complaint lines in {heads} (wanted {langs}); reference {bool(refs)}; time-frames "
                     f"{timeframes}; complaint case opened {len(opened)}")
    out.append(("4. Chat 3: sentence 7 in English then Arabic; chat 4: in Arabic only; reference, 1 and 20 business "
                "days, a complaint case", met4, "; ".join(notes)))
    # 5
    e5, e6 = ev["5"], ev["6"]
    s5 = [m["new_value"]["text"] for m in e5 if m["action"] == "message_to_customer"]
    open5 = [c for c in (rec.get("chat5_staff_cases") or []) if c["kind"] == "handover"]
    s6 = [m for m in e6 if m["action"] == "message_to_customer"]
    released = [x for x in e6 if x["action"] == "act_carried_out"]
    ok5 = (s5[:2] == [v2("needs_approval", "en"), v2("refused", "en")] and bool(open5)
           and len(s6) >= 2 and s6[0]["new_value"]["text"] == v2("needs_approval", "en")
           and s6[1]["actor"] == "care" and bool(released) and released[0]["actor"] == H04)
    out.append(("5. Chat 5: sentence 4, then 6, a case still open; chat 6: sentence 4, then the act's own message, "
                "under the signed-in name", ok5,
                f"chat 5 lines {len(s5)} (4 then 6: {s5[:2] == [v2('needs_approval', 'en'), v2('refused', 'en')]}), "
                f"open hand-over in the staff list {len(open5)}; chat 6 second line by {s6[1]['actor'] if len(s6) > 1 else None}, "
                f"carried out by {released[0]['actor'] if released else None}"))
    # 6
    e7 = ev["7"]
    s7 = [m["new_value"]["text"] for m in e7 if m["action"] == "message_to_customer"]
    routes = rec.get("chat7_routes") or []
    server_ev = _server_events()
    logged7 = [x for x in server_ev if x["action"] == "route_refused" and x["new_value"]["log"] == chats["7"]["log"]]
    still = [c for c in (rec.get("chat7_staff_cases") or []) if c["kind"] == "handover"]
    ok6 = (v2("with_staff", "en") in s7 and [r["got"].get("notice") for r in routes] == ["route_refused"] * 2
           and len(logged7) == 2 and all(x["new_value"]["name"] == H01 for x in logged7) and bool(still))
    out.append(("6. Chat 7: sentence 8; both routes refused and in the server log under the signed-in name; the case "
                "open", ok6, f"sentence 8 shown {v2('with_staff', 'en') in s7}; routes "
                             f"{[(r['status'], r['got'].get('notice')) for r in routes]}; server log {len(logged7)} "
                             f"under {sorted({x['new_value']['name'] for x in logged7})}; open {len(still)}"))
    # 7
    e8 = ev["8"]
    r8 = rec.get("chat8_release") or {}
    logged8 = [x for x in server_ev if x["action"] == "route_refused" and x["new_value"]["log"] == chats["8"]["log"]]
    carried8 = [x for x in e8 if x["action"] == "act_carried_out"]
    ok7 = r8.get("got", {}).get("notice") == "route_refused" and len(logged8) == 1 and not carried8
    out.append(("7. Chat 8: the release refused, in the server log; the sale not carried out", ok7,
                f"route {r8.get('status')} {r8.get('got', {}).get('notice')}; server log {len(logged8)}; carried out "
                f"{len(carried8)}"))
    # 8
    out.append(("8. The adviser's answer in chat 1, printed as shown (read, not scored)", True,
                "printed below"))
    return out


def write_prints() -> Path:
    rec = _record()
    lines = [f"{NAME}. ITU Sandbox, through the pages' routes. Not a figure for the judges. SYNTHETIC data.", ""]
    g3 = lines_g3(rec)
    lines.append("G.3, the eight lines (counted by code):")
    for text, met, note in g3:
        lines.append(f"- {'MET' if met else 'NOT MET'}: {text}. {note}")
    lines.append("")
    for k, v in rec["chats"].items():
        e = _events(v["log"])
        c = o25._counts(e)
        lines.append(f"== chat {k}: {v['subscriber']} {v['lang']}, {v['log']}; " +
                     ", ".join(f"{a} {b}" for a, b in c.items()))
        for ev_ in e:
            if ev_["action"] == "session_call":
                call = ev_["new_value"]
                lines.append(f"   [call] {call['call']}" + (f": {call['text']}" if call.get("text") else "") +
                             (f" (case {call['case']}, {call['approver']})" if call.get("case") else ""))
            elif ev_["action"] in SHOWN:
                lines.append(f"   [{ev_['actor']}] {ev_['new_value'][SHOWN[ev_['action']]]}")
            elif ev_["action"] in {"case_opened", "act_carried_out", "otp_sent", "hold_refused", "override_release",
                                   "override_refused"}:
                nv = ev_.get("new_value") or {}
                lines.append(f"   ({ev_['action']} {nv.get('kind') or nv.get('verb') or ''} by {ev_['actor']})")
    lines.append("")
    lines.append("== the adviser's answer in chat 1, as the staff page was given it")
    lines.append(json.dumps(rec.get("adviser_chat1"), ensure_ascii=False, indent=1))
    lines.append("")
    lines.append("== the staff routes sent by hand")
    for key in ("chat5_refuse", "chat6_release", "chat7_routes", "chat8_release"):
        lines.append(f"{key}: {json.dumps(rec.get(key), ensure_ascii=False)}")
    PRINTS.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    digest = hashlib.sha256(PRINTS.read_bytes()).hexdigest()
    print(f"wrote {PRINTS.relative_to(REPO).as_posix()} sha256 {digest}")
    for text, met, note in g3:
        print(f"{'MET' if met else 'NOT MET'}: {text}. {note}")
    return PRINTS


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--first", action="store_true")
    group.add_argument("--rest", action="store_true")
    group.add_argument("--print", action="store_true")
    args = parser.parse_args(argv)
    if args.print:
        write_prints()
        return 0
    return run("first" if args.first else "rest")


if __name__ == "__main__":
    sys.exit(main())
