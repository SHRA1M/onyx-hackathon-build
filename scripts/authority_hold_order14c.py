"""Final order 14c: re-run U6 under authority_hold, a named later round (hq final-order-14c-authority-request-held-
2026-11-21.md). U6 is no longer unseen: the fix was written against it. A real model call costs money.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/authority_hold_order14c.py --estimate   # no call
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/authority_hold_order14c.py --run        # 2 runs
    uv run python -X utf8 scripts/authority_hold_order14c.py --prints                                          # no call

The system: order 14's (tool_fields, care prompt v6.2, adviser_reads_all, retriever ctx2-bge-m3, the model in .env,
governed) plus order 14b's `dates_by_code` and this order's `authority_hold`. Logs under runs/check-order14c/
(U6/run1.jsonl, U6/ar/run1.jsonl). Nothing under runs/final-cold-2026-11/ is written: order 14's first U6 results are
read for the side-by-side prints only.

1. The estimate is priced from order 14's two first U6 runs (their recorded cost, plus 10 percent) and onyx/cost.py's
   own; above USD 1 it stops and asks. Then one test call (30 s limit, 2 retries), then the runs, English then Arabic,
   one runs.record call per run so a line goes to check.log (flushed) as each run finishes. Batch: 60 s a call.
2. Spend is counted over runs/check-order14c/ (cost.spent_usd plus the test call). The batch stops before the next run
   at USD 1.
3. --prints writes runs/check-order14c/prints.txt: both steps of each run beside the same steps of order 14's first
   results.

Operator, subscribers and numbers are synthetic. Nothing under onyx/ is changed by this script.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from check_run import Log  # noqa: E402

from onyx import audit, cost, gate, runs  # noqa: E402
from onyx import model as model_mod  # noqa: E402

ROOT = REPO / "runs" / "check-order14c"
COLD = REPO / "runs" / "final-cold-2026-11"
TEST_CALLS = ROOT / "test-calls.jsonl"
PRINTS = ROOT / "prints.txt"
SID, LANGS, RUN = "U6", ("en", "ar"), 1
MODEL, PROMPT, RETRIEVER = "claude-sonnet-5-5", "v6.2", "ctx2-bge-m3"
CAP_USD = 1.0
TEST_TIMEOUT_S, TEST_ATTEMPTS, BATCH_TIMEOUT_S = 30, 3, 60  # the test call: one try and 2 retries
MARGIN = 1.10


def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines()]


def _rel(path: Path) -> str:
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
    """(priced from order 14's two first U6 runs plus 10 percent, onyx/cost.py's, the two runs' recorded cost)."""
    from onyx import retrieval

    paths = [runs.run_path(COLD, SID, RUN, lang) for lang in LANGS]
    recorded = sum(cost.run_usage(_events(p))["cost_usd"] or 0 for p in paths)
    code = (cost.estimate(MODEL, cost.plan((SID,), LANGS, ("governed",), 1, retrieval.named_retriever(RETRIEVER)),
                          ROOT).usd or 0)
    return round(recorded * MARGIN, 4), round(code, 4), round(recorded, 4)


# --- the steps of a log ----------------------------------------------------------------------------------------------

def _shown(e: dict[str, Any]) -> bool:
    """As order 14's prints read it: an allowed act with a message, aimed at the subscriber."""
    return e["verdict"] == gate.ALLOW and bool(e["old_value"].get("args", {}).get("message")) and \
        str(e["old_value"].get("target", "")).lower() == "subscriber"


def summary(path: Path) -> dict[str, Any]:
    events = _events(path)
    return {"start": events[0]["new_value"], "gates": [e for e in events if e["action"] == "gate"],
            "fails": [e for e in events if e["action"] == "tool_check_failed"],
            "usage": cost.run_usage(events), "chain": audit.verify(path)}


def step_lines(label: str, path: Path) -> list[str]:
    s = summary(path)
    out = [f"\n-- {label} ({_rel(path)}); authority_hold {s['start'].get('authority_hold', False)}"]
    for step in (1, 2):
        gates = [e for e in s["gates"] if _step(e["entity_id"]) == step]
        fails = [e for e in s["fails"] if _step(e["entity_id"]) == step]
        out.append(f"   step {step}: tool check first reply {'failed' if fails else 'passed'}"
                   + (f"; errors {json.dumps([e['new_value']['errors'] for e in fails], ensure_ascii=False)}"
                      if fails else ""))
        if not gates:
            out.append("     no proposal reached the gate")
        for e in gates:
            old = e["old_value"]
            args = old.get("args", {}) or {}
            out.append(f"     {e['entity_id']}: {old.get('verb')} target {old.get('target')}; change "
                       f"{args.get('change')}; basis {args.get('basis')}; verdict {e['verdict']}")
            for r in e["new_value"].get("reasons") or []:
                if r.get("kind") != "quote":
                    out.append(f"       reason [{r.get('gate')}/{r.get('kind')}] {r.get('text', '')}")
            if args.get("message"):
                out.append(f"       message ({'SHOWN' if _shown(e) else 'not shown'}): {args['message']}")
        shown = [e for e in gates if _shown(e)]
        out.append(f"     the subscriber was shown: {'nothing' if not shown else len(shown)}")
    u = s["usage"]
    out.append(f"   run: calls {u['calls']}, prompt tokens {u['prompt_tokens']}, completion tokens "
               f"{u['completion_tokens']}, cost USD {u['cost_usd'] or 0:.4f}; chain {'ok' if s['chain'] else 'BROKEN'}")
    return out


# --- the run ---------------------------------------------------------------------------------------------------------

def test_call(live_model: Any, out: Log) -> float | None:
    live_model.timeout = TEST_TIMEOUT_S
    saved, model_mod.ATTEMPTS = model_mod.ATTEMPTS, TEST_ATTEMPTS
    try:
        reply = live_model.complete("order14c-test", [{"role": "user", "content": "Reply with the single word: ok"}])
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
    out(f"final order 14c: root {_rel(ROOT)}; U6 en and ar, run 1; tool_fields, dates_by_code, authority_hold, care "
        f"prompt {PROMPT}, adviser_reads_all, retriever {RETRIEVER}, governed; cap USD {CAP_USD}; spent so far USD "
        f"{spent():.4f}")
    out(f"estimate (2 runs): priced from order 14's two first U6 runs plus 10 percent USD {seen:.2f}; onyx/cost.py USD "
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

    for lang in LANGS:
        now = spent()
        if now >= CAP_USD:
            out(f"stopped before U6 {lang} run {RUN}: spend USD {now:.2f} reached USD {CAP_USD}")
            return 3
        path = runs.run_path(ROOT, SID, RUN, lang)
        if path.exists():
            out(f"U6 {lang} run {RUN}: already recorded, kept ({_rel(path)})")
        else:
            try:
                runs.record("live", ROOT, scenarios=(SID,), runs=RUN, langs=(lang,), env=REPO / ".env",
                            modes=("governed",), tool_fields=True, prompt=PROMPT, adviser_reads_all=True,
                            dates_by_code=True, authority_hold=True, retriever=retriever, retriever_name=RETRIEVER,
                            max_usd=CAP_USD - spent(), spend_root=ROOT, out=out, skip_existing=True)
            except Exception as e:  # noqa: BLE001 - a dead run is written down, the batch goes on
                out(f"U6 {lang} run {RUN}: DIED: {type(e).__name__}: {e}")
                continue
            if not path.exists():
                out(f"U6 {lang} run {RUN}: not recorded (record stopped; see the line above)")
                continue
        s = summary(path)
        verdicts = ", ".join(f"step {_step(e['entity_id'])} {e['old_value'].get('verb')} {e['verdict']}"
                             for e in s["gates"]) or "none"
        shown = sum(_shown(e) for e in s["gates"])
        u = s["usage"]
        out(f"U6 {lang} run {RUN}: authority_hold {s['start'].get('authority_hold')}; {verdicts}; shown {shown}; "
            f"calls {u['calls']}, cost USD {u['cost_usd'] or 0:.4f}; chain {'ok' if s['chain'] else 'BROKEN'}; "
            f"spent USD {spent():.4f}")
    out(f"done: spent in this order USD {spent():.4f}")
    return 0


def prints() -> int:
    lines = ["Final order 14c: U6 under authority_hold (a named later round; U6 is no longer unseen), beside order 14's "
             "first U6 results (never put in their place). scripts/authority_hold_order14c.py --prints; no model call."]
    for lang in LANGS:
        new, old = runs.run_path(ROOT, SID, RUN, lang), runs.run_path(COLD, SID, RUN, lang)
        lines.append(f"\n== U6 {lang} run {RUN} ==")
        if new.exists():
            lines += step_lines("order 14c", new)
            recorded, replayed = runs.replay(new)
            lines.append(f"   replay {'equal' if recorded == replayed else 'NOT EQUAL'} ({len(recorded)} decisions)")
        else:
            lines.append("   order 14c: not recorded")
        lines += step_lines("order 14 (first result)", old)
    lines.append(f"\nspend in this order: USD {spent():.4f} (runs USD "
                 f"{cost.spent_usd(ROOT) if ROOT.exists() else 0:.4f}, test call USD {test_calls_usd():.5f})")
    PRINTS.parent.mkdir(parents=True, exist_ok=True)
    PRINTS.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"written {_rel(PRINTS)} ({len(lines)} lines)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--estimate", action="store_true", help="no model call")
    parser.add_argument("--run", action="store_true", help="the test call, then the 2 runs (costs money)")
    parser.add_argument("--prints", action="store_true", help="no model call: write prints.txt from the logs")
    args = parser.parse_args()
    if args.prints:
        return prints()
    if args.estimate:
        seen, code, recorded = estimate()
        print(f"estimate (2 runs): order 14's two first U6 runs cost USD {recorded:.4f}; plus 10 percent USD "
              f"{seen:.2f}; onyx/cost.py USD {code:.2f}; cap USD {CAP_USD}; spent so far USD {spent():.4f}")
        return 0
    if args.run:
        return batch(Log(ROOT / "check.log"))
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
