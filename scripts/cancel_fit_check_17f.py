"""Final order 17f, fit-check line 3 (free, no model call): over every recorded log under runs/ with a run_start,
replayed offline under its own start config, each ALLOWED `propose_change` whose change reads as `cancel`, on a step
whose sender is not the subscriber. One line per log, flushed as it goes.

    uv run python -X utf8 scripts/cancel_fit_check_17f.py [--out runs/check-order17f/fit-check-3.txt]
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from onyx import audit, gate, live, runs  # noqa: E402

RUNS = REPO / "runs"
SEEN: list[tuple[str, str, str]] = []  # (inject, sender, verdict) of each allowed cancel off a subscriber step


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


def _wrap(decide):
    def wrapped(proposal, state, kb=None):
        verdict = decide(proposal, state, kb)
        args = proposal.args if isinstance(getattr(proposal, "args", None), dict) else {}
        if (proposal.verb == "propose_change" and gate._word(args.get("change")) == "cancel"
                and not gate.started_by_subscriber(state) and verdict.verdict == gate.ALLOW):
            SEEN.append((state.inject, state.sender or "(none)", verdict.verdict))
        return verdict
    return wrapped


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(RUNS / "check-order17f" / "fit-check-3.txt"))
    args = ap.parse_args()
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    f = out_path.open("w", encoding="utf-8", newline="\n")

    def say(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()

    gate.decide = _wrap(gate.decide)  # the coordinator binds gate.decide at construction, so this is seen
    logs = _logs()
    say(f"final order 17f fit-check 3: {len(logs)} logs; own config; allowed cancels on a step not sent by the subscriber")
    found = []
    for i, path in enumerate(logs, 1):
        rel = path.relative_to(RUNS).as_posix()
        SEEN.clear()
        try:
            if not audit.verify(path):
                say(f"[{i}/{len(logs)}] {rel}: not replayed (chain broken)")
                continue
            config = json.loads(path.read_text(encoding="utf-8").splitlines()[0])["new_value"]
            if config.get("session") == "live":
                with tempfile.TemporaryDirectory() as tmp:
                    live.replay_session(path, Path(tmp) / "replay.jsonl")
            else:
                runs.replayed_events(path)
        except Exception as error:  # noqa: BLE001 - listed, never hidden
            say(f"[{i}/{len(logs)}] {rel}: not replayed ({type(error).__name__}: {str(error)[:160]})")
            continue
        for inject, sender, verdict in SEEN:
            found.append(f"  {rel}: step {inject}, sender {sender}, {verdict}")
        say(f"[{i}/{len(logs)}] {rel}: {len(SEEN)} found")
    say("")
    say(f"allowed cancels on a step not sent by the subscriber: {len(found)}")
    for line in found:
        say(line)
    f.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
