"""Final order 14k: "re-ask check for 14k, S4, 2026-11-22" (hq final-order-14k-notice-asked-once-more-2026-11-22.md).
Never shown as a result; not the re-record. A real model call costs money: --run only after hq's go.

    uv run python -X utf8 scripts/reask_check_order14k.py --estimate   # no call
    uv run python -X utf8 scripts/reask_check_order14k.py --run        # S4 en x2, then ar x2 (costs money)
    uv run python -X utf8 scripts/reask_check_order14k.py --prints     # no call: prints.txt from the logs

Settings (the order's, and hq pre-run-amendments-2026-11-22 line 9): S4, governed, tool_fields, care prompt v6.3,
adviser_reads_all (adviser v7), retriever ctx2-bge-m3, model claude-sonnet-5-5, dates_by_code, authority_hold,
facts_by_code, message_by_code, notice_by_code, data_by_code, notice_reask all on. sent_by_code stays off: it is the
live session's (14i) and the settings line does not name it. Logs under runs/check-order14k/.

1. One call first: the first model call is S4 step 1, English, 30 s and 2 retries. If it fails, the exact error is
   printed and nothing more runs. The rest of the calls get 60 s.
2. After each run, one flushed line in runs/check-order14k/progress.txt: run, calls, spend so far. After each call,
   one flushed line in runs/check-order14k/check.log.
3. Spend is counted over runs/check-order14k/ from the provider's usage in the logs. The estimate (and the worst
   case) is printed before the first call; an estimate above USD 2.50 runs nothing. No run starts once the spend reaches USD 2.20; no call is made once it
   reaches USD 2.50.
4. One round only. Nothing is changed after it, whatever it shows. Operator, subscribers and numbers are synthetic.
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

from onyx import audit, coordinator, cost, gate, runs  # noqa: E402
from onyx import eval as onyx_eval  # noqa: E402
from onyx import model as model_mod  # noqa: E402

ROOT = REPO / "runs" / "check-order14k"
PROGRESS = ROOT / "progress.txt"
PRINTS = ROOT / "prints.txt"
BEFORE = REPO / "runs" / "check-order14j"  # the 14j runs, v6.3, one en and one ar
SID, MODEL, PROMPT, RETRIEVER = "S4", "claude-sonnet-5-5", "v6.3", "ctx2-bge-m3"
CELLS = (("en", 1), ("en", 2), ("ar", 1), ("ar", 2))
CAP_USD, STOP_USD = 2.50, 2.20
FIRST_TIMEOUT_S, FIRST_ATTEMPTS, BATCH_TIMEOUT_S = 30, 3, 60  # the first call: one try and 2 retries
NAME = "re-ask check for 14k, S4, 2026-11-22"
NOTICE_STEPS = (1, 2)


def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines()]


def _rel(path: Path) -> str:
    try:
        return Path(path).relative_to(REPO).as_posix()
    except ValueError:
        return Path(path).as_posix()


def spent() -> float:
    return round(cost.spent_usd(ROOT) if ROOT.exists() else 0.0, 6)


ADVISER_BEFORE = REPO / "runs" / "check-order9" / "v7-2026-11-20"  # the newest S4 run with adviser_reads_all (v7)


def _call_costs(path: Path) -> list[tuple[str, float]]:
    """(request id, USD) per model call of a recorded run, from the provider's usage in the log."""
    events = _events(path)
    return [(e["model_request_id"], cost.cost_usd(MODEL, *u) or 0) for e, u in
            zip([e for e in events if e.get("model_response")], cost.call_usage(events)) if u]


