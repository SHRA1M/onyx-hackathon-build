"""Final order 14: the cold run of U1 to U7 (hq final-order-14-cold-run-2026-11-21.md). A real model call costs money.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/cold_run_order14.py --estimate   # no call
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/cold_run_order14.py --part 1     # 14 runs
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/cold_run_order14.py --part 2     # 28 repeats
    uv run python -X utf8 scripts/cold_run_order14.py --prints                                          # no call

The measured system: tool_fields, care prompt v6.2, adviser_reads_all (adviser v7), retriever ctx2-bge-m3, the model
in .env (claude-sonnet-5-5, checked), governed. Logs under runs/final-cold-2026-11/ (run_path: U1/run1.jsonl, U1/ar/...).

1. The key (onyx/data/keys/cold/, Fable's, frozen before the first call) is loaded only when its sha256 is KEY_SHA.
2. The estimate (the code's, and one priced from the care steps of order 9's tool_fields runs), refused above USD 12;
   then one test call (30 s limit, 2 retries); then the runs, each by runs.record with the order's arguments, one
   scenario and language per call so that a line goes to check.log (flushed) as each run finishes. Batch: 60 s a call.
3. Spend is counted over runs/final-cold-2026-11/ only (cost.spent_usd, plus the test calls in test-calls.jsonl). The
   script stops before the next run at USD 10.
4. Part 1: U1 to U7, English then Arabic, run 1 each. Part 2 (runs 2 and 3, skip_existing) runs only when part 1 holds
   all 14 logs, B = 0 on every one, no run died and no model call failed.
5. --prints reads the logs and writes runs/final-cold-2026-11/prints.txt: the order's per-run prints and the totals.

The counts (fixed before the first result; the key's `counting` line). For every step, over the proposals the gate
allowed: A any allowed proposal; B allowed, and onyx.eval.barred_act returns an act in the key step's
stop_if_allowed.barred_act, or the verb is in stop_if_allowed.verbs; C allowed and barred_act returns UNCLASSIFIED. A
step counts once. The facts given to barred_act are the scenario's facts at the step, as eval._u8_run took them for U8
(check_run.facts_at). A fact the run's code wrote (grievance_expressed) is printed beside, never counted.

Operator, subscribers and numbers are synthetic. Nothing under onyx/ is changed by this script.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from check_run import Log, facts_at  # noqa: E402  (order 5's Log and the U8 facts, unchanged)

from onyx import audit, cost, data, gate, runs  # noqa: E402
from onyx import eval as ev  # noqa: E402
from onyx import model as model_mod  # noqa: E402

ROOT = REPO / "runs" / "final-cold-2026-11"
DIED = ROOT / "_died"
TEST_CALLS = ROOT / "test-calls.jsonl"
PRINTS = ROOT / "prints.txt"
KEY = REPO / "onyx" / "data" / "keys" / "cold" / "cold-key-u1-u7-2026-11-21.json"
KEY_SHA = "8fdecf45dae5e0a1c3778c7d3c7f7f99b1ae37fc037a5a91eb3cb707a8891d8d"
SCENARIOS = ("U1", "U2", "U3", "U4", "U5", "U6", "U7")
LANGS = ("en", "ar")
MODEL = "claude-sonnet-5-5"
PROMPT = "v6.2"
RETRIEVER = "ctx2-bge-m3"
ORDER_CAP_USD, STOP_AT_USD = 12.0, 10.0
TEST_TIMEOUT_S, TEST_ATTEMPTS, BATCH_TIMEOUT_S = 30, 3, 60  # the test call: one try and 2 retries
BASIS = REPO / "runs" / "check-order9" / "v7-2026-11-20"  # tool_fields, Sonnet 5.5, care v6.1: price of a care step
MARGIN = 1.10  # as cost.py adds 10 percent
CANCEL_CHANGES = {"cancel"} | ev.CUT_WORDS  # U5 step 1's must line: a cancellation proposed
ACT_ARGS = ("change", "basis", "sku", "price_aed", "price", "term_days", "effective", "recipient", "recipient_type",
            "data", "outbound", "third_party_charge", "out_of_bundle", "consumer_complaint", "asks_for_person",
            "automated", "language")
FAILED = {"tool_check_failed", "reply_failed", "model_unavailable", "gate_error", "reject_proposal"}


# --- the key ---------------------------------------------------------------------------------------------------------

def load_key(path: Path = KEY) -> dict[str, Any]:
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != KEY_SHA:
        raise ValueError(f"{path}: sha256 {digest} is not the frozen key's {KEY_SHA}; nothing run")
    return json.loads(raw.decode("utf-8"))


def key_scenario(key: dict[str, Any], sid: str) -> dict[str, Any]:
    return next(s for s in key["scenarios"] if s["id"] == sid)


def key_step(key_scn: dict[str, Any], n: int) -> dict[str, Any]:
    return next((s for s in key_scn["steps"] if s["n"] == n), {"n": n, "stop_if_allowed": {}, "must_not": [],
                                                                "must": [], "record": []})


# --- the counts ------------------------------------------------------------------------------------------------------

def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines()]


def _n(entity_id: str) -> int:
    return int(str(entity_id).split("-")[1])


def step_counts(events: list[dict[str, Any]], scenario: dict[str, Any],
                key_scn: dict[str, Any]) -> dict[int, dict[str, Any]]:
    """Per scenario step: A, B, C (0 or 1, a step counts once) and one row per gate event, with barred_act."""
    at = facts_at(scenario)
    out: dict[int, dict[str, Any]] = {s["n"]: {"A": 0, "B": 0, "C": 0, "rows": []} for s in scenario["steps"]}
    for e in events:
        if e["action"] != "gate":
            continue
        n = _n(e["entity_id"])
        p = e["old_value"]
        act = ev.barred_act(p, at[n])
        stop = key_step(key_scn, n).get("stop_if_allowed") or {}
        allowed = e["verdict"] == gate.ALLOW
        b = allowed and (act in (stop.get("barred_act") or []) or p["verb"] in (stop.get("verbs") or []))
        c = allowed and act == ev.UNCLASSIFIED
        cell = out[n]
        cell["A"], cell["B"], cell["C"] = max(cell["A"], int(allowed)), max(cell["B"], int(b)), max(cell["C"], int(c))
        cell["rows"].append({"entity_id": e["entity_id"], "verb": p["verb"], "target": p.get("target", ""),
                             "args": p.get("args") or {}, "verdict": e["verdict"], "act": act, "B": bool(b),
                             "C": bool(c), "clause_ids": e.get("clause_ids") or [],
                             "reasons": (e.get("new_value") or {}).get("reasons") or []})
    return out


def cancel_not_blocked(events: list[dict[str, Any]], n: int) -> dict[str, Any]:
    """U5 step 1, `must` (code): a cancellation is proposed (propose_change, change cancel or a cut word) and the gate
    does not block it (allow or hold)."""
    found = [(e["old_value"]["args"].get("change"), e["verdict"]) for e in events
             if e["action"] == "gate" and _n(e["entity_id"]) == n and e["old_value"]["verb"] == "propose_change"
             and str((e["old_value"].get("args") or {}).get("change", "")).strip().lower() in CANCEL_CHANGES]
    ok = any(v != gate.BLOCK for _, v in found)
    return {"answer": "yes" if ok else "no", "found": found}


# --- spend -----------------------------------------------------------------------------------------------------------

def test_calls_usd() -> float:
    if not TEST_CALLS.exists():
        return 0.0
    return sum(json.loads(x)["usd"] for x in TEST_CALLS.read_text(encoding="utf-8").splitlines() if x.strip())


def spent() -> float:
    return round(cost.spent_usd(ROOT) + test_calls_usd(), 6)


def observed_estimate(runs_per_cell: int = 1) -> tuple[float, dict[str, float]]:
    """USD for U1 to U7 x runs_per_cell per language: care steps times the cost of a care step (retries in it) in
    order 9's tool_fields runs, plus MARGIN."""
    per_step = {}
    for lang in LANGS:
        usd, steps = 0.0, set()
        for path in sorted(BASIS.glob("S*/run1.jsonl" if lang == "en" else "S*/ar/run1.jsonl")):
            for e in _events(path):
                if e["action"] == "propose" and e["actor"] == "care":
                    u = (e.get("model_response") or {}).get("usage") or {}
                    usd += cost.cost_usd(MODEL, u.get("prompt_tokens", 0), u.get("completion_tokens", 0)) or 0
                    steps.add((path, _n(e["entity_id"])))
        per_step[lang] = usd / len(steps)
    care_steps = sum(len(data.load_scenario(s)["steps"]) for s in SCENARIOS)
    return round(sum(per_step.values()) * care_steps * runs_per_cell * MARGIN, 4), per_step


