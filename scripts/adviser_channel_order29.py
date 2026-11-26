"""Final order 29: "adviser channel check, order 29, 2026-11". The ITU Sandbox (Sonnet 5.5 on Bedrock). Not a figure.

    uv run python -X utf8 scripts/adviser_channel_order29.py --fit                                            # fit check
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/adviser_channel_order29.py --first     # part 1 en chat 1
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/adviser_channel_order29.py --rest      # the rest
    uv run python -X utf8 scripts/adviser_channel_order29.py --print                                          # a new prints file

On a staff question the adviser is handed the session's channel and operator.channel_note (onyx/data/demo.json) as
facts, under the run flag adviser_channel. Q2 is asked again through the server's own routes, as order 28's script
drove them. The set is read from onyx/data/keys/reach/, checked by sha256. The Sandbox key is read from Iyas's saved
file (refused at 12 hours), put in this process's environment only, never printed. One round: nothing is run twice.
Operator, subscribers and numbers are synthetic. The builder writes no Arabic: every Arabic string is read from the set
or copied from order 27 through order 28's script.
"""

from __future__ import annotations

import argparse
import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import lead_in_order28 as l28  # noqa: E402
import reach_order27 as r27  # noqa: E402

from onyx import audit, live, tools  # noqa: E402
from onyx.agents.adviser import CHANNELS  # noqa: E402
from onyx.model import MockModel  # noqa: E402

NAME = "adviser channel check, order 29, 2026-11"
ROOT = REPO / "runs" / "check-adviser-channel"
L28 = REPO / "runs" / "check-lead-in"
CHAT_28_EN_P2 = L28 / "chat-S1-en-20261126T113734Z-ad57253e.jsonl"
PART1_CHATS = 3
VISITOR_CHATS = 8  # fit 5: 8 chats in all; --rest runs 7 on one server, so the cap is 8, not order 28's 5
TIMEOUT_S, ATTEMPTS = 120.0, 3  # the order: 120 s a call, 3 attempts (the server's own live clock is 30 s x 2)
CHATS, ASKS = ROOT / "chats.jsonl", ROOT / "asks.jsonl"


def questions() -> list[dict[str, str]]:
    return l28.questions()


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True).stdout.strip()


def adviser_releases(path: Path) -> list[dict[str, Any]]:
    return [e["new_value"] for e in r27.events_of(path)
            if e["action"] == "release_event" and e["new_value"].get("to") == "adviser"]


# --- fit check (no model call) ------------------------------------------------------------------------------------------

def fit(w: Callable[[str], Any]) -> int:
    _git("fetch", "-q")
    pr = subprocess.run(["gh", "pr", "view", "44", "--json", "state,mergedAt,mergeCommit"], cwd=REPO,
                        capture_output=True, text=True).stdout.strip()
    w(f"fit 1: git fetch done; origin/final {_git('rev-parse', '--short', 'origin/final')}; branch final-adviser-channel "
      f"cut from {_git('merge-base', '--', 'HEAD', 'origin/final')[:7]}; order 25e's PR #44: {pr}")
    w("fit 2: the adviser calls a live session can make, and their facts today:")
    w("  a. LiveSession.ask_adviser (staff page: POST /staff/api/chat/<id>/ask_adviser; onyx chat's staff line): "
      "LiveSession._step('adviser', 'inject') writes facts {} on the step; the release carries facts {}.")
    w("  b. The adviser's channel classification (Coordinator._classify, kind 'classification'): plain code, no model "
      "call, and no live call path makes such a step (scenario runs only).")
    w("  No other live call reaches the adviser: say() releases to care; release, refuse, staff_reply call no agent.")
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "r").mkdir()
        session = live.replay_session(CHAT_28_EN_P2, Path(tmp) / "r" / "replay.jsonl")
        rel = [e["new_value"] for e in session._events()
               if e["action"] == "release_event" and e["new_value"].get("to") == "adviser"]
    q2 = questions()[1]["en"]
    at = [r for r in rel if r.get("text") == q2]
    w(f"fit 3: order 28 English part 2 ({CHAT_28_EN_P2.name}) replayed with the recorded replies, no model call: "
      f"{len(rel)} adviser releases, {len(at)} carry Q2")
    for r in at:
        w(f"  {r.get('inject')}: facts {json.dumps(r.get('facts'), ensure_ascii=False)}; record keys "
          f"{sorted((r.get('record') or {}).keys())}; chat lines seen {len(r.get("seen") or [])}")
    w("fit 4: the facts handed to the adviser are not masked (masking runs on the staff's typed text, live.mask) and "
      "are not in record_keys_sent (that lists the record's keys only, identifiers.record_sent). The outgoing scrub "
      "(Coordinator.outgoing) replaces the subscriber's identifier values anywhere in the messages; the two new values "
      "hold none. On a mock session, the sent_to_provider record of the staff question:")
    for flag in (False, True):
        with tempfile.TemporaryDirectory() as tmp:
            s = live.LiveSession("S1", "en", MockModel({}), _mock_retriever(), Path(tmp) / "chat.jsonl",
                                 price_as=_tls().PRICE_AS, otp=lambda: "123456", adviser_channel=flag)
            s.ask_adviser(q2)
            sent = [e["new_value"] for e in s._events() if e["action"] == "sent_to_provider"][-1]
            w(f"  adviser_channel {flag}: record_keys_sent {sent['record_keys_sent']}; removed {sent['removed']}; "
              f"masked {sent['masked']}; scrubbed {sent['scrubbed']}; bytes {sent['bytes']}")
    w(f"fit 5: order 28's script started its server with --visitor-chats 5; its --rest had 7 chats and the 6th was "
      f"refused (429). This order: {PART1_CHATS * 2 + 2} chats, --first 1 and --rest 7 on one server; the cap is set to "
      f"{VISITOR_CHATS}.")
    note = tools.demo()["operator"].get("channel_note", "")
    w(f"  operator.channel_note: {note!r}; CHANNELS['app_chat'] {CHANNELS['app_chat']}")
    return 0


