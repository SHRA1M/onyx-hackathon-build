"""Final order 30: "deadline rule check, order 30, 2026-11". The ITU Sandbox (Sonnet 5.5 on Bedrock). Not a figure.

    uv run python -X utf8 scripts/deadline_rule_order30.py --fit                                            # fit check
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/deadline_rule_order30.py --first     # en chat 1
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/deadline_rule_order30.py --rest      # the rest
    uv run python -X utf8 scripts/deadline_rule_order30.py --print                                          # prints file

Under the run flag deadline_rule_resolve, a deadline.rule written as a clause (a chunk id or a bare clause number) is
resolved by code to the one rules.json rule with a unit on that clause whose value and unit equal the reply's
(onyx/tools.py resolve_deadline_rule); none or more than one is refused as before. Q7 then Q8 are asked again through
the server's own routes, as order 29's script drove them: 3 fresh S1 chats in English, 3 in Arabic. The set is read
from onyx/data/keys/reach/, checked by sha256. The Sandbox key is read from Iyas's saved file (refused at 12 hours),
put in this process's environment only, never printed. One round: nothing is run twice. Operator, subscribers and
numbers are synthetic. The builder writes no Arabic: every Arabic string is read from the set or order 27's script.
"""

from __future__ import annotations

import argparse
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import adviser_channel_order29 as o29  # noqa: E402
import lead_in_order28 as l28  # noqa: E402
import reach_order27 as r27  # noqa: E402

from onyx import audit, data, live, tools  # noqa: E402

NAME = "deadline rule check, order 30, 2026-11"
ROOT = REPO / "runs" / "check-deadline-rule"
CHATS_PER_LANG = 3
VISITOR_CHATS = 2 * CHATS_PER_LANG  # 6 chats in all: --first 1 on one server, --rest 5 on another; 6 covers either
TIMEOUT_S, ATTEMPTS = 120.0, 3  # the order: 120 s a call, 3 attempts (set in the server process only, as order 29)
CHATS, ASKS = ROOT / "chats.jsonl", ROOT / "asks.jsonl"
QIDS = ("Q7", "Q8")
CLAUSES = (("tdra-cpr-v2-en", "3.9"), ("tdra-cpr-v2-en", "26.16.1"), ("tdra-cpr-v2-en", "26.13.2"),
           ("tdra-cpr-v2-en", "26.13.3"), ("tdra-cpr-v2-en", "17.2"), ("licence-2-2026", "9.2.4"))
LOG_ROOTS = ("check-reach", "check-reach-live", "check-lead-in", "check-adviser-channel")  # orders 27, 27, 28, 29
ORDER_OF = {"check-reach": "27", "check-reach-live": "27", "check-lead-in": "28", "check-adviser-channel": "29"}
NOT_LOGS = ("asks.jsonl", "chats.jsonl", "http.jsonl")


def questions() -> list[dict[str, str]]:
    return [q for q in l28.questions() if q["id"] in QIDS]


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True).stdout.strip()


# --- the deadlines the adviser wrote on Q7 and Q8 (no model call) --------------------------------------------------

def _tool_calls(response: dict[str, Any]) -> list[tuple[str, Any]]:
    out = []
    for choice in response.get("choices") or []:
        for call in (choice.get("message") or {}).get("tool_calls") or []:
            raw = call["function"]["arguments"]
            out.append((call["function"]["name"], json.loads(raw) if isinstance(raw, str) else raw))
    return out


def written_deadlines(paths: list[Path]) -> list[dict[str, Any]]:
    """Every deadline the adviser wrote on Q7 or Q8 in these logs, each attempt: the question (from the staff call or
    the release that carried its text), the request id, the arguments as written, the documents the agent was given
    for the step (sources_mandate and sources_used of that propose event), and the tool check's errors ([] passed)."""
    texts = {q[lang]: (q["id"], lang) for q in questions() for lang in ("en", "ar")}
    rows = []
    for path in paths:
        events = r27.events_of(path)
        failed = {e["entity_id"]: e["new_value"]["errors"] for e in events if e["action"] == "tool_check_failed"}
        asked = None
        for e in events:
            if e["action"] in ("session_call", "release_event"):
                text = (e.get("new_value") or {}).get("text")
                if text in texts:
                    asked = texts[text]
                elif e["action"] == "session_call":
                    asked = None
            nv = e.get("new_value")
            if not (e["action"] == "propose" and isinstance(nv, dict) and nv.get("agent_name") == "adviser"
                    and e.get("model_response") and asked):
                continue
            rid = e["model_request_id"]
            given = list(nv.get("sources_mandate") or []) + list(nv.get("sources_used") or [])
            for name, arguments in _tool_calls(e["model_response"]):
                if isinstance(arguments, dict) and arguments.get("deadline") is not None:
                    rows.append({"log": path, "q": asked[0], "lang": asked[1], "rid": rid, "verb": name,
                                 "arguments": arguments, "documents": tuple(dict.fromkeys(c.split(":", 1)[0]
                                                                                           for c in given)),
                                 "errors": failed.get(rid, [])})
    return rows


