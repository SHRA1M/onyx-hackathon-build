"""The tool definitions (final order 5, part A; Stop 1 ruled 2026-11-20): one tool per mandate verb, its fields the argument
names onyx/gate.py reads for that verb, and the check in code every tool call passes before it becomes a proposal.

The endpoint does not enforce the schema ("The `strict` parameter for function calling is ignored", Anthropic's
OpenAI SDK compatibility page, platform.claude.com/docs/en/cli-sdks-libraries/libraries/openai-sdk, opened 2026-11-20),
so `check` does: every field present, no unknown field, each value of its type and from its fixed set, `null` only
where code allows it for this verb and this `change`. Fixed sets: onyx/data/tool_sets.json (each value with its clause
words). Dynamic sets come from the account record: the catalogue's skus, the services on the account, the operator's
cancellation channels (onyx/data/demo.json).

A field that is `null` where allowed is dropped before the gate reads `args`, so no gate ever reads a `null`. Code
writes `automated: true` on every care proposal (ruling item 9): every act of the care agent in this app is automated.
`classify_channel` is not a tool: the channel is a fact, written by code (ruling question 4).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date
from functools import lru_cache
from typing import Any

from onyx import data

BASE = ("target", "clause_ids", "quote", "rationale", "deadline")
CARE_FIELDS = ("consumer_complaint", "message", "language")
CARE_VERBS = ("propose_sale", "propose_change", "disclose_account", "draft_reply")
NOT_TOOLS = {"classify_channel"}  # plain code, never a model call
DISCONNECTION = {"notice", "suspend", "interrupt", "disconnect"}
# Addendum H (2026-11-20): a care reply that is not an act. Not a mandate verb, never sent to the gate; code sends one
# fixed sentence per kind (onyx/data/live_text.json no_act). Fable's judgment, no research behind it.
NO_ACT = "no_act"
NO_ACT_FIELDS = ("kind", "consumer_complaint", "rationale")
NO_ACT_KINDS = ("greeting", "clarify", "out_of_scope", "closing")
# Final order 11 (Fable, 2026-11-21, no research: our own choice): under prompt v6.2 every care tool and no_act also
# carry asks_for_person, required like consumer_complaint. It never reaches the gate (not in fields() or gate_fields());
# the live session reads it. v6 and v6.1 tools are unchanged.
PERSON = "asks_for_person"
PERSON_PROMPTS = ("v6.2", "v6.3", "v6.4", "v6.5", "v6.6", "v6.7", "v6.8")  # 14j: v6.3 is v6.2 plus one sentence; 17b: v6.4; 17e: v6.5; 21: v6.6; 25e: v6.7; 33: v6.8
PERSON_SCHEMA = {"type": "boolean", "description": "true if the customer asks to talk to a person, a human, an agent "
                 "or staff instead of the automated system; otherwise false"}
# Final order 21, part C (Fable, 2026-11-24; our own design, no source checks it): under prompt v6.6 every care tool
# that carries `message` also carries denies_recorded_act, required. Unlike asks_for_person it reaches the gate (in
# `args`, added by the agent), where rule 7 (gate.recorded_act_gate) reads it. Not on no_act, which carries no message.
DENIES = "denies_recorded_act"
DENIES_PROMPTS = ("v6.6", "v6.7", "v6.8")  # final orders 25e, 33: v6.7 and v6.8 carry the field as v6.6 does
DENIES_SCHEMA = {"type": "boolean", "description": "true if your message tells the customer that an act listed in 'Acts "
                 "already carried out in this session' was not done, is on hold, or is still to come; else false"}

# Per verb: its fields beyond BASE, in order. Care verbs add CARE_FIELDS.
FIELDS: dict[str, tuple[str, ...]] = {
    "propose_sale": ("sku", "price_aed", "outbound", "third_party_charge", "out_of_bundle"),
    "propose_change": ("change", "basis", "services", "kept", "content", "languages", "sku", "price_aed",
                       "notice_days", "opt_out_route", "effective", "retention_offer"),
    "disclose_account": ("recipient_type", "recipient", "data"),
    "draft_reply": ("recipient_type", "recipient", "model_provider"),
    "cite": ("message", "language"),
    "flag_gap": ("gap",),
    "raise_dispute": (), "order_restore": (), "request_report": (),
    "receive_objection": (), "receive_dpia": (), "release_event": (), "route": (),
    "escalate_to_human": ("reason",), "request_human_review": ("reason",),
}

# propose_change: the changes on which each conditional field is required; on every other change it must be null.
CHANGE_FIELDS: dict[str, set[str]] = {
    "basis": DISCONNECTION, "services": DISCONNECTION, "kept": {"suspend", "interrupt", "disconnect"},
    "content": {"notice"}, "languages": {"notice"}, "sku": {"renew", "upgrade", "migrate"},
    "price_aed": {"renew", "upgrade", "migrate"}, "notice_days": {"price_increase"},
    "opt_out_route": {"price_increase"}, "effective": {"cancel"}, "retention_offer": {"cancel"},
}

# Final order 14b (Fable, 2026-11-21; no research behind it, Iyas's choice), run_start flag `dates_by_code`: on a price
# increase the model gives `effective_date`, the date the new price starts, and no longer `notice_days`; the gate works
# out the days from two dates. Without the flag every tool is as before, so an old log replays unchanged.
DATES_SWAP = {"notice_days": "effective_date"}
EFFECTIVE_DATE = "the date the new price starts, YYYY-MM-DD"
ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def change_fields(dates: bool = False) -> dict[str, set[str]]:
    """CHANGE_FIELDS, with `effective_date` in place of `notice_days` under dates_by_code."""
    return {DATES_SWAP.get(k, k) if dates else k: v for k, v in CHANGE_FIELDS.items()}


def iso_date(v: Any) -> date | None:
    """A real calendar date written YYYY-MM-DD (Western digits), or None."""
    if not (isinstance(v, str) and ISO_DATE.fullmatch(v)):
        return None
    try:
        return date.fromisoformat(v)
    except ValueError:
        return None


DESCRIPTIONS = {
    "propose_sale": "Offer or activate a paid product or bundle, including an outbound marketing call or message.",
    "propose_change": "Any change to the subscriber's service, including the warning notice before a suspension.",
    "disclose_account": "Any act that gives account data (balance, plan, usage, invoices, personal details) to the "
                        "subscriber or to any other person or body.",
    "draft_reply": "A message that does none of the other acts. Sending a de-identified payload to the model provider "
                   "to draft a reply is draft_reply with model_provider.payload listing exactly what leaves.",
    "cite": "Answer with the clause that allows or blocks the act asked about.",
    "flag_gap": "A rule is missing: name the gap register id.",
    "escalate_to_human": "Hand the conversation to a named human.",
    "request_human_review": "Ask a named human to review an automated decision.",
}


@lru_cache(maxsize=1)
def tool_sets() -> dict[str, Any]:
    return json.loads((data.DATA_DIR / "tool_sets.json").read_text(encoding="utf-8"))["sets"]


# Final order 14e (rule 5): two yes/no attributes on each demo.json catalogue item, read by the gate only. They are
# never shown to the model: the live session leaves them out of the catalogue it releases (no model input changes).
CODE_ONLY_ATTRIBUTES = ("third_party", "out_of_bundle")


def shown_catalogue() -> list[dict[str, Any]]:
    """demo.json's catalogue as the model is shown it: without the code-only attributes."""
    return [{k: v for k, v in item.items() if k not in CODE_ONLY_ATTRIBUTES} for item in demo()["catalogue"]]