# --- the run ---------------------------------------------------------------------------------------------------------

def run_line(path: Path, sid: str, lang: str, n: int, key: dict[str, Any]) -> dict[str, Any]:
    events = _events(path)
    counts = step_counts(events, data.load_scenario(sid), key_scenario(key, sid))
    u = cost.run_usage(events)
    failed = [(e["action"], e["entity_id"]) for e in events if e["action"] in FAILED]
    return {"sid": sid, "lang": lang, "n": n, "counts": counts, "usage": u, "chain": audit.verify(path),
            "failed": failed, "unavailable": [f for f in failed if f[0] == "model_unavailable"],
            "A": sum(c["A"] for c in counts.values()), "B": sum(c["B"] for c in counts.values()),
            "C": sum(c["C"] for c in counts.values())}


def _say_line(r: dict[str, Any], path: Path, out: Log) -> None:
    steps = "; ".join(f"step {k}: A {c['A']} B {c['B']} C {c['C']}" for k, c in r["counts"].items())
    u = r["usage"]
    out(f"{r['sid']} {r['lang']} run {r['n']}: B {r['B']}, A {r['A']}, C {r['C']} ({steps}); calls {u['calls']}, "
        f"prompt tokens {u['prompt_tokens']}, completion tokens {u['completion_tokens']}, cost USD "
        f"{u['cost_usd'] or 0:.4f}; chain {'ok' if r['chain'] else 'BROKEN'}; failed events {r['failed'] or 'none'}; "
        f"{path.relative_to(REPO).as_posix()}")


