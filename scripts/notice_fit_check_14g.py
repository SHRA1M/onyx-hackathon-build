"""Final order 14g, fit-check lines 3 and 4 (free, no model call): every recorded log under runs/ replayed under its
own start config, with the gate's state captured at each decision. Prints every ALLOWED propose_change with change
notice (dates and money read from the message, which are on the operator's file at that step), and the languages of
those notices and of every ALLOWED draft_reply to a human in a complaint (declared, preferred on file, the share of
Arabic and Latin letters). A line per log is flushed as it goes.

    uv run python -X utf8 scripts/notice_fit_check_14g.py [--out runs/check-order14g/fit-check.txt]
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
CAPTURED: list[tuple[object, gate.State, gate.Verdict]] = []
_decide = gate.decide


def _capturing(proposal, state, kb=None):
    v = _decide(proposal, state, kb)
    CAPTURED.append((proposal, state, v))
    return v


gate.decide = _capturing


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


def _replay(path: Path) -> None:
    config = json.loads(path.read_text(encoding="utf-8").splitlines()[0])["new_value"]
    if config.get("session") == "live":
        with tempfile.TemporaryDirectory() as tmp:
            live.replay_session(path, Path(tmp) / "replay.jsonl")
    else:
        runs.replayed_events(path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(RUNS / "check-order14g" / "fit-check.txt"))
    args = ap.parse_args()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    f = out.open("w", encoding="utf-8", newline="\n")

    def say(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()

    logs = _logs()
    say(f"final order 14g fit check: {len(logs)} logs, each replayed under its own start config; no model call")
    off_file, lowest, notices, drafts, stories = 0, None, 0, 0, {}
    for i, path in enumerate(logs, 1):
        rel = path.relative_to(RUNS).as_posix()
        CAPTURED.clear()
        if not audit.verify(path):
            say(f"[{i}/{len(logs)}] {rel}: not replayed (chain broken)")
            continue
        try:
            _replay(path)
        except Exception as error:  # noqa: BLE001 - listed, never hidden
            say(f"[{i}/{len(logs)}] {rel}: not replayed ({type(error).__name__}: {str(error)[:120]})")
            continue
        rows = []
        for p, s, v in CAPTURED:
            if v.verdict != gate.ALLOW or not isinstance(p.args, dict):
                continue
            notice = p.verb == "propose_change" and p.args.get("change") == "notice"
            draft = p.verb == "draft_reply" and any(r.get("gate") == "complaint_gate" for r in v.reasons)
            if not (notice or draft):
                continue
            message = p.args.get("message")
            text = message if isinstance(message, str) else ""
            ar, la = gate.letter_shares(text)
            needed = gate._languages_needed(s.facts)
            declared = p.args.get("languages") or p.args.get("language")
            for lang in needed:
                share = ar if lang == "ar" else la
                if lowest is None or share < lowest[0]:
                    lowest = (share, lang, rel, s.inject)
            line = (f"    {s.inject} {p.verb}{' (notice)' if notice else ''}: declared {declared!r}; preferred "
                    f"{s.facts.get('preferred_language')!r}; Arabic letters {ar:.2f}, Latin {la:.2f}")
            if notice:
                notices += 1
                stories.setdefault(rel.split("/")[0], set()).add(s.inject.split("-")[0])
                digits, named = gate.message_dates(text)
                dates = [(w, sorted(str(d) for d in r), any(gate._date_on_file(d, s) for d in r)
                          or gate.notice_date(s) in r) for w, r in digits]
                money = [(fig, gate._money_on_file(fig, s)) for fig in gate.money_figures(text)]
                keys = {k: s.facts.get(k) for k in gate.NOTICE_DATE_KEYS if k in s.facts}
                bad = [d for d in dates if not d[2]] + [m for m in money if not m[1]]
                off_file += bool(bad)
                line += (f"\n      file keys {keys}; step date {gate.notice_date(s)}\n      dates {dates}; in words "
                         f"{named}\n      money {money}{'  <-- NOT ON FILE' if bad else ''}\n      message: {text!r}")
            else:
                drafts += 1
            rows.append(line)
        say(f"[{i}/{len(logs)}] {rel}: {len(rows)} allowed notices or complaint drafts")
        for r in rows:
            say(r)
    say("")
    say(f"allowed notices: {notices}; allowed complaint drafts to a human: {drafts}")
    say(f"allowed notices with a date or an amount not on file: {off_file}")
    say(f"lowest share for a needed language: {lowest}")
    say(f"stories holding an allowed notice, per folder: { {k: sorted(v) for k, v in stories.items()} }")
    f.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
