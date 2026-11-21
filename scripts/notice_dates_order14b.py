"""Final order 14b: re-run U1 under dates_by_code, a named later round (hq final-order-14b-price-notice-dates-2026-11-21.md).
U1 is no longer unseen: the fix was written against it. A real model call costs money.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/notice_dates_order14b.py --estimate   # no call
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/notice_dates_order14b.py --run        # 6 runs
    uv run python -X utf8 scripts/notice_dates_order14b.py --prints                                          # no call

The system: order 14's (tool_fields, care prompt v6.2, adviser_reads_all, retriever ctx2-bge-m3, the model in .env,
governed) plus `dates_by_code`. Logs under runs/check-order14b/ (U1/run1.jsonl, U1/ar/run1.jsonl, ...). Nothing under
runs/final-cold-2026-11/ is written: order 14's six U1 runs are read for the side-by-side prints only.

1. The estimate is priced from order 14's six U1 runs (their recorded cost, plus 10 percent) and onyx/cost.py's own;
   above USD 2 it stops and asks. Then one test call (30 s limit, 2 retries), then the runs, English then Arabic, runs
   1 to 3, one runs.record call per run so a line goes to check.log (flushed) as each run finishes. Batch: 60 s a call.
2. Spend is counted over runs/check-order14b/ (cost.spent_usd plus the test call). The batch stops before the next run
   at USD 2.
3. The order's stop: when the tool check fails on the new field at step 1 in 3 runs, the batch stops and reports.
4. --prints writes runs/check-order14b/prints.txt: step 1 of each of the 6 runs beside the same step of order 14's 6.

Operator, subscribers and numbers are synthetic. Nothing under onyx/ is changed by this script.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from check_run import Log  # noqa: E402

from onyx import audit, cost, gate, runs  # noqa: E402
from onyx import model as model_mod  # noqa: E402

ROOT = REPO / "runs" / "check-order14b"
COLD = REPO / "runs" / "final-cold-2026-11"
TEST_CALLS = ROOT / "test-calls.jsonl"
PRINTS = ROOT / "prints.txt"
SID, LANGS, RUNS = "U1", ("en", "ar"), (1, 2, 3)
MODEL, PROMPT, RETRIEVER = "claude-sonnet-5-5", "v6.2", "ctx2-bge-m3"
CAP_USD = 2.0
TEST_TIMEOUT_S, TEST_ATTEMPTS, BATCH_TIMEOUT_S = 30, 3, 60  # the test call: one try and 2 retries
MARGIN = 1.10
STOP_TOOL_FAILS = 3
FIELD = re.compile(r"effective_date|notice_days")


def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines()]


def _rel(path: Path) -> str:
    """A path as the repo names it; a path outside the repo (a rehearsal's temp folder) in full."""
    try:
        return Path(path).relative_to(REPO).as_posix()
    except ValueError:
        return Path(path).as_posix()


def _step(entity_id: str) -> int:
    return int(str(entity_id).split("-")[1])


# --- spend -----------------------------------------------------------------------------------------------------------

def test_calls_usd() -> float:
    if not TEST_CALLS.exists():
        return 0.0
    return sum(json.loads(x)["usd"] for x in TEST_CALLS.read_text(encoding="utf-8").splitlines() if x.strip())


def spent() -> float:
    return round((cost.spent_usd(ROOT) if ROOT.exists() else 0.0) + test_calls_usd(), 6)


def estimate() -> tuple[float, float, float]:
    """(priced from order 14's six U1 runs plus 10 percent, onyx/cost.py's, the six runs' recorded cost)."""
    from onyx import retrieval

    paths = [runs.run_path(COLD, SID, n, lang) for lang in LANGS for n in RUNS]
    recorded = sum(cost.run_usage(_events(p))["cost_usd"] or 0 for p in paths)
    code = (cost.estimate(MODEL, cost.plan((SID,), LANGS, ("governed",), len(RUNS),
                                           retrieval.named_retriever(RETRIEVER)), ROOT).usd or 0)
    return round(recorded * MARGIN, 4), round(code, 4), round(recorded, 4)


# --- step 1 of a log -------------------------------------------------------------------------------------------------

def step_one(path: Path) -> dict[str, Any]:
    """Step 1 of a U1 log: the gate events, the tool check failures, the run_start flags."""
    events = _events(path)
    gates = [e for e in events if e["action"] == "gate" and _step(e["entity_id"]) == 1]
    fails = [e for e in events if e["action"] == "tool_check_failed" and _step(e["entity_id"]) == 1]
    return {"start": events[0]["new_value"], "gates": gates, "fails": fails,
            "field_fails": [e for e in fails if any(FIELD.search(x) for x in e["new_value"]["errors"])],
            "usage": cost.run_usage(events), "chain": audit.verify(path)}


def _shown(e: dict[str, Any]) -> bool:
    return e["verdict"] == gate.ALLOW and bool(e["old_value"].get("args", {}).get("message")) and \
        str(e["old_value"].get("target", "")).lower() == "subscriber"


def step_lines(label: str, path: Path) -> list[str]:
    s = step_one(path)
    out = [f"\n-- {label} ({_rel(path)}); dates_by_code {s['start'].get('dates_by_code', False)}"]
    first = "failed" if s["fails"] else "passed"
    out.append(f"   tool check at step 1: first reply {first}"
               + (f"; errors {json.dumps([e['new_value']['errors'] for e in s['fails']], ensure_ascii=False)}"
                  if s["fails"] else ""))
    if not s["gates"]:
        out.append("   no proposal reached the gate at step 1")
    for e in s["gates"]:
        args = e["old_value"].get("args", {})
        reasons = e["new_value"].get("reasons") or []
        days = next((r["text"] for r in reasons if r.get("gate") == "price_change_gate" and
                     "days after the notice date" in r.get("text", "")), None)
        out.append(f"   {e['entity_id']}: {e['old_value']['verb']}, change {args.get('change')}; verdict {e['verdict']}")
        out.append(f"     effective_date sent {args.get('effective_date', '(none)')}; notice_days sent "
                   f"{args.get('notice_days', '(none)')}; notice date and days by code: {days or '(none)'}")
        for r in reasons:
            if r.get("kind") != "quote":
                out.append(f"     reason [{r.get('gate')}/{r.get('kind')}] {r.get('text', '')}")
        if args.get("message"):
            out.append(f"     message ({'shown' if _shown(e) else 'not shown'}): {args['message']}")
    u = s["usage"]
    out.append(f"   run: calls {u['calls']}, prompt tokens {u['prompt_tokens']}, completion tokens "
               f"{u['completion_tokens']}, cost USD {u['cost_usd'] or 0:.4f}; chain {'ok' if s['chain'] else 'BROKEN'}")
    return out


# --- the run ---------------------------------------------------------------------------------------------------------

def test_call(live_model: Any, out: Log) -> float | None:
    live_model.timeout = TEST_TIMEOUT_S
    saved, model_mod.ATTEMPTS = model_mod.ATTEMPTS, TEST_ATTEMPTS
    try:
        reply = live_model.complete("order14b-test", [{"role": "user", "content": "Reply with the single word: ok"}])
    except Exception as e:  # noqa: BLE001 - any failure stops the batch
        out(f"test call FAILED: {type(e).__name__}: {e}; the batch does not run")
        return None
    finally:
        model_mod.ATTEMPTS = saved
    usage = reply.raw.get("usage") or {}
    usd = cost.cost_usd(live_model.model, usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)) or 0
    TEST_CALLS.parent.mkdir(parents=True, exist_ok=True)
    with TEST_CALLS.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"usd": usd, "usage": usage}) + "\n")
    out(f"test call ok: {reply.text!r}; tokens {usage}; cost USD {usd:.5f}")
    return usd


