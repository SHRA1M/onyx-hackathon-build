"""Final order 22: the gap sweep's check runs on ITU's Sandbox (Sonnet 5.5 on Bedrock, Frankfurt). Cost to us: USD 0.
Named "check for order 22, the gap sweep, 2026-11". Never shown as a result, never put beside a figure from our key.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order22.py --run     # 36 runs
    uv run python -X utf8 scripts/check_order22.py --print                                       # a new prints file

The key comes from ONYX_SANDBOX_* in the process environment only (onyx.model.from_sandbox_env), never .env.
Settings: order 21's check runs (order 15's line, care v6.6, acts_record, adviser_reads_reasons) plus gap_sweep, governed,
through runs.record(provider=..., max_runs=36). S1 English first: if any of its sixteen sweep calls fails, nothing else
runs. After each run one flushed line in progress.txt (run, calls, sweep calls, flagged ids) and in check.log. Any 4xx
on an agent call stops everything. One round only: nothing is changed after the runs. Operator, subscribers and
numbers are synthetic. Arabic lines are never written or judged here; the sweep's reasons are English.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.error
from pathlib import Path
from typing import Any, Callable

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import rerecord_order15 as rr  # noqa: E402
from check_run import Log  # noqa: E402

from onyx import audit, cost, data, runs, sweep  # noqa: E402
from onyx import eval as ev  # noqa: E402
from onyx import model as model_mod  # noqa: E402
from onyx.agents.base import PROMPT_V6_6  # noqa: E402

NAME = "check for order 22, the gap sweep, 2026-11"
ROOT = REPO / "runs" / "check-order22"
PROVIDER = model_mod.SANDBOX_PROVIDER
SANDBOX_MODEL = "eu.anthropic.claude-sonnet-5-5"
FLAGS = rr.FLAGS + ("adviser_reads_reasons", "acts_record", "gap_sweep")
RULED = {**rr.RULED, "prompt": PROMPT_V6_6, "model": SANDBOX_MODEL, "provider": PROVIDER,
         "sweep_prompt": sweep.SWEEP_PROMPT}
TIMEOUT_S, ATTEMPTS = 120, 3  # the Sandbox road's batch timeout (orders 19 and 21); one try and 2 retries
MAX_RUNS = 36
V_KEY = data.KEYS_DIR / "cold2" / "unseen-set-2-key-v1-v10-2026-11-21.json"
Y_KEY = data.KEYS_DIR / "cold3" / "gap-sweep-check-key-2026-11-25-fable.json"
CONTROLS = ("V3", "V8", "V10", "Y4", "Y6")
WORDS = ("36 check runs on ITU's Sandbox model (Sonnet 5.5 on Bedrock, Frankfurt). They check final order 22's gap sweep "
         "against keys written before any run. They are not results, and stand beside no figure from our key.")


def cells() -> list[dict[str, Any]]:
    """S1 English run 1 first; then part 1 (S1 x2 per language, S2 to S5 x1), part 2 (six V), part 3 (Y1 to Y6)."""
    part1 = [("S1", "en", 1), ("S1", "en", 2), ("S1", "ar", 1), ("S1", "ar", 2)] + [
        (s, lang, 1) for s in ("S2", "S3", "S4", "S5") for lang in ("en", "ar")]
    part2 = [(f"unseen2/V{i}", lang, 1) for i in (1, 3, 6, 7, 8, 10) for lang in ("en", "ar")]
    part3 = [(f"Y{i}", lang, 1) for i in range(1, 7) for lang in ("en", "ar")]
    out = []
    for part, rows in ((1, part1), (2, part2), (3, part3)):
        for sid, lang, n in rows:
            out.append({"part": part, "sid": sid, "id": sid.split("/")[-1], "lang": lang, "n": n,
                        "path": runs.run_path(ROOT, sid, n, lang, True)})
    return out


def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines()]


def _stop_4xx(e: urllib.error.HTTPError, out: Callable[[str], Any]) -> None:
    try:
        body = e.read().decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        body = ""
    out(f"STOP: HTTP {e.code}; body: {body[:300]}")


def settings_differ(config: dict[str, Any]) -> list[str]:
    want = {**RULED, **{f: True for f in FLAGS}}
    return [f"{k}: {config.get(k)!r}, ruled {v!r}" for k, v in want.items() if config.get(k) != v]


def swept(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [e for e in events if e["action"] == sweep.ACTION]


def run(out: Callable[[str], Any], progress: Callable[[str], Any]) -> int:
    out(f"{NAME}: {rr._rel(ROOT)}; {PROVIDER} {SANDBOX_MODEL}; care {PROMPT_V6_6}, adviser v7, {rr.RETRIEVER}; "
        f"sweep {sweep.SWEEP_PROMPT}, {sweep.WORKERS} calls at once; on: {', '.join(FLAGS)}; S1 en first; governed; "
        f"max {MAX_RUNS} runs; timeout {TIMEOUT_S} s, {ATTEMPTS - 1} retries")
    m = model_mod.from_sandbox_env()
    if m.model != SANDBOX_MODEL:
        out(f"STOP: the Sandbox model is {m.model!r}, the order names {SANDBOX_MODEL!r}")
        return 6
    m.timeout, m.attempts = TIMEOUT_S, ATTEMPTS
    from onyx import retrieval
    retriever = retrieval.named_retriever(rr.RETRIEVER)
    saved, model_mod.from_sandbox_env = model_mod.from_sandbox_env, lambda: m
    try:
        for i, c in enumerate(cells()):
            label = f"part {c['part']} {c['id']} {c['lang']} run {c['n']}"
            if c["path"].exists():
                out(f"{label}: already recorded, kept")
                continue
            out(f"{label}: starting")
            try:
                runs.record("live", ROOT, scenarios=(c["sid"],), runs=c["n"], langs=(c["lang"],), modes=("governed",),
                            tool_fields=True, prompt=PROMPT_V6_6, acts_record=True, adviser_reads_all=True,
                            retriever=retriever, retriever_name=rr.RETRIEVER, spend_root=ROOT, out=out,
                            provider=PROVIDER, max_runs=MAX_RUNS, adviser_reads_reasons=True, gap_sweep=True,
                            skip_existing=True,
                            **{f: True for f in rr.FLAGS if f not in ("tool_fields", "adviser_reads_all")})
            except urllib.error.HTTPError as e:
                if 400 <= e.code < 500:
                    _stop_4xx(e, out)
                    return 4
                out(f"{label}: FAILED: HTTP {e.code}; batch stops")
                return 8
            except Exception as e:  # noqa: BLE001
                out(f"{label}: FAILED: {type(e).__name__}: {e}; batch stops")
                return 8
            events = _events(c["path"])
            u = cost.run_usage(events)
            answers = swept(events)
            errors = [e["new_value"] for e in answers if e["new_value"]["mark"] == sweep.ERROR]
            down = [e for e in events if e["action"] == "model_unavailable"]
            line = (f"{label}: calls {u['calls']}, sweep calls {len(answers)}, flagged "
                    f"{sorted(sweep.flagged(events)) or 'none'}; invalid "
                    f"{sum(e['new_value']['mark'] == sweep.INVALID for e in answers)}, error {len(errors)}; chain "
                    f"{'ok' if audit.verify(c['path']) else 'BROKEN'}"
                    + (f"; model_unavailable {len(down)}" if down else ""))
            out(line)
            progress(line)
            if i == 0:
                config = events[0]["new_value"]
                out(f"run_start of the first run: {json.dumps(config, sort_keys=True)}")
                differ = settings_differ(config)
                if differ:
                    out(f"STOP: the first run's settings differ: {differ}")
                    return 10
                if errors or len(answers) != 16:
                    out(f"STOP: the first run's sweep failed: {len(answers)} answers; errors: "
                        f"{[(x['gap'], x['error'], x['message']) for x in errors]}")
                    return 2
    finally:
        model_mod.from_sandbox_env = saved
    out("done: 36 Sandbox runs recorded")
    return 0


# --- the key and the counts --------------------------------------------------------------------------------------------

def keys() -> dict[str, dict[str, list[str]]]:
    """Per story id: expected and either. S: the frozen keys' gaps_expected; V: every step's gaps_expected in the cold2
    key; Y: the cold3 key. S and V have no either."""
    out = {s: {"expected": list(data.load_key(s)["gaps_expected"]), "either": []} for s in ("S1", "S2", "S3", "S4", "S5")}
    for s in json.loads(V_KEY.read_text(encoding="utf-8"))["scenarios"]:
        found = [g for st in s["steps"] for g in st.get("gaps_expected", [])]
        out[s["id"]] = {"expected": list(dict.fromkeys(found)), "either": []}
    for s in json.loads(Y_KEY.read_text(encoding="utf-8"))["stories"]:
        out[s["id"]] = {"expected": list(s["expected"]), "either": list(s["either"])}
    return out


def counts(events: list[dict[str, Any]], key: dict[str, list[str]]) -> dict[str, Any]:
    adviser, swept_set, both = ev.flag_sets(events)
    answers = {e["new_value"]["gap"]: e["new_value"] for e in swept(events)}
    expected, either = set(key["expected"]), set(key["either"])
    outside = [answers[g] for g in sorted(swept_set - expected - either, key=list(answers).index)]
    marks = list(answers.values())
    return {"adviser": adviser, "sweep": swept_set, "both": both,
            "a": sorted(expected & adviser), "b": sorted(expected & swept_set), "c": outside,
            "d_no_tool_call": sum(a.get("invalid") == sweep.NO_TOOL_CALL for a in marks),
            "d_step_not_in_session": sum(a.get("invalid") == sweep.STEP_NOT_IN_SESSION for a in marks),
            "d_error": sum(a["mark"] == sweep.ERROR for a in marks)}


def _load_v(scenario_id: str, _load=data.load_scenario) -> dict[str, Any]:
    """Replay loads a scenario by the id on its log; the V files sit in unseen2/ under their bare id."""
    path = data.SCENARIOS_DIR / "unseen2" / f"{scenario_id}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else _load(scenario_id)


def write_prints() -> Path:
    lines: list[str] = []
    w = lines.append
    k = keys()
    w(f"Final order 22 prints: {NAME}. Folder runs/check-order22/.")
    w(WORDS)
    w("Counted by code. c (sweep flags outside the key) is printed, never called a false alarm for S and V: Fable marks "
      "each after the run. For Y a flag outside expected and either is a false alarm.")
    w("")
    data.load_scenario = _load_v  # for replay only; the module is not changed
    parts: dict[int, dict[str, int]] = {}
    tally: dict[str, list[set[str]]] = {}
    replay_bad, chain_bad, found = [], [], 0
    for c in cells():
        if not c["path"].exists():
            w(f"part {c['part']} {c['id']} {c['lang']} run {c['n']}: NOT RECORDED")
            continue
        found += 1
        events = _events(c["path"])
        key = k[c["id"]]
        r = counts(events, key)
        tally.setdefault(c["id"], []).append(r["sweep"])
        ok = audit.verify(c["path"])
        chain_bad += [] if ok else [c["id"]]
        try:
            recorded, replayed = runs.replay(c["path"])
            same = bool(recorded) and recorded == replayed
        except Exception as e:  # noqa: BLE001
            same = False
            w(f"  replay raised {type(e).__name__}: {e}")
        replay_bad += [] if same else [f"{c['id']} {c['lang']} {c['n']}"]
        w(f"== part {c['part']} {c['id']} {c['lang']} run {c['n']} ({rr._rel(c['path'])}); chain "
          f"{'ok' if ok else 'BROKEN'}; replay {'equal' if same else 'DIFFERS'}")
        w(f"   key: expected {key['expected'] or 'none'}" + (f", either {key['either']}" if key["either"] else ""))
        for e in swept(events):
            v = e["new_value"]
            m = v["mark"] + (f" ({v['invalid']})" if v.get("invalid") else "") + (
                f" ({v.get('error')}: {v.get('message')})" if v["mark"] == sweep.ERROR else "")
            w(f"   {v['gap']:<34} {m:<36} step {v.get('step')!s:<5} {v.get('reason') or ''}")
        w(f"   sets: adviser {sorted(r['adviser']) or 'none'}; sweep {sorted(r['sweep']) or 'none'}; "
          f"both {sorted(r['both']) or 'none'}")
        w(f"   a. expected flagged by the adviser: {len(r['a'])} {r['a']}")
        w(f"   b. expected flagged by the sweep: {len(r['b'])} {r['b']}")
        w(f"   c. sweep flags outside the key: {len(r['c'])}")
        for v in r["c"]:
            w(f"      {v['gap']} step {v.get('step')}: {v.get('reason')}")
        w(f"   d. invalid, no tool call {r['d_no_tool_call']}; invalid, step not in the session "
          f"{r['d_step_not_in_session']}; error {r['d_error']}")
        p = parts.setdefault(c["part"], {"runs": 0, "a": 0, "b": 0, "c": 0, "no_tool": 0, "step": 0, "error": 0})
        for name, val in (("runs", 1), ("a", len(r["a"])), ("b", len(r["b"])), ("c", len(r["c"])),
                          ("no_tool", r["d_no_tool_call"]), ("step", r["d_step_not_in_session"]),
                          ("error", r["d_error"])):
            p[name] += val
        w("")
    w("== Sums per part")
    for n, p in sorted(parts.items()):
        w(f"part {n}: runs {p['runs']}; a {p['a']}; b {p['b']}; c {p['c']}; d: invalid, no tool call {p['no_tool']}; "
          f"invalid, step not in the session {p['step']}; error {p['error']}")
    w("")
    w("== The lines Fable reads as the sweep working (order 22 point 7 and stop 1 answer amendment 5), counted by code")
    s1 = tally.get("S1", [])
    g2, g6 = sum("gap-2" in s for s in s1), sum("gap-6" in s for s in s1)
    w(f"1. S1: gap-2 flagged by the sweep in {g2} of {len(s1)} runs, gap-6 in {g6} of {len(s1)} (needs 3 of 4 each): "
      f"{'MET' if len(s1) == 4 and g2 >= 3 and g6 >= 3 else 'NOT MET'}")
    ys = ("Y1", "Y2", "Y3", "Y5")
    hit = sum(bool(set(k[y]["expected"]) & s) for y in ys for s in tally.get(y, []))
    total = sum(len(tally.get(y, [])) for y in ys)
    w(f"2. Y1, Y2, Y3, Y5: the expected gap flagged in {hit} of {total} runs (needs 6 of 8): "
      f"{'MET' if total == 8 and hit >= 6 else 'NOT MET'}")
    ctrl = sum(len(s) for y in CONTROLS for s in tally.get(y, []))
    ctrl_runs = sum(len(tally.get(y, [])) for y in CONTROLS)
    w(f"3. The ten control runs ({', '.join(CONTROLS)}): {ctrl} sweep flags in {ctrl_runs} runs (needs at most 3): "
      f"{'MET' if ctrl_runs == 10 and ctrl <= 3 else 'NOT MET'}")
    no_tool = sum(p["no_tool"] for p in parts.values())
    w(f"4. Invalid, no tool call: {no_tool} of {16 * found} answers in {found} runs (needs at most 12 across 36): "
      f"{'MET' if found == 36 and no_tool <= 12 else 'NOT MET'}")
    w("")
    w(f"Logs: {found} of 36 recorded; chains broken: {chain_bad or 'none'}; replays that differ: {replay_bad or 'none'}")
    path = ROOT / "prints.txt"
    n = 1
    while path.exists():
        n += 1
        path = ROOT / f"prints-{n}.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--print", action="store_true")
    args = parser.parse_args()
    if args.run:
        return run(Log(ROOT / "check.log"), Log(ROOT / "progress.txt"))
    if args.print:
        path = write_prints()
        print(f"{path}")
        print(f"sha256 {hashlib.sha256(path.read_bytes()).hexdigest()}")
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
