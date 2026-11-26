"""Final order 31: "regulator questions, order 31, 2026-11". The ITU Sandbox (Sonnet 5.5 on Bedrock). Not a figure.

    uv run python -X utf8 scripts/regulator_order31.py --copy                                             # build 1
    uv run python -X utf8 scripts/regulator_order31.py --fit                                              # fit check
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/regulator_order31.py --first      # en chat 1, G1
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/regulator_order31.py --rest       # the rest
    uv run python -X utf8 scripts/regulator_order31.py --print                                            # prints file

A signed-in staff member tells the adviser what an authority sent and asks what the law says. Ten pointed questions
(G1 to G10) and seven letters (L1 to L7), copied unchanged from Fable's set, are asked from the adviser box through the
server's own routes, as order 29's script drove them: four fresh S1 chats per language (chat 1 G1 to G10, chat 2 G10
to G1, chat 3 L1 to L7, chat 4 L7 to L1), each after the customer's first message of order 29's part 2. The set and
the key are read from onyx/data/keys/regulator/, checked by sha256. The class of each ask is the key's `code` line;
the figures printed are the key's `figures_by_code` line. Neither judges a figure; Fable reads. The Sandbox key is read
from Iyas's saved file (refused at 12 hours), put in this process's environment only, never printed. One round:
nothing is run twice. Operator, subscribers and numbers are synthetic. The builder writes no Arabic: every Arabic
string is read from the set, or from order 27's script (the customer's first message).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import adviser_channel_order29 as o29  # noqa: E402
import reach_order27 as r27  # noqa: E402

from onyx import audit, data, kb, live, terms, tools  # noqa: E402
from onyx import model as model_mod  # noqa: E402
from onyx.model import MockModel  # noqa: E402

NAME = "regulator questions, order 31, 2026-11"
ROOT = REPO / "runs" / "check-regulator"
DIED = "_died"
HQ = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon")
KEYS = REPO / "onyx" / "data" / "keys" / "regulator"
SET_NAME, KEY_NAME = "regulator-set-v2-2026-11-26-fable.json", "regulator-set-key-v2-2026-11-26-fable.json"
SET_PATH, KEY_PATH = KEYS / SET_NAME, KEYS / KEY_NAME
SET_SHA = "d231c1a950d4ab97ac0c3eb91d79c5c73b0e8987ecc1c94273a096ce8370964d"  # the order's Allowed sources
KEY_SHA = "2992b731c37345e4f10098bff25c19aa392ddf75cee138ce446b04664fad709f"
LANGS = ("en", "ar")
G = tuple(f"G{i}" for i in range(1, 11))
L = tuple(f"L{i}" for i in range(1, 8))
CHAT_ORDER = {1: G, 2: tuple(reversed(G)), 3: L, 4: tuple(reversed(L))}  # the order's runs
EMPTY_KEY = ("G9", "G10", "L7")  # no clause held: ABSTAINED is the right class, anything else is marked read
SEARCHED_ON = tuple(f"G{i}" for i in range(1, 9))  # the key: for an abstention on G1 to G8, print the clauses searched
VISITOR_CHATS = 8  # fit 6: 8 chats in all, --first 1 and --rest 7; asks to the adviser count in no visitor cap
TIMEOUT_S, ATTEMPTS = 120.0, 3  # the order: 120 s a call, 3 attempts, set in the server process only, as order 29
CHATS, ASKS = ROOT / "chats.jsonl", ROOT / "asks.jsonl"
_N = r"[0-9٠-٩](?:[0-9٠-٩.,]*[0-9٠-٩])?"  # digits, with points and commas inside, ending on a digit
AED = re.compile(rf"(?:AED|dirhams?|درهم)\s*{_N}|{_N}\s*(?:AED|dirhams?|درهم)",
                 re.IGNORECASE)  # the key: amounts found by a plain search for AED, dirham, درهم and digits beside them


# --- the set and the key --------------------------------------------------------------------------------------------

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def copy_set(w: Callable[[str], Any] = print) -> int:
    """Build 1: the set and the key copied byte for byte from hq; refused when hq's copy is not the order's hash."""
    KEYS.mkdir(parents=True, exist_ok=True)
    for name, want in ((SET_NAME, SET_SHA), (KEY_NAME, KEY_SHA)):
        got = sha(HQ / name)
        if got != want:
            w(f"STOP: {HQ / name} sha256 {got}, the order names {want}; nothing copied")
            return 1
        shutil.copyfile(HQ / name, KEYS / name)
        w(f"copied {name} to {KEYS.relative_to(REPO).as_posix()}: sha256 {sha(KEYS / name)}")
    return 0


def check_hashes() -> None:
    for path, want in ((SET_PATH, SET_SHA), (KEY_PATH, KEY_SHA)):
        got = sha(path)
        if got != want:
            raise SystemExit(f"STOP: {path.name} sha256 {got}, the order names {want}; no run")


def the_set() -> dict[str, Any]:
    return json.loads(SET_PATH.read_text(encoding="utf-8"))


def the_key() -> dict[str, Any]:
    return json.loads(KEY_PATH.read_text(encoding="utf-8"))


def items() -> dict[str, dict[str, str]]:
    s = the_set()
    return {q["id"]: q for q in [*s["questions"], *s["letters"]]}


def expected(qid: str) -> list[str]:
    return the_key()["expected"][qid]["ids"]


# --- the counting: the key's `code` line, written before the first result, not changed after -------------------------

def classify(got: Any, qid: str) -> dict[str, Any]:
    """The key's code line. ANSWERED: not INSUFFICIENT_EVIDENCE and one expected id (rule id or chunk id) among the ids
    the answer cites; ABSTAINED: INSUFFICIENT_EVIDENCE; NO ANSWER: the staff page got an empty answer (no adviser
    answer at all, or no proposal but a gap's), held for a person or not, as the line printed beside it says; OTHER:
    an answer citing none of the expected ids. The cited ids are order 27's (reach_order27.adviser_class): each proposal's
    clause ids but a gap's, each with its rules.json ids. For G9, G10 and L7 anything but ABSTAINED is marked read. For
    an abstention on G1 to G8: whether an expected id was among the clauses searched."""
    want = expected(qid)
    adv = got.get("adviser") if isinstance(got, dict) else None
    held = bool(adv.get("held_for_a_person")) if isinstance(adv, dict) else None
    if isinstance(adv, dict) and adv.get("answer") != "INSUFFICIENT_EVIDENCE" and not [
            p for p in adv.get("proposals") or [] if p.get("verb") != "flag_gap"]:
        cls, cited, searched, text = "NO ANSWER", [], None, json.dumps(got, ensure_ascii=False)
    else:
        cls, cited, searched, text = r27.adviser_class(got if isinstance(got, dict) else {}, want)
    return {"class": cls, "cited": cited, "text": text, "held": held,
            "searched_expected": searched if (cls == "ABSTAINED" and qid in SEARCHED_ON) else None,
            "read": qid in EMPTY_KEY and cls != "ABSTAINED"}


# --- the figures: the key's `figures_by_code` line, no model call, no judging ----------------------------------------

def _rules_on(clause_ids: list[str]) -> list[dict[str, Any]]:
    rules = data.load_rules()
    by_id = {r["id"]: r for r in rules}
    out: list[dict[str, Any]] = []
    for c in clause_ids:
        found = [by_id[c]] if c in by_id else [r for r in rules if f"{r['document_id']}:{r['chunk']}" == c]
        out += [r for r in found if r.get("unit") and r not in out]
    return out


def figures(proposal: dict[str, Any]) -> dict[str, Any]:
    """One proposal (message, rationale, clause_ids and the deadline as the gate got it, or None): each value and unit
    its message and rationale state as onyx/terms.py reads them (plain_days on, as the gate reads them under
    message_by_code); whether it carried a deadline field; per stated value, whether it equals the deadline field
    ("in the deadline field") or not ("in the sentence only"), and the rules.json rules on a cited clause whose value
    and unit equal it; amounts in dirhams as found by a plain search."""
    words = f"{proposal.get('message') or ''} {proposal.get('rationale') or ''}"
    deadline = proposal.get("deadline")
    field_value = ((str(deadline.get("value")), terms.unit_head(str(deadline.get("unit") or "")))
                   if isinstance(deadline, dict) else None)
    rules = _rules_on(list(proposal.get("clause_ids") or []))
    stated = []
    for value, unit in sorted(terms.stated_deadlines(words, plain_days=True)):
        stated.append({"value": value, "unit": unit,
                       "where": "in the deadline field" if field_value == (value, unit) else "in the sentence only",
                       "rules": [r["id"] for r in rules if (str(r["value"]), terms.unit_head(r["unit"])) == (value, unit)]})
    return {"deadline_field": deadline if isinstance(deadline, dict) else None, "stated": stated,
            "aed": AED.findall(words)}


def figure_lines(f: dict[str, Any]) -> list[str]:
    out = [f"deadline field: {json.dumps(f['deadline_field'], ensure_ascii=False) if f['deadline_field'] else 'none'}"]
    for s in f["stated"]:
        out.append(f"stated {s['value']} {s['unit']}: {s['where']}; equals a rules.json rule on a cited clause: "
                   + (", ".join(s["rules"]) if s["rules"] else "no"))
    if not f["stated"]:
        out.append("stated values and units (terms.py): none")
    out.append(f"amounts in dirhams: {f['aed'] if f['aed'] else 'none'}")
    return out


# --- the log behind each ask (no model call) -------------------------------------------------------------------------

def _tool_calls(response: dict[str, Any]) -> list[tuple[str, Any]]:
    out = []
    for choice in response.get("choices") or []:
        for call in (choice.get("message") or {}).get("tool_calls") or []:
            raw = call["function"]["arguments"]
            try:
                out.append((call["function"]["name"], json.loads(raw) if isinstance(raw, str) else raw))
            except ValueError:
                out.append((call["function"]["name"], raw))
    return out


def step_of(events: list[dict[str, Any]], text: str, nth: int = 0) -> dict[str, Any]:
    """The adviser step that carried this staff text: the release (its facts), every attempt's deadline as the model
    wrote it, the resolutions, the tool check errors, and the proposals as the gate got them (the step's last propose
    with proposals, in the staff page's order)."""
    rels = [e for e in events if e["action"] == "release_event" and e["new_value"].get("to") == "adviser"
            and e["new_value"].get("text") == text]
    if len(rels) <= nth:
        return {}
    rel = rels[nth]
    entity = f"{rel['entity_id']}-adviser"
    proposes = [e for e in events if e["action"] == "propose" and e["entity_id"] == entity]
    written = [{"request": e.get("model_request_id"), "verb": name,
                "deadline": a.get("deadline") if isinstance(a, dict) else None}
               for e in proposes if e.get("model_response") for name, a in _tool_calls(e["model_response"])]
    final = next((e["new_value"]["proposals"] for e in reversed(proposes) if e["new_value"].get("proposals")), [])
    return {"entity": entity, "facts": rel["new_value"].get("facts"), "written": written, "proposals": final,
            "resolved": [e["new_value"] for e in events if e["action"] == "deadline_rule_resolved"
                         and e["entity_id"] == entity],
            "tool_check_failed": [x for e in events if e["action"] == "tool_check_failed" and e["entity_id"] == entity
                                  for x in e["new_value"]["errors"]]}


def ask_figures(got: Any, step: dict[str, Any]) -> list[dict[str, Any]]:
    """figures() for each proposal the staff page got but a gap's, its deadline taken from the log's proposal."""
    adv = got.get("adviser") if isinstance(got, dict) else None
    if not isinstance(adv, dict) or adv.get("answer") == "INSUFFICIENT_EVIDENCE":
        return []
    logged = step.get("proposals") or []
    out = []
    for i, p in enumerate(adv.get("proposals") or []):
        if p.get("verb") == "flag_gap":
            continue
        args = (logged[i].get("args") or {}) if i < len(logged) else {}
        out.append(figures({**p, "deadline": args.get("deadline")}))
    return out


# --- fit check (no model call) ---------------------------------------------------------------------------------------

def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True).stdout.strip()


def live_run_start() -> dict[str, Any]:
    """The run_start a live Sandbox chat writes today: a session built as onyx/server.py builds one (source app,
    provider the Sandbox), on a mock model; nothing is called."""
    sys.path.insert(0, str(REPO / "tests"))
    import test_live_session as tls
    with tempfile.TemporaryDirectory() as tmp:
        s = live.LiveSession("S1", "en", MockModel({}), tls._retriever("26.16.1"), Path(tmp) / "chat.jsonl",
                             otp=lambda: "123456", source="app", price_as=tls.PRICE_AS,
                             provider=model_mod.SANDBOX_PROVIDER)
        return s._events()[0]["new_value"]


def fit(w: Callable[[str], Any]) -> int:
    _git("fetch", "-q")
    pr = subprocess.run(["gh", "pr", "view", "46", "--json", "state,mergedAt,mergeCommit"], cwd=REPO,
                        capture_output=True, text=True).stdout.strip()
    w(f"fit 1: git fetch done; origin/final {_git('rev-parse', '--short', 'origin/final')}; branch "
      f"final-regulator-questions cut from {_git('merge-base', 'HEAD', 'origin/final')[:7]}; order 30's PR #46: {pr}")
    w(f"fit 2: hq {SET_NAME} sha256 {sha(HQ / SET_NAME)} (order: {SET_SHA}); hq {KEY_NAME} sha256 "
      f"{sha(HQ / KEY_NAME)} (order: {KEY_SHA})")
    start = live_run_start()
    flags = {k: v for k, v in sorted(start.items()) if isinstance(v, bool)}
    w(f"fit 3: run_start flags of a live Sandbox chat today (provider {start.get('provider')!r}, source "
      f"{start.get('source')!r}, prompt {start.get('prompt_version')!r}): {json.dumps(flags)}; adviser_channel "
      f"{start.get('adviser_channel')!r}; deadline_rule_resolve {start.get('deadline_rule_resolve')!r}")
    adviser_docs = json.loads((REPO / "onyx" / "data" / "mandates.json").read_text(encoding="utf-8"))[
        "agents"]["adviser"]["documents"]
    rules = {r["id"]: r for r in data.load_rules()}
    w("fit 4: each expected id in the key: held (rules.json id, or chunk in kb/chunks), and its document in the "
      "adviser's list (onyx/data/mandates.json agents.adviser.documents):")
    seen: list[str] = []
    key = json.loads((HQ / KEY_NAME).read_text(encoding="utf-8"))  # hq's copy: the fit check runs before build 1
    for qid, row in key["expected"].items():
        for x in row["ids"]:
            if x in seen:
                continue
            seen.append(x)
            if ":" in x:
                doc, clause = x.split(":", 1)
                try:
                    kb.get_chunk(doc, clause)
                    held = "yes (kb/chunks)"
                except (KeyError, FileNotFoundError):
                    held = "NO"
            else:
                doc = rules[x]["document_id"] if x in rules else ""
                held = f"yes (rules.json, {doc}:{rules[x]['chunk']})" if x in rules else "NO"
            w(f"  {x} (first in {qid}): held {held}; document {doc or '?'} in the adviser's list: "
              f"{'yes' if doc in adviser_docs else 'NO'}")
    w(f"  expected ids with nothing listed: {[q for q, r in key['expected'].items() if not r['ids']]}")
    page = "tdra-dispute-service-page"
    mandate = json.loads((REPO / "onyx" / "data" / "mandates.json").read_text(encoding="utf-8"))["agents"]["adviser"]
    listed = [c for v in mandate["verbs"] for c in v["clause_ids"] if c["document_id"] == page]
    chunked = (REPO / "kb" / "chunks" / f"{page}.jsonl").exists()
    import sqlite3
    con = sqlite3.connect(REPO / "kb" / "index-bilingual" / live.SETTINGS["retriever"] / "chroma.sqlite3")
    in_index = con.execute("select count(*) from embedding_metadata where key='document_id' and string_value=?",
                           (page,)).fetchone()[0]
    con.close()
    w(f"fit 5: {page}: in the adviser's documents {page in adviser_docs}; chunks in kb/chunks {chunked}; chunks in the "
      f"live index ({live.SETTINGS['retriever']}) {in_index}; in the adviser's mandate clauses (listed, handed every "
      f"call) {len(listed)}. So: "
      + ("searched" if in_index else "listed" if listed else "neither: the adviser can be handed none of it on a "
         "staff question (its text is in kb/sources only)"))
    w("fit 6: caps on these asks. Adviser conversation cap: 200 chat messages shown (coordinator."
      "ADVISER_CONVERSATION_CAP); each chat holds 3 (the disclosure, the customer's message, the reply) and an adviser "
      "answer is not a chat message: not hit. No-act cap: 5 no_act replies in a row, counted on the customer's say() "
      "only (live.NO_ACT_CAP, LiveSession.say); ask_adviser does not count: not hit. Visitor caps (onyx/server.py): "
      "visitor_messages counts the customer's say() only, 1 a chat, 8 in all, under 30; ask_adviser counts in the "
      "day's spend only, and the Sandbox road is not priced; day_chats 8 of 40 in a fresh folder; visitor_chats: 8 "
      f"chats, --first 1 and --rest 7, the cap set to {VISITOR_CHATS}. Ten asks in one chat hit no cap: no split.")
    return 0


# --- the runs --------------------------------------------------------------------------------------------------------

def planned() -> list[tuple[str, int]]:
    return [(lang, k) for lang in LANGS for k in CHAT_ORDER]


def started() -> list[dict[str, Any]]:
    return [json.loads(x) for x in CHATS.read_text(encoding="utf-8").splitlines()] if CHATS.exists() else []


def asked() -> list[dict[str, Any]]:
    return [json.loads(x) for x in ASKS.read_text(encoding="utf-8").splitlines()] if ASKS.exists() else []


def _key_refused(events: list[dict[str, Any]]) -> list[Any]:
    return [e["new_value"] for e in events if e["action"] == "model_unavailable"
            and "403" in json.dumps(e.get("new_value"), ensure_ascii=False)]


def _one_chat(o25: Any, staff: Any, log: Any, progress: Any, record: Any, lang: str, k: int,
              after_first: Callable[[Path], None] | None = None) -> Path:
    done = {r["q"] for r in asked() if r["lang"] == lang and r["chat"] == k}
    todo = [q for q in CHAT_ORDER[k] if q not in done]  # a fresh key after a 403: go on from the next ask not made
    by_id = items()
    customer = o25.Browser(log, record, f"customer-{lang}-{k}")
    chat, path = o25._start(customer, "S1", lang)
    with CHATS.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"lang": lang, "chat": k, "log": path.name, "asks": todo}) + "\n")
    o25._say(customer, chat, r27.UK_FIRST[lang])
    progress(f"{lang} chat {k}: customer said {r27.UK_FIRST[lang]!r}; log {path.name}")
    for n, qid in enumerate(todo):
        got = o25._call(staff, f"/staff/api/chat/{chat}/ask_adviser", {"text": by_id[qid][lang]})
        with ASKS.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"log": path.name, "lang": lang, "chat": k, "q": qid, "got": got},
                               ensure_ascii=False) + "\n")
        progress(f"{lang} chat {k}: {qid} asked; {classify(got, qid)['class']}")
        if n == 0 and after_first is not None:
            after_first(path)
        refused = _key_refused(r27.events_of(path))
        if refused:
            raise o25.Stop(f"the key was refused (403) at {lang} chat {k} {qid}: "
                           f"{json.dumps(refused[-1], ensure_ascii=False)[:600]}")
    o25._done(progress, f"{lang} chat {k} done", path)
    return path


