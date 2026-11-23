"""Final order 17c, the replay list (free): every recorded log under runs/ with a run_start replayed twice, offline
(RecordedModel, no model call): once under its own start config, and once with `reply_price_by_code` forced on (and
`message_by_code` on). Built as scripts/message_by_code_order14f.py is. A line per log is flushed as it goes.

    uv run python -X utf8 scripts/reply_price_replay_17c.py [--out runs/check-order17c/replay.txt]

Prints: how many logs, how many draft_reply proposals were read, how many state a money figure, how many verdicts
change. Then every changed verdict (log, step, the reply's message in full, each figure, the allowed amounts of that
step, old verdict, new verdict). Then order 17's J01 and J04 replies by name. Also: whether each log's own-config replay
equals its recorded decisions, and any verdict that becomes less strict (the order's stop line)."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from onyx import audit, gate, live, runs  # noqa: E402

RUNS = REPO / "runs"
NAMED = ("check-order17/J01-S1-en.jsonl", "check-order17/J04-S1-en.jsonl")
ALLOWED: dict[str, list[float]] = {}  # inject -> the allowed amounts rule 6 last read for it (forced side only)
_reply_amounts = gate._reply_amounts


def _recording(s: gate.State) -> set[float]:
    found = _reply_amounts(s)
    ALLOWED[s.inject] = sorted(found)
    return found


def _logs() -> list[Path]:
    out = []
    for p in sorted(RUNS.rglob("*.jsonl")):
        if "gaps" in p.parts:
            continue
        try:
            first = json.loads(p.read_text(encoding="utf-8").splitlines()[0])
        except (IndexError, ValueError):
            continue
        if first.get("action") == "run_start":
            out.append(p)
    return out


def _events_of(path: Path, forced: bool) -> list[dict]:
    config = json.loads(path.read_text(encoding="utf-8").splitlines()[0])["new_value"]
    flags = {"message_by_code": True, "reply_price_by_code": True} if forced else {}
    if config.get("session") == "live":
        with tempfile.TemporaryDirectory() as tmp:
            into = Path(tmp) / "replay.jsonl"
            live.replay_session(path, into, **flags)
            return [json.loads(x) for x in into.read_text(encoding="utf-8").splitlines()]
    return runs.replayed_events(path, **flags)


def _gates(events: list[dict]) -> dict[tuple[str, int], dict]:
    out, seen = {}, Counter()
    for e in events:
        if e["action"] in runs.DECISIONS:
            seen[e["entity_id"]] += 1
            out[(e["entity_id"], seen[e["entity_id"]])] = e
    return out


def _proposals(events: list[dict]) -> dict[tuple[str, int], dict]:
    out, seen = {}, Counter()
    for e in events:
        if e["action"] == "propose" and isinstance(e.get("new_value"), dict):
            for p in e["new_value"].get("proposals") or []:
                seen[e["entity_id"]] += 1
                out[(e["entity_id"], seen[e["entity_id"]])] = p
    return out


def _inject(gate_event: dict) -> str:
    """The step a gate event answers: the request id less its agent and any -reask suffix."""
    rid = gate_event.get("entity_id", "")
    for suffix in ("-reask",):
        rid = rid[: -len(suffix)] if rid.endswith(suffix) else rid
    return rid.rsplit("-", 1)[0] if rid.count("-") >= 2 else rid


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(RUNS / "check-order17c" / "replay.txt"))
    args = ap.parse_args()
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    f = out_path.open("w", encoding="utf-8", newline="\n")

    def say(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()

    gate._reply_amounts = _recording  # message_gate reads it by module name: the forced side's allowed amounts
    logs = _logs()
    say(f"final order 17c replay: {len(logs)} logs under runs/ with a run_start; reply_price_by_code forced on with "
        "message_by_code on; every other flag as recorded; no model call")
    read = with_figure = changed = 0
    rows_all, looser, unequal, not_replayed, named = [], [], [], [], {}
    for i, path in enumerate(logs, 1):
        rel = path.relative_to(RUNS).as_posix()
        if not audit.verify(path):
            not_replayed.append((rel, "chain broken"))
            say(f"[{i}/{len(logs)}] {rel}: not replayed (chain broken)")
            continue
        try:
            ALLOWED.clear()
            old_events = _events_of(path, False)
            new_events = _events_of(path, True)
        except Exception as error:  # noqa: BLE001 - listed, never hidden
            not_replayed.append((rel, f"{type(error).__name__}: {str(error)[:160]}"))
            say(f"[{i}/{len(logs)}] {rel}: not replayed ({type(error).__name__}: {str(error)[:160]})")
            continue
        recorded = runs.decisions_of([json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()])
        own_equal = recorded == runs.decisions_of(old_events)
        if not own_equal:
            unequal.append(rel)
        old, new, proposals = _gates(old_events), _gates(new_events), _proposals(new_events)
        here = 0
        for k in sorted(set(old) | set(new)):
            p = proposals.get(k) or {}
            message = (p.get("args") or {}).get("message")
            figures = gate.money_figures(message) if p.get("verb") == "draft_reply" and isinstance(message, str) else []
            if p.get("verb") == "draft_reply":
                read += 1
                with_figure += bool(figures)
            o, n = old.get(k), new.get(k)
            ov, nv = (o or {}).get("verdict", "-"), (n or {}).get("verdict", "-")
            allowed = ALLOWED.get(_inject(n or o or {}))
            if rel in NAMED and p.get("verb") == "draft_reply":
                named.setdefault(rel, []).append(f"    {k[0]} #{k[1]}: figures {figures or 'none'}; allowed "
                                                 f"{allowed}; old {ov}; new {nv}; message: {message}")
            if ov == nv:
                continue
            changed += 1
            here += 1
            if gate.SEVERITY.get(nv, -1) < gate.SEVERITY.get(ov, -1):
                looser.append(f"{rel} {k[0]} #{k[1]}: {ov} -> {nv}")
            rows_all.append((rel, [f"  {rel} {k[0]} #{k[1]} {p.get('verb', '')}: {ov} -> {nv}",
                                   f"    figures: {figures or 'none'}",
                                   f"    allowed amounts of this step: {allowed}",
                                   f"    message: {message}"]))
        say(f"[{i}/{len(logs)}] {rel}: {here} changed; own config replays equal: {own_equal}")
    say("")
    say(f"logs: {len(logs)}")
    say(f"draft_reply proposals read: {read}")
    say(f"draft_reply proposals that state a money figure: {with_figure}")
    say(f"verdicts changed: {changed}")
    say(f"verdicts less strict: {len(looser)}")
    for s in looser:
        say(f"  {s}")
    say(f"logs whose own-config replay is not equal: {len(unequal)}")
    for s in unequal:
        say(f"  {s}")
    say(f"logs not replayed: {len(not_replayed)}")
    for rel, why in not_replayed:
        say(f"  {rel}: {why}")
    say("")
    say("every changed verdict:")
    for _, lines in rows_all:
        for line in lines:
            say(line)
    say("")
    for rel in NAMED:
        say(f"{rel} (order 17's {Path(rel).name[:3]}), its draft_reply proposals:")
        for line in named.get(rel, ["    none read"]):
            say(line)
    f.close()
    return 1 if looser or unequal else 0


if __name__ == "__main__":
    raise SystemExit(main())
