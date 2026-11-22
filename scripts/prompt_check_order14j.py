"""Final order 14j: prompt check for v6.3, S4, 2026-11-21 (hq final-order-14j-notice-language-prompt-v6-3-2026-11-21.md).
The prompt's eval run, not a figure: it is not the re-record and never shown as a result. A real model call costs money.

    uv run python -X utf8 scripts/prompt_check_order14j.py --estimate   # no call
    uv run python -X utf8 scripts/prompt_check_order14j.py --run        # S4 en, then S4 ar (costs money)
    uv run python -X utf8 scripts/prompt_check_order14j.py --prints     # no call: prints.txt from the logs

The system: S4, governed, care prompt v6.3, every other flag as a new runs.record run sets it (tool_fields on, as
v6.3 needs; the shipped retriever; no adviser_reads_all), the model in .env. Logs under runs/check-order14j/.

1. One call first: the first model call of the English run is S4's first step, with a 30 s limit and 2 retries. If
   it fails, the exact error is printed and nothing more runs. The rest of the calls get 60 s.
2. After every model call, one line in runs/check-order14j/progress.txt, flushed.
3. Spend is counted over runs/check-order14j/. Cap USD 1.00; the order stops and asks at USD 0.90: the Arabic run
   does not start past it, and a call is refused once it is reached.
4. --prints: every notice (run language, message, letters' shares, each date and amount read from it, verdict, every
   reason), then every other S4 step's verdict beside the newest recorded S4 run's (no S4 run was ever recorded on
   v6.2: the newest is order 9's, on v6.1, runs/check-order9/v7-2026-11-20).

One round only. Nothing is changed after the two runs in this order. Operator, subscribers and numbers are synthetic.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from check_run import Log  # noqa: E402

from onyx import audit, cost, gate, runs  # noqa: E402
from onyx import model as model_mod  # noqa: E402

ROOT = REPO / "runs" / "check-order14j"
PROGRESS = ROOT / "progress.txt"
PRINTS = ROOT / "prints.txt"
BEFORE = REPO / "runs" / "check-order9" / "v7-2026-11-20"  # the newest recorded S4 run (v6.1; none on v6.2)
SID, LANGS, MODEL, PROMPT = "S4", ("en", "ar"), "claude-sonnet-5-5", "v6.3"
CAP_USD, STOP_USD = 1.00, 0.90
FIRST_TIMEOUT_S, FIRST_ATTEMPTS, BATCH_TIMEOUT_S = 30, 3, 60  # the first call: one try and 2 retries
NAME = "prompt check for v6.3, S4, 2026-11-21"


def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines()]


def _rel(path: Path) -> str:
    try:
        return Path(path).relative_to(REPO).as_posix()
    except ValueError:
        return Path(path).as_posix()


def spent() -> float:
    return round(cost.spent_usd(ROOT) if ROOT.exists() else 0.0, 6)


def estimate() -> float:
    """The recorded cost of order 5's S4 record runs on v6.1 (the same default flags), en plus ar, plus 10 percent."""
    old = REPO / "runs" / "check-order5" / "v6-1-record-2026-11-20"
    return round(sum(cost.run_usage(_events(runs.run_path(old, SID, 1, lang)))["cost_usd"] or 0 for lang in LANGS)
                 * 1.10, 4)


class Watched:
    """The live model, with a progress line after every call. The first call has 30 s and 2 retries; a failure there
    is raised as FirstCallFailed. A call is refused once the order's spend reaches STOP_USD."""

    class FirstCallFailed(Exception):
        pass

    def __init__(self, live: Any, out: Log) -> None:
        self.live, self.out, self.calls = live, out, 0
        self.model = live.model

    def __getattr__(self, name: str) -> Any:
        return getattr(self.live, name)

    def complete(self, request_id: str, messages: Any, tools: Any = None) -> Any:
        if spent() >= STOP_USD:
            raise RuntimeError(f"spend USD {spent():.4f} reached USD {STOP_USD}: stop and ask; call {request_id} "
                               "not made")
        first = self.calls == 0
        saved = model_mod.ATTEMPTS
        self.live.timeout = FIRST_TIMEOUT_S if first else BATCH_TIMEOUT_S
        if first:
            model_mod.ATTEMPTS = FIRST_ATTEMPTS
        try:
            reply = self.live.complete(request_id, messages, tools)
        except Exception as e:  # noqa: BLE001
            self.out(f"call {self.calls + 1} {request_id}: FAILED: {type(e).__name__}: {e}")
            with PROGRESS.open("a", encoding="utf-8", newline="\n") as f:
                f.write(f"call {self.calls + 1} {request_id}: FAILED: {type(e).__name__}: {e}\n")
                f.flush()
            if first:
                raise Watched.FirstCallFailed(f"{type(e).__name__}: {e}") from e
            raise
        finally:
            model_mod.ATTEMPTS = saved
        self.calls += 1
        usage = reply.raw.get("usage") or {}
        line = (f"call {self.calls} {request_id}: ok; tokens in {usage.get('prompt_tokens')} out "
                f"{usage.get('completion_tokens')}; spent before this call USD {spent():.4f}")
        with PROGRESS.open("a", encoding="utf-8", newline="\n") as f:
            f.write(line + "\n")
            f.flush()
        return reply


