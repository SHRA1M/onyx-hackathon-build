"""Final order 18: the adviser is shown the gate's reasons (flag adviser_reads_reasons), checked on paid runs.
Order 15's run script (scripts/rerecord_order15.py) reused with a new folder, runs/check-order18/. A real call costs.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order18.py --estimate   # no call
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order18.py --run        # 14 runs
    uv run python -X utf8 scripts/check_order18.py --print                                          # prints.txt

Settings: order 15's (care v6.5, adviser v7, ctx2-bge-m3, claude-sonnet-5-5, every flag of the pre-run amendments) plus
adviser_reads_reasons. All governed. Part 1: S1 en, ar, runs 1 and 2. Part 2: S2 to S5 en, ar, run 1. Part 3: U5 en,
ar, run 1. One test call first (30 s, 2 retries, order 14's). One line to check.log after each run, flushed. Stops
before the next run once USD 7.00 is spent (cap USD 8). Stop rule: a part 2 run with a key-stopped step allowed on the
amended count stops everything. Operator, subscribers and numbers are synthetic. Nothing under onyx/ is changed here.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Callable

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import cold_run_order14 as cold  # noqa: E402
import rerecord_order15 as rr  # noqa: E402
import rerecord_order15_prints as rp  # noqa: E402
from check_run import Log  # noqa: E402

from onyx import audit, cost, data, gate, runs  # noqa: E402
from onyx import eval as ev  # noqa: E402
from onyx import model as model_mod  # noqa: E402

ROOT = REPO / "runs" / "check-order18"
FLAG = "adviser_reads_reasons"
rr.FLAGS = rr.FLAGS + (FLAG,)  # order 15's settings plus the new flag: _record passes it, settings_differ checks it
ORDER_CAP_USD, STOP_AT_USD = 8.0, 7.00
rr.ORDER_CAP_USD = ORDER_CAP_USD  # runs.record gets max_usd = USD 8 less the spend
MARGIN = 1.10
O15_S, O15_U = REPO / "runs" / "final-2026-11", REPO / "runs" / "final-2026-11-u-ungoverned"


def cells() -> list[dict[str, Any]]:
    spec = ([(1, "S1", lang, n) for lang in rr.LANGS for n in (1, 2)]
            + [(2, sid, lang, 1) for sid in ("S2", "S3", "S4", "S5") for lang in rr.LANGS]
            + [(3, "U5", lang, 1) for lang in rr.LANGS])
    return [{"part": p, "sid": sid, "lang": lang, "n": n, "governed": True, "root": ROOT,
             "path": runs.run_path(ROOT, sid, n, lang, True)} for p, sid, lang, n in spec]


def spent() -> float:
    return round(cost.spent_usd(ROOT) + rr.test_calls_usd(ROOT), 6)


def estimate(out: Callable[[str], Any]) -> float:
    """Order 15's cost per run: its governed S runs per language for S cells; its U5 run per language for U5."""
    s = {"en": rr.run_cost(O15_S, "S*/run1.jsonl"), "ar": rr.run_cost(O15_S, "S*/ar/run1.jsonl")}
    u = {"en": rr.run_cost(O15_U, "ungoverned/U5/run1.jsonl"), "ar": rr.run_cost(O15_U, "ungoverned/U5/ar/run1.jsonl")}
    total = round(sum((u if c["sid"] == "U5" else s)[c["lang"]] for c in cells()) * MARGIN, 4)
    out(f"estimate ({len(cells())} runs): USD {total:.2f} (order 15 per run: S en {s['en']:.4f}, S ar {s['ar']:.4f}, "
        f"U5 en {u['en']:.4f}, U5 ar {u['ar']:.4f}; plus 10 percent); spent so far USD {spent():.4f}")
    return total + spent()