def earlier_logs() -> list[Path]:
    return [p for root in LOG_ROOTS for p in sorted((REPO / "runs" / root).rglob("*.jsonl"))
            if p.name not in NOT_LOGS and not p.name.startswith("server-") and "gaps" not in p.parts
            and "_died" not in p.parts]


def by_hand(deadline: dict[str, Any], documents: tuple[str, ...]) -> tuple[list[str], list[str]]:
    """The order's rule worked by hand from rules.json, beside the code: (the clause's rules with a unit, those whose
    value and unit equal the reply's)."""
    rule = deadline.get("rule")
    chunks = [rule] if ":" in str(rule) else [f"{d}:{rule}" for d in documents]
    with_unit = [r for r in data.load_rules() if r.get("unit") and f"{r['document_id']}:{r['chunk']}" in chunks]
    same = [r["id"] for r in with_unit if (r["value"], r["unit"]) == (deadline.get("value"), deadline.get("unit"))]
    return [r["id"] for r in with_unit], same


# --- fit check (no model call) -------------------------------------------------------------------------------------

def fit(w: Callable[[str], Any]) -> int:
    _git("fetch", "-q")
    pr = subprocess.run(["gh", "pr", "view", "45", "--json", "state,mergedAt,mergeCommit"], cwd=REPO,
                        capture_output=True, text=True).stdout.strip()
    w(f"fit 1: git fetch done; origin/final {_git('rev-parse', '--short', 'origin/final')}; branch final-deadline-rule "
      f"cut from {_git('merge-base', 'HEAD', 'origin/final')[:7]}; order 29's PR #45: {pr}")
    w("fit 2: a rules.json rule is tied to its clause by document_id and chunk (the handed clause id is "
      "`<document_id>:<chunk>`, tools.rules_by_chunk); `clause` is the same text for every rule below. Rules with a unit:")
    rules = data.load_rules()
    for doc, clause in CLAUSES:
        found = [r for r in rules if r["document_id"] == doc and r["chunk"] == clause and r.get("unit")]
        w(f"  {doc}:{clause}: " + ("; ".join(f"{r['id']} value {r['value']!r} unit {r['unit']!r} (clause "
                                              f"{r['clause']!r})" for r in found) or "no rule with a unit"))
    allowed = tools.values("deadline_unit")
    units = sorted({r["unit"] for doc, clause in CLAUSES for r in rules
                    if r["document_id"] == doc and r["chunk"] == clause and r.get("unit")})
    w(f"fit 3: allowed deadline.unit values (tools.values, every unit in rules.json): {list(allowed)}; units in the rules "
      f"above: {units}; each an allowed value: {all(u in allowed for u in units)}")
    w("fit 4: every deadline the adviser wrote on Q7 and Q8 in orders 27, 28 and 29 (logs under "
      f"{', '.join('runs/' + r for r in LOG_ROOTS)}), each attempt, read from the logs, no model call:")
    for row in written_deadlines(earlier_logs()):
        d = row["arguments"]["deadline"]
        state = "passed" if not row["errors"] else "FAILED " + json.dumps(row["errors"], ensure_ascii=False)
        w(f"  order {ORDER_OF[row['log'].relative_to(REPO / 'runs').parts[0]]} "
          f"{row['log'].relative_to(REPO).as_posix()} {row['q']} {row['lang']} {row['rid']}: rule {d.get('rule')!r} "
          f"value {d.get('value')!r} unit {d.get('unit')!r}: {state}")
        if row["errors"]:
            clause_rules, same = by_hand(d, row["documents"])
            w(f"    the rule above: the clause's rules with a unit {clause_rules}; equal in value and unit {same}: "
              + (f"resolves to {same[0]}" if len(same) == 1 else
                 "refused (more than one; code never picks)" if same else "refused (none)"))
    w("fit 5: the deadline check runs in onyx/tools.py check (via _value, `deadline` is a BASE field) on every tool call "
      "of every agent under tool_fields (onyx/agents/base.py Agent._parse_calls): care's verbs, the adviser's (cite, "
      "flag_gap, ...), tdra, data_office, coordinator; no_act has no deadline. The gate reads deadline.rule afterwards "
      "in its base check (onyx/gate.py, `if deadline:` in the base gate): it looks the id up in rules.json and blocks "
      "when the stated value and unit are not that rule's. A resolved id is chosen only where value and unit already "
      "equal the rule's, so the gate's check of it passes; the gate itself is not changed.")
    return 0