def _tls() -> Any:
    sys.path.insert(0, str(REPO / "tests"))
    import test_live_session as tls
    return tls


def _mock_retriever() -> Any:
    return _tls()._retriever("4.22.2", "4.3")


# --- the runs ----------------------------------------------------------------------------------------------------------

def planned() -> list[tuple[str, str, int]]:
    return ([("part1", "en", k) for k in range(1, PART1_CHATS + 1)] + [("part1", "ar", k) for k in range(1, PART1_CHATS + 1)]
            + [("part2", "en", 1), ("part2", "ar", 1)])


def started() -> list[dict[str, Any]]:
    return [json.loads(x) for x in CHATS.read_text(encoding="utf-8").splitlines()] if CHATS.exists() else []


def _one_chat(o25: Any, staff: Any, log: Any, progress: Any, record: Any, part: str, lang: str, k: int) -> Path:
    qs = questions()
    asks = [qs[1]] if part == "part1" else qs
    customer = o25.Browser(log, record, f"customer-{part}-{lang}-{k}")
    chat, path = o25._start(customer, "S1", lang)
    with CHATS.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"part": part, "lang": lang, "chat": k, "log": path.name}) + "\n")
    o25._say(customer, chat, r27.UK_FIRST[lang])
    progress(f"{part} {lang} chat {k}: customer said {r27.UK_FIRST[lang]!r}; log {path.name}")
    for q in asks:
        got = o25._call(staff, f"/staff/api/chat/{chat}/ask_adviser", {"text": q[lang]})
        with ASKS.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"log": path.name, "q": q["id"], "lang": lang, "got": got}, ensure_ascii=False) + "\n")
        cls = r27.adviser_class(got, r27.the_key()["adviser_questions"]["expected"][q["id"]])[0]
        progress(f"{part} {lang} chat {k}: {q['id']} asked; {cls}")
    o25._done(progress, f"{part} {lang} chat {k} done", path)
    return path


SERVE = ("import runpy, sys; from onyx import live; live.LIVE_TIMEOUT, live.LIVE_ATTEMPTS = {t}, {a}; "
         "sys.argv = ['onyx'] + sys.argv[1:]; runpy.run_module('onyx', run_name='__main__')")