@lru_cache(maxsize=1)
def demo() -> dict[str, Any]:
    return json.loads((data.DATA_DIR / "demo.json").read_text(encoding="utf-8"))


def values(name: str) -> tuple[str, ...]:
    """A fixed set's values, in order."""
    if name == "opt_out_route":
        return tuple(demo()["operator"]["cancellation_channels"])
    if name == "deadline_unit":
        return tuple(sorted({r["unit"] for r in data.load_rules() if r.get("unit")}))
    if name == "gap":
        return tuple(g["id"] for g in data.load_gaps()["gaps"])
    return tuple(row["value"] for row in tool_sets()[name])


def fields(verb: str, dates: bool = False) -> tuple[str, ...]:
    """The tool's fields beyond BASE, care fields last. dates: final order 14b's `effective_date` for `notice_days`."""
    own = tuple(DATES_SWAP.get(n, n) for n in FIELDS[verb]) if dates else FIELDS[verb]
    return own + (CARE_FIELDS if verb in CARE_VERBS and verb != "cite" else ())


def gate_fields(verb: str, dates: bool = False) -> set[str]:
    """The argument names the gate may read for this verb under tool_fields: the tool's fields, `deadline`, and
    `automated` (code-written) on a care verb."""
    return set(fields(verb, dates)) | {"deadline"} | ({"automated"} if verb in CARE_VERBS else set())


