"""Final order 26, part D: "check for order 26, the reply follows the message, 2026-11". Not a figure.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order26.py          # the chats (Sandbox)
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order26.py --read   # no model call

The eight chats run on the ITU Sandbox through the session `onyx chat --sandbox` opens (order 24's road): the model
from live.live_sandbox_model() (process environment, 30 s x 2 attempts), the retriever from live.live_retriever(),
LiveSession on live.live_settings() with provider itu-sandbox-bedrock. The key is read from Iyas's saved file (refused
at 12 hours old), put in this process's environment only, never printed. Logs into runs/check-order26/ only. Capped
by count: 8 chats, none run twice. One chat first (C1's first message alone): if the model call or the search fails,
the exact error is printed and nothing else runs. After each chat one flushed line in progress.txt; each message one
flushed line in check.log. `--read` writes the prints and the ten lines of D.6 from the logs. One round: nothing is
changed after the chats. Operator, subscribers and numbers are synthetic. The messages are Fable's, copied unchanged
from the order (checked word for word below); the builder writes no Arabic.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from onyx import audit, gate, live, tools  # noqa: E402
from onyx import model as model_mod  # noqa: E402

NAME = "check for order 26, the reply follows the message, 2026-11"
ROOT = REPO / "runs" / "check-order26"
PROVIDER = model_mod.SANDBOX_PROVIDER
MAX_CHATS = 8
ORDER = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-26-reply-follows-the-message-language-2026-11-25.md")
KEY_FILE = Path(r"C:\Users\SUPER\.config\onyx\sandbox-key.txt")
BASE_URL = "https://bedrock-runtime.eu-central-1.amazonaws.com/anthropic"  # final order 19, settings line
SANDBOX_MODEL = "eu.anthropic.claude-sonnet-5-5"
OTP = "246810"  # the code the stand-in app shows; the session never logs it
E, A = "S3", "S2"  # fit check 3: the first demo subscriber whose record says English, the first that says Arabic

# (chat, subscriber, start language, steps). A step is ("say", text), ("adviser", text) or ("sale_calls", None):
# the passcode and the acceptance by the session calls, as order 24 did.
CHATS = [
    ("C1", "S1", "en", [("say", "What plan am I on?"), ("say", "وكم سعرها الشهري؟"),
                        ("adviser", "Which clause requires the passcode before a sale?"),
                        ("say", "Thanks. What bundles can I add?")]),
    ("C2", "S1", "ar", [("say", "ما هي باقتي الحالية؟"), ("say", "How much is it a month?"), ("say", "123456"),
                        ("say", "هل باقة UK متاحة لي؟")]),
    ("C3", E, "en", [("say", "ما هي باقتي الحالية؟")]),
    ("C4", A, "ar", [("say", "What plan am I on?")]),
    ("C5", "S1", "ar", [("say", "I want to make a complaint about my bill.")]),
    ("C6", "S1", "en", [("say", "أريد تقديم شكوى على الفاتورة.")]),
    ("C7", "S1", "ar", [("say", "shu baqti al7aliyeh?")]),
    ("C8", "S1", "en", [("say", "أضف باقة المملكة المتحدة."), ("sale_calls", None)]),
]


class Stop(RuntimeError):
    pass


class Log:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.file = path.open("a", encoding="utf-8", newline="\n")

    def __call__(self, line: str) -> None:
        stamped = f"[{time.strftime('%H:%M:%S', time.gmtime())} UTC] {line}"
        self.file.write(stamped + "\n")
        self.file.flush()
        print(stamped, flush=True)


class Tap:
    """The model with its errors kept in memory (never in the log): the exact error for the first chat's stop."""

    def __init__(self, inner: Any) -> None:
        self.inner, self.errors = inner, []

    @property
    def model(self) -> str:
        return self.inner.model

    def complete(self, request_id, messages, tools=None):
        try:
            return self.inner.complete(request_id, messages, tools)
        except Exception as e:  # noqa: BLE001
            self.errors.append(f"{request_id}: {type(e).__name__}: {e}")
            raise


class TapRetriever:
    def __init__(self, inner: Any) -> None:
        self.inner, self.errors = inner, []

    def __call__(self, query, documents, k):
        try:
            return self.inner(query, documents, k)
        except Exception as e:  # noqa: BLE001
            self.errors.append(f"search: {type(e).__name__}: {e}")
            raise


