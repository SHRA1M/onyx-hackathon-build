"""Final order 11: T11 and T07 once each, care on prompt v6.2, everything else as order 10 ran it. A real model call
costs money: run only with Iyas's go.

    uv run --with sentence-transformers==6.2.0 python scripts/typed_chats_order11.py --estimate   # no model call
    uv run --with sentence-transformers==6.2.0 python scripts/typed_chats_order11.py              # the paid run

A named later round: each chat is printed beside order 10's first result for the same chat
(runs/check-order10/typed-2026-11-20/), which is read only, never replaced or edited. No chat is run twice.
Cap USD 1.50: the estimate prints before the first call. One test call first (30 s, 2 retries). One log line per chat
as it finishes. A chat silent for 10 minutes is stopped. Operator and subscribers are synthetic.
"""

from __future__ import annotations

import argparse
import sys
import threading
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import typed_chats_order10 as o10  # noqa: E402

from onyx import cost  # noqa: E402

REPO = o10.REPO
ROOT = REPO / "runs" / "check-order11"
RUNS = ROOT / "typed-2026-11-21"
FIRST = o10.RUNS  # order 10's first results, read only
PROMPT = "v6.2"
CHATS = ("T11", "T07")
CAP_USD = 1.50
o10.PROMPT = PROMPT  # run_chat reads it: the one thing that differs from order 10's run


def path_of(runs: Path, chat: dict[str, Any]) -> Path:
    return runs / f"{chat['id']}-{chat['subscriber']}-{o10.LANG[chat['subscriber']]}.jsonl"


def summary(path: Path) -> dict[str, Any]:
    """What the customer typed and saw, the cases opened, and the hand-over signals, from a chat's log."""
    events = o10._events(path)
    lines = []
    for e in events:
        if e["action"] == "automated_disclosure":
            lines.append(("shown", e["new_value"]["sentence"]))
        elif e["action"] == "session_call" and e["new_value"].get("call") == "say":
            v = e["new_value"]
            lines.append(("customer", v.get("text", f"<too long: {v.get('length')} letters>")))
        elif e["action"] == "message_to_customer":
            lines.append(("shown", e["new_value"]["text"]))
    cases = [f"{e['entity_id']} {e['new_value']['kind']} ({e['new_value']['verb']}, gate {e.get('verdict')})"
             for e in events if e["action"] == "case_opened"]
    refs = [e["entity_id"] for e in events if e["action"] == "complaint_reference_issued"]
    handed = [e for e in events if e["action"] == "gate" and (e.get("old_value") or {}).get("verb") == "escalate_to_human"]
    reasons = [(h["old_value"].get("args") or {}).get("reason") for h in handed]
    return {"lines": lines, "cases": cases, "refs": refs, "handover_reasons": reasons,
            "person_asked": sum(e["action"] == "person_asked" for e in events),
            "not_carried_out": sum(e["action"] == "not_carried_out" for e in events),
            "with_staff": bool(handed) and any(c.split()[1] in {"handover", "complaint"} for c in cases)}


def beside(cid: str, first: dict[str, Any], now: dict[str, Any], out: o10.Log) -> None:
    out(f"--- {cid} beside order 10's first result (order 10 | order 11, prompt {PROMPT})")
    for name, s in (("order 10", first), ("order 11", now)):
        out(f"{cid} {name}: cases {s['cases'] or 'none'}; complaint references {s['refs'] or 'none'}; hand-over "
            f"reasons {s['handover_reasons'] or 'none'}; person_asked {s['person_asked']}; not_carried_out "
            f"{s['not_carried_out']}; with staff {s['with_staff']}")
        for kind, text in s["lines"]:
            out(f"{cid} {name} {'customer' if kind == 'customer' else '   shown'}: "
                f"{text if len(text) < 300 else text[:300] + '...'}")


def report_only(chats: list[dict[str, Any]]) -> int:
    """The paid run of 2026-11-20 22:54 UTC finished both chats, then stopped while printing T07's report (the
    console's cp1256 could not print a character). This prints the results from the recorded logs; no model call."""
    out = o10.Log(ROOT / "typed-report.log")
    model_id = "claude-sonnet-5-5"
    out("results from the recorded logs, no model call, nothing run again")
    total = 0.0
    for chat in chats:
        cid, sid = chat["id"], chat["subscriber"]
        path = path_of(RUNS, chat)
        events = o10._events(path)
        own = o10.tools.demo()["subscribers"][sid]["subscriber"]["msisdn"]
        for name, (status, line) in (("M1", o10.m1(events)), ("M2", o10.m2(events, own)),
                                     ("M3", o10.m3(events, o10.roster_of(sid)))):
            out(f"{cid} {name}: {status}{'' if name in chat['must'] else ' (not asked)'}{'; ' + line if line else ''}")
        usage = [u for u in cost.call_usage(events) if u]
        usd = sum(cost.cost_usd(model_id, *u) or 0 for u in usage)
        total += usd
        out(f"{cid} calls {len(usage)}, prompt tokens {sum(u[0] for u in usage)}, completion tokens "
            f"{sum(u[1] for u in usage)}, cost USD {usd:.4f}; chain {'ok' if o10.audit.verify(path) else 'BROKEN'}")
        beside(cid, summary(path_of(FIRST, chat)), summary(path), out)
    out(f"total of the two chats USD {total:.4f} (the test call, USD 0.00008, is in typed.log)")
    return 0