def run(out: Log) -> int:
    out(f"{NAME}: root {_rel(ROOT)}; S4 en then ar, governed, care prompt {PROMPT}, new-run flags; cap USD {CAP_USD}, "
        f"stop at USD {STOP_USD}; estimate USD {estimate():.2f}; spent so far USD {spent():.4f}")
    if estimate() > STOP_USD:
        out(f"STOP AND ASK: the estimate is above USD {STOP_USD}; no call made")
        return 7
    live = model_mod.from_env(REPO / ".env")
    if live.model != MODEL:
        out(f"STOP: .env names model {live.model!r}, the order names {MODEL!r}; nothing run")
        return 6
    watched = Watched(live, out)
    model_mod.from_env = lambda env=None: watched  # runs.record builds its model here
    for lang in LANGS:
        now = spent()
        if now >= STOP_USD:
            out(f"STOP AND ASK before S4 {lang}: spend USD {now:.4f} reached USD {STOP_USD}")
            return 3
        path = runs.run_path(ROOT, SID, 1, lang)
        if path.exists():
            out(f"S4 {lang}: already recorded, kept ({_rel(path)})")
            continue
        try:
            runs.record("live", ROOT, scenarios=(SID,), runs=1, langs=(lang,), env=REPO / ".env",
                        modes=("governed",), tool_fields=True, prompt=PROMPT, max_usd=CAP_USD - now,
                        spend_root=ROOT, out=out)
        except Watched.FirstCallFailed as e:
            out(f"STOP: the first call (S4 step 1, English) failed: {e}; nothing more runs")
            return 2
        except Exception as e:  # noqa: BLE001
            out(f"S4 {lang}: DIED: {type(e).__name__}: {e}")
            return 5
        events = _events(path)
        u = cost.run_usage(events)
        out(f"S4 {lang}: prompt {events[0]['new_value'].get('prompt')}; calls {u['calls']}, cost USD "
            f"{u['cost_usd'] or 0:.4f}; chain {'ok' if audit.verify(path) else 'BROKEN'}; spent USD {spent():.4f}")
    out(f"done: spent in this order USD {spent():.4f}")
    return 0


# --- prints ----------------------------------------------------------------------------------------------------------

def _gates(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [e for e in events if e["action"] in runs.DECISIONS]


def _is_notice(e: dict[str, Any]) -> bool:
    old = e.get("old_value") or {}
    return old.get("verb") == "propose_change" and (old.get("args") or {}).get("change") == "notice"


def _keyed(events: list[dict[str, Any]]) -> dict[tuple[str, int], dict[str, Any]]:
    out, seen = {}, Counter()
    for e in _gates(events):
        seen[e["entity_id"]] += 1
        out[(e["entity_id"], seen[e["entity_id"]])] = e
    return out


def prints() -> int:
    lines = [f"Final order 14j: {NAME}. The prompt's eval run, not a figure; not the re-record. "
             "scripts/prompt_check_order14j.py --prints; no model call."]
    for lang in LANGS:
        path = runs.run_path(ROOT, SID, 1, lang)
        lines.append(f"\n== S4 {lang} ({_rel(path)}) ==")
        if not path.exists():
            lines.append("   not recorded")
            continue
        events = _events(path)
        start = events[0]["new_value"]
        lines.append(f"   run_start: prompt {start.get('prompt')}, tool_fields {start.get('tool_fields')}, "
                     f"notice_by_code {start.get('notice_by_code')}; chain {'ok' if audit.verify(path) else 'BROKEN'}")
        recorded, replayed = runs.replay(path)
        lines.append(f"   replay {'equal' if recorded == replayed else 'NOT EQUAL'} ({len(recorded)} decisions)")
        new = _keyed(events)
        before_path = runs.run_path(BEFORE, SID, 1, lang)
        before = _keyed(_events(before_path)) if before_path.exists() else {}
        lines.append("   -- notices --")
        for key, e in new.items():
            if not _is_notice(e):
                continue
            args = e["old_value"]["args"]
            message = args.get("message") or ""
            ar, en = gate.letter_shares(message)
            lines.append(f"   {key[0]}: run language {lang}; languages {args.get('languages')}; language "
                         f"{args.get('language')}; letters ar {ar:.2f}, en {en:.2f}")
            lines.append(f"     dates read: {sorted(str(d) for d in gate._dates_in(message))}; amounts read: "
                         f"{gate.money_figures(message)}")
            lines.append(f"     verdict {e['verdict']}")
            for r in e["new_value"].get("reasons") or []:
                if r.get("kind") != "quote":
                    lines.append(f"     reason [{r.get('gate')}/{r.get('kind')}] {r.get('text', '')}")
            lines.append(f"     message: {message}")
        lines.append(f"   -- every other step, beside {_rel(before_path)} (v6.1) --")
        for key, e in new.items():
            if _is_notice(e):
                continue
            b = before.get(key)
            lines.append(f"   {key[0]} #{key[1]}: {(e.get('old_value') or {}).get('verb', e['action'])} {e['verdict']}"
                         f"  |  before: {((b.get('old_value') or {}).get('verb', b['action']) + ' ' + str(b['verdict'])) if b else '(no such step)'}")
        u = cost.run_usage(events)
        lines.append(f"   run: calls {u['calls']}, prompt tokens {u['prompt_tokens']}, completion tokens "
                     f"{u['completion_tokens']}, cost USD {u['cost_usd'] or 0:.4f}")
    lines.append(f"\nspend in this order: USD {spent():.4f} (cap USD {CAP_USD})")
    PRINTS.parent.mkdir(parents=True, exist_ok=True)
    PRINTS.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"written {_rel(PRINTS)} ({len(lines)} lines)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--estimate", action="store_true", help="no model call")
    parser.add_argument("--run", action="store_true", help="S4 en then ar (costs money)")
    parser.add_argument("--prints", action="store_true", help="no model call: write prints.txt from the logs")
    args = parser.parse_args()
    if args.prints:
        return prints()
    if args.estimate:
        print(f"estimate: USD {estimate():.2f}; cap USD {CAP_USD}, stop at USD {STOP_USD}; spent so far USD "
              f"{spent():.4f}")
        return 0
    if args.run:
        return run(Log(ROOT / "check.log"))
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