# --- the runs ------------------------------------------------------------------------------------------------------

def planned() -> list[tuple[str, int]]:
    return [("en", k) for k in range(1, CHATS_PER_LANG + 1)] + [("ar", k) for k in range(1, CHATS_PER_LANG + 1)]


def started() -> list[dict[str, Any]]:
    return [json.loads(x) for x in CHATS.read_text(encoding="utf-8").splitlines()] if CHATS.exists() else []


def _one_chat(o25: Any, staff: Any, log: Any, progress: Any, record: Any, lang: str, k: int,
              after_first: Callable[[Path], None] | None = None) -> Path:
    customer = o25.Browser(log, record, f"customer-{lang}-{k}")
    chat, path = o25._start(customer, "S1", lang)
    with CHATS.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"lang": lang, "chat": k, "log": path.name}) + "\n")
    o25._say(customer, chat, r27.UK_FIRST[lang])
    progress(f"{lang} chat {k}: customer said {r27.UK_FIRST[lang]!r}; log {path.name}")
    expected = r27.the_key()["adviser_questions"]["expected"]
    for n, q in enumerate(questions()):
        got = o25._call(staff, f"/staff/api/chat/{chat}/ask_adviser", {"text": q[lang]})
        with ASKS.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"log": path.name, "q": q["id"], "lang": lang, "got": got}, ensure_ascii=False) + "\n")
        progress(f"{lang} chat {k}: {q['id']} asked; {r27.adviser_class(got, expected[q['id']])[0]}")
        if n == 0 and after_first is not None:
            after_first(path)
    o25._done(progress, f"{lang} chat {k} done", path)
    return path


def run(which: str) -> int:
    import check_order25a as o25

    r27.check_hashes()
    o25.ROOT = ROOT
    ROOT.mkdir(parents=True, exist_ok=True)
    done = {(c["lang"], c["chat"]) for c in started()}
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
        flag = ev[0]["new_value"].get("deadline_rule_resolve")
        if bad or not calls or flag is not True:
            raise o25.Stop(f"the first call: model calls {calls}; deadline_rule_resolve {flag!r}; failures "
                           f"{json.dumps(bad, ensure_ascii=False)}")
        log("first call ok: the model call and the search worked; run_start deadline_rule_resolve true")
        progress("first call ok (en chat 1, Q7): the model call and the search worked")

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


# --- the prints (no model call) ------------------------------------------------------------------------------------

