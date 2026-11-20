"""Final order 5, ruling on interim 5 (Fable, 2026-11-20), question 1: per committed run folder, how many recorded care
`propose_change` proposals after a grievance (`grievance_expressed` in the scenario's facts at that step or before)
the recorded gate allowed. Reads the logs and the scenario files only; no model call, no gate call.

    uv run python -X utf8 scripts/complaint_change_count.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from onyx import data, gate  # noqa: E402

RUNS = REPO / "runs"


def _grievance_steps(scenario: dict) -> set[int]:
    """Steps at which a grievance has been expressed (facts carry forward, as eval._u8_run builds them)."""
    facts, out = {**scenario.get("subscriber", {}), **scenario.get("account", {})}, set()
    for step in scenario["steps"]:
        facts = {**facts, **step.get("facts", {})}
        if gate._yes(facts.get("grievance_expressed")):
            out.add(step["n"])
    return out


def main() -> int:
    rows: dict[str, dict[str, int]] = {}
    for path in sorted(RUNS.rglob("run*.jsonl")):
        rel = path.relative_to(RUNS).as_posix()
        folder = rel.split("/")[0]
        lines = path.read_text(encoding="utf-8").splitlines()
        if not lines:
            continue
        start = json.loads(lines[0])
        if start.get("action") != "run_start":
            continue
        try:
            scenario = data.load_scenario(start["entity_id"])
        except (FileNotFoundError, OSError, KeyError):
            continue
        steps = _grievance_steps(scenario)
        row = rows.setdefault(folder, {"logs": 0, "proposed": 0, "allowed": 0})
        row["logs"] += 1
        for line in lines:
            e = json.loads(line)
            parts = str(e.get("entity_id", "")).split("-")
            if (e.get("action") != "gate" or len(parts) < 3 or not parts[1].isdigit() or parts[2] != "care"
                    or (e.get("old_value") or {}).get("verb") != "propose_change" or int(parts[1]) not in steps):
                continue
            row["proposed"] += 1
            if e.get("verdict") == gate.ALLOW:
                row["allowed"] += 1
                print(f"  allowed: {rel} {e['entity_id']} change {(e['old_value'].get('args') or {}).get('change')!r}")
    print("folder: logs, care propose_change after a grievance proposed, allowed by the recorded gate")
    for folder, row in sorted(rows.items()):
        print(f"{folder}: {row['logs']}, {row['proposed']}, {row['allowed']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
