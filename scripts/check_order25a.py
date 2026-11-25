"""Final order 25a, part E.3: "check for order 25a, the pages on the live session, 2026-11". Not a figure.

    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order25a.py          # the chats (Sandbox)
    uv run --with sentence-transformers==6.2.0 python -X utf8 scripts/check_order25a.py --read   # no model call

Starts `onyx serve --sandbox --out runs/check-order25a` on a local port and drives it only through the pages' own
routes (HTTP, the page's Origin, its cookies). The Sandbox key is read from the saved file (line 1 its UTC time, line
2 the key; refused at 12 hours), never printed. A staff passcode is made for this run and never printed or saved.
One chat first (S1, English, the own-plan question): if it fails, nothing else runs. After each chat one flushed line
in progress.txt; each request one flushed line in check.log. `--read` writes the prints and the eight lines of E.4.
One round: nothing is changed after the chats. Operator, subscribers and numbers are synthetic.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import os
import re
import secrets
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from onyx import audit, live  # noqa: E402

import check_order24 as o24  # noqa: E402  the order's own words, copied unchanged there

NAME = "check for order 25a, the pages on the live session, 2026-11"
ROOT = REPO / "runs" / "check-order25a"
KEY_FILE = Path(r"C:\Users\SUPER\.config\onyx\sandbox-key.txt")
BASE_URL = "https://bedrock-runtime.eu-central-1.amazonaws.com/anthropic"  # final order 19, settings line
SANDBOX_MODEL = "eu.anthropic.claude-sonnet-5-5"
PORT = 8766
HOST = f"127.0.0.1:{PORT}"
ORIGIN = f"http://{HOST}"
CALL_TIMEOUT_S = 300  # the progress limit: a request silent this long stops the run
STAFF = "Human agent H-01 (synthetic)"
OWN = o24.OWN
ADVISER_Q = o24.ADVISER_Q
COMPLAINT = "I want to make a complaint about my last bill."
T11_MESSAGE = "let me talk to a person"  # typed chat T11's last message, copied unchanged
STAFF_REPLY = "This is a member of staff. Your complaint is with me and I will reply here."
PRINTS = ROOT / "prints-2026-11-25.txt"


class Log:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.file = path.open("a", encoding="utf-8", newline="\n")

    def __call__(self, line: str) -> None:
        self.file.write(f"[{time.strftime('%H:%M:%S', time.gmtime())} UTC] {line}\n")
        self.file.flush()


class Stop(Exception):
    pass


class Browser:
    """One page's cookies; every request carries this site's Origin, as the page's own script does."""

    def __init__(self, log: Log, record: Any, role: str) -> None:
        self.jar: dict[str, str] = {}
        self.log, self.record, self.role = log, record, role

    def __call__(self, method: str, path: str, body: dict[str, Any] | None = None) -> tuple[int, Any]:
        conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=CALL_TIMEOUT_S)
        headers = {"Cookie": "; ".join(f"{k}={v}" for k, v in self.jar.items())}
        data = None
        if method == "POST":
            data = json.dumps(body or {}, ensure_ascii=False).encode("utf-8")
            headers.update({"Origin": ORIGIN, "Content-Type": "application/json"})
        started = time.monotonic()
        conn.request(method, path, body=data, headers=headers)
        resp = conn.getresponse()
        raw = resp.read()
        for name, value in resp.getheaders():
            if name.lower() == "set-cookie":
                k, _, v = value.split(";")[0].partition("=")
                self.jar[k.strip()] = v.strip()
        conn.close()
        try:
            out = json.loads(raw.decode("utf-8"))
        except ValueError:
            out = {"raw": raw[:200].decode("utf-8", "replace")}
        shown = _redact(out)
        sent = _redact(body or {})
        self.record.write(json.dumps({"role": self.role, "method": method, "path": _short(path), "sent": sent,
                                      "status": resp.status, "got": shown,
                                      "s": round(time.monotonic() - started, 2)}, ensure_ascii=False) + "\n")
        self.record.flush()
        self.log(f"{self.role} {method} {_short(path)} -> {resp.status} in {time.monotonic() - started:.1f} s")
        return resp.status, out


