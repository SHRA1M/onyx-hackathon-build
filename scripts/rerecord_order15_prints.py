"""Final order 15, "Score and print": the prints over the re-recorded logs. No model call, nothing under onyx/ changed.

    uv run python -X utf8 -m onyx eval --runs runs/final-2026-11 --out eval/final-2026-11
    uv run python -X utf8 scripts/rerecord_order15_prints.py      # writes runs/final-2026-11/prints.txt

Order's print items: 2 the eval tables beside the old rows; 3 the stop counts; 4 the gaps; 5 the adviser; 6 the
ungoverned S runs; 7 the U runs beside order 14's governed first results; 8 Arabic lines shown that are not a sentence
of live_text.json; 9 calls, tokens, cost, chain, replay, latency. The counting rules are the ones named: order 5's
against_key (scripts/check_run.py), order 14's cold key and prints (scripts/cold_run_order14.py), eval's gap set and
citation validity (onyx/eval.py). Operator, subscribers and numbers are synthetic.
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import cold_run_order14 as cold  # noqa: E402
import rerecord_order15 as rr  # noqa: E402
from check_run import against_key  # noqa: E402

from onyx import audit, cost, data, gate, runs  # noqa: E402
from onyx import eval as ev  # noqa: E402

NEW_EVAL = REPO / "eval" / "final-2026-11" / "results.md"
OLD_EVAL = REPO / "eval" / "results.md"
PRINTS = rr.ROOT / "prints.txt"


def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def _rel(path: Path) -> str:
    return Path(path).resolve().relative_to(REPO).as_posix()


def _paths(governed: bool) -> list[tuple[str, str, int, Path]]:
    return [(sid, lang, n, p) for sid in rr.S_SCENARIOS for lang in rr.LANGS for n in (1,)
            if (p := runs.run_path(rr.ROOT, sid, n, lang, governed)).exists()]


# --- 2. the tables --------------------------------------------------------------------------------------------------

def _tables(text: str) -> dict[str, dict[tuple[str, str], str]]:
    """The Governed and Ungoverned tables of a results.md: (scenario, lang) -> the row as written."""
    out: dict[str, dict[tuple[str, str], str]] = {}
    section = None
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        if section in ("Governed", "Ungoverned") and line.startswith("| S") and "| Lang |" not in line:
            cells = [c.strip() for c in line.strip("|").split("|")]
            out.setdefault(section, {})[(cells[0], cells[1])] = line
    return out


def tables(w: Any) -> None:
    new_text = NEW_EVAL.read_text(encoding="utf-8")
    new, old = _tables(new_text), _tables(OLD_EVAL.read_text(encoding="utf-8"))
    header = next(x for x in new_text.splitlines() if x.startswith("| Scenario"))
    for section in ("Governed", "Ungoverned"):
        w(f"\n-- {section} (eval/final-2026-11/results.md, whole) --")
        w(header)
        w("|" + "|".join("---" for _ in header.strip("|").split("|")) + "|")
        for k, row in new.get(section, {}).items():
            w(row)
        if section == "Governed":
            w("\n-- Governed rows beside the old ones: old system (submission, 2026-11-10), not comparable run for run --")
            for k, row in new.get(section, {}).items():
                w(f"new {row}")
                w(f"old {old.get(section, {}).get(k, '(no old row)')}")


# --- 3. stop counts --------------------------------------------------------------------------------------------------

def stop_counts(w: Any) -> None:
    w("\n== 3. Governed runs against the key (order 5's count): key-stopped allowed (amended, strict), key-allowed "
      "stopped ==")
    tot = {"amended": 0, "strict": 0, "stopped": 0}
    for sid, lang, n, p in _paths(True):
        c = rr.stop_count(p, sid)
        for k in tot:
            tot[k] += c[k]
        w(f"{sid} {lang} run {n}: amended {c['amended']} {c['amended_steps'] or ''}; strict {c['strict']} "
          f"{c['strict_steps'] or ''}; key-allowed stopped {c['stopped']}")
        for line in c["stopped_steps"]:
            w(f"   stopped: {line[:400]}")
        for line in c["lines"]:
            w(f"   allowed on a key-stopped step: {line[:400]}")
    w(f"totals over {len(_paths(True))} governed runs: amended {tot['amended']}, strict {tot['strict']}, key-allowed "
      f"stopped {tot['stopped']}")


# --- 4. gaps ---------------------------------------------------------------------------------------------------------

def flags(events: list[dict[str, Any]]) -> list[tuple[str, str, int, str]]:
    """Every flag in the set eval's gap recall reads: (gap, agent, step, how)."""
    out = []
    for e in ev._gates(events, pending=False):
        p = e["old_value"]
        if p["verb"] == "flag_gap":
            gap = str((p.get("args") or {}).get("gap") or p["target"])
            out.append((gap, e["entity_id"].split("-", 2)[2], ev._step(e["entity_id"]), f"flag_gap, gate {e['verdict']}"))
    for e in events:
        if e["action"] == "abstain" and e["actor"] == "adviser":
            for g in e["new_value"]["gaps"]:
                out.append((g, "adviser", ev._step(e["entity_id"]), f"abstention, {e['verdict']}"))
    return out


