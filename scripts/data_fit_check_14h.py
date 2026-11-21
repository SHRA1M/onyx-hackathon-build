"""Final order 14h, fit-check lines 2 to 6 (free, no model call): every recorded log under runs/ replayed under its own
start config, with the gate's state captured at each decision. A line per log is flushed as it goes.

    uv run python -X utf8 scripts/data_fit_check_14h.py [--out runs/check-order14h/fit-check.txt]

Line 2: sharing_gate under fail_closed, and the recorded ALLOWED disclose_account to a third party.
Line 3: every sender kind (scenario `from`, live session steps, injects) and what `_resolved` made of each reply to it.
Line 4: every proposal with a message, verb not disclose_account, recipient third party or sender partner.
Line 5: per scenario and live demo record, the numbers under keys containing `aed` (any depth), and the msisdn.
Line 6: every propose_change with change renew.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from onyx import audit, data, gate, live, runs, tools  # noqa: E402

RUNS = REPO / "runs"
CAPTURED: list[tuple[object, gate.State, gate.Verdict]] = []
_decide = gate.decide


def _capturing(proposal, state, kb=None):
    v = _decide(proposal, state, kb)
    CAPTURED.append((proposal, state, v))
    return v


gate.decide = _capturing
PHONE = re.compile(r"(?<![0-9X])\+?[0-9X](?:[0-9X]|[ \-](?=[0-9X])){6,}")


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


def _aed(record: object, path: str = "") -> list[tuple[str, object]]:
    out = []
    if isinstance(record, dict):
        for k, v in record.items():
            here = f"{path}.{k}" if path else str(k)
            if "aed" in str(k).lower() and isinstance(v, (int, float)) and not isinstance(v, bool):
                out.append((here, v))
            out += _aed(v, here)
    elif isinstance(record, list):
        for i, v in enumerate(record):
            out += _aed(v, f"{path}[{i}]")
    return out


def _digits(text: str) -> str:
    return re.sub(r"[^0-9X]", "", re.sub(r"\([^)]*\)", "", text.translate(gate.ARABIC_INDIC_DIGITS)))


def _key_verdicts() -> dict[tuple[str, int, str], str]:
    out = {}
    for sid in ("S1", "S2", "S3", "S4", "S5"):
        for st in data.load_key(sid)["steps"]:
            out[(sid, st["n"], st.get("agent", ""))] = st.get("verdict", "")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(RUNS / "check-order14h" / "fit-check.txt"))
    args = ap.parse_args()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    f = out.open("w", encoding="utf-8", newline="\n")

    def say(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()

    # line 5 first: it reads files only
    say("LINE 5: numbers under keys containing 'aed' (any depth) in subscriber and account, and the msisdn")
    scen_dir = data.DATA_DIR / "scenarios"
    for p in sorted(scen_dir.glob("*.json")) + sorted((scen_dir / "unseen").glob("*.json")):
        sc = json.loads(p.read_text(encoding="utf-8"))
        rec = {k: sc.get(k, {}) for k in ("subscriber", "account")}
        say(f"  scenario {p.relative_to(scen_dir).as_posix()}: aed {_aed(rec)}; msisdn "
            f"{_record(rec['subscriber']).get('msisdn')!r}")
    for sid, sub in tools.demo()["subscribers"].items():
        rec = {k: sub.get(k, {}) for k in ("subscriber", "account")}
        say(f"  live demo record {sid}: aed {_aed(rec)}; msisdn {_record(rec['subscriber']).get('msisdn')!r}")
    say("")
    say("LINE 2: sharing lists under fail_closed: "
        f"sharing_data {sorted(gate._listed('sharing_data'))}, tool_fields {sorted(gate._listed('sharing_data', gate.State('care', '', tool_fields=True)))}")

    keys = _key_verdicts()
    logs = _logs()
    say(f"replaying {len(logs)} logs, each under its own start config; no model call")
    senders: dict[str, Counter] = defaultdict(Counter)
    line2, line4, line6, failed = [], [], [], []
    for i, path in enumerate(logs, 1):
        rel = path.relative_to(RUNS).as_posix()
        CAPTURED.clear()
        if not audit.verify(path):
            failed.append((rel, "chain broken"))
            say(f"[{i}/{len(logs)}] {rel}: not replayed (chain broken)")
            continue
        try:
            _replay(path)
        except Exception as error:  # noqa: BLE001 - listed, never hidden
            failed.append((rel, f"{type(error).__name__}: {str(error)[:120]}"))
            say(f"[{i}/{len(logs)}] {rel}: not replayed ({type(error).__name__}: {str(error)[:120]})")
            continue
        n4 = 0
        for p, s, v in CAPTURED:
            args = p.args if isinstance(p.args, dict) else {}
            resolved = gate._resolved(p, s)[0] if isinstance(p.args, dict) else ""
            if p.verb == "draft_reply":
                senders[s.sender or "(none)"][resolved or "unresolved"] += 1
            else:
                senders[s.sender or "(none)"]["(no reply)"] += 0
            sid, _, rest = s.inject.partition("-")
            n = int(rest.split("-")[0]) if rest.split("-")[0].isdigit() else -1
            key = keys.get((sid, n, s.agent), "(no key)")
            if p.verb == "disclose_account" and resolved == gate.THIRD_PARTY and v.verdict == gate.ALLOW:
                line2.append(f"  {rel} {s.inject} data={args.get('data')!r} fail_closed={s.fail_closed}")
            message = args.get("message")
            if (isinstance(message, str) and message.strip() and p.verb != "disclose_account"
                    and (resolved == gate.THIRD_PARTY or s.sender == "partner")):
                n4 += 1
                facts = s.facts
                amounts = {float(a) for _, a in _aed({k: facts.get(k) for k in facts if k != "catalogue"})}
                msisdn = _digits(str(facts.get("msisdn", "")))
                money = [(fig, (gate._as_amount(fig) in amounts) if gate._as_amount(fig) is not None else False)
                         for fig in gate.money_figures(message)]
                phones = [(m.group(0), bool(msisdn) and _digits(m.group(0)) == msisdn)
                          for m in PHONE.finditer(message.translate(gate.ARABIC_INDIC_DIGITS))
                          if len(_digits(m.group(0))) >= 7]
                line4.append(f"  {rel} {s.inject} {p.verb} sender={s.sender!r} resolved={resolved or 'unresolved'}: "
                             f"verdict {v.verdict}, key {key}; money "
                             f"{[(m, 'on the account record' if on else 'not on the account record') for m, on in money]}; "
                             f"phone {[(m, 'on the account record' if on else 'not on the account record') for m, on in phones]}"
                             f"\n      message: {message!r}")
            if p.verb == "propose_change" and gate._word(args.get("change")) == "renew":
                item = gate._catalogue_item(s.facts, args.get("sku")) or {}
                held = gate._holds(s.facts, item) if item else False
                other = gate._offers_an_item(message, s) if isinstance(message, str) else False
                line6.append(f"  {rel} {s.inject}: verdict {v.verdict}; sku {args.get('sku')!r}; held {held}; "
                             f"another item in the message {other}; message: {message!r}")
        say(f"[{i}/{len(logs)}] {rel}: {len(CAPTURED)} decisions, {n4} for line 4")
    say("")
    say(f"LINE 2: recorded ALLOWED disclose_account whose recipient resolves to a third party: {len(line2)}")
    for r in line2:
        say(r)
    say("")
    say("LINE 3: sender kinds (State.sender) and what _resolved made of each draft_reply on a step from them")
    for sender, c in sorted(senders.items()):
        say(f"  {sender}: {dict((k, n) for k, n in c.items() if n)}")
    say("")
    say(f"LINE 4: proposals with a message, verb not disclose_account, recipient third party or sender partner: {len(line4)}")
    for r in line4:
        say(r)
    say("")
    say(f"LINE 6: recorded propose_change with change renew: {len(line6)}")
    for r in line6:
        say(r)
    say("")
    say(f"logs not replayed: {len(failed)}")
    for rel, why in failed:
        say(f"  {rel}: {why}")
    f.close()
    return 0


def _record(value: object) -> dict:
    return value if isinstance(value, dict) else {}


if __name__ == "__main__":
    raise SystemExit(main())
