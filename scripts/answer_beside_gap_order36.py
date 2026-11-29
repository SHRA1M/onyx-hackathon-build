"""Final order 36 (hq final-order-36-answer-beside-gap-2026-11-29.md): the fit check's counts and the order's prints, read
from the chat logs by code. No model call. The builder judges no answer; the prints are for Fable to read against the key.

    uv run python -X utf8 scripts/answer_beside_gap_order36.py --fit5      # fit check 5, over the order 35b folders

Operator, subscribers and numbers are synthetic.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
BEFORE = (REPO / "runs" / "freeze-2026-11-30-reask-30", REPO / "runs" / "freeze-2026-11-30-reask-31")
AFTER = (REPO / "runs" / "freeze-2026-11-30-reask-30-after-36", REPO / "runs" / "freeze-2026-11-30-reask-31-after-36")


def chat_logs(folder: Path) -> list[Path]:
    """The chat logs of a folder: chat-*.jsonl at its top level (gaps/, _died/ and the server logs left out)."""
    return sorted(folder.glob("chat-*.jsonl"))


def events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def ask_labels(folder: Path) -> dict[str, list[str]]:
    """Each chat log's asks in order, from the folder's asks.jsonl (its `q`)."""
    out: dict[str, list[str]] = {}
    path = folder / "asks.jsonl"
    if path.exists():
        for row in events(path):
            out.setdefault(row["log"], []).append(str(row.get("q", "")))
    return out


def ask_of(asks: list[str], step: str) -> str:
    """The ask a step answers: step 2 is the chat's first ask (step 1 is the customer's opening message)."""
    i = int(step.rsplit("-", 1)[-1]) - 2
    return asks[i] if 0 <= i < len(asks) else "?"


def adviser_replies(path: Path) -> list[dict[str, Any]]:
    """One row per adviser reply in a chat log, in order: its step, the verbs the gate judged with each verdict, whether
    the model put INSUFFICIENT_EVIDENCE first, the step's abstain event (or None) and its answer event (or None)."""
    ev = events(path)
    rows: list[dict[str, Any]] = []
    by_rid: dict[str, dict[str, Any]] = {}
    for e in ev:
        rid = str(e.get("entity_id"))
        if e["action"] == "propose" and e.get("actor") == "adviser":
            chain = (e.get("new_value") or {}).get("reasoning_chain") or []
            row = {"rid": rid, "step": rid.removesuffix("-adviser"), "gates": [], "ie_first": chain[:1] ==
                   ["INSUFFICIENT_EVIDENCE"], "abstain": None, "beside": None}
            by_rid[rid] = row
            rows.append(row)
        elif e["action"] == "gate" and rid in by_rid:
            by_rid[rid]["gates"].append({"verb": (e.get("old_value") or {}).get("verb"), "verdict": e.get("verdict"),
                                         "seq": e.get("seq")})
        elif e["action"] == "abstain" and e.get("actor") == "adviser":
            for row in rows:
                if row["step"] == rid and row["abstain"] is None:
                    row["abstain"] = e
        elif e["action"] == "answer_beside_gap":
            for row in rows:
                if row["step"] == rid and row["beside"] is None:
                    row["beside"] = e
    return rows


def cite_and_gap(row: dict[str, Any]) -> bool:
    verbs = [g["verb"] for g in row["gates"]]
    return "flag_gap" in verbs and any(v != "flag_gap" for v in verbs)


def fit5() -> int:
    found = []
    total = 0
    for folder in BEFORE:
        labels = ask_labels(folder)
        for path in chat_logs(folder):
            total += 1
            asks = labels.get(path.name, [])
            for row in adviser_replies(path):
                if cite_and_gap(row) and row["abstain"] is not None:
                    q = ask_of(asks, row["step"])
                    found.append((folder.name, path.name, q, row["step"],
                                  ", ".join(f"{g['verb']} {g['verdict']}" for g in row["gates"]),
                                  "INSUFFICIENT_EVIDENCE first" if row["ie_first"] else "not first"))
    print(f"fit 5: {total} chat logs read")
    for f in found:
        print("  " + " | ".join(f))
    print(f"fit 5: adviser replies with a non-flag_gap proposal and a flag_gap that ended in abstain: {len(found)} "
          f"(expected 15); INSUFFICIENT_EVIDENCE first in {sum(f[5] != 'not first' for f in found)}")
    return len(found)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fit5", action="store_true")
    args = parser.parse_args()
    if args.fit5:
        fit5()


if __name__ == "__main__":
    main()