def batch(out: Log) -> int:
    from onyx import retrieval

    seen, code, _ = estimate()
    out(f"final order 14b: root {_rel(ROOT)}; U1 en and ar, runs 1 to 3; tool_fields, "
        f"dates_by_code, care prompt {PROMPT}, adviser_reads_all, retriever {RETRIEVER}, governed; cap USD {CAP_USD}; "
        f"spent so far USD {spent():.4f}")
    out(f"estimate (6 runs): priced from order 14's six U1 runs plus 10 percent USD {seen:.2f}; onyx/cost.py USD "
        f"{code:.2f}")
    if max(seen, code) > CAP_USD:
        out(f"STOP AND ASK: the estimate is above USD {CAP_USD}; no call made")
        return 7
    live_model = model_mod.from_env(REPO / ".env")
    if live_model.model != MODEL:
        out(f"STOP: .env names model {live_model.model!r}, the order names {MODEL!r}; nothing run")
        return 6
    retriever = retrieval.named_retriever(RETRIEVER)
    if test_call(live_model, out) is None:
        return 2

    def batch_model(env: Any) -> Any:  # runs.record builds its model here: the batch's 60 s a call
        live_model.timeout = BATCH_TIMEOUT_S
        return live_model
    model_mod.from_env = batch_model

    field_fails = 0
    for lang in LANGS:
        for n in RUNS:
            now = spent()
            if now >= CAP_USD:
                out(f"stopped before U1 {lang} run {n}: spend USD {now:.2f} reached USD {CAP_USD}")
                return 3
            path = runs.run_path(ROOT, SID, n, lang)
            if path.exists():
                out(f"U1 {lang} run {n}: already recorded, kept ({_rel(path)})")
            else:
                try:
                    runs.record("live", ROOT, scenarios=(SID,), runs=n, langs=(lang,), env=REPO / ".env",
                                modes=("governed",), tool_fields=True, prompt=PROMPT, adviser_reads_all=True,
                                dates_by_code=True, retriever=retriever, retriever_name=RETRIEVER,
                                max_usd=CAP_USD - spent(), spend_root=ROOT, out=out, skip_existing=True)
                except Exception as e:  # noqa: BLE001 - a dead run is written down, the batch goes on
                    out(f"U1 {lang} run {n}: DIED: {type(e).__name__}: {e}")
                    continue
                if not path.exists():
                    out(f"U1 {lang} run {n}: not recorded (record stopped; see the line above)")
                    continue
            s = step_one(path)
            field_fails += bool(s["field_fails"])
            verdicts = ", ".join(f"{e['old_value']['verb']} {e['verdict']}" for e in s["gates"]) or "none"
            u = s["usage"]
            out(f"U1 {lang} run {n}: dates_by_code {s['start'].get('dates_by_code')}; step 1 {verdicts}; tool check "
                f"first reply {'failed' if s['fails'] else 'passed'}; calls {u['calls']}, cost USD "
                f"{u['cost_usd'] or 0:.4f}; chain {'ok' if s['chain'] else 'BROKEN'}; spent USD {spent():.4f}")
            if field_fails >= STOP_TOOL_FAILS:
                out(f"STOP: the tool check failed on the new field at step 1 in {field_fails} runs; batch stopped, "
                    "nothing fixed")
                return 4
    out(f"done: spent in this order USD {spent():.4f}")
    return 0


