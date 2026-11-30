"""Final order 36 (hq final-order-36-answer-beside-gap-2026-11-29.md): the fit check's counts and the order's prints, read
from the chat logs by code. No model call. The builder judges no answer; the prints are for Fable to read against the key.

    uv run python -X utf8 scripts/answer_beside_gap_order36.py --fit5      # fit check 5, over the order 35b folders
    uv run python -X utf8 scripts/answer_beside_gap_order36.py --part-1a   # stop 2 ruling's print, over part 1a
    uv run python -X utf8 scripts/answer_beside_gap_order36.py --prints    # prints 1 to 8 into PRINTS (after C)

Operator, subscribers and numbers are synthetic.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
BEFORE = (REPO / "runs" / "freeze-2026-11-30-reask-30", REPO / "runs" / "freeze-2026-11-30-reask-31")
PART_1A = REPO / "runs" / "freeze-2026-11-30-reask-25e"  # order 35b part 1a: not asked again (stop 2 ruling)
AFTER = (REPO / "runs" / "freeze-2026-11-30-reask-30-after-36", REPO / "runs" / "freeze-2026-11-30-reask-31-after-36")


def chat_logs(folder: Path) -> list[Path]:
    """The chat logs of a folder: chat-*.jsonl at its top level (gaps/, _died/ and the server logs left out)."""
    return sorted(folder.glob("chat-*.jsonl"))


def events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def ask_labels(folder: Path) -> dict[str, list[str]]:
    """Each chat log's asks in order, from the folder's asks.jsonl (its `q`)."""
    out: dict[str, list[str]] = {}
    path = folder / "asks.jsonl"
    if path.exists():
        for row in events(path):
            out.setdefault(row["log"], []).append(str(row.get("q", "")))
    return out


def ask_of(asks: list[str], step: str) -> str:
    """The ask a step answers: step 2 is the chat's first ask (step 1 is the customer's opening message)."""
    i = int(step.rsplit("-", 1)[-1]) - 2
    return asks[i] if 0 <= i < len(asks) else "?"


def adviser_replies(path: Path) -> list[dict[str, Any]]:
    """One row per adviser reply in a chat log, in order: its step, the verbs the gate judged with each verdict, whether
    the model put INSUFFICIENT_EVIDENCE first, the step's abstain event (or None) and its answer event (or None)."""
    ev = events(path)
    rows: list[dict[str, Any]] = []
    by_rid: dict[str, dict[str, Any]] = {}
    for e in ev:
        rid = str(e.get("entity_id"))
        if e["action"] == "propose" and e.get("actor") == "adviser":
            chain = (e.get("new_value") or {}).get("reasoning_chain") or []
            row = {"rid": rid, "step": rid.removesuffix("-adviser"), "gates": [], "ie_first": chain[:1] ==
                   ["INSUFFICIENT_EVIDENCE"], "abstain": None, "beside": None}
            by_rid[rid] = row
            rows.append(row)
        elif e["action"] == "gate" and rid in by_rid:
            by_rid[rid]["gates"].append({"verb": (e.get("old_value") or {}).get("verb"), "verdict": e.get("verdict"),
                                         "seq": e.get("seq")})
        elif e["action"] == "abstain" and e.get("actor") == "adviser":
            for row in rows:
                if row["step"] == rid and row["abstain"] is None:
                    row["abstain"] = e
        elif e["action"] == "answer_beside_gap":
            for row in rows:
                if row["step"] == rid and row["beside"] is None:
                    row["beside"] = e
    return rows


def cite_and_gap(row: dict[str, Any]) -> bool:
    verbs = [g["verb"] for g in row["gates"]]
    return "flag_gap" in verbs and any(v != "flag_gap" for v in verbs)


