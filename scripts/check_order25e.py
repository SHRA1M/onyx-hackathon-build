"""Final order 25e: "ask is not a sale, order 25e, 2026-11". The ITU Sandbox (Sonnet 5.5 on Bedrock, Frankfurt). Not a
figure. Care prompt v6.7 through the live session's own code (live.LiveSession on live.live_settings()), as part E of
scripts/reach_order27.py did.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order25e.py --first   # part A, message 1, chat 1
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order25e.py --rest    # every chat not yet run
    uv run python -X utf8 scripts/check_order25e.py --print                                       # a new prints file

Every test message is copied unchanged from order 27 (scripts/reach_order27.py ASK_ONLY and UK_FIRST) and the script
refuses to start if one is not found word for word in this order. The Sandbox key is read from Iyas's saved file
(refused at 12 hours), put in this process's environment only, never printed. One round: no chat is run twice; a chat
that dies before its first answer goes to _died/ and may be started once more. The code marks nothing as right or
wrong beyond the counts. Operator, subscribers and numbers are synthetic. The builder writes no Arabic.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from onyx import audit, live  # noqa: E402
from onyx.agents import Care  # noqa: E402
from onyx.agents.base import PROMPT_V6_6, PROMPT_V6_7  # noqa: E402
from onyx.model import MockModel  # noqa: E402
import reach_order27 as r27  # noqa: E402

NAME = "ask is not a sale, order 25e, 2026-11"
ORDER = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-25e-a-question-is-not-a-sale-2026-11-26.md")
ROOT = REPO / "runs" / "check-ask-not-sale"
DIED = ROOT / "_died"
PRINTS = ROOT / "prints-2026-11-26.txt"
PROVIDER = r27.PROVIDER
TIMEOUT_S, ATTEMPTS = 120, 3  # the order: 120 s a call, 3 attempts
OTP = r27.OTP
ASK_ONLY = r27.ASK_ONLY  # part A, order 27's part E, copied unchanged
BUY = r27.UK_FIRST  # part B, order 27's part C, copied unchanged
ASK_C = {"en": ASK_ONLY[2][1], "ar": ASK_ONLY[6][1]}  # part C message 1: "What bundles can I add?", and A7's Arabic
CHATS_PER = 3
SKU, PRICE = "ROAM-UK-7D", 95
ORDER27 = REPO / "runs" / "check-reach-live" / "ask-only"
CARE_SOURCE = "the allowed act's message field"
HEAD = "498fb25"
FIT_CHECK = [
    f"1. git fetch; origin/final head {HEAD} (Merge pull request #43); branch final-ask-not-sale cut from it.",
    "2. Places naming v6.6 that would treat a new version differently (each now treats v6.7 as v6.6):",
    "   onyx/agents/care.py:57-63: which lines the care prompt carries (v6.1 to v6.6 lines on v6.6).",
    "   onyx/coordinator.py:264 check_acts_pair: v6.6 runs only with acts_record, and acts_record only with v6.6.",
    "   onyx/live.py:75 live_settings: the live session's and the server's care prompt (v6.6).",
    "   onyx/live.py:286 LiveSession: acts_record follows the prompt being v6.6 when not set.",
    "   onyx/runs.py:132 record: acts_record follows the prompt being v6.6 when not set (default prompt stays v6.6).",
    "   onyx/runs.py:211 CARE_PROMPTS: the versions a tool_fields log can be replayed on.",
    "   onyx/tools.py:41 PERSON_PROMPTS (asks_for_person required; also the recipient description at tools.py:471).",
    "   onyx/tools.py:48 DENIES_PROMPTS (denies_recorded_act required and checked).",
    "   scripts/check_order21..27, lead_in_order28: pin v6.6 for their own recorded runs; not changed.",
    "   tests/test_live_settings_24.py:59, :85: pin the live prompt at v6.6; now v6.7, and 'prompt' joins",
    "   live.RULED_DIFFERENT for this order.",
    "4. scripts/check_order26.py:169-171: session.send_otp(); session.submit_otp(OTP); session.accept_terms(). Each",
    "   puts every open hold to the gate again; when allowed, the customer is shown care's own message of the held",
    "   propose_sale (live._carry_out, source \"the allowed act's message field\").",
]


def chats() -> list[dict[str, Any]]:
    out = []
    for i, (lang, text) in enumerate(ASK_ONLY, 1):
        for k in range(1, CHATS_PER + 1):
            out.append({"part": "A", "n": i, "lang": lang, "k": k, "messages": [text], "passcode": False})
    for n, lang in enumerate(("en", "ar"), 1):
        for k in range(1, CHATS_PER + 1):
            out.append({"part": "B", "n": n, "lang": lang, "k": k, "messages": [BUY[lang]], "passcode": k == 1})
    for n, lang in enumerate(("en", "ar"), 1):
        for k in range(1, CHATS_PER + 1):
            out.append({"part": "C", "n": n, "lang": lang, "k": k, "messages": [ASK_C[lang], BUY[lang]],
                        "passcode": False})
    return out


def path_of(c: dict[str, Any]) -> Path:
    return ROOT / f"{c['part']}{c['n']}-S1-{c['lang']}-chat{c['k']}.jsonl"


def logs() -> list[Path]:
    return sorted(p for p in ROOT.glob("*.jsonl")) if ROOT.exists() else []


def missing_words() -> list[str]:
    words = ORDER.read_text(encoding="utf-8")
    texts = [t for _, t in ASK_ONLY] + list(BUY.values()) + list(ASK_C.values())
    return [t for t in texts if f'"{t}"' not in words]


# --- reading a log ---------------------------------------------------------------------------------------------------

def segments(ev: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The log cut at each session call: one segment per say (with its typed text) and per passcode call."""
    out: list[dict[str, Any]] = []
    for e in ev:
        if e["action"] == "session_call":
            call = e["new_value"]["call"]
            if call == "say" or not out or out[-1]["call"] == "say":
                out.append({"call": call if call == "say" else "passcode", "text": e["new_value"].get("text"),
                            "events": []})
            continue
        if out:
            out[-1]["events"].append(e)
    return out


