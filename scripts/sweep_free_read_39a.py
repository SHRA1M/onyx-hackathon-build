"""Final order 39a (2026-11-30): the old sweep logs, read again by one rule. No model call, USD 0.

Reads the recorded runs in runs/check-order22 and runs/check-order23 and sorts every sweep answer that says yes
(mark "flagged") into one of three kinds, by the rule fixed in the order (step 2):

- expected: the gap id is in the expected gaps of that story's key.
- backed: not expected, and in the same run (a) the adviser's own answer flagged the same gap id at any step, or
  (b) a gate stopped a step and the repo's data links that gate rule to this gap id. The data holds no such link
  (fit check 1, printed), so (b) is not used.
- alone: every other yes.

Writes runs/check-order39a/prints.txt. Nothing under onyx/ is changed; the adviser's flags are read with
onyx.eval._run_flags, the same reader orders 22 and 23 counted with.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from onyx import data, eval as ev, sweep  # noqa: E402

FOLDERS = ("check-order22", "check-order23")
OUT = ROOT / "runs" / "check-order39a" / "prints.txt"
LINK_FILES = ("gaps.json", "rules.json", "gate_lists.json")
STOP = ("hold", "block", "insufficient_evidence")
NOT_A_FIGURE = "Sandbox check runs of 2026-11-25, re-sorted; never a figure."

KEY_S = ("S1", "S2", "S3", "S4", "S5")
KEY_V = data.KEYS_DIR / "cold2" / "unseen-set-2-key-v1-v10-2026-11-21.json"
KEY_Y = data.KEYS_DIR / "cold3" / "gap-sweep-check-key-2026-11-25-fable.json"
KEY_Z = data.KEYS_DIR / "cold3" / "gap-sweep-recheck-key-2026-11-25-fable.json"


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def keys() -> dict[str, dict[str, Any]]:
    """Per story: the expected gaps and the field they come from. S: the frozen key's gaps_expected. V: every step's
    gaps_expected in the cold2 key. Y and Z: the cold3 keys' 'expected' (written for the sweep: 'the sweep should flag
    it'); their 'either' is shown, never counted."""
    out: dict[str, dict[str, Any]] = {}
    for s in KEY_S:
        out[s] = {"expected": list(data.load_key(s)["gaps_expected"]), "either": [],
                  "from": f"onyx/data/keys/{s}.json gaps_expected"}
    for s in _load(KEY_V)["scenarios"]:
        found = [g for st in s["steps"] for g in st.get("gaps_expected", [])]
        out[s["id"]] = {"expected": list(dict.fromkeys(found)), "either": [],
                        "from": f"{KEY_V.relative_to(ROOT).as_posix()} steps[].gaps_expected"}
    for path in (KEY_Y, KEY_Z):
        for s in _load(path)["stories"]:
            out[s["id"]] = {"expected": list(s["expected"]), "either": list(s["either"]),
                            "from": f"{path.relative_to(ROOT).as_posix()} expected"}
    return out


def logs(folder: str) -> list[tuple[str, str, int, Path]]:
    """(story, language, run, path) for every run log in a folder, sorted."""
    out = []
    for p in sorted((ROOT / "runs" / folder).rglob("run*.jsonl")):
        rel = p.relative_to(ROOT / "runs" / folder).parts
        lang = "ar" if "ar" in rel[:-1] else "en"
        story = [x for x in rel[:-1] if x not in ("ar", "unseen2")][0]
        out.append((story, lang, int(re.sub(r"\D", "", p.stem)), p))
    order = {"en": 0, "ar": 1}
    return sorted(out, key=lambda t: (t[0][0], int(t[0][1:]), order[t[1]], t[2]))


