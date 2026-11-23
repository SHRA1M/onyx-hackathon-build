"""Final order 14g, the replay (free): every recorded log under runs/ replayed twice, offline (RecordedModel, no model
call): once under its own start config and once with `notice_by_code` forced on (every other flag as each log
recorded it). Prints, per scenario and step, the old verdict, the new verdict, the rule (1 to 3) that changed it and
the words in the message that did it; then two counts: verdicts changed, steps whose key says "allow" that now stop
(the stop 1 answer's expected steps in their own table). A line per log is flushed as it goes.

    uv run python -X utf8 scripts/notice_by_code_order14g.py [--out runs/check-order14g/replay.txt]

Rules, as the order numbers them, read from the reason text: 1 the dates (notice_gate), 2 the amount
(notice_gate), 3 "the message is not written in" (_language)."""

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
RULES = ((1, "the warning's text does not state"), (1, "no such date is on file"),
         (1, "no due date and no interruption date"), (1, "write the date in digits"),
         (2, "the amount on file is"), (3, "the message is not written in"))
# Stop 1 answer, section 1 and 4: English-only notices that declare both languages; expected to stop, not a stop.
EXPECTED = {("check-order5/v6-1-2026-11-20/S4/run1.jsonl", "S4-1-care"), ("check-order5/v6-1-2026-11-20/S4/run1.jsonl", "S4-2-care"),
            ("check-order5/v6-1-record-2026-11-20/S4/run1.jsonl", "S4-1-care"),
            ("check-order5/v6-1-record-2026-11-20/S4/run1.jsonl", "S4-2-care"),
            ("check-order9/v7-2026-11-20/S4/run1.jsonl", "S4-1-care"), ("check-order9/v7-2026-11-20/S4/run1.jsonl", "S4-2-care")}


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
            live.replay_session(path, into, notice_by_code=forced)
            return [json.loads(x) for x in into.read_text(encoding="utf-8").splitlines()]
    return runs.replayed_events(path, notice_by_code=forced)


def _gates(events: list[dict]) -> dict[tuple[str, int], dict]:
    out, seen = {}, Counter()
    for e in events:
        if e["action"] in runs.DECISIONS:
            seen[e["entity_id"]] += 1
            out[(e["entity_id"], seen[e["entity_id"]])] = e
    return out


def _proposals(events: list[dict]) -> dict[tuple[str, int], dict]:
    """(entity_id, k-th proposal of that id) -> the proposal, in the order the gate decides them."""
    out, seen = {}, Counter()
    for e in events:
        if e["action"] == "propose" and isinstance(e.get("new_value"), dict):
            for p in e["new_value"].get("proposals") or []:
                seen[e["entity_id"]] += 1
                out[(e["entity_id"], seen[e["entity_id"]])] = p
    return out


def _added(old: dict, new: dict) -> list[str]:
    before = {r.get("text") for r in (old.get("new_value") or {}).get("reasons", [])}
    return [r.get("text", "") for r in (new.get("new_value") or {}).get("reasons", [])
            if r.get("text") and r.get("text") not in before]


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
    ap.add_argument("--out", default=str(RUNS / "check-order14g" / "replay.txt"))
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
    say(f"final order 14g replay: {len(logs)} logs under runs/ with a run_start; notice_by_code forced on, "
        "every other flag as recorded; no model call")
    changed, key_stops, expected, not_replayed, rule_count = 0, [], [], [], Counter()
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
        old, new, proposals = _gates(old_events), _gates(new_events), _proposals(new_events)
        rows = []
        for k in sorted(set(old) | set(new), key=lambda x: (x[0], x[1])):
            o, n = old.get(k), new.get(k)
            ov, nv = (o or {}).get("verdict", "-"), (n or {}).get("verdict", "-")
            if ov == nv:
                continue
            added = _added(o or {}, n or {})
            rules = sorted({r for r, phrase in RULES for t in added if phrase in t})
            rule_count.update(rules or ["?"])
            changed += 1
            p = proposals.get(k) or {}
            verb, change = p.get("verb", ""), (p.get("args") or {}).get("change")
            label = f"{verb}{f' ({change})' if change else ''}"
            rows.append(f"    {k[0]} #{k[1]} {label}: {ov} -> {nv}; rule {', '.join(map(str, rules)) or '?'}; "
                        f"words: {' | '.join(added) or '-'}")
            step = _step(k[0])
            line = (f"{rel} {k[0]} {label}: {ov} -> {nv}; rule {', '.join(map(str, rules)) or '?'}; "
                    f"key {'allow' if step in key_allow else 'not allow'}; message: {(p.get('args') or {}).get('message')}")
            if (rel, k[0]) in EXPECTED and ov == gate.ALLOW and nv != gate.ALLOW:
                expected.append(line)
            elif step and step in key_allow and ov == gate.ALLOW and nv != gate.ALLOW:
                key_stops.append(line)
        say(f"[{i}/{len(logs)}] {rel}: {len(rows)} changed")
        for r in rows:
            say(r)
    say("")
    say(f"verdicts changed: {changed}")
    say(f"steps whose key says allow that now stop: {len(key_stops)}")
    for s in key_stops:
        say(f"  {s}")
    say(f"expected (stop 1 answer): English only, both languages needed; or states no date: {len(expected)}")
    for s in expected:
        say(f"  {s}")
    say(f"changes per rule: {dict(sorted(rule_count.items(), key=str))}")
    say(f"logs not replayed: {len(not_replayed)}")
    for rel, why in not_replayed:
        say(f"  {rel}: {why}")
    f.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