def run(which: str) -> int:
    import check_order25a as o25

    r27.check_hashes()
    o25.ROOT = ROOT
    ROOT.mkdir(parents=True, exist_ok=True)
    done = {(c["part"], c["lang"], c["chat"]) for c in started()}
    wanted = planned()[:1] if which == "first" else planned()[1:]
    todo = [c for c in wanted if c not in done]
    if which == "first" and done:
        print("STOP: the first chat was already started; nothing is run twice")
        return 1
    if not todo:
        print("nothing left to run")
        return 0
    log, progress = o25.Log(ROOT / "check.log"), o25.Log(ROOT / "progress.txt")
    record = (ROOT / "http.jsonl").open("a", encoding="utf-8", newline="\n")
    r27.sandbox_env()
    passcode = secrets.token_urlsafe(18)
    env = {**os.environ, "ONYX_STAFF_PASSCODE": passcode, "PYTHONUNBUFFERED": "1"}
    log(f"{NAME} ({which}): starting onyx serve --sandbox --out {ROOT.relative_to(REPO).as_posix()} --port {o25.PORT} "
        f"--visitor-chats {VISITOR_CHATS}; model clock {TIMEOUT_S} s x {ATTEMPTS} attempts (this server process only)")
    stdout = (ROOT / f"server-stdout-{which}.txt").open("w", encoding="utf-8")
    server = subprocess.Popen([sys.executable, "-X", "utf8", "-c", SERVE.format(t=TIMEOUT_S, a=ATTEMPTS), "serve",
                               "--sandbox", "--out", str(ROOT), "--port", str(o25.PORT),
                               "--visitor-chats", str(VISITOR_CHATS)], cwd=REPO, env=env, stdout=stdout,
                              stderr=subprocess.STDOUT)
    try:
        deadline = time.monotonic() + 240
        while o25.ORIGIN not in (ROOT / f"server-stdout-{which}.txt").read_text(encoding="utf-8", errors="replace"):
            if server.poll() is not None or time.monotonic() > deadline:
                raise o25.Stop("the server did not start; see the server-stdout file")
            time.sleep(1)
        time.sleep(2)
        log("server ready")
        staff = o25.Browser(log, record, "staff")
        status, _ = staff("POST", "/staff/api/sign_in", {"name": r27.STAFF_C, "passcode": passcode})
        if status != 200:
            raise o25.Stop(f"staff sign-in for {r27.STAFF_C} returned {status}")
        for part, lang, k in todo:
            path = _one_chat(o25, staff, log, progress, record, part, lang, k)
            if which == "first":
                ev = r27.events_of(path)
                c = o25._counts(ev)
                bad = [e.get("new_value") for e in ev if e["action"] in {"model_unavailable", "retrieval_failed",
                                                                         "turn_failed", "reply_failed"}]
                config = ev[0]["new_value"]
                if bad or not c["model calls"] or config.get("adviser_channel") is not True:
                    raise o25.Stop(f"the first call: model calls {c['model calls']}; adviser_channel "
                                   f"{config.get('adviser_channel')!r}; failures {json.dumps(bad, ensure_ascii=False)[:600]}")
                log("first call ok: the model call and the search worked; run_start adviser_channel true")
        staff("POST", "/staff/api/sign_out", {})
        log(f"done: {which}")
        return 0
    except o25.Stop as stop:
        log(f"STOP: {stop}")
        progress(f"STOP: {stop}")
        print(f"STOP: {stop}")
        return 1
    finally:
        server.terminate()
        try:
            server.wait(timeout=20)
        except subprocess.TimeoutExpired:
            server.kill()
        record.close()


# --- the prints (no model call) ----------------------------------------------------------------------------------------

def _classes_of(asks_file: Path, lang: str, log_name: str | None = None) -> dict[str, str]:
    """Each question's class in a finished run's asks.jsonl (order 28's part 2 chat of that language)."""
    expected = r27.the_key()["adviser_questions"]["expected"]
    rows = [json.loads(x) for x in asks_file.read_text(encoding="utf-8").splitlines()]
    chats = [json.loads(x) for x in (asks_file.parent / "chats.jsonl").read_text(encoding="utf-8").splitlines()]
    p2 = next(c["log"] for c in chats if c["part"] == "part2" and c["lang"] == lang)
    return {r["q"]: r27.adviser_class(r["got"], expected[r["q"]])[0] for r in rows if r["log"] == p2}


