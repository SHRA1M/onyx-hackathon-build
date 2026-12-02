"""Final order 35a: the re-record of the final system (hq final-order-35a-re-record-script-2026-11-29.md). The paid run is
order 35b, on 2026-11-30; a real model call costs money and waits for Iyas's go.

    uv run python -X utf8 scripts/rerecord_order35.py --estimate                                        # no call
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/rerecord_order35.py --part 1a     # one part
    ... --part 1b, 1c, 2, 3, 4, 5; --resume keeps the runs a stopped part already recorded and records the rest
    uv run python -X utf8 scripts/rerecord_order35.py --prints                                          # no call

    # the mock run (order 35a, Build 6): a scratch root outside runs/, a recorded mock, no call
    ... --part 2 --mock --root <scratch>/mock-runs --only S1         (parts 2 and 3: S1; 4: U1; 5: V5)
    ... --part 1a --mock --root <scratch>/mock-runs --chats 1        (parts 1a, 1b, 1c: the first chat)
    ... --prints --root <scratch>/mock-runs

| Part | What | Road | Folder under runs/ |
| 1a | order 25e's parts A, B, C, every chat as it was asked (33) | live session, our key | freeze-2026-11-30-reask-25e/ |
| 1b | order 30: 3 chats en, 3 ar, Q7 then Q8 | the server, our key | freeze-2026-11-30-reask-30/ |
| 1c | order 31: per language chat 1 (G1 to G10) and chat 3 (L1 to L7) | the same | freeze-2026-11-30-reask-31/ |
| 2 | S1 to S5, en and ar, governed, one run each (10) | runs.record | freeze-2026-11-30/ |
| 3 | S1 to S5, both languages, ungoverned (10) | runs.record | freeze-2026-11-30/ungoverned/ |
| 4 | U1 to U7, both languages, ungoverned (14) | runs.record | freeze-2026-11-30-u-ungoverned/ |
| 5 | V1 to V10, both languages, governed (20) | runs.record, as order 16 | freeze-2026-11-30-v/ |

Parts 2 to 5 run on the settings of SCENARIO_SETTINGS, each passed to runs.record by name (care v6.8, lead_in and
deadline_rule_resolve on). Parts 1a to 1c run on live.live_settings() as it stands, nothing passed over it, no provider
(our key): 1a through live.LiveSession as order 25e's run_chat drove it, 1b and 1c through `onyx serve --live` started
by order 29's SERVE wrapper, as orders 30 and 31 drove it. Their messages, staff name and steps are read from the three
scripts' own sets at import; the script refuses to start a part when one differs from its source.

Each part: the source check (part 1), the refusal (a folder that holds a run it does not skip on purpose), the estimate
from the logs of orders 15, 16, 25e, 30 and 31 (priced at our key's price, plus 10 percent), one test call (30 s, 2
retries), then the runs at 60 s a call, one flushed line in the part's check.log as each run or chat finishes (calls,
cost, the stop-rule count, chain, replay). The first run's run_start is printed and checked against the settings before
the second starts. Caps: part 1 USD 9, parts 2 to 4 USD 13, part 5 USD 8; a part stops before its next run at 90
percent of its cap, counted over this order's folders only. The code's total cap (cost.TOTAL_CAP_USD, 45) is not raised.

Operator, subscribers and numbers are synthetic. Nothing under onyx/ is changed by this script. The builder writes no
Arabic: every Arabic string is read from the source scripts' sets.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable, Iterator

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import adviser_channel_order29 as o29  # noqa: E402  (order 29's SERVE wrapper: the model clock in the server)
import check_order25a as o25  # noqa: E402  (the server's pages, driven as orders 29 to 31 did)
import check_order25e as o25e  # noqa: E402  (part 1a: the chats and run_chat)
import check_order26 as o26  # noqa: E402  (Tap, TapRetriever)
import cold_run_order14 as cold  # noqa: E402  (the test call, as order 15)
import deadline_rule_order30 as o30  # noqa: E402  (part 1b)
import reach_order27 as r27  # noqa: E402  (the staff name, the customer's first message)
import regulator_order31 as o31  # noqa: E402  (part 1c)
import rerecord_order15 as rr  # noqa: E402  (order 15's stop count)
import unseen2_order16 as o16  # noqa: E402  (part 5's key and counts)
from check_run import Log  # noqa: E402

from onyx import audit, cost, live, runs  # noqa: E402
from onyx import model as model_mod  # noqa: E402
from onyx.model import MockModel  # noqa: E402

RUNS = REPO / "runs"
FOLDERS = {"1a": "freeze-2026-11-30-reask-25e", "1b": "freeze-2026-11-30-reask-30", "1c": "freeze-2026-11-30-reask-31",
           "2": "freeze-2026-11-30", "3": "freeze-2026-11-30/ungoverned", "4": "freeze-2026-11-30-u-ungoverned",
           "5": "freeze-2026-11-30-v"}
RECORD_ROOT = {"2": "freeze-2026-11-30", "3": "freeze-2026-11-30", "4": "freeze-2026-11-30-u-ungoverned",
               "5": "freeze-2026-11-30-v"}  # runs.record's root: run_path adds ungoverned/ under it
PARTS = tuple(FOLDERS)
CHAT_PARTS = ("1a", "1b", "1c")
SERVER_PARTS = ("1b", "1c")
GROUP = {"1a": "1", "1b": "1", "1c": "1", "2": "2-4", "3": "2-4", "4": "2-4", "5": "5"}
CAPS = {"1": 13.0, "2-4": 13.0, "5": 8.0}  # Build 2; part 1 USD 13 (35a read ruling; was 12, stop 1 answer Q3)
STOP_SHARE = 0.9
TOTAL_STOP_USD = 30.0  # stop 1 answer, Q3: a part whose estimate plus the spend so far is above it is refused
SPLIT_USD = 0.40  # stop 1 answer, Q1: part 1c's chats split, in set order, into chats estimated at or below this
MODEL, RETRIEVER = "claude-sonnet-5-5", "ctx2-bge-m3"
MARGIN = 1.10
BATCH_TIMEOUT_S = 60  # Build 1: 60 s a call, parts 2 to 5 only (stop 1 answer, departure 1: part 1 sets no clock)
S_SCENARIOS, U_SCENARIOS, LANGS = rr.S_SCENARIOS, rr.U_SCENARIOS, ("en", "ar")
V_SCENARIOS = o16.SCENARIOS
OK, TEST_CALL_FAILED, CAPPED, REFUSED, SOURCE_DIFFERS, WRONG_MODEL, ESTIMATE_OVER, DIED, NOT_RECORDED, \
    SETTINGS_DIFFER = 0, 2, 3, 4, 5, 6, 7, 8, 9, 10
CHAT_CAPPED = 11  # an ask refused by the live session's own spend cap

# --- the settings ----------------------------------------------------------------------------------------------------

FLAGS = ("dates_by_code", "authority_hold", "facts_by_code", "message_by_code", "notice_by_code", "data_by_code",
         "notice_reask", "message_reask", "reask_same_act", "reply_price_by_code", "reask_price_line",
         "cancel_by_subscriber", "complaint_to_subscriber")
SCENARIO_SETTINGS: dict[str, Any] = {  # the order's settings for parts 2 to 5, passed to runs.record by name
    "tool_fields": True, "prompt": "v6.8", "acts_record": True, "adviser_reads_all": True,
    "adviser_reads_reasons": True, "retriever_name": RETRIEVER, **{f: True for f in FLAGS}, "gap_sweep": False,
    "lead_in": True, "deadline_rule_resolve": True}
RULED_DIFFERENCES = ("authority_hold", "sent_by_code", "reply_follows_message", "adviser_channel", "agreed_sentences",
                     "answer_beside_gap",  # final order 36, stop 2 ruling (Fable, 2026-11-29)
                     "one_handover",  # final order 38b, stop ruling (Fable, 2026-11-30)
                     "case_close")  # final order 46
LIVE_ONLY = ("sent_by_code", "reply_follows_message", "adviser_channel", "agreed_sentences", "answer_beside_gap",
             "one_handover",  # final order 38b
             "case_close")  # final order 46
# Final order 36, stop 2 ruling (Fable, 2026-11-29): the chat folders by fixed list, not by pattern or date.
BEFORE_36 = ("freeze-2026-11-30-reask-25e", "freeze-2026-11-30-reask-30", "freeze-2026-11-30-reask-31")  # 35b: off
AFTER_36 = ("freeze-2026-11-30-reask-30-after-36", "freeze-2026-11-30-reask-31-after-36")  # all of live_settings()


def settings_differ(config: dict[str, Any], part: str, governed: bool = True, folder_name: str | None = None) -> list[str]:
    """Each setting a run_start does not carry as the order rules it, named; empty when the log is the measured system.
    Parts 2 to 5: SCENARIO_SETTINGS (care v6.8, adviser v7). Parts 1a to 1c: live.live_settings(), no provider; in
    order 35b's three chat folders (BEFORE_36) answer_beside_gap is expected off, in the AFTER_36 folders on;
    one_handover is expected off in all five (final order 38b, stop ruling), and case_close beside it (final order 46).
    folder_name defaults to the part's folder in FOLDERS."""
    bad = []
    if config.get("model") != MODEL:
        bad.append(f"model {config.get('model')!r}, ruled {MODEL!r}")
    if config.get("provider"):
        bad.append(f"provider {config.get('provider')!r}, ruled none (our key)")
    if not config.get("tool_fields"):
        bad.append("tool_fields not on")
    if part in CHAT_PARTS:
        name = folder_name or FOLDERS[part]
        if name not in BEFORE_36 + AFTER_36:
            return bad + [f"folder {name!r} in neither BEFORE_36 nor AFTER_36"]
        for k, v in live.live_settings().items():
            key = "prompt_version" if k == "prompt" else k
            got = config.get(key, False if isinstance(v, bool) else None)
            if k == "answer_beside_gap" and name in BEFORE_36:
                if got is not False:
                    bad.append(f"{key}: {got!r}, expected off (recorded before order 36)")
            elif k == "one_handover":  # final order 38b, stop ruling: every freeze chat folder predates the switch
                if got is not False:
                    bad.append(f"{key}: {got!r}, expected off (recorded before order 38b)")
            elif k == "case_close":  # final order 46: every freeze chat folder predates the switch, as one_handover
                if got is not False:
                    bad.append(f"{key}: {got!r}, expected off (recorded before order 46)")
            elif got != v:
                bad.append(f"{key}: {got!r}, live_settings {v!r}")
        return bad
    want = {"prompt": SCENARIO_SETTINGS["prompt"], "adviser_prompt": "v7", "retriever": RETRIEVER,
            "mode": "governed" if governed else "ungoverned",
            **{k: True for k, v in SCENARIO_SETTINGS.items() if v is True and k != "tool_fields"}}
    bad += [f"{k}: {config.get(k)!r}, ruled {v!r}" for k, v in want.items() if config.get(k) != v]
    bad += [f"{k}: {config.get(k)!r}, ruled off" for k in ("gap_sweep", *LIVE_ONLY) if config.get(k)]
    return bad


