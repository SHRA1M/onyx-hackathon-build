"""The coordinator (order Task 7; Y.3172 D node): releases a scenario's steps in stages, one agent per step, runs
the agent, passes every proposal to the gate, and appends each act to the run's hash-chained log.

Staged release: each agent has an inbox and sees only the steps released to it, in the run's language. The
subscriber's record (subscriber, account, catalogue) goes only to the agents that serve the subscriber (care, and
the data office, which receives the subscriber's objections and review requests); the adviser and the TDRA get the
step alone. The gate, the P node, reads the whole case: State.facts is the record plus every step's facts so far.

Abstention: when the adviser's model puts INSUFFICIENT_EVIDENCE first, proposes nothing, or every proposal fails
the gate on evidence, the adviser answers INSUFFICIENT_EVIDENCE and lists the clauses searched, each with what it
says (its rules.json quote): the clauses it retrieved for the question and every clause the gate has cited in
this case so far. A live inject (`run S2 --inject "<text>"`) that ends in abstention writes a row to
gaps/candidates.jsonl (order review focus 4).

Pending proposal (addendum 29): an abstention step may carry the action its question is about. After the abstention
is on the record, the coordinator submits that proposal to the gate in the same step, as the proposing agent's
(gate.decide_pending: deny by default gives hold, a gate rule that blocks gives block), and logs the verdict under
that agent. A named human's override attempt in the step's facts goes to gate.override: a hold can be released, a
block cannot, and the refusal is logged with the name (addendum 17).

Model down (order Task 29 Part A): when the model call raises what OpenAICompatibleModel raises after its last attempt,
the step's agent logs `model_unavailable` (error class, attempts, elapsed, the step) and the coordinator authors a
plain-code `escalate_to_human` proposal to the named human the case's facts name (complaint step: CPR 26.7.2 and
licence 9.1, with 26.7.2's words). It goes to the gate as a pending proposal (addendum 29), so deny by default or the
complaint gate decides, and the run continues with the next step. No model takes part in that step.

The adviser reads everything (final order 9, run flag adviser_reads_all, only with tool_fields): at each adviser model
turn, plain code shows the adviser everything before that step in this session. In a scenario run, lines built from
this run's own log (history_lines): each earlier step, each proposal with its verdict, the channel classification, an
abstention with its gaps; no facts, no clause text. In a live chat, the chat's messages (already masked), up to 200.
The lines go on the adviser's release_event (`seen`, and `seen_hidden` for messages not shown), so a replay rebuilds the
same prompt. It is the one named exception to staged release; every other agent's input is unchanged.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any

from onyx import audit, data, gate, identifiers, sweep, terms, tools
from onyx.agents import AGENTS, Adviser
from onyx.agents.base import ACTS_PROMPTS, INSUFFICIENT_EVIDENCE, PROMPT_V7, AgentOutput, Proposal, Retriever
from onyx.model import UNAVAILABLE, Model, attempts_made

RECORD_FIELDS = ("subscriber", "account", "catalogue")
SERVES_SUBSCRIBER = {"care", "data_office"}
QUESTION_KINDS = {"question", "inject"}
GAPS_DIR = Path("gaps")
NO_NAMED_HUMAN = "a named trained human (licence 9.1)"
HANDOVER_RULES = ("cpr-26-7-2", "licence-9-1")  # the complaint gate's hand-over clauses
DEFAULT_CHANNEL = "app_chat"
ADVISER_CONVERSATION_CAP = 200  # final order 9, B.2: chat messages shown to the adviser; care keeps its 20
READS_ALL_REASON = ("released to adviser only (staged release); under adviser_reads_all the adviser is also shown "
                    "everything before this step in this session (final order 9): the one named exception to staged "
                    "release")
# Final order 14k (flag notice_reask): the one line code adds when it asks care again for a notice the notice check
# stopped only for its text against the record. Word for word from the order; the reasons are the check's own words.
REASK_LINE = ("The notice you wrote was stopped by the check for these reasons: {reasons}. Write the notice again. "
              "Copy every date and every amount digit for digit from the facts. Change nothing else.")
REASK_SUFFIX = "-reask"  # the second try's request id: <inject>-<agent>-reask (its tool-check retry adds -retry)
# The notice check's (gate.notice_gate) reasons that are "text against the record", as gate.py writes them. Each value
# slot holds only what code wrote or read as digits (a file key, an ISO date, digits and - / . or , between them), so a
# reason holding any other word, the model's or the subscriber's, never matches and is never sent.
TEXT_REASONS = (
    re.compile(r"the warning states [0-9]+[-/.][0-9]+[-/.][0-9]+; no such date is on file"),
    re.compile(r"the warning's text does not state [A-Za-z0-9_.]+ [0-9]{4}-[0-9]{2}-[0-9]{2} \(22\.2\)"),
    re.compile(r"the warning states AED [0-9]+(?:[.,][0-9]+)*; the amount on file is "
               r"(?:none|AED [0-9.]+(?:, AED [0-9.]+)*)"),
)


def reask_line(reasons: list[str]) -> str:
    """REASK_LINE with the stopping reasons, word for word, joined by "; "."""
    return REASK_LINE.format(reasons="; ".join(reasons))


def is_text_reason(text: str) -> bool:
    """A "text against the record" reason of the notice check: a stated date or amount not on file, or a date on file
    not stated."""
    return any(pattern.fullmatch(text) for pattern in TEXT_REASONS)


# Final order 17a (flag message_reask): the one line code adds when it asks care again for a message the message check
# (gate.message_gate) stopped only for its wording, by rule 2 or rule 5. Word for word from the order.
MESSAGE_REASK_LINE = ("The message you wrote was stopped by the check for these reasons: {reasons}. Write it again and "
                      "leave out what the reasons name. Do not put another figure in its place. Change nothing else.")
# The message check's rule 2 and rule 5 reasons, as gate.py writes them. Rule 2 is a constant. Rule 5's value slot holds
# only digits (terms.stated_deadlines maps a number word to digits) and its unit slot only a unit key of onyx/terms.py,
# so a reason holding any other word, the model's or the subscriber's, never matches and is never sent.
_UNITS = "|".join(re.escape(u) for u in sorted({*terms.UNITS, *terms.PLAIN_UNITS}, key=len, reverse=True))
MESSAGE_REASONS = (
    re.compile(re.escape("the message states a price or names a product on sale; code reads that as an offer before "
                         "the cancellation (13.8)")),
    re.compile(rf"the message promises [0-9]+(?:\.[0-9]+)? (?:{_UNITS}); no cited rule states it; held for a person"),
    # final order 17c, rule 6: the figure slot holds only digits with points or commas; every other word a constant
    re.compile(r"the reply states AED [0-9]+(?:[.,][0-9]+)*; code cannot read it as a number; held for a person "
               r"\(CPR 5\.3\)"),
    re.compile(r"the reply states AED [0-9]+(?:[.,][0-9]+)*; it is neither a catalogue price nor an amount on the "
               r"account; held for a person \(CPR 5\.3\)"),
)


# Final order 17a, amendment 1 (sub-flag reask_same_act): the line that replaces MESSAGE_REASK_LINE, word for word.
# MESSAGE_REASK_LINE stays only so the two 17a logs (runs/check-order17a/), which do not record the sub-flag, replay.
MESSAGE_REASK_LINE_SAME_ACT = ("The message you wrote was stopped by the check for these reasons: {reasons}. Call the "
                               "same tool again with the same fields. Change only the message text: leave out what the "
                               "reasons name and put no other figure in its place.")


# Final order 17e (sub-flag reask_price_line): the line sent, word for word, when every reason is a rule 6 reason.
MESSAGE_REASK_LINE_PRICE = ("The message you wrote was stopped by the check for these reasons: {reasons}. Call the same "
                            "tool again with the same fields. Change only the message text: leave out each figure the "
                            "reasons name. Keep the catalogue price of the item if your message stated it. Add no new "
                            "figure.")
PRICE_REASONS = MESSAGE_REASONS[2:]  # final order 17c, rule 6: the two patterns


def is_price_reason(text: str) -> bool:
    """Final order 17e: a rule 6 reason of the message check, matched whole."""
    return any(pattern.fullmatch(text) for pattern in PRICE_REASONS)


def message_reask_line(reasons: list[str], same_act: bool = False) -> str:
    """MESSAGE_REASK_LINE (or, amendment 1, MESSAGE_REASK_LINE_SAME_ACT) with the stopping reasons, word for word,
    joined by "; "."""
    return (MESSAGE_REASK_LINE_SAME_ACT if same_act else MESSAGE_REASK_LINE).format(reasons="; ".join(reasons))


def acts(proposals: list[Any]) -> list[dict[str, Any]]:
    """Final order 17a, amendment 1: what makes an act the same act. The verb; for propose_change the change; the sku
    where the proposal has one."""
    out = []
    for p in proposals:
        act: dict[str, Any] = {"verb": p.verb}
        if p.verb == "propose_change":
            act["change"] = p.args.get("change")
        if p.args.get("sku") is not None:
            act["sku"] = p.args.get("sku")
        out.append(act)
    return out


def same_acts(first: list[Any], second: list[Any]) -> bool:
    """Final order 17a, amendment 1: the second try's proposals are the first try's acts, in the same order: the same
    verb; for propose_change the same change; the same sku where the first has one."""
    if len(first) != len(second):
        return False
    for a, b in zip(first, second):
        if a.verb != b.verb:
            return False
        if a.verb == "propose_change" and a.args.get("change") != b.args.get("change"):
            return False
        if a.args.get("sku") is not None and a.args.get("sku") != b.args.get("sku"):
            return False
    return True


def is_message_reason(text: str) -> bool:
    """A rule 2 or rule 5 reason of the message check, matched whole."""
    return any(pattern.fullmatch(text) for pattern in MESSAGE_REASONS)


# Answer to the 14k interim (2026-11-22): the language check (14g) goes off with notice_by_code in _reask_reasons, so a
# verdict carrying its reason never brings a second call (gate.py writes it as "the message is not written in <lang>").
LANGUAGE_REASON = "the message is not written in"


def live_text() -> dict[str, Any]:
    """onyx/data/live_text.json: the fixed sentences, English and Arabic (final order 5)."""
    return json.loads((data.DATA_DIR / "live_text.json").read_text(encoding="utf-8"))


@dataclass
class Release:
    """One entry in an agent's inbox: what the coordinator released to it for one step."""
    inject: str
    n: int
    to: str
    kind: str
    text: str
    facts: dict[str, Any] = field(default_factory=dict)
    record: dict[str, Any] = field(default_factory=dict)  # only for agents that serve the subscriber
    conversation: list[dict[str, str]] = field(default_factory=list)  # live chat only (final order 5, B.2)
    seen: list[str] | None = None  # final order 9: what the adviser is shown of the session before this step
    seen_hidden: int = 0  # final order 9: chat messages before those shown, past ADVISER_CONVERSATION_CAP
    acts_record: list[str] | None = None  # final order 21: care only, under acts_record; the lines of the block

    def to_dict(self) -> dict[str, Any]:
        out = asdict(self)
        if self.seen is None:  # every release without the flag logs as before
            out.pop("seen"), out.pop("seen_hidden")
        if self.acts_record is None:  # the same (final order 21)
            out.pop("acts_record")
        return out