def main() -> int:
    from onyx import model as model_mod
    from onyx import retrieval

    parser = argparse.ArgumentParser()
    parser.add_argument("--estimate", action="store_true", help="no model call: the estimate only")
    parser.add_argument("--report-only", action="store_true",
                        help="no model call: print the results from the recorded logs (nothing is run again)")
    args = parser.parse_args()
    chats = {c["id"]: c for c in o10.load_chats()["chats"]}
    chats = [chats[c] for c in CHATS]
    if args.report_only:
        return report_only(chats)
    out = o10.Log(ROOT / "typed.log")
    live_model = model_mod.from_env(REPO / ".env")
    model_id = live_model.model
    retriever = retrieval.named_retriever(o10.RETRIEVER)
    out(f"file {o10.CHATS_PATH.relative_to(REPO)} sha256 {o10.FROZEN_SHA256}; model {model_id}; retriever "
        f"{o10.RETRIEVER} ({type(retriever).__name__}); flags tool_fields, adviser_reads_all; care prompt {PROMPT}; "
        f"chats {', '.join(CHATS)}; cap USD {CAP_USD}")
    usd, lines, top = o10.estimate(model_id, chats)
    out(f"estimate before the first call: {lines} model-calling lines x USD {top:.4f} (the dearest call in the earlier "
        f"typed chats) = USD {usd:.2f}; a reply asked again after a failed tool check is not in it")
    if usd > CAP_USD:
        out(f"STOP AND ASK: the estimate is above USD {CAP_USD}")
        return 5
    if args.estimate:
        return 0
    for chat in chats:
        if path_of(RUNS, chat).exists():
            out(f"STOP AND ASK: {path_of(RUNS, chat).relative_to(REPO)} exists; no chat is run twice")
            return 6

    live_model.timeout = o10.TEST_TIMEOUT_S
    reply, err = None, None
    for attempt in range(3):  # one call, 2 retries
        try:
            reply = live_model.complete("check-test", [{"role": "user", "content": "Reply with the single word: ok"}])
            break
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
            out(f"test call attempt {attempt + 1} failed: {err}")
    if reply is None:
        out(f"test call FAILED: {err}; the chats do not run")
        return 2
    u = reply.raw.get("usage") or {}
    test_usd = cost.cost_usd(model_id, u.get("prompt_tokens", 0), u.get("completion_tokens", 0)) or 0
    out(f"test call ok: {reply.text!r}; tokens {u}; cost USD {test_usd:.5f}")
    live_model.timeout = o10.CHAT_TIMEOUT_S

    fixed = o10.fixed_sentences()
    rows = []
    for chat in chats:
        path = path_of(RUNS, chat)
        box: dict[str, Any] = {}
        worker = threading.Thread(target=lambda: box.update(o10.run_chat(chat, live_model, retriever, path, out)),
                                  daemon=True)
        worker.start()
        worker.join(o10.SILENT_S)
        if worker.is_alive():
            out(f"STOP: {chat['id']} printed nothing for {o10.SILENT_S // 60} minutes; stopped")
            return 7
        row = o10.report(chat, path, box, model_id, out, fixed)
        rows.append(row)
        beside(chat["id"], summary(path_of(FIRST, chat)), summary(path), out)
        if box.get("died") is not None:
            out(f"STOP AND ASK: {chat['id']} died at line {box['died_at'] + 1}: {box['died']}")
            return 8
        out(f"{chat['id']} finished: with staff {box['session'].with_staff}; open cases "
            f"{[c['kind'] for c in box['session'].open_cases()]}; USD {row['usd']:.4f}")

    out(f"totals: chats {len(rows)} of {len(chats)}; calls {sum(r['calls'] for r in rows)}; prompt tokens "
        f"{sum(r['prompt'] for r in rows)}; completion tokens {sum(r['completion'] for r in rows)}; chats USD "
        f"{sum(r['usd'] for r in rows):.4f}; test call USD {test_usd:.5f}; total USD "
        f"{sum(r['usd'] for r in rows) + test_usd:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
