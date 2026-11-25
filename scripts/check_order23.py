"""Final order 23: the gap sweep's re-check on six new control stories (Z1 to Z6), ITU's Sandbox (Sonnet 5.5 on Bedrock,
Frankfurt). Cost to us: USD 0. Named "check for order 23, the gap sweep's re-check, 2026-11". Never shown as a result,
never put beside a figure from our key.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order23.py --run     # 12 runs
    uv run python -X utf8 scripts/check_order23.py --print                                       # a new prints file

Order 22's run, unchanged (scripts/check_order22.py): same settings, flags, prompt sweep-v1, timeout and retries. Only
the set, the key and the folder differ. The key comes from ONYX_SANDBOX_* in the process environment only. Z1 English
first: if any of its sixteen sweep calls fails, or its run_start differs from order 22's first run_start, nothing else
runs. After each run one flushed line in progress.txt and check.log. One round only: nothing is changed after the runs.
All six stories are controls; this counts false alarms only. Operator, subscribers and numbers are synthetic.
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

import check_order22 as c22  # noqa: E402
import rerecord_order15 as rr  # noqa: E402
from check_run import Log  # noqa: E402

from onyx import audit, cost, data, runs, sweep  # noqa: E402
from onyx import eval as ev  # noqa: E402
from onyx import model as model_mod  # noqa: E402
from onyx.agents.base import PROMPT_V6_6  # noqa: E402

NAME = "check for order 23, the gap sweep's re-check, 2026-11"
ROOT = REPO / "runs" / "check-order23"
ORDER22_FIRST = REPO / "runs" / "check-order22" / "S1" / "run1.jsonl"
KEY = data.KEYS_DIR / "cold3" / "gap-sweep-recheck-key-2026-11-25-fable.json"
MAX_RUNS = 12
STORIES = tuple(f"Z{i}" for i in range(1, 7))
LINE_FALSE_ALARMS, LINE_NO_TOOL_CALL = 3, 4  # order 23, check runs point 6, written before any run
WORDS = ("12 check runs on ITU's Sandbox model (Sonnet 5.5 on Bedrock, Frankfurt). They re-check final order 22's gap "
         "sweep on six control stories against a key written before any run. They are not results, and stand beside "
         "no figure from our key.")


def cells() -> list[dict[str, Any]]:
    """Z1 English first, then Z1 Arabic and Z2 to Z6 in both languages, one run each."""
    rows = [(s, lang) for s in STORIES for lang in ("en", "ar")]
    return [{"id": s, "lang": lang, "n": 1, "path": runs.run_path(ROOT, s, 1, lang, True)} for s, lang in rows]


def differs_from_order22(config: dict[str, Any]) -> list[str]:
    first = c22._events(ORDER22_FIRST)[0]["new_value"]
    names = sorted(set(first) | set(config))
    return [f"{k}: {config.get(k)!r}, order 22 {first.get(k)!r}" for k in names if config.get(k) != first.get(k)]


def run(out: Callable[[str], Any], progress: Callable[[str], Any]) -> int:
    out(f"{NAME}: {rr._rel(ROOT)}; {c22.PROVIDER} {c22.SANDBOX_MODEL}; care {PROMPT_V6_6}, adviser v7, "
        f"{rr.RETRIEVER}; sweep {sweep.SWEEP_PROMPT}, {sweep.WORKERS} calls at once; on: {', '.join(c22.FLAGS)}; "
        f"Z1 en first; governed; max {MAX_RUNS} runs; timeout {c22.TIMEOUT_S} s, {c22.ATTEMPTS - 1} retries")
    m = model_mod.from_sandbox_env()
    if m.model != c22.SANDBOX_MODEL:
        out(f"STOP: the Sandbox model is {m.model!r}, the order names {c22.SANDBOX_MODEL!r}")
        return 6
    m.timeout, m.attempts = c22.TIMEOUT_S, c22.ATTEMPTS
    from onyx import retrieval
    retriever = retrieval.named_retriever(rr.RETRIEVER)
    saved, model_mod.from_sandbox_env = model_mod.from_sandbox_env, lambda: m
    try:
        for i, c in enumerate(cells()):
            label = f"{c['id']} {c['lang']} run {c['n']}"
            if c["path"].exists():
                out(f"{label}: already recorded, kept")
                continue
            out(f"{label}: starting")
            try:
                runs.record("live", ROOT, scenarios=(c["id"],), runs=c["n"], langs=(c["lang"],), modes=("governed",),
                            tool_fields=True, prompt=PROMPT_V6_6, acts_record=True, adviser_reads_all=True,
                            retriever=retriever, retriever_name=rr.RETRIEVER, spend_root=ROOT, out=out,
                            provider=c22.PROVIDER, max_runs=MAX_RUNS, adviser_reads_reasons=True, gap_sweep=True,
                            skip_existing=True,
                            **{f: True for f in rr.FLAGS if f not in ("tool_fields", "adviser_reads_all")})
            except urllib.error.HTTPError as e:
                if 400 <= e.code < 500:
                    c22._stop_4xx(e, out)
                    return 4
                out(f"{label}: FAILED: HTTP {e.code}; batch stops")
                return 8
            except Exception as e:  # noqa: BLE001
                out(f"{label}: FAILED: {type(e).__name__}: {e}; batch stops")
                return 8
            events = c22._events(c["path"])
            u = cost.run_usage(events)
            answers = c22.swept(events)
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
                differ = differs_from_order22(config) + c22.settings_differ(config)
                if differ:
                    out(f"STOP: the first run's settings differ from order 22's first run_start: {differ}")
                    return 10
                if errors or len(answers) != 16:
                    out(f"STOP: the first run's sweep failed: {len(answers)} answers; errors: "
                        f"{[(x['gap'], x['error'], x['message']) for x in errors]}")
                    return 2
    finally:
        model_mod.from_sandbox_env = saved
    out(f"done: {MAX_RUNS} Sandbox runs recorded")
    return 0


def keys() -> dict[str, dict[str, list[str]]]:
    return {s["id"]: {"expected": list(s["expected"]), "either": list(s["either"])}
            for s in json.loads(KEY.read_text(encoding="utf-8"))["stories"]}


def write_prints() -> Path:
    lines: list[str] = []
    w = lines.append
    k = keys()
    w(f"Final order 23 prints: {NAME}. Folder runs/check-order23/.")
    w(WORDS)
    w("Counted by code against the cold3 re-check key. All six stories are controls: expected is empty. A sweep flag in "
      "'either' is not a false alarm; every other sweep flag is.")
    w("")
    tot = {"runs": 0, "answers": 0, "either": 0, "fa": 0, "no_tool": 0, "step": 0, "error": 0}
    replay_bad, chain_bad = [], []
    for c in cells():
        label = f"{c['id']} {c['lang']} run {c['n']}"
        if not c["path"].exists():
            w(f"{label}: NOT RECORDED")
            continue
        events = c22._events(c["path"])
        key = k[c["id"]]
        r = c22.counts(events, key)
        answers = c22.swept(events)
        in_either = sorted(r["sweep"] & set(key["either"]))
        ok = audit.verify(c["path"])
        chain_bad += [] if ok else [label]
        try:
            recorded, replayed = runs.replay(c["path"])
            same = bool(recorded) and recorded == replayed
        except Exception as e:  # noqa: BLE001
            same = False
            w(f"  replay raised {type(e).__name__}: {e}")
        replay_bad += [] if same else [label]
        w(f"== {label} ({rr._rel(c['path'])}); chain {'ok' if ok else 'BROKEN'}; replay "
          f"{'equal' if same else 'DIFFERS'}")
        w(f"   key: expected {key['expected'] or 'none'}; either {key['either'] or 'none'}")
        w(f"   the {len(answers)} answers in register order (id, mark, step, reason):")
        for e in answers:
            v = e["new_value"]
            m = v["mark"] + (f" ({v['invalid']})" if v.get("invalid") else "") + (
                f" ({v.get('error')}: {v.get('message')})" if v["mark"] == sweep.ERROR else "")
            w(f"   {v['gap']:<8} {m:<40} step {v.get('step')!s:<5} {v.get('reason') or ''}")
        w(f"   sets: adviser {sorted(r['adviser']) or 'none'}; sweep {sorted(r['sweep']) or 'none'}; "
          f"both {sorted(r['both']) or 'none'}")
        w(f"   flags in either: {len(in_either)} {in_either}")
        w(f"   false alarms (sweep flags outside either): {len(r['c'])}")
        for v in r["c"]:
            w(f"      {v['gap']} step {v.get('step')}: {v.get('reason')}")
        w(f"   invalid, no tool call {r['d_no_tool_call']}; invalid, step not in the session "
          f"{r['d_step_not_in_session']}; error {r['d_error']}")
        w("")
        for name, val in (("runs", 1), ("answers", len(answers)), ("either", len(in_either)), ("fa", len(r["c"])),
                          ("no_tool", r["d_no_tool_call"]), ("step", r["d_step_not_in_session"]),
                          ("error", r["d_error"])):
            tot[name] += val
    w("== Summed")
    w(f"runs {tot['runs']}; answers {tot['answers']}; flags in either {tot['either']}; false alarms {tot['fa']}; "
      f"invalid, no tool call {tot['no_tool']}; invalid, step not in the session {tot['step']}; error {tot['error']}")
    w("")
    full = tot["runs"] == MAX_RUNS and tot["answers"] == 16 * MAX_RUNS
    w("== The two lines Fable reads as the sweep passing (order 23, check runs point 6), counted by code")
    w(f"1. False alarms across the 12 runs ({tot['answers']} answers): {tot['fa']} (at most {LINE_FALSE_ALARMS}): "
      f"{'MET' if full and tot['fa'] <= LINE_FALSE_ALARMS else 'NOT MET'}")
    w(f"2. Answers 'invalid, no tool call': {tot['no_tool']} (at most {LINE_NO_TOOL_CALL}): "
      f"{'MET' if full and tot['no_tool'] <= LINE_NO_TOOL_CALL else 'NOT MET'}")
    w("")
    w(f"Logs: {tot['runs']} of {MAX_RUNS} recorded; chains broken: {chain_bad or 'none'}; replays that differ: "
      f"{replay_bad or 'none'}")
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