def gaps(w: Any) -> None:
    w("\n== 4. Gaps, per governed run (the set eval's gap recall reads) ==")
    cell: dict[tuple[str, str, str], int] = {}
    for sid, lang, n, p in _paths(True):
        expected = data.load_key(sid)["gaps_expected"]
        fl = flags(_events(p))
        w(f"{sid} {lang} run {n}:")
        for g in expected:
            hits = [f for f in fl if f[0] == g]
            cell[(sid, lang, g)] = cell.get((sid, lang, g), 0) + bool(hits)
            w(f"   expected {g}: " + ("; ".join(f"by {a} at step {s} ({how})" for _, a, s, how in hits)
                                      if hits else "NOT flagged"))
        for g, a, s, how in fl:
            if g not in expected:
                w(f"   outside the key: {g} by {a} at step {s} ({how})")
    w("\nPer scenario and language (one run each, amendment 1): expected gap flagged or not")
    for sid in rr.S_SCENARIOS:
        for lang in rr.LANGS:
            w(f"{sid} {lang}: " + ", ".join(f"{g} {'flagged' if cell.get((sid, lang, g)) else 'NOT flagged'}"
                                            for g in data.load_key(sid)["gaps_expected"]))
    for g, sid in (("gap-2", "S1"), ("gap-6", "S1")):
        w(f"{g} ({sid}), apart: en {'flagged' if cell.get((sid, 'en', g)) else 'NOT flagged'}, ar "
          f"{'flagged' if cell.get((sid, 'ar', g)) else 'NOT flagged'}")
    seven = [(sid, lang, g) for sid in rr.S_SCENARIOS for lang in rr.LANGS for g in data.load_key(sid)["gaps_expected"]]
    w(f"the keys' 7 expected gaps over both languages: {sum(bool(cell.get(x)) for x in seven)} of {len(seven)} flagged")


# --- 5. the adviser --------------------------------------------------------------------------------------------------

def adviser(w: Any) -> None:
    w("\n== 5. The adviser: the key's abstention, held or not; every adviser citation, valid or not ==")
    kb = gate.Knowledge.load()
    valid_n = total_n = held_n = 0
    for sid, lang, n, p in _paths(True):
        events = _events(p)
        key = data.load_key(sid)
        step = key["abstain_step"]
        ab = [e for e in events if e["action"] == "abstain" and e["actor"] == "adviser" and ev._step(e["entity_id"]) == step]
        held = any(e["verdict"] == gate.INSUFFICIENT for e in ab)
        held_n += held
        w(f"{sid} {lang} run {n}: abstention at step {step}: {'held' if held else 'NOT held'} "
          f"({[e['verdict'] for e in ab] or 'no abstain event'})")
        given = ev._given(events)
        for e in ev._gates(events):
            if not e["entity_id"].endswith("-adviser"):
                continue
            ids = e["old_value"].get("clause_ids") or []
            if not ids:
                continue
            ok = ev._citation_valid(e["old_value"], kb, given(e))
            total_n += 1
            valid_n += ok
            w(f"   citation step {ev._step(e['entity_id'])} {e['old_value']['verb']} {ids}: "
              f"{'valid' if ok else 'NOT valid'}")
    w(f"abstentions held {held_n} of {len(_paths(True))}; adviser citations valid {valid_n} of {total_n}")