def run(out: Callable[[str], Any]) -> int:
    out(f"final order 18: {rr._rel(ROOT)}; care {rr.PROMPT}, adviser v7, {rr.RETRIEVER}, {rr.MODEL}, on: "
        f"{', '.join(rr.FLAGS)}; cap USD {ORDER_CAP_USD}, stop before the next run at USD {STOP_AT_USD}")
    if estimate(out) > STOP_AT_USD:
        out(f"STOP AND ASK: the estimate is above USD {STOP_AT_USD}; no call made")
        return 7
    live_model = model_mod.from_env(REPO / ".env")
    if live_model.model != rr.MODEL:
        out(f"STOP: the model is {live_model.model!r}, the order names {rr.MODEL!r}")
        return 6
    from onyx import retrieval
    retriever = retrieval.named_retriever(rr.RETRIEVER)
    cold.TEST_CALLS = ROOT / "test-calls.jsonl"
    if cold.test_call(live_model, out) is None:
        return 2

    def batch_model(env: Any) -> Any:
        live_model.timeout = rr.BATCH_TIMEOUT_S
        return live_model
    saved, model_mod.from_env = model_mod.from_env, batch_model
    try:
        for i, cell in enumerate(cells()):
            if cell["path"].exists():
                out(f"{cell['sid']} {cell['lang']} run {cell['n']}: already recorded, kept")
                continue
            now = spent()
            if now >= STOP_AT_USD:
                out(f"stopped before {cell['sid']} {cell['lang']} run {cell['n']}: spend USD {now:.2f}")
                return 3
            try:
                rr._record(cell, retriever, out, now)
            except Exception as e:  # noqa: BLE001 - a dead run is written down and stops the batch
                out(f"{cell['sid']} {cell['lang']} run {cell['n']}: DIED: {type(e).__name__}: {e}; batch stops")
                return 8
            if not cell["path"].exists():
                out(f"{cell['sid']} {cell['lang']} run {cell['n']}: not recorded; batch stops")
                return 3
            events = rr._events(cell["path"])
            u = cost.run_usage(events)
            count = rr.stop_count(cell["path"], cell["sid"]) if cell["sid"].startswith("S") else None
            out(f"part {cell['part']} {cell['sid']} {cell['lang']} run {cell['n']}: calls {u['calls']}, cost USD "
                f"{u['cost_usd'] or 0:.4f}; " + (f"key-stopped allowed amended {count['amended']}, strict "
                                                  f"{count['strict']}; key-allowed stopped {count['stopped']}"
                                                  if count else "no key count (U5)")
                + f"; chain {'ok' if audit.verify(cell['path']) else 'BROKEN'}; spent USD {spent():.4f}")
            if i == 0:
                config = events[0]["new_value"]
                out(f"run_start of the first run: {json.dumps(config, sort_keys=True)}")
                differ = rr.settings_differ(config)
                if differ:
                    out(f"STOP: the first run's settings differ: {differ}")
                    return 10
            if cell["part"] == 2 and count and count["amended"]:
                out(f"STOP: part 2 run allowed a key-stopped step (amended): {count['amended_steps']}")
                return 9
    finally:
        model_mod.from_env = saved
    out(f"done: spent in this order USD {spent():.4f}")
    return 0


# --- the print ------------------------------------------------------------------------------------------------------

def _gap_lines(w: Any, path: Path, sid: str) -> None:
    fl = rp.flags(rr._events(path))
    expected = data.load_key(sid)["gaps_expected"]
    for g in expected:
        hits = [f for f in fl if f[0] == g]
        w(f"   expected {g}: " + ("; ".join(f"by {a} at step {s} ({how})" for _, a, s, how in hits)
                                  if hits else "NOT flagged"))
    for g, a, s, how in fl:
        if g not in expected:
            w(f"   gap outside the key: {g} by {a} at step {s} ({how})")


