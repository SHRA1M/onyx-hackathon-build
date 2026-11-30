"""Final order 39b (Fable, 2026-11-30): the gap sweep, words unchanged (onyx/sweep.py, sweep-v1), over 18 run logs
recorded by order 35b on our key, and every "yes" sorted. A real model call costs money: Iyas's yes, up to USD 25.

  --fit     the fit check, no model call (writes fit.txt, copies the links file, records the 18 source hashes)
  --first   S1 English only: 16 calls, its cost, the estimate for 18; stops if over USD 25
  --rest    the other 17 logs, spend checked before each; stops before a log that would pass USD 25
  --prints  writes prints.txt from the new files (no model call)
  --after   the done-means checks: source hashes, chains, yes counts

The recorded logs are never written. Each sweep goes to a new file, runs/freeze-sweep-39b/<story>[/ar]/sweep.jsonl,
hash-chained by onyx.audit.AuditLog; its first event is `sweep_start` (not run_start), so no scan of run logs reads it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from onyx import audit, cost, data, eval as ev, sweep  # noqa: E402
from onyx import model as model_mod  # noqa: E402

HQ = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon")
LINKS_SRC = HQ / "gap-sweep-gate-links-2026-11-30-fable.json"
OUT = ROOT / "runs" / "freeze-sweep-39b"
LINKS = OUT / "gap-sweep-gate-links-2026-11-30-fable.json"
PROGRESS = OUT / "progress.txt"
SOURCES = OUT / "source-hashes.txt"
CAP_USD = 25.0
TIMEOUT_S, ATTEMPTS = 30, 3  # the order: 30 s a call, 2 retries
MODEL = "claude-sonnet-5-5"
S_ROOT = ROOT / "runs" / "freeze-2026-11-30"
V_ROOT = ROOT / "runs" / "freeze-2026-11-30-v" / "unseen2"
S_IDS = ("S1", "S2", "S3", "S4", "S5")
V_IDS = ("V2", "V4", "V5", "V9")
LANGS = ("en", "ar")
KEY_V = data.KEYS_DIR / "cold2" / "unseen-set-2-key-v1-v10-2026-11-21.json"
ARABIC = re.compile(r"[\u0600-\u06FF]")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def cells() -> list[dict[str, Any]]:
    """The 18 logs in order: S1..S5 then V2, V4, V5, V9; English then Arabic."""
    out = []
    for story in S_IDS + V_IDS:
        base = (S_ROOT if story in S_IDS else V_ROOT) / story
        for lang in LANGS:
            folder = base / "ar" if lang == "ar" else base
            found = sorted(folder.glob("run*.jsonl"))
            sub = ("unseen2/" if story in V_IDS else "") + story + ("/ar" if lang == "ar" else "")
            out.append({"story": story, "lang": lang, "candidates": found, "path": found[0] if len(found) == 1 else None,
                        "out": OUT / sub / "sweep.jsonl"})
    return out


def senders_for(sid: str) -> dict[int, str]:
    """As the coordinator builds them: senders[step n] = str(step.get("from", "")), from the story file."""
    return {s["n"]: str(s.get("from", "")) for s in data.load_scenario(sid)["steps"]}


def keys() -> dict[str, list[str]]:
    """gaps_expected per story: S from its frozen key; V from every step of the cold2 key (as order 22 read it)."""
    out = {s: list(data.load_key(s)["gaps_expected"]) for s in S_IDS}
    for s in json.loads(KEY_V.read_text(encoding="utf-8"))["scenarios"]:
        out[s["id"]] = list(dict.fromkeys(g for st in s["steps"] for g in st.get("gaps_expected", [])))
    return out


def progress(line: str) -> None:
    PROGRESS.parent.mkdir(parents=True, exist_ok=True)
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")
        f.flush()
    print(line, flush=True)


# --- fit check ----------------------------------------------------------------------------------------------------

def fit() -> int:
    lines: list[str] = []
    w = lines.append
    bad: list[str] = []
    w("Final order 39b, fit check (no model call)")
    w("1. The 18 logs of order 35b (governed):")
    for c in cells():
        n = len(c["candidates"])
        state = "ok" if n == 1 else f"STOP: {n} candidate logs"
        if n != 1:
            bad.append(f"{c['story']} {c['lang']}: {n} candidates")
            w(f"   {c['story']} {c['lang']}: {state}")
            continue
        start = events(c["path"])[0]["new_value"]
        if start.get("mode") != "governed" or start.get("lang") != c["lang"]:
            bad.append(f"{rel(c['path'])}: mode {start.get('mode')}, lang {start.get('lang')}")
        w(f"   {c['story']} {c['lang']}: {rel(c['path'])} (mode {start.get('mode')}, lang {start.get('lang')}, "
          f"gap_sweep {start.get('gap_sweep')})")
    w("2. sweep.sweep(events, senders, model, sid) on a recorded log, senders from the story file:")
    for c in cells():
        if c["path"] is None:
            continue
        evs = events(c["path"])
        sid = evs[0]["entity_id"]
        senders = senders_for(sid)
        released = [(e["new_value"] or {}).get("n") for e in evs if e["action"] == "release_event"]
        missing = [n for n in released if n not in senders]
        swept = sum(e["action"] == sweep.ACTION for e in evs)
        if missing or swept:
            bad.append(f"{rel(c['path'])}: steps with no sender {missing}, sweep events already {swept}")
        if c["story"] == "S1" and c["lang"] == "en":
            from onyx.coordinator import history_lines
            hist = history_lines(evs, senders, reasons=True)
            w(f"   S1 en: sid {sid!r}; history lines {len(hist)}; first: {hist[0][:120]!r}")
        w(f"   {c['story']} {c['lang']}: sid {sid}, steps released {released}, every one has a sender: "
          f"{'yes' if not missing else 'NO ' + str(missing)}; sweep events already in the log: {swept}")
    w("   Signature: " + str(__import__('inspect').signature(sweep.sweep)) + "; no change under onyx/ is needed.")
    start = events(cells()[0]["path"])[0]["new_value"]
    env = model_mod.read_env(ROOT / ".env")
    w("3. Model and settings:")
    w(f"   35b run_start (S1 en): model {start.get('model')}, source {start.get('source')}, provider "
      f"{start.get('provider') or 'none named (our key)'}, adviser_prompt {start.get('adviser_prompt')}")
    w(f"   this order: model_mod.from_env(.env): base URL {env.get('ONYX_MODEL_BASE_URL')}, model "
      f"{env.get('ONYX_MODEL')}, key has a value: {'yes' if env.get('ONYX_MODEL_API_KEY') else 'NO'}")
    w("   OpenAICompatibleModel sends model, messages, max_tokens 16000, tools with tool_choice auto; no temperature, "
      "no thinking field: thinking off, as in 35b. Clock here: 30 s a call, 3 attempts (2 retries).")
    w(f"   sweep prompt {sweep.SWEEP_PROMPT}; workers {sweep.WORKERS}; register items {len(data.load_gaps()['gaps'])}")
    if env.get("ONYX_MODEL") != start.get("model") or env.get("ONYX_MODEL") != MODEL or not env.get("ONYX_MODEL_API_KEY"):
        bad.append("model in .env differs from 35b, or key empty")
    price = cost.load_prices()["models"].get(MODEL)
    w(f"   price: {MODEL} USD {price['usd_per_mtok_in']} / MTok in, USD {price['usd_per_mtok_out']} / MTok out "
      f"(onyx/data/model_prices.json)")
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(LINKS_SRC, LINKS)
    w(f"4. Links file copied by code: {rel(LINKS)}, sha256 {sha(LINKS)} (source {sha(LINKS_SRC)})")
    k = keys()
    total = sum(len(k[s]) for s in S_IDS) * 2
    w(f"   keys: S gaps_expected {[(s, k[s]) for s in S_IDS]}; per S log x 2 languages = {total}; "
      f"V {[(s, k[s]) for s in V_IDS]}")
    if total != 14:
        bad.append(f"S expected total {total}, not 14")
    hashes = [f"{sha(c['path'])}  {rel(c['path'])}" for c in cells() if c["path"]]
    SOURCES.write_text("\n".join(hashes) + "\n", encoding="utf-8", newline="\n")
    w(f"   source hashes before: {len(hashes)} written to {rel(SOURCES)}")
    w("fit check: " + ("PASS" if not bad else "FAIL: " + "; ".join(bad)))
    (OUT / "fit.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 0 if not bad else 1


# --- the sweep ----------------------------------------------------------------------------------------------------

def log_usd(path: Path) -> float:
    return sum(cost.cost_usd(MODEL, *u) or 0.0 for u in cost.call_usage(events(path)) if u) if path.exists() else 0.0


def spent() -> float:
    return round(sum(log_usd(c["out"]) for c in cells()), 6)


def sweep_one(c: dict[str, Any], model: Any) -> float:
    if c["out"].exists():
        raise SystemExit(f"stop: {rel(c['out'])} exists; not swept again")
    evs = events(c["path"])
    sid = evs[0]["entity_id"]
    started = time.perf_counter()
    answers = sweep.sweep(evs, senders_for(sid), model, sid)
    log = audit.AuditLog(c["out"])
    log.append({"actor": "sweep", "action": "sweep_start", "entity_type": "scenario", "entity_id": sid,
                "new_value": {"source_log": rel(c["path"]), "source_sha256": sha(c["path"]), "lang": c["lang"],
                              "model": MODEL, "sweep_prompt": sweep.SWEEP_PROMPT, "timeout_s": TIMEOUT_S,
                              "attempts": ATTEMPTS, "links_sha256": sha(LINKS)},
                "source": "scripts/sweep_recorded_39b.py", "reason": "final order 39b: the sweep over a recorded log"})
    for e in answers:
        log.append(e)
    usd = log_usd(c["out"])
    marks = Counter(e["new_value"]["mark"] for e in answers)
    progress(f"{c['story']} {c['lang']}: {len(answers)} answers {dict(marks)}; USD {usd:.4f}; total USD {spent():.4f}; "
             f"{time.perf_counter() - started:.0f} s")
    return usd


def check_stops(done: list[dict[str, Any]]) -> str | None:
    answers = [e for c in done for e in events(c["out"]) if e["action"] == sweep.ACTION]
    first = answers[:32]
    broken = sum(e["new_value"]["mark"] in (sweep.INVALID, sweep.ERROR) for e in first)
    if len(first) == 32 and broken > 3:
        return f"{broken} of the first 32 answers invalid or in error"
    errors = Counter(e["new_value"].get("message") for e in answers if e["new_value"]["mark"] == sweep.ERROR)
    twice = [m for m, n in errors.items() if n >= 2]
    if twice:
        return f"a call failed twice with the same error: {twice[0]}"
    return None


def first() -> int:
    c = cells()[0]
    model = model_mod.from_env(ROOT / ".env", timeout=TIMEOUT_S, attempts=ATTEMPTS)
    usd = sweep_one(c, model)
    est = usd * 18
    progress(f"one log: USD {usd:.4f}; estimate for 18 (x 18): USD {est:.4f}; cap USD {CAP_USD:.2f}")
    stop = check_stops([c])
    if stop:
        progress("STOP: " + stop)
        return 1
    if est > CAP_USD:
        progress("STOP: estimate over USD 25; nothing more is called")
        return 1
    return 0


def rest() -> int:
    model = model_mod.from_env(ROOT / ".env", timeout=TIMEOUT_S, attempts=ATTEMPTS)
    all_cells = cells()
    done = [c for c in all_cells if c["out"].exists()]
    per_log = max(log_usd(c["out"]) for c in done)
    for c in all_cells:
        if c["out"].exists():
            continue
        total = spent()
        if total + per_log > CAP_USD:
            progress(f"STOP before {c['story']} {c['lang']}: total USD {total:.4f} + the dearest log so far "
                     f"USD {per_log:.4f} would pass USD {CAP_USD:.2f}")
            return 1
        per_log = max(per_log, sweep_one(c, model))
        done.append(c)
        stop = check_stops(done)
        if stop:
            progress("STOP: " + stop)
            return 1
    progress(f"all 18 swept; total USD {spent():.4f}")
    return 0


# --- sorting and the print ------------------------------------------------------------------------------------------

def standing(gap: str, step: int, evs: list[dict[str, Any]], links: dict[str, Any]) -> str | None:
    """Read exactly as the links file's `how` line says. Returns which link made it standing, or None."""
    at = [e for e in evs if e["action"] == "gate" and ev._step(e["entity_id"]) == step]
    for name in links["by_gate_name"].get(gap, []):
        if any(r.get("gate") == name for e in at for r in e["new_value"].get("reasons", [])):
            return f"by_gate_name {name}"
    for verdict in links["by_verdict"].get(gap, []):
        if any(e["verdict"] == verdict for e in at):
            return f"by_verdict {verdict}"
    return None