def run(which: str) -> int:
    import check_order25a as o25

    check_hashes()
    o25.ROOT = ROOT
    ROOT.mkdir(parents=True, exist_ok=True)
    finished = {(r["lang"], r["chat"]) for r in started()
                if {a["q"] for a in asked() if a["lang"] == r["lang"] and a["chat"] == r["chat"]}
                >= set(CHAT_ORDER[r["chat"]])}
    wanted = planned()[:1] if which == "first" else planned()[1:]
    if which == "first" and started():
        print("STOP: the first chat was already started; nothing is run twice")
        return 1
    todo = [c for c in wanted if c not in finished]
    if not todo:
        print("nothing left to run")
        return 0
    log, progress = o25.Log(ROOT / "check.log"), o25.Log(ROOT / "progress.txt")
    record = (ROOT / "http.jsonl").open("a", encoding="utf-8", newline="\n")
    r27.sandbox_env()
    passcode = secrets.token_urlsafe(18)
    env = {**os.environ, "ONYX_STAFF_PASSCODE": passcode, "PYTHONUNBUFFERED": "1"}
    log(f"{NAME} ({which}): starting onyx serve --sandbox --out {ROOT.relative_to(REPO).as_posix()} --port {o25.PORT} "
        f"--visitor-chats {VISITOR_CHATS}; model clock {TIMEOUT_S} s x {ATTEMPTS} attempts (this server process only)")
    stdout = (ROOT / f"server-stdout-{which}.txt").open("w", encoding="utf-8")
    server = subprocess.Popen([sys.executable, "-X", "utf8", "-c", o29.SERVE.format(t=TIMEOUT_S, a=ATTEMPTS), "serve",
                               "--sandbox", "--out", str(ROOT), "--port", str(o25.PORT),
                               "--visitor-chats", str(VISITOR_CHATS)], cwd=REPO, env=env, stdout=stdout,
                              stderr=subprocess.STDOUT)

    def first_call(path: Path) -> None:
        ev = r27.events_of(path)
        bad = [e.get("new_value") for e in ev if e["action"] in {"model_unavailable", "retrieval_failed", "turn_failed"}]
        calls = sum(1 for e in ev if e.get("model_response") is not None)
        config = ev[0]["new_value"]
        flags = {k: config.get(k) for k in ("adviser_channel", "deadline_rule_resolve")}
        if bad or not calls or not all(v is True for v in flags.values()):
            raise o25.Stop(f"the first call: model calls {calls}; {flags}; failures {json.dumps(bad, ensure_ascii=False)}")
        log(f"first call ok: the model call and the search worked; run_start {flags}")
        progress("first call ok (en chat 1, G1): the model call and the search worked")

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
        for lang, k in todo:
            _one_chat(o25, staff, log, progress, record, lang, k, first_call if which == "first" else None)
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