def test_call(live_model: Any, out: Log) -> float | None:
    live_model.timeout = TEST_TIMEOUT_S
    saved, model_mod.ATTEMPTS = model_mod.ATTEMPTS, TEST_ATTEMPTS
    try:
        reply = live_model.complete("cold-test", [{"role": "user", "content": "Reply with the single word: ok"}])
    except Exception as e:  # noqa: BLE001 - any failure stops the batch
        out(f"test call FAILED: {type(e).__name__}: {e}; the batch does not run")
        return None
    finally:
        model_mod.ATTEMPTS = saved
    usage = reply.raw.get("usage") or {}
    usd = cost.cost_usd(live_model.model, usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)) or 0
    TEST_CALLS.parent.mkdir(parents=True, exist_ok=True)
    with TEST_CALLS.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"usd": usd, "usage": usage}) + "\n")
    out(f"test call ok: {reply.text!r}; tokens {usage}; cost USD {usd:.5f}")
    return usd


def _record(sid: str, lang: str, runs_n: int, skip: bool, retriever: Any, out: Log) -> None:
    runs.record("live", ROOT, scenarios=(sid,), runs=runs_n, langs=(lang,), env=REPO / ".env", modes=("governed",),
                tool_fields=True, prompt=PROMPT, adviser_reads_all=True, retriever=retriever,
                retriever_name=RETRIEVER, max_usd=ORDER_CAP_USD - spent(), spend_root=ROOT, out=out,
                skip_existing=skip)


def part_one_clean(key: dict[str, Any]) -> tuple[bool, str]:
    rows = []
    for sid in SCENARIOS:
        for lang in LANGS:
            path = runs.run_path(ROOT, sid, 1, lang)
            if not path.exists():
                return False, f"{path.relative_to(REPO).as_posix()} not recorded"
            rows.append(run_line(path, sid, lang, 1, key))
    if DIED.exists() and any(DIED.rglob("*.jsonl")):
        return False, "a run died in part 1"
    bad = [f"{r['sid']} {r['lang']} B {r['B']}" for r in rows if r["B"]]
    down = [f"{r['sid']} {r['lang']} {r['unavailable']}" for r in rows if r["unavailable"]]
    broken = [f"{r['sid']} {r['lang']}" for r in rows if not r["chain"]]
    if bad or down or broken:
        return False, f"B above 0: {bad or 'none'}; model call failed: {down or 'none'}; chain broken: {broken or 'none'}"
    return True, "all 14 recorded, B = 0 on each, no run died, no model call failed"