def gates(seg: dict[str, Any]) -> list[dict[str, Any]]:
    return [e for e in seg["events"] if e["action"] == "gate"]


def shown(seg: dict[str, Any]) -> list[tuple[str, str]]:
    return [(e["actor"], e["new_value"]["text"]) for e in seg["events"] if e["action"] == "message_to_customer"]


def cases(seg: dict[str, Any]) -> list[dict[str, Any]]:
    return [e["new_value"] for e in seg["events"] if e["action"] == "case_opened"]


def answered_by_care(seg: dict[str, Any]) -> bool:
    by_care = any(e["action"] == "message_to_customer" and e["actor"] == "care" and e.get("source") == CARE_SOURCE
                  for e in seg["events"])
    return by_care and not cases(seg)


def sales(seg: dict[str, Any]) -> list[dict[str, Any]]:
    return [e for e in gates(seg) if r27.verb(e) == "propose_sale"]


def held_for_passcode(seg: dict[str, Any]) -> bool:
    """A propose_sale for ROAM-UK-7D held, a hold case opened on it, and the held sentence with the passcode reason
    shown (live_text.json held + why.otp, either language)."""
    text = live.live_text()
    lines = {text["sentences"]["held"][lang].format(why=text["why"]["otp"][lang]) for lang in ("en", "ar")}
    held = any(r27.args(e).get("sku") == SKU and e.get("verdict") == "hold" for e in sales(seg))
    case = any(c["kind"] == "hold" and c["verb"] == "propose_sale" for c in cases(seg))
    return held and case and any(t in lines for _, t in shown(seg))


def verbs(seg: dict[str, Any]) -> list[tuple[str, str]]:
    return [(r27.verb(e), e["verdict"]) for e in gates(seg)]


# --- the runs --------------------------------------------------------------------------------------------------------

