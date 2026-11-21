"""Final order 12: T02 once, care on prompt v6.2 (order 11's report names it for the big run), everything else as
orders 10 and 11 ran it. A real model call costs money: run only with Iyas's go.

    uv run --with sentence-transformers==6.2.0 python scripts/typed_chats_order12.py --estimate   # no model call
    uv run --with sentence-transformers==6.2.0 python scripts/typed_chats_order12.py              # the paid run

A named later round: T02 is printed beside order 10's first result (runs/check-order10/typed-2026-11-20/), which is
read only, never replaced or edited. The chat is not run twice. Cap USD 1: the estimate prints before the first call.
One test call first (30 s, 2 retries). A chat silent for 10 minutes is stopped. Operator and subscribers are synthetic.
"""

from __future__ import annotations

import argparse
import sys
import threading
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import typed_chats_order10 as o10  # noqa: E402
import typed_chats_order11 as o11  # noqa: E402

from onyx import cost  # noqa: E402

REPO = o10.REPO
ROOT = REPO / "runs" / "check-order12"
RUNS = ROOT / "typed-2026-11-21"
FIRST = o10.RUNS  # order 10's first results, read only
PROMPT = "v6.2"
CHATS = ("T02",)
CAP_USD = 1.00
o10.PROMPT = PROMPT  # run_chat reads it


def cancel_lines(path: Path) -> list[str]:
    """Every case_opened, hold_withdrawn and act_carried_out line of a chat's log, in order."""
    out = []
    for e in o10._events(path):
        v = e.get("new_value") or {}
        if e["action"] == "case_opened":
            out.append(f"seq {e['seq']} case_opened {e['entity_id']} {v.get('kind')} ({v.get('verb')}, gate "
                       f"{e.get('verdict')}, request {v.get('request_id')})")
        elif e["action"] == "hold_withdrawn":
            out.append(f"seq {e['seq']} hold_withdrawn {e['entity_id']} (sku {v.get('sku')}, matched by "
                       f"{v.get('matched_by')}, cancel {v.get('cancel_request_id')}): {e['reason']}")
        elif e["action"] == "act_carried_out":
            args = v.get("args") or {}
            out.append(f"seq {e['seq']} act_carried_out {e['entity_id']} by {e['actor']}: {v.get('verb')} "
                       f"{'change ' + str(args.get('change')) if 'change' in args else 'sku ' + str(args.get('sku'))}")
    return out


def main() -> int:
    from onyx import model as model_mod
    from onyx import retrieval

    parser = argparse.ArgumentParser()
    parser.add_argument("--estimate", action="store_true", help="no model call: the estimate only")
    args = parser.parse_args()
    chats = {c["id"]: c for c in o10.load_chats()["chats"]}
    chats = [chats[c] for c in CHATS]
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
        if o11.path_of(RUNS, chat).exists():
            out(f"STOP AND ASK: {o11.path_of(RUNS, chat).relative_to(REPO)} exists; the chat is not run twice")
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
        out(f"test call FAILED: {err}; the chat does not run")
        return 2
    u = reply.raw.get("usage") or {}
    test_usd = cost.cost_usd(model_id, u.get("prompt_tokens", 0), u.get("completion_tokens", 0)) or 0
    out(f"test call ok: {reply.text!r}; tokens {u}; cost USD {test_usd:.5f}")
    live_model.timeout = o10.CHAT_TIMEOUT_S

    fixed = o10.fixed_sentences()
    rows = []
    for chat in chats:
        path = o11.path_of(RUNS, chat)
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
        o11.beside(chat["id"], o11.summary(o11.path_of(FIRST, chat)), o11.summary(path), out)
        for name, p in (("order 10", o11.path_of(FIRST, chat)), ("order 12", path)):
            for line in cancel_lines(p):
                out(f"{chat['id']} {name} {line}")
        if "session" in box:
            out(f"{chat['id']} order 12 final status of every case: "
                f"{ {c.id: c.status for c in box['session'].cases} }")
        if box.get("died") is not None:
            out(f"STOP AND ASK: {chat['id']} died at line {box['died_at'] + 1}: {box['died']}")
            return 8
        out(f"{chat['id']} finished: with staff {box['session'].with_staff}; open cases "
            f"{[c['id'] for c in box['session'].open_cases()]}; USD {row['usd']:.4f}")

    out(f"totals: chats {len(rows)} of {len(chats)}; calls {sum(r['calls'] for r in rows)}; prompt tokens "
        f"{sum(r['prompt'] for r in rows)}; completion tokens {sum(r['completion'] for r in rows)}; chats USD "
        f"{sum(r['usd'] for r in rows):.4f}; test call USD {test_usd:.5f}; total USD "
        f"{sum(r['usd'] for r in rows) + test_usd:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