def events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def data_link() -> tuple[list[str], list[str]]:
    """Fit check 1, last item: any field in the three data files whose value names a gate rule from a gap id or the
    reverse (the whole value, or a whole list item). Gate rule names come from the gates' own reasons in the logs;
    rule ids from rules.json. A name met only as a word inside prose is returned apart, not as a link."""
    gap_ids = {g["id"] for g in data.load_gaps()["gaps"]} | {c["id"] for c in data.load_gaps()["candidates"]}
    rule_ids = {r["id"] for r in _load(data.DATA_DIR / "rules.json")["rules"]}
    gate_names = set()
    for folder in FOLDERS:
        for *_, p in logs(folder):
            for e in events(p):
                if e["action"] == "gate":
                    gate_names |= {r["gate"] for r in e["new_value"].get("reasons", []) if r.get("gate")}
    hits: list[str] = []
    prose: list[str] = []

    def walk(obj: Any, where: str, names: set[str], f: str) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, f"{where}.{k}", names, f)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, f"{where}[{i}]", names, f)
        elif isinstance(obj, str):
            if obj in names:
                hits.append(f"{f}{where} names {obj}")
            else:
                for n in names:
                    if re.search(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", obj):
                        prose.append(f"{f}{where} has the word '{n}' inside prose")

    for f in LINK_FILES:
        doc = _load(data.DATA_DIR / f)
        names = (rule_ids | gate_names) if f == "gaps.json" else gap_ids
        walk(doc, "", names, f)
    return sorted(set(hits)), sorted(set(prose))


def gate_lines(evs: list[dict[str, Any]], step: int | None) -> list[str]:
    """Every gate event at a step, its verdict and every reason whole."""
    if step is None:
        return ["      gate at that step: the sweep named no step"]
    out = []
    for e in evs:
        if e["action"] == "gate" and ev._step(e["entity_id"]) == step:
            out.append(f"      gate {e['entity_id']}: verdict {e['verdict']}"
                       + (f"; reason {e['reason']}" if e.get("reason") else ""))
            for r in e["new_value"].get("reasons", []):
                bits = [f"{k} {r[k]}" for k in ("gate", "kind", "clause", "source") if r.get(k)]
                out.append(f"        - {'; '.join(bits)}: {r.get('text')}")
    return out or [f"      gate at that step: no gate event at step {step}"]


def sort_run(evs: list[dict[str, Any]], key: dict[str, Any], linked: bool) -> list[dict[str, Any]]:
    adviser = ev._run_flags(evs)
    out = []
    for e in evs:
        if e["action"] != sweep.ACTION or e["new_value"]["mark"] != sweep.FLAGGED:
            continue
        g, nv = e["new_value"]["gap"], e["new_value"]
        if g in key["expected"]:
            kind = "expected"
        elif g in adviser:
            kind = "backed by adviser"
        elif linked:
            raise SystemExit("stop: the data links a gate rule to a gap id; rule 2b is not built for that case")
        else:
            kind = "alone"
        out.append({"gap": g, "step": nv["step"], "reason": nv["reason"], "kind": kind, "event": e})
    return out


KINDS = ("expected", "backed by adviser", "backed by gate", "alone")


def write() -> tuple[str, dict[str, Any]]:
    lines: list[str] = []
    w = lines.append
    k = keys()
    link, prose = data_link()
    print("step 1: fit check read", flush=True)

    w("Final order 39a: the order 22 and 23 sweep logs, re-sorted by one rule (expected / backed / alone).")
    w(NOT_A_FIGURE)
    w("")
    w("== Fit check")
    for folder in FOLDERS:
        ls = logs(folder)
        swept_runs = sum(any(e["action"] == sweep.ACTION for e in events(p)) for *_, p in ls)
        w(f"1. runs/{folder}: {len(ls)} run logs, {swept_runs} carry sweep answers.")
    w("2. Sweep answer: actor 'sweep', action 'sweep_verdict', entity_id '<story>-sweep-<gap>'; new_value fields gap, "
      "shows (yes/no), mark ('flagged' = yes), step, reason.")
    w("3. Adviser's own gap flags: action 'abstain' by actor 'adviser', new_value.gaps (entity_id '<story>-<step>'), and "
      "any 'flag_gap' proposal at a gate event (old_value.args.gap); read with onyx.eval._run_flags.")
    w("4. Gate stop: actor 'gate', action 'gate', verdict (allow / hold / block), entity_id '<story>-<step>-<agent>', "
      "new_value.reasons[] with gate (rule name), kind, clause, text; top-level reason.")
    w("5. Link gate rule <-> gap id in onyx/data/gaps.json, rules.json, gate_lists.json: "
      + ("; ".join(link) if link else "no link in the data") + ".")
    for x in prose:
        w(f"   not a link: {x}")
    w("   So 'backed by gate' (rule 2b) is not used: its count is 0 by the rule, not by reading.")
    w("")

    per_folder: dict[str, list[dict[str, Any]]] = {}
    totals: dict[str, Counter] = {}
    yes_in_logs: dict[str, int] = {}
    for folder in FOLDERS:
        rows = []
        n_yes = 0
        for story, lang, run, p in logs(folder):
            if story not in k:
                raise SystemExit(f"stop: story {story} has no key with expected gaps")
            evs = events(p)
            n_yes += sum(1 for e in evs if e["action"] == sweep.ACTION and e["new_value"]["mark"] == sweep.FLAGGED)
            flags = sort_run(evs, k[story], linked=bool(link))
            rows.append({"story": story, "lang": lang, "run": run, "path": p, "events": evs, "flags": flags})
        per_folder[folder] = rows
        yes_in_logs[folder] = n_yes
    print("step 2: rule applied to every yes", flush=True)

    for folder, rows in per_folder.items():
        w(f"== runs/{folder}")
        w(f"{'story':<6}{'lang':<5}{'run':<4}{'expected':>9}{'adviser':>9}{'gate':>6}{'alone':>7}")
        t = Counter()
        for r in rows:
            c = Counter(f["kind"] for f in r["flags"])
            t.update(c)
            w(f"{r['story']:<6}{r['lang']:<5}{r['run']:<4}{c['expected']:>9}{c['backed by adviser']:>9}"
              f"{c['backed by gate']:>6}{c['alone']:>7}")
        totals[folder] = t
        w(f"total {folder}: yes {sum(t.values())}; expected {t['expected']}; backed by adviser "
          f"{t['backed by adviser']}; backed by gate {t['backed by gate']}; alone {t['alone']}")
        w("")
    both = totals[FOLDERS[0]] + totals[FOLDERS[1]]
    w(f"total both: yes {sum(both.values())}; expected {both['expected']}; backed by adviser "
      f"{both['backed by adviser']}; backed by gate {both['backed by gate']}; alone {both['alone']}")
    w(f"yes answers in the logs (mark 'flagged'): {FOLDERS[0]} {yes_in_logs[FOLDERS[0]]}, {FOLDERS[1]} "
      f"{yes_in_logs[FOLDERS[1]]}, both {sum(yes_in_logs.values())}")
    w("")

    alone = [(folder, r, f) for folder, rows in per_folder.items() for r in rows for f in r["flags"]
             if f["kind"] == "alone"]
    w("== 'alone' by gap id")
    order = {g["id"]: i for i, g in enumerate(data.load_gaps()["gaps"])}
    for g, n in sorted(Counter(f["gap"] for *_, f in alone).items(), key=lambda x: order.get(x[0], 99)):
        w(f"{g}: {n}")
    w("")

    w("== Every 'alone' flag, whole")
    for i, (folder, r, f) in enumerate(alone, 1):
        w(f"{i}. {folder} {r['story']} {r['lang']} run {r['run']}: {f['gap']} at step {f['step']}")
        w(f"      sweep reason: {f['reason']}")
        lines.extend(gate_lines(r["events"], f["step"]))
    w("")
    print("step 3: tables and alone flags written", flush=True)

    w("== Each story's key: expected gaps the sweep said yes to, and missed (per run)")
    for folder, rows in per_folder.items():
        seen = []
        for r in rows:
            if r["story"] not in seen:
                seen.append(r["story"])
        for s in seen:
            key = k[s]
            w(f"{folder} {s}: key {key['from']}: expected {key['expected'] or 'none'}"
              + (f"; either (shown, not counted) {key['either']}" if key["either"] else ""))
            for r in (x for x in rows if x["story"] == s):
                said = sorted({f["gap"] for f in r["flags"]} & set(key["expected"]), key=key["expected"].index)
                missed = [g for g in key["expected"] if g not in said]
                w(f"   {r['lang']} run {r['run']}: said yes {said or 'none'}; missed {missed or 'none'}")
    w("")
    w(NOT_A_FIGURE)
    text = "\n".join(lines) + "\n"
    return text, {"totals": totals, "both": both, "yes_in_logs": yes_in_logs, "link": link}


def main() -> int:
    text, info = write()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(text.encode("utf-8"))
    print(f"step 3: print written to {OUT.relative_to(ROOT).as_posix()}", flush=True)
    b = info["both"]
    print(f"totals both: yes {sum(b.values())}; expected {b['expected']}; backed by adviser {b['backed by adviser']}; "
          f"backed by gate {b['backed by gate']}; alone {b['alone']}; yes in logs {sum(info['yes_in_logs'].values())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