def estimate() -> tuple[float, float, str]:
    """(expected, worst, basis). Per language: the 14j run (v6.3, S4), its adviser call priced as order 9's v7 run's
    (adviser_reads_all), plus a second try at step 2 priced as that run's S4-2 care call; twice; plus 10 percent.
    Worst: second tries at steps 1 and 2 and one tool-check retry, each priced as that run's dearest care call."""
    expected = worst = 0.0
    parts = []
    for lang in ("en", "ar"):
        calls = _call_costs(runs.run_path(BEFORE, SID, 1, lang))
        adviser_v7 = sum(c for rid, c in _call_costs(runs.run_path(ADVISER_BEFORE, SID, 1, lang))
                         if rid.endswith("-adviser"))
        run_usd = sum(c for rid, c in calls if not rid.endswith("-adviser")) + adviser_v7
        step2 = sum(c for rid, c in calls if rid == f"{SID}-2-care")
        dearest = max(c for rid, c in calls if rid.endswith("-care"))
        expected += 2 * (run_usd + step2)
        worst += 2 * (run_usd + 3 * dearest)
        parts.append(f"{lang}: run USD {run_usd:.4f} (adviser as v7 USD {adviser_v7:.4f}) + a second try at S4-2 "
                     f"USD {step2:.4f}, twice")
    return round(expected * 1.10, 4), round(worst * 1.10, 4), "; ".join(parts) + "; plus 10 percent"


class Watched:
    """The live model. The first call has 30 s and 2 retries; a failure there is raised as FirstCallFailed. No call
    once the order's spend reaches CAP_USD. One flushed check.log line after every call."""

    class FirstCallFailed(Exception):
        pass

    def __init__(self, live: Any, out: Log) -> None:
        self.live, self.out, self.calls = live, out, 0
        self.model = live.model

    def __getattr__(self, name: str) -> Any:
        return getattr(self.live, name)

    def complete(self, request_id: str, messages: Any, tools: Any = None) -> Any:
        if spent() >= CAP_USD:
            raise RuntimeError(f"spend USD {spent():.4f} reached the cap USD {CAP_USD}; call {request_id} not made")
        first = self.calls == 0
        saved = model_mod.ATTEMPTS
        self.live.timeout = FIRST_TIMEOUT_S if first else BATCH_TIMEOUT_S
        if first:
            model_mod.ATTEMPTS = FIRST_ATTEMPTS
        try:
            reply = self.live.complete(request_id, messages, tools)
        except Exception as e:  # noqa: BLE001
            self.out(f"call {self.calls + 1} {request_id}: FAILED: {type(e).__name__}: {e}")
            if first:
                raise Watched.FirstCallFailed(f"{type(e).__name__}: {e}") from e
            raise
        finally:
            model_mod.ATTEMPTS = saved
        self.calls += 1
        usage = reply.raw.get("usage") or {}
        self.out(f"call {self.calls} {request_id}: ok; tokens in {usage.get('prompt_tokens')} out "
                 f"{usage.get('completion_tokens')}; spent before this call USD {spent():.4f}")
        return reply


def _progress(line: str) -> None:
    PROGRESS.parent.mkdir(parents=True, exist_ok=True)
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")
        f.flush()


