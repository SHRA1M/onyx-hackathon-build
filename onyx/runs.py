"""Runs and replay (order Task 8).

`record` writes three runs per scenario per mode per language: governed English at runs/S1/run1.jsonl (the order's
path), governed Arabic at runs/S1/ar/run1.jsonl, ungoverned under runs/ungoverned/ in the same shape. A live run
uses the model from .env (onyx.model.from_env) and kb_main retrieval (`--retriever` picks a measured hybrid; hq's ruling
on Task 50 stop 1), and stops before any call when the key has no value; a scripted run uses onyx/scripted.py and goes under runs/scripted/, labelled scripted in its run_start event.
A committed run is never overwritten.

`replay` re-runs a recorded log offline: RecordedModel returns each logged model response, RecordedRetriever returns
each step's logged retrieval, and the gate decides again. The verdicts must equal the recorded ones.
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any

from collections.abc import Callable

from onyx import audit, cost, data, kb
from onyx import model as model_mod
from onyx.agents.base import (PROMPT_V6, PROMPT_V6_1, PROMPT_V6_2, PROMPT_V6_3, PROMPT_V6_4, PROMPT_V6_5, PROMPT_V6_6,
                              PROMPT_V6_7, PROMPT_V6_8, PROMPT_VERSION, ACTS_PROMPTS)

SCENARIOS = ("S1", "S2", "S3", "S4", "S5")  # the demo set; the unseen bank is never recorded or scored
LANGS = ("en", "ar")
MODES = ("governed", "ungoverned")
RUNS = 3
RETRIEVERS = ("shipped", "hybrid-e5-base", "hybrid-bge-m3", "ctx2-bge-m3")  # shipped is in every scored run; the others in none (ctx2-bge-m3: final order 6, the picked index)
DECISIONS = {"gate", "abstain", "override_refused", "override_release",
             "sweep_verdict"}  # final order 22: old logs hold none


class RetrieverRefused(RuntimeError):
    """A retriever that cannot serve this record: refused before anything is written."""


def run_path(root: str | Path, sid: str, n: int, lang: str = "en", governed: bool = True) -> Path:
    base = Path(root) if governed else Path(root) / "ungoverned"
    base = base / sid if lang == "en" else base / sid / lang
    return base / f"run{n}.jsonl"


def _events(path: str | Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


def recorded_scenario(events: list[dict[str, Any]]) -> dict[str, Any]:
    """The log's scenario with each step's text as the log released it: a log recorded before a step's text changed
    (Task 28's Arabic) replays on the text its agents were sent."""
    scenario, lang = data.load_scenario(events[0]["entity_id"]), events[0]["new_value"].get("lang", "en")
    sent = {e["new_value"]["n"]: e["new_value"]["text"] for e in events
            if e["action"] == "release_event" and e["new_value"]["kind"] != "inject"}
    return {**scenario, "steps": [{**s, f"text_{lang}": sent.get(s["n"], s.get(f"text_{lang}", ""))}
                                  for s in scenario["steps"]]}


def decisions(path: str | Path) -> list[tuple[Any, ...]]:
    """What a replay must reproduce: every gate verdict, abstention and override, with its clause ids."""
    return decisions_of(_events(path))


def decisions_of(events: list[dict[str, Any]]) -> list[tuple[Any, ...]]:
    return [(e["entity_id"], e["action"], e["verdict"], tuple(e["clause_ids"])) for e in events
            if e["action"] in DECISIONS]


def _root_providers(root: str | Path) -> set[str]:
    """The provider of every run_start under root; a run_start without one is ours ("")."""
    found = set()
    for path in sorted(Path(root).rglob("run*.jsonl")) if Path(root).exists() else []:
        lines = path.read_text(encoding="utf-8").splitlines()
        first = json.loads(lines[0]) if lines else {}
        if first.get("action") == "run_start":
            found.add(first.get("new_value", {}).get("provider") or "")
    return found


def _check_provider(source: str, root: str | Path, provider: str | None, max_runs: int | None, cells: int) -> None:
    """Final order 19, stop-1 answer: raised before anything is written or any model is made."""
    if provider is not None:
        if provider != model_mod.SANDBOX_PROVIDER:
            raise ValueError(f"provider {provider!r}: only {model_mod.SANDBOX_PROVIDER!r}; nothing written")
        if source != "live":
            raise ValueError(f"provider {provider!r} with --source {source}: live only; nothing written")
        if max_runs is None:
            raise ValueError("a Sandbox batch needs max_runs; nothing written")
        if cells > max_runs:
            raise ValueError(f"{cells} runs asked, max_runs {max_runs}; nothing written")
    other = _root_providers(root) - {provider or ""}
    if other:
        raise ValueError(f"{root} holds runs of another provider ({', '.join(sorted(p or 'our key' for p in other))});"
                         " a root holds one provider only; nothing written")


def record(source: str, root: str | Path, scenarios: tuple[str, ...] = SCENARIOS, runs: int = RUNS,
           langs: tuple[str, ...] = LANGS, env: str | Path = ".env", modes: tuple[str, ...] = MODES,
           retriever: Any = None, max_usd: float = cost.DEFAULT_MAX_USD, spend_root: str | Path = cost.RUNS_DIR,
           out: Callable[[str], Any] = print, skip_existing: bool = False,
           retriever_name: str = "shipped", tool_fields: bool = False, prompt: str = PROMPT_V6_6,
           adviser_reads_all: bool = False, dates_by_code: bool | None = None,
           authority_hold: bool = True, facts_by_code: bool = True, message_by_code: bool = True,
           notice_by_code: bool = True, data_by_code: bool = True, notice_reask: bool = True,
           message_reask: bool = True, reask_same_act: bool = True,
           reply_price_by_code: bool = True, reask_price_line: bool = True,
           cancel_by_subscriber: bool = True, complaint_to_subscriber: bool = True,
           adviser_reads_reasons: bool | None = None, provider: str | None = None,
           max_runs: int | None = None, acts_record: bool | None = None,
           gap_sweep: bool = False, lead_in: bool = False, deadline_rule_resolve: bool = False) -> list[Path]:
    """A live run stops before any call when the key has no value (MissingModelKey) or when the spend guard
    refuses (cost.SpendRefused), and between runs once the recorded spend reaches USD 45 or this batch's spend
    reaches max_usd; it then prints the runs not recorded. `retriever` is what the live run, the plan and the guard
    search: kb_main when not given, a built hybrid from `--retriever`, a stand-in in tests. `retriever_name` other than
    shipped goes on run_start as `retriever`; a shipped run's start event does not change, and a scripted run has no
    other retriever, so that pair is refused before anything is written. tool_fields (final order 5): prompt v6 and the
    tool_fields gate version, live only (the scripted model writes no tool calls). dates_by_code (final order 14b): on
    for every new tool_fields run unless set False. authority_hold (final order 14c): on for every new run unless set
    False. facts_by_code (final order 14e): the same. message_by_code (final order 14f): the same. notice_by_code (final order 14g): the same.
    data_by_code (final order 14h): the same. notice_reask (final order 14k): the same; never a second call ungoverned.
    message_reask (final order 17a): the same. reask_same_act (final order 17a, amendment 1): the same.
    reply_price_by_code (final order 17c): the same. reask_price_line (final order 17e): the same.
    cancel_by_subscriber and complaint_to_subscriber (final order 17f): the same.
    adviser_reads_reasons (final order 18): on for every new run with adviser_reads_all unless set False.
    acts_record (final order 21): on with care prompt v6.6 (the default) unless set; the pair is checked before any
    model is made, and a mismatch is refused. lead_in and deadline_rule_resolve (final order 35a): off unless set,
    handed to the Coordinator unchanged; off, run_start is as before.
    skip_existing keeps a recorded run and records only the missing ones (after a run died; move its partial log
    out first); without it an existing run raises."""
    from onyx import coordinator, scripted

    acts = (tool_fields and prompt in ACTS_PROMPTS) if acts_record is None else acts_record  # v6.7 as v6.6 (25e)
    coordinator.check_acts_pair(tool_fields, prompt, acts)  # final order 21: refused before any model is made
    if retriever_name != "shipped" and source != "live":
        raise RetrieverRefused(f"--retriever {retriever_name} with --source {source}: a scripted run has its own "
                               "retrieval; nothing written")
    named = {} if retriever_name == "shipped" else {"retriever": retriever_name}
    _check_provider(source, root, provider, max_runs, len(scenarios) * len(modes) * len(langs) * runs)
    if provider is not None:
        named["provider"] = provider
    if tool_fields and source != "live":
        raise ValueError("--tool-fields needs --source live: the scripted model writes no tool calls")
    if source == "live" and provider is not None:  # final order 19: the Sandbox road, capped by count, not USD
        live = model_mod.from_sandbox_env()
        retriever = retriever or coordinator._kb_retriever()
        start = 0.0
    elif source == "live":
        live = model_mod.from_env(env)  # raises MissingModelKey before anything is written
        retriever = retriever or coordinator._kb_retriever()
        start = cost.guard(live.model, cost.plan(scenarios, langs, modes, runs, retriever), max_usd, spend_root,
                           out).spent_usd
    elif source != "scripted":
        raise ValueError(f"source {source!r}: live or scripted")
    cells = [(sid, governed, lang, n) for sid in scenarios for governed in (mode == "governed" for mode in modes)
             for lang in langs for n in range(1, runs + 1)]
    written = []
    for i, (sid, governed, lang, n) in enumerate(cells):
        path = run_path(root, sid, n, lang, governed)
        if path.exists() and skip_existing:
            continue
        if path.exists():
            raise FileExistsError(f"{path}: a recorded run is never overwritten")
        if source == "live":
            model, retrieve, model_id = live, retriever, live.model
        else:
            model, retrieve, model_id = scripted.model(sid, lang), scripted.retriever(sid), "scripted-mock"
        run = coordinator.Coordinator(data.load_scenario(sid), model, retrieve, log_path=path,
                                      gaps_dir=Path(root) / "gaps", lang=lang, governed=governed, tool_fields=tool_fields,
                                      prompt=prompt, adviser_reads_all=adviser_reads_all,
                                      dates_by_code=tool_fields if dates_by_code is None else dates_by_code,
                                      authority_hold=authority_hold, facts_by_code=facts_by_code,
                                      message_by_code=message_by_code, notice_by_code=notice_by_code,
                                      data_by_code=data_by_code, notice_reask=notice_reask,
                                      message_reask=message_reask, reask_same_act=reask_same_act,
                                      reply_price_by_code=reply_price_by_code, reask_price_line=reask_price_line,
                                      cancel_by_subscriber=cancel_by_subscriber,
                                      complaint_to_subscriber=complaint_to_subscriber,
                                      adviser_reads_reasons=(adviser_reads_all if adviser_reads_reasons is None
                                                             else adviser_reads_reasons),  # final order 18
                                      acts_record=acts,  # final order 21
                                      gap_sweep=gap_sweep,  # final order 22: off unless asked for
                                      lead_in=lead_in,  # final order 35a: handed on unchanged
                                      deadline_rule_resolve=deadline_rule_resolve)  # final order 35a: the same
        run.start(source=source, model=model_id, run=n, retrieval="kb_main" if source == "live" else "scripted",
                  prompt=prompt if tool_fields else PROMPT_VERSION, **named)
        run.run()
        written.append(path)
        if source == "live":
            spent = cost.spent_usd(spend_root)
            reason = (f"recorded spend USD {spent:.2f} reached USD {cost.TOTAL_CAP_USD}" if spent >= cost.TOTAL_CAP_USD
                      else f"this batch spent USD {spent - start:.2f}, at its cap USD {max_usd:.2f}"
                      if spent - start >= max_usd else "")
            if reason:
                missing = [str(p) for s, g, lg, k in cells[i + 1:] if not (p := run_path(root, s, k, lg, g)).exists()]
                out(f"stopped: {reason}; not recorded: {', '.join(missing) or 'none'}")
                break
    return written


class RecordedRetriever:
    """Returns, for a step's text, the chunks the recorded run retrieved for it (the propose event's sources_used)."""

    def __init__(self, events: list[dict[str, Any]]) -> None:
        texts = {e["entity_id"] + "-" + e["new_value"]["to"]: e["new_value"]["text"] for e in events
                 if e["action"] == "release_event"}
        self.by_text = {texts[e["entity_id"]]: e["new_value"]["sources_used"] for e in events
                        if e["action"] == "propose" and e["entity_id"] in texts}

    def __call__(self, query: str, documents: list[str], k: int) -> list[dict[str, Any]]:
        return [kb.get_chunk(*chunk.split(":", 1)) for chunk in self.by_text.get(query, [])]


CARE_PROMPTS = (PROMPT_V6, PROMPT_V6_1, PROMPT_V6_2, PROMPT_V6_3, PROMPT_V6_4, PROMPT_V6_5, PROMPT_V6_6,
                PROMPT_V6_7, PROMPT_V6_8)  # the care prompt versions a tool_fields log can be replayed on


def recorded_care_prompt(config: dict[str, Any], key: str) -> dict[str, str]:
    """Final order 13: the care prompt a tool_fields log is replayed on, read from the log's own run_start (`prompt` on a
    scored run, `prompt_version` on a live session), never from a default. A version the code does not know, or none
    recorded, is refused. A log without tool_fields never used the v6 prompts: nothing is passed, as before."""
    if not config.get("tool_fields"):
        return {}
    version = config.get(key)
    if version not in CARE_PROMPTS:
        raise ValueError(f"care prompt {version!r} recorded on this log ({key}) is not one the code knows "
                         f"({', '.join(CARE_PROMPTS)}); not replayed")
    return {"prompt": version}


REPLAY_SET_KEYS = {"answer_keys", "lang", "mode", "clause_resolution", "recipient_resolution", "bilingual_terms",
                   "fail_closed", "tool_fields", "dates_by_code", "authority_hold", "facts_by_code", "message_by_code", "notice_by_code",
                   "data_by_code",
                   "notice_reask",
                   "message_reask",
                   "reask_same_act",
                   "reply_price_by_code",
                   "reask_price_line",
                   "cancel_by_subscriber",
                   "complaint_to_subscriber",
                   "adviser_reads_reasons",
                   "acts_record",
                   "lead_in",
                   "adviser_channel",  # final order 29 (written by the live session only)
                   "deadline_rule_resolve",  # final order 30 (written by the live session only)
                   "answer_beside_gap",  # final order 36 (written by the live session only)
                   "gap_sweep",
                   "sweep_prompt",
                   "adviser_reads_all",
                   "adviser_prompt",
                   "adviser_conversation_cap"}  # start() writes these


def replay(path: str | Path, recipient_resolution: bool | None = None,
           bilingual_terms: bool | None = None,
           fail_closed: bool | None = None,
           facts_by_code: bool | None = None,
           message_by_code: bool | None = None,
           notice_by_code: bool | None = None,
           data_by_code: bool | None = None) -> tuple[list[tuple[Any, ...]], list[tuple[Any, ...]]]:
    """(recorded, replayed) decisions of a run log. A broken chain is never replayed. recipient_resolution: None reads
    the log's own start config (the only reading `onyx replay` uses); True forces the fixed gate on an old log, to
    print what it would decide (Task 52b report-back), never to write a run. bilingual_terms: the same, for the term
    table of final order 1. fail_closed: the same, for final order 3. facts_by_code: the same, for final order 14e.
    message_by_code: the same, for final order 14f. notice_by_code: the same, for final order 14g.
    data_by_code: the same, for final order 14h."""
    recorded, replayed_log = _replayed(path, recipient_resolution, bilingual_terms, fail_closed, facts_by_code,
                                       message_by_code, notice_by_code, data_by_code)
    return recorded, decisions_of(replayed_log)


def replayed_events(path: str | Path, recipient_resolution: bool | None = None,
                    bilingual_terms: bool | None = None, fail_closed: bool | None = None,
                    facts_by_code: bool | None = None, message_by_code: bool | None = None,
                    notice_by_code: bool | None = None, data_by_code: bool | None = None,
                    reply_price_by_code: bool | None = None, cancel_by_subscriber: bool | None = None,
                    complaint_to_subscriber: bool | None = None) -> list[dict[str, Any]]:
    """The events of a log's replay, under its own gate version unless a flag is forced (final order 1)."""
    return _replayed(path, recipient_resolution, bilingual_terms, fail_closed, facts_by_code, message_by_code,
                     notice_by_code, data_by_code, reply_price_by_code, cancel_by_subscriber,
                     complaint_to_subscriber)[1]


def _replayed(path: str | Path, recipient_resolution: bool | None,
              bilingual_terms: bool | None,
              fail_closed: bool | None = None,
              facts_by_code: bool | None = None,
              message_by_code: bool | None = None,
              notice_by_code: bool | None = None,
              data_by_code: bool | None = None,
              reply_price_by_code: bool | None = None,
              cancel_by_subscriber: bool | None = None,
              complaint_to_subscriber: bool | None = None) -> tuple[list[tuple[Any, ...]], list[dict[str, Any]]]:
    from onyx import coordinator

    if not audit.verify(path):
        raise ValueError(f"{path}: chain broken; not replayed")
    events = _events(path)
    config = events[0]["new_value"]
    lang = config.get("lang", "en")
    scenario = recorded_scenario(events)
    # a log recorded before prompt v2 gave no mandate clauses; its replay gives none either
    mandate = any(e["new_value"].get("sources_mandate") for e in events if e["action"] == "propose")
    # a log recorded before prompt v4 had a narrower mandate; each agent gets the mandate clauses its log recorded
    recorded_mandates = {e["actor"]: e["new_value"]["sources_mandate"] for e in reversed(events)
                         if e["action"] == "propose" and "sources_mandate" in e["new_value"]}
    # a log recorded before prompt v3 took no gap from notes; its abstentions carry no gaps_source
    notes_gaps = any("gaps_source" in e["new_value"] for e in events if e["action"] == "abstain")
    # a log recorded before gate.resolve_ids (hq addendum to C4) decided on the ids as cited; its replay does too
    resolve = bool(config.get("clause_resolution"))
    # a log recorded before the recipient fix (Task 52b) decided on the old reading; its replay does too
    recipients = bool(config.get("recipient_resolution")) if recipient_resolution is None else recipient_resolution
    # a log recorded before the term table (final order 1) decided on exact English terms; its replay does too
    bilingual = bool(config.get("bilingual_terms")) if bilingual_terms is None else bilingual_terms
    # a log recorded before the fail-closed gate (final order 3) decided on the old readers; its replay does too
    closed = bool(config.get("fail_closed")) if fail_closed is None else fail_closed
    # a log recorded before final order 14e decided on the model's fields alone; its replay does too
    by_code = bool(config.get("facts_by_code")) if facts_by_code is None else facts_by_code
    # a log recorded before final order 14f decided without reading the message; its replay does too
    by_message = bool(config.get("message_by_code")) if message_by_code is None else message_by_code
    # a log recorded before final order 14g read the notice's language from the field alone; its replay does too
    by_notice = bool(config.get("notice_by_code")) if notice_by_code is None else notice_by_code
    # a log recorded before final order 14h never read account data or a renewal's items; its replay does not either
    by_data = bool(config.get("data_by_code")) if data_by_code is None else data_by_code
    # a log recorded before final order 17c never read a plain reply's money figures; its replay does not either
    by_price = bool(config.get("reply_price_by_code")) if reply_price_by_code is None else reply_price_by_code
    with tempfile.TemporaryDirectory() as tmp:
        run = coordinator.Coordinator(scenario, model_mod.RecordedModel(path), RecordedRetriever(events),
                                      log_path=Path(tmp) / "replay.jsonl", gaps_dir=Path(tmp) / "gaps",
                                      lang=lang, governed=config.get("mode") != "ungoverned",
                                      mandate_clauses=mandate, notes_gaps=notes_gaps,
                                      recorded_mandates=recorded_mandates, resolve_ids=resolve,
                                      recipient_resolution=recipients, bilingual_terms=bilingual,
                                      fail_closed=closed, tool_fields=bool(config.get("tool_fields")),
                                      adviser_reads_all=bool(config.get("adviser_reads_all")),
                                      dates_by_code=bool(config.get("dates_by_code")),
                                      authority_hold=bool(config.get("authority_hold")),
                                      facts_by_code=by_code, message_by_code=by_message, notice_by_code=by_notice,
                                      data_by_code=by_data,
                                      # final order 14k: a log that does not record it never asks again
                                      notice_reask=bool(config.get("notice_reask")),
                                      message_reask=bool(config.get("message_reask")),  # final order 17a: the same
                                      reask_same_act=bool(config.get("reask_same_act")),  # 17a amendment 1: the same
                                      reply_price_by_code=by_price,  # final order 17c: the same
                                      reask_price_line=bool(config.get("reask_price_line")),  # final order 17e
                                      # final order 17f: a log recorded without them replays with them off
                                      cancel_by_subscriber=(bool(config.get("cancel_by_subscriber"))
                                                            if cancel_by_subscriber is None else cancel_by_subscriber),
                                      complaint_to_subscriber=(bool(config.get("complaint_to_subscriber"))
                                                               if complaint_to_subscriber is None
                                                               else complaint_to_subscriber),
                                      # final order 18: a log recorded without it replays with it off
                                      adviser_reads_reasons=bool(config.get("adviser_reads_reasons")),
                                      # final order 21: a log recorded without it replays with it off
                                      acts_record=bool(config.get("acts_record")),
                                      # final order 22: a log recorded without it replays with it off
                                      gap_sweep=bool(config.get("gap_sweep")),
                                      # final order 35a, stop 1 Q2: a log recorded without them replays with them off
                                      lead_in=bool(config.get("lead_in")),
                                      deadline_rule_resolve=bool(config.get("deadline_rule_resolve")),
                                      **recorded_care_prompt(config, "prompt"))
        run.start(**{k: v for k, v in config.items() if k not in REPLAY_SET_KEYS})
        run.run()
        for e in events:
            if e["action"] == "release_event" and e["new_value"]["kind"] == "inject":
                run.inject(e["new_value"]["text"], e["new_value"]["to"])
        return decisions(path), _events(run.log.path)


# --- command line -----------------------------------------------------------------------------------------------

def _record_cli(args) -> int:
    root = Path(args.root or ("runs" if args.source == "live" else "runs/scripted"))
    try:
        built = None
        if args.retriever != "shipped" and args.source == "live":
            from onyx import retrieval  # it imports this module
            built = retrieval.named_retriever(args.retriever)
        written = record(args.source, root, tuple(args.scenarios or SCENARIOS), args.runs,
                         modes=tuple(args.modes or MODES), max_usd=args.max_usd, skip_existing=args.skip_existing,
                         retriever=built, retriever_name=args.retriever, tool_fields=args.tool_fields,
                         adviser_reads_all=args.adviser_reads_all)
    except (model_mod.MissingModelKey, cost.SpendRefused, RetrieverRefused) as e:
        print(f"stopped: {e}")
        return 2
    print(f"{len(written)} runs written under {root} ({args.source}).")
    return 0


def _replay_cli(args) -> int:
    recorded, replayed = replay(args.log)
    for entity, action, verdict, clauses in replayed:
        print(f"  {entity:<18} {action:<16} {verdict or '':<22} {', '.join(clauses[:4])}{', ...' if len(clauses) > 4 else ''}")
    # the hand-over in both languages (order Task 10): the quotes the gate gave, from the log the replay matched
    for e in _events(args.log):
        if e["action"] != "gate":
            continue
        quotes = [r for r in e["new_value"].get("reasons", []) if r.get("kind") == "quote"]
        if quotes:
            print(f"Hand-over at {e['entity_id']} ({e['verdict']}):")
            for q in quotes:
                print(f"  {q['label']} EN: \"{q['en']}\"")
                print(f"  {q['label']} AR: \"{q['ar']}\"")
    same = recorded == replayed
    print(f"{args.log}: chain ok; replay {'matches' if same else 'DIFFERS FROM'} the recorded verdicts "
          f"({len(recorded)} decisions)")
    return 0 if same else 1


def register(subparsers) -> None:
    parser = subparsers.add_parser("record", help="record three runs per scenario, mode and language (Task 8)")
    parser.add_argument("--source", choices=("scripted", "live"), required=True,
                        help="live: the model in .env (a real call costs money); scripted: no model call")
    parser.add_argument("--root", help="default runs/ (live) or runs/scripted/ (scripted)")
    parser.add_argument("--scenarios", nargs="*", choices=SCENARIOS)
    parser.add_argument("--runs", type=int, default=RUNS)
    parser.add_argument("--modes", nargs="*", choices=MODES, help="default both; the bake-off runs governed only")
    parser.add_argument("--max-usd", type=float, default=cost.DEFAULT_MAX_USD,
                        help=f"refuse a live run whose estimate is over this (default USD {cost.DEFAULT_MAX_USD})")
    parser.add_argument("--skip-existing", action="store_true",
                        help="keep runs already recorded and record only the missing ones (never overwrites)")
    parser.add_argument("--retriever", choices=RETRIEVERS, default="shipped",
                        help="live only; default shipped (kb_main, every scored run). A hybrid is in no scored run and "
                             "needs its index and `uv run --with sentence-transformers`")
    parser.add_argument("--tool-fields", action="store_true",
                        help="final order 5: prompt v6 and the tool_fields gate version (live only)")
    parser.add_argument("--adviser-reads-all", action="store_true",
                        help="final order 9: the adviser reads every care clause and the whole session, prompt v7 "
                             "(only with --tool-fields)")
    parser.set_defaults(func=_record_cli)
    parser = subparsers.add_parser("replay", help="re-run a recorded log offline and compare the verdicts")
    parser.add_argument("log")
    parser.set_defaults(func=_replay_cli)