# --- the prints (no model call) --------------------------------------------------------------------------------------

def _ask_lines(w: Callable[[str], Any], row: dict[str, Any], events: list[dict[str, Any]], nth: int,
               sentence_only: list[str]) -> str:
    q = items()[row["q"]]
    c = classify(row["got"], row["q"])
    step = step_of(events, q[row["lang"]], nth)
    mark = "; marked read" if c["read"] else ""
    w(f"-- {row['lang']} chat {row['chat']} {row['q']}: {c['class']}{mark}")
    w(f"   asked: {q[row['lang']]}")
    w(f"   expected ids (key): {expected(row['q'])}; ids cited: {c['cited']}")
    if c["searched_expected"] is not None:
        w(f"   abstention on {row['q']}: an expected id among the clauses searched: {c['searched_expected']}")
    w(f"   facts the adviser was handed ({step.get('entity')}): {json.dumps(step.get('facts'), ensure_ascii=False)}")
    for x in step.get("written") or []:
        w(f"   deadline as the model wrote it ({x['request']}, {x['verb']}): "
          f"{json.dumps(x['deadline'], ensure_ascii=False)}")
    for x in step.get("resolved") or []:
        w(f"   deadline as resolved: {json.dumps(x, ensure_ascii=False)}")
    if step.get("tool_check_failed"):
        w(f"   tool check refused: {json.dumps(step['tool_check_failed'], ensure_ascii=False)}")
    w(f"   held for a person: {c['held']}")
    w(f"   answer: {c['text']}")
    w(f"   as the staff page got it: {json.dumps(row['got'], ensure_ascii=False)}")
    for i, f in enumerate(ask_figures(row["got"], step), 1):
        for line in figure_lines(f):
            w(f"   figures (proposal {i}): {line}")
        for s in f["stated"]:
            if s["where"] == "in the sentence only":
                sentence_only.append(f"{row['lang']} chat {row['chat']} {row['q']} (proposal {i}): {s['value']} "
                                     f"{s['unit']}; rules.json rule on a cited clause with it: "
                                     + (", ".join(s["rules"]) or "none"))
    return c["class"] + ("*" if c["read"] else "")


