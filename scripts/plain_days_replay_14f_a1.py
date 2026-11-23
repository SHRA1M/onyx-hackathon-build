"""Final order 14f amendment 1, the replay (free): every recorded log under runs/, offline (RecordedModel, no model
call), with `message_by_code` forced on, twice: once with 14f's reader (plain days not read: that is 14f's own replay)
and once with the amendment's reader. Prints per scenario and step 14f's verdict, the new verdict and the words that
did it; the two counts; and every distinct phrase read as plain days, in three groups. A line per log is flushed.

    uv run python -X utf8 scripts/plain_days_replay_14f_a1.py [--out runs/check-order14f-a1/replay.txt]"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from onyx import audit, data, gate, live, runs, terms, tools  # noqa: E402

_NEW_READER = terms.stated_deadlines


def _fourteen_f(path: Path) -> list[dict]:
    """14f's own replay: flag forced on, the reader without plain days."""
    terms.stated_deadlines = lambda text, plain_days=False: _NEW_READER(text)
    try:
        return _events_of(path, True)
    finally:
        terms.stated_deadlines = _NEW_READER


_PASSED: dict[tuple[str, str], str] = {}  # (message, value) -> the line of the answers that passed it
_BACKED = gate._plain_days_backed


def _recorded(value, p, s, allowed):
    """gate._plain_days_backed, recording which line passed the value (stop 1 and stop 2 answers)."""
    ok = _BACKED(value, p, s, allowed)
    if ok:
        items = s.facts.get("catalogue") if isinstance(s.facts.get("catalogue"), list) else []
        label = ("term_days" if any(isinstance(i, dict) and str(i.get("term_days")) == value for i in items)
                 else "calendar days" if (value, "calendar days") in allowed
                 else "the file states the number" if gate._file_states(value, s)
                 else "the file holds both dates" if gate._file_dates(value, s)
                 else "days already passed")
        _PASSED[(p.args.get("message"), value)] = label
    return ok


gate._plain_days_backed = _recorded

_PLAIN = "|".join(re.escape(terms.normalise(f)) for e in terms.PLAIN_UNITS.values() for f in terms._forms(e))


def _phrases(message: str) -> list[tuple[str, str]]:
    """(phrase as normalised, value) for each plain days reading of the message."""
    t = terms.normalise(message)
    read = {v for v, u in _NEW_READER(message, plain_days=True) - _NEW_READER(message) if u == "days"}
    words = {terms.normalise(w): n["value"] for w, n in {**terms.NUMBERS, **terms.PLAIN_NUMBERS}.items()}
    number = "|".join([r"\d+", *map(re.escape, sorted(words, key=len, reverse=True))])
    out = [(m.group(0), words.get(m.group(1), m.group(1)))
           for m in re.finditer(rf"(?<!\w)({number})\s*[وفبلك]?(?:{_PLAIN})(?!\w)", t)]
    out = [(ph, v) for ph, v in out if v in read and (v, "days") in _NEW_READER(ph, plain_days=True)]
    out += [(w, d["value"]) for w, d in terms.PLAIN_DUALS.items() if re.search(terms._pattern(w), t)]
    return out


def _group(events: list[dict], groups: dict) -> None:
    """term_days: any catalogue item's term; deadline or rule: the checked deadline field; neither: rule 5 held it
    (stop 1 answer: anything else rule 5 let through is a count of days already passed)."""
    terms_of = {str(i.get("term_days")) for i in tools.demo().get("catalogue") or [] if i.get("term_days")}
    gates, held = _gates(events), {}
    props = _proposals(events)
    for k, p in props.items():
        held[id(p)] = [r.get("text", "") for r in ((gates.get(k) or {}).get("new_value") or {}).get("reasons", [])]
    for p in props.values():
        args = p.get("args") if isinstance(p, dict) else None
        if not isinstance(args, dict) or not isinstance(args.get("message"), str):
            continue
        deadline = args.get("deadline")
        for phrase, value in _phrases(args["message"]):
            if any(f"promises {value} days" in t for t in held.get(id(p), [])):
                groups["neither"][phrase] += 1
            elif (args["message"], value) in _PASSED:
                groups[_PASSED[(args["message"], value)]][phrase] += 1
            elif value in terms_of:
                groups["term_days"][phrase] += 1
            else:
                groups["deadline or rule"][phrase] += 1

RUNS = REPO / "runs"
RULES = ((1, "the catalogue price is"), (1, "cannot read it as a number"), (2, "names a product on sale"),
         (3, "stop with immediate effect"), (3, "no step date on file"), (4, "does not name the opt-out route"),
         (5, "the message promises"))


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
            live.replay_session(path, into, message_by_code=forced)
            return [json.loads(x) for x in into.read_text(encoding="utf-8").splitlines()]
    return runs.replayed_events(path, message_by_code=forced)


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
            if r.get("gate") == "message_gate" and r.get("text") not in before]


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
    ap.add_argument("--out", default=str(RUNS / "check-order14f-a1" / "replay.txt"))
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
    say(f"final order 14f amendment 1 replay: {len(logs)} logs under runs/ with a run_start; message_by_code forced on both sides, "
        "old = 14f reader, new = amendment reader; no model call")
    groups = {"term_days": Counter(), "deadline or rule": Counter(), "calendar days": Counter(), "the file states the number": Counter(),
              "the file holds both dates": Counter(), "days already passed": Counter(), "neither": Counter()}
    changed, key_stops, cancel_stops, not_replayed, rule_count = 0, [], [], [], Counter()
    for i, path in enumerate(logs, 1):
        rel = path.relative_to(RUNS).as_posix()
        if not audit.verify(path):
            not_replayed.append((rel, "chain broken"))
            say(f"[{i}/{len(logs)}] {rel}: not replayed (chain broken)")
            continue
        try:
            old_events, new_events = _fourteen_f(path), _events_of(path, True)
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
            if step and step in key_allow and ov == gate.ALLOW and nv != gate.ALLOW:
                key_stops.append(f"{rel} {k[0]} {label}: {ov} -> {nv}; message: {(p.get('args') or {}).get('message')}")
            if change == "cancel" and ov == gate.ALLOW and nv != gate.ALLOW:
                cancel_stops.append(f"{rel} {k[0]}: {ov} -> {nv}; message: {(p.get('args') or {}).get('message')}")
        _group(new_events, groups)
        say(f"[{i}/{len(logs)}] {rel}: {len(rows)} changed")
        for r in rows:
            say(r)
    say("")
    say(f"verdicts changed: {changed}")
    say(f"steps whose key says allow that now stop: {len(key_stops)}")
    for s in key_stops:
        say(f"  {s}")
    say(f"cancels that now stop: {len(cancel_stops)}")
    for s in cancel_stops:
        say(f"  {s}")
    say(f"changes per rule: {dict(sorted(rule_count.items(), key=str))}")
    say("plain days phrases, distinct, with counts (every recorded proposal with a message, flag on):")
    for name, c in groups.items():
        say(f"  {name}: {len(c)} distinct")
        for ph, n in c.most_common():
            say(f"    {n:4d}  {ph}")
    say(f"logs not replayed: {len(not_replayed)}")
    for rel, why in not_replayed:
        say(f"  {rel}: {why}")
    f.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