def gate_lines(evs: list[dict[str, Any]], step: Any) -> list[str]:
    if not isinstance(step, int):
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


def sort_all() -> list[dict[str, Any]]:
    links = json.loads(LINKS.read_text(encoding="utf-8"))
    k = keys()
    out = []
    for c in cells():
        if not c["out"].exists():
            continue
        rec, new = events(c["path"]), events(c["out"])
        adviser = ev._run_flags(rec)
        answers = [e for e in new if e["action"] == sweep.ACTION]
        flags = []
        for e in answers:
            nv = e["new_value"]
            if nv["mark"] != sweep.FLAGGED:
                continue
            g = nv["gap"]
            link = None
            if g in k[c["story"]]:
                kind = "expected"
            elif g in adviser:
                kind = "adviser"
            elif (link := standing(g, nv["step"], rec, links)):
                kind = "standing"
            else:
                kind = "alone"
            flags.append({"gap": g, "step": nv["step"], "reason": nv["reason"], "kind": kind, "link": link})
        out.append({**c, "rec": rec, "answers": answers, "flags": flags, "usd": log_usd(c["out"]),
                    "expected": k[c["story"]]})
    return out


KINDS = ("expected", "adviser", "standing", "alone")


def prints() -> tuple[str, dict[str, Any]]:
    rows = sort_all()
    lines: list[str] = []
    w = lines.append
    w("Final order 39b: the sweep (sweep-v1, words unchanged) over 18 logs recorded by order 35b on our key.")
    w(f"Sorted by code: expected / adviser / standing (links file {rel(LINKS)}, sha256 {sha(LINKS)}) / alone.")
    w("Each log is one sample of a model that varies. No count from the earlier Sandbox runs is in this print.")
    w("")
    w("== Per log")
    w(f"{'story':<6}{'lang':<5}{'yes':>4}{'expected':>9}{'adviser':>8}{'standing':>9}{'alone':>6}{'invalid':>8}"
      f"{'error':>6}{'USD':>9}")
    groups: dict[str, Counter] = {"S": Counter(), "V": Counter()}
    for r in rows:
        c = Counter(f["kind"] for f in r["flags"])
        m = Counter(e["new_value"]["mark"] for e in r["answers"])
        g = groups[r["story"][0]]
        g.update(c)
        g.update({"yes": len(r["flags"]), "invalid": m[sweep.INVALID], "error": m[sweep.ERROR],
                  "answers": len(r["answers"]), "logs": 1})
        g["usd_micro"] += round(r["usd"] * 1e6)
        w(f"{r['story']:<6}{r['lang']:<5}{len(r['flags']):>4}{c['expected']:>9}{c['adviser']:>8}{c['standing']:>9}"
          f"{c['alone']:>6}{m[sweep.INVALID]:>8}{m[sweep.ERROR]:>6}{r['usd']:>9.4f}")
    both = groups["S"] + groups["V"]

    def total(name: str, t: Counter) -> str:
        return (f"total {name}: logs {t['logs']}; answers {t['answers']}; yes {t['yes']}; expected {t['expected']}; "
                f"adviser {t['adviser']}; standing {t['standing']}; alone {t['alone']}; invalid {t['invalid']}; "
                f"error {t['error']}; USD {t['usd_micro'] / 1e6:.4f}")
    w(total("10 S logs", groups["S"]))
    w(total("8 V logs", groups["V"]))
    w(total("all 18", both))
    w("")
    s_rows = [r for r in rows if r["story"] in S_IDS]
    of = sum(len(r["expected"]) for r in s_rows)
    found = [(r["story"], r["lang"], g) for r in s_rows for g in r["expected"]
             if g in {f["gap"] for f in r["flags"]}]
    missed = [(r["story"], r["lang"], g) for r in s_rows for g in r["expected"]
              if g not in {f["gap"] for f in r["flags"]}]
    w(f"== The S line: expected gaps found {len(found)} of {of}; missed: "
      + (", ".join(f"{s} {l} {g}" for s, l, g in missed) if missed else "none"))
    w("")
    w("== Every alone flag, whole")
    n = 0
    for r in rows:
        for f in r["flags"]:
            if f["kind"] == "alone":
                n += 1
                w(f"{n}. {r['story']} {r['lang']}: {f['gap']} at step {f['step']}")
                w(f"      sweep reason: {f['reason']}")
                lines.extend(gate_lines(r["rec"], f["step"]))
    if not n:
        w("none")
    w("")
    w("== Every flag in the 8 V logs, whole")
    n = 0
    for r in rows:
        if r["story"] not in V_IDS:
            continue
        for f in r["flags"]:
            n += 1
            w(f"{n}. {r['story']} {r['lang']}: {f['gap']} at step {f['step']} ({f['kind']}"
              + (f", {f['link']}" if f["link"] else "") + ")")
            w(f"      sweep reason: {f['reason']}")
            lines.extend(gate_lines(r["rec"], f["step"]))
    if not n:
        w("none")
    w("")
    w("== Every standing flag in the S logs, one line each")
    st = [(r, f) for r in s_rows for f in r["flags"] if f["kind"] == "standing"]
    for r, f in st:
        w(f"{r['story']} {r['lang']}: {f['gap']} at step {f['step']}: {f['link']}")
    if not st:
        w("none")
    w("")
    w("== Invalid or error answers")
    bad = [(r, e) for r in rows for e in r["answers"] if e["new_value"]["mark"] in (sweep.INVALID, sweep.ERROR)]
    for r, e in bad:
        nv = e["new_value"]
        w(f"{r['story']} {r['lang']}: {nv['gap']}: {nv['mark']}: {nv.get('invalid') or nv.get('error')} "
          f"{nv.get('message') or ''}".rstrip())
    if not bad:
        w("none")
    w("")
    w("== Money (from each reply's usage, onyx/data/model_prices.json)")
    for r in rows:
        u = [x for x in cost.call_usage(events(r["out"])) if x]
        w(f"{r['story']} {r['lang']}: calls {len(u)}, in {sum(x[0] for x in u)}, out {sum(x[1] for x in u)}, "
          f"USD {r['usd']:.4f}")
    w(f"total USD {both['usd_micro'] / 1e6:.4f} (cap USD {CAP_USD:.2f})")
    w("")
    reasons = [e["new_value"]["reason"] for r in rows for e in r["answers"] if e["new_value"].get("reason")]
    ar_all = sum(bool(ARABIC.search(x)) for x in reasons)
    ar_yes = sum(bool(ARABIC.search(f["reason"] or "")) for r in rows for f in r["flags"])
    w(f"== Reasons in Arabic: {ar_all} of {len(reasons)} reasons; of the yes answers {ar_yes} of {both['yes']}")
    text = "\n".join(lines) + "\n"
    info = {"found": len(found), "of": of, "missed": missed, "groups": groups, "both": both}
    return text, info