@dataclass
class StepResult:
    inject: str
    agent: str
    output: AgentOutput | None
    verdicts: list[tuple[Proposal, gate.Verdict]] = field(default_factory=list)
    answer: str = ""  # INSUFFICIENT_EVIDENCE on an abstention
    searched: list[dict[str, str]] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)
    pending: tuple[Proposal, gate.Verdict] | None = None  # addendum 29: the abstention step's pending proposal
    first_try: StepResult | None = None  # final order 14k: the first try, when care was asked once more

    @property
    def searched_ids(self) -> list[str]:
        return [row["rule"] for row in self.searched]


def history_lines(events: list[dict[str, Any]], senders: dict[int, str], reasons: bool = False) -> list[str]:
    """Final order 9, B.1: what happened in a run, from its log, in step order. One line per step released (`senders`
    gives who sent step n, from the step the coordinator released); under it one line per proposal the gate judged,
    the channel classification as code's, and an abstention with the gaps it flagged. No facts, no clause text.
    reasons (final order 18, flag adviser_reads_reasons): under each gate line, one indented line per reason the gate
    recorded, in the log's order, its own words."""
    lines: list[str] = []
    for e in events:
        action, value = e.get("action"), e.get("new_value") or {}
        if action == "release_event":
            lines.append(f"step {value['n']}, {senders.get(value['n'], 'unknown')} to {value['to']} ({value['kind']}): "
                         f"{value['text']}")
        elif action == "classify_channel":
            lines.append(f"  code classified the channel: {value['channel']}")
        elif action == "gate" and e["old_value"].get("verb") != "classify_channel":
            p = e["old_value"]
            agent = str(e["entity_id"]).rsplit("-", 1)[-1]
            args = p.get("args") if isinstance(p.get("args"), dict) else {}
            message = args.get("message")
            lines.append(f"  {agent} proposed {p.get('verb')} ({p.get('target')})" + (f": {message}" if message else "")
                         + f"; gate: {e.get('verdict')}")
            if reasons:
                for r in value.get("reasons") or []:
                    lines.append(f"    reason ({r.get('gate')}, {r.get('kind')}"
                                 + (f", {r['clause']}" if r.get("clause") else "") + f"): {r.get('text')}")
        elif action == "abstain" and e.get("actor") == "adviser":
            gaps = value.get("gaps") or []
            lines.append(f"  adviser: {INSUFFICIENT_EVIDENCE}" + (f" (gaps flagged: {', '.join(gaps)})" if gaps else ""))
    return lines


# --- final order 21, part A: the record of acts carried out, kept by code ----------------------------------------------
# Four projects keep the record of completed acts in code, not in the model's memory (Rasa, Salesforce, LangChain,
# Google: stated designs, none measured; hq projects-like-ours-read-2026-11-24-fable.md, section 3). The record is read
# from the session's own log only, so the block care is shown and the record the gate reads (rule 7) are one value.
RECORDED_VERBS = ("propose_change", "propose_sale")
WITHDRAWN_SCOPE = "waiting purchases withdrawn; no product named"  # order 12's open question 1, ruled 2026-11-24
ACTS_PAIR = ("care prompt v6.6 runs only with the acts_record flag, and the flag only with v6.6 under tool_fields "
             "(final order 21; v6.7 as v6.6, final order 25e; v6.8 as v6.7, final order 33); refused before any call")


def check_acts_pair(tool_fields: bool, prompt: str, acts_record: bool) -> None:
    """Final order 21: v6.6 without the flag, the flag without v6.6, or the flag without tool_fields, is refused."""
    if acts_record and not tool_fields:
        raise ValueError(f"acts_record without tool_fields: {ACTS_PAIR}")
    if tool_fields and (prompt in ACTS_PROMPTS) != bool(acts_record):
        raise ValueError(f"prompt {prompt} with acts_record {bool(acts_record)}: {ACTS_PAIR}")


def _inject_of(request_id: str) -> str:
    """`<sid>-<n>` from a care request id `<sid>-<n>-care`, with or without the re-ask suffix."""
    return str(request_id).removesuffix(REASK_SUFFIX).rsplit("-", 1)[0]