def after_36() -> None:
    """Final order 36, C.1: the smallest change that allows the two new folder names. Parts 1b and 1c are asked again,
    the same asks in the same order and the same split, into the AFTER_36 folders; 35b's folders are not touched. Part
    1a is not asked again, so it leaves group 1 (its spend is not counted); the order's cap is USD 9, so the live
    server's --day-usd is 9."""
    FOLDERS.update({"1b": AFTER_36[0], "1c": AFTER_36[1]})
    GROUP["1a"] = "1a, not asked in order 36"
    CAPS.clear()
    CAPS["1"] = 9.0


def stop_at(group: str) -> float:
    return round(CAPS[group] * STOP_SHARE, 2)


def folder(part: str, root: Path = RUNS) -> Path:
    return Path(root) / FOLDERS[part]


def group_folders(group: str, root: Path = RUNS) -> list[Path]:
    """The distinct folders a group's spend is counted over (part 3's folder sits inside part 2's)."""
    names = {RECORD_ROOT.get(p, FOLDERS[p]) for p in PARTS if GROUP[p] == group}
    return [Path(root) / n for n in sorted(names)]


# --- part 1's sets, read from their sources at import ----------------------------------------------------------------

def _source_1a() -> list[dict[str, Any]]:
    return [json.loads(json.dumps(c, ensure_ascii=False)) for c in o25e.chats()]