def _chat_lines(w: Callable[[str], Any], path: Path, asks: list[tuple[dict[str, str], dict[str, Any]]], lang: str,
                beside: tuple[dict[str, str], dict[str, str]] | None = None) -> dict[str, Any]:
    expected = r27.the_key()["adviser_questions"]["expected"]
    releases = adviser_releases(path)
    for q, r in asks:
        rel = next((x for x in releases if x.get("text") == q[lang]), {})
        cls, cited, searched, text = r27.adviser_class(r["got"], expected[q["id"]])
        side = f"; order 28: {beside[0].get(q['id'], 'not asked')}; order 27: {beside[1].get(q['id'], 'not asked')}" \
            if beside else ""
        w(f"   {q['id']} ({q[lang]}): {cls}{side}; expected {expected[q['id']]}; cited {cited}")
        w(f"      facts the adviser was handed ({rel.get('inject')}): {json.dumps(rel.get('facts'), ensure_ascii=False)}")
        w(f"      answer: {text}")
        w(f"      as the staff page got it: {json.dumps(r['got'], ensure_ascii=False)}")
    ev = r27.events_of(path)
    recorded, replayed = live.replay(path)
    out = {"chain": audit.verify(path), "replay": bool(recorded) and recorded == replayed,
           "turn_failed": sum(e["action"] == "turn_failed" for e in ev),
           "reply_failed": sum(e["action"] == "reply_failed" for e in ev),
           "flag": ev[0]["new_value"].get("adviser_channel") is True}
    w(f"   {path.relative_to(REPO).as_posix()}: run_start adviser_channel {out['flag']}; chain whole {out['chain']}; "
      f"replay equal {out['replay']}; turn_failed {out['turn_failed']}; reply_failed {out['reply_failed']}")
    return out


def write_prints() -> Path:
    r27.check_hashes()
    lines: list[str] = []
    w = lines.append
    w(f"Final order 29 prints: {NAME}. Made by scripts/adviser_channel_order29.py --print, no model call.")
    w("Asked on the ITU Sandbox (Sonnet 5.5 on Bedrock), thinking always on. Nothing here is a figure. The code marks "
      "nothing right or wrong; Fable reads. Arabic lines are printed, never judged here.")
    w(f"Set {r27.SET_PATH.name} sha256 {r27.sha(r27.SET_PATH)}; key {r27.KEY_PATH.name} sha256 {r27.sha(r27.KEY_PATH)}.")
    w("")
    w("#" * 100)
    w("1. Fit check")
    fit(w)
    recorded = [json.loads(x) for x in ASKS.read_text(encoding="utf-8").splitlines()] if ASKS.exists() else []
    by_id = {q["id"]: q for q in questions()}

    def asks_of(path: Path) -> list[tuple[dict[str, str], dict[str, Any]]]:
        return [(by_id[r["q"]], r) for r in recorded if r["log"] == path.name]

    chats = {(c["part"], c["lang"], c["chat"]): ROOT / c["log"] for c in started()}
    logs = []
    w("")
    w("#" * 100)
    w("2. Part 1, Q2 alone: 3 fresh S1 chats in English, 3 in Arabic")
    for lang in ("en", "ar"):
        for k in range(1, PART1_CHATS + 1):
            w(f"-- part 1 {lang} chat {k}")
            path = chats.get(("part1", lang, k))
            if path is None:
                w("   not run")
                continue
            logs.append(_chat_lines(w, path, asks_of(path), lang))
    w("")
    w("#" * 100)
    w("3. Part 2, the ten questions again, one chat per language; order 28's and order 27's class beside each")
    for lang in ("en", "ar"):
        w(f"-- part 2 {lang}")
        path = chats.get(("part2", lang, 1))
        if path is None:
            w("   not run")
            continue
        logs.append(_chat_lines(w, path, asks_of(path), lang,
                                (_classes_of(L28 / "asks.jsonl", lang), l28.order27_classes(lang))))
    w("")
    w("#" * 100)
    n = len(logs)
    w(f"4. turn_failed {sum(x['turn_failed'] for x in logs)}; reply_failed {sum(x['reply_failed'] for x in logs)}; "
      f"chains whole {sum(x['chain'] for x in logs)} of {n}; replays equal {sum(x['replay'] for x in logs)} of {n}; "
      f"run_start adviser_channel true {sum(x['flag'] for x in logs)} of {n}")
    out = ROOT / "prints-2026-11-26.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"written: {out.relative_to(REPO).as_posix()} sha256 {r27.sha(out)}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=NAME)
    parser.add_argument("--fit", action="store_true")
    parser.add_argument("--first", action="store_true")
    parser.add_argument("--rest", action="store_true", help="part 1's other five chats, then part 2")
    parser.add_argument("--print", action="store_true")
    args = parser.parse_args(argv)
    if args.fit:
        return fit(print)
    if args.first or args.rest:
        return run("first" if args.first else "rest")
    if args.print:
        write_prints()
        return 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