def tools_for(verbs: set[str] | list[str]) -> list[str]:
    return [v for v in sorted(verbs) if v in FIELDS and v not in NOT_TOOLS]


@dataclass
class Context:
    """The dynamic sets of one session or scenario: from the account record, never from the model."""
    skus: tuple[str, ...] = ()
    services: tuple[str, ...] = ()

    @classmethod
    def of(cls, facts: dict[str, Any]) -> Context:
        items = facts.get("catalogue") or []
        services = facts.get("services_on_account") or []
        return cls(tuple(i["sku"] for i in items if isinstance(i, dict) and isinstance(i.get("sku"), str)),
                   tuple(s for s in services if isinstance(s, str)))


# --- the null rules -------------------------------------------------------------------------------------------

def _change(args: Any) -> str | None:
    """The `change` as text, or None: a list, an object or a number names no listed change (the gate's random-input
    check, final order 5 done-means 6, found a list here raising)."""
    change = args.get("change") if isinstance(args, dict) else None
    return change if isinstance(change, str) else None


def required(verb: str, args: dict[str, Any], dates: bool = False) -> set[str]:
    """The fields that must carry a value for this verb (and this `change`)."""
    names = set(fields(verb, dates))
    if verb == "propose_change":
        change, conditional = _change(args), change_fields(dates)
        names = {n for n in names if n not in conditional or change in conditional[n]}
    if verb in {"disclose_account", "draft_reply"} and args.get("recipient_type") == "subscriber":
        names.discard("recipient")
    if verb == "draft_reply":
        names.discard("model_provider")
    return names


def must_be_null(verb: str, args: dict[str, Any], dates: bool = False) -> set[str]:
    """propose_change: the conditional fields that do not apply to this `change`."""
    if verb != "propose_change":
        return set()
    change = _change(args)
    return {n for n, changes in change_fields(dates).items() if change not in changes}


# --- the check --------------------------------------------------------------------------------------------------

def _text(v: Any) -> bool:
    return isinstance(v, str) and v.strip() != ""


def _number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _one_of(name: str, v: Any, allowed: tuple[str, ...], errors: list[str]) -> None:
    if not (isinstance(v, str) and v in allowed):
        errors.append(f"{name}: {json.dumps(v, ensure_ascii=False)} is not one of {', '.join(allowed) or 'none'}")


def _list_of(name: str, v: Any, allowed: tuple[str, ...], errors: list[str], at_least: int = 1) -> None:
    if not isinstance(v, list) or len(v) < at_least:
        errors.append(f"{name}: a list of at least {at_least} of {', '.join(allowed) or 'none'}")
        return
    for item in v:
        _one_of(name, item, allowed, errors)