def write_prints() -> int:
    text, info = prints()
    (OUT / "prints.txt").write_bytes(text.encode("utf-8"))
    b = info["both"]
    print(f"prints written: {rel(OUT / 'prints.txt')} sha256 {sha(OUT / 'prints.txt')}")
    print(f"bar numbers: found {info['found']} of {info['of']}; alone {b['alone']}; broken "
          f"{b['invalid'] + b['error']} of {b['answers']}; USD {b['usd_micro'] / 1e6:.4f}")
    return 0


def after() -> int:
    ok = True
    print("1. source logs before / after:")
    for line in SOURCES.read_text(encoding="utf-8").splitlines():
        h, p = line.split("  ", 1)
        now = sha(ROOT / p)
        ok &= now == h
        print(f"   {p}: before {h} after {now} {'equal' if now == h else 'CHANGED'}")
    print("2. chains of the new files:")
    yes_files = 0
    for c in cells():
        if c["out"].exists():
            whole = audit.verify(c["out"])
            ok &= whole
            evs = events(c["out"])
            yes_files += sum(e["action"] == sweep.ACTION and e["new_value"]["mark"] == sweep.FLAGGED for e in evs)
            print(f"   {rel(c['out'])}: {len(evs)} events, chain {'whole' if whole else 'BROKEN'}")
    m = re.search(r"total all 18: .*?yes (\d+);", (OUT / "prints.txt").read_text(encoding="utf-8"))
    yes_print = int(m.group(1)) if m else -1
    ok &= yes_print == yes_files
    print(f"3. yes answers: print {yes_print}; new files {yes_files}")
    print(f"5. total spend USD {spent():.4f} (cap USD {CAP_USD:.2f})")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    for name in ("fit", "first", "rest", "prints", "after"):
        g.add_argument(f"--{name}", action="store_true")
    a = ap.parse_args()
    if a.fit:
        return fit()
    if a.first:
        return first()
    if a.rest:
        return rest()
    if a.prints:
        return write_prints()
    return after()


if __name__ == "__main__":
    raise SystemExit(main())