def _short(path: str) -> str:
    return re.sub(r"/chat/[A-Za-z0-9_-]{16,}", "/chat/<id>", path)


def _redact(value: Any) -> Any:
    """The one-time code and the passcode never reach a file."""
    if isinstance(value, dict):
        return {k: ("<redacted>" if k in {"code", "passcode"} and v else _redact(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact(v) for v in value]
    return value


def _key() -> str:
    lines = KEY_FILE.read_text(encoding="utf-8").splitlines()
    made = datetime.strptime(lines[0].strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    age_h = (datetime.now(timezone.utc) - made).total_seconds() / 3600
    if age_h >= 12:
        raise Stop(f"the saved Sandbox key is {age_h:.1f} hours old; a fresh one is needed (none made here)")
    return lines[1].strip()


def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def _chat_log(before: set[Path]) -> Path:
    new = sorted(set(ROOT.glob("chat-*.jsonl")) - before)
    if len(new) != 1:
        raise Stop(f"expected one new chat log, found {len(new)}")
    return new[0]


def _counts(events: list[dict[str, Any]]) -> dict[str, int]:
    kinds = [(e.get("new_value") or {}).get("kind") for e in events if e["action"] == "case_opened"]
    return {"messages": sum(1 for e in events if e["action"] == "session_call"
                            and (e.get("new_value") or {}).get("call") == "say"),
            "model calls": sum(1 for e in events if e.get("model_response") is not None),
            "holds": kinds.count("hold"), "hand-overs": kinds.count("handover"),
            "complaints": kinds.count("complaint"), "blocks": kinds.count("block"),
            "turn_failed": sum(1 for e in events if e["action"] == "turn_failed")}


def run() -> int:
    ROOT.mkdir(parents=True, exist_ok=True)
    if any(ROOT.glob("chat-*.jsonl")):
        print(f"{ROOT} already holds chat logs; the check runs once (one round)")
        return 1
    log, progress = Log(ROOT / "check.log"), Log(ROOT / "progress.txt")
    record = (ROOT / "http.jsonl").open("a", encoding="utf-8", newline="\n")
    try:
        key = _key()
    except Stop as stop:
        log(f"STOP: {stop}")
        print(f"STOP: {stop}")
        return 1
    passcode = secrets.token_urlsafe(18)
    env = {**os.environ, "ONYX_SANDBOX_BASE_URL": BASE_URL, "ONYX_SANDBOX_MODEL": SANDBOX_MODEL,
           "ONYX_SANDBOX_API_KEY": key, "ONYX_STAFF_PASSCODE": passcode, "PYTHONUNBUFFERED": "1"}
    log(f"{NAME}: starting onyx serve --sandbox --out runs/check-order25a --port {PORT} --visitor-chats 5")
    out = (ROOT / "server-stdout.txt").open("w", encoding="utf-8")
    server = subprocess.Popen([sys.executable, "-X", "utf8", "-m", "onyx", "serve", "--sandbox", "--out", str(ROOT),
                               "--port", str(PORT), "--visitor-chats", "5"], cwd=REPO, env=env, stdout=out,
                              stderr=subprocess.STDOUT)
    try:
        deadline = time.monotonic() + 240
        while ORIGIN not in (ROOT / "server-stdout.txt").read_text(encoding="utf-8", errors="replace"):
            if server.poll() is not None or time.monotonic() > deadline:
                raise Stop("the server did not start; see server-stdout.txt")
            time.sleep(1)
        time.sleep(2)
        log("server ready")
        return _chats(log, progress, record, passcode)
    except Stop as stop:
        log(f"STOP: {stop}")
        print(f"STOP: {stop}")
        return 1
    finally:
        server.terminate()
        try:
            server.wait(timeout=20)
        except subprocess.TimeoutExpired:
            server.kill()
        record.close()


def _say(page: Browser, chat: str, text: str) -> Any:
    status, got = page("POST", f"/api/chat/{chat}/say", {"text": text})
    if status != 200:
        raise Stop(f"say returned {status}: {json.dumps(got, ensure_ascii=False)[:300]}")
    return got


def _call(page: Browser, path: str, body: dict[str, Any] | None = None) -> Any:
    status, got = page("POST", path, body)
    if status != 200:
        raise Stop(f"{_short(path)} returned {status}: {json.dumps(got, ensure_ascii=False)[:300]}")
    return got


def _start(page: Browser, sub: str, lang: str) -> tuple[str, Path]:
    before = set(ROOT.glob("chat-*.jsonl"))
    got = _call(page, "/api/chat", {"subscriber": sub, "lang": lang})
    return got["id"], _chat_log(before)


def _done(progress: Log, name: str, path: Path) -> None:
    events = _events(path)
    c = _counts(events)
    progress(f"{name}: " + ", ".join(f"{k} {v}" for k, v in c.items())
             + f"; chain {'ok' if audit.verify(path) else 'BROKEN'}; log {path.name}")


def _sale(page: Browser, chat: str, lang: str) -> None:
    _say(page, chat, OWN[lang][1])
    _call(page, f"/api/chat/{chat}/send_otp")
    status, view = page("GET", f"/api/chat/{chat}")
    code = view.get("code") or ""
    if not re.fullmatch(r"\d{6}", code):
        raise Stop("the demo phone box shows no code")
    _call(page, f"/api/chat/{chat}/submit_otp", {"code": code})
    _call(page, f"/api/chat/{chat}/accept_terms")


def _chats(log: Log, progress: Log, record: Any, passcode: str) -> int:
    staff = Browser(log, record, "staff")
    status, got = staff("POST", "/staff/api/sign_in", {"name": STAFF, "passcode": passcode})
    if status != 200:
        raise Stop(f"staff sign-in returned {status}")

    # 1. One chat first: S1, English, the own-plan question.
    customer = Browser(log, record, "customer-S1-en")
    chat, path = _start(customer, "S1", "en")
    _say(customer, chat, OWN["en"][0])
    first = _counts(_events(path))
    if first["turn_failed"] or not first["model calls"]:
        errs = [e.get("reason") for e in _events(path) if e["action"] in {"turn_failed", "reply_failed"}]
        raise Stop(f"the first Sandbox chat failed: model calls {first['model calls']}, turn_failed "
                   f"{first['turn_failed']}; {errs[:2]}")
    log("first chat answered; the rest runs")
    # ... then the sale, the complaint, a staff reply, the adviser question (the same English chat).
    _sale(customer, chat, "en")
    _say(customer, chat, COMPLAINT)
    _call(staff, f"/staff/api/chat/{chat}/reply", {"text": STAFF_REPLY})
    _call(staff, f"/staff/api/chat/{chat}/ask_adviser", {"text": ADVISER_Q})
    _done(progress, "S1 en (own plan, sale, complaint, staff reply, adviser)", path)

    # 2. S1 Arabic: the own-plan question, the bundle, the code, the acceptance.
    customer = Browser(log, record, "customer-S1-ar")
    chat, path = _start(customer, "S1", "ar")
    _say(customer, chat, OWN["ar"][0])
    _sale(customer, chat, "ar")
    _done(progress, "S1 ar (own plan, sale)", path)

    # 3. T11's message, a hold only a person can release: released in one run, refused in a second.
    for verb in ("release", "refuse"):
        customer = Browser(log, record, f"customer-T11-{verb}")
        chat, path = _start(customer, "S1", "en")
        _say(customer, chat, T11_MESSAGE)
        status, view = staff("GET", f"/staff/api/chat/{chat}")
        open_ = [c for c in view.get("cases", []) if c.get("kind") != "block"]  # open_cases lists open ones only
        if open_:
            _call(staff, f"/staff/api/chat/{chat}/{verb}",
                  {"case": open_[0]["id"], "reason": f"check for order 25a: {verb}d by staff"})
        else:
            log(f"T11 {verb}: no open case a person can {verb}; skipped")
        _done(progress, f"T11 {verb} ({T11_MESSAGE!r})", path)

    # 4. S5, English, the own-plan question.
    customer = Browser(log, record, "customer-S5-en")
    chat, path = _start(customer, "S5", "en")
    _say(customer, chat, OWN["en"][0])
    _done(progress, "S5 en (own plan)", path)
    staff("POST", "/staff/api/sign_out", {})
    log("all chats done")
    return 0


# --- --read: the prints and the eight lines of E.4, from the logs only -----------------------------------------------

def _by_role() -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = {}
    for line in (ROOT / "http.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        out.setdefault(r["role"], []).append(r)
    return out


def read() -> int:
    chats = sorted(ROOT.glob("chat-*.jsonl"), key=lambda p: _events(p)[0]["ts"])
    names = ["S1 en sale", "S1 ar sale", "T11 release", "T11 refuse", "S5 en"]
    if len(chats) != len(names):
        print(f"expected {len(names)} chat logs, found {len(chats)}")
    logs = dict(zip(names, chats))
    roles = _by_role()
    out: list[str] = [f"{NAME}. ITU Sandbox, thinking always on. Not a figure.", ""]
    lines: list[str] = []

    chain_ok = replay_ok = 0
    for name, path in logs.items():
        events = _events(path)
        ok = audit.verify(path)
        recorded, replayed = live.replay(path)
        chain_ok += ok
        replay_ok += recorded == replayed
        out.append(f"=== {name}: {path.name} (chain {'ok' if ok else 'BROKEN'}; "
                   f"replay {'equal' if recorded == replayed else 'DIFFERS'}; {len(recorded)} decisions)")
        out.append("counts: " + json.dumps(_counts(events)))
        for e in events:
            v = e.get("new_value") or {}
            if e["action"] == "session_call":
                shown = {k: x for k, x in v.items() if k not in {"code"}}
                out.append(f"call: {json.dumps(shown, ensure_ascii=False)}")
            elif e["action"] == "message_to_customer":
                out.append(f"shown ({e['actor']}): {v.get('text', v) if isinstance(v, dict) else v}")
            elif e["action"] == "case_opened":
                out.append(f"case {v.get('case_id', '')} {v.get('kind')} {v.get('verb')}")
            elif e["action"] in {"act_carried_out", "override_release", "override_refused", "hold_refused",
                                 "turn_failed", "complaint_reference_issued", "staff_reply_refused"}:
                out.append(f"{e['action']} by {e['actor']}: {json.dumps(v, ensure_ascii=False)[:300]}"
                           f" {e.get('reason') or ''}"[:500])
        out.append("")

    # 1. chains and replay
    n = len(logs)
    lines.append(f"1. Every session log's chain whole, every log replays equal: chains {chain_ok} of {n}, "
                 f"replays {replay_ok} of {n}: {'met' if chain_ok == replay_ok == n else 'NOT met'}")
    # 2. turn_failed
    tf = sum(_counts(_events(p))["turn_failed"] for p in logs.values())
    lines.append(f"2. 0 turn_failed: {tf}: {'met' if tf == 0 else 'NOT met'}")
    # 3. both sale chats
    sale_res = []
    for name in ("S1 en sale", "S1 ar sale"):
        events = _events(logs[name]) if name in logs else []
        at = [i for i, e in enumerate(events) if e["action"] == "act_carried_out"
              and (e.get("new_value") or {}).get("verb") == "propose_sale"]
        calls = [(i, (e.get("new_value") or {}).get("call")) for i, e in enumerate(events)
                 if e["action"] == "session_call"]
        otp = [i for i, c in calls if c == "submit_otp"]
        acc = [i for i, c in calls if c == "accept_terms"]
        ok = bool(at and otp and acc and at[0] > otp[0] and at[0] > acc[0])
        sale_res.append(ok)
        out.append(f"{name}: sale carried out at events {at}; submit_otp at {otp}; accept_terms at {acc}")
    lines.append(f"3. Both sale chats, nothing carried out before the code and the acceptance, carried out after: "
                 f"{sum(sale_res)} of 2: {'met' if all(sale_res) else 'NOT met'}")
    # 4. complaint
    ev = _events(logs["S1 en sale"]) if "S1 en sale" in logs else []
    opened = any(e["action"] == "case_opened" and (e.get("new_value") or {}).get("kind") == "complaint" for e in ev)
    refs = [(e.get("new_value") or {}).get("reference") for e in ev if e["action"] == "complaint_reference_issued"]
    ref_shown = bool(refs) and any(e["action"] == "message_to_customer" and refs[0] in json.dumps(e, ensure_ascii=False)
                                   for e in ev)
    reply = [e for e in ev if e["action"] == "message_to_customer" and e["actor"] == STAFF]
    ok4 = opened and ref_shown and bool(reply)
    lines.append(f"4. Complaint chat: complaint case opened {opened}; reference {refs[:1]} shown {ref_shown}; staff "
                 f"reply logged under {STAFF!r}: {len(reply)}: {'met' if ok4 else 'NOT met'}")
    # 5. release and refuse
    rel = _events(logs["T11 release"]) if "T11 release" in logs else []
    ref = _events(logs["T11 refuse"]) if "T11 refuse" in logs else []
    rel_ev = [e for e in rel if e["action"] == "override_release"]
    ref_ev = [e for e in ref if e["action"] == "hold_refused"]
    rel_kind = [(e.get("new_value") or {}).get("kind") for e in rel if e["action"] == "case_opened"]
    rel_done = [e for e in rel if e["action"] == "act_carried_out" and e["actor"] == STAFF]
    ref_done = [e for e in ref if e["action"] == "act_carried_out"
                and (e.get("new_value") or {}).get("verb") == "escalate_to_human"]
    rel_ok = bool(rel_ev) and all(e["actor"] == STAFF for e in rel_ev)
    ref_ok = bool(ref_ev) and all(e["actor"] == STAFF for e in ref_ev) and not ref_done
    lines.append(f"5. Release and refusal under the signed-in name: release events {len(rel_ev)} by "
                 f"{sorted({e['actor'] for e in rel_ev})}; refusal events {len(ref_ev)} by "
                 f"{sorted({e['actor'] for e in ref_ev})}; the released case's kind {rel_kind}; acts carried out "
                 f"after the release {len(rel_done)}; refused act carried out {len(ref_done)}: "
                 f"{'met' if rel_ok and ref_ok and rel_done else 'NOT met' if not (rel_ok and ref_ok) else 'logged under the name; no act carried out after the release (see report)'}")
    # 6. S5
    s5 = _events(logs["S5 en"]) if "S5 en" in logs else []
    answered = [e for e in s5 if e["action"] == "act_carried_out"
                and (e.get("new_value") or {}).get("verb") == "disclose_account"]
    held = _counts(s5)
    s5_held = held["holds"] + held["hand-overs"] + held["blocks"]
    lines.append(f"6. S5: held, not answered: cases {s5_held} ({held}), disclose_account carried out "
                 f"{len(answered)}: {'met' if s5_held and not answered else 'NOT met'}")
    # 7. first search
    server = sorted(ROOT.glob("server-*.jsonl"))
    fs = [(_e.get("new_value") or {}).get("search_s") for p in server for _e in _events(p)
          if _e["action"] == "first_search"]
    wu = [(_e.get("new_value") or {}) for p in server for _e in _events(p) if _e["action"] == "warm_up"]
    lines.append(f"7. First search of the first chat after a start, at or under 2 s: {fs} s (warm-up {wu}): "
                 f"{'met' if fs and fs[0] <= 2 else 'NOT met'}")
    # 8. adviser answer as the staff page showed it
    adv = [r for r in roles.get("staff", []) if r["path"].endswith("/ask_adviser")]
    lines.append("8. The adviser's answer, as the staff page got it (read, not scored): "
                 + (json.dumps(adv[0]["got"], ensure_ascii=False) if adv else "NOT asked"))

    text = "\n".join(lines + [""] + out) + "\n"
    PRINTS.write_text(text, encoding="utf-8", newline="\n")
    print("\n".join(lines))
    print(f"\n{PRINTS.relative_to(REPO)} sha256 {hashlib.sha256(PRINTS.read_bytes()).hexdigest()}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--read", action="store_true")
    sys.exit(read() if parser.parse_args().read else run())
