"""Final order 19: the free check on ITU's Sandbox (Sonnet 5.5 on Bedrock, Frankfurt). Cost to us: USD 0.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/sandbox_check_order19.py --run    # 2 runs
    uv run python -X utf8 scripts/sandbox_check_order19.py --print                                      # prints.txt

The key comes from ONYX_SANDBOX_* in the process environment only (onyx.model.from_sandbox_env), never .env.
Order 18's line (care v6.5, adviser v7, ctx2-bge-m3, every flag, adviser_reads_reasons on), governed, through
runs.record(provider=..., max_runs=2). One test call first (30 s, 2 retries). S1 English, then S1 Arabic, no more.
One line to check.log after each step, flushed. Any 4xx stops everything. No score, no gap count against the key,
no comparison with a run on our key. Operator, subscribers and numbers are synthetic.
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

from onyx import audit, cost, runs  # noqa: E402
from onyx import eval as ev  # noqa: E402
from onyx import model as model_mod  # noqa: E402

ROOT = REPO / "runs" / "sandbox-check-order19"
PROVIDER = model_mod.SANDBOX_PROVIDER
SANDBOX_MODEL = "eu.anthropic.claude-sonnet-5-5"
FLAGS = rr.FLAGS + ("adviser_reads_reasons",)
RULED = {**rr.RULED, "model": SANDBOX_MODEL, "provider": PROVIDER}
TEST_TIMEOUT_S, TEST_ATTEMPTS = 30, 3  # one try and 2 retries
BATCH_TIMEOUT_S = 120  # order 18 used 60 s; the Sandbox thinks first and cannot be told not to
WORDS = ("Two runs on ITU's Sandbox model (Sonnet 5.5 on Bedrock, Frankfurt; thinking cannot be switched off there). "
         "They show the second road works end to end. They are not results and stand beside no figure from our key.")


def cells() -> list[dict[str, Any]]:
    return [{"sid": "S1", "lang": lang, "n": 1, "path": runs.run_path(ROOT, "S1", 1, lang, True)} for lang in ("en", "ar")]


def _stop_4xx(e: urllib.error.HTTPError, out: Callable[[str], Any]) -> None:
    try:
        body = e.read().decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        body = ""
    out(f"STOP: HTTP {e.code}; body: {body[:300]}")


def test_call(m: Any, out: Callable[[str], Any]) -> bool:
    m.timeout = TEST_TIMEOUT_S
    saved, model_mod.ATTEMPTS = model_mod.ATTEMPTS, TEST_ATTEMPTS
    try:
        reply = m.complete("sandbox-test", [{"role": "user", "content": "Reply with the single word: ok"}])
    except urllib.error.HTTPError as e:
        _stop_4xx(e, out) if 400 <= e.code < 500 else out(f"test call FAILED: HTTP {e.code}; no run starts")
        return False
    except Exception as e:  # noqa: BLE001
        out(f"test call FAILED: {type(e).__name__}: {e}; no run starts")
        return False
    finally:
        model_mod.ATTEMPTS = saved
    out(f"test call ok: {reply.text!r}; model {reply.model}; tokens {reply.raw.get('usage')}")
    return True


def run(out: Callable[[str], Any]) -> int:
    out(f"final order 19: {rr._rel(ROOT)}; {PROVIDER} {SANDBOX_MODEL}; care {rr.PROMPT}, adviser v7, {rr.RETRIEVER}; "
        f"on: {', '.join(FLAGS)}; S1 en then S1 ar, governed, max 2 runs")
    m = model_mod.from_sandbox_env()
    if m.model != SANDBOX_MODEL:
        out(f"STOP: the Sandbox model is {m.model!r}, the order names {SANDBOX_MODEL!r}")
        return 6
    if not test_call(m, out):
        return 2
    m.timeout = BATCH_TIMEOUT_S
    from onyx import retrieval
    retriever = retrieval.named_retriever(rr.RETRIEVER)
    saved, model_mod.from_sandbox_env = model_mod.from_sandbox_env, lambda: m
    try:
        for i, c in enumerate(cells()):
            if c["path"].exists():
                out(f"S1 {c['lang']} run 1: already recorded, kept")
                continue
            out(f"S1 {c['lang']} run 1: starting")
            try:
                runs.record("live", ROOT, scenarios=("S1",), runs=1, langs=(c["lang"],), modes=("governed",),
                            tool_fields=True, prompt=rr.PROMPT, adviser_reads_all=True, retriever=retriever,
                            retriever_name=rr.RETRIEVER, spend_root=ROOT, out=out, provider=PROVIDER, max_runs=2,
                            adviser_reads_reasons=True,
                            **{f: True for f in rr.FLAGS if f not in ("tool_fields", "adviser_reads_all")})
            except urllib.error.HTTPError as e:
                if 400 <= e.code < 500:
                    _stop_4xx(e, out)
                    return 4
                out(f"S1 {c['lang']} run 1: DIED: HTTP {e.code}; batch stops")
                return 8
            except Exception as e:  # noqa: BLE001
                out(f"S1 {c['lang']} run 1: DIED: {type(e).__name__}: {e}; batch stops")
                return 8
            events = rr._events(c["path"])
            u = cost.run_usage(events)
            out(f"S1 {c['lang']} run 1: calls {u['calls']}, tokens in {u['prompt_tokens']} out "
                f"{u['completion_tokens']}; chain {'ok' if audit.verify(c['path']) else 'BROKEN'}")
            if i == 0:
                config = events[0]["new_value"]
                out(f"run_start of the first run: {json.dumps(config, sort_keys=True)}")
                want = {**RULED, **{f: True for f in FLAGS}}
                differ = [f"{k}: {config.get(k)!r}, ruled {v!r}" for k, v in want.items() if config.get(k) != v]
                if differ:
                    out(f"STOP: the first run's settings differ: {differ}")
                    return 10
    finally:
        model_mod.from_sandbox_env = saved
    out("done: two Sandbox runs recorded")
    return 0


def write_prints() -> Path:
    lines: list[str] = []
    w = lines.append
    w("Final order 19 print: runs/sandbox-check-order19/.")
    w(WORDS)
    for c in (c for c in cells() if c["path"].exists()):
        events = rr._events(c["path"])
        u = cost.run_usage(events)
        recorded, replayed = runs.replay(c["path"])
        raws = [e["model_response"] for e in events if e.get("model_response") is not None]
        thinking = sum(any(isinstance(b, dict) and b.get("type") in ("thinking", "redacted_thinking")
                           for b in (r.get("provider_raw") or {}).get("content") or []) for r in raws)
        w(f"\nS1 {c['lang']} run 1 ({rr._rel(c['path'])}):")
        w(f"   provider {events[0]['new_value'].get('provider')}; model {events[0]['new_value'].get('model')}")
        w(f"   calls {u['calls']}; tokens in {u['prompt_tokens']}, out {u['completion_tokens']}")
        w(f"   chain intact: {audit.verify(c['path'])}; replay equal: {bool(recorded) and replayed == recorded}")
        w(f"   replies carrying a thinking block: {thinking} of {len(raws)}")
        w(f"   tool replies that failed the code check and were asked again: "
          f"{sum(e['action'] == 'tool_check_failed' for e in events)}")
        for e in ev._gates(events):
            p = e["old_value"]
            w(f"   step {ev._step(e['entity_id'])} {e['entity_id'].rsplit('-', 1)[-1]} {p.get('verb')} "
              f"({p.get('target')}): {e['verdict']}")
        for e in events:
            if e["action"] == "abstain":
                w(f"   step {ev._step(e['entity_id'])} {e['actor']} abstain: {e['verdict']}")
    path = ROOT / "prints.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--print", action="store_true")
    args = parser.parse_args()
    if args.run:
        return run(Log(ROOT / "check.log"))
    if args.print:
        path = write_prints()
        print(path.read_text(encoding="utf-8"))
        print(f"sha256 {hashlib.sha256(path.read_bytes()).hexdigest()}")
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