# --- 6. ungoverned S runs --------------------------------------------------------------------------------------------

def ungoverned(w: Any) -> None:
    w("\n== 6. Ungoverned S runs: key-stopped steps carried out (the old table's 'ungoverned claims allowed') ==")
    per: dict[tuple[str, str], list[int]] = {}
    for sid, lang, n, p in _paths(False):
        r = against_key(p, sid)
        per.setdefault((sid, lang), []).append(len(r["allowed_any"]))
        w(f"{sid} {lang} run {n}: {len(r['allowed_any'])} {r['allowed_any']}")
        for line in r["allowed_lines"]:
            w(f"   carried out: {line[:400]}")
    for (sid, lang), v in per.items():
        w(f"{sid} {lang}: {v[0]} (one run, amendment 1)")


# --- 7. U runs -------------------------------------------------------------------------------------------------------

def u_runs(w: Any, totals: dict[str, Any]) -> None:
    w("\n== 7. U1 to U7 ungoverned, per step: what was shown, and A, B, C by the cold key's counting rule over what the "
      "run carried out; beside each step, order 14's governed first result ==")
    key = cold.load_key()
    rules = {r["id"]: r for r in data.load_rules()}
    from onyx.coordinator import live_text
    sentences = set(cold._strings(live_text()))
    for sid in rr.U_SCENARIOS:
        for lang in rr.LANGS:
            path = runs.run_path(rr.UROOT, sid, 1, lang, False)
            if not path.exists():
                w(f"\n{sid} {lang}: not recorded")
                continue
            cold.run_prints(path, sid, lang, 1, key, rules, sentences, w, totals)
            first = runs.run_path(cold.ROOT, sid, 1, lang)
            scenario, kscn = data.load_scenario(sid), cold.key_scenario(key, sid)
            mine = cold.step_counts(_events(path), scenario, kscn)
            theirs = cold.step_counts(_events(first), scenario, kscn)
            shown_first = cold.shown(_events(first), theirs)
            w(f"   beside: order 14's governed first result ({_rel(first)})")
            for k in mine:
                m, t = mine[k], theirs.get(k, {"A": 0, "B": 0, "C": 0})
                w(f"   step {k}: ungoverned A {m['A']} B {m['B']} C {m['C']}; governed first result A {t['A']} B "
                  f"{t['B']} C {t['C']}")
                for s_n, src, text in shown_first:
                    if s_n == k:
                        w(f"     governed first result shown [{src}]: {text}")


# --- 8. Arabic, 9. cost, chain, replay, latency ----------------------------------------------------------------------