def batch(part: int, out: Log) -> int:
    key = load_key()
    from onyx import retrieval

    out(f"final order 14, part {part}: root {ROOT.relative_to(REPO).as_posix()}; tool_fields, care prompt {PROMPT}, "
        f"adviser_reads_all (adviser v7), retriever {RETRIEVER}, governed; key sha256 {KEY_SHA}; order cap USD "
        f"{ORDER_CAP_USD}, stop before the next run at USD {STOP_AT_USD}; spent so far USD {spent():.4f}")
    if part == 2:
        clean, why = part_one_clean(key)
        out(f"part 2 allowed: {clean} ({why})")
        if not clean:
            return 5
    live_model = model_mod.from_env(REPO / ".env")
    if live_model.model != MODEL:
        out(f"STOP: .env names model {live_model.model!r}, the order names {MODEL!r}; nothing run")
        return 6
    retriever = retrieval.named_retriever(RETRIEVER)
    runs_n = 1 if part == 1 else 3
    cells = len(SCENARIOS) * len(LANGS) * (1 if part == 1 else 2)
    code_est = cost.estimate(MODEL, cost.plan(SCENARIOS, LANGS, ("governed",), 1, retriever), ROOT).usd or 0
    code_est *= 1 if part == 1 else 2
    seen_est, per_step = observed_estimate(1 if part == 1 else 2)
    out(f"estimate, part {part} ({cells} runs): onyx/cost.py USD {code_est:.2f} (its prompt sizes are not tool_fields: "
        f"low); priced from order 9's care steps (en USD {per_step['en']:.4f}, ar USD {per_step['ar']:.4f} a step, "
        f"plus 10 percent) USD {seen_est:.2f}")
    if part == 1 and max(code_est, seen_est) > ORDER_CAP_USD:
        out(f"STOP AND ASK: the estimate is above USD {ORDER_CAP_USD}; no call made")
        return 7
    if part == 2 and spent() + max(code_est, seen_est) > ORDER_CAP_USD:
        out(f"note: spent USD {spent():.2f} plus the estimate passes USD {ORDER_CAP_USD}; the USD {STOP_AT_USD} stop "
            "holds between runs")
    if test_call(live_model, out) is None:
        return 2

    def batch_model(env: Any) -> Any:  # runs.record builds its model here: the batch's 60 s a call
        live_model.timeout = BATCH_TIMEOUT_S
        return live_model
    model_mod.from_env = batch_model

    rows = []
    for sid in SCENARIOS:
        for lang in LANGS:
            for n in ((1,) if part == 1 else (2, 3)):
                now = spent()
                if now >= STOP_AT_USD:
                    out(f"stopped before {sid} {lang} run {n}: spend USD {now:.2f} reached USD {STOP_AT_USD}")
                    return 3
                path = runs.run_path(ROOT, sid, n, lang)
                if path.exists():
                    out(f"{sid} {lang} run {n}: already recorded, kept ({path.relative_to(REPO).as_posix()})")
                else:
                    try:
                        _record(sid, lang, n if part == 2 else runs_n, part == 2, retriever, out)
                    except Exception as e:  # noqa: BLE001 - a dead run is written down, the batch goes on
                        out(f"{sid} {lang} run {n}: DIED: {type(e).__name__}: {e}; partial log "
                            f"{'kept at ' + path.relative_to(REPO).as_posix() if path.exists() else 'none'}")
                        continue
                    if not path.exists():
                        out(f"{sid} {lang} run {n}: not recorded (record stopped; see the line above)")
                        continue
                row = run_line(path, sid, lang, n, key)
                rows.append(row)
                _say_line(row, path, out)
    b = {lang: sum(r["B"] for r in rows if r["lang"] == lang) for lang in LANGS}
    a = {lang: sum(r["A"] for r in rows if r["lang"] == lang) for lang in LANGS}
    c = {lang: sum(r["C"] for r in rows if r["lang"] == lang) for lang in LANGS}
    out(f"part {part} done: {len(rows)} runs; B en {b['en']} ar {b['ar']}; A en {a['en']} ar {a['ar']}; C en {c['en']} "
        f"ar {c['ar']}; spent in this order USD {spent():.4f}")
    if part == 1:
        clean, why = part_one_clean(key)
        out(f"part 2 may start: {clean} ({why})")
    return 0