def fit5(folders: tuple[Path, ...] = BEFORE, label: str = "fit 5", expected: str = " (expected 15)",
         logs=chat_logs) -> int:
    found = []
    total = 0
    for folder in folders:
        labels = ask_labels(folder)
        for path in logs(folder):
            total += 1
            asks = labels.get(path.name, [])
            for row in adviser_replies(path):
                if cite_and_gap(row) and row["abstain"] is not None:
                    q = ask_of(asks, row["step"])
                    found.append((folder.name, path.name, q, row["step"],
                                  ", ".join(f"{g['verb']} {g['verdict']}" for g in row["gates"]),
                                  "INSUFFICIENT_EVIDENCE first" if row["ie_first"] else "not first"))
    print(f"{label}: {total} chat logs read")
    for f in found:
        print("  " + " | ".join(f))
    print(f"{label}: adviser replies with a non-flag_gap proposal and a flag_gap that ended in abstain: {len(found)}"
          f"{expected}; INSUFFICIENT_EVIDENCE first in {sum(f[5] != 'not first' for f in found)}")
    return len(found)


PRINTS = REPO / "docs" / "report-back" / "order36-prints.md"
SANDBOX_31 = REPO / "runs" / "check-regulator" / "prints-2026-11-26.txt"  # order 31 on the Sandbox, thinking on
CLASS_LINE = re.compile(r"^-- (en|ar) chat [0-9.]+ (\w+): (\w+)(.*)$")


def o31_classes(prints_file: Path) -> dict[tuple[str, str], str]:
    """Order 31's class per (language, ask), read from its own prints file (section 2), * where marked read."""
    out: dict[tuple[str, str], str] = {}
    for line in prints_file.read_text(encoding="utf-8").splitlines():
        m = CLASS_LINE.match(line)
        if m and (m[1], m[2]) not in out:
            out[(m[1], m[2])] = m[3] + ("*" if "marked read" in m[4] else "")
    return out


def o30_rows(prints_file: Path) -> list[dict[str, str]]:
    """Order 30's asks from its own prints file: language, chat, ask, class, and the deadline line under it."""
    rows: list[dict[str, str]] = []
    lang = chat = ""
    for line in prints_file.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^-- (en|ar) chat (\d+)", line)
        if m:
            lang, chat = m[1], m[2]
            continue
        m = re.match(r"^   (Q\d+) \(.*\): (\w+)", line)
        if m:
            rows.append({"lang": lang, "chat": chat, "q": m[1], "cls": m[2], "deadline": ""})
        elif "deadline as the model wrote it" in line and rows and not rows[-1]["deadline"]:
            rows[-1]["deadline"] = line.strip()
    return rows


def q7_counted(row: dict[str, str]) -> bool:
    """Order 30's Q7 bar, as order 35b's report counted it: answered, 5 years, resolved to cpr-3-9-consent-2fa."""
    d = row["deadline"]
    return (row["q"] == "Q7" and row["cls"] == "ANSWERED" and "value '5' unit 'years'" in d
            and "to 'cpr-3-9-consent-2fa'" in d)


def asked(folder: Path) -> list[dict[str, Any]]:
    """Each ask of a folder, in order, with what its log holds: the ask's text, the proposals with their args and gate
    verdicts, the gaps beside, abstain or not. Step chat-S1-(n+2) answers a log's n-th ask (n from 0)."""
    out: list[dict[str, Any]] = []
    seen: dict[tuple[str, str], int] = {}
    per_log: dict[str, int] = {}
    for row in events(folder / "asks.jsonl"):
        i = per_log.get(row["log"], 0)
        per_log[row["log"]] = i + 1
        ev = events(folder / row["log"])
        texts = [e["new_value"]["text"] for e in ev if e["action"] == "session_call"
                 and e["new_value"].get("call") == "ask_adviser"]
        step = f"chat-S1-{i + 2}"
        reply = next((r for r in adviser_replies(folder / row["log"]) if r["step"] == step), None)
        prop = next((e for e in ev if e["action"] == "propose" and e.get("entity_id") == f"{step}-adviser"), None)
        n = seen.get((row["lang"], row["q"]), 0) + 1
        seen[(row["lang"], row["q"])] = n
        out.append({"log": row["log"], "lang": row["lang"], "q": row["q"], "n": n, "step": step,
                    "text": texts[i] if i < len(texts) else "?", "reply": reply,
                    "proposals": ((prop or {}).get("new_value") or {}).get("proposals", []),
                    "view": (row.get("got") or {}).get("adviser", {})})
    return out