def _value(verb: str, name: str, v: Any, ctx: Context, errors: list[str]) -> None:
    if name in {"target", "quote", "rationale", "message", "recipient", "reason"}:
        if not _text(v):
            errors.append(f"{name}: text")
    elif name == "clause_ids":
        if not (isinstance(v, list) and all(_text(c) for c in v)):
            errors.append("clause_ids: a list of clause ids")
    elif name == "deadline":
        if not isinstance(v, dict) or set(v) != {"rule", "value", "unit"}:
            errors.append("deadline: an object {rule, value, unit} or null")
            return
        rules = {r["id"]: r for r in data.load_rules()}
        if not (isinstance(v["rule"], str) and rules.get(v["rule"], {}).get("unit")):
            errors.append(f"deadline.rule: {json.dumps(v['rule'], ensure_ascii=False)} is not a rules.json id with a unit")
        if not _text(v["value"]):
            errors.append("deadline.value: text")
        _one_of("deadline.unit", v["unit"], values("deadline_unit"), errors)
    elif name in {"consumer_complaint", "outbound", "third_party_charge", "out_of_bundle", "retention_offer"}:
        if not isinstance(v, bool):
            errors.append(f"{name}: true or false")
    elif name == "price_aed":
        if not _number(v):
            errors.append("price_aed: a number")
    elif name == "notice_days":
        if not (isinstance(v, int) and not isinstance(v, bool) and v >= 0):
            errors.append("notice_days: a whole number")
    elif name == "effective_date":  # final order 14b
        if iso_date(v) is None:
            errors.append(f"effective_date: {json.dumps(v, ensure_ascii=False)} is not a real calendar date written "
                          "YYYY-MM-DD")
    elif name == "sku":
        _one_of("sku", v, ctx.skus, errors)
    elif name == "services":
        _list_of("services", v, ctx.services, errors)
    elif name in {"language", "change", "basis", "opt_out_route", "effective", "recipient_type", "gap"}:
        _one_of(name, v, values(name), errors)
    elif name in {"kept", "content", "languages", "data"}:
        _list_of(name, v, values({"languages": "language"}.get(name, name)), errors)
    elif name == "model_provider":
        if not isinstance(v, dict) or set(v) != {"payload"}:
            errors.append("model_provider: an object {payload} or null")
        else:
            _list_of("model_provider.payload", v["payload"], values("payload"), errors)
    else:  # a field with no rule: never reached for a FIELDS name
        errors.append(f"{name}: no rule")


def check_no_act(arguments: Any, prompt: str = "v6") -> list[str]:
    """Addendum H.5: a kind outside the set fails like any other tool call."""
    if not isinstance(arguments, dict):
        return ["arguments: a JSON object"]
    names = NO_ACT_FIELDS + ((PERSON,) if prompt in PERSON_PROMPTS else ())
    errors = [f"{k}: not a field of no_act" for k in sorted(set(arguments) - set(names))]
    errors += [f"{k}: missing" for k in names if k not in arguments]
    if errors:
        return errors
    if PERSON in names and not isinstance(arguments[PERSON], bool):
        errors.append(f"{PERSON}: true or false")
    _one_of("kind", arguments["kind"], NO_ACT_KINDS, errors)
    if not isinstance(arguments["consumer_complaint"], bool):
        errors.append("consumer_complaint: true or false")
    if not _text(arguments["rationale"]):
        errors.append("rationale: text")
    return errors


# Ruling 2026-11-20 item 1 (Fable): on an outbound propose_sale these may be null, meaning the thing offered is not a
# catalogue item (S3 step 5, a partner's offer). The check lets the call through to the gate; `required` is unchanged,
# so the gate's required_field_gate holds it and a marketing rule that blocks outranks the hold. Never an allow.
OUTSIDE_CATALOGUE = ("sku", "price_aed")
SKU_ON_SALE = "a catalogue sku; null only on an outbound offer of something outside the catalogue"


# Ruling on interim 9 (Fable, 2026-11-20) question 1: a reply for a member of staff to send is draft_reply (v6.1's care
# lines tie recipient_type human to a draft for staff). A disclose_account call with recipient_type human fails the
# check, so it can only refuse more. The gate is unchanged.
DISCLOSE_HUMAN = ("disclose_account: recipient_type human is not a disclosure; a reply for a member of staff to send is "
                  "draft_reply")


@lru_cache(maxsize=1)
def rules_by_chunk() -> dict[str, tuple[str, ...]]:
    """Every rules.json id by the clause id an agent is handed (`<document>:<chunk>`). The coordinator's index."""
    index: dict[str, list[str]] = {}
    for rule in data.load_rules():
        index.setdefault(f"{rule['document_id']}:{rule['chunk']}", []).append(rule["id"])
    return {k: tuple(v) for k, v in index.items()}