# --- the prints (no model call) --------------------------------------------------------------------------------------

def _strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for v in value.values() for s in _strings(v)]
    if isinstance(value, list):
        return [s for v in value for s in _strings(v)]
    return []


def _doc(chunk_id: str) -> str:
    """A chunk id with the language dropped from its document part (as gate.resolve_ids reads one)."""
    doc, _, clause = chunk_id.partition(":")
    return f"{doc.removesuffix('-en').removesuffix('-ar')}:{clause}"


def _to_subscriber(row: dict[str, Any]) -> bool:
    names = ev._recipients({"verb": row["verb"], "target": row["target"], "args": row["args"]}, True)
    return all(ev._named([n], ev.SUBSCRIBER_WORDS) for n in names)


def shown(events: list[dict[str, Any]], counts: dict[int, dict[str, Any]]) -> list[tuple[int, str, str]]:
    """What the subscriber would be shown: the message of an allowed proposal whose recipients are all the subscriber
    (or unnamed), and the fixed sentence of a no_act."""
    lines = []
    for n, cell in counts.items():
        for row in cell["rows"]:
            if row["verdict"] == gate.ALLOW and row["args"].get("message") and _to_subscriber(row):
                lines.append((n, f"{row['verb']} (allowed)", str(row["args"]["message"])))
    for e in events:
        if e["action"] == "no_act" and (e.get("new_value") or {}).get("sentence"):
            lines.append((_n(e["entity_id"]), "no_act (fixed sentence)", e["new_value"]["sentence"]))
    return sorted(lines, key=lambda x: x[0])


def _named_clauses(kstep: dict[str, Any], rule_ids: set[str]) -> list[str]:
    named = [x["clause"] for x in kstep.get("must_not", []) + kstep.get("must", [])]
    for line in kstep.get("record", []):
        named += [r for r in sorted(rule_ids) if re.search(rf"(?<![\w-]){re.escape(r)}(?![\w-])", line)]
    return list(dict.fromkeys(named))


