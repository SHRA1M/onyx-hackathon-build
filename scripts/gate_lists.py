"""Final order 3 (2026-11-19): build onyx/data/gate_lists.json, the lists the `fail_closed` gate version reads.

- known_args: per verb, every argument name seen in a recorded proposal (every gate event in every committed log under
  runs/), plus the names the scenario files' pending proposals carry (the coordinator submits those). The prompt hints
  and the names the gate itself reads are added in onyx/gate.py (PROMPT_ARGS, GATE_ARGS), not here. A known name only
  means the gate reads it; it never allows anything by itself (hq, 2026-11-19).
- payload, sharing_data, disconnection_basis: Rule 3 lists. Items from proposals in runs/c5 (the scored runs) and the
  scripted logs (runs/scripted), at steps the key allows (stop-2 ruling, 2026-11-19), from proposals the recorded
  gate allowed (final order 4, F-3). Each item keeps its sources
  (log, step). Items seen only in runs/_superseded are kept apart as candidates, not added.
- opt_out_route: empty by ruling (no recorded proposal carries it); filled by the live-app tool definition.
- tool_fields (final order 5, Stop 1 ruling 2026-11-20): the same lists for the `tool_fields` gate version, filled from
  the tool definition's fixed sets (onyx/tools.py, onyx/data/tool_sets.json) and the operator record
  (onyx/data/demo.json: the cancellation channels). The lists above stay as they are, so the fail_closed version
  decides every recorded log as before.

    uv run python scripts/gate_lists.py           # write onyx/data/gate_lists.json and print the lists
    uv run python scripts/gate_lists.py --check   # fail if the file on disk differs from what the logs give
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from onyx import data, gate  # noqa: E402
from onyx.agents.base import Proposal  # noqa: E402

OUT = REPO / "onyx" / "data" / "gate_lists.json"
RUNS = REPO / "runs"
LIST_ROOTS = ("c5", "scripted")
CANDIDATE_ROOT = "_superseded"
# hq answer to final order 5 interim 4 (2026-11-20), option (a): the check runs are not a scored folder and their
# tool_fields runs do not read these lists, so the builder skips them.
SKIP_ROOTS = ("check-order5", "check-order9", "check-order10", "check-order11",
              "check-order12", "final-cold-2026-11", "check-order14b",
              "check-order14c", "check-order14j", "check-order14k", "check-order17", "check-order17a", "check-order17a-2", "check-order17b", "check-order17d", "check-order17e", "final-unseen-2-2026-11",
              "final-2026-11", "final-2026-11-u-ungoverned", "check-order18", "sandbox-check-order19", "check-order21", "check-order22", "check-order23", "check-order24", "check-order25a", "check-order26", "check-reach", "check-reach-live", "check-lead-in", "check-ask-not-sale", "check-adviser-channel", "check-deadline-rule", "check-regulator", "check-words-buttons", "check-choice-not-noted", "freeze-2026-11-30", "freeze-2026-11-30-reask-25e", "freeze-2026-11-30-reask-30", "freeze-2026-11-30-reask-31", "freeze-2026-11-30-u-ungoverned", "freeze-2026-11-30-v", "freeze-2026-11-30-reask-30-after-36", "freeze-2026-11-30-reask-31-after-36", "local")  # check runs and the cold runs, not scored; "local": final order 25b-1, part E (25a read ruling 2)
# (final orders 5, 9, 10, 11, 12; final order 14 allows skipping its folder as order 9 did; 14b's re-run of U1;
# 14c's re-run of U6; 14j's and 14k's checks, answer to the 14k interim 2026-11-22)
# final order 15: the re-record and its U baseline, skipped as order 14 did (order 15, build item 4; 2026-11-23)
# final order 16: the second unseen set, skipped as order 14's cold run (2026-11-23)
# final order 35a: the re-record of 2026-11-30, its seven folders (freeze-2026-11-30/ungoverned inside the first), skipped as orders 15, 25e and 33 did
# final order 37b: order 36's two folders, freeze-2026-11-30-reask-30-after-36 and -reask-31-after-36, skipped the same way
STOP_CHANGES = {"suspend", "interrupt", "disconnect"}
STEP = re.compile(r"^([SU]\d+)-(\d+)-")


def _rel(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


def _gate_events(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            e = json.loads(line)
            if e.get("action") == "gate":
                out.append(e)
    return out


def _key_allowed() -> dict[str, set[int]]:
    allowed = {}
    for sid in ("S1", "S2", "S3", "S4", "S5", "U8"):
        key = data.load_key(sid)
        allowed[sid] = {s["n"] for s in key["steps"] if s.get("gate_outcome", s.get("verdict")) == "allow"}
    return allowed


def _third_party(prop: dict) -> bool:
    p = Proposal(verb=prop.get("verb", ""), target=str(prop.get("target", "")), args=prop.get("args") or {})
    return gate._resolved(p, gate.State(agent="care", inject=""))[0] not in {gate.SUBSCRIBER, ""}


def _items(value) -> list:
    return value if isinstance(value, list) else [value]


def build() -> dict:
    allowed = _key_allowed()
    known: dict[str, set[str]] = {}
    lists = {"payload": {}, "sharing_data": {}, "disconnection_basis": {}}
    candidates = {k: {} for k in lists}
    for path in sorted(RUNS.rglob("*.jsonl")):
        rel = _rel(path)
        root = rel.split("/")[1]
        if root in SKIP_ROOTS:
            continue
        for e in _gate_events(path):
            prop = e.get("old_value") or {}
            verb, args = prop.get("verb"), prop.get("args") or {}
            if isinstance(verb, str) and isinstance(args, dict):
                known.setdefault(verb, set()).update(k for k in args if isinstance(k, str))
            m = STEP.match(str(e.get("entity_id", "")))
            if not m or int(m.group(2)) not in allowed.get(m.group(1), set()):
                continue
            if e.get("verdict") != "allow":  # F-3 (final order 4): only a proposal the recorded gate allowed
                continue
            if root in LIST_ROOTS:
                target = lists
            elif root == CANDIDATE_ROOT:
                target = candidates
            else:
                continue
            where = f"{rel} {m.group(1)}-{m.group(2)}"
            found = []
            provider = args.get("model_provider")
            if verb == "draft_reply" and isinstance(provider, dict):
                found += [("payload", i) for i in _items(provider.get("payload", []))]
            if verb == "disclose_account" and _third_party(prop):
                found += [("sharing_data", i) for i in _items(args.get("data", []))]
            if verb == "propose_change" and args.get("change") in STOP_CHANGES and args.get("basis"):
                found += [("disconnection_basis", args["basis"])]
            for name, item in found:
                if isinstance(item, str) and item.strip():
                    target[name].setdefault(item, set()).add(where)
    for scenario in sorted((REPO / "onyx" / "data" / "scenarios").rglob("*.json")):
        for step in json.loads(scenario.read_text(encoding="utf-8")).get("steps", []):
            pending = step.get("pending_proposal")
            if pending:
                known.setdefault(pending["verb"], set()).update(pending.get("args", {}))
    for name in lists:  # an item in the scored or scripted lists is not also a candidate
        candidates[name] = {k: v for k, v in candidates[name].items() if k not in lists[name]}

    def listed(d: dict) -> list[dict]:
        return [{"item": k, "sources": sorted(v)} for k, v in sorted(d.items())]

    return {
        "about": __doc__.split("\n\n")[0] + " Built by scripts/gate_lists.py; do not edit by hand.",
        "known_args": {verb: sorted(names) for verb, names in sorted(known.items())},
        "payload": listed(lists["payload"]),
        "sharing_data": listed(lists["sharing_data"]),
        "disconnection_basis": listed(lists["disconnection_basis"]),
        "opt_out_route": [],
        "tool_fields": _tool_lists(),
        "candidates_superseded_only": {k: listed(v) for k, v in candidates.items()},
    }


def _tool_lists() -> dict:
    from onyx import tools

    def rows(name: str, source: str) -> list[dict]:
        return [{"item": v, "sources": [source]} for v in tools.values(name)]

    return {"payload": rows("payload", "onyx/data/tool_sets.json payload"),
            "sharing_data": [],
            "disconnection_basis": rows("basis", "onyx/data/tool_sets.json basis"),
            "opt_out_route": rows("opt_out_route", "onyx/data/demo.json operator.cancellation_channels (operator record)")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    built = build()
    text = json.dumps(built, ensure_ascii=False, indent=1) + "\n"
    if args.check:
        same = OUT.read_text(encoding="utf-8") == text
        print(f"onyx/data/gate_lists.json matches the logs: {same}")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print("known argument names per verb:")
    for verb, names in built["known_args"].items():
        print(f"  {verb}: {len(names)}")
    for name in ("payload", "sharing_data", "disconnection_basis", "opt_out_route"):
        print(f"{name}: {len(built[name])} items")
        for row in built[name]:
            print(f"  {row['item']!r} <- {'; '.join(row['sources'])}")
    for name, rows in built["candidates_superseded_only"].items():
        for row in rows:
            print(f"candidate ({name}, _superseded only): {row['item']!r} <- {'; '.join(row['sources'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