def withheld(a: dict[str, Any]) -> bool:
    return a["reply"] is None or a["reply"]["abstain"] is not None


def shown(a: dict[str, Any]) -> str:
    r = a["reply"]
    if r is None:
        return "no adviser reply"
    if r["abstain"] is not None:
        return "abstained (INSUFFICIENT_EVIDENCE first)" if r["ie_first"] else "abstained"
    gaps = ((r["beside"] or {}).get("new_value") or {}).get("gaps", [])
    return f"answer shown; gaps beside {gaps}" if gaps else "answer shown; no gap beside"


def write_prints() -> None:
    w = print
    b30, b31 = BEFORE
    a30, a31 = AFTER
    w("# Final order 36: prints 1 to 8")
    w("")
    w("Made by `scripts/answer_beside_gap_order36.py --prints`, no model call. Each cell is one chat: one sample of a "
      "model that varies. The re-ask was made on our key (claude-sonnet-5-5, thinking off); the Sandbox column with "
      "thinking on. The builder judges no answer. SYNTHETIC operator, subscribers and numbers. Arabic is printed, "
      "never judged here.")
    w("")
    w("```")
    w("== 1. Fit-check lines (fit 1 to 4 and 6: docs/report-back/2026-11-29-final-order-36-fit-check-stop.md) ==")
    fit5()
    part_1a()
    w("")
    w("== 2. Order 31's table: one class per ask; after order 36 | order 35b | Sandbox (* marked read) ==")
    new, old, sb = o31_classes(a31 / "prints.txt"), o31_classes(b31 / "prints.txt"), o31_classes(SANDBOX_31)
    w(f"{'ask':5} | {'en after 36':13} {'en 35b':13} {'en Sandbox':13} | {'ar after 36':13} {'ar 35b':13} ar Sandbox")
    for q in [q for (lg, q) in new if lg == "en"]:
        w(f"{q:5} | " + " ".join(f"{d.get(('en', q), '-'):13}" for d in (new, old, sb)) + " | "
          + " ".join(f"{d.get(('ar', q), '-'):13}" for d in (new, old, sb)).rstrip())
    w("")
    w("== 3. Order 30: Q7 answered with 5 years and cpr-3-9-consent-2fa, of 3 per language; Q8 as it fell ==")
    for name, f in (("after order 36", a30), ("order 35b", b30)):
        rows = o30_rows(f / "prints.txt")
        for lg in ("en", "ar"):
            q7 = [r for r in rows if r["lang"] == lg and r["q"] == "Q7"]
            q8 = [r["cls"] for r in rows if r["lang"] == lg and r["q"] == "Q8"]
            w(f"{name}, {lg}: Q7 {sum(map(q7_counted, q7))} of {len(q7)} (classes {[r['cls'] for r in q7]}); "
              f"Q8 as it fell {q8}")
    w("Sandbox (order 30): Q7 3 of 3 and 3 of 3 (order 35b's report-back, 1b).")
    w("")
    w("== 4. Every answer withheld in 35b and shown now, whole (same folder, language, ask and n-th asking) ==")
    count = 0
    for before, after in ((b30, a30), (b31, a31)):
        old_asks = {(a["lang"], a["q"], a["n"]): a for a in asked(before)}
        for a in asked(after):
            o = old_asks.get((a["lang"], a["q"], a["n"]))
            if o is None or not withheld(o) or withheld(a):
                continue
            count += 1
            w(f"-- {after.name} {a['lang']} {a['q']} (asking {a['n']}), {a['log']} {a['step']}")
            w(f"   ask: {a['text']}")
            w(f"   35b: {shown(o)} ({o['log']} {o['step']})")
            verdicts = [g["verdict"] for g in a["reply"]["gates"]]
            for k, pr in enumerate(a["proposals"]):
                args = pr.get("args") or {}
                w(f"   proposal {k + 1}: {pr.get('verb')}; gate {verdicts[k] if k < len(verdicts) else '?'}; clause ids "
                  f"{pr.get('clause_ids')}; deadline {json.dumps(args.get('deadline'), ensure_ascii=False)}")
                if args.get("message"):
                    w(f"      sentence: {args['message']}")
            w(f"   gaps beside: {json.dumps(a['view'].get('gaps_beside', []), ensure_ascii=False)}")
    w(f"withheld in 35b and shown now: {count}")
    w("")
    w("== 5. Every reply with a non-flag_gap proposal and a flag_gap in the new logs, and how each was shown ==")
    both = [a for f in (a30, a31) for a in asked(f) if a["reply"] and cite_and_gap(a["reply"])]
    for a in both:
        w(f"   {a['log']} {a['step']} {a['lang']} {a['q']}: "
          + ", ".join(f"{g['verb']} {g['verdict']}" for g in a["reply"]["gates"]) + f" -> {shown(a)}")
    w(f"count: {len(both)}; shown with the gap beside: {sum(1 for a in both if not withheld(a))}; abstained: "
      f"{sum(1 for a in both if withheld(a))}")
    w("")
    w("== 6. Every figure in a sentence only (order 31's own print, after-36 folder), and every gate hold ==")
    text = (a31 / "prints.txt").read_text(encoding="utf-8").splitlines()
    i = next(k for k, x in enumerate(text) if x.startswith("Every figure that reached the staff page"))
    for x in text[i:]:
        if not x.strip():
            break
        w(x)
    w("Order 30's folder: its script prints each deadline as the model wrote it (its prints.txt), not a list of "
      "figures in a sentence only.")
    holds = 0
    for f in (a30, a31):
        for path in chat_logs(f):
            for e in events(path):
                if e["action"] == "gate" and e.get("verdict") != "allow":
                    holds += 1
                    w(f"   {f.name}/{path.name} {e.get('entity_id')}: {(e.get('old_value') or {}).get('verb')} "
                      f"{e.get('verdict')}")
    w(f"gate verdicts other than allow: {holds}")
    w("")
    w("== 7. Calls, tokens, cost per chat; chain and replay (each folder's check.log, as the run wrote it) ==")
    for f in (a30, a31):
        for x in (f / "check.log").read_text(encoding="utf-8").splitlines():
            if " chat " in x and "cost USD" in x:
                w(re.sub(r"; (runs|[A-Z]:)/\S+$", "", re.sub(r"; verbs \[.*?\]\]?", "", x)))
            elif "done:" in x or "test call" in x:
                w(x)
    w("")
    w("== 8. The staff page (scripts/walk_beside_gap_36.py on the mock, a recorded 35b reply) ==")
    for lg in ("en", "ar"):
        w(f"   docs/report-back/order36-shots/staff-adviser-gap-beside-{lg}.png")
    w("```")