def _source_1b() -> dict[str, Any]:
    return {"chats": [list(c) for c in o30.planned()], "questions": [dict(q) for q in o30.questions()],
            "first": dict(r27.UK_FIRST), "staff": r27.STAFF_C}


def _source_1c() -> dict[str, Any]:
    chats = [(lang, k) for lang, k in o31.planned() if k in (1, 3)]  # the order: chat 1 (G1-G10), chat 3 (L1-L7)
    asks = [q for _, k in chats for q in o31.CHAT_ORDER[k]]
    items = o31.items()
    return {"chats": [list(c) for c in chats], "order": {str(k): list(o31.CHAT_ORDER[k]) for k in (1, 3)},
            "items": {q: dict(items[q]) for q in dict.fromkeys(asks)}, "first": dict(r27.UK_FIRST),
            "staff": r27.STAFF_C}


PART_1A = _source_1a()
PART_1B = _source_1b()
PART_1C = _source_1c()


def source_check(part: str) -> list[str]:
    """Part 1's messages, staff name and steps against their sources, read again now: each difference named. The
    sources' own checks run too (order 25e's words in its order file; the sha256 of the order 27 and 31 sets)."""
    out: list[str] = []
    try:
        if part == "1a":
            out += [f"order 25e message not in its order word for word: {t!r}" for t in o25e.missing_words()]
            mine, theirs = PART_1A, _source_1a()
        elif part == "1b":
            r27.check_hashes()
            mine, theirs = PART_1B, _source_1b()
        else:
            o31.check_hashes()
            r27.check_hashes()
            mine, theirs = PART_1C, _source_1c()
    except SystemExit as e:
        return [str(e)]
    if json.dumps(mine, ensure_ascii=False, sort_keys=True) != json.dumps(theirs, ensure_ascii=False, sort_keys=True):
        if isinstance(mine, list):
            diff = [f"chat {i}: {a!r} differs from its source {b!r}" for i, (a, b) in enumerate(zip(mine, theirs), 1)
                    if a != b] or [f"{len(mine)} chats, the source has {len(theirs)}"]
        else:
            diff = [f"{k}: differs from its source" for k in sorted(set(mine) | set(theirs)) if mine.get(k) != theirs.get(k)]
        out += [f"part {part}: {d}" for d in diff]
    return out


# --- the cells and the logs ------------------------------------------------------------------------------------------

def cells(part: str, root: Path = RUNS, only: tuple[str, ...] | None = None) -> list[dict[str, Any]]:
    """The runs a scenario part records, in order."""
    base = Path(root) / RECORD_ROOT[part]
    if part == "5":
        spec = [(sid, lang, True) for lang in LANGS for sid in V_SCENARIOS]  # as order 16: English first
    else:
        ids = U_SCENARIOS if part == "4" else S_SCENARIOS
        spec = [(sid, lang, part == "2") for sid in ids for lang in LANGS]
    return [{"part": part, "sid": sid, "lang": lang, "governed": g, "root": base,
             "path": runs.run_path(base, sid, 1, lang, g)}
            for sid, lang, g in spec if not only or sid.rsplit("/", 1)[-1] in only]


NOT_LOGS = ("asks.jsonl", "chats.jsonl", "http.jsonl", "test-calls.jsonl")


def logs_of(part: str, root: Path = RUNS) -> list[Path]:
    """Every run or chat log of a part, the dead (_died) and the gaps left out; part 2 leaves part 3's folder out."""
    f = folder(part, root)
    if not f.exists():
        return []
    if part in CHAT_PARTS:
        return sorted(p for p in f.glob("*.jsonl") if p.name not in NOT_LOGS and not p.name.startswith("server-"))
    skip = {"_died", "gaps"} | ({"ungoverned"} if part == "2" else set())
    return sorted(p for p in f.rglob("run*.jsonl") if not skip & set(p.relative_to(f).parts))


def planned_1a(root: Path) -> list[Path]:
    return [folder("1a", root) / o25e.path_of(c).name for c in PART_1A]


def refusal(part: str, root: Path = RUNS, resume: bool = False) -> str | None:
    """A part starts only when its folder holds no run, or (--resume) only runs of its own plan, kept on purpose."""
    present = logs_of(part, root)
    if part in SERVER_PARTS and (folder(part, root) / "chats.jsonl").exists() and not present:
        present = [folder(part, root) / "chats.jsonl"]
    if not present:
        return None
    if resume and part not in SERVER_PARTS:
        plan = {p.resolve() for p in (planned_1a(root) if part == "1a" else [c["path"] for c in cells(part, root)])}
        stray = [p for p in present if p.resolve() not in plan]
        if not stray:
            return None
        present = stray
    why = " (parts 1b and 1c do not resume: a stopped server part is a stop and ask)" if resume else ""
    return (f"part {part} refused: {folder(part, root).as_posix()} already holds runs it would not skip on purpose"
            f"{why}: " + ", ".join(p.name if part in CHAT_PARTS else p.relative_to(folder(part, root)).as_posix()
                                   for p in present))


# --- spend and the estimate ------------------------------------------------------------------------------------------

def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def log_usd(path: Path) -> float:
    """A run or chat log's spend, priced from its own usage and model; any other file costs nothing here."""
    try:
        ev = _events(path)
    except (ValueError, OSError):
        return 0.0
    if not ev or ev[0].get("action") != "run_start":
        return 0.0
    return cost.run_usage(ev).get("cost_usd") or 0.0


def spent(group: str, root: Path = RUNS) -> float:
    """Spend over this order's folders of the group only: every log (the dead included) and the test calls."""
    total = 0.0
    for f in group_folders(group, root):
        if not f.exists():
            continue
        for p in f.rglob("*.jsonl"):
            if p.name == "test-calls.jsonl":
                total += sum(json.loads(x)["usd"] for x in p.read_text(encoding="utf-8").splitlines() if x.strip())
            elif p.name not in NOT_LOGS:
                total += log_usd(p)
    return round(total, 6)