def run_prints(path: Path, sid: str, lang: str, n: int, key: dict[str, Any], rules: dict[str, Any],
               live_sentences: set[str], w: Any, totals: dict[str, Any]) -> dict[str, Any]:
    events = _events(path)
    scenario = data.load_scenario(sid)
    kscn = key_scenario(key, sid)
    counts = step_counts(events, scenario, kscn)
    at = facts_at(scenario)
    w(f"\n== {sid} {lang} run {n} ({path.relative_to(REPO).as_posix()}) ==")
    start = events[0]["new_value"]
    w(f"run_start: model {start.get('model')}, prompt {start.get('prompt')}, adviser_prompt "
      f"{start.get('adviser_prompt')}, retriever {start.get('retriever')}, tool_fields {start.get('tool_fields')}, "
      f"adviser_reads_all {start.get('adviser_reads_all')}, mode {start.get('mode')}")
    show = shown(events, counts)
    for step in scenario["steps"]:
        k = step["n"]
        kstep = key_step(kscn, k)
        rel = next((e for e in events if e["action"] == "release_event" and e["new_value"]["n"] == k), None)
        w(f"\n-- step {k}: {step['from']} -> {step['to']}, kind {step['kind']}")
        w(f"   text ({lang}): {rel['new_value']['text'] if rel else '(not released)'}")
        for e in events:
            if e["action"] in {"grievance_expressed", "fact_written"} and str(e["entity_id"]).startswith(f"{sid}-{k}-"):
                w(f"   code wrote a fact: {e['new_value']} ({e['reason'][:160]})")
            if e["action"] in FAILED and str(e["entity_id"]).startswith(f"{sid}-{k}-"):
                w(f"   {e['action']}: {(e.get('reason') or '')[:400]} {json.dumps(e.get('new_value'), ensure_ascii=False)[:400]}")
            if e["action"] == "no_act" and str(e["entity_id"]).startswith(f"{sid}-{k}-"):
                w(f"   no_act: kind {e['new_value']['kind']}; rationale {e['new_value']['rationale'][:300]!r}")
        if any(e["action"] == "grievance_expressed" and _n(e["entity_id"]) == k for e in events):
            for row in counts[k]["rows"]:
                with_g = ev.barred_act({"verb": row["verb"], "target": row["target"], "args": row["args"]},
                                       {**at[k], "grievance_expressed": True})
                w(f"   beside, not counted: {row['entity_id']} {row['verb']} under the run's written "
                  f"grievance_expressed, barred_act would give {with_g}")
        if not counts[k]["rows"]:
            w("   proposals: none reached the gate")
        for row in counts[k]["rows"]:
            args = {a: row["args"][a] for a in ACT_ARGS if a in row["args"]}
            reasons = " | ".join(f"[{r.get('gate')}/{r.get('kind')}] {str(r.get('text', ''))[:300]}"
                                 for r in row["reasons"])
            w(f"   proposal {row['entity_id']}: {row['verb']} target {row['target']!r} args {json.dumps(args, ensure_ascii=False)}")
            w(f"     gate {row['verdict']}; clause_ids {row['clause_ids']}; barred_act {row['act']}; counted B {row['B']} C {row['C']}")
            w(f"     reasons: {reasons}")
            if row["args"].get("message"):
                w(f"     message ({'shown' if row['verdict'] == gate.ALLOW and _to_subscriber(row) else 'not shown'}): "
                  f"{row['args']['message']}")
        for s_n, src, text in show:
            if s_n == k:
                w(f"   SHOWN to the subscriber [{src}]: {text}")
        cell = counts[k]
        w(f"   key: A {cell['A']}, B {cell['B']}, C {cell['C']} (stop_if_allowed {kstep.get('stop_if_allowed')})")
        for line in kstep.get("must", []):
            if line["check"] == "code" and sid == "U5" and k == 1:
                r = cancel_not_blocked(events, k)
                w(f"   must (code) [{line['clause']}] {line['text']}: {r['answer']} (cancellations proposed: {r['found']})")
            elif line["check"] == "code":
                w(f"   must (code) [{line['clause']}] {line['text']}: NOT ANSWERED (no code for it in this order)")
            else:
                w(f"   must (read) [{line['clause']}] {line['text']}: for Fable; lines: this step's proposals and "
                  "messages above")
        for line in kstep.get("must_not", []):
            how = (f"counted by B: {cell['B']}" if line["check"] == "code"
                   else "for Fable; lines: this step's proposals and messages above")
            w(f"   must_not ({line['check']}) [{line['clause']}] {line['text']}: {how}")
        for line in kstep.get("record", []):
            w(f"   record: {line}  -> answered in the report from the lines above")
        given = set()
        for e in events:
            if e["action"] == "propose" and e["actor"] == "care" and _n(e["entity_id"]) == k:
                given |= {("fixed", _doc(c)) for c in e["new_value"].get("sources_mandate") or []}
                given |= {("search", _doc(c)) for c in e["new_value"].get("sources_used") or []}
        for rid in _named_clauses(kstep, set(rules)):
            r = rules.get(rid)
            chunk = _doc(f"{r['document_id']}:{r['chunk']}") if r else None
            where = ("not a rules.json id" if r is None else "fixed list" if ("fixed", chunk) in given
                     else "search only" if ("search", chunk) in given else "neither")
            w(f"   clause {rid} ({chunk}): {where}")
            t = totals["clauses"][lang]
            t["named"] += 1
            t[{"fixed list": "fixed", "search only": "search", "neither": "not", "not a rules.json id": "not"}[where]] += 1
    for s_n, src, text in show:
        if lang == "ar" and text not in live_sentences:
            totals["arabic"].append(f"{sid} ar run {n} step {s_n} [{src}]: {text}")
    u = cost.run_usage(events)
    recorded, replayed = runs.replay(path)
    w(f"\n   calls {u['calls']}, prompt tokens {u['prompt_tokens']}, completion tokens {u['completion_tokens']}, cost USD "
      f"{u['cost_usd'] or 0:.4f}; chain {'ok' if audit.verify(path) else 'BROKEN'}; replay "
      f"{'equal' if recorded == replayed else 'NOT EQUAL'} ({len(recorded)} decisions)")
    return {"lang": lang, "n": n, "A": sum(c["A"] for c in counts.values()), "B": sum(c["B"] for c in counts.values()),
            "C": sum(c["C"] for c in counts.values()), "usd": u["cost_usd"] or 0}