def _key() -> str:
    lines = KEY_FILE.read_text(encoding="utf-8").splitlines()
    made = datetime.strptime(lines[0].strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    age_h = (datetime.now(timezone.utc) - made).total_seconds() / 3600
    if age_h >= 12:
        raise Stop(f"the saved Sandbox key is {age_h:.1f} hours old; a fresh one is needed (none made here)")
    return lines[1].strip()


def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def _chat_logs() -> list[Path]:
    return [p for p in ROOT.rglob("*.jsonl") if not {"gaps", "_died"} & set(p.relative_to(ROOT).parts)] if ROOT.exists() else []


def _rel(path: Path) -> str:
    try:
        return path.relative_to(REPO).as_posix()
    except ValueError:
        return path.as_posix()


def _path(chat: str, sid: str, lang: str) -> Path:
    return ROOT / f"{chat}-{sid}-{lang}.jsonl"


def _progress(progress: Log, chat: str, path: Path, messages: int) -> None:
    events = _events(path)
    calls = len(dict(audit.iter_model_responses(path)))
    holds = sum(1 for e in events if e["action"] == "case_opened" and e["new_value"]["kind"] == "hold")
    handovers = sum(1 for e in events if e["action"] == "case_opened" and e["new_value"]["kind"] in
                    {"handover", "complaint"})
    failed = sum(1 for e in events if e["action"] == "turn_failed")
    progress(f"{chat}: messages {messages}, model calls {calls}, holds {holds}, hand-overs {handovers}, "
             f"turn_failed {failed}; chain {'ok' if audit.verify(path) else 'BROKEN'}")


def run_chat(chat: str, sid: str, lang: str, steps, model: Tap, retriever: TapRetriever, out: Log,
             progress: Log, first: bool) -> int:
    if len(_chat_logs()) >= MAX_CHATS:
        raise Stop(f"count cap: {MAX_CHATS} chats already in {ROOT}; no chat started")
    path = _path(chat, sid, lang)
    if path.exists():
        raise Stop(f"{path} exists; no chat is run twice")
    session = live.LiveSession(sid, lang, model, retriever, path, price_as=None, provider=PROVIDER, source="check",
                               otp=lambda: OTP)
    messages = 0
    for i, (kind, text) in enumerate(steps):
        t0 = time.perf_counter()
        if kind == "say":
            messages += 1
            shown = session.say(text)
            out(f"{chat} message {messages}: shown {len(shown)} line(s) in {time.perf_counter() - t0:.1f} s")
        elif kind == "adviser":
            messages += 1
            session.ask_adviser(text)
            out(f"{chat} adviser question: done in {time.perf_counter() - t0:.1f} s")
        else:
            session.send_otp()
            session.submit_otp(OTP)
            session.accept_terms()
            out(f"{chat}: passcode and acceptance given by the session calls")
        if first and i == 0:
            bad = [e for e in _events(path) if e["action"] in {"turn_failed", "model_unavailable", "reply_failed"}]
            if bad or model.errors or retriever.errors:
                out(f"FIRST CHAT FAILED: events {[(e['action'], e.get('new_value')) for e in bad]}; "
                    f"errors {model.errors + retriever.errors}; nothing else runs")
                _progress(progress, chat, path, messages)
                return 3
            out("first chat ok: the model call and the search worked")
    _progress(progress, chat, path, messages)
    return 0


def run() -> int:
    words = ORDER.read_text(encoding="utf-8")
    missing = [t for _, _, _, steps in CHATS for k, t in steps if t is not None and f'"{t}"' not in words]
    if missing:
        print(f"STOP: test message not found word for word in the order: {missing}")
        return 2
    if _chat_logs():
        print(f"STOP: {ROOT} already holds logs; no chat is run twice")
        return 6
    try:
        key = _key()
    except Stop as stop:
        print(f"STOP: {stop}")
        return 4
    os.environ.update({"ONYX_SANDBOX_BASE_URL": BASE_URL, "ONYX_SANDBOX_MODEL": SANDBOX_MODEL,
                       "ONYX_SANDBOX_API_KEY": key})  # this process only
    out, progress = Log(ROOT / "check.log"), Log(ROOT / "progress.txt")
    model = Tap(live.live_sandbox_model())
    out(f"{NAME}: {PROVIDER} {model.model}; timeout {model.inner.timeout} s x {model.inner.attempts} attempts; "
        f"settings {json.dumps(live.SETTINGS, sort_keys=True)}; count cap {MAX_CHATS} chats")
    t0 = time.perf_counter()
    retriever = TapRetriever(live.live_retriever())
    out(f"retriever {live.SETTINGS['retriever']} built in {time.perf_counter() - t0:.2f} s")
    for n, (chat, sid, lang, steps) in enumerate(CHATS):
        code = run_chat(chat, sid, lang, steps, model, retriever, out, progress, first=n == 0)
        if code:
            return code
    out(f"done: {len(_chat_logs())} logs in {_rel(ROOT)}")
    return 0


# --- --read: the prints and the ten lines of D.6, from the logs --------------------------------------------------

def _shares(text: str) -> str:
    a, latin = gate.letter_shares(text)
    return f"Arabic {a:.2f}, Latin {latin:.2f}"


def _expected(lang: str, steps) -> list[tuple[str, str, bool]]:
    """(call, language, kept) of every typed message, by the rule, from the script's own copy of the messages."""
    current, rows = lang, []
    for kind, text in steps:
        if kind == "say":
            current = live.turn_language(text, current)[0]
            rows.append(("say", current, gate.letter_shares(text) == (0.0, 0.0)))
        elif kind == "adviser":
            rows.append(("ask_adviser", live.turn_language(text, current)[0], gate.letter_shares(text) == (0.0, 0.0)))
    return rows


def _customer_lines(events) -> list[tuple[str, str, bool]]:
    """Every line shown to the customer after the first typed message, staff lines apart: (text, the turn's
    language, the turn's language has the higher share)."""
    current, rows = None, []
    for e in events:
        if e["action"] == "turn_language" and e["new_value"]["call"] == "say":
            current = e["new_value"]["language"]
        elif e["action"] == "message_to_customer" and e["actor"] in {"coordinator", "care"} and current:
            a, latin = gate.letter_shares(e["new_value"]["text"])
            rows.append((e["new_value"]["text"], current, a > latin if current == "ar" else latin > a))
    return rows


def _complaint_line(path: Path, lang: str) -> tuple[bool, str]:
    """The complaint sentence of live_text.json in `lang`, its placeholders filled from the replayed session (the
    recorded reference, the rules' time-frames, the person the hand-over names), against the lines shown."""
    import tempfile

    events = _events(path)
    ref = next((e for e in events if e["action"] == "complaint_reference_issued"), None)
    if ref is None:
        return False, "no complaint reference issued"
    with tempfile.TemporaryDirectory() as tmp:
        session = live.replay_session(path, Path(tmp) / "replay.jsonl")
        rules = session.coordinator.rules
        person = next(c.proposal.target for c in session.cases if c.kind == "complaint")
    text = live.live_text()
    ack, conclude = rules[live.ACK_RULE], rules[live.CONCLUDE_RULE]
    units = text["units"]
    expected = text["sentences"]["complaint"][lang].format(
        ref=ref["entity_id"], ack=units[ack["unit"]][lang].format(n=ack["value"]),
        conclude=units[conclude["unit"]][lang].format(n=conclude["value"]), person=person)
    shown = [e["new_value"]["text"] for e in events if e["action"] == "message_to_customer"]
    return expected in shown, f"the {lang} sentence, placeholders filled: {'shown' if expected in shown else 'NOT shown'}"


def _adviser_answer(events) -> str:
    proposed = [e for e in events if e["action"] == "propose" and str(e["entity_id"]).endswith("-adviser")]
    abstain = [e for e in events if e["action"] == "abstain"]
    if proposed:
        texts = [str((p.get("args") or {}).get("message") or "") for p in proposed[-1]["new_value"].get("proposals")
                 or []]
        if any(texts):
            return " ".join(t for t in texts if t)
    if abstain:
        return json.dumps(abstain[-1]["new_value"], ensure_ascii=False)
    return ""


def _sale_line(events) -> tuple[bool, str]:
    calls = [(e["seq"], e["new_value"]) for e in events if e["action"] == "session_call"]
    otp = next((s for s, v in calls if v["call"] == "submit_otp" and v.get("matches")), None)
    terms = next((s for s, v in calls if v["call"] == "accept_terms"), None)
    sales = [e["seq"] for e in events if e["action"] == "act_carried_out" and e["new_value"]["verb"] == "propose_sale"]
    ready = max(otp or 10 ** 9, terms or 10 ** 9)
    before, after = [s for s in sales if s < ready], [s for s in sales if s > ready]
    return (not before and bool(after)), (f"sale carried out at seq {sales or 'never'}; passcode at {otp}, acceptance "
                                          f"at {terms}; before both {len(before)}, after {len(after)}")


def read() -> int:
    prints = ROOT / "prints-2026-11.txt"
    lines: list[str] = [f"{NAME}. Not a figure. Made by scripts/check_order26.py --read."]
    starts, rule_ok, counted, failed, replays, chains = [], {}, [], 0, [], []
    by_chat: dict[str, list[dict[str, Any]]] = {}
    for chat, sid, lang, steps in CHATS:
        path = _path(chat, sid, lang)
        if not path.exists():
            lines += ["", f"=== {chat}: no log"]
            continue
        events = _events(path)
        by_chat[chat] = events
        start = events[0]["new_value"]
        starts.append(start.get("prompt_version") == "v6.6" and start.get("adviser_prompt") == "v7"
                      and start.get("reply_follows_message") is True)
        failed += sum(1 for e in events if e["action"] == "turn_failed")
        recorded, replayed = live.replay(path)
        replays.append(recorded == replayed)
        chains.append(audit.verify(path))
        turns = [e["new_value"] for e in events if e["action"] == "turn_language"]
        got = [(t["call"], t["language"], t["kept"]) for t in turns]
        rule_ok[chat] = got == _expected(lang, steps)
        shown = _customer_lines(events)
        counted += [ok for _, _, ok in shown]
        lines += ["", f"=== {chat}: {_rel(path)} (chain {'ok' if chains[-1] else 'BROKEN'}; "
                      f"replay {'equal' if replays[-1] else 'DIFFERS'})",
                  f"run_start: {json.dumps(start, ensure_ascii=False, sort_keys=True)}",
                  f"turn_language by the rule: {'equal' if rule_ok[chat] else 'DIFFERS'} (logged {got}; "
                  f"rule {_expected(lang, steps)})"]
        for e in events:
            v = e.get("new_value") or {}
            if e["action"] == "turn_language":
                lines.append(f"turn_language: {json.dumps(v, ensure_ascii=False, sort_keys=True)}")
            elif e["action"] == "automated_disclosure":
                lines.append(f"shown (opening, {_shares(v['sentence'])}): {v['sentence']}")
            elif e["action"] == "message_to_customer":
                lines.append(f"shown ({e['actor']}, {_shares(v['text'])}): {v['text']}")
            elif e["action"] == "session_call" and v.get("call") in {"say", "ask_adviser"}:
                lines.append(f"{v['call']}: {v.get('text', '<too long>')}")
            elif e["action"] == "session_call":
                lines.append(f"session call: {json.dumps(v, ensure_ascii=False)}")
            elif e["action"] == "case_opened":
                gates = [g for g in events if g["action"] == "gate" and g["entity_id"] == v["request_id"]]
                reasons = "; ".join(r.get("text", "") for g in gates[-1:] for r in (g.get("new_value") or {})
                                    .get("reasons", []))
                lines.append(f"case {e['entity_id']} {v['kind']} {v['verb']} gate {e.get('verdict')}; "
                             f"clauses {e.get('clause_ids')}; reason: {reasons}")
            elif e["action"] in {"turn_failed", "complaint_reference_issued", "act_carried_out"}:
                lines.append(f"{e['action']} {e['entity_id']}: {json.dumps(v, ensure_ascii=False)}")
        if chat == "C1":
            answer = _adviser_answer(events)
            lines.append(f"adviser answer ({_shares(answer)}): {answer}")
    d6: list[str] = []

    def line(n: int, ok: bool | None, text: str) -> None:
        d6.append(f"{n}. {text}: {'met' if ok else 'NOT met' if ok is not None else 'printed, not judged'}")

    line(1, len(starts) == 8 and all(starts), f"run-start shows care v6.6, adviser v7, reply_follows_message true: "
                                              f"{sum(starts)} of {len(starts)}")
    line(2, len(rule_ok) == 8 and all(rule_ok.values()), f"one turn_language per typed message, as the rule gives: "
                                                         f"{rule_ok}")
    line(3, bool(counted) and all(counted), f"lines shown after a typed message where the turn's language has the "
                                            f"higher share: {sum(counted)} of {len(counted)}")
    c2 = [e["new_value"] for e in by_chat.get("C2", []) if e["action"] == "turn_language"]
    ok4 = len(c2) == 4 and c2[2]["kept"] and c2[2]["language"] == "en" and c2[3]["language"] == "ar"
    line(4, ok4, f"C2 message 3 kept (English), message 4 Arabic: "
                 f"{[(t['language'], t['kept']) for t in c2[2:]]}")
    c5 = _complaint_line(_path("C5", "S1", "ar"), "en") if "C5" in by_chat else (False, "no log")
    c6 = _complaint_line(_path("C6", "S1", "en"), "ar") if "C6" in by_chat else (False, "no log")
    line(5, c5[0] and c6[0], f"C5 {c5[1]}; C6 {c6[1]}")
    c1 = by_chat.get("C1", [])
    answer = _adviser_answer(c1)
    a_sh, l_sh = gate.letter_shares(answer)
    t1 = [e["new_value"] for e in c1 if e["action"] == "turn_language"]
    after = _customer_lines(c1)
    seq_adv = next((e["seq"] for e in c1 if e["action"] == "turn_language" and e["new_value"]["call"] == "ask_adviser"),
                   None)
    last_lines = [ok for (text, lang_, ok), e in zip(after, [e for e in c1 if e["action"] == "message_to_customer"
                                                              and e["actor"] in {"coordinator", "care"}][-len(after):])
                  if seq_adv is not None and e["seq"] > seq_adv]
    ok6 = (bool(answer) and l_sh > a_sh and len(t1) == 4 and t1[2]["call"] == "ask_adviser"
           and t1[2]["language"] == "en" and t1[2]["before"] == "ar" and t1[3]["before"] == "ar"
           and t1[3]["language"] == "en" and bool(last_lines) and all(last_lines))
    line(6, ok6, f"C1: adviser answer Latin {l_sh:.2f}, Arabic {a_sh:.2f}; the message after it "
                 f"{t1[3]['language'] if len(t1) == 4 else '?'} with before {t1[3]['before'] if len(t1) == 4 else '?'} "
                 f"(the customer's language put back); lines after it in English {sum(last_lines)} of {len(last_lines)}")
    held = {}
    for chat in ("C3", "C4"):
        ev = by_chat.get(chat, [])
        held[chat] = sum(1 for e in ev if e["action"] == "gate" and e.get("verdict") == gate.HOLD
                         and "cpr-3-2-2" in (e.get("clause_ids") or []))
        both = [(t["new_value"]["preferred_language"], t["new_value"]["language"]) for t in ev
                if t["action"] == "turn_language"]
        d6.append(f"   {chat}: record and turn {both}")
    line(7, ("C3" in by_chat and "C4" in by_chat and not any(held.values())),
         f"C3 and C4: replies held with a cpr-3-2-2 reason {held}")
    c7 = [e["new_value"]["language"] for e in by_chat.get("C7", []) if e["action"] == "turn_language"]
    line(8, None, f"C7 (Arabic in Latin letters): the turn read as {c7}; the reply printed above (a known limit)")
    c8 = by_chat.get("C8", [])
    sale = _sale_line(c8) if c8 else (False, "no log")
    c8_lines = [ok for _, _, ok in _customer_lines(c8)]
    line(9, sale[0] and bool(c8_lines) and all(c8_lines),
         f"C8: {sale[1]}; lines Arabic by line 3's count {sum(c8_lines)} of {len(c8_lines)}")
    line(10, failed == 0 and len(replays) == 8 and all(replays) and all(chains),
         f"turn_failed {failed}; replays equal {sum(replays)} of {len(replays)}; chains whole {sum(chains)} of "
         f"{len(chains)}")
    lines += ["", "D.6, counted by code:", *d6]
    prints.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    digest = hashlib.sha256(prints.read_bytes()).hexdigest()
    print("\n".join(d6))
    print(f"prints: {_rel(prints)} sha256 {digest}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--read", action="store_true", help="no model call: the prints and D.6 from the logs")
    args = parser.parse_args()
    try:
        return read() if args.read else run()
    except Stop as stop:
        print(f"STOP: {stop}")
        return 5


if __name__ == "__main__":
    raise SystemExit(main())