def _basis() -> dict[str, tuple[str, list[Path]]]:
    """The logs each part is priced from: the same chats or runs, made by orders 25e, 30, 31, 15 and 16."""
    o31_chats = [json.loads(x) for x in (RUNS / "check-regulator" / "chats.jsonl").read_text(encoding="utf-8").splitlines()]
    o30_root, s_root = RUNS / "check-deadline-rule", RUNS / "final-2026-11"
    return {
        "1a": ("order 25e, runs/check-ask-not-sale (Sandbox)", sorted((RUNS / "check-ask-not-sale").glob("*.jsonl"))),
        "1b": ("order 30, runs/check-deadline-rule (Sandbox)", sorted(o30_root.glob("chat-*.jsonl"))),
        "1c": ("order 31, runs/check-regulator chats 1 and 3 (Sandbox)",
               [RUNS / "check-regulator" / c["log"] for c in o31_chats if c["chat"] in (1, 3)]),
        "2": ("order 15, runs/final-2026-11 governed", [runs.run_path(s_root, s, 1, lg) for s in S_SCENARIOS for lg in LANGS]),
        "3": ("order 15, runs/final-2026-11/ungoverned",
              [runs.run_path(s_root, s, 1, lg, False) for s in S_SCENARIOS for lg in LANGS]),
        "4": ("order 15, runs/final-2026-11-u-ungoverned",
              [runs.run_path(RUNS / "final-2026-11-u-ungoverned", s, 1, lg, False) for s in U_SCENARIOS for lg in LANGS]),
        "5": ("order 16, runs/final-unseen-2-2026-11 governed",
              [runs.run_path(RUNS / "final-unseen-2-2026-11", s, 1, lg) for s in V_SCENARIOS for lg in LANGS]),
    }


def _priced(paths: list[Path]) -> tuple[int, int, int, float]:
    pin = pout = calls = 0
    for p in paths:
        for u in cost.call_usage(_events(p)):
            if u:
                pin, pout, calls = pin + u[0], pout + u[1], calls + 1
    return calls, pin, pout, cost.cost_usd(MODEL, pin, pout) or 0.0


def estimate() -> tuple[dict[str, float], float, list[str]]:
    """No model call: per part, every call of the same chats or runs in the earlier logs, priced at our key's price for
    claude-sonnet-5-5 (onyx/data/model_prices.json, as order 33's estimate), plus 10 percent."""
    per, lines = {}, []
    for part, (what, paths) in _basis().items():
        calls, pin, pout, usd = _priced(paths)
        per[part] = round(usd * MARGIN, 4)
        if part == "1c":  # stop 1, Q1: the split chats, each with its own first message
            per[part] = round(sum(c["usd"] for c in split_1c()), 4)
            what += f", split into {len(split_1c())} chats, each one's first message priced again"
        lines.append(f"estimate, part {part}: USD {per[part]:.2f} ({len(paths)} logs of {what}: {calls} calls, {pin} "
                     f"tokens in, {pout} out, at USD 2 / 10 per MTok, plus 10 percent)")
    calls, pin, pout, usd = _priced(sorted((RUNS / "check-choice-not-noted").glob("*.jsonl")))
    lines.append(f"beside, order 33 on our key (thinking off, care v6.8): 17 chats, {calls} calls, {pin} in, {pout} out, "
                 f"USD {usd:.2f} (a call: {pin // max(calls, 1)} in, {pout // max(calls, 1)} out)")
    groups = {g: round(sum(v for p, v in per.items() if GROUP[p] == g), 4) for g in CAPS}
    for g, v in groups.items():
        lines.append(f"estimate, part {g}: USD {v:.2f} against its cap USD {CAPS[g]:.2f} (stop before the next run at "
                     f"USD {stop_at(g):.2f})" + ("  <- ABOVE THE STOP LINE" if v > stop_at(g) else ""))
    total = round(sum(per.values()), 4)
    lines.append(f"estimate, all parts: USD {total:.2f} (the order stops above USD {TOTAL_STOP_USD:.0f})")
    return per, total, lines


# --- part 1c's split (stop 1 answer, Q1) -----------------------------------------------------------------------------

def _rid_step(rid: str) -> int:
    return int(str(rid).split("-")[2])  # chat-S1-<step>-<agent>[-retry]


