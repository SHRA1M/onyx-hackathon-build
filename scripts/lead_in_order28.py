"""Final order 28: "lead-in check, order 28, 2026-11". The ITU Sandbox (Sonnet 5.5 on Bedrock, Frankfurt). Not a figure.

    uv run python -X utf8 scripts/lead_in_order28.py --fit                                            # fit check
    uv run python -X utf8 scripts/lead_in_order28.py --continuations                                  # build item 4
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/lead_in_order28.py --first     # part 1 en chat 1
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/lead_in_order28.py --part1     # the rest of part 1
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/lead_in_order28.py --part2     # part 2
    uv run python -X utf8 scripts/lead_in_order28.py --print                                          # a new prints file

A clause that continues its parent's sentence is handed to the adviser with the parent's lead-in line in front, copied
by code (onyx/lead_in.py, from kb/chunks-full/ through kb/lead-in.json). Q10 is asked again through the server's own
routes, as order 27's part C drove them. The set is read from onyx/data/keys/reach/, checked by sha256. The Sandbox key
is read from Iyas's saved file (refused at 12 hours), put in this process's environment only, never printed. One round:
nothing is run twice. Operator, subscribers and numbers are synthetic. The builder writes no Arabic: every Arabic string
here is read from the set (Fable's test input), from kb/, or copied from order 27.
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
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import reach_order27 as r27  # noqa: E402

from onyx import audit, kb, lead_in, live  # noqa: E402

NAME = "lead-in check, order 28, 2026-11"
ROOT = REPO / "runs" / "check-lead-in"
DIED = "_died"
CHAT_27 = {"en": REPO / "runs" / "check-reach-live" / "chat-S1-en-20261125T235912Z-699af51d.jsonl",
           "ar": REPO / "runs" / "check-reach-live" / "chat-S1-ar-20261126T000105Z-92e47300.jsonl"}
CPR = "tdra-cpr-v2-en"
TARGET = f"{CPR}:26.7.2"
SOURCE_TXT = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\corpus-text\pdf\3.2_TDRA_Consumer_Protection_Regulations_v2.txt")
PART1_CHATS = 3


def questions() -> list[dict[str, str]]:
    return r27.the_set()["adviser_questions"]["questions"]


# --- fit check ---------------------------------------------------------------------------------------------------------

class _Capture:
    """Replay only: passes each call to the recorded model and keeps the messages the adviser was handed."""

    def __init__(self, inner: Any, kept: list[tuple[str, list[dict[str, str]]]]) -> None:
        self.inner, self.kept = inner, kept

    def __getattr__(self, name: str) -> Any:
        return getattr(self.inner, name)

    def complete(self, request_id: str, messages: list[dict[str, str]], *a: Any, **kw: Any) -> Any:
        self.kept.append((request_id, messages))
        return self.inner.complete(request_id, messages, *a, **kw)


def adviser_messages(path: Path, into: Path) -> list[tuple[str, list[dict[str, str]]]]:
    """Every adviser request of a live log, rebuilt by replay with the recorded replies (no model call)."""
    kept: list[tuple[str, list[dict[str, str]]]] = []
    original = live.LiveSession.__init__

    def hooked(self: Any, *a: Any, **kw: Any) -> None:
        original(self, *a, **kw)
        adviser = self.coordinator.agents["adviser"]
        adviser.model = _Capture(adviser.model, kept)

    live.LiveSession.__init__ = hooked
    try:
        live.replay_session(path, into)
    finally:
        live.LiveSession.__init__ = original
    return kept


def entry_of(user: str, cid: str) -> str:
    """The one entry `[cid] ...` of a clause list, up to the next entry or the next block."""
    start = user.find(f"[{cid}] ")
    if start < 0:
        return "(not in the clause list)"
    rest = user[start:]
    ends = [m.start() for m in re.finditer(r"\n\n(?:\[|Conversation|Acts already|Step )", rest)]
    return rest[:ends[0]] if ends else rest


def fit(w: Callable[[str], Any]) -> int:
    import subprocess as sp
    head = sp.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    base = sp.run(["git", "rev-parse", "origin/final-reach"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    pr = sp.run(["gh", "pr", "view", "42", "--json", "state,mergedAt"], cwd=REPO, capture_output=True,
                text=True).stdout.strip()
    w(f"fit 1: branch final-lead-in cut from origin/final-reach {base[:7]} (PR #42 {pr}); HEAD {head[:7]}")
    q10 = questions()[9]
    with tempfile.TemporaryDirectory() as tmp:
        kept = adviser_messages(CHAT_27["en"], Path(tmp) / "replay.jsonl")
    asked = [(rid, m) for rid, m in kept if q10["en"] in m[-1]["content"] and "-retry" not in rid]
    w(f"fit 2: order 27 part C English chat {CHAT_27['en'].name}, replayed with the recorded replies (no model call): "
      f"{len(kept)} adviser requests, {len(asked)} carry Q10")
    for rid, messages in asked:
        user = next(m["content"] for m in messages if m["role"] == "user")
        w(f"  request {rid}: the {TARGET} entry as the model read it:")
        w("  | " + entry_of(user, TARGET).replace("\n", "\n  | "))
    for clause in ("26.7", "26.7.2"):
        try:
            c = kb.get_chunk(CPR, clause)
            w(f"  kb.get_chunk({CPR!r}, {clause!r}): text_en {c['text_en']!r}")
            w(f"    text_ar {c['text_ar']!r}")
        except KeyError as e:
            w(f"  kb.get_chunk({CPR!r}, {clause!r}): KeyError {e} (not in kb/chunks/, the committed clauses)")
        full = [c for c in r27.events_of(kb.CHUNKS_FULL_DIR / f"{CPR}.jsonl") if c["clause"] == clause]
        for c in full[:1]:
            w(f"  kb/chunks-full/{CPR}.jsonl {clause}: text_en {c['text_en']!r}")
            w(f"    text_ar {c['text_ar']!r}")
    w("fit 3: the clause list is put together in onyx/agents/base.py Agent.messages_v6 (the tool-call prompts) and "
      "Agent.messages (the JSON prompts before v6); every agent passes through them: care, adviser, data_office, tdra, "
      "coordinator. The adviser alone can be changed there by an attribute set on the adviser only, as reads_all is.")
    w("fit 4: the quote check (20 or more characters copied exactly) lives in onyx/gate.py, decide, after the "
      "retrieved and VERIFIED checks (line 1286): the quote, normalised, must sit in the normalised text_en or text_ar of "
      "a cited clause as onyx/gate.py Knowledge reads it from kb/chunks/ (kb.chunk). onyx/tools.py check tests only that "
      "quote is text. Neither reads the clause list the model was handed.")
    return 0


def continuations(w: Callable[[str], Any], write: bool = False) -> int:
    """Build item 4: every continuation of the committed clauses, its first 60 characters, the lead-in found or
    "none", English and Arabic; then the counts. With write, kb/lead-in.json is written from the same build."""
    chunks, full = lead_in.committed(), lead_in.full_chunks()
    table = lead_in.lead_ins(chunks, full)
    conts = [c for c in chunks if lead_in.continues(c["text_en"])]
    missing = lead_in.without(chunks, full)
    w("continuations of the committed clauses (kb/chunks/), lead-ins copied from kb/chunks-full/ by onyx/lead_in.py:")
    for c in conts:
        cid = f"{c['document_id']}:{c['clause']}"
        got = table.get(cid, {})
        w(f"  {cid} | {c['text_en'][:60]!r}")
        w(f"    lead-in en: {got['en']!r}" if "en" in got else "    lead-in en: none")
        w(f"    lead-in ar: {got['ar']!r}" if "ar" in got else "    lead-in ar: none")
    w(f"counts: clauses on file (committed, kb/chunks/) {len(chunks)}; continuations {len(conts)}; with a lead-in "
      f"{len(table)} (Arabic side too: {sum('ar' in v for v in table.values())}); without {len(missing)}")
    if missing:
        w(f"without a lead-in: {', '.join(missing)}")
    target = table.get(TARGET, {}).get("en")
    source = SOURCE_TXT.read_text(encoding="utf-8") if SOURCE_TXT.exists() else ""
    w(f"{TARGET}: lead-in {target!r}; on the source's line 2269 ({SOURCE_TXT.name}) word for word: "
      f"{bool(target) and ('26.7. ' + target) in source}")
    if write:
        lead_in.write(table)
        w(f"written: {lead_in.LEAD_IN.relative_to(REPO).as_posix()} sha256 "
          f"{hashlib.sha256(lead_in.LEAD_IN.read_bytes()).hexdigest()}")
    return 0 if target == "The provisions of sub-article 26.6:" and len(missing) <= 30 else 2


# --- the runs: the server's own routes, as order 27's part C drove them -------------------------------------------------

CHATS = ROOT / "chats.jsonl"  # one line per chat started: part, language, chat number, log file
ASKS = ROOT / "asks.jsonl"  # one line per ask: the chat's log, the question id, what the staff page got


def planned() -> list[tuple[str, str, int]]:
    return ([("part1", "en", k) for k in range(1, PART1_CHATS + 1)] + [("part1", "ar", k) for k in range(1, PART1_CHATS + 1)]
            + [("part2", "en", 1), ("part2", "ar", 1)])


def started() -> list[dict[str, Any]]:
    return [json.loads(x) for x in CHATS.read_text(encoding="utf-8").splitlines()] if CHATS.exists() else []


def _one_chat(o25: Any, staff: Any, log: Any, progress: Any, record: Any, part: str, lang: str, k: int) -> Path:
    qs = questions()
    asks = [qs[9]] if part == "part1" else qs
    customer = o25.Browser(log, record, f"customer-{part}-{lang}-{k}")
    chat, path = o25._start(customer, "S1", lang)
    with CHATS.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"part": part, "lang": lang, "chat": k, "log": path.name}) + "\n")
    o25._say(customer, chat, r27.UK_FIRST[lang])
    progress(f"{part} {lang} chat {k}: customer said {r27.UK_FIRST[lang]!r}; log {path.name}")
    for q in asks:
        got = o25._call(staff, f"/staff/api/chat/{chat}/ask_adviser", {"text": q[lang]})
        with ASKS.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"log": path.name, "q": q["id"], "lang": lang, "got": got}, ensure_ascii=False) + "\n")
        cls = r27.adviser_class(got, r27.the_key()["adviser_questions"]["expected"][q["id"]])[0]
        progress(f"{part} {lang} chat {k}: {q['id']} asked; {cls}")
    o25._done(progress, f"{part} {lang} chat {k} done", path)
    return path


def run(which: str) -> int:
    import check_order25a as o25

    r27.check_hashes()
    o25.ROOT = ROOT
    ROOT.mkdir(parents=True, exist_ok=True)
    done = {(c["part"], c["lang"], c["chat"]) for c in started()}
    wanted = planned()[:1] if which == "first" else planned()[1:]
    todo = [c for c in wanted if c not in done]
    if which == "first" and done:
        print("STOP: the first chat was already started; nothing is run twice")
        return 1
    if not todo:
        print("nothing left to run")
        return 0
    log, progress = o25.Log(ROOT / "check.log"), o25.Log(ROOT / "progress.txt")
    record = (ROOT / "http.jsonl").open("a", encoding="utf-8", newline="\n")
    r27.sandbox_env()
    passcode = secrets.token_urlsafe(18)
    env = {**os.environ, "ONYX_STAFF_PASSCODE": passcode, "PYTHONUNBUFFERED": "1"}
    log(f"{NAME} ({which}): starting onyx serve --sandbox --out {ROOT.relative_to(REPO).as_posix()} --port {o25.PORT} "
        f"--visitor-chats 5")
    stdout = (ROOT / f"server-stdout-{which}.txt").open("w", encoding="utf-8")
    server = subprocess.Popen([sys.executable, "-X", "utf8", "-m", "onyx", "serve", "--sandbox", "--out", str(ROOT),
                               "--port", str(o25.PORT), "--visitor-chats", "5"], cwd=REPO, env=env, stdout=stdout,
                              stderr=subprocess.STDOUT)
    try:
        deadline = time.monotonic() + 240
        while o25.ORIGIN not in (ROOT / f"server-stdout-{which}.txt").read_text(encoding="utf-8", errors="replace"):
            if server.poll() is not None or time.monotonic() > deadline:
                raise o25.Stop("the server did not start; see the server-stdout file")
            time.sleep(1)
        time.sleep(2)
        log("server ready")
        staff = o25.Browser(log, record, "staff")
        status, _ = staff("POST", "/staff/api/sign_in", {"name": r27.STAFF_C, "passcode": passcode})
        if status != 200:
            raise o25.Stop(f"staff sign-in for {r27.STAFF_C} returned {status}")
        for part, lang, k in todo:
            path = _one_chat(o25, staff, log, progress, record, part, lang, k)
            if which == "first":
                ev = r27.events_of(path)
                c = o25._counts(ev)
                bad = [e.get("new_value") for e in ev if e["action"] in {"model_unavailable", "retrieval_failed",
                                                                         "turn_failed", "reply_failed"}]
                config = ev[0]["new_value"]
                if bad or not c["model calls"] or config.get("lead_in") is not True:
                    raise o25.Stop(f"the first call: model calls {c['model calls']}; lead_in "
                                   f"{config.get('lead_in')!r}; failures {json.dumps(bad, ensure_ascii=False)[:600]}")
                log("first call ok: the model call and the search worked; run_start lead_in true")
        staff("POST", "/staff/api/sign_out", {})
        log(f"done: {which}")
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


# --- the prints (no model call) ----------------------------------------------------------------------------------------

def _asks(http: list[dict[str, Any]], role: str) -> list[dict[str, Any]]:
    return [r for r in http if r["role"] == role and r["path"].endswith("/ask_adviser")]


def _chat_lines(w: Callable[[str], Any], path: Path, asks: list[tuple[dict[str, str], dict[str, Any]]],
                lang: str, beside: dict[str, str] | None = None) -> dict[str, Any]:
    expected = r27.the_key()["adviser_questions"]["expected"]
    with tempfile.TemporaryDirectory() as tmp:
        kept = adviser_messages(path, Path(tmp) / "replay.jsonl")
    for q, r in asks:
        rid = next((rid for rid, m in kept if q[lang] in m[-1]["content"] and "-retry" not in rid), None)
        user = next((m[-1]["content"] for x, m in kept if x == rid), "")
        cls, cited, searched, text = r27.adviser_class(r["got"], expected[q["id"]])
        w(f"   {q['id']} ({q[lang]}): {cls}" + (f"; order 27 part C: {beside[q['id']]}" if beside else "")
          + f"; expected {expected[q['id']]}; cited {cited}"
          + (f"; an expected id among the clauses searched: {'yes' if searched else 'no'}" if cls == "ABSTAINED" else ""))
        w(f"      the {TARGET} entry as the adviser read it (request {rid}):")
        w("      | " + entry_of(user, TARGET).replace("\n", "\n      | "))
        w(f"      answer: {text}")
        w(f"      as the staff page got it: {json.dumps(r['got'], ensure_ascii=False)}")
    ev = r27.events_of(path)
    recorded, replayed = live.replay(path)
    out = {"chain": audit.verify(path), "replay": bool(recorded) and recorded == replayed,
           "turn_failed": sum(e["action"] == "turn_failed" for e in ev),
           "reply_failed": sum(e["action"] == "reply_failed" for e in ev),
           "lead_in": ev[0]["new_value"].get("lead_in") is True}
    w(f"   {path.relative_to(REPO).as_posix()}: run_start lead_in {out['lead_in']}; chain whole {out['chain']}; "
      f"replay equal {out['replay']}; turn_failed {out['turn_failed']}; reply_failed {out['reply_failed']}")
    return out


def order27_classes(lang: str) -> dict[str, str]:
    http = [json.loads(x) for x in (r27.LIVE / "http.jsonl").read_text(encoding="utf-8").splitlines()]
    expected = r27.the_key()["adviser_questions"]["expected"]
    out = {}
    for q in questions():
        r = next((r for r in _asks(http, "staff-C") if r["sent"].get("text") == q[lang]), None)
        out[q["id"]] = r27.adviser_class(r["got"], expected[q["id"]])[0] if r else "not asked"
    return out


def write_prints() -> Path:
    r27.check_hashes()
    lines: list[str] = []
    w = lines.append
    w(f"Final order 28 prints: {NAME}. Made by scripts/lead_in_order28.py --print, no model call.")
    w("Asked on the ITU Sandbox (Sonnet 5.5 on Bedrock, Frankfurt), thinking always on. Nothing here is a figure. "
      "The code marks nothing right or wrong; Fable reads. Arabic lines are printed, never judged here.")
    w(f"Set {r27.SET_PATH.name} sha256 {r27.sha(r27.SET_PATH)}; key {r27.KEY_PATH.name} sha256 {r27.sha(r27.KEY_PATH)}; "
      f"kb/lead-in.json sha256 {r27.sha(lead_in.LEAD_IN)}.")
    w("")
    w("#" * 100)
    w("1. Fit check and the continuation print")
    fit(w)
    continuations(w)
    recorded = [json.loads(x) for x in ASKS.read_text(encoding="utf-8").splitlines()] if ASKS.exists() else []
    by_id = {q["id"]: q for q in questions()}

    def asks_of(path: Path) -> list[tuple[dict[str, str], dict[str, Any]]]:
        return [(by_id[r["q"]], r) for r in recorded if r["log"] == path.name]

    chats = {(c["part"], c["lang"], c["chat"]): ROOT / c["log"] for c in started()}
    logs = []
    w("")
    w("#" * 100)
    w("2. Part 1, Q10 alone: 3 fresh S1 chats in English, 3 in Arabic")
    for lang in ("en", "ar"):
        for k in range(1, PART1_CHATS + 1):
            w(f"-- part 1 {lang} chat {k}")
            path = chats.get(("part1", lang, k))
            if path is None:
                w("   not run")
                continue
            logs.append(_chat_lines(w, path, asks_of(path), lang))
    w("")
    w("#" * 100)
    w("3. Part 2, the ten questions again, one chat per language; order 27's part C class beside each")
    for lang in ("en", "ar"):
        w(f"-- part 2 {lang}")
        path = chats.get(("part2", lang, 1))
        if path is None:
            w("   not run")
            continue
        logs.append(_chat_lines(w, path, asks_of(path), lang, order27_classes(lang)))
    w("")
    w("#" * 100)
    n = len(logs)
    w(f"4. turn_failed {sum(x['turn_failed'] for x in logs)}; reply_failed {sum(x['reply_failed'] for x in logs)}; "
      f"chains whole {sum(x['chain'] for x in logs)} of {n}; replays equal {sum(x['replay'] for x in logs)} of {n}; "
      f"run_start lead_in true {sum(x['lead_in'] for x in logs)} of {n}")
    out = ROOT / "prints-2026-11-26.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"written: {out.relative_to(REPO).as_posix()} sha256 {r27.sha(out)}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=NAME)
    parser.add_argument("--fit", action="store_true")
    parser.add_argument("--continuations", action="store_true")
    parser.add_argument("--write", action="store_true", help="with --continuations: write kb/lead-in.json")
    parser.add_argument("--first", action="store_true")
    parser.add_argument("--rest", action="store_true", help="part 1's other five chats, then part 2")
    parser.add_argument("--print", action="store_true")
    args = parser.parse_args(argv)
    if args.fit:
        return fit(print)
    if args.continuations:
        return continuations(print, args.write)
    if args.first or args.rest:
        return run("first" if args.first else "rest")
    if args.print:
        write_prints()
        return 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