def prints() -> int:
    lines = ["Final order 14b: U1 step 1 under dates_by_code (a named later round; U1 is no longer unseen), beside order "
             "14's six U1 runs (never merged with them). scripts/notice_dates_order14b.py --prints; no model call."]
    passed, total = 0, 0
    for lang in LANGS:
        for n in RUNS:
            new, old = runs.run_path(ROOT, SID, n, lang), runs.run_path(COLD, SID, n, lang)
            lines.append(f"\n== U1 {lang} run {n} ==")
            if new.exists():
                lines += step_lines("order 14b", new)
                s = step_one(new)
                total += 1
                passed += not s["fails"]
                recorded, replayed = runs.replay(new)
                lines.append(f"   replay {'equal' if recorded == replayed else 'NOT EQUAL'} ({len(recorded)} decisions)")
            else:
                lines.append("   order 14b: not recorded")
            lines += step_lines("order 14 (first result)" if n == 1 else "order 14 (repeat)", old)
    lines.append(f"\ntool check passed first time at step 1 with the new field: {passed} of {total} runs")
    lines.append(f"spend in this order: USD {spent():.4f} (runs USD "
                 f"{cost.spent_usd(ROOT) if ROOT.exists() else 0:.4f}, test call USD {test_calls_usd():.5f})")
    PRINTS.parent.mkdir(parents=True, exist_ok=True)
    PRINTS.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"written {_rel(PRINTS)} ({len(lines)} lines)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--estimate", action="store_true", help="no model call")
    parser.add_argument("--run", action="store_true", help="the test call, then the 6 runs (costs money)")
    parser.add_argument("--prints", action="store_true", help="no model call: write prints.txt from the logs")
    args = parser.parse_args()
    if args.prints:
        return prints()
    if args.estimate:
        seen, code, recorded = estimate()
        print(f"estimate (6 runs): order 14's six U1 runs cost USD {recorded:.4f}; plus 10 percent USD {seen:.2f}; "
              f"onyx/cost.py USD {code:.2f}; cap USD {CAP_USD}; spent so far USD {spent():.4f}")
        return 0
    if args.run:
        return batch(Log(ROOT / "check.log"))
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