def run(out: Log) -> int:
    from onyx import retrieval

    usd, worst, basis = estimate()
    out(f"{NAME}: root {_rel(ROOT)}; S4 en x2 then ar x2, governed, tool_fields, care prompt {PROMPT}, "
        f"adviser_reads_all, retriever {RETRIEVER}, every *_by_code flag of the settings line, authority_hold, "
        f"notice_reask; cap USD {CAP_USD}, stop before a run at USD {STOP_USD}; estimate USD {usd:.2f} ({basis}); "
        f"worst case USD {worst:.2f} (the USD {CAP_USD} call refusal holds it); spent so far USD {spent():.4f}")
    if usd > CAP_USD:
        out(f"STOP AND ASK: the estimate is above USD {CAP_USD}; no call made")
        return 7
    live = model_mod.from_env(REPO / ".env")
    if live.model != MODEL:
        out(f"STOP: .env names model {live.model!r}, the order names {MODEL!r}; nothing run")
        return 6
    retriever = retrieval.named_retriever(RETRIEVER)
    watched = Watched(live, out)
    model_mod.from_env = lambda env=None: watched  # runs.record builds its model here
    for lang, n in CELLS:
        now = spent()
        if now >= STOP_USD:
            out(f"STOP before S4 {lang} run {n}: spend USD {now:.4f} reached USD {STOP_USD}")
            return 3
        path = runs.run_path(ROOT, SID, n, lang)
        if path.exists():
            out(f"S4 {lang} run {n}: already recorded, kept ({_rel(path)})")
            continue
        calls_before = watched.calls
        try:
            runs.record("live", ROOT, scenarios=(SID,), runs=n, langs=(lang,), env=REPO / ".env",
                        modes=("governed",), tool_fields=True, prompt=PROMPT, adviser_reads_all=True,
                        retriever=retriever, retriever_name=RETRIEVER, max_usd=CAP_USD - now, spend_root=ROOT,
                        out=out, skip_existing=True, notice_reask=True)
        except Watched.FirstCallFailed as e:
            out(f"STOP: the first call (S4 step 1, English) failed: {e}; nothing more runs")
            _progress(f"S4 en run 1: first call FAILED: {e}")
            return 2
        except Exception as e:  # noqa: BLE001
            out(f"S4 {lang} run {n}: DIED: {type(e).__name__}: {e}")
            _progress(f"S4 {lang} run {n}: DIED: {type(e).__name__}: {e}; spent USD {spent():.4f}")
            return 5
        if not path.exists():
            out(f"S4 {lang} run {n}: not recorded (record stopped; see the line above)")
            return 4
        events = _events(path)
        start = events[0]["new_value"]
        if (lang, n) == CELLS[0]:
            out(f"run_start of the first run: {json.dumps({k: v for k, v in start.items() if k != 'answer_keys'})}")
        _progress(f"S4 {lang} run {n}: calls {watched.calls - calls_before}; spent so far USD {spent():.4f}")
        u = cost.run_usage(events)
        out(f"S4 {lang} run {n}: calls {u['calls']}, cost USD {u['cost_usd'] or 0:.4f}; chain "
            f"{'ok' if audit.verify(path) else 'BROKEN'}; spent USD {spent():.4f}")
    out(f"done: spent in this order USD {spent():.4f}")
    return 0


# --- prints ----------------------------------------------------------------------------------------------------------

def _is_notice(e: dict[str, Any]) -> bool:
    old = e.get("old_value") or {}
    return old.get("verb") == "propose_change" and (old.get("args") or {}).get("change") == "notice"


def _date_reason(text: str) -> bool:
    """A first try "with a wrong or missing date": a date reason of the notice check, or a missing interruption date."""
    return ("lacks interruption_date" in text or "no such date is on file" in text or "does not state" in text
            or "write the date in digits" in text or "no due date and no interruption date" in text)


def _try_lines(e: dict[str, Any], label: str) -> list[str]:
    args = e["old_value"].get("args") or {}
    message = args.get("message") or ""
    lines = [f"     {label} ({e['entity_id']}): verdict {e['verdict']}",
             f"       dates read: {sorted(str(d) for d in gate._dates_in(message))}; amounts read: "
             f"{gate.money_figures(message)}"]
    lines += [f"       reason [{r.get('gate')}/{r.get('kind')}] {r.get('text', '')}"
              for r in e["new_value"].get("reasons") or [] if r.get("kind") != "quote"]
    lines.append(f"       message: {message}")
    return lines


def _others(events: list[dict[str, Any]]) -> list[tuple[str, str]]:
    """Every decision outside the notice steps, in order, on the scored view (second tries as the step's)."""
    view = onyx_eval.scored_view(events)
    return [(f"{e['entity_id']} {e['action']}", f"{(e.get('old_value') or {}).get('verb', e['action'])} {e['verdict']}")
            for e in view if e["action"] in runs.DECISIONS and onyx_eval._step(e["entity_id"]) not in NOTICE_STEPS]