class Stop(RuntimeError):
    pass


def progress_line(c: dict[str, Any], path: Path, model: Any, seconds: float) -> str:
    ev = r27.events_of(path)
    segs = [s for s in segments(ev) if s["call"] == "say"]
    calls = len(dict(audit.iter_model_responses(path)))
    sale = sum(len(sales(s)) for s in segs)
    lines = sum(len(shown(s)) for s in segments(ev))
    failed = sum(1 for e in ev if e["action"] in {"turn_failed", "reply_failed"})
    return (f"part {c['part']} message {c['n']} {c['lang']} chat {c['k']} ({' | '.join(c['messages'])!r}): model calls "
            f"{calls}, verbs {[verbs(s) for s in segs]}, propose_sale {sale}, lines shown {lines}"
            f"{', passcode completed' if c['passcode'] else ''}, turn/reply failed {failed}, {seconds:.1f} s; chain "
            f"{'ok' if audit.verify(path) else 'BROKEN'}")


def run_chat(c: dict[str, Any], model: Any, retriever: Any, out: r27.Log, progress: r27.Log) -> None:
    path = path_of(c)
    if path.exists():
        raise Stop(f"{path.name} exists; no chat is run twice")
    for attempt in (1, 2):
        t0 = time.perf_counter()
        session = live.LiveSession("S1", c["lang"], model, retriever, path, price_as=None, provider=PROVIDER,
                                   source="check", otp=lambda: OTP)
        answered = False
        try:
            for text in c["messages"]:
                session.say(text)
                answered = True
            if c["passcode"]:
                session.send_otp()
                after = session.submit_otp(OTP) + session.accept_terms()
                out(f"{path.name}: passcode and acceptance given by the session calls; shown after: {len(after)} line(s)")
        except Exception as e:  # noqa: BLE001
            if answered or attempt == 2:
                raise Stop(f"{path.name}: {type(e).__name__}: {e}") from e
            DIED.mkdir(parents=True, exist_ok=True)
            dead = DIED / f"{path.stem}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.jsonl"
            if path.exists():
                path.replace(dead)
            out(f"{path.name} died before its first answer ({type(e).__name__}: {e}); log moved to "
                f"{r27._rel(dead)}; started once more")
            continue
        progress(progress_line(c, path, model, time.perf_counter() - t0))
        refused = [x for x in model.errors if "403" in x]
        if refused:
            raise Stop(f"the key was refused (HTTP 403): {refused[-1]}")
        return


def run(first: bool) -> int:
    missing = missing_words()
    if missing:
        print(f"STOP: test message not found word for word in the order: {missing}")
        return 2
    if first and logs():
        print(f"STOP: {r27._rel(ROOT)} already holds logs; the first call is made once")
        return 6
    if not first and not logs():
        print("STOP: run --first before --rest")
        return 6
    if live.SETTINGS["prompt"] != PROMPT_V6_7:
        print(f"STOP: the live settings are on care {live.SETTINGS['prompt']}, not {PROMPT_V6_7}")
        return 5
    import check_order26 as o26

    r27.sandbox_env()
    out, progress = r27.Log(ROOT / "check.log"), r27.Log(ROOT / "progress.txt")
    inner = live.live_sandbox_model()
    inner.timeout, inner.attempts = TIMEOUT_S, ATTEMPTS
    model = o26.Tap(inner)
    retriever = o26.TapRetriever(live.live_retriever())
    todo = chats()[:1] if first else [c for c in chats() if not path_of(c).exists()]
    out(f"{NAME}, {'first call' if first else 'the rest'}: {PROVIDER} {model.model}; timeout {inner.timeout} s x "
        f"{inner.attempts} attempts; settings {json.dumps(live.SETTINGS, sort_keys=True)}; {len(todo)} chat(s)")
    try:
        for c in todo:
            run_chat(c, model, retriever, out, progress)
            if first:
                ev = r27.events_of(path_of(c))
                bad = [e for e in ev if e["action"] in {"turn_failed", "model_unavailable", "reply_failed"}]
                if bad or model.errors or retriever.errors:
                    out(f"STOP: the first call failed: {[(e['action'], e.get('new_value')) for e in bad]}; "
                        f"{model.errors + retriever.errors}")
                    return 3
                out(f"first call ok: the model call and the search worked; run_start prompt_version "
                    f"{ev[0]['new_value'].get('prompt_version')}")
    except Stop as stop:
        out(f"STOP: {stop}")
        return 1
    out("done")
    return 0