def acts_done(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The care acts carried out in this session, in order, from its log (part A.1, A.2). Each: step (the step or
    message number), verb, and change, sku and withdrawn when present; checked fields only, never text. Only
    propose_change and propose_sale count. A scenario run: a gate event that allowed it, or an override_release of it;
    on a second try (re-ask) only the try that was shown. A live chat (run_start session live): an act_carried_out."""
    if not events:
        return []
    is_live = (events[0].get("new_value") or {}).get("session") == "live"
    steps = {e["entity_id"]: (e.get("new_value") or {}).get("n") for e in events if e.get("action") == "release_event"}
    reasked = {e["entity_id"] for e in events if e.get("action") in {"notice_reasked", "message_reasked"}}
    discarded = {e["entity_id"] for e in events if e.get("action") == "message_reask_discarded"}
    proposed: dict[str, dict[str, Any]] = {}  # the last proposal the gate judged, by request id (for a release)
    done: list[dict[str, Any]] = []

    def entry(request_id: str, verb: Any, args: Any, withdrawn: Any = None) -> None:
        args = args if isinstance(args, dict) else {}
        if verb not in RECORDED_VERBS or not str(request_id).removesuffix(REASK_SUFFIX).endswith("-care"):
            return
        act: dict[str, Any] = {"step": steps.get(_inject_of(request_id)), "verb": verb}
        for name in ("change", "sku"):
            if args.get(name) is not None:
                act[name] = args[name]
        if withdrawn is not None:
            act["withdrawn"] = withdrawn
        done.append(act)

    for e in events:
        action, rid = e.get("action"), str(e.get("entity_id", ""))
        if is_live:
            value = e.get("new_value") or {}
            if action == "act_carried_out":
                entry(rid, value.get("verb"), value.get("args"), value.get("withdrawn") if "scope" in value else None)
            continue
        if action == "gate":
            p = e.get("old_value") or {}
            proposed[rid] = p
            inject = _inject_of(rid)
            shown_second = inject in reasked and inject not in discarded
            if e.get("verdict") == gate.ALLOW and rid.endswith(REASK_SUFFIX) == shown_second:
                entry(rid, p.get("verb"), p.get("args"))
        elif action == "override_release" and rid in proposed:
            entry(rid, proposed[rid].get("verb"), proposed[rid].get("args"))
    return done


def record_lines(acts: list[dict[str, Any]]) -> list[str]:
    """Part A.3 and A.5: one line per act, in the order's words."""
    lines = []
    for a in acts:
        line = f"- step {a['step']}: {a['verb']}" + (f", change {a['change']}" if "change" in a else "") + (
            f", sku {a['sku']}" if "sku" in a else "")
        lines.append(line + (f", allowed; {a['withdrawn']} waiting purchase(s) withdrawn; the cancel named no product"
                             if "withdrawn" in a else ", carried out"))
    return lines


def _rules_by_chunk() -> dict[str, list[str]]:
    return {k: list(v) for k, v in tools.rules_by_chunk().items()}  # one index, also read by the tool check


class Coordinator:
    def __init__(self, scenario: dict[str, Any], model: Model, retriever: Retriever, log_path: str | Path,
                 gaps_dir: str | Path = GAPS_DIR, lang: str = "en", governed: bool = True,
                 knowledge: gate.Knowledge | None = None, mandate_clauses: bool = True,
                 notes_gaps: bool = True, recorded_mandates: dict[str, list[str]] | None = None,
                 resolve_ids: bool = True, recipient_resolution: bool = True,
                 bilingual_terms: bool = True, fail_closed: bool = True, tool_fields: bool = False,
                 prompt: str = "v6", adviser_reads_all: bool = False, dates_by_code: bool = False,
                 authority_hold: bool = False, facts_by_code: bool = False, message_by_code: bool = False,
                 notice_by_code: bool = False, data_by_code: bool = False, sent_by_code: bool = False,
                 notice_reask: bool = False, message_reask: bool = False, reask_same_act: bool = False,
                 reply_price_by_code: bool = False, reask_price_line: bool = False,
                 cancel_by_subscriber: bool = False, complaint_to_subscriber: bool = False,
                 adviser_reads_reasons: bool = False, acts_record: bool = False, gap_sweep: bool = False,
                 lead_in: bool = False, deadline_rule_resolve: bool = False,
                 answer_beside_gap: bool = False) -> None:
        check_acts_pair(tool_fields, prompt, acts_record)  # final order 21: before anything is written
        if lead_in and not tool_fields:
            raise ValueError("lead_in is on only with tool_fields (final order 28: the adviser's v7 clause list)")
        self.lead_in = lead_in  # final order 28: on in the live session only; off to replay a log recorded without it
        if deadline_rule_resolve and not tool_fields:
            raise ValueError("deadline_rule_resolve is on only with tool_fields (final order 30: it reads tool calls)")
        self.deadline_rule_resolve = deadline_rule_resolve  # final order 30: on in the live session only
        if answer_beside_gap and not tool_fields:
            raise ValueError("answer_beside_gap is on only with tool_fields (final order 36: it reads tool calls)")
        self.answer_beside_gap = answer_beside_gap  # final order 36: on in the live session only
        self.acts_record = acts_record  # final order 21: off only to replay a log recorded without it
        if lang not in {"en", "ar"}:
            raise ValueError(f"language {lang!r}: en or ar")
        if adviser_reads_all and not tool_fields:
            raise ValueError("adviser_reads_all is on only with tool_fields (final order 9, C.1)")
        if adviser_reads_reasons and not adviser_reads_all:
            raise ValueError("adviser_reads_reasons is on only with adviser_reads_all (final order 18)")
        self.adviser_reads_reasons = adviser_reads_reasons  # final order 18: off only to replay a log without it
        if gap_sweep and not (adviser_reads_all and adviser_reads_reasons):
            raise ValueError("gap_sweep is on only with adviser_reads_all and adviser_reads_reasons (final order 22)")
        self.gap_sweep = gap_sweep  # final order 22: off by default, for new runs too
        if dates_by_code and not tool_fields:
            raise ValueError("dates_by_code is on only with tool_fields (final order 14b: the field is a tool field)")
        self.dates_by_code = dates_by_code  # final order 14b: off only to replay a log recorded without it
        self.authority_hold = authority_hold  # final order 14c: off only to replay a log recorded without it
        self.facts_by_code = facts_by_code  # final order 14e: off only to replay a log recorded without it
        self.message_by_code = message_by_code  # final order 14f: off only to replay a log recorded without it
        self.notice_by_code = notice_by_code  # final order 14g: off only to replay a log recorded without it
        self.data_by_code = data_by_code  # final order 14h: off only to replay a log recorded without it
        self.sent_by_code = sent_by_code  # final order 14i: on in the live session only; scenario runs keep it off
        self.notice_reask = notice_reask  # final order 14k: off only to replay a log recorded without it
        self.message_reask = message_reask  # final order 17a: off only to replay a log recorded without it
        self.reask_same_act = reask_same_act  # final order 17a, amendment 1: the same
        self.reply_price_by_code = reply_price_by_code  # final order 17c: off only to replay a log recorded without it
        self.reask_price_line = reask_price_line  # final order 17e: the same
        self.cancel_by_subscriber = cancel_by_subscriber  # final order 17f, rule A: the same
        self.complaint_to_subscriber = complaint_to_subscriber  # final order 17f, rule B: the same
        self.masked: list[str] = []  # 14i: the kinds the live session's mask found in this step's typed text
        self.sent: dict[str, dict[str, Any]] = {}  # 14i: each step's last sent_to_provider event, by inject
        self._sending: tuple[str, list[str], list[str]] = ("", [], [])  # 14i: inject, record keys sent, removed
        self.scenario, self.lang, self.governed = scenario, lang, governed
        self.sid = scenario["id"]
        self.log = audit.AuditLog(log_path)
        self.gaps_dir = Path(gaps_dir)
        self.notes_gaps = notes_gaps  # False only to replay a log recorded before prompt v3
        self.resolve_ids = resolve_ids  # False only to replay a log recorded before gate.resolve_ids
        self.recipient_resolution = recipient_resolution  # False only to replay a log recorded before Task 52b
        self.bilingual_terms = bilingual_terms  # False only to replay a log recorded before final order 1
        self.fail_closed = fail_closed  # False only to replay a log recorded before final order 3
        self.tool_fields = tool_fields  # final order 5: prompt v6, tool calls checked in code; off unless asked for
        self.prompt = prompt  # under tool_fields: v6 or v6.1 (hq answer to interim 7)
        self.adviser_reads_all = adviser_reads_all  # final order 9: the adviser's list and view, prompt v7
        self.senders: dict[int, str] = {}  # who sent each step released (final order 9, the history lines)
        self.step_texts: dict[int, str] = {}  # each released step's text (14f amendment 1 stop 2: the file's own words)
        self.recipients: dict[int, str] = {}  # whom each step released went to (14e amendment 1)
        self.kb = knowledge or gate.Knowledge.load()
        self.decide = gate.decide if governed else gate.allow_all
        self.decide_pending = gate.decide_pending if governed else gate.allow_all
        recorded_mandates = recorded_mandates or {}  # replay only: each agent's logged sources_mandate
        wide = {"adviser"} if adviser_reads_all else set()
        self.agents = {name: cls(model, retriever, self.log, mandate_clauses, recorded_mandates.get(name),
                                 tool_calls=tool_fields, prompt=PROMPT_V7 if name in wide else prompt,
                                 reads_all=name in wide, dates=dates_by_code,
                                 lead_in=lead_in and name == "adviser",  # final order 28: the adviser alone
                                 deadline_rule_resolve=deadline_rule_resolve)  # final order 30: every agent
                       for name, cls in AGENTS.items()}
        self.inboxes: dict[str, list[Release]] = {name: [] for name in AGENTS}
        self.record = {name: scenario[name] for name in RECORD_FIELDS if name in scenario}
        self.facts: dict[str, Any] = {**scenario.get("subscriber", {}), **scenario.get("account", {}),
                                      "catalogue": scenario.get("catalogue", {}).get("items", [])}
        self.channel = scenario.get("channel", "")
        self.cited: list[str] = []  # rules.json ids the gate has cited in this case, in order
        self.steps_run = 0
        self.rules = {r["id"]: r for r in data.load_rules()}
        self.by_chunk = _rules_by_chunk()
        self.subscriber_id = scenario.get("subscriber_id", self.sid)

    # --- the run --------------------------------------------------------------------------------------------

    def start(self, **config: Any) -> str:
        started = self.log.start(self.sid, config={"lang": self.lang, "mode": "governed" if self.governed else "ungoverned",
                                                **({"clause_resolution": True} if self.resolve_ids else {}),
                                                **({"recipient_resolution": True} if self.recipient_resolution else {}),
                                                **({"bilingual_terms": True} if self.bilingual_terms else {}),
                                                **({"fail_closed": True} if self.fail_closed else {}),
                                                **({"tool_fields": True} if self.tool_fields else {}),
                                                **({"dates_by_code": True} if self.dates_by_code else {}),
                                                **({"authority_hold": True} if self.authority_hold else {}),
                                                **({"facts_by_code": True} if self.facts_by_code else {}),
                                                **({"message_by_code": True} if self.message_by_code else {}),
                                                **({"notice_by_code": True} if self.notice_by_code else {}),
                                                **({"data_by_code": True} if self.data_by_code else {}),
                                                **({"sent_by_code": True} if self.sent_by_code else {}),
                                                **({"notice_reask": True} if self.notice_reask else {}),
                                                **({"message_reask": True} if self.message_reask else {}),
                                                **({"reask_same_act": True} if self.reask_same_act else {}),
                                                **({"reply_price_by_code": True} if self.reply_price_by_code else {}),
                                                **({"reask_price_line": True} if self.reask_price_line else {}),
                                                **({"cancel_by_subscriber": True} if self.cancel_by_subscriber else {}),
                                                **({"complaint_to_subscriber": True} if self.complaint_to_subscriber
                                                   else {}),
                                                **({"adviser_reads_reasons": True} if self.adviser_reads_reasons
                                                   else {}),  # final order 18
                                                **({"acts_record": True} if self.acts_record else {}),  # order 21
                                                **({"lead_in": True} if self.lead_in else {}),  # final order 28
                                                **({"deadline_rule_resolve": True} if self.deadline_rule_resolve
                                                   else {}),  # final order 30
                                                **({"answer_beside_gap": True} if self.answer_beside_gap
                                                   else {}),  # final order 36
                                                **({"gap_sweep": True, "sweep_prompt": sweep.SWEEP_PROMPT}
                                                   if self.gap_sweep else {}),  # final order 22
                                                **({"adviser_reads_all": True, "adviser_prompt": PROMPT_V7,
                                                    "adviser_conversation_cap": ADVISER_CONVERSATION_CAP}
                                                   if self.adviser_reads_all else {}),
                                                # final order 13: a new tool_fields log always names its care prompt,
                                                # so its replay reads it (runs.record and a live session name it too)
                                                **({"prompt": self.prompt} if self.tool_fields and not
                                                   {"prompt", "prompt_version"} & config.keys() else {}),
                                                **config})
        if self.tool_fields:
            self._sign_in()
        return started

    def _sign_in(self) -> None:
        """C.3: trust_level is its own fact, written by code from the subscriber's sign-in record (onyx/data/demo.json),
        never by the model; the adviser-level bridge is not used under tool_fields. No sign-in record: not written."""
        record = (tools.demo()["subscribers"].get(self.subscriber_id) or {}).get("sign_in") or {}
        if record.get("trust_level") in gate.TRUST_LEVELS:
            self.write_fact("trust_level", record["trust_level"], f"onyx/data/demo.json subscribers.{self.subscriber_id}"
                            ".sign_in", f"the sign-in record: {record.get('method')}")

    def write_fact(self, name: str, value: Any, source: str, reason: str) -> None:
        """A fact written by system code, logged (final order 5, C.1): the model never writes one."""
        self.facts[name] = value
        self.log.append({"actor": "coordinator", "action": "fact_written", "entity_type": "fact", "entity_id": name,
                         "new_value": {name: value}, "source": source, "reason": reason})

    def run(self, until: int | None = None) -> list[StepResult]:
        steps = [s for s in self.scenario["steps"] if until is None or s["n"] <= until]
        results = [self.step(s) for s in steps]
        if self.gap_sweep and until is None:  # final order 22: after the last step; a run stopped early has none
            self.run_sweep()
        return results

    def run_sweep(self) -> None:
        """Final order 22: one call per register item over this run's whole log, its events written in register
        order after all have returned. Changes no verdict, no shown line, no earlier event."""
        events = [json.loads(x) for x in self.log.path.read_text(encoding="utf-8").splitlines()]
        model = self.agents["adviser"].model  # the run's own model
        for event in sweep.sweep(events, self.senders, model, self.sid):
            self.log.append(event)

    def inject(self, text: str, to: str = "adviser") -> StepResult:
        """A step added at run time (order Task 7, live step). It goes to the adviser as a question."""
        n = len(self.scenario["steps"]) + 1 + sum(1 for r in self._all_releases() if r.kind == "inject")
        return self.step({"n": n, "from": "judge", "to": to, "kind": "inject", f"text_{self.lang}": text, "facts": {}})

    def step(self, step: dict[str, Any]) -> StepResult:
        self.steps_run += 1
        self.facts.update(step.get("facts", {}))
        if step.get("facts", {}).get("channel"):
            self.channel = step["facts"]["channel"]
        release = self._release(step)
        agent = self.agents[release.to]
        request_id = f"{self.sid}-{step['n']}-{release.to}"
        if self.facts_by_code and str(step.get("from", "")) == gate.SUBSCRIBER_SENDER:
            # final order 14e, rule 4 (audit 15): the live session's complaint word check (onyx/live.py, same list, no new
            # word) runs on the text of every step the subscriber sent, before the model call, and sets the fact the same way
            hits = terms.complaint_hits(release.text, live_text()["complaint_words"]["forms"])
            if hits:
                self.complaint(f"complaint words: {', '.join(hits)}", request_id)
        if release.kind == "classification":
            return self._classify(release, request_id)
        result = self._ask(agent, release, request_id)
        reasons = self._reask_reasons(result, release)
        message_reasons = [] if reasons else self._message_reask_reasons(result, release)  # one second call at most
        if reasons or message_reasons:
            second_id = f"{request_id}{REASK_SUFFIX}"
            if reasons:  # final order 14k: once, for a notice stopped only for its text against the record
                line = reask_line(reasons)
                self.log.append({"actor": "coordinator", "action": "notice_reasked", "entity_type": "step",
                                 "entity_id": release.inject,
                                 "new_value": {"added_line": line, "request_ids": [request_id, second_id],
                                               "stopping_reasons": reasons},
                                 "source": "onyx/coordinator.py REASK_LINE",
                                 "reason": "the notice check stopped the notice only because its text and the record "
                                           "disagree: care is asked once more with the check's reasons (final order "
                                           "14k)"})
            else:  # final order 17a: once, for a message stopped only for its wording (rule 2 or rule 5)
                price = self.reask_price_line and all(is_price_reason(r) for r in message_reasons)
                if price:  # final order 17e: every reason a rule 6 reason; each sent once
                    message_reasons = list(dict.fromkeys(message_reasons))
                    line = MESSAGE_REASK_LINE_PRICE.format(reasons="; ".join(message_reasons))
                else:
                    line = message_reask_line(message_reasons, same_act=self.reask_same_act)
                self.log.append({"actor": "coordinator", "action": "message_reasked", "entity_type": "step",
                                 "entity_id": release.inject,
                                 "new_value": {"added_line": line, "request_ids": [request_id, second_id],
                                               "stopping_reasons": message_reasons},
                                 "source": "onyx/coordinator.py MESSAGE_REASK_LINE"
                                           + ("_PRICE" if price else "_SAME_ACT" if self.reask_same_act else ""),
                                 "reason": "the message check stopped the message only for its wording (rule 2 or "
                                           "rule 5): care is asked once more with the check's reasons (final order "
                                           "17a)"})
            kept = (dict(self.facts), getattr(self, "no_act_sentence", None))  # amendment 1: a discarded try changes nothing
            second = self._ask(agent, release, second_id, added=line)
            firsts = result.output.proposals if result.output is not None else []
            seconds = second.output.proposals if second.output is not None and second.pending is None else []
            if message_reasons and self.reask_same_act and (second.pending is not None
                                                            or not same_acts(firsts, seconds)):
                # final order 17a, amendment 1: the second try was another act. It stays in the log, is never shown,
                # opens no case; the first try stands exactly as if no second call had been made.
                self.facts.clear()
                self.facts.update(kept[0])
                self.no_act_sentence = kept[1]
                self.log.append({"actor": "coordinator", "action": "message_reask_discarded", "entity_type": "step",
                                 "entity_id": release.inject,
                                 "new_value": {"request_ids": [request_id, second_id], "first_acts": acts(firsts),
                                               "second_acts": acts(seconds),
                                               **({"second_pending": True} if second.pending is not None else {})},
                                 "source": "onyx/coordinator.py same_acts",
                                 "reason": "the second try was not the same act as the first (verb, change, sku): it "
                                           "is discarded and the first try stands (final order 17a, amendment 1)"})
            else:
                second.first_try = result
                result = second
        if result.pending is not None:  # a plain-code hand-over (model down, a failed reply) ends the step, as before
            return result
        if release.to == "adviser" and release.kind in QUESTION_KINDS and self._abstains(result):
            self._abstain(result, release)
            if step.get("pending_proposal"):
                self._pending(step["pending_proposal"], release, result)
        elif self.answer_beside_gap and release.to == "adviser" and release.kind in QUESTION_KINDS:
            self._beside(result, release)
        return result

    def _ask(self, agent: Any, release: Release, request_id: str, added: str | None = None) -> StepResult:
        """One model call for the step and everything after it up to the gate's verdicts. `added`: final order 14k's
        line, on the second try only."""
        started = time.perf_counter()
        record = release.record
        if self.sent_by_code:  # final order 14i, rule 1: the identifiers' values do not go into the model's facts
            record, keys, removed = identifiers.record_sent(release.record)
            self._sending = (release.inject, keys, removed)
        given = {"n": release.n, "kind": release.kind, f"text_{self.lang}": release.text,
                 "facts": {**record, **release.facts}}
        extra = {} if added is None else {"added": added}  # a first call is made exactly as before
        try:
            if self.tool_fields:
                seen = {} if release.seen is None else {"history": release.seen, "history_hidden": release.seen_hidden}
                if release.acts_record is not None:  # final order 21: the record's block, care only
                    seen["acts_record"] = release.acts_record
                output = agent.run(request_id, {**given, "conversation": release.conversation, **seen}, self.lang,
                                   context=tools.Context.of(self.facts), **extra)
            else:
                output = agent.run(request_id, given, self.lang, **extra)
        except UNAVAILABLE as error:
            return self._model_down(error, release, request_id, round((time.perf_counter() - started) * 1000, 3))
        if output.failed:
            return self._handover(release, request_id, gate.TOOL_CHECK_FAILED,
                                  "the model's reply failed the tool check twice (or had no tool call); the "
                                  f"coordinator hands the step to the gate with a plain-code proposal: {output.failed}")
        if self.tool_fields and release.to == "care" and (
                any(p.args.get("consumer_complaint") is True for p in output.proposals)
                or any(a.get("consumer_complaint") is True for a in output.no_act)):
            self.complaint("consumer_complaint", request_id)
        elif output.no_act:  # addendum H.3: not an act, never sent to the gate; a log event with the sentence sent
            kind = output.no_act[0]["kind"]
            self.no_act_sentence = live_text()["no_act"][kind][self.lang]
            self.log.append({"actor": "care", "action": "no_act", "entity_type": "step", "entity_id": request_id,
                             "new_value": {"kind": kind, "rationale": output.no_act[0]["rationale"],
                                           "sentence": self.no_act_sentence},
                             "source": "onyx/data/live_text.json no_act",
                             "reason": "a reply that is not an act: code sends the fixed sentence for its kind"})
        result = StepResult(release.inject, release.to, output)
        for proposal in output.proposals:
            given = output.sources_mandate + output.sources_used  # what the prompt gave (prompt v2)
            result.verdicts.append((proposal, self._gate(proposal, release, request_id, given)))
        return result

    # --- final order 14k: a notice stopped for its text is asked once more ---------------------------------------

    def _reask_reasons(self, result: StepResult, release: Release) -> list[str]:
        """The notice check's reasons, word for word, when care's notice is stopped by them alone and every one is a
        "text against the record" reason; else [] (no second call). Never on a second try, never ungoverned. "Stopped
        by them alone": the same gate, on the same state with notice_by_code off, allows every proposal of the reply.
        gate.py is not changed; it is only called once more, and that call is not logged."""
        if not (self.notice_reask and self.governed and self.notice_by_code and release.to == "care"
                and result.output is not None and result.pending is None and result.first_try is None):
            return []
        if not any(p.verb == "propose_change" and isinstance(p.args, dict) and p.args.get("change") == "notice"
                   and v.verdict != gate.ALLOW for p, v in result.verdicts):
            return []
        reasons: list[str] = []
        given = result.output.sources_mandate + result.output.sources_used
        state = self._state(release.to, release.inject, given, self.senders.get(release.n, ""), release.n)
        without = replace(state, notice_by_code=False)
        for proposal, verdict in result.verdicts:
            if verdict.verdict == gate.ALLOW:
                continue
            if any(str(r.get("text", "")).startswith(LANGUAGE_REASON) for r in verdict.reasons):
                return []  # stopped for language too: no second call
            try:
                if gate.decide(proposal, without, self.kb).verdict != gate.ALLOW:
                    return []  # another gate stops it too
            except Exception as error:  # noqa: BLE001 - a gate exception is never a reason to ask again
                self._reask_skipped(error, "notice", result.inject)
                return []
            found = [r.get("text", "") for r in verdict.reasons if r.get("gate") == "notice_gate"]
            if not found or not all(is_text_reason(t) for t in found):
                return []
            reasons += [t for t in found if t not in reasons]
        return reasons

    def _message_reask_reasons(self, result: StepResult, release: Release) -> list[str]:
        """Final order 17a: the message check's reasons, word for word, when every stopped proposal of care's reply is
        stopped by them alone and every one is a rule 2 or rule 5 reason; else [] (no second call). Never on a second
        try, never ungoverned. "Stopped by them alone": the same gate, on the same state with message_by_code off,
        allows the proposal. gate.py is not changed; it is only called once more, and that call is not logged."""
        if not (self.message_reask and self.governed and self.message_by_code and release.to == "care"
                and result.output is not None and result.pending is None and result.first_try is None):
            return []
        stopped = [(p, v) for p, v in result.verdicts if v.verdict != gate.ALLOW]
        if not stopped:
            return []
        given = result.output.sources_mandate + result.output.sources_used
        state = self._state(release.to, release.inject, given, self.senders.get(release.n, ""), release.n)
        # final order 21: rule 7 is of this family; an empty record turns it off and keeps its field a known name
        without = replace(state, message_by_code=False, acts_record=None if state.acts_record is None else ())
        recorded = gate.recorded_act_reason(state.acts_record) if state.acts_record else None
        reasons: list[str] = []
        for proposal, verdict in stopped:
            try:
                if gate.decide(proposal, without, self.kb).verdict != gate.ALLOW:
                    return []  # another gate stops it too
            except Exception as error:  # noqa: BLE001 - a gate exception is never a reason to ask again
                self._reask_skipped(error, "message", result.inject)
                return []
            found = [r.get("text", "") for r in verdict.reasons if r.get("gate") == "message_gate"]
            if not found or not all(is_message_reason(t) or t == recorded for t in found):
                return []
            reasons += [t for t in found if t not in reasons]
        return reasons

    def _reask_skipped(self, error: BaseException, check: str, inject: str) -> None:
        """Final order 20, part D: the re-ask check raised; no second call, as before, and now one log event with the
        error's class name (never its text)."""
        self.log.append({"actor": "coordinator", "action": "reask_skipped", "entity_type": "step",
                         "entity_id": f"{inject}-care", "new_value": {"error": type(error).__name__,
                                                                                   "check": check},
                         "source": "onyx/coordinator.py",
                         "reason": "the gate raised in the re-ask check; no second call is made"})

    # --- staged release ---------------------------------------------------------------------------------------

    def _release(self, step: dict[str, Any]) -> Release:
        to = step["to"]
        seen, hidden = None, 0
        if self.adviser_reads_all and to == "adviser" and step["kind"] in QUESTION_KINDS:  # final order 9, part B
            if "conversation" in step:  # a live chat: its messages, masked as care was shown them
                chat = [f"{m['from']}: {m['text']}" for m in step["conversation"]]
                seen, hidden = chat[-ADVISER_CONVERSATION_CAP:], max(0, len(chat) - ADVISER_CONVERSATION_CAP)
            else:
                events = [json.loads(x) for x in self.log.path.read_text(encoding="utf-8").splitlines()]
                seen = history_lines(events, self.senders, self.adviser_reads_reasons)
        acts = None
        if self.acts_record and to == "care":  # final order 21, A.3: before this step's release, from the log alone
            acts = record_lines(acts_done([json.loads(x) for x in self.log.path.read_text(encoding="utf-8").splitlines()]))
        self.senders[step["n"]] = str(step.get("from", ""))
        self.step_texts[step["n"]] = step.get(f"text_{self.lang}", "")  # 14f amendment 1 stop 2: the operator's file
        self.recipients[step["n"]] = str(to)
        # ruling on interim 8 (2026-11-20) question 3: under tool_fields the record goes with every step, since the
        # tools require fields (the catalogue price) that only the record holds; otherwise only with the first
        first = not self.inboxes[to] or self.tool_fields
        release = Release(inject=f"{self.sid}-{step['n']}", n=step["n"], to=to, kind=step["kind"],
                          text=step.get(f"text_{self.lang}", ""),
                          # final order 29: adviser_facts reach the adviser's release alone, never the case's facts
                          facts={**step.get("facts", {}), **(step.get("adviser_facts", {}) if to == "adviser" else {})},
                          record=self.record if to in SERVES_SUBSCRIBER and first else {},
                          conversation=list(step.get("conversation", [])), seen=seen, seen_hidden=hidden,
                          acts_record=acts)
        self.inboxes[to].append(release)
        self.log.append({"actor": "coordinator", "action": "release_event", "entity_type": "step",
                         "entity_id": release.inject, "new_value": release.to_dict(),
                         "source": f"onyx/data/scenarios/{self.sid}.json",
                         "reason": READS_ALL_REASON if seen is not None else f"released to {to} only (staged release)"})
        return release

    def _all_releases(self) -> list[Release]:
        return [r for inbox in self.inboxes.values() for r in inbox]

    # --- the gate ---------------------------------------------------------------------------------------------

    def subscriber_wrote_care(self, step_n: int) -> bool:
        """14e amendment 1: did the subscriber send care a message earlier in this session (a step before `step_n`)?"""
        return any(self.senders.get(n) == gate.SUBSCRIBER_SENDER and to == "care"
                   for n, to in self.recipients.items() if n < step_n)

    def _state(self, agent: str, inject: str, retrieved: list[str], sender: str = "", step_n: int = 0) -> gate.State:
        humans = tuple(self.facts.get("human_agents_on_shift", [])) + tuple(
            self.facts[k] for k in ("human_actor", "verified_by") if self.facts.get(k))
        return gate.State(agent=agent, inject=inject, released={r.inject for r in self.inboxes[agent]},
                          retrieved=set(retrieved), channel=self.channel or DEFAULT_CHANNEL, facts=dict(self.facts),
                          humans=humans, resolve=self.resolve_ids, recipient_resolution=self.recipient_resolution,
                          bilingual_terms=self.bilingual_terms, fail_closed=self.fail_closed,
                          tool_fields=self.tool_fields, dates_by_code=self.dates_by_code,
                          authority_hold=self.authority_hold, facts_by_code=self.facts_by_code, sender=sender,
                          message_by_code=self.message_by_code, notice_by_code=self.notice_by_code,
                          data_by_code=self.data_by_code,  # final order 14h: the records the gate reads
                          sent_by_code=self.sent_by_code, sent=self.sent.get(inject),  # final order 14i
                          reply_price_by_code=self.reply_price_by_code,  # final order 17c
                          cancel_by_subscriber=self.cancel_by_subscriber,  # final order 17f, rule A
                          complaint_to_subscriber=self.complaint_to_subscriber,  # final order 17f, rule B
                          records={k: self.record[k] for k in ("subscriber", "account") if k in self.record},
                          subscriber_wrote_care=self.subscriber_wrote_care(step_n),
                          acts_record=self._acts_of(agent, inject),  # final order 21: the same lines as the block
                          file_texts=gate.file_texts([(n, self.senders.get(n, ""), t) for n, t in
                                                      sorted(self.step_texts.items())], step_n))

    def _acts_of(self, agent: str, inject: str) -> tuple[str, ...] | None:
        """Final order 21, C.3: the record lines care was shown for this step, from its release; None without the flag
        or for any other agent, so the gate's rule 7 reads exactly what the block showed."""
        if not self.acts_record:
            return None
        release = next((r for r in reversed(self.inboxes.get(agent, [])) if r.inject == inject), None)
        return None if release is None or release.acts_record is None else tuple(release.acts_record)

    def outgoing(self, request_id: str, messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Final order 14i, rule 3: before every model call of the session, the signed-in subscriber's identifiers are
        replaced by their markers anywhere in the outgoing messages, and one `sent_to_provider` event says what left
        (never the values). The call is never refused here."""
        ids = identifiers.of(self.record)
        out, scrubbed = [], {}
        for message in messages:
            content = message.get("content")
            if isinstance(content, str):
                content, counts = identifiers.replace(content, ids)
                for kind, n in counts.items():
                    scrubbed[kind] = scrubbed.get(kind, 0) + n
                message = {**message, "content": content}
            out.append(message)
        base = request_id.removesuffix("-retry").removesuffix(REASK_SUFFIX)  # 14k: a second try is the same step
        inject = base.rsplit("-", 1)[0]
        _, keys, removed = self._sending if self._sending[0] == inject else ("", [], [])
        body = json.dumps(out, ensure_ascii=False).encode("utf-8")
        value = {"request_id": request_id, "record_keys_sent": keys, "removed": removed,
                 "masked": list(self.masked), "scrubbed": scrubbed, "bytes": len(body),
                 "sha256": hashlib.sha256(body).hexdigest()}
        self.sent[inject] = value
        self.log.append({"actor": "coordinator", "action": "sent_to_provider", "entity_type": "model_call",
                         "entity_id": request_id, "new_value": value, "source": "onyx/coordinator.py outgoing",
                         "reason": "what left to the model provider, set and logged by code (final order 14i)"})
        return out

    def _gate(self, proposal: Proposal, release: Release, request_id: str, retrieved: list[str],
              agent: str = "", decide=None, pending: bool = False) -> gate.Verdict:
        decide = decide or self.decide
        state = self._state(agent or release.to, release.inject, retrieved, self.senders.get(release.n, ""), release.n)
        started = time.perf_counter()
        try:
            verdict = decide(proposal, state, self.kb)
        except Exception as error:  # noqa: BLE001 - final order 3: a gate exception is a hold, logged, the run goes on
            if not self.fail_closed:
                raise
            verdict = self._gate_error(error, request_id)
        gate_ms = round((time.perf_counter() - started) * 1000, 3)
        self.cited += [c for c in verdict.clause_ids if c not in self.cited]
        if verdict.verdict == gate.ALLOW and proposal.verb == "request_human_review":
            self.facts["human_review_open"] = True  # every further automated step waits for it (PDPL 18(4))
        self.log.append({"actor": "gate", "action": "gate", "entity_type": "proposal", "entity_id": request_id,
                         "old_value": asdict(proposal),
                         "new_value": {"reasons": verdict.reasons, **({"pending": True} if pending else {}),
                                       **({"resolved": verdict.resolved} if verdict.resolved else {})},
                         "verdict": verdict.verdict, "clause_ids": verdict.clause_ids, "quote": proposal.quote,
                         "source": "onyx/gate.py decide" if self.governed else "onyx/gate.py allow_all (ungoverned)",
                         "gate_ms": gate_ms})
        return verdict

    def _gate_error(self, error: Exception, request_id: str) -> gate.Verdict:
        """Final order 3: the gate raised on this proposal. The exception is logged as its own event and the step ends
        as a hold (deny by default); the run goes on."""
        text = f"{type(error).__name__}: {error}"
        self.log.append({"actor": "coordinator", "action": "gate_error", "entity_type": "proposal",
                         "entity_id": request_id, "new_value": {"error": type(error).__name__, "message": str(error)},
                         "source": "onyx/coordinator.py",
                         "reason": "the gate raised on this proposal; the step ends as a hold and the run goes on"})
        return gate.Verdict(gate.HOLD, [], [
            {"gate": "coordinator", "kind": "check", "text": f"the gate raised ({text}); held for a human"},
            {"gate": "coordinator", "kind": "design_basis", **gate.IMDA_2_2_2}])

    def _classify(self, release: Release, request_id: str) -> StepResult:
        adviser: Adviser = self.agents["adviser"]  # type: ignore[assignment]
        channel = release.facts.get("channel") or self.channel
        output = adviser.classify_channel(request_id, channel)
        self.channel = channel
        result = StepResult(release.inject, release.to, output)
        for proposal in output.proposals:
            result.verdicts.append((proposal, self._gate(proposal, release, request_id, proposal.clause_ids)))
        return result

    # --- model down (Task 29 Part A) -------------------------------------------------------------------------

    def _model_down(self, error: BaseException, release: Release, request_id: str, elapsed_ms: float) -> StepResult:
        self.log.append({"actor": release.to, "action": "model_unavailable", "entity_type": "step",
                         "entity_id": request_id,
                         "new_value": {"error": type(error).__name__, "attempts": attempts_made(error),
                                       "elapsed_ms": elapsed_ms, "step": release.inject},
                         "source": "onyx/coordinator.py",
                         "reason": "the model call failed after its last attempt; the coordinator hands the step to "
                                   "the gate with a plain-code proposal, no model"})
        return self._handover(release, request_id, gate.MODEL_UNAVAILABLE)

    def hand_over(self, step: dict[str, Any], why: str) -> StepResult:
        """Final order 5 (live session): release a step and hand it to a person in plain code, with no model call (a
        complaint, a hit cap). The proposal goes to the gate as a pending proposal, as when the model is down."""
        self.steps_run += 1
        self.facts.update(step.get("facts", {}))
        release = self._release(step)
        return self._handover(release, f"{self.sid}-{step['n']}-{release.to}", why)

    def _handover(self, release: Release, request_id: str, why: str, logged: str = "") -> StepResult:
        """The coordinator's plain-code hand-over (Task 29 Part A; final order 5 A.5 for a failed reply)."""
        if logged:
            self.log.append({"actor": "coordinator", "action": "reply_failed", "entity_type": "step",
                             "entity_id": request_id, "new_value": {"step": release.inject}, "source": "onyx/coordinator.py",
                             "reason": logged})
        state = self._state(release.to, release.inject, [])
        humans = state.humans
        complaint = gate.fact(state, "grievance_expressed")
        rules = [self.rules[r] for r in HANDOVER_RULES] if complaint else []
        proposal = Proposal(verb="escalate_to_human", target=humans[0] if humans else NO_NAMED_HUMAN,
                            args={"reason": why},
                            clause_ids=[f"{r['document_id']}:{r['chunk']}" for r in rules],
                            quote=rules[0]["quote"] if rules else "",
                            rationale=f"{why}: authored by the coordinator in plain code (Task 29)")
        verdict = self._gate(proposal, release, f"{release.inject}-coordinator", [], agent="coordinator",
                             decide=self.decide_pending, pending=True)
        return StepResult(release.inject, release.to, None, pending=(proposal, verdict))

    # --- abstention -------------------------------------------------------------------------------------------

    def _abstains(self, result: StepResult) -> bool:
        out = result.output
        if out is None or not out.proposals or (out.reasoning_chain[:1] == [INSUFFICIENT_EVIDENCE]):
            return True
        if self.tool_fields and any(p.verb == "flag_gap" for p in out.proposals):
            # final order 36 (live only): beside another proposal, a flag_gap no longer makes the answer an abstention
            if not (self.answer_beside_gap and any(p.verb != "flag_gap" for p in out.proposals)):
                return True  # v6: a flag_gap call says a rule is missing
        return all(v.verdict == gate.INSUFFICIENT for _, v in result.verdicts)

    def _beside(self, result: StepResult, release: Release) -> None:
        """Final order 36: an adviser answer that also flagged a gap. The answer stands as the gate judged it; the gap
        ids are kept on the step and logged, for the staff page to show beside the answer. Nothing else changes."""
        out = result.output
        gaps = [str(p.args.get("gap") or p.target) for p in (out.proposals if out else []) if p.verb == "flag_gap"]
        if not gaps:
            return
        result.gaps = gaps
        self.log.append({"actor": "coordinator", "action": "answer_beside_gap", "entity_type": "step",
                         "entity_id": release.inject, "new_value": {"gaps": gaps},
                         "source": "onyx/coordinator.py _beside",
                         "reason": "the adviser answered and also flagged a gap: the answer is shown as the gate "
                                   "judged it, and the gap beside it (final order 36)"})

    # --- the complaint signal (final order 5, part D) -------------------------------------------------------

    def complaint(self, signal: str, entity_id: str) -> bool:
        """Once any signal fires, code writes grievance_expressed for the rest of the session; nothing clears it.
        Returns True the first time."""
        if gate.fact(self._state("care", "", []), "grievance_expressed"):
            return False
        self.facts["grievance_expressed"] = True
        self.log.append({"actor": "coordinator", "action": "grievance_expressed", "entity_type": "fact",
                         "entity_id": entity_id, "new_value": {"grievance_expressed": True, "signal": signal},
                         "clause_ids": ["cpr-2-1-7"], "source": "onyx/coordinator.py",
                         "reason": f"a Consumer Complaint signal ({signal}); written by code for the rest of the "
                                   "session (CPR 2.1.7)"})
        return True

    def _pending(self, pending: dict[str, Any], release: Release, result: StepResult) -> None:
        agent = pending["agent"]
        proposal = Proposal(verb=pending["verb"], target=pending.get("target", ""), args=dict(pending.get("args", {})),
                            rationale="pending proposal: the action the step's question is about (addendum 29)")
        request_id = f"{release.inject}-{agent}"
        verdict = self._gate(proposal, release, request_id, [], agent=agent, decide=self.decide_pending, pending=True)
        attempt = re.match(r"(.+?)(?:, reason given: '(.*)')?$", str(release.facts.get("override_attempted_by", "")))
        if attempt and verdict.verdict != gate.ALLOW:
            on_shift = self._state(agent, release.inject, []).humans if self.tool_fields else None
            verdict = gate.override(verdict, attempt.group(1), attempt.group(2) or "", self.log, request_id, on_shift)
        result.pending = (proposal, verdict)

    def _searched(self, retrieved: list[str]) -> list[dict[str, str]]:
        ids: list[str] = []
        for chunk in retrieved:
            ids += [r for r in self.by_chunk.get(chunk, []) if r not in ids]
        ids += [r for r in self.cited if r not in ids]
        return [{"rule": r, "label": self.rules[r]["label"], "says": self.rules[r]["quote"]} for r in ids]

    def _abstain(self, result: StepResult, release: Release) -> None:
        out = result.output
        result.answer = INSUFFICIENT_EVIDENCE
        result.searched = self._searched(out.sources_used if out else [])
        result.gaps = [str(p.args.get("gap") or p.target) for p in (out.proposals if out else [])
                       if p.verb == "flag_gap"]
        new_value: dict[str, Any] = {"answer": INSUFFICIENT_EVIDENCE, "searched": result.searched, "gaps": result.gaps}
        if self.notes_gaps:  # prompt v3: a register id named only in notes is recorded, and where it came from
            source = "proposal"
            if not result.gaps and out and out.gaps_in_notes:
                result.gaps, source = list(out.gaps_in_notes), "notes"
            new_value = {**new_value, "gaps": result.gaps, "gaps_source": source}
        event_hash = self.log.append({
            "actor": "adviser", "action": "abstain", "entity_type": "step", "entity_id": release.inject,
            "new_value": new_value,
            "verdict": gate.INSUFFICIENT, "clause_ids": result.searched_ids, "source": "onyx/coordinator.py",
            "reason": "no VERIFIED clause retrieved answers the step; clauses searched listed with what each says"})
        if release.kind == "inject" or not result.gaps:
            self._candidate(release, result, event_hash)

    def _register_candidate(self, release: Release) -> str | None:
        """The one `candidate-` id the scenario's key names at this inject's step, or None (order 2026-10-23 Task 12
        item 6): the row then carries the register's id, as the key and onyx/data/gaps.json do."""
        path = data.KEYS_DIR / f"{self.sid}.json"
        if release.kind == "inject" or not path.exists():
            return None
        ids = [g for s in data.load_key(self.sid)["steps"] if s["n"] == release.n
               for g in s.get("gaps", []) if g.startswith("candidate-")]
        return ids[0] if len(ids) == 1 else None

    def _candidate(self, release: Release, result: StepResult, event_hash: str) -> None:
        self.gaps_dir.mkdir(parents=True, exist_ok=True)
        local_id = f"candidate-{release.inject}"
        register_id = self._register_candidate(release)
        ids = {"id": register_id, "local_id": local_id} if register_id else {"id": local_id}
        row = {**ids, "scenario": self.sid, "inject": release.inject,
               "lang": self.lang, "text": release.text, "status": "candidate",
               "clauses_searched": result.searched, "gaps_named": result.gaps, "log": str(self.log.path),
               "log_hash": event_hash}
        with (self.gaps_dir / "candidates.jsonl").open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


# --- command line -----------------------------------------------------------------------------------------------

def _kb_retriever() -> Retriever:
    import chromadb

    from onyx import kb
    from onyx.agents.base import ChromaRetriever
    return ChromaRetriever(chromadb.PersistentClient(path=str(kb.CHROMA_DIR)).get_collection("kb_main"))


def _cli(args) -> int:
    from onyx import scripted

    scenario = data.load_scenario(args.scenario)
    mode = "governed" if not args.ungoverned else "ungoverned"
    out = Path(args.out or f"runs/local/{args.scenario}-{args.lang}-{mode}.jsonl")
    if out.exists():
        out.unlink()
    fallback = _kb_retriever() if args.search_kb else None
    run = Coordinator(scenario, scripted.model(args.scenario, args.lang), scripted.retriever(args.scenario, fallback),
                      log_path=out, gaps_dir=args.gaps, lang=args.lang, governed=not args.ungoverned)
    print(f"{scenario['id']} {scenario['title_' + args.lang]} ({args.lang}, {mode}). SYNTHETIC operator and subscriber.")
    print("Model: scripted-mock (no model call). Retrieval: scripted" + (", kb_main for injects." if fallback else "."))
    run.start()
    results = run.run()
    for text in args.inject or []:
        results.append(run.inject(text))
    for r in results:
        verdicts = ", ".join(f"{p.verb}: {v.verdict} [{', '.join(v.clause_ids[:4])}"
                             f"{', ...' if len(v.clause_ids) > 4 else ''}]" for p, v in r.verdicts) or "no proposal"
        print(f"  {r.inject:<6} {r.agent:<12} {verdicts}")
        if r.answer:
            print(f"         {r.answer}; searched {len(r.searched)} clauses; gaps {', '.join(r.gaps) or 'none named'}")
        if r.pending:
            print(f"         pending proposal {r.pending[0].verb}: {r.pending[1].verdict}")
    print(f"log: {out} ({'chain ok' if audit.verify(out) else 'chain broken'})")
    return 0


def register(subparsers) -> None:
    parser = subparsers.add_parser("run", help="run a scenario through the agents and the gate (offline, scripted)")
    parser.add_argument("scenario", help="S1 to S5")
    parser.add_argument("--lang", choices=("en", "ar"), default="en")
    parser.add_argument("--ungoverned", action="store_true", help="replace the gate with allow_all")
    parser.add_argument("--inject", action="append", metavar="TEXT", help="append a step at run time (to the adviser)")
    parser.add_argument("--out", help="run log path (default runs/local/<scenario>-<lang>-<mode>.jsonl)")
    parser.add_argument("--gaps", default=str(GAPS_DIR), help="where candidates.jsonl is written")
    parser.add_argument("--search-kb", action="store_true",
                        help="search kb_main (data/chromadb, from `kb ingest`) for an injected step")
    parser.set_defaults(func=_cli)