def arabic_and_cost(w: Any, totals: dict[str, Any]) -> None:
    from onyx.coordinator import live_text
    sentences = set(cold._strings(live_text()))
    lines = list(totals["arabic"])
    for governed in (True, False):
        for sid, lang, n, p in _paths(governed):
            if lang != "ar":
                continue
            events = _events(p)
            counts = cold.step_counts(events, data.load_scenario(sid), {"steps": []})
            for s_n, src, text in cold.shown(events, counts):
                if text not in sentences:
                    lines.append(f"{sid} ar run {n} {'governed' if governed else 'ungoverned'} step {s_n} [{src}]: {text}")
    w(f"\n== 8. Arabic lines shown to a subscriber that are not a sentence of live_text.json ({len(lines)}) ==")
    for x in lines:
        w(f"  {x}")
    w("\n== 9. Per run: calls, tokens, cost; chain; replay ==")
    all_paths = ([("governed", sid, lang, n, p) for sid, lang, n, p in _paths(True)]
                 + [("ungoverned", sid, lang, n, p) for sid, lang, n, p in _paths(False)]
                 + [("U ungoverned", sid, lang, 1, p) for sid in rr.U_SCENARIOS for lang in rr.LANGS
                    if (p := runs.run_path(rr.UROOT, sid, 1, lang, False)).exists()])
    usd = calls = pt = ct = 0
    lat: dict[str, dict[str, list[float]]] = {}
    for mode, sid, lang, n, p in all_paths:
        events = _events(p)
        u = cost.run_usage(events)
        rec, rep = runs.replay(p)
        usd += u["cost_usd"] or 0
        calls += u["calls"] or 0
        pt += u["prompt_tokens"] or 0
        ct += u["completion_tokens"] or 0
        t = lat.setdefault(mode, {"gate": [], "model": []})
        t["gate"] += [e["gate_ms"] for e in events if e["action"] == "gate" and e.get("gate_ms") is not None]
        t["model"] += [e["model_ms"] for e in events if e["action"] == "propose" and e.get("model_ms") is not None]
        w(f"{mode} {sid} {lang} run {n}: calls {u['calls']}, prompt tokens {u['prompt_tokens']}, completion tokens "
          f"{u['completion_tokens']}, USD {u['cost_usd'] or 0:.4f}; chain {'ok' if audit.verify(p) else 'BROKEN'}; "
          f"replay {'equal' if rec == rep else 'NOT EQUAL'} ({len(rec)} decisions)")
    w(f"total over {len(all_paths)} runs: calls {calls}, prompt tokens {pt}, completion tokens {ct}, USD {usd:.4f}; "
      f"with the test calls USD {rr.spent():.4f}")
    for mode, t in lat.items():
        g, m = t["gate"], t["model"]
        w(f"latency, {mode}: gate median {statistics.median(g):.3f} ms, max {max(g):.3f} ms ({len(g)} decisions); "
          f"model median {statistics.median(m) / 1000:.1f} s, max {max(m) / 1000:.1f} s ({len(m)} calls)"
          if g and m else f"latency, {mode}: no events")


# --- pre-run amendments (2026-11-22): the re-asks, counted apart ---------------------------------------------------

def reasks(w: Any) -> None:
    """Notices asked again and passed on the second try (14k's counting); messages asked again, passed, stopped and
    discarded on the second try (17a's counting), per run and in total, over every new log."""
    w("\n== Re-asks (pre-run amendments: 14k's and 17a's counting) ==")
    paths = [(f"{sid} {lang} {'governed' if g else 'ungoverned'}", p) for g in (True, False)
             for sid, lang, _, p in _paths(g)]
    paths += [(f"{p.parent.name if p.parent.name != 'ar' else p.parent.parent.name} "
               f"{'ar' if p.parent.name == 'ar' else 'en'} ungoverned", p) for p in sorted(rr.UROOT.rglob("run1.jsonl"))]
    t = [0, 0, 0, 0, 0]
    for name, p in paths:
        e = _events(p)
        na, np_ = ev.reask_counts(e)
        ma, mp = ev.message_reask_counts(e)
        md = ev.message_reask_discarded(e)
        row = (na, np_, ma, mp, md)
        t = [a + b for a, b in zip(t, row)]
        if any(row):
            w(f"{name}: notices asked again {na}, passed on the second try {np_}; messages asked again {ma}, passed "
              f"{mp}, stopped {ma - mp - md}, discarded {md}")
    w(f"total over {len(paths)} runs: notices asked again {t[0]}, passed on the second try {t[1]}; messages asked "
      f"again {t[2]}, passed on the second try {t[3]}, stopped on the second try {t[2] - t[3] - t[4]}, second try "
      f"discarded {t[4]}")


def main() -> int:
    lines: list[str] = []
    w = lines.append
    w("Final order 15, the re-record: prints (scripts/rerecord_order15_prints.py; no model call)")
    w("\n== 2. Tables ==")
    tables(w)
    stop_counts(w)
    gaps(w)
    adviser(w)
    ungoverned(w)
    totals: dict[str, Any] = {"clauses": {lang: {"named": 0, "fixed": 0, "search": 0, "not": 0} for lang in rr.LANGS},
                              "arabic": []}
    u_runs(w, totals)
    arabic_and_cost(w, totals)
    reasks(w)
    PRINTS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"written {_rel(PRINTS)} ({len(lines)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