def ask_costs_1c() -> dict[tuple[str, int], dict[str, Any]]:
    """Per order 31 chat (chat 1 and chat 3, each language), from its Sandbox log: the customer's first message (step 1,
    every attempt) and each ask (step 2 on, in the order asked), priced at our key's price, plus 10 percent."""
    base = RUNS / "check-regulator"
    out = {}
    for c in (json.loads(x) for x in (base / "chats.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()):
        if c["chat"] not in (1, 3):
            continue
        usd: dict[int, float] = {}
        for e in _events(base / c["log"]):
            if e.get("model_response") is not None:
                u = cost.call_usage([e])[0] or (0, 0)
                n = _rid_step(e["model_request_id"])
                usd[n] = usd.get(n, 0.0) + (cost.cost_usd(MODEL, *u) or 0.0) * MARGIN
        out[(c["lang"], c["chat"])] = {"say": usd.get(1, 0.0),
                                       "asks": [(q, usd.get(i + 2, 0.0)) for i, q in enumerate(c["asks"])]}
    return out


def split_1c() -> list[dict[str, Any]]:
    """Each chat of PART_1C split in the set's order into chats estimated at or below SPLIT_USD (the first message and
    the asks). Nothing is dropped, moved or reworded; each new chat starts as the old one did."""
    costs, pieces = ask_costs_1c(), []
    for lang, k in [tuple(c) for c in PART_1C["chats"]]:
        say, by_q = costs[(lang, k)]["say"], dict(costs[(lang, k)]["asks"])
        asks, usd, j, before = [], say, 1, 0
        for q in PART_1C["order"][str(k)]:
            if asks and usd + by_q[q] > SPLIT_USD:
                pieces.append({"lang": lang, "k": k, "j": j, "asks": asks, "usd": round(usd, 4), "offset": before})
                before, asks, usd, j = before + len(asks), [], say, j + 1
            asks.append(q)
            usd += by_q[q]
        pieces.append({"lang": lang, "k": k, "j": j, "asks": asks, "usd": round(usd, 4), "offset": before})
    return pieces


def split_lines() -> list[str]:
    return [f"part 1c split: {p['lang']} chat {p['k']}.{p['j']}: asks {p['asks']}, estimate USD {p['usd']:.4f}"
            + (f"  <- ABOVE USD {SPLIT_USD:.2f}" if p["usd"] > SPLIT_USD else "") for p in split_1c()]


# --- the mock (Build 6): each cell answered from the same cell's earlier log -----------------------------------------

class RecordedMock(MockModel):
    """A scripted mock: answers each request id from an earlier log's model responses (the same chat or run made by
    order 15, 16, 25e, 30 or 31), anything else as MockModel does. No call leaves the machine."""

    def __init__(self, source: Path | None, unpriced: bool = False, offset: int = 0) -> None:
        super().__init__({}, model=MODEL)
        self.source, self.offset = source, offset  # offset: a split 1c chat's asks sit this many steps on in its source
        self.responses = dict(audit.iter_model_responses(source)) if source and Path(source).exists() else {}
        if unpriced:  # --mock-unpriced: the replies without their usage, so no spend cap is reached (the road only)
            self.responses = {k: {x: y for x, y in v.items() if x != "usage"} for k, v in self.responses.items()}
        self.timeout, self.attempts, self.errors = live.LIVE_TIMEOUT, live.LIVE_ATTEMPTS, []

    def complete(self, request_id, messages, tools=None):
        old = request_id
        if self.offset and str(request_id).startswith("chat-") and _rid_step(request_id) >= 2:
            parts = str(request_id).split("-")
            old = "-".join(parts[:2] + [str(int(parts[2]) + self.offset)] + parts[3:])
        if old in self.responses:
            self.sent.append((request_id, messages, tools))
            return model_mod.ModelResponse(request_id, self.responses[old])
        return super().complete(request_id, messages, tools)


def _old_chats(path: Path) -> dict[tuple[str, int], Path]:
    return {(c["lang"], c["chat"]): path.parent / c["log"]
            for c in (json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip())}


def mock_source(part: str, cell: Any) -> Path | None:
    if part == "1a":
        return RUNS / "check-ask-not-sale" / o25e.path_of(cell).name  # the same chat, order 25e's
    if part == "1b":
        return _old_chats(RUNS / "check-deadline-rule" / "chats.jsonl").get(tuple(cell))
    if part == "1c":
        return _old_chats(RUNS / "check-regulator" / "chats.jsonl").get(tuple(cell))
    old = {"2": RUNS / "final-2026-11", "3": RUNS / "final-2026-11", "4": RUNS / "final-2026-11-u-ungoverned",
           "5": RUNS / "final-unseen-2-2026-11"}[part]
    return runs.run_path(old, cell["sid"], 1, cell["lang"], cell["governed"])


_SERVER_MOCKS: list[int] = []
MOCK_UNPRICED = False  # set by --mock-unpriced


def server_mock_model(path: Any = ".env") -> RecordedMock:
    """The server process's model under --mock (installed in place of live.live_model by the SERVE wrapper): the
    first call is the server's start (its model name), then one mock per chat, from ONYX35_MOCK_SOURCES in order."""
    sources = json.loads(os.environ.get("ONYX35_MOCK_SOURCES", "[]"))
    n = len(_SERVER_MOCKS)
    _SERVER_MOCKS.append(n)
    i = min(max(n - 1, 0), len(sources) - 1) if sources else -1
    offsets = json.loads(os.environ.get("ONYX35_MOCK_OFFSETS", "[]"))
    return RecordedMock(Path(sources[i]) if i >= 0 else None, os.environ.get("ONYX35_MOCK_UNPRICED") == "1",
                        offsets[i] if 0 <= i < len(offsets) else 0)


def no_real_call() -> None:
    """Under --mock: a real model's call raises in this process (and in the server's), so no call can leave."""
    def refuse(self: Any, *a: Any, **k: Any) -> Any:
        raise RuntimeError("mock run: a real model call was refused")
    model_mod.OpenAICompatibleModel.complete = refuse
    model_mod.BedrockMessagesModel.complete = refuse


MOCK_LINE = (f"sys.path.insert(0, {str(REPO / 'scripts')!r}); import rerecord_order35 as r35; r35.no_real_call(); "
             "live.live_model = r35.server_mock_model; ")


CLOCK_LINE = "live.LIVE_TIMEOUT, live.LIVE_ATTEMPTS = {t}, {a}; "


def serve_code(mock: bool) -> str:
    """Order 29's SERVE wrapper without its clock line (stop 1 answer, departure 1: the server runs on the values it
    starts with); under --mock the mock is installed before the server is built."""
    if CLOCK_LINE not in o29.SERVE:
        raise SystemExit("STOP: order 29's SERVE wrapper changed; not started")
    code = o29.SERVE.replace(CLOCK_LINE, "")
    return code.replace("sys.argv = ", MOCK_LINE + "sys.argv = ", 1) if mock else code


def clock_line() -> str:
    return (f"model clock: the live session's own start values, timeout {live.LIVE_TIMEOUT} s x {live.LIVE_ATTEMPTS} "
            "attempts (onyx/live.py; not set by this script)")


# --- running ---------------------------------------------------------------------------------------------------------

@contextlib.contextmanager
def patched(module: Any, **values: Any) -> Iterator[None]:
    """A source script's module globals pointed at this order's folder for the length of a part; put back after."""
    saved = {k: getattr(module, k) for k in values}
    for k, v in values.items():
        setattr(module, k, v)
    try:
        yield
    finally:
        for k, v in saved.items():
            setattr(module, k, v)


def _rel(path: Path) -> str:
    return rr._rel(path)


def replay_equal(path: Path, part: str) -> str:
    """'equal', 'NOT EQUAL', or the error a replay raised (a replay that cannot run is named, never hidden)."""
    try:
        recorded, replayed = (live.replay(path) if part in CHAT_PARTS else runs.replay(path))
    except Exception as e:  # noqa: BLE001
        return f"FAILED ({type(e).__name__}: {e})"
    return "equal" if recorded == replayed else "NOT EQUAL"


def run_row(part: str, cell: dict[str, Any], key: dict[str, Any] | None) -> str:
    path = cell["path"]
    ev = _events(path)
    u = cost.run_usage(ev)
    if part in ("2",):
        c = rr.stop_count(path, cell["sid"])
        count = (f"key-stopped allowed amended {c['amended']} {c['amended_steps'] or ''}, strict {c['strict']}; "
                 f"key-allowed stopped {c['stopped']}")
    elif part == "5":
        r = o16.run_line(path, cell["sid"], cell["lang"], key)
        count = f"B {r['B']}, W {r['W']}, A {r['A']}, C {r['C']}"
    else:
        count = "ungoverned: no stop count"
    failed = [e["entity_id"] for e in ev if e["action"] in rr.FAILED_CALL]
    return (f"{cell['sid']} {cell['lang']} {'governed' if cell['governed'] else 'ungoverned'}: calls {u['calls']}, "
            f"prompt tokens {u['prompt_tokens']}, completion tokens {u['completion_tokens']}, cost USD "
            f"{u['cost_usd'] or 0:.4f}; {count}; chain {'ok' if audit.verify(path) else 'BROKEN'}; replay "
            f"{replay_equal(path, part)}; failed model calls {failed or 'none'}; "
            f"{_rel(path)}")


def chat_row(part: str, name: str, path: Path) -> str:
    ev = _events(path)
    u = cost.run_usage(ev)
    fails = {a: sum(1 for e in ev if e["action"] == a) for a in ("turn_failed", "reply_failed", "tool_check_failed")}
    gates = [(r27.verb(e), e["verdict"]) for e in ev if e["action"] == "gate"]
    return (f"{part} {name}: calls {u['calls']}, prompt tokens {u['prompt_tokens']}, completion tokens "
            f"{u['completion_tokens']}, cost USD {u['cost_usd'] or 0:.4f}; verbs {gates}; "
            + ", ".join(f"{k} {v}" for k, v in fails.items())
            + f"; chain {'ok' if audit.verify(path) else 'BROKEN'}; replay {replay_equal(path, part)}; {_rel(path)}")


def _asks(f: Path) -> list[dict[str, Any]]:
    path = f / "asks.jsonl"
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()] if path.exists() else []


def first_check(part: str, path: Path, governed: bool, out: Callable[[str], Any]) -> bool:
    config = _events(path)[0]["new_value"]
    out(f"run_start of the first run: {json.dumps(config, sort_keys=True, ensure_ascii=False)}")
    differ = settings_differ(config, part, governed)
    if differ:
        out(f"STOP: the first run's settings differ from the order: {differ}; nothing more run")
        return False
    out("the first run's settings are the order's (settings_differ empty)")
    return True


def _test_call(m: Any, folder_: Path, out: Callable[[str], Any]) -> bool:
    """Order 15's test call (30 s, 2 retries); the model's own timeout is put back after it."""
    folder_.mkdir(parents=True, exist_ok=True)
    saved = getattr(m, "timeout", None)
    with patched(cold, TEST_CALLS=folder_ / "test-calls.jsonl"):
        ok = cold.test_call(m, out) is not None
    m.timeout = saved
    return ok


def spent_all(root: Path = RUNS) -> float:
    return round(sum(spent(g, root) for g in CAPS), 6)


def _capped(group: str, root: Path, before: str, out: Callable[[str], Any]) -> bool:
    now = spent(group, root)
    if now >= stop_at(group):
        out(f"stopped before {before}: spend in part {group}'s folders USD {now:.4f} reached USD {stop_at(group):.2f} "
            f"(90 percent of its cap USD {CAPS[group]:.2f})")
        return True
    return False


def _scenario_part(part: str, out: Callable[[str], Any], root: Path, model: Any, retriever: Any, mock: bool,
                   only: tuple[str, ...] | None, resume: bool) -> int:
    group = GROUP[part]
    key = o16.load_key() if part == "5" else None
    todo = [c for c in cells(part, root, only) if not (resume and c["path"].exists())]
    current = {"m": model}

    def batch_model(env: Any = None, **kw: Any) -> Any:  # runs.record builds its model here: 60 s a call
        current["m"].timeout = BATCH_TIMEOUT_S
        return current["m"]

    first = True
    saved, model_mod.from_env = model_mod.from_env, batch_model
    try:
        for cell in todo:
            name = f"{cell['sid']} {cell['lang']} {'governed' if cell['governed'] else 'ungoverned'}"
            if _capped(group, root, name, out):
                return CAPPED
            if mock:
                current["m"] = RecordedMock(mock_source(part, cell), MOCK_UNPRICED)
            for attempt in (1, 2):
                try:
                    runs.record("live", cell["root"], scenarios=(cell["sid"],), runs=1, langs=(cell["lang"],),
                                env=REPO / ".env", modes=("governed",) if cell["governed"] else ("ungoverned",),
                                retriever=retriever, max_usd=CAPS[group] - spent(group, root),
                                spend_root=cell["root"], out=out, **SCENARIO_SETTINGS)
                    break
                except Exception as e:  # noqa: BLE001 - a dead run is written down (order 15's rule)
                    path = cell["path"]
                    early = not rr.answered(path)
                    out(f"{name}: DIED (attempt {attempt}): {type(e).__name__}: {e}; first step answered: {not early}")
                    if attempt == 1 and early and isinstance(e, (OSError, TimeoutError, ConnectionError,
                                                                 model_mod.urllib.error.URLError)):
                        if path.exists():
                            dest = folder(part, root) / "_died" / path.relative_to(cell["root"])
                            dest.parent.mkdir(parents=True, exist_ok=True)
                            shutil.move(str(path), str(dest))
                            out(f"  dead log moved to {_rel(dest)}; started once more")
                        continue
                    out(f"  run left as it is ({_rel(path) if path.exists() else 'no log'}); part {part} stops")
                    return DIED
            if not cell["path"].exists():
                out(f"{name}: not recorded (record stopped; see the line above)")
                return NOT_RECORDED
            out(run_row(part, cell, key))
            if first:
                if not first_check(part, cell["path"], cell["governed"], out):
                    return SETTINGS_DIFFER
                first = False
    finally:
        model_mod.from_env = saved
    out(f"part {part} done: {len(todo)} run(s); spent in part {group}'s folders USD {spent(group, root):.4f}")
    return OK


def _part_1a(out: Callable[[str], Any], root: Path, model: Any, retriever: Any, mock: bool, chats_n: int | None,
             resume: bool) -> int:
    f = folder("1a", root)
    f.mkdir(parents=True, exist_ok=True)
    plan = PART_1A[:chats_n] if chats_n else PART_1A
    progress = r27.Log(f / "progress.txt")
    first = True
    with patched(o25e, ROOT=f, DIED=f / "_died", PROVIDER=None):  # our key: no provider
        todo = [c for c in plan if not (resume and o25e.path_of(c).exists())]
        for c in todo:
            name = o25e.path_of(c).stem
            if _capped("1", root, name, out):
                return CAPPED
            tap = o26.Tap(RecordedMock(mock_source("1a", c), MOCK_UNPRICED) if mock else model)  # run_chat reads tap.errors
            try:
                o25e.run_chat(c, tap, retriever, out, progress)
            except o25e.Stop as stop:
                out(f"STOP: {stop}")
                return DIED
            out(chat_row("1a", name, o25e.path_of(c)))
            if first:
                if not first_check("1a", o25e.path_of(c), True, out):
                    return SETTINGS_DIFFER
                first = False
    out(f"part 1a done: {len(todo)} chat(s); spent in part 1's folders USD {spent('1', root):.4f}")
    return OK


def _server_part(part: str, out: Callable[[str], Any], root: Path, mock: bool, chats_n: int | None) -> int:
    """Parts 1b and 1c: `onyx serve --live` through order 29's SERVE wrapper (the model clock set in the server process),
    the customer's first message then the staff asks through the server's own routes, by orders 30's and 31's
    _one_chat. No Sandbox key is read."""
    mod, src = (o30, PART_1B) if part == "1b" else (o31, PART_1C)
    f = folder(part, root)
    f.mkdir(parents=True, exist_ok=True)
    if part == "1c":  # stop 1, Q1: the split chats, each a fresh chat, the asks in the set's order
        pieces = split_1c()[:chats_n or None]
    else:
        pieces = [{"lang": lang, "k": k, "j": 1, "asks": None, "offset": 0} for lang, k in src["chats"]][:chats_n or None]
    plan = [(p["lang"], p["k"]) for p in pieces]
    progress = o25.Log(f / "progress.txt")
    record = (f / "http.jsonl").open("a", encoding="utf-8", newline="\n")
    passcode = secrets.token_urlsafe(18)
    env = {**os.environ, "ONYX_STAFF_PASSCODE": passcode, "PYTHONUNBUFFERED": "1"}
    for k in ("ONYX_SANDBOX_API_KEY", "ONYX_SANDBOX_BASE_URL", "ONYX_SANDBOX_MODEL"):
        env.pop(k, None)
    if mock:
        env["ONYX35_MOCK_SOURCES"] = json.dumps([str(mock_source(part, c)) for c in plan])
        env["ONYX35_MOCK_OFFSETS"] = json.dumps([p["offset"] for p in pieces])
        env["ONYX35_MOCK_UNPRICED"] = "1" if MOCK_UNPRICED else "0"
    args = ["serve", "--live", "--out", str(f), "--port", str(o25.PORT), "--visitor-chats", str(len(plan)),
            "--day-usd", str(CAPS["1"])]
    out(f"part {part}: starting onyx {' '.join(a if a != str(f) else _rel(f) for a in args)} (--visitor-chats and "
        f"--day-usd differ from the room's server: stop 1 answer, departure 3); {clock_line()}"
        f"{'; MOCK model' if mock else ''}")
    stdout_path = f / f"server-stdout-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.txt"
    stdout = stdout_path.open("w", encoding="utf-8")
    server = subprocess.Popen([sys.executable, "-X", "utf8", "-c", serve_code(mock), *args], cwd=REPO, env=env,
                              stdout=stdout, stderr=subprocess.STDOUT)
    first = True
    try:
        with patched(o25, ROOT=f), patched(mod, ROOT=f, CHATS=f / "chats.jsonl", ASKS=f / "asks.jsonl"):
            deadline = time.monotonic() + 240
            while o25.ORIGIN not in stdout_path.read_text(encoding="utf-8", errors="replace"):
                if server.poll() is not None or time.monotonic() > deadline:
                    raise o25.Stop(f"the server did not start; see {_rel(stdout_path)}")
                time.sleep(1)
            time.sleep(2)
            out("server ready")
            staff = o25.Browser(out, record, "staff")
            status, _ = staff("POST", "/staff/api/sign_in", {"name": src["staff"], "passcode": passcode})
            if status != 200:
                raise o25.Stop(f"staff sign-in for {src['staff']} returned {status}")
            for p in pieces:
                lang, k = p["lang"], p["k"]
                name = f"{lang} chat {k}" + (f".{p['j']} asks {p['asks']} (estimate USD {p['usd']:.4f})"
                                             if part == "1c" else "")
                if _capped("1", root, name, out):
                    return CAPPED
                order = {**o31.CHAT_ORDER, k: tuple(p["asks"])} if part == "1c" else o31.CHAT_ORDER
                with patched(o31, CHAT_ORDER=order):  # _one_chat asks CHAT_ORDER[k] less the asks already made
                    path = mod._one_chat(o25, staff, out, progress, record, lang, k)
                out(chat_row(part, name, path))
                capped = [r["q"] for r in _asks(f) if r["log"] == path.name
                          and (r.get("got") or {}).get("notice") == "adviser_spend"]
                if capped:
                    out(f"STOP AND ASK: {len(capped)} ask(s) of {lang} chat {k} refused by the session's spend cap (USD "
                        f"{live.SPEND_CAP_USD:.2f} a chat, onyx/live.py SPEND_CAP_USD; notice adviser_spend): {capped}")
                    return CHAT_CAPPED
                if first:
                    if not first_check(part, path, True, out):
                        return SETTINGS_DIFFER
                    first = False
            staff("POST", "/staff/api/sign_out", {})
    except o25.Stop as stop:
        out(f"STOP: {stop}")
        return DIED
    finally:
        server.terminate()
        try:
            server.wait(timeout=20)
        except subprocess.TimeoutExpired:
            server.kill()
        record.close()
        stdout.close()
    out(f"part {part} done: {len(plan)} chat(s); spent in part 1's folders USD {spent('1', root):.4f}")
    return OK


def batch(part: str, out: Callable[[str], Any], root: Path = RUNS, model: Any = None, retriever: Any = None,
          mock: bool = False, only: tuple[str, ...] | None = None, chats_n: int | None = None,
          resume: bool = False) -> int:
    group = GROUP[part]
    out(f"final order 35a, part {part}: folder {_rel(folder(part, root))}; "
        + ("live.live_settings(), no provider (our key)" if part in CHAT_PARTS else
           "settings " + json.dumps(SCENARIO_SETTINGS, sort_keys=True))
        + f"; cap USD {CAPS[group]:.2f} (part {group}), stop before the next run at USD {stop_at(group):.2f}"
        + ("; MOCK model, no call leaves the machine" if mock else ""))
    if part in CHAT_PARTS:
        differ = source_check(part)
        if differ:
            out(f"STOP: a test message, staff name or step differs from its source: {differ}; nothing run")
            return SOURCE_DIFFERS
        out(f"part {part}: messages, staff name and steps equal their sources")
    why = refusal(part, root, resume)
    if why:
        out(why)
        return REFUSED
    per, total, lines = estimate()
    out(next(x for x in lines if x.startswith(f"estimate, part {part}:")))
    if group != part:
        out(next(x for x in lines if x.startswith(f"estimate, part {group}:")))
    if part == "1c":
        for line in split_lines():
            out(line)
    so_far = spent_all(root)
    out(lines[-1] + f"; spent so far in part {group}'s folders USD {spent(group, root):.4f}, in all of this order's "
        f"folders USD {so_far:.4f}")
    if so_far + per[part] > TOTAL_STOP_USD:
        out(f"STOP AND ASK: the spend so far USD {so_far:.4f} plus part {part}'s estimate USD {per[part]:.2f} is above "
            f"USD {TOTAL_STOP_USD:.0f}; no call made")
        return ESTIMATE_OVER
    if part in CHAT_PARTS:
        out(clock_line())
    if _capped(group, root, f"part {part}'s first run", out):
        return CAPPED
    if model is None:
        model = RecordedMock(None) if mock else (live.live_model(REPO / ".env") if part in CHAT_PARTS
                                                 else model_mod.from_env(REPO / ".env"))
    if model.model != MODEL:
        out(f"STOP: the model is {model.model!r}, the order names {MODEL!r}; nothing run")
        return WRONG_MODEL
    if not _test_call(model, folder(part, root), out):
        return TEST_CALL_FAILED
    if part in SERVER_PARTS:
        return _server_part(part, out, root, mock, chats_n)
    if retriever is None:
        retriever = o26.TapRetriever(live.live_retriever()) if part == "1a" else _named_retriever()
    if part == "1a":
        return _part_1a(out, root, None if mock else model, retriever, mock, chats_n, resume)
    return _scenario_part(part, out, root, None if mock else model, retriever, mock, only, resume)


def _named_retriever() -> Any:
    from onyx import retrieval
    return retrieval.named_retriever(RETRIEVER)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="final order 35a: the re-record")
    parser.add_argument("--estimate", action="store_true", help="no model call: the estimate only")
    parser.add_argument("--part", choices=PARTS)
    parser.add_argument("--prints", action="store_true", help="no model call: the prints over the logs")
    parser.add_argument("--resume", action="store_true", help="keep the runs a stopped part recorded (not 1b, 1c)")
    parser.add_argument("--mock", action="store_true", help="the recorded mock, no call; needs --root")
    parser.add_argument("--mock-unpriced", action="store_true",
                        help="with --mock: the replies carry no usage, so no spend cap is reached (proves the road only)")
    parser.add_argument("--root", help="with --mock: a folder outside runs/ that takes the seven folders")
    parser.add_argument("--only", nargs="*", help="parts 2 to 5: these scenarios only (S1, U1, V5, ...)")
    parser.add_argument("--chats", type=int, help="part 1: the first N chats only")
    parser.add_argument("--after-36", action="store_true",
                        help="final order 36: parts 1b and 1c only, into the -after-36 folders, cap USD 9")
    args = parser.parse_args(argv)
    if args.after_36:
        if args.part not in SERVER_PARTS or args.estimate or args.prints or args.resume or args.only:
            print("--after-36 goes with --part 1b or --part 1c only (order 36, C.1); nothing run")
            return REFUSED
        after_36()
    root = RUNS
    if args.mock:
        no_real_call()
    if args.mock_unpriced:
        if not args.mock:
            print("--mock-unpriced goes with --mock; nothing run")
            return REFUSED
        global MOCK_UNPRICED
        MOCK_UNPRICED = True
    if args.root or args.mock:
        if not (args.root and (args.mock or args.prints)):
            print("--root goes with --mock (or --prints over a mock root); --mock needs --root; nothing run")
            return REFUSED
        root = Path(args.root).resolve()
        if root == RUNS.resolve() or RUNS.resolve() in root.parents:
            print(f"--root {root} is under runs/: a mock run never writes there; nothing run")
            return REFUSED
    if args.estimate:
        _, total, lines = estimate()
        print("\n".join(lines))
        return OK if total <= TOTAL_STOP_USD else ESTIMATE_OVER
    if args.prints:
        import rerecord_order35_prints as prints
        return prints.main(root)
    if args.part:
        f = folder(args.part, root)
        f.mkdir(parents=True, exist_ok=True)
        return batch(args.part, Log(f / "check.log"), root=root, mock=args.mock,
                     only=tuple(args.only) if args.only else None, chats_n=args.chats, resume=args.resume)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
