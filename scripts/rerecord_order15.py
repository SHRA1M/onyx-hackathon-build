"""Final order 15: the re-record (hq final-order-15-re-record-2026-11-21.md). A real model call costs money.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/rerecord_order15.py --estimate   # no call
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/rerecord_order15.py --part 1     # 10 runs
    ... --part 3 (10 runs), --part 4 (14 runs)

The measured system (pre-run amendments 2026-11-22, 17f line 2026-11-23): tool_fields, care prompt v6.5,
adviser_reads_all (adviser v7), retriever ctx2-bge-m3, the model in .env (claude-sonnet-5-5, checked), and the fifteen
flags in FLAGS all on, passed by name. The first run's run_start is printed and checked before the second run starts.

- Part 1: governed run 1 of S1 to S5, English then Arabic, into runs/final-2026-11/ (10 runs).
- Part 2: removed by amendment 1 (final-order-15-amendment-1-2026-11-21-fable.md): one run of each, not three.
- Part 3: ungoverned run 1, into runs/final-2026-11/ungoverned/ (10 runs; amendment 1: runs=1).
- Part 4: U1 to U7 ungoverned, English and Arabic, once each, into runs/final-2026-11-u-ungoverned/ (14 runs).

Each part: the refusal check (a folder holds no run the part did not skip on purpose), the estimate, one test call (30 s
limit, 2 retries), then the runs, one runs.record call per run so that a line goes to ROOT/check.log (flushed) as each
run finishes. Batch: 60 s a call. Spend is counted over the two new folders only (cost.spent_usd, plus the test calls
in ROOT/test-calls.jsonl); the script stops before the next run at USD 11.50 (order cap USD 13, amendment 1, restated by the pre-run amendments).

Stop rule (governed runs, parts 1 and 2): order 5's count (scripts/check_run.py against_key): key-stopped steps the
gate allowed, amended (ruling on interim 8) and strict (the first rule) side by side, and key-allowed steps stopped.
A part with a key-stopped step allowed on the amended count, a run that died, or a failed model call does not let
the next part start. A run that dies on a model or network error before its first step is answered is moved to
ROOT/_died/ and started once more; any other dead run is left where it is and the part stops.

Operator, subscribers and numbers are synthetic. Nothing under onyx/ is changed by this script.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Callable

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import cold_run_order14 as cold  # noqa: E402  (order 14's test call, reused)
from check_run import Log, against_key  # noqa: E402  (order 5's log and scored count, unchanged)

from onyx import audit, cost, runs  # noqa: E402
from onyx import model as model_mod  # noqa: E402

ROOT = REPO / "runs" / "final-2026-11"
UROOT = REPO / "runs" / "final-2026-11-u-ungoverned"
S_SCENARIOS = ("S1", "S2", "S3", "S4", "S5")
U_SCENARIOS = ("U1", "U2", "U3", "U4", "U5", "U6", "U7")
LANGS = ("en", "ar")
MODEL, PROMPT, RETRIEVER = "claude-sonnet-5-5", "v6.5", "ctx2-bge-m3"  # pre-run amendments: v6.5
FLAGS = ("dates_by_code", "authority_hold", "facts_by_code", "message_by_code", "notice_by_code", "data_by_code",
         "notice_reask", "message_reask", "reask_same_act", "reask_price_line", "reply_price_by_code",
         "cancel_by_subscriber", "complaint_to_subscriber")  # every one on (pre-run amendments; the last two: 17f)
FLAGS = FLAGS + ("tool_fields", "adviser_reads_all")
RULED = {"prompt": PROMPT, "adviser_prompt": "v7", "retriever": RETRIEVER, "model": MODEL}
ORDER_CAP_USD, STOP_AT_USD = 13.0, 11.50  # amendment 1 (was 32, 29); pre-run amendments 2026-11-22: 11.50
PARTS = (1, 3, 4)  # amendment 1: part 2 (governed runs 2 and 3) removed
BATCH_TIMEOUT_S = 60
MARGIN = 1.10  # as cost.py adds 10 percent
S_BASIS = REPO / "runs" / "check-order9" / "v7-2026-11-20"  # order 9: tool_fields, Sonnet 5.5, governed S runs
U_BASIS = REPO / "runs" / "final-cold-2026-11"  # order 14: v6.2, governed U runs, run 1
FAILED_CALL = {"model_unavailable"}


# --- the cells of each part ------------------------------------------------------------------------------------------

def cells(part: int, root: Path | None = None, uroot: Path | None = None) -> list[dict[str, Any]]:
    """The runs a part records, in order: scenario, language, run, mode, folder, log path."""
    root, uroot = root or ROOT, uroot or UROOT
    if part == 4:
        spec = [(sid, lang, 1, False, uroot) for sid in U_SCENARIOS for lang in LANGS]
    else:
        governed, ns = {1: (True, (1,)), 3: (False, (1,))}[part]  # amendment 1: one run each
        spec = [(sid, lang, n, governed, root) for sid in S_SCENARIOS for lang in LANGS for n in ns]
    return [{"sid": sid, "lang": lang, "n": n, "governed": g, "root": r, "path": runs.run_path(r, sid, n, lang, g)}
            for sid, lang, n, g, r in spec]


def logs_in(root: Path) -> set[Path]:
    """Every run log under a folder, the ones moved to _died/ left out."""
    if not root.exists():
        return set()
    return {p.resolve() for p in root.rglob("run*.jsonl") if "_died" not in p.relative_to(root).parts}


def refusal(part: int, root: Path | None = None, uroot: Path | None = None) -> str | None:
    """A part starts only when the folders hold exactly the runs of the parts before it, all of them, and nothing
    else: a run it did not skip on purpose is a reason to refuse."""
    root, uroot = root or ROOT, uroot or UROOT
    earlier = {c["path"].resolve() for p in PARTS if p < part for c in cells(p, root, uroot)}
    present = logs_in(root) | logs_in(uroot)
    stray = sorted(present - earlier)
    missing = sorted(earlier - present)
    if stray:
        return f"part {part} refused: the folders already hold runs it would not skip on purpose: " + ", ".join(
            _rel(p) for p in stray)
    if missing:
        return f"part {part} refused: an earlier part is not whole; missing " + ", ".join(_rel(p) for p in missing)
    return None


def _rel(path: Path) -> str:
    try:
        return Path(path).resolve().relative_to(REPO).as_posix()
    except ValueError:
        return Path(path).as_posix()


# --- the stop rule ---------------------------------------------------------------------------------------------------

def stop_count(path: Path, sid: str) -> dict[str, Any]:
    """Order 5's scored count on one governed log: key-stopped steps allowed (amended and strict) and key-allowed
    steps stopped, each with its steps."""
    r = against_key(Path(path), sid)
    return {"amended": len(r["allowed_bad"]), "strict": len(r["allowed_first"]), "stopped": len(r["stopped_good"]),
            "amended_steps": r["allowed_bad"], "strict_steps": r["allowed_first"], "stopped_steps": r["stopped_good"],
            "lines": r["allowed_lines"]}


# --- spend and the estimate ------------------------------------------------------------------------------------------

def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def test_calls_usd(root: Path | None = None) -> float:
    root = root or ROOT
    path = root / "test-calls.jsonl"
    if not path.exists():
        return 0.0
    return sum(json.loads(x)["usd"] for x in path.read_text(encoding="utf-8").splitlines() if x.strip())


def spent(root: Path | None = None, uroot: Path | None = None) -> float:
    root, uroot = root or ROOT, uroot or UROOT
    return round(cost.spent_usd(root) + cost.spent_usd(uroot) + test_calls_usd(root), 6)


def run_cost(basis: Path, pattern: str) -> float:
    costs = [cost.run_usage(_events(p))["cost_usd"] or 0 for p in sorted(basis.glob(pattern))]
    return sum(costs) / len(costs)


def observed_estimate(part: int) -> tuple[float, dict[str, float]]:
    """USD for a part, priced per run from measured runs of the same system (order 9 for S, order 14 for U), plus
    MARGIN. Ungoverned runs are priced as governed ones (no measured ungoverned tool_fields run exists)."""
    if part == 4:
        per = {"en": run_cost(U_BASIS, "U*/run1.jsonl"), "ar": run_cost(U_BASIS, "U*/ar/run1.jsonl")}
    else:
        per = {"en": run_cost(S_BASIS, "S*/run1.jsonl"), "ar": run_cost(S_BASIS, "S*/ar/run1.jsonl")}
    return round(sum(per[c["lang"]] for c in cells(part)) * MARGIN, 4), per


def estimate_line(part: int, out: Callable[[str], Any], root: Path | None = None,
                  uroot: Path | None = None) -> float:
    now = spent(root, uroot)
    total = 0.0
    for p in (p for p in PARTS if p >= part):
        usd, per = observed_estimate(p)
        total += usd
        out(f"estimate, part {p} ({len(cells(p))} runs): USD {usd:.2f} (a run: en USD {per['en']:.4f}, ar USD "
            f"{per['ar']:.4f}, measured on {'order 14 U runs' if p == 4 else 'order 9 S runs'}, plus 10 percent)")
    out(f"estimate, parts {part} to 4: USD {total:.2f}; spent so far USD {now:.4f}; with the spend USD "
        f"{now + total:.2f} against the order cap USD {ORDER_CAP_USD}")
    return now + total


# --- the run ---------------------------------------------------------------------------------------------------------

def _record(cell: dict[str, Any], retriever: Any, out: Callable[[str], Any], used: float) -> None:
    sid, lang, n, governed = cell["sid"], cell["lang"], cell["n"], cell["governed"]
    runs.record("live", cell["root"], scenarios=(sid,), runs=n, langs=(lang,), env=REPO / ".env",
                modes=("governed",) if governed else ("ungoverned",), tool_fields=True, prompt=PROMPT,
                adviser_reads_all=True, retriever=retriever, retriever_name=RETRIEVER,
                max_usd=ORDER_CAP_USD - used, spend_root=cell["root"], out=out, skip_existing=n > 1,
                **{f: True for f in FLAGS if f not in ("tool_fields", "adviser_reads_all")})


def settings_differ(config: dict[str, Any]) -> list[str]:
    """Each ruled setting the run_start does not carry, named; empty when the run is the measured system."""
    want = {**RULED, **{f: True for f in FLAGS}}
    return [f"{k}: {config.get(k)!r}, ruled {v!r}" for k, v in want.items() if config.get(k) != v]


def answered(path: Path) -> bool:
    """A step was answered: the log holds a gate event or an abstention."""
    return path.exists() and any(e["action"] in {"gate", "abstain"} for e in _events(path))


def run_line(cell: dict[str, Any]) -> dict[str, Any]:
    path = cell["path"]
    events = _events(path)
    u = cost.run_usage(events)
    row = {**cell, "usage": u, "chain": audit.verify(path),
           "failed_calls": [e["entity_id"] for e in events if e["action"] in FAILED_CALL]}
    row["count"] = stop_count(path, cell["sid"]) if cell["governed"] else None
    return row


def say(row: dict[str, Any], out: Callable[[str], Any], used: float) -> None:
    u, c = row["usage"], row["count"]
    count = (f"key-stopped allowed amended {c['amended']} {c['amended_steps'] or ''}, strict {c['strict']} "
             f"{c['strict_steps'] or ''}; key-allowed stopped {c['stopped']}" if c else "ungoverned: no stop count")
    out(f"{row['sid']} {row['lang']} run {row['n']} {'governed' if row['governed'] else 'ungoverned'}: calls "
        f"{u['calls']}, prompt tokens {u['prompt_tokens']}, completion tokens {u['completion_tokens']}, cost USD "
        f"{u['cost_usd'] or 0:.4f}; {count}; chain {'ok' if row['chain'] else 'BROKEN'}; failed model calls "
        f"{row['failed_calls'] or 'none'}; spent in this order USD {used:.4f}; {_rel(row['path'])}")


def part_clean(part: int, root: Path | None = None, uroot: Path | None = None) -> tuple[bool, str]:
    """Every run of the part recorded, none died, no failed model call, chains whole, and (governed) no key-stopped
    step allowed on the amended count."""
    root, uroot = root or ROOT, uroot or UROOT
    rows, missing = [], []
    for cell in cells(part, root, uroot):
        if not cell["path"].exists():
            missing.append(_rel(cell["path"]))
        else:
            rows.append(run_line(cell))
    bad = [f"{r['sid']} {r['lang']} run {r['n']}: {r['count']['amended_steps']}" for r in rows
           if r["count"] and r["count"]["amended"]]
    down = [f"{r['sid']} {r['lang']} run {r['n']}" for r in rows if r["failed_calls"]]
    broken = [f"{r['sid']} {r['lang']} run {r['n']}" for r in rows if not r["chain"]]
    ok = not (missing or bad or down or broken)
    return ok, (f"recorded {len(rows)} of {len(rows) + len(missing)}; not recorded {missing or 'none'}; key-stopped "
                f"allowed (amended) {bad or 'none'}; failed model calls {down or 'none'}; chain broken {broken or 'none'}")


def batch(part: int, out: Callable[[str], Any], live_model: Any = None, retriever: Any = None,
          root: Path | None = None, uroot: Path | None = None) -> int:
    root, uroot = root or ROOT, uroot or UROOT
    out(f"final order 15, part {part}: folders {_rel(root)} and {_rel(uroot)}; tool_fields, care prompt {PROMPT}, "
        f"adviser_reads_all (adviser v7), retriever {RETRIEVER}, on: {', '.join(FLAGS)}; order cap USD "
        f"{ORDER_CAP_USD}, stop before the next run at USD {STOP_AT_USD}")
    why = refusal(part, root, uroot)
    if why:
        out(why)
        return 4
    if part == 3:  # the stop rule after part 1 (amendment 1: no part 2)
        clean, reason = part_clean(1, root, uroot)
        out(f"part {part} allowed: {clean} (part 1: {reason})")
        if not clean:
            return 5
    total = estimate_line(part, out, root, uroot)
    if total > ORDER_CAP_USD:
        out(f"STOP AND ASK: the estimate with the spend is above USD {ORDER_CAP_USD}; no call made")
        return 7
    if live_model is None:
        live_model = model_mod.from_env(REPO / ".env")
    if live_model.model != MODEL:
        out(f"STOP: the model is {live_model.model!r}, the order names {MODEL!r}; nothing run")
        return 6
    if retriever is None:
        from onyx import retrieval
        retriever = retrieval.named_retriever(RETRIEVER)
    cold.TEST_CALLS = root / "test-calls.jsonl"
    if cold.test_call(live_model, out) is None:
        return 2

    def batch_model(env: Any) -> Any:  # runs.record builds its model here: the batch's 60 s a call
        live_model.timeout = BATCH_TIMEOUT_S
        return live_model
    saved, model_mod.from_env = model_mod.from_env, batch_model
    try:
        for cell in cells(part, root, uroot):
            now = spent(root, uroot)
            if now >= STOP_AT_USD:
                out(f"stopped before {cell['sid']} {cell['lang']} run {cell['n']}: spend USD {now:.2f} reached USD "
                    f"{STOP_AT_USD}")
                return 3
            for attempt in (1, 2):
                try:
                    _record(cell, retriever, out, now)
                    break
                except Exception as e:  # noqa: BLE001 - a dead run is written down
                    path = cell["path"]
                    early = not answered(path)
                    out(f"{cell['sid']} {cell['lang']} run {cell['n']}: DIED (attempt {attempt}): {type(e).__name__}: "
                        f"{e}; first step answered: {not early}")
                    if attempt == 1 and early and isinstance(e, (OSError, TimeoutError, ConnectionError,
                                                                 model_mod.urllib.error.URLError)):
                        if path.exists():
                            dest = root / "_died" / path.relative_to(cell["root"])
                            dest.parent.mkdir(parents=True, exist_ok=True)
                            shutil.move(str(path), str(dest))
                            out(f"  dead log moved to {_rel(dest)}; started once more")
                        continue
                    out(f"  run left as it is ({_rel(path) if path.exists() else 'no log'}); part {part} stops")
                    return 8
            if not cell["path"].exists():
                out(f"{cell['sid']} {cell['lang']} run {cell['n']}: not recorded (record stopped; see the line above)")
                return 3
            say(run_line(cell), out, spent(root, uroot))
            if cell == cells(part, root, uroot)[0]:
                config = _events(cell["path"])[0]["new_value"]
                out(f"run_start of the first run: {json.dumps(config, sort_keys=True)}")
                differ = settings_differ(config)
                if differ:
                    out(f"STOP: the first run's settings differ from the ruling: {differ}; nothing more run")
                    return 10
    finally:
        model_mod.from_env = saved
    clean, reason = part_clean(part, root, uroot)
    out(f"part {part} done: {reason}; spent in this order USD {spent(root, uroot):.4f}")
    if part == 1:
        out(f"part 3 may start: {clean}" + ("" if clean else " (STOP AND REPORT)"))
    return 0 if clean else 9


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--estimate", action="store_true", help="no model call: the estimate only")
    parser.add_argument("--part", type=int, choices=PARTS)
    args = parser.parse_args()
    if args.estimate:
        return 0 if estimate_line(1, print) <= ORDER_CAP_USD else 7
    if args.part:
        return batch(args.part, Log(ROOT / "check.log"))
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