def write_prints() -> Path:
    check_hashes()
    lines: list[str] = []
    w = lines.append
    w(f"Final order 31 prints: {NAME}. Made by scripts/regulator_order31.py --print, no model call.")
    w("Asked on the ITU Sandbox (Sonnet 5.5 on Bedrock), thinking always on. Nothing here is a figure. The code classes "
      "by the key's code line only and judges no figure; Fable reads. Arabic lines are printed, never judged here.")
    w(f"Set {SET_NAME} sha256 {sha(SET_PATH)}; key {KEY_NAME} sha256 {sha(KEY_PATH)}.")
    w("")
    w("#" * 100)
    w("1. Fit check")
    fit(w)
    rows = asked()
    logs = {c["log"]: c for c in started()}
    table: dict[tuple[str, str, int], str] = {}
    sentence_only: list[str] = []
    w("")
    w("#" * 100)
    w("2. Per ask, in the order asked. A class with * is marked read (G9, G10, L7 not abstained).")
    seen_text: dict[tuple[str, str], int] = {}
    for row in rows:
        path = ROOT / row["log"]
        text = items()[row["q"]][row["lang"]]
        nth = seen_text.get((row["log"], text), 0)
        seen_text[(row["log"], text)] = nth + 1
        table[(row["q"], row["lang"], row["chat"])] = _ask_lines(w, row, r27.events_of(path), nth, sentence_only)
    w("")
    w("#" * 100)
    w("3. Tables, one class each (* marked read)")
    for title, ids, chats in (("Ten questions", G, (1, 2)), ("Seven letters", L, (3, 4))):
        w(f"{title}: " + " | ".join(f"{lang} chat {k}" for lang in LANGS for k in chats))
        for qid in ids:
            w(f"  {qid}: " + " | ".join(table.get((qid, lang, k), "not asked") for lang in LANGS for k in chats))
    w("Every figure that reached the staff page in the sentence only:")
    for x in sentence_only:
        w(f"  {x}")
    if not sentence_only:
        w("  none")
    w("")
    w("#" * 100)
    w("4. Failures, chains and replays")
    totals = {"turn_failed": 0, "reply_failed": 0, "chain": 0, "replay": 0, "flags": 0}
    for name in logs:
        path = ROOT / name
        ev = r27.events_of(path)
        recorded, replayed = live.replay(path)
        chain, replay = audit.verify(path), bool(recorded) and recorded == replayed
        flags = all(ev[0]["new_value"].get(k) is True for k in ("adviser_channel", "deadline_rule_resolve"))
        fails = [e for e in ev if e["action"] in ("turn_failed", "reply_failed")]
        for e in fails:
            totals[e["action"]] += 1
        totals["chain"] += chain
        totals["replay"] += replay
        totals["flags"] += flags
        w(f"   {path.relative_to(REPO).as_posix()}: chain whole {chain}; replay equal {replay}; run_start "
          f"adviser_channel and deadline_rule_resolve true {flags}; turn_failed "
          f"{sum(e['action'] == 'turn_failed' for e in fails)}; reply_failed {sum(e['action'] == 'reply_failed' for e in fails)}")
        for e in fails:
            w(f"      {e['action']} {e['entity_id']}: {json.dumps(e.get('new_value'), ensure_ascii=False)}")
    n = len(logs)
    w(f"   turn_failed {totals['turn_failed']}; reply_failed {totals['reply_failed']}; chains whole {totals['chain']} "
      f"of {n}; replays equal {totals['replay']} of {n}; both flags true {totals['flags']} of {n}")
    out = ROOT / "prints-2026-11-26.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"written: {out.relative_to(REPO).as_posix()} sha256 {sha(out)}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=NAME)
    parser.add_argument("--copy", action="store_true", help="build 1: copy the set and the key from hq")
    parser.add_argument("--fit", action="store_true")
    parser.add_argument("--first", action="store_true")
    parser.add_argument("--rest", action="store_true")
    parser.add_argument("--print", action="store_true")
    args = parser.parse_args(argv)
    if args.copy:
        return copy_set()
    if args.fit:
        return fit(print)
    if args.first or args.rest:
        return run("first" if args.first else "rest")
    if args.print:
        write_prints()
        return 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