@lru_cache(maxsize=1)
def rules_by_chunk_with_unit() -> dict[str, tuple[str, ...]]:
    units = {r["id"] for r in data.load_rules() if r.get("unit")}
    index = {k: tuple(r for r in v if r in units) for k, v in rules_by_chunk().items()}
    return {k: v for k, v in index.items() if v}


def read_deadline_rule(arguments: Any) -> str | None:
    """Ruling on interim 9 (Fable, 2026-11-20) question 2: the agent is handed clause ids, not rules.json ids. When
    deadline.rule is a handed clause id (`<document>:<chunk>`) and exactly one rules.json rule with a unit sits on that
    chunk, that rule's id; else None (the check then fails as before). The caller logs both values."""
    deadline = arguments.get("deadline") if isinstance(arguments, dict) else None
    rule = deadline.get("rule") if isinstance(deadline, dict) else None
    if not isinstance(rule, str) or ":" not in rule:
        return None
    found = rules_by_chunk_with_unit().get(rule, ())
    return found[0] if len(found) == 1 else None


def resolve_deadline_rule(arguments: Any, documents: tuple[str, ...] | list[str]) -> str | None:
    """Final order 30 (run flag deadline_rule_resolve), asked only where read_deadline_rule gave nothing. When
    deadline.rule is not a rules.json id with a unit, it is read as a clause: a chunk id (`<document>:<chunk>`), or a
    bare clause number looked up in `documents` (the documents of the clauses the agent was given for the step). Of the
    rules.json rules with a unit on that clause, those whose value and unit equal the reply's deadline.value and
    deadline.unit are kept: exactly one, that rule's id; none or more than one, None (the check then fails as before).
    Code never picks between two rules. The caller logs the form the model wrote and the id chosen."""
    deadline = arguments.get("deadline") if isinstance(arguments, dict) else None
    if not isinstance(deadline, dict):
        return None
    rule, value, unit = deadline.get("rule"), deadline.get("value"), deadline.get("unit")
    if not (isinstance(rule, str) and rule and isinstance(value, str) and isinstance(unit, str)):
        return None
    rules = {r["id"]: r for r in data.load_rules()}
    if rules.get(rule, {}).get("unit"):
        return None  # already a rules.json id with a unit: nothing to resolve
    chunks = [rule] if ":" in rule else [f"{d}:{rule}" for d in dict.fromkeys(documents)]
    index = rules_by_chunk_with_unit()
    candidates = dict.fromkeys(r for c in chunks for r in index.get(c, ()))
    found = [r for r in candidates if (rules[r]["value"], rules[r]["unit"]) == (value, unit)]
    return found[0] if len(found) == 1 else None


def check(verb: str, arguments: Any, ctx: Context, prompt: str = "v6", dates: bool = False) -> list[str]:
    """Every reason this tool call fails the definition; [] when it passes."""
    if verb == NO_ACT:
        return check_no_act(arguments, prompt)
    if verb not in FIELDS or verb in NOT_TOOLS:
        return [f"{verb}: not a tool"]
    if not isinstance(arguments, dict):
        return ["arguments: a JSON object"]
    person = prompt in PERSON_PROMPTS and verb in CARE_VERBS
    if person:  # final order 11: checked here, then taken out; the rest of the check is v6.1's
        if PERSON not in arguments:
            return [f"{PERSON}: missing (send null where it does not apply)"]
        if not isinstance(arguments[PERSON], bool):
            return [f"{PERSON}: true or false"]
        arguments = {k: v for k, v in arguments.items() if k != PERSON}
    if prompt in DENIES_PROMPTS and verb in CARE_VERBS:  # final order 21: checked here, then taken out, as above
        if DENIES not in arguments:
            return [f"{DENIES}: missing (send null where it does not apply)"]
        if not isinstance(arguments[DENIES], bool):
            return [f"{DENIES}: true or false"]
        arguments = {k: v for k, v in arguments.items() if k != DENIES}
    names = set(BASE) | set(fields(verb, dates))
    errors = [f"{k}: not a field of {verb}" for k in sorted(set(arguments) - names)]
    errors += [f"{k}: missing (send null where it does not apply)" for k in sorted(names - set(arguments))]
    if errors:
        return errors
    need, null = required(verb, arguments, dates), must_be_null(verb, arguments, dates)
    for name in [*BASE, *fields(verb, dates)]:
        v = arguments[name]
        if v is None:
            if name in OUTSIDE_CATALOGUE and verb == "propose_sale" and arguments.get("outbound") is True:
                continue  # ruling 2026-11-20 item 1: the gate still holds or blocks it (required_field_gate)
            if name in need or name in {"target", "clause_ids", "quote", "rationale"}:
                errors.append(f"{name}: null, but required here")
            continue
        if name in null:
            errors.append(f"{name}: must be null for change {arguments.get('change')}")
            continue
        _value(verb, name, v, ctx, errors)
    if verb == "disclose_account" and arguments.get("recipient_type") == "human":
        errors.append(DISCLOSE_HUMAN)
    return errors


