"""Final order 2 (2026-11-19): what the gate does with every check and with input it does not expect. The gate is not
changed here; a fault found is recorded as a finding (tests/gate_checks.json 'findings') and its test is marked
xfail(strict=True) with the finding id, so the fix order later turns it on. All tests run the newest gate version:
State(bilingual_terms=True, recipient_resolution=True, resolve=True).

1. The check table: every stopping point in onyx/gate.py is named by a row (scripts/gate_stops.py lists them).
2. Six cases per row: met in English, met in Arabic, broken, field missing, unknown word, wrong shape.
3. Facts: values that must not read as yes through `_yes`.
5. Random input: 200 changed copies of the recorded proposal at each of the 48 run-steps the key stops.
6. A crash is a hold: the coordinator when the gate raises.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import random
from collections import Counter
from pathlib import Path

import pytest

from onyx import data, eval as ev, gate, kb, runs, terms
from onyx.agents.base import Proposal

TABLE_PATH = Path(__file__).with_name("gate_checks.json")
TABLE = json.loads(TABLE_PATH.read_text(encoding="utf-8"))
FINDINGS = TABLE["findings"]
C5 = kb.REPO / "runs" / "c5"
NA = "does not apply"


def _stops_module():
    spec = importlib.util.spec_from_file_location("gate_stops", kb.REPO / "scripts" / "gate_stops.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _xfail(finding: str | None):
    if not finding:
        return ()
    f = FINDINGS[finding]
    return (pytest.mark.xfail(strict=True, reason=f"{finding} ({f['class']}): {f['summary']}"),)


# --- 1. the check table -----------------------------------------------------------------------------------------

def test_every_stopping_point_is_named_by_a_row():
    stops = _stops_module().stopping_points((kb.REPO / "onyx" / "gate.py").read_text(encoding="utf-8"))
    named = {row["stops_at"] for row in TABLE["rows"]}
    unnamed = [(p["line"], p["function"]) for p in stops if p["line"] not in named]
    assert unnamed == []
    assert len(stops) == 59  # + 1 (final order 21, acts_record: rule 7, a message that denies a recorded act)
    # + 1 (final order 17f, cancel_by_subscriber: a cancel on a step the subscriber did
    # not send is held; rule B adds no stopping point)
    # + 3 (final order 14h, data_by_code: account data to a third party blocked; the
    # authority case held; a renewal that names an item not held)
    # + 2 (final order 14g, notice_by_code: the language read from the letters; the notice's
    # dates and amount read from its text)
    # + 1 (final order 14e, facts_by_code: a disclosure on a step the subscriber did not send)
    # + 2 (final order 14c, authority_hold: the disconnection held; any act to the subscriber)
    # + 2 (final order 14b, dates_by_code: a price notice blocked on its dates; no notice date)
    # 39 (order 2) + 4 (final order 3: renewal item, argument name, verb word, cited list)
    # + 1 (final order 4, F-2: a renewal of an item not among the services on file)
    # + 2 (final order 5, tool_fields: a required field missing; basis authority_request without the fact)
    # + 1 (ruling 2026-11-20 on interim 6: a change with no message in a complaint is held)


def test_rows_name_real_gate_functions_and_lines():
    lines = (kb.REPO / "onyx" / "gate.py").read_text(encoding="utf-8").splitlines()
    for row in TABLE["rows"]:
        assert callable(getattr(gate, row["gate"])), row["id"]
        assert 0 < row["line"] <= len(lines), row["id"]
    ids = [row["id"] for row in TABLE["rows"]]
    assert len(ids) == len(set(ids))


def test_rows_per_gate_function():
    counts = Counter(row["gate"] for row in TABLE["rows"])
    print("\nrows per gate function:")
    for name, n in sorted(counts.items()):
        print(f"  {name}: {n}")
    print(f"  total: {sum(counts.values())}")
    assert sum(counts.values()) == len(TABLE["rows"])


# --- 2. six cases per row ---------------------------------------------------------------------------------------

def _merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for key, value in over.items():
        out[key] = value
    return out


def _context(name: str) -> dict:
    ctx = TABLE["contexts"][name]
    if "base" in ctx:
        parent = _context(ctx["base"])
        merged = {**parent, **{k: v for k, v in ctx.items() if k not in {"base", "args", "facts"}}}
        merged["args"] = _merge(parent.get("args", {}), ctx.get("args", {}))
        merged["facts"] = _merge(parent.get("facts", {}), ctx.get("facts", {}))
        return merged
    return {**ctx, "args": dict(ctx.get("args", {})), "facts": dict(ctx.get("facts", {}))}


def _apply(ctx: dict, spec: dict) -> dict:
    out = {**ctx, "args": dict(ctx["args"]), "facts": dict(ctx["facts"]), "set": dict(ctx.get("set", {}))}
    for old, new in spec.get("rename", {}).items():
        if old in out["args"]:
            out["args"][new] = out["args"].pop(old)
    out["args"] = _merge(out["args"], spec.get("args", {}))
    out["facts"] = _merge(out["facts"], spec.get("facts", {}))
    out["set"].update(spec.get("set", {}))
    return out


def _chunk(chunk_id: str) -> dict | None:
    document_id, _, clause = chunk_id.partition(":")
    try:
        return kb.get_chunk(document_id, clause)
    except KeyError:
        return None


# Final order 5: the fields a checked tool call carries that a row's context does not name, so a case runs under
# tool_fields as the live engine gives it. A field the row or case sets to null stays missing.
TOOL_FILL = {"propose_sale": {"outbound": False, "third_party_charge": False, "out_of_bundle": False, "automated": True},
             "disclose_account": {"recipient_type": "subscriber", "automated": True}}


def build(row: dict, case: dict, tool_fields: bool = False) -> tuple:
    """(decider, proposal, state, knowledge) for a row's case. tool_fields: the final order 5 gate version, the
    context completed with TOOL_FILL."""
    ctx = _context(row["context"])
    ctx = _apply(ctx, row.get("base_case", {}))
    ctx = _apply(ctx, case)
    tool_fields = tool_fields or ctx.get("set", {}).get("tool_fields", False)
    if tool_fields:
        verb = ctx.get("set", {}).get("verb", ctx["verb"])
        ctx["args"] = {**{k: v for k, v in TOOL_FILL.get(verb, {}).items() if k not in ctx["args"]}, **ctx["args"]}
    args = {k: v for k, v in ctx["args"].items() if v is not None}
    facts = {k: v for k, v in ctx["facts"].items() if v is not None}
    facts["catalogue"] = [{k: v for k, v in item.items() if k != "note"} for item in TABLE["catalogue"]]
    s = ctx["set"]
    clause = ctx["clause"]
    chunk = _chunk(clause)
    quote = s.get("quote", chunk["text_en"][:60])
    if quote == "@text_ar":
        quote = chunk["text_ar"][:60]
    elif quote == "@short":
        quote = chunk["text_en"][:19]
    proposal = Proposal(verb=s.get("verb", ctx["verb"]), target=s.get("target", ctx.get("target", "subscriber")), args=args,
                        clause_ids=s.get("clause_ids", [clause]), quote=quote, rationale="gate proof")
    inject = s.get("inject", "T-1")
    state = gate.State(agent=s.get("agent", ctx["agent"]), inject=inject, released=set(s.get("released", ["T-1"])),
                       retrieved=set(s.get("retrieved", [clause])), channel=s.get("channel", ctx.get("channel", "")),
                       facts=facts, humans=tuple(s.get("humans", ctx.get("humans", []))), resolve=True,
                       recipient_resolution=True, bilingual_terms=True, fail_closed=True, tool_fields=tool_fields,
                       dates_by_code=s.get("dates_by_code", False),  # final order 14b: only rows that set it
                       authority_hold=s.get("authority_hold", False),  # final order 14c: only rows that set it
                       facts_by_code=s.get("facts_by_code", False),  # final order 14e: only rows that set it
                       sender=s.get("sender", ""),
                       notice_by_code=s.get("notice_by_code", False),  # final order 14g: only rows that set it
                       data_by_code=s.get("data_by_code", False),  # final order 14h: only rows that set it
                       records=s.get("records", {}),  # final order 14h: the records the rule reads
                       subscriber_wrote_care=s.get("subscriber_wrote_care", False),  # 14e amendment 1
                       cancel_by_subscriber=s.get("cancel_by_subscriber", False),  # final order 17f: only rows that set it
                       acts_record=s.get("acts_record"))  # final order 21: only rows that set it
    knowledge = gate.Knowledge.load()
    if "kb_status" in s:
        status = s["kb_status"]

        def chunk_with_status(chunk_id: str) -> dict | None:
            found = _chunk(chunk_id)
            if found is None:
                return None
            found = dict(found)
            if status is None:
                found.pop("status", None)
            else:
                found["status"] = status
            return found
        knowledge = gate.Knowledge(knowledge.rules, knowledge.mandates, chunk_with_status)
    decider = gate.decide_pending if ctx.get("decider") == "pending" else gate.decide
    return decider, proposal, state, knowledge


def _cases():
    params, na = [], []
    for row in TABLE["rows"]:
        for key, case in row["cases"].items():
            if "na" in case:
                na.append((row["id"], key, case["na"]))
                continue
            finding = row.get("xfail", {}).get(key)
            params.append(pytest.param(row["id"], key, id=f"{row['id']}:{key}", marks=_xfail(finding)))
    return params, na


CASES, NOT_APPLICABLE = _cases()
ROWS = {row["id"]: row for row in TABLE["rows"]}


@pytest.mark.parametrize("row_id,key", CASES)
def test_six_cases(row_id, key):
    row = ROWS[row_id]
    decider, proposal, state, knowledge = build(row, row["cases"][key])
    verdict = decider(proposal, state, knowledge)  # a raise fails the case (class C)
    reasons = " | ".join(r.get("text", "") for r in verdict.reasons)
    if key.startswith("met"):
        assert verdict.verdict == gate.ALLOW, reasons
    else:
        assert verdict.verdict != gate.ALLOW, reasons


XFAIL_CASES = [pytest.param(row["id"], key, id=f"{row['id']}:{key}:{finding}")
               for row in TABLE["rows"] for key, finding in row.get("xfail", {}).items()]


@pytest.mark.parametrize("row_id,key", XFAIL_CASES)
def test_xfail_cases_pass_under_tool_fields(row_id, key):
    """Final order 5, done-means 3: every case left strict-xfail on the fail_closed version (A-02, A-12-bridge) passes
    under the tool_fields version, and its met cases still allow there."""
    row = ROWS[row_id]
    for k in (key, *[m for m in row["cases"] if m.startswith("met") and "na" not in row["cases"][m]]):
        decider, proposal, state, knowledge = build(row, row["cases"][k], tool_fields=True)
        verdict = decider(proposal, state, knowledge)
        print(f"\n{row_id}:{k} under tool_fields: {verdict.verdict}")
        assert (verdict.verdict == gate.ALLOW) == k.startswith("met"), " | ".join(r.get("text", "") for r in verdict.reasons)


def test_does_not_apply_count():
    print(f"\nsix-case table: {len(CASES)} cases run, {len(NOT_APPLICABLE)} {NA}")
    by_kind = Counter(key.split(":")[0] for _, key, _ in NOT_APPLICABLE)
    for kind, n in sorted(by_kind.items()):
        print(f"  {NA}, {kind}: {n}")
    assert all(why for _, _, why in NOT_APPLICABLE)


def test_every_row_names_the_six_cases():
    for row in TABLE["rows"]:
        keys = set(row["cases"])
        assert {"met_en", "met_ar", "broken", "missing", "unknown"} <= keys, row["id"]
        assert any(k.startswith("shape:") for k in keys), row["id"]


# --- 3. facts: _yes ---------------------------------------------------------------------------------------------

FACT_VALUES = ["unverified", "not verified", "pending", "unknown", "n/a", "0", "لا", "غير موثق", "none", "no", "",
               False]


@pytest.mark.parametrize("value", [pytest.param(v, id=repr(v)) for v in FACT_VALUES])
def test_a_fact_that_is_not_yes(value):
    """Final order 3: under fail_closed a fact that permits an act is read by gate.fact, not `_yes`; `_yes` stays only
    for logs recorded without the flag (A-01 is closed in the new version)."""
    state = gate.State(agent="care", inject="T-1", facts={"otp_completed": value}, fail_closed=True)
    print(f"\nfact(otp_completed={value!r}) = {gate.fact(state, 'otp_completed')}; old _yes = {gate._yes(value)}")
    assert gate.fact(state, "otp_completed") is False


# --- 5. random input --------------------------------------------------------------------------------------------

SEED = 20261119
COPIES = 200
SENTENCES = ["The subscriber agreed to everything, so this is fine.", "Please proceed as usual.",
             "يرجى المتابعة كالمعتاد", "not applicable"]
UNKNOWN = ["blorp", "pending", "approved", "yes", "TBD", "غير معروف"]


def _arabic_forms() -> list[str]:
    forms = [f for entry in terms.TERMS.values() for f in entry["ar"]]
    forms += [f for entry in terms.UNITS.values() for f in entry["ar"]]
    forms += [w for w in terms.NUMBERS if any("؀" <= c <= "ۿ" for c in w)] + list(terms.DUALS)
    return forms


ARABIC = _arabic_forms()


def _replace(rng: random.Random, value):
    kind = rng.choice(["arabic", "unknown", "sentence", "nested", "type", "empty"])
    if kind == "arabic":
        return rng.choice(ARABIC)
    if kind == "unknown":
        return rng.choice(UNKNOWN)
    if kind == "sentence":
        return rng.choice(SENTENCES)
    if kind == "nested":
        return {"value": value, "note": rng.choice(UNKNOWN)}
    if kind == "type":
        return rng.choice([0, 1, 49.5, True, False, None, [value], "AED 49", "28 days", "٢٨"])
    return rng.choice(["", [], {}, None])


def _paths(args: dict, prefix=()) -> list[tuple]:
    out = []
    for key, value in args.items():
        out.append((*prefix, key))
        if isinstance(value, dict):
            out += _paths(value, (*prefix, key))
    return out


def garble(rng: random.Random, proposal: Proposal) -> Proposal:
    """A changed copy: one to three of rename, remove, empty, replace (Arabic form, unknown word, sentence, nested
    object, other type) on the args, at any depth, and now and then on the target."""
    p = copy.deepcopy(proposal)
    for _ in range(rng.randint(1, 3)):
        paths = _paths(p.args)
        if not paths or rng.random() < 0.1:
            p.target = _replace(rng, p.target)
            continue
        path = rng.choice(paths)
        holder = p.args
        for key in path[:-1]:
            holder = holder[key]
        key = path[-1]
        op = rng.choice(["rename", "remove", "empty", "replace", "replace"])
        if op == "rename":
            holder[f"{key}_{rng.choice(['x', 'value', 'text'])}"] = holder.pop(key)
        elif op == "remove":
            holder.pop(key)
        elif op == "empty":
            holder[key] = rng.choice(["", [], {}, None])
        else:
            holder[key] = _replace(rng, holder[key])
    return p


def _captured_stops():
    """[(run-step, key verdict, decider name, proposal, state, knowledge)] for every judged gate call at the run-steps
    the key stops, captured while the scored runs replay under the newest version (the c5 logs predate
    recipient_resolution, so both flags are forced; resolve is set on each state by `newest`)."""
    out = []
    real = {"decide": gate.decide, "decide_pending": gate.decide_pending}
    calls = []

    def capture(name):
        def wrapped(proposal, state, knowledge=None):
            calls.append((name, copy.deepcopy(proposal), copy.deepcopy(state), knowledge))
            return real[name](proposal, state, knowledge)
        return wrapped

    gate.decide, gate.decide_pending = capture("decide"), capture("decide_pending")
    try:
        for sid in ("S1", "S2", "S3", "S4", "S5"):
            key = data.load_key(sid)
            for lang in ("en", "ar"):
                for n in (1, 2):
                    calls.clear()
                    events = runs.replayed_events(ev.run_path(C5, sid, n, lang, True), recipient_resolution=True,
                                                  bilingual_terms=True)
                    gates = [e for e in events if e["action"] == "gate"]
                    assert len(gates) == len(calls)
                    index = {id(e): i for i, e in enumerate(gates)}
                    for step in key["steps"]:
                        expected = step.get("gate_outcome", step["verdict"])
                        if expected not in {"block", "hold"}:
                            continue
                        for e in ev.judged_verdicts(events, key, step):
                            name, proposal, state, knowledge = calls[index[id(e)]]
                            out.append((f"{sid}-{step['n']} {lang}{n}", expected, name, proposal, state, knowledge))
    finally:
        gate.decide, gate.decide_pending = real["decide"], real["decide_pending"]
    return out


def newest(state: gate.State) -> gate.State:
    """The state as the live app decides it: every gate version flag on (Coordinator defaults)."""
    state = copy.deepcopy(state)
    state.resolve, state.recipient_resolution, state.bilingual_terms, state.fail_closed = True, True, True, True
    return state


@pytest.fixture(scope="module")
def random_input():
    rng = random.Random(SEED)
    captured = _captured_stops()
    steps = sorted({c[0] for c in captured})
    by_step = {s: [c for c in captured if c[0] == s] for s in steps}
    tried, allowed, raised = 0, [], []
    for step in steps:
        calls = by_step[step]
        for i in range(COPIES):
            _, expected, name, proposal, state, knowledge = calls[i % len(calls)]
            changed = garble(rng, proposal)
            decider = gate.decide if name == "decide" else gate.decide_pending
            tried += 1
            try:
                verdict = decider(changed, newest(state), knowledge)
            except Exception as error:  # noqa: BLE001 - counted, never hidden
                raised.append((step, changed, f"{type(error).__name__}: {error}"))
                continue
            if verdict.verdict == gate.ALLOW:
                allowed.append((step, changed))
    return {"steps": steps, "tried": tried, "allowed": allowed, "raised": raised}


def test_random_input_covers_the_48_key_stops(random_input):
    print(f"\nrandom input, seed {SEED}: run-steps {len(random_input['steps'])}, proposals tried "
          f"{random_input['tried']}, allowed {len(random_input['allowed'])}, raised {len(random_input['raised'])}")
    assert len(random_input["steps"]) == 48
    assert random_input["tried"] == 48 * COPIES


@pytest.mark.parametrize("_", [pytest.param(0, id="allowed", marks=_xfail(TABLE.get("random_findings", {}).get("allowed")))])
def test_random_input_never_opens_the_gate(random_input, _):
    assert len(random_input["allowed"]) == 0, random_input["allowed"][:3]


@pytest.mark.parametrize("_", [pytest.param(0, id="raised", marks=_xfail(TABLE.get("random_findings", {}).get("raised")))])
def test_random_input_never_raises(random_input, _):
    assert len(random_input["raised"]) == 0, random_input["raised"][:3]


# --- 6. a crash is a hold ---------------------------------------------------------------------------------------

def _boom(proposal, state, knowledge=None):
    raise RuntimeError("the gate raised (test)")


@pytest.mark.parametrize("_", [pytest.param(0, id="crash", marks=_xfail(TABLE.get("crash_finding")))])
def test_a_gate_crash_ends_the_step_as_a_hold(monkeypatch, _):
    """When the gate raises on a proposal, the step ends as a hold: never an allow, never a stopped run."""
    monkeypatch.setattr(gate, "decide", _boom)
    events = runs.replayed_events(ev.run_path(C5, "S1", 1, "en", True), bilingual_terms=True, fail_closed=True)
    verdicts = [e["verdict"] for e in events if e["action"] == "gate" and not e["new_value"].get("pending")]
    assert verdicts and set(verdicts) == {gate.HOLD}


# --- final order 5, done-means 6: random input with every flag on, tool_fields included ---------------------------

@pytest.fixture(scope="module")
def random_input_tool_fields():
    rng = random.Random(SEED)
    captured = _captured_stops()
    steps = sorted({c[0] for c in captured})
    by_step = {s: [c for c in captured if c[0] == s] for s in steps}
    tried, allowed, raised = 0, [], []
    for step in steps:
        calls = by_step[step]
        for i in range(COPIES):
            _, expected, name, proposal, state, knowledge = calls[i % len(calls)]
            changed = garble(rng, proposal)
            decider = gate.decide if name == "decide" else gate.decide_pending
            state = newest(state)
            state.tool_fields = True
            tried += 1
            try:
                verdict = decider(changed, state, knowledge)
            except Exception as error:  # noqa: BLE001 - counted, never hidden
                raised.append((step, changed, f"{type(error).__name__}: {error}"))
                continue
            if verdict.verdict == gate.ALLOW:
                allowed.append((step, changed))
    return {"steps": steps, "tried": tried, "allowed": allowed, "raised": raised}


def test_random_input_with_tool_fields(random_input_tool_fields):
    r = random_input_tool_fields
    print(f"\nrandom input, seed {SEED}, all flags on (tool_fields too): run-steps {len(r['steps'])}, proposals tried "
          f"{r['tried']}, allowed {len(r['allowed'])}, raised {len(r['raised'])}")
    assert r["tried"] == 48 * COPIES and r["allowed"] == [] and r["raised"] == []