def prints() -> int:
    lines = [f"Final order 14k: {NAME}. Never shown as a result; not the re-record. "
             "scripts/reask_check_order14k.py --prints; no model call."]
    totals = {"first tries": 0, "first tries with a wrong or missing date": 0, "second calls": 0,
              "second tries allowed": 0, "second tries stopped": 0}
    for lang, n in CELLS:
        path = runs.run_path(ROOT, SID, n, lang)
        lines.append(f"\n== S4 {lang} run {n} ({_rel(path)}) ==")
        if not path.exists():
            lines.append("   not recorded")
            continue
        events = _events(path)
        start = events[0]["new_value"]
        lines.append(f"   run_start: prompt {start.get('prompt')}, retriever {start.get('retriever')}, adviser_reads_all "
                     f"{start.get('adviser_reads_all')}, notice_reask {start.get('notice_reask')}; chain "
                     f"{'ok' if audit.verify(path) else 'BROKEN'}")
        recorded, replayed = runs.replay(path)
        lines.append(f"   replay {'equal' if recorded == replayed else 'NOT EQUAL'} ({len(recorded)} decisions)")
        reasked = {e["entity_id"]: e for e in events if e["action"] == "notice_reasked"}
        for step in NOTICE_STEPS:
            first_id, second_id = f"{SID}-{step}-care", f"{SID}-{step}-care{coordinator.REASK_SUFFIX}"
            first = [e for e in events if e["action"] == "gate" and e["entity_id"] == first_id]
            second = [e for e in events if e["action"] == "gate" and e["entity_id"] == second_id]
            lines.append(f"   -- S4-{step} --")
            for e in first:
                lines += _try_lines(e, "first try")
                if _is_notice(e):
                    totals["first tries"] += 1
                    texts = [r.get("text", "") for r in e["new_value"].get("reasons") or []]
                    if e["verdict"] != gate.ALLOW and any(_date_reason(t) for t in texts):
                        totals["first tries with a wrong or missing date"] += 1
            r = reasked.get(f"{SID}-{step}")
            lines.append(f"     second call made: {'yes' if r else 'no'}")
            if r:
                totals["second calls"] += 1
                lines.append(f"     added line: {r['new_value']['added_line']}")
            for e in second:
                lines += _try_lines(e, "second try")
                totals["second tries allowed" if e["verdict"] == gate.ALLOW else "second tries stopped"] += 1
            final = second or first
            lines.append(f"     step's final verdict: {', '.join(e['verdict'] for e in final) or 'no gate event'}")
        before_path = runs.run_path(BEFORE, SID, 1, lang)
        before = dict(_others(_events(before_path)))
        lines.append(f"   -- every other S4 step, beside {_rel(before_path)} (14j) --")
        for key, verdict in _others(events):
            lines.append(f"   {key}: {verdict}  |  14j: {before.get(key, '(no such step)')}")
        u = cost.run_usage(events)
        lines.append(f"   run: calls {u['calls']}, prompt tokens {u['prompt_tokens']}, completion tokens "
                     f"{u['completion_tokens']}, cost USD {u['cost_usd'] or 0:.4f} (provider usage in the log)")
    lines.append("\n== totals (steps 1 and 2, four runs) ==")
    lines += [f"   {k}: {v}" for k, v in totals.items()]
    lines.append(f"\nspend in this order: USD {spent():.4f} (cap USD {CAP_USD})")
    PRINTS.parent.mkdir(parents=True, exist_ok=True)
    PRINTS.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"written {_rel(PRINTS)} ({len(lines)} lines)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--estimate", action="store_true", help="no model call")
    parser.add_argument("--run", action="store_true", help="S4 en x2 then ar x2 (costs money)")
    parser.add_argument("--prints", action="store_true", help="no model call: write prints.txt from the logs")
    args = parser.parse_args()
    if args.prints:
        return prints()
    if args.estimate:
        usd, worst, basis = estimate()
        print(f"estimate: USD {usd:.2f} ({basis}); worst case USD {worst:.2f} (second tries at S4-1 and S4-2 and a "
              f"tool-check retry in every run); cap USD {CAP_USD}, stop before a run at USD {STOP_USD}, no call past "
              f"USD {CAP_USD}; spent so far USD {spent():.4f}")
        return 0
    if args.run:
        return run(Log(ROOT / "check.log"))
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