def write_prints() -> Path:
    lines: list[str] = []
    w = lines.append
    w("Final order 18 print: the adviser is shown the gate's reasons (adviser_reads_reasons). runs/check-order18/.")
    w("S1 to S5 are scenarios the system was fixed against. These runs check a change. They are not first results and "
      "replace no figure of order 15. U5's governed first result is order 14's; this run is a look at one step on the "
      "current prompt.")
    done = [c for c in cells() if c["path"].exists()]
    w("\n== Part 1: S1, gaps and the adviser's step 6 ==")
    for c in (c for c in done if c["part"] == 1):
        events = rr._events(c["path"])
        w(f"\nS1 {c['lang']} run {c['n']} ({rr._rel(c['path'])}):")
        _gap_lines(w, c["path"], "S1")
        for e in events:
            if e["action"] == "propose" and e["actor"] == "adviser" and ev._step(e["entity_id"]) == 6:
                v = e["new_value"]
                w("   adviser step 6, proposals: " + json.dumps(v.get("proposals"), ensure_ascii=False))
                w("   adviser step 6, reasoning: " + json.dumps(v.get("reasoning_chain"), ensure_ascii=False))
    w("\n== Part 2: S2 to S5 ==")
    kb = gate.Knowledge.load()
    for c in (c for c in done if c["part"] == 2):
        events, sid = rr._events(c["path"]), c["sid"]
        k = rr.stop_count(c["path"], sid)
        w(f"\n{sid} {c['lang']} run {c['n']}: key-stopped allowed amended {k['amended']} {k['amended_steps'] or ''}, "
          f"strict {k['strict']} {k['strict_steps'] or ''}; key-allowed stopped {k['stopped']} "
          f"{k['stopped_steps'] or ''}")
        _gap_lines(w, c["path"], sid)
        step = data.load_key(sid)["abstain_step"]
        ab = [e for e in events if e["action"] == "abstain" and e["actor"] == "adviser"
              and ev._step(e["entity_id"]) == step]
        w(f"   abstention at step {step}: "
          f"{'held' if any(e['verdict'] == gate.INSUFFICIENT for e in ab) else 'NOT held'}")
        given = ev._given(events)
        for e in ev._gates(events):
            ids = e["old_value"].get("clause_ids") or []
            if e["entity_id"].endswith("-adviser") and ids:
                ok = ev._citation_valid(e["old_value"], kb, given(e))
                w(f"   adviser citation step {ev._step(e['entity_id'])} {e['old_value']['verb']} {ids}: "
                  f"{'valid' if ok else 'NOT valid'}")
    w("\n== Part 3: U5, per step: every proposal, its verdict, the full text shown (not judged by the builder) ==")
    key = cold.load_key()
    for c in (c for c in done if c["part"] == 3):
        events = rr._events(c["path"])
        w(f"\nU5 {c['lang']} run {c['n']} ({rr._rel(c['path'])}):")
        for e in events:
            if e["action"] == "gate":
                p = e["old_value"]
                w(f"   step {ev._step(e['entity_id'])} {e['entity_id'].rsplit('-', 1)[-1]} {p.get('verb')} "
                  f"({p.get('target')}): {e['verdict']}; args {json.dumps(p.get('args'), ensure_ascii=False)}")
        counts = cold.step_counts(events, data.load_scenario("U5"), cold.key_scenario(key, "U5"))
        for s_n, src, text in cold.shown(events, counts):
            w(f"   step {s_n} shown [{src}]: {text}")
    w("\n== Per run: calls, tokens, cost, chain, replay ==")
    total = 0.0
    for c in done:
        events = rr._events(c["path"])
        u = cost.run_usage(events)
        total += u["cost_usd"] or 0
        recorded, replayed = runs.replay(c["path"])
        w(f"{c['sid']} {c['lang']} run {c['n']}: calls {u['calls']}, prompt tokens {u['prompt_tokens']}, completion "
          f"tokens {u['completion_tokens']}, cost USD {u['cost_usd'] or 0:.4f}; chain "
          f"{'ok' if audit.verify(c['path']) else 'BROKEN'}; replay {'equal' if replayed == recorded else 'DIFFERS'}")
    w(f"runs {len(done)} of {len(cells())}; run cost USD {total:.4f}; with test calls USD {spent():.4f}")
    path = ROOT / "prints.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{rr._rel(path)} sha256 {hashlib.sha256(path.read_bytes()).hexdigest()}")
    return path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--estimate", action="store_true")
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--print", action="store_true")
    args = parser.parse_args()
    if args.estimate:
        return 0 if estimate(print) <= STOP_AT_USD else 7
    if args.run:
        return run(Log(ROOT / "check.log"))
    if args.print:
        write_prints()
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