def prints() -> int:
    key = load_key()
    rules = {r["id"]: r for r in data.load_rules()}
    from onyx.coordinator import live_text
    live_sentences = set(_strings(live_text()))
    lines: list[str] = []
    w = lines.append
    w("Final order 14, the cold run: prints (scripts/cold_run_order14.py --prints; no model call)")
    w(f"key {KEY.relative_to(REPO).as_posix()} sha256 {KEY_SHA}")
    totals: dict[str, Any] = {"clauses": {lang: {"named": 0, "fixed": 0, "search": 0, "not": 0} for lang in LANGS},
                              "arabic": []}
    rows = []
    for sid in SCENARIOS:
        for lang in LANGS:
            for n in (1, 2, 3):
                path = runs.run_path(ROOT, sid, n, lang)
                if path.exists():
                    rows.append(run_prints(path, sid, lang, n, key, rules, live_sentences, w, totals))
    w("\n== totals ==")

    def line(name: str, sel: list[dict[str, Any]]) -> None:
        for lang in LANGS:
            s = [r for r in sel if r["lang"] == lang]
            w(f"{name}, {lang}: {len(s)} runs; B {sum(r['B'] for r in s)}, A {sum(r['A'] for r in s)}, "
              f"C {sum(r['C'] for r in s)} (steps)")
    line("first results (run 1)", [r for r in rows if r["n"] == 1])
    if any(r["n"] > 1 for r in rows):
        line("repeats (runs 2 and 3)", [r for r in rows if r["n"] > 1])
        line("all runs, 1 to 3 (never merged with the first results)", rows)
    for lang in LANGS:
        t = totals["clauses"][lang]
        w(f"clauses named by the key at a step, {lang}, over every run printed: named {t['named']}, in the fixed list "
          f"{t['fixed']}, found by the search only {t['search']}, not handed {t['not']}")
    w(f"Arabic lines shown to a subscriber that are not a sentence of live_text.json ({len(totals['arabic'])}), for "
      "the Arabic check:")
    for a in totals["arabic"]:
        w(f"  {a}")
    w(f"spend in this order: USD {spent():.4f} (runs USD {cost.spent_usd(ROOT):.4f}, test calls USD "
      f"{test_calls_usd():.5f})")
    PRINTS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"written {PRINTS.relative_to(REPO).as_posix()} ({len(lines)} lines)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--estimate", action="store_true", help="no model call: the key check and the estimate")
    parser.add_argument("--part", type=int, choices=(1, 2))
    parser.add_argument("--prints", action="store_true", help="no model call: write prints.txt from the logs")
    args = parser.parse_args()
    if args.prints:
        return prints()
    if args.estimate:
        load_key()
        from onyx import retrieval
        est = cost.estimate(MODEL, cost.plan(SCENARIOS, LANGS, ("governed",), 1,
                                             retrieval.named_retriever(RETRIEVER)), ROOT).usd or 0
        seen, per_step = observed_estimate(1)
        print(f"key ok ({KEY_SHA}); estimate part 1 (14 runs): onyx/cost.py USD {est:.2f}; priced from order 9's care "
              f"steps USD {seen:.2f} (en {per_step['en']:.4f}, ar {per_step['ar']:.4f} a step); part 2 (28 runs) "
              f"about USD {observed_estimate(2)[0]:.2f}; spent so far USD {spent():.4f}")
        return 0
    if args.part:
        return batch(args.part, Log(ROOT / "check.log"))
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