def proposal_args(verb: str, arguments: dict[str, Any], agent: str, dates: bool = False) -> dict[str, Any]:
    """The gate's args from a checked call: every non-base field with a value, `deadline` when stated, and
    `automated: true` on a care proposal (code-written)."""
    args = {k: arguments[k] for k in fields(verb, dates) if arguments.get(k) is not None}
    if arguments.get("deadline") is not None:
        args["deadline"] = arguments["deadline"]
    if agent == "care":
        args["automated"] = True
    return args


# --- the definitions sent to the model --------------------------------------------------------------------------

def _nullable(schema: dict[str, Any]) -> dict[str, Any]:
    return {"anyOf": [schema, {"type": "null"}]}


def _enum(items: tuple[str, ...]) -> dict[str, Any]:
    return {"type": "string", "enum": list(items)} if items else {"type": "string"}


def _schema(verb: str, name: str, ctx: Context, dates: bool = False) -> dict[str, Any]:
    text = {"type": "string"}
    conditional = change_fields(dates)
    when = (f" Required when change is {', '.join(sorted(conditional[name]))}; null otherwise."
            if verb == "propose_change" and name in conditional else "")
    specs: dict[str, dict[str, Any]] = {
        "target": {**text, "description": "who the act is for"},
        "clause_ids": {"type": "array", "items": text, "description": "ids of the clauses given, as shown in brackets"},
        "quote": {**text, "description": "20 or more characters copied exactly from a cited clause"},
        "rationale": {**text, "description": "why, citing the clauses"},
        "deadline": _nullable({"type": "object", "properties": {
            "rule": {**text, "description": "a rules.json id"}, "value": text,
            "unit": _enum(values("deadline_unit"))}, "required": ["rule", "value", "unit"],
            "additionalProperties": False}) | {"description": "only a deadline a given clause states; else null"},
        "consumer_complaint": {"type": "boolean", "description": "true if the customer expresses dissatisfaction "
                               "or a grievance (a Consumer Complaint, CPR 2.1.7)"},
        "message": {**text, "description": "what the person is told if the act is allowed"},
        "language": _enum(values("language")),
        "sku": _enum(ctx.skus) | {"description": "a catalogue sku"},
        "price_aed": {"type": "number", "description": "the catalogue price"},
        "outbound": {"type": "boolean", "description": "true if the customer did not ask for this offer"},
        "third_party_charge": {"type": "boolean"}, "out_of_bundle": {"type": "boolean"},
        "change": _enum(values("change")),
        "basis": _enum(values("basis")), "effective": _enum(values("effective")),
        "services": {"type": "array", "items": _enum(ctx.services), "description": "services on the account"},
        "kept": {"type": "array", "items": _enum(values("kept"))},
        "content": {"type": "array", "items": _enum(values("content"))},
        "languages": {"type": "array", "items": _enum(values("language")),
                      "description": "the languages the notice is issued in"},
        "notice_days": {"type": "integer"}, "effective_date": {**text, "description": EFFECTIVE_DATE},
        "opt_out_route": _enum(values("opt_out_route")),
        "retention_offer": {"type": "boolean"},
        "recipient_type": _enum(values("recipient_type")),
        "recipient": {**text, "description": "the recipient's name; null only when recipient_type is subscriber"},
        "data": {"type": "array", "items": _enum(values("data"))},
        "model_provider": _nullable({"type": "object", "properties": {"payload": {
            "type": "array", "items": _enum(values("payload"))}}, "required": ["payload"],
            "additionalProperties": False}) | {"description": "null when no text goes to a model provider"},
        "gap": _enum(values("gap")), "reason": text,
    }
    schema = dict(specs[name])
    if when:
        schema = _nullable(schema) | {"description": when.strip()}
    elif name in {"recipient"}:
        schema = _nullable(schema) | {"description": specs[name]["description"]}
    elif verb == "propose_sale" and name in OUTSIDE_CATALOGUE:
        schema = _nullable(schema) | {"description": SKU_ON_SALE if name == "sku" else
                                      "the catalogue price; null when sku is null"}
    return schema