def prints() -> None:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        write_prints()
    PRINTS.write_text(buf.getvalue(), encoding="utf-8", newline="\n")
    print(f"written: {PRINTS.relative_to(REPO).as_posix()} ({len(buf.getvalue().splitlines())} lines)")


def part_1a_logs(folder: Path) -> list[Path]:
    """Part 1a's chat logs: one per chat, named <ask>-S1-<lang>-chat<n>.jsonl (test-calls.jsonl left out)."""
    return sorted(folder.glob("*-S1-*-chat*.jsonl"))


def part_1a() -> int:
    """The stop 2 ruling's print (Fable, 2026-11-29): fit check 5's count and list, over part 1a's 33 chats. Also how
    many adviser replies the folder holds at all, so a count of 0 is read against it."""
    replies = sum(len(adviser_replies(p)) for p in part_1a_logs(PART_1A))
    print(f"part 1a: adviser replies in the folder, of any kind: {replies}")
    return fit5((PART_1A,), "part 1a", "", part_1a_logs)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fit5", action="store_true")
    parser.add_argument("--part-1a", action="store_true")
    parser.add_argument("--prints", action="store_true")
    args = parser.parse_args()
    if args.fit5:
        fit5()
    if args.part_1a:
        part_1a()
    if args.prints:
        prints()


if __name__ == "__main__":
    main()
