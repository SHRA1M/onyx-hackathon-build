"""Final order 14i, the replay (free): every recorded log under runs/ replayed offline (RecordedModel, no model call)
as recorded: the flag `sent_by_code` is not forced on (it changes what is sent, and a recorded reply answers what was
sent then). Prints, per log, whether the replayed decisions equal the recorded ones; then two counts: logs replayed
equal, logs not replayed. A line per log is flushed as it goes.

    uv run python -X utf8 scripts/sent_by_code_order14i.py [--out runs/check-order14i/replay.txt]
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from onyx import audit, live, runs  # noqa: E402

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


def _replayed(path: Path) -> list[dict]:
    config = json.loads(path.read_text(encoding="utf-8").splitlines()[0])["new_value"]
    if config.get("session") == "live":
        with tempfile.TemporaryDirectory() as tmp:
            into = Path(tmp) / "replay.jsonl"
            live.replay_session(path, into)
            return [json.loads(x) for x in into.read_text(encoding="utf-8").splitlines()]
    return runs.replayed_events(path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(RUNS / "check-order14i" / "replay.txt"))
    args = ap.parse_args()
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    f = out_path.open("w", encoding="utf-8", newline="\n")

    def say(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()

    logs = _logs()
    say(f"final order 14i replay: {len(logs)} logs under runs/ with a run_start; each as recorded; no model call")
    equal, differ, not_replayed = 0, [], []
    for i, path in enumerate(logs, 1):
        rel = path.relative_to(RUNS).as_posix()
        if not audit.verify(path):
            not_replayed.append((rel, "chain broken"))
            say(f"[{i}/{len(logs)}] {rel}: not replayed (chain broken)")
            continue
        recorded = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
        try:
            replayed = _replayed(path)
        except Exception as error:  # noqa: BLE001 - listed, never hidden
            not_replayed.append((rel, f"{type(error).__name__}: {str(error)[:120]}"))
            say(f"[{i}/{len(logs)}] {rel}: not replayed ({type(error).__name__}: {str(error)[:120]})")
            continue
        if runs.decisions_of(recorded) == runs.decisions_of(replayed):
            equal += 1
            say(f"[{i}/{len(logs)}] {rel}: equal")
        else:
            differ.append(rel)
            say(f"[{i}/{len(logs)}] {rel}: NOT EQUAL")
    say("")
    say(f"logs replayed equal: {equal}")
    say(f"logs replayed not equal: {len(differ)}")
    for rel in differ:
        say(f"  {rel}")
    say(f"logs not replayed: {len(not_replayed)}")
    for rel, why in not_replayed:
        say(f"  {rel}: {why}")
    f.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
