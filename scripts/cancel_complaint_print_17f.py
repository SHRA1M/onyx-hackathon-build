"""Final order 17f, the print (free, no model call): for every proposal in the 40 V logs of order 16, the recorded
verdict and the verdict with `cancel_by_subscriber` and `complaint_to_subscriber` both on, where they differ. Never a
result: the V first results stand. A line per log, flushed as it goes.

    uv run python -X utf8 scripts/cancel_complaint_print_17f.py [--out runs/check-order17f/prints.txt]

Exit 1 when any verdict turns to ALLOW (the order's stop line) or a log does not replay equal. A block turned to a
hold is rule B's purpose and is listed, not a stop."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from onyx import audit, gate, runs  # noqa: E402

V_ROOT = REPO / "runs" / "final-unseen-2-2026-11"


def _gates(events: list[dict]) -> dict[tuple[str, int], dict]:
    out, seen = {}, Counter()
    for e in events:
        if e["action"] in runs.DECISIONS:
            seen[e["entity_id"]] += 1
            out[(e["entity_id"], seen[e["entity_id"]])] = e
    return out


def _reasons(e: dict | None) -> list[str]:
    nv = (e or {}).get("new_value") or {}
    return [f"{r.get('gate')}: {r.get('text')}" for r in nv.get("reasons", []) if isinstance(r, dict)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(REPO / "runs" / "check-order17f" / "prints.txt"))
    args = ap.parse_args()
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    f = out_path.open("w", encoding="utf-8", newline="\n")

    def say(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()

    logs = sorted(p for p in V_ROOT.rglob("run*.jsonl") if "gaps" not in p.parts)
    say(f"final order 17f print: {len(logs)} V logs (order 16); recorded verdict vs cancel_by_subscriber and "
        "complaint_to_subscriber both on; no model call. Never a result: the V first results stand.")
    changed, looser, softened, unequal, rows = 0, [], [], [], []
    for i, path in enumerate(logs, 1):
        rel = path.relative_to(REPO / "runs").as_posix()
        if not audit.verify(path):
            unequal.append(f"{rel}: chain broken")
            say(f"[{i}/{len(logs)}] {rel}: chain broken")
            continue
        recorded_events = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
        own = runs.replayed_events(path)
        if runs.decisions_of(recorded_events) != runs.decisions_of(own):
            unequal.append(rel)
        new = _gates(runs.replayed_events(path, cancel_by_subscriber=True, complaint_to_subscriber=True))
        old = _gates(recorded_events)
        here = 0
        for k in sorted(set(old) | set(new)):
            ov, nv = (old.get(k) or {}).get("verdict", "-"), (new.get(k) or {}).get("verdict", "-")
            if ov == nv:
                continue
            here += 1
            changed += 1
            if (ov, nv) == (gate.BLOCK, gate.HOLD):
                softened.append(f"{rel} {k[0]} #{k[1]}")
            elif nv == gate.ALLOW or gate.SEVERITY.get(nv, -1) < gate.SEVERITY.get(ov, -1):
                looser.append(f"{rel} {k[0]} #{k[1]}: {ov} -> {nv}")
            rows.append(f"  {rel} {k[0]} #{k[1]}: recorded {ov} -> both flags on {nv}")
            rows.extend(f"    now: {r}" for r in _reasons(new.get(k)) if r.startswith(("cancel_sender_gate",
                                                                                         "recipient_gate")))
        say(f"[{i}/{len(logs)}] {rel}: {here} changed")
    say("")
    say(f"logs: {len(logs)}")
    say(f"verdicts changed: {changed}")
    say(f"block turned to hold (rule B): {len(softened)}")
    say(f"verdicts turned to ALLOW or otherwise less strict: {len(looser)}")
    for s in looser:
        say(f"  {s}")
    say(f"logs whose own-config replay is not equal: {len(unequal)}")
    for s in unequal:
        say(f"  {s}")
    say("")
    say("every changed verdict:")
    for line in rows:
        say(line)
    f.close()
    return 1 if looser or unequal else 0


if __name__ == "__main__":
    raise SystemExit(main())