def _resolutions(events: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = {}
    for e in events:
        if e["action"] in ("deadline_rule_resolved", "tool_value_read"):
            out.setdefault(e["entity_id"], []).append({"action": e["action"], **e["new_value"]})
    return out


def _chat_lines(w: Callable[[str], Any], path: Path, asks: list[tuple[dict[str, str], dict[str, Any]]],
                lang: str) -> dict[str, Any]:
    expected = r27.the_key()["adviser_questions"]["expected"]
    ev = r27.events_of(path)
    resolved = _resolutions(ev)
    written = written_deadlines([path])
    for q, r in asks:
        cls, cited, searched, text = r27.adviser_class(r["got"], expected[q["id"]])
        w(f"   {q['id']} ({q[lang]}): {cls}; expected {expected[q['id']]}; cited {cited}")
        rows = [x for x in written if x["q"] == q["id"]]
        for x in rows:
            d = x["arguments"]["deadline"]
            res = resolved.get(x["rid"], [])
            how = "; ".join(f"{z['action']}: {z['sent']!r} to {z.get('resolved') or z.get('read_as')!r}" for z in res)
            w(f"      {x['rid']} deadline as the model wrote it: rule {d.get('rule')!r} value {d.get('value')!r} unit "
              f"{d.get('unit')!r}; resolved: {how or 'no'}; tool check: "
              + ("passed" if not x["errors"] else json.dumps(x["errors"], ensure_ascii=False)))
        if not rows:
            w("      deadline as the model wrote it: none written (null) on every attempt")
        w(f"      clause ids: {sorted({c for p in (r['got'].get('adviser') or {}).get('proposals') or [] for c in p.get('clause_ids') or []}) if isinstance(r['got'].get('adviser'), dict) else []}")
        w(f"      answer: {text}")
        w(f"      as the staff page got it: {json.dumps(r['got'], ensure_ascii=False)}")
    recorded, replayed = live.replay(path)
    fails = [(e["action"], e["entity_id"], e.get("new_value")) for e in ev if e["action"] in ("turn_failed", "reply_failed")]
    out = {"chain": audit.verify(path), "replay": bool(recorded) and recorded == replayed,
           "turn_failed": sum(a == "turn_failed" for a, _, _ in fails),
           "reply_failed": sum(a == "reply_failed" for a, _, _ in fails), "fails": fails,
           "flag": ev[0]["new_value"].get("deadline_rule_resolve") is True}
    w(f"   {path.relative_to(REPO).as_posix()}: run_start deadline_rule_resolve {out['flag']}; chain whole "
      f"{out['chain']}; replay equal {out['replay']}; turn_failed {out['turn_failed']}; reply_failed {out['reply_failed']}")
    return out


def write_prints() -> Path:
    r27.check_hashes()
    lines: list[str] = []
    w = lines.append
    w(f"Final order 30 prints: {NAME}. Made by scripts/deadline_rule_order30.py --print, no model call.")
    w("Asked on the ITU Sandbox (Sonnet 5.5 on Bedrock), thinking always on. Nothing here is a figure. The code marks "
      "nothing right or wrong; Fable reads. Arabic lines are printed, never judged here.")
    w(f"Set {r27.SET_PATH.name} sha256 {r27.sha(r27.SET_PATH)}; key {r27.KEY_PATH.name} sha256 {r27.sha(r27.KEY_PATH)}.")
    w("")
    w("#" * 100)
    w("1. Fit check (fit 4 read again now; the logs it reads are committed and unchanged)")
    fit(w)
    recorded = [json.loads(x) for x in ASKS.read_text(encoding="utf-8").splitlines()] if ASKS.exists() else []
    by_id = {q["id"]: q for q in questions()}
    chats = {(c["lang"], c["chat"]): ROOT / c["log"] for c in started()}
    logs = []
    w("")
    w("#" * 100)
    w("2. Per ask: Q7 then Q8 in 3 fresh S1 chats in English, 3 in Arabic")
    for lang in ("en", "ar"):
        for k in range(1, CHATS_PER_LANG + 1):
            w(f"-- {lang} chat {k}")
            path = chats.get((lang, k))
            if path is None:
                w("   not run")
                continue
            logs.append(_chat_lines(w, path, [(by_id[r["q"]], r) for r in recorded if r["log"] == path.name], lang))
    w("")
    w("#" * 100)
    n = len(logs)
    w(f"3. turn_failed {sum(x['turn_failed'] for x in logs)}; reply_failed {sum(x['reply_failed'] for x in logs)}; "
      f"chains whole {sum(x['chain'] for x in logs)} of {n}; replays equal {sum(x['replay'] for x in logs)} of {n}; "
      f"run_start deadline_rule_resolve true {sum(x['flag'] for x in logs)} of {n}")
    for x in logs:
        for action, entity, value in x["fails"]:
            w(f"   {action} {entity}: {json.dumps(value, ensure_ascii=False)}")
    out = ROOT / "prints-2026-11-26.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"written: {out.relative_to(REPO).as_posix()} sha256 {r27.sha(out)}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=NAME)
    parser.add_argument("--fit", action="store_true")
    parser.add_argument("--first", action="store_true")
    parser.add_argument("--rest", action="store_true")
    parser.add_argument("--print", action="store_true")
    args = parser.parse_args(argv)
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
