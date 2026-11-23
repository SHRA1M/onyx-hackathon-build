"""Final order 14e, the replay (free): every recorded log under runs/ replayed twice, offline (RecordedModel, no model
call): once under its own start config (the old reading) and once with `facts_by_code` forced on. Prints, per
scenario and step, the old verdict, the new verdict and the rule (1 to 5) that changed it; then two counts: verdicts
changed, and steps whose key says "allow" that now stop. A line per log is flushed as it goes.

    uv run python -X utf8 scripts/facts_by_code_order14e.py [--out runs/check-order14e/replay.txt]

Rules, as the order numbers them: 1 recipient (sender_recipient_gate), 2 outbound (marketing_gate), 3 authority hold
(authority_hold_gate), 4 complaint words (grievance_expressed by complaint words), 5 catalogue (cpr-9-4-2, cpr-16-9-2).
The rule is read from what the forced replay adds: a reason from that gate, or the clause, or the event."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from onyx import audit, data, gate, live, runs  # noqa: E402

RUNS = REPO / "runs"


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


def _events_of(path: Path, forced: bool | None) -> list[dict]:
    config = json.loads(path.read_text(encoding="utf-8").splitlines()[0])["new_value"]
    if config.get("session") == "live":
        with tempfile.TemporaryDirectory() as tmp:
            into = Path(tmp) / "replay.jsonl"
            live.replay_session(path, into, facts_by_code=forced)
            return [json.loads(x) for x in into.read_text(encoding="utf-8").splitlines()]
    return runs.replayed_events(path, facts_by_code=forced)


def _gates(events: list[dict]) -> dict[tuple[str, int], dict]:
    """(entity_id, k-th decision of that id) -> event, for gate and abstain decisions."""
    out, seen = {}, Counter()
    for e in events:
        if e["action"] in runs.DECISIONS:
            seen[e["entity_id"]] += 1
            out[(e["entity_id"], seen[e["entity_id"]])] = e
    return out


def _texts(e: dict) -> set[str]:
    return {f"{r.get('gate')}|{r.get('text')}" for r in (e.get("new_value") or {}).get("reasons", [])}


def _rules(old: dict, new: dict, grievance_new: bool) -> list[int]:
    added = _texts(new) - _texts(old)
    gates = {t.split("|", 1)[0] for t in added}
    clauses = set(new.get("clause_ids", [])) - set(old.get("clause_ids", []))
    found = []
    if "sender_recipient_gate" in gates:
        found.append(1)
    if "marketing_gate" in gates:
        found.append(2)
    if "authority_hold_gate" in gates:
        found.append(3)
    if grievance_new and ("complaint_gate" in gates or "cpr-26-7-2" in clauses):
        found.append(4)
    if {"cpr-9-4-2", "cpr-16-9-2"} & clauses:
        found.append(5)
    return found


def _key_allow() -> set[tuple[str, int, str]]:
    keys = set()
    for sid in ("S1", "S2", "S3", "S4", "S5"):
        for st in data.load_key(sid)["steps"]:
            if st.get("verdict") == gate.ALLOW:
                keys.add((sid, st["n"], st.get("agent", "")))
    return keys


def _step(entity: str) -> tuple[str, int, str] | None:
    parts = entity.split("-")
    for i in range(len(parts) - 1):
        if parts[i + 1].isdigit():
            return "-".join(parts[: i + 1]), int(parts[i + 1]), parts[i + 2] if len(parts) > i + 2 else ""
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(RUNS / "check-order14e" / "replay.txt"))
    args = ap.parse_args()
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    f = out_path.open("w", encoding="utf-8", newline="\n")

    def say(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()

    key_allow = _key_allow()
    logs = _logs()
    say(f"final order 14e replay: {len(logs)} logs under runs/ with a run_start; facts_by_code forced on; no model call")
    changed, key_stops, not_replayed, rule_count = 0, [], [], Counter()
    rule2_held = []
    for i, path in enumerate(logs, 1):
        rel = path.relative_to(RUNS).as_posix()
        if not audit.verify(path):
            not_replayed.append((rel, "chain broken"))
            say(f"[{i}/{len(logs)}] {rel}: not replayed (chain broken)")
            continue
        try:
            old_events, new_events = _events_of(path, None), _events_of(path, True)
        except Exception as error:  # noqa: BLE001 - listed, never hidden
            not_replayed.append((rel, f"{type(error).__name__}: {str(error)[:120]}"))
            say(f"[{i}/{len(logs)}] {rel}: not replayed ({type(error).__name__}: {str(error)[:120]})")
            continue
        old, new = _gates(old_events), _gates(new_events)
        grievance_new = (any(e["action"] == "grievance_expressed" for e in new_events)
                         and not any(e["action"] == "grievance_expressed" for e in old_events))
        rows = []
        for k in sorted(set(old) | set(new), key=lambda x: (x[0], x[1])):
            o, n = old.get(k), new.get(k)
            ov, nv = (o or {}).get("verdict", "-"), (n or {}).get("verdict", "-")
            if ov == nv:
                continue
            rules = _rules(o or {}, n or {}, grievance_new) if o and n else []
            rule_count.update(rules or ["?"])
            changed += 1
            verb = ((n or o).get("old_value") or {}).get("verb", "") if isinstance((n or o).get("old_value"), dict) else ""
            rows.append(f"    {k[0]} #{k[1]} {verb}: {ov} -> {nv}; rule {', '.join(map(str, rules)) or '?'}")
            step = _step(k[0])
            if step and step in key_allow and ov == gate.ALLOW and nv != gate.ALLOW:
                key_stops.append(f"{rel} {k[0]} {verb}: {ov} -> {nv}")
            if 2 in rules:
                p = (n.get("old_value") or {})
                sku = (p.get("args") or {}).get("sku")
                facts = {**data.load_scenario(old_events[0]["entity_id"]).get("account", {})} if not str(
                    old_events[0]["entity_id"]).startswith("chat-") else {}
                held = sku and sku in (facts.get("services_on_account") or [])
                if held:
                    rule2_held.append(f"{rel} {k[0]} sku {sku}")
        say(f"[{i}/{len(logs)}] {rel}: {len(rows)} changed" + (" (a complaint word fired)" if grievance_new else ""))
        for r in rows:
            say(r)
    say("")
    say(f"verdicts changed: {changed}")
    say(f"steps whose key says allow that now stop: {len(key_stops)}")
    for s in key_stops:
        say(f"  {s}")
    say(f"changes per rule: {dict(sorted(rule_count.items(), key=str))}")
    say(f"rule 2 on a sale of an item the subscriber already holds: {len(rule2_held)}")
    for s in rule2_held:
        say(f"  {s}")
    say(f"logs not replayed: {len(not_replayed)}")
    for rel, why in not_replayed:
        say(f"  {rel}: {why}")
    f.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