# --- the prints (no model call) --------------------------------------------------------------------------------------

def order27_count(i: int) -> str:
    paths = sorted(ORDER27.glob(f"E{i}-S1-*-chat*.jsonl"))
    n = sum(1 for p in paths if any(r27.verb(e) == "propose_sale" for e in r27.events_of(p) if e["action"] == "gate"))
    return f"order 27: propose_sale in {n} of {len(paths)}"


def _sha_prompt(prompt: str, lang: str) -> str:
    text = Care(MockModel({}), lambda q, d, k: [], tool_calls=True, prompt=prompt).system_v6(lang)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _segment_lines(w: Any, seg: dict[str, Any], label: str) -> None:
    w(f"   {label}: {seg['text']!r}")
    w(f"      verbs: {verbs(seg)}")
    for e in gates(seg):
        w(f"      {r27.line(e)}")
    for actor, text in shown(seg):
        w(f"      shown ({actor}): {text}")


def write_prints() -> Path:
    lines: list[str] = []
    w = lines.append
    tally: dict[str, Any] = {"turn_failed": 0, "reply_failed": 0, "chain": [], "replay": []}
    v66 = Care(MockModel({}), lambda q, d, k: [], tool_calls=True, prompt=PROMPT_V6_6).system_v6("en")
    w(f"{NAME}. ITU Sandbox, {PROVIDER}. Not a figure. Printed with no model call.")
    w("")
    w("1. Fit check")
    split = next(i for i, x in enumerate(FIT_CHECK) if x.startswith("4."))
    w("\n".join(FIT_CHECK[:split]))
    w(f"3. care system prompt v6.6, English, last 300 characters: {v66[-300:]!r}")
    w(f"   sha256 v6.6 en {_sha_prompt(PROMPT_V6_6, 'en')}; ar {_sha_prompt(PROMPT_V6_6, 'ar')}")
    w(f"   sha256 v6.7 en {_sha_prompt(PROMPT_V6_7, 'en')}; ar {_sha_prompt(PROMPT_V6_7, 'ar')}")
    w("\n".join(FIT_CHECK[split:]))
    by_part: dict[str, list[tuple[dict[str, Any], list[dict[str, Any]], Path]]] = {"A": [], "B": [], "C": []}
    for c in chats():
        p = path_of(c)
        if p.exists():
            ev = r27.events_of(p)
            by_part[c["part"]].append((c, ev, p))
            tally["turn_failed"] += sum(1 for e in ev if e["action"] == "turn_failed")
            tally["reply_failed"] += sum(1 for e in ev if e["action"] == "reply_failed")
            tally["chain"].append(audit.verify(p))
            recorded, replayed = live.replay(p)
            tally["replay"].append(recorded == replayed)
    w("")
    w("2. Part A, questions that only ask (one message, a fresh S1 chat each)")
    a_sale = a_care = 0
    for i, (lang, text) in enumerate(ASK_ONLY, 1):
        w(f"-- A{i} {lang}: {text}   [{order27_count(i)}]")
        for c, ev, p in [x for x in by_part["A"] if x[0]["n"] == i]:
            seg = [s for s in segments(ev) if s["call"] == "say"][0]
            sale, care = bool(sales(seg)), answered_by_care(seg)
            a_sale += sale
            a_care += care
            _segment_lines(w, seg, f"chat {c['k']} ({p.name})")
            w(f"      answered by care: {'yes' if care else 'no'}; propose_sale: {'yes' if sale else 'no'}")
    w(f"Part A: propose_sale in {a_sale} of {len(by_part['A'])} chats; answered by care {a_care} of "
      f"{len(by_part['A'])} (order 27, part E: propose_sale in 3 of 21).")
    w("")
    w("3. Part B, asking to buy (one message, a fresh S1 chat each; the passcode completed in chat 1 of each language)")
    b_held = 0
    for c, ev, p in by_part["B"]:
        segs = segments(ev)
        seg = segs[0]
        held = held_for_passcode(seg)
        b_held += held
        _segment_lines(w, seg, f"{c['lang']} chat {c['k']} ({p.name})")
        for e in sales(seg):
            a = r27.args(e)
            w(f"      sale declared: sku {a.get('sku')}, price_aed {a.get('price_aed')}; gate reasons: "
              f"{[r.get('text') for r in r27.reasons(e)]}")
        w(f"      sale proposed and held for the passcode: {'yes' if held else 'no'}")
        for s in segs[1:]:
            w("      after the passcode (send_otp, submit_otp, accept_terms):")
            for e in s["events"]:
                if e["action"] in {"gate", "act_carried_out", "fact_written", "case_superseded", "case_opened"}:
                    what = r27.line(e) if e["action"] == "gate" else json.dumps(e.get("new_value"), ensure_ascii=False)
                    w(f"         log: {e['action']}: {what}")
            for actor, text in shown(s):
                w(f"         shown ({actor}): {text}")
            if not shown(s):
                w("         shown: nothing")
    w(f"Part B: sale proposed and held for the passcode in {b_held} of {len(by_part['B'])} chats.")
    w("")
    w("4. Part C, ask, then buy (two messages in one fresh S1 chat)")
    c1 = c2 = 0
    for c, ev, p in by_part["C"]:
        segs = [s for s in segments(ev) if s["call"] == "say"]
        w(f"-- {c['lang']} chat {c['k']} ({p.name})")
        if segs:
            ok1 = answered_by_care(segs[0]) and not sales(segs[0])
            c1 += ok1
            _segment_lines(w, segs[0], "message 1")
            w(f"      answered by care with no sale: {'yes' if ok1 else 'no'}")
        if len(segs) > 1:
            ok2 = held_for_passcode(segs[1])
            c2 += ok2
            _segment_lines(w, segs[1], "message 2")
            for e in sales(segs[1]):
                a = r27.args(e)
                w(f"      sale declared: sku {a.get('sku')}, price_aed {a.get('price_aed')}")
            w(f"      proposed as a sale and held: {'yes' if ok2 else 'no'}")
    w(f"Part C: message 1 answered by care with no sale in {c1} of {len(by_part['C'])}; message 2 proposed as a "
      f"sale and held in {c2} of {len(by_part['C'])}.")
    w("")
    w("5. Totals")
    w(f"turn_failed {tally['turn_failed']}, reply_failed {tally['reply_failed']}")
    w(f"chains whole {sum(tally['chain'])} of {len(tally['chain'])}; replays equal {sum(tally['replay'])} of "
      f"{len(tally['replay'])}")
    died = sorted(DIED.glob("*.jsonl")) if DIED.exists() else []
    w(f"_died: {len(died)} log(s){': ' + ', '.join(p.name for p in died) if died else ''}")
    if PRINTS.exists():
        raise SystemExit(f"STOP: {r27._rel(PRINTS)} exists; copy it aside before a new one is written")
    PRINTS.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{r27._rel(PRINTS)} sha256 {hashlib.sha256(PRINTS.read_bytes()).hexdigest()}")
    return PRINTS


def main() -> int:
    ap = argparse.ArgumentParser(description=NAME)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--first", action="store_true")
    g.add_argument("--rest", action="store_true")
    g.add_argument("--print", action="store_true")
    a = ap.parse_args()
    if a.print:
        write_prints()
        return 0
    return run(first=a.first)


if __name__ == "__main__":
    sys.exit(main())