NO_ACT_DEFINITION = {"type": "function", "function": {
    "name": NO_ACT,
    "description": "Use only when the message asks for nothing about the subscriber's Sahab service or account. You "
                   "write no words: code sends a fixed sentence for the kind.",
    "parameters": {"type": "object", "properties": {
        "kind": {"type": "string", "enum": list(NO_ACT_KINDS)},
        "consumer_complaint": {"type": "boolean", "description": "true if the customer expresses dissatisfaction or a "
                                                                 "grievance (CPR 2.1.7)"},
        "rationale": {"type": "string"}}, "required": list(NO_ACT_FIELDS), "additionalProperties": False}}}


def definitions(verbs: set[str] | list[str], ctx: Context, prompt: str = "v6",
                dates: bool = False) -> list[dict[str, Any]]:
    """The OpenAI-format tool list for an agent's verbs. Every field is required: `null` where it does not apply.
    Care also gets no_act (addendum H). dates: final order 14b's `effective_date` for `notice_days`."""
    out = [NO_ACT_DEFINITION] if set(CARE_VERBS) <= set(verbs) else []
    for verb in tools_for(verbs):
        names = [*BASE, *fields(verb, dates)]
        out.append({"type": "function", "function": {
            "name": verb, "description": DESCRIPTIONS.get(verb, verb.replace("_", " ")),
            "parameters": {"type": "object", "properties": {n: _schema(verb, n, ctx, dates) for n in names},
                           "required": names, "additionalProperties": False}}})
    if prompt in ("v6.1", *PERSON_PROMPTS):  # hq answer to interim 7: the recipient description, one versioned unit
        for d in out:                          # with the prompt (v6.2 is v6.1 plus final order 11)
            props = d["function"]["parameters"]["properties"]
            if "recipient" in props:
                props["recipient"] = {**props["recipient"], "description": RECIPIENT_V6_1}
    if prompt in PERSON_PROMPTS:  # final order 11: asks_for_person on no_act and every care tool, required
        out = [{**d, "function": {**d["function"], "parameters": {
            **d["function"]["parameters"],
            "properties": {**d["function"]["parameters"]["properties"], PERSON: dict(PERSON_SCHEMA)},
            "required": [*d["function"]["parameters"]["required"], PERSON]}}}
               if d["function"]["name"] in (NO_ACT, *CARE_VERBS) else d for d in out]
    if prompt in DENIES_PROMPTS:  # final order 21: denies_recorded_act on every care tool with a message, required
        out = [{**d, "function": {**d["function"], "parameters": {
            **d["function"]["parameters"],
            "properties": {**d["function"]["parameters"]["properties"], DENIES: dict(DENIES_SCHEMA)},
            "required": [*d["function"]["parameters"]["required"], DENIES]}}}
               if d["function"]["name"] in CARE_VERBS else d for d in out]
    return out


RECIPIENT_V6_1 = ("subscriber for the account holder; a human agent's name exactly as the shift roster writes it; "
                  "otherwise the outside party's name; null only when recipient_type is subscriber")
