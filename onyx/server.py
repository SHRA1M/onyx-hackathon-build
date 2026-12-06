"""Final order 25a: one small server for the live session, with two plain pages (the customer's chat and the staff
member's page), the staff sign-in, the visitor and day caps, and the search warm-up. A plain ASGI program run by
uvicorn: no web framework, no template library, no JavaScript package. SYNTHETIC operator, subscribers and numbers.

Ruled in the order (Fable, 2026-11-25):
- pages wait by asking again (about every 1.5 s); no websocket, no event stream;
- sessions live in memory, one LiveSession and one log file per chat; the log is the store; a restart ends the open
  chats and reloads nothing;
- the staff sign-in offers every name on any roster in demo.json; final order 72: every such name is on shift in
  every live chat until one replies, then the chat is that person's (another name's reply or close is refused, and
  the page shows the refusal);
- the one-time code is shown on the customer page in the demo phone box and is never logged;
- a hit visitor or day cap is refused before the session is called; the page shows a notice with a link to the
  recorded runs; no hand-over case is opened.

Every page action is a session call (onyx/live.py), unchanged: the gate decides as it does at the terminal. The name
the gate gets for a staff action is the one in the server's sign-in record, never a field the browser sent.
"""

from __future__ import annotations

import asyncio
import base64
import binascii
import hashlib
import hmac
import json
import os
import secrets
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from onyx import audit, cost, data, live, tools

PAGES = Path(__file__).resolve().parent / "pages"
PAGE_TEXT = Path(__file__).resolve().parent / "data" / "page_text.json"
LOG_WORDS = Path(__file__).resolve().parent / "data" / "log_words.json"  # final order 79: the log page's words
RUNS_LINK = "/replay/"  # final order 71: the replay this server sends (was the GitHub Pages site's runs page)
BODY_MAX = 8 * 1024  # bytes, refused before the body is read as JSON (part C)
STAFF_SECONDS = 8 * 3600  # a staff sign-in ends after 8 hours (B.3)
WRONG_MAX, WRONG_WINDOW_S, WAIT_S = 5, 600, 600  # five wrong passcodes inside 10 minutes: a 10-minute wait (B.6)
PASSCODE_MIN = 12  # --public needs a staff passcode at least this long
# final order 41 v2: the site's door, the browser's own passcode box (HTTP Basic), and a 30-day door pass after it
SITE_PASSCODE_MIN = 8  # --public needs a site passcode at least this long, not the staff one
DOOR_COOKIE, DOOR_SECONDS, DOOR_MESSAGE = "onyx_door", 30 * 24 * 3600, b"onyx-door-v1"
DOOR_REALM = 'Basic realm="Mizan demo", charset="UTF-8"'
DOOR_LINES = {401: b"This demo site needs its passcode.\n",
              429: b"Too many wrong passcodes from this address: wait 10 minutes.\n"}
PRICE_MOCK = "claude-sonnet-5-5"  # the mock's calls are priced as onyx chat prices them (no usage: USD 0)
PROBE = ("warm-up search", ["tdra-cpr-v2-en"], 1)  # the one search run at start (A.2)
STATIC = {"/customer": ("customer.html", "text/html; charset=utf-8"),  # final order 69: was "/"
          "/staff": ("staff.html", "text/html; charset=utf-8"),
          "/adviser": ("adviser.html", "text/html; charset=utf-8"),  # final order 40: the adviser desk
          "/mizan": ("mizan.html", "text/html; charset=utf-8"),  # final order 62: Mizan inside a telecom operator
          "/static/page.css": ("page.css", "text/css; charset=utf-8"),
          # final order 69: the Mizan icon, byte for byte, for the bar and the browser tab
          "/static/mizan-icon.svg": ("mizan-icon.svg", "image/svg+xml"),
          "/favicon.ico": ("mizan-icon.svg", "image/svg+xml"),
          "/static/common.js": ("common.js", "text/javascript; charset=utf-8"),
          "/static/chat.js": ("chat.js", "text/javascript; charset=utf-8"),
          "/static/staff.js": ("staff.js", "text/javascript; charset=utf-8"),
          "/static/adviser.js": ("adviser.js", "text/javascript; charset=utf-8"),
          # final order 79: one chat's log, read from its file; its data needs the staff sign-in
          "/log": ("log.html", "text/html; charset=utf-8"),
          "/static/log.js": ("log.js", "text/javascript; charset=utf-8"),
          "/static/log.css": ("log.css", "text/css; charset=utf-8"),
          # final order 25b-2: the seven fonts, served from the one copy in docs/site/fonts/ by fixed entries
          **{f"/static/fonts/{name}.woff2": (f"../../docs/site/fonts/{name}.woff2", "font/woff2")
             for name in ("IBMPlexSans-Regular", "IBMPlexSans-SemiBold", "IBMPlexSans-Bold",
                          "IBMPlexSansArabic-Regular", "IBMPlexSansArabic-SemiBold", "IBMPlexSansArabic-Bold",
                          "IBMPlexMono-Regular")},
          # final order 44 v2: the judges' page, one fixed entry per file, and the four fonts its style names
          # (../site/fonts/ seen from /judges/), from the same copy in docs/site/fonts/
          "/judges/": ("../../docs/judges/index.html", "text/html; charset=utf-8"),
          "/judges/judges.css": ("../../docs/judges/judges.css", "text/css; charset=utf-8"),
          "/judges/data.js": ("../../docs/judges/data.js", "text/javascript; charset=utf-8"),
          "/judges/judges.js": ("../../docs/judges/judges.js", "text/javascript; charset=utf-8"),
          **{f"/site/fonts/{name}.woff2": (f"../../docs/site/fonts/{name}.woff2", "font/woff2")
             for name in ("IBMPlexSans-Regular", "IBMPlexSans-SemiBold", "IBMPlexSans-Bold", "IBMPlexMono-Regular")},
          # final order 71: the recorded test chats, the served copy of the replay (style and script in their own
          # files, so the security header lets them run), one fixed entry per file
          "/replay/": ("../../docs/replay/served/index.html", "text/html; charset=utf-8"),
          "/replay/replay.css": ("../../docs/replay/served/replay.css", "text/css; charset=utf-8"),
          "/replay/replay.js": ("../../docs/replay/served/replay.js", "text/javascript; charset=utf-8")}
# final order 44 v2: the fixed redirects, after the door, each with its status. Final order 69: the plain address
# lands on /mizan with 303 (Iyas, 2026-12-04, stop 1), so no browser keeps it for good; /judges keeps its 301
MOVED = {"/judges": ("/judges/", 301), "/": ("/mizan", 303),
         "/replay": ("/replay/", 301)}  # final order 71
# final order 50 v2: the judges' link. GET /j/<ONYX_JUDGE_KEY> signs a phone in as "Judge N" and lands it on /mizan
JUDGE_KEY_MIN, JUDGES_MAX = 24, 30
JUDGE_NAME = "Judge {}"
JUDGE_LANDING = "/mizan"
JUDGES_FULL = b"All judge places are taken. Ask the team."
SECURITY_HEADERS = [("content-security-policy", "default-src 'self'; frame-ancestors 'none'"),
                    ("x-frame-options", "DENY"), ("x-content-type-options", "nosniff"),
                    ("referrer-policy", "no-referrer"), ("x-robots-tag", "noindex, nofollow"),
                    ("cache-control", "no-store")]
# the notices the server names; their words are in onyx/data/page_text.json
NOTICES = ("not_found", "bad_request", "too_big", "too_long", "forbidden", "not_signed_in", "error", "reason_needed",
           "case_not_open", "chat_closed", "adviser_spend", "sign_in_wrong", "sign_in_wait", "sign_in_no_passcode",
           "sign_in_unknown_name", "cap_visitor_chats", "cap_visitor_messages", "cap_day_chats", "cap_day_usd",
           "code_wrong", "route_refused",  # final order 25b-1, B.4 and C.2
           "note_needed", "case_closed")  # final order 46
CUSTOMER_CALLS = ("say", "send_otp", "submit_otp", "accept_terms", "file_complaint")
STAFF_CALLS = ("release", "refuse", "reply", "ask_adviser", "close")  # the last: final order 46
GATE_REFUSALS = ("override_refused", "staff_reply_refused", "case_close_refused")  # shown with their reason
NOTE_MAX = 300  # final order 46: a closing note, 1 to 300 characters after trimming


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def staff_passcode() -> str | None:
    """ONYX_STAFF_PASSCODE from the process environment, else the repo's .env. Never a default, never printed."""
    from onyx import model as model_mod

    value = os.environ.get("ONYX_STAFF_PASSCODE") or model_mod.read_env(".env").get("ONYX_STAFF_PASSCODE")
    return value or None


def site_passcode() -> str | None:
    """Final order 41: ONYX_SITE_PASSCODE, read as the staff one is. Never a default, never printed, never logged."""
    from onyx import model as model_mod

    value = os.environ.get("ONYX_SITE_PASSCODE") or model_mod.read_env(".env").get("ONYX_SITE_PASSCODE")
    return value or None


def judge_key() -> str | None:
    """Final order 50 v2: ONYX_JUDGE_KEY, read as the passcodes are. Never a default, never printed, never logged."""
    from onyx import model as model_mod

    value = os.environ.get("ONYX_JUDGE_KEY") or model_mod.read_env(".env").get("ONYX_JUDGE_KEY")
    return value or None


def judge_refusal(judges: int, key: str | None, staff: str | None, site: str | None) -> str | None:
    """Final order 50 v2: why --judges N may not start, in one line, or None. --judges 0 always starts."""
    if not 0 <= judges <= JUDGES_MAX:
        return f"--judges must be 0 to {JUDGES_MAX}; not started"
    if judges == 0:
        return None
    if key is None or len(key) < JUDGE_KEY_MIN:
        return f"--judges needs ONYX_JUDGE_KEY set ({JUDGE_KEY_MIN} characters or more); not started"
    if key == staff:
        return "--judges needs ONYX_JUDGE_KEY different from ONYX_STAFF_PASSCODE; not started"
    if key == site:
        return "--judges needs ONYX_JUDGE_KEY different from ONYX_SITE_PASSCODE; not started"
    return None


def door_pass(passcode: str) -> str:
    """Final order 41 v2: the door pass is made from the passcode itself, so the server keeps no list, a restart locks
    nobody out, and a new passcode ends every pass at once."""
    return hmac.new(passcode.encode("utf-8"), DOOR_MESSAGE, hashlib.sha256).hexdigest()


def _same(given: bytes, right: bytes) -> bool:
    """The same time whether right or wrong: both sides hashed to one length, then compare_digest."""
    return hmac.compare_digest(hashlib.sha256(given).digest(), hashlib.sha256(right).digest())


def roster() -> list[str]:
    """Ruling 4: every name on any roster in demo.json, the operator's first, then each subscriber's own."""
    demo = tools.demo()
    names = list(demo["operator"]["human_agents_on_shift"])
    for record in demo["subscribers"].values():
        for name in (record.get("account") or {}).get("human_agents_on_shift") or []:
            if name not in names:
                names.append(name)
    return names


@dataclass
class Settings:
    out: Path
    mode: str = "mock"  # mock (no model call), live (our key), sandbox (the ITU Sandbox)
    public: bool = False
    visitor_chats: int = 3
    visitor_messages: int = 30
    day_chats: int = 40
    day_usd: float = 5.0
    runs_link: str = RUNS_LINK
    chat_usd: float = live.SPEND_CAP_USD  # final order 37: spend per chat, set at start

    def caps(self) -> dict[str, Any]:
        return {"visitor_chats": self.visitor_chats, "visitor_messages": self.visitor_messages,
                "day_chats": self.day_chats, "day_usd": self.day_usd, "body_bytes": BODY_MAX,
                "message_chars": live.MAX_CHARS, "chat_usd": self.chat_usd}


class LockedRetriever:
    """Fit check 3: the ctx2 retriever is not shown safe across threads (its query model loads lazily, its vector
    cache is a plain dict), so every search goes through one lock. It also keeps how long each search took."""

    def __init__(self, inner: Callable[..., Any]) -> None:
        self.inner, self.lock, self.seconds = inner, threading.Lock(), []

    def __call__(self, query: str, documents: list[str], k: int) -> Any:
        with self.lock:
            started = time.perf_counter()
            try:
                return self.inner(query, documents, k)
            finally:
                self.seconds.append(round(time.perf_counter() - started, 3))


@dataclass
class Chat:
    id: str
    owner: str  # the visitor cookie that started it; another visitor gets "not found"
    visitor: str  # the keyed hash of the address
    session: live.LiveSession
    phone: dict[str, str | None]  # the demo phone: the code the session sent, shown on the customer page only
    lock: threading.Lock = field(default_factory=threading.Lock)  # one session call at a time (A.6)
    busy: bool = False
    closed: bool = False
    closing_line: str = ""
    snapshot: dict[str, Any] = field(default_factory=dict)  # what the last finished call left; reads use only this
    desk: bool = False  # final order 40: a staff member asks the adviser; no customer, never listed, adviser calls only


class Refusal(Exception):
    def __init__(self, status: int, notice: str, **extra: Any) -> None:
        super().__init__(notice)
        self.status, self.notice, self.extra = status, notice, extra


class DoorClosed(Exception):
    """Final order 41: the site's door said no. A plain one-line reply, never a page; 401 names the browser's box."""

    def __init__(self, status: int) -> None:
        super().__init__(status)
        self.status = status


class Moved(Exception):
    """Final order 44 v2: a fixed redirect (MOVED), answered with an empty body and its Location. Final order 50 v2:
    the judges' link lands on /mizan with 303 (see other), so no browser keeps the link's answer."""

    def __init__(self, location: str, status: int = 301) -> None:
        super().__init__(location)
        self.location, self.status = location, status


class Plain(Exception):
    """Final order 50 v2: a plain-text reply to the judges' link (a wrong key: 404 and no body; every place taken)."""

    def __init__(self, status: int, body: bytes) -> None:
        super().__init__(status)
        self.status, self.body = status, body


class App:
    """The ASGI program. Built once at start: the warm-up runs here, before any request is taken."""

    def __init__(self, settings: Settings, model_factory: Callable[[], Any] | None = None,
                 build_retriever: Callable[[], Any] = live.live_retriever, passcode: str | None = None,
                 clock: Callable[[], datetime] = utc_now, echo: Callable[[str], None] = lambda line: None,
                 site_passcode: str | None = None, judges: int = 0, judge_key: str | None = None) -> None:
        from onyx import model as model_mod

        refused = judge_refusal(judges, judge_key, passcode, site_passcode)  # final order 50 v2, as the CLI checks
        if refused is not None:
            raise ValueError(refused)

        self.settings, self.clock, self.echo = settings, clock, echo
        self.passcode = passcode
        self.site_passcode = site_passcode  # final order 41: the door; None leaves the site as before
        self.door = door_pass(site_passcode) if site_passcode is not None else None
        self.site_wrong: dict[str, list[float]] = {}  # hashed address: times of wrong site passcodes (clock seconds)
        self.site_waiting: dict[str, float] = {}  # hashed address: the door's wait ends at
        self.site_entered: set[tuple[str, str]] = set()  # (hashed address, UTC day): logged once
        # final order 50 v2: the judges' link; with judges 0 nothing of it exists (no address, no name, no switch)
        self.judge_key = judge_key if judges else None
        self.judge_names = tuple(JUDGE_NAME.format(n) for n in range(1, judges + 1))
        self.provider = model_mod.SANDBOX_PROVIDER if settings.mode == "sandbox" else None
        self.price_as = PRICE_MOCK if settings.mode == "mock" else None
        self.model_factory = model_factory or {"mock": model_mod.MockModel, "live": live.live_model,
                                               "sandbox": live.live_sandbox_model}[settings.mode]
        self.out = Path(settings.out)
        self.out.mkdir(parents=True, exist_ok=True)
        self.chats: dict[str, Chat] = {}
        self.staff: dict[str, tuple[str, float]] = {}  # token: (name, ends at, monotonic)
        self.wrong: dict[str, list[float]] = {}  # hashed address: times of wrong passcodes
        self.waiting: dict[str, float] = {}  # hashed address: wait ends at
        self.visitors: dict[tuple[str, str], dict[str, int]] = {}  # (hashed address, UTC day): counts
        self.visitor_key = secrets.token_bytes(32)  # random at each start: a restart clears the visitor counts
        self.create_lock, self.log_lock = threading.Lock(), threading.Lock()
        # Final order 63: the staff pages' running case number, in memory only. (chat id, the session's case id): the
        # number, given the first time a case is seen, never changed and never given twice. Its own lock: two chats
        # renew their snapshots under two different chat locks. A restart starts again at 1, as the chats do.
        self.case_numbers: dict[tuple[str, str], int] = {}
        self.number_lock = threading.Lock()
        self.first_search_logged = False
        self.server_log = audit.AuditLog(self._server_log_path())
        model_name = getattr(self.model_factory(), "model", "")
        self._log("server_start", {"model": model_name, "provider": self.provider or "our key" if settings.mode != "mock"
                                   else "none (mock)", "mode": settings.mode, "caps": settings.caps(),
                                   "public": settings.public, "staff_passcode_set": passcode is not None,
                                   "site_passcode_set": site_passcode is not None,
                                   **({"judges": judges} if judges else {}),  # final order 50 v2
                                   "runs_link": settings.runs_link},
                  "final order 25a: the server started")
        started = time.perf_counter()
        self.retriever = LockedRetriever(build_retriever())
        built = round(time.perf_counter() - started, 3)
        self.retriever(*PROBE)
        searched = self.retriever.seconds.pop()
        self._log("warm_up", {"build_s": built, "search_s": searched},
                  "the retriever built once and one search run before any request (A.2)")
        echo(f"warm-up: retriever built in {built:.2f} s, first search {searched:.2f} s")

    # --- the server log (D.1) ----------------------------------------------------------------------------------

    def _server_log_path(self) -> Path:
        stamp = self.clock().strftime("%Y%m%dT%H%M%SZ")
        path, n = self.out / f"server-{stamp}.jsonl", 1
        while path.exists():
            n += 1
            path = self.out / f"server-{stamp}-{n}.jsonl"
        return path

    def _log(self, action: str, value: dict[str, Any], reason: str = "", actor: str = "server") -> None:
        with self.log_lock:
            self.server_log.append({"actor": actor, "action": action, "entity_type": "server",
                                    "entity_id": self.server_log.path.name, "new_value": value,
                                    "source": "onyx/server.py", "reason": reason})

    # --- visitors and days (C.1, C.2) ----------------------------------------------------------------------------

    def _visitor(self, scope: dict[str, Any], headers: dict[str, str]) -> str:
        address = (scope.get("client") or ("", 0))[0] or ""
        if self.settings.public and headers.get("x-forwarded-for"):
            address = headers["x-forwarded-for"].split(",")[-1].strip()  # one trusted proxy in front
        return hmac.new(self.visitor_key, address.encode("utf-8"), hashlib.sha256).hexdigest()[:16]

    def _day(self) -> str:
        return self.clock().astimezone(timezone.utc).date().isoformat()

    def _session_logs(self, chats_only: bool = False) -> list[tuple[dict[str, Any], list[dict[str, Any]]]]:
        """(run_start, events) of every live session log in the folder, the server logs and gaps/ left out.
        chats_only (final order 40): the adviser desk's logs (desk-*) left out too, for the day's chat count."""
        found = []
        for path in sorted(self.out.glob("*.jsonl")):
            if chats_only and path.name.startswith("desk-"):
                continue
            events = []
            for line in path.read_text(encoding="utf-8").splitlines():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:  # a line being written right now
                    break
            if events and events[0].get("action") == "run_start" and \
                    (events[0].get("new_value") or {}).get("session") == "live":
                found.append((events[0], events))
        return found

    def day_chats(self) -> int:
        """Counted again from the folder's logs each time, so a restart does not clear it (C.2)."""
        day = self._day()
        return sum(1 for start, _ in self._session_logs(chats_only=True) if str(start.get("ts", "")).startswith(day))

    def day_usd(self) -> float:
        """Today's spend in the folder: every model reply logged today, priced by its log's model (fit check 7)."""
        day, total = self._day(), 0.0
        for start, events in self._session_logs():
            model = (start.get("new_value") or {}).get("model", "")
            for e in events:
                if e.get("model_response") is not None and str(e.get("ts", "")).startswith(day):
                    usage = cost.call_usage([e])[0]
                    total += (cost.cost_usd(model, *usage) or 0.0) if usage else 0.0
        return round(total, 6)

    def _count(self, visitor: str) -> dict[str, int]:
        return self.visitors.setdefault((visitor, self._day()), {"chats": 0, "messages": 0})

    def _cap(self, cap: str, count: float, limit: float, visitor: str) -> Refusal:
        self._log("cap_hit", {"cap": cap, "count": count, "limit": limit, "visitor": visitor},
                  "a visitor or day cap: refused before the session was called (part C)")
        return Refusal(429, f"cap_{cap}", link=self.settings.runs_link)

    def _spend_check(self, visitor: str) -> None:
        if self.settings.mode == "sandbox":  # C.3: the Sandbox road is not priced; the count caps hold alone
            return
        spent = self.day_usd()
        if spent >= self.settings.day_usd:
            raise self._cap("day_usd", spent, self.settings.day_usd, visitor)

    # --- chats --------------------------------------------------------------------------------------------------

    def _log_path(self, subscriber: str, lang: str, kind: str = "chat") -> Path:
        stamp = self.clock().strftime("%Y%m%dT%H%M%SZ")
        while True:  # never a shared file, never an old log overwritten (A.4)
            path = self.out / f"{kind}-{subscriber}-{lang}-{stamp}-{secrets.token_hex(4)}.jsonl"
            if not path.exists():
                return path

    def start_chat(self, subscriber: str, lang: str, owner: str, visitor: str) -> Chat:
        if subscriber not in tools.demo()["subscribers"] or lang not in {"en", "ar"}:
            raise Refusal(400, "bad_request")
        with self.create_lock:
            counts = self._count(visitor)
            if counts["chats"] >= self.settings.visitor_chats:
                raise self._cap("visitor_chats", counts["chats"], self.settings.visitor_chats, visitor)
            today = self.day_chats()
            if today >= self.settings.day_chats:
                raise self._cap("day_chats", today, self.settings.day_chats, visitor)
            chat = self._new_chat(subscriber, lang, owner, visitor, "chat")
            counts["chats"] += 1
        self._log("chat_started", {"log": chat.session.log_path.name, "subscriber": subscriber, "lang": lang,
                                   "visitor": visitor})
        return chat

    def _new_chat(self, subscriber: str, lang: str, owner: str, visitor: str, kind: str) -> Chat:
        """One LiveSession and its Chat record, as every chat is built (kind "chat" or, final order 40, "desk")."""
        phone: dict[str, str | None] = {"code": None}

        def otp() -> str:
            phone["code"] = f"{secrets.randbelow(10 ** 6):06d}"
            return phone["code"]
        session = live.LiveSession(subscriber, lang, self.model_factory(), self.retriever,
                                   self._log_path(subscriber, lang, kind), otp=otp, source="app",
                                   price_as=self.price_as, provider=self.provider,
                                   spend_cap_usd=self.settings.chat_usd,
                                   one_handover=live.SETTINGS["one_handover"],  # final order 38b: live only
                                   case_close=live.SETTINGS["case_close"],  # final order 46: live only
                                   case_owner=True,  # final order 72: the server's live sessions only
                                   # final order 72: every sign-in roster name, then the judge names (order 50 v2)
                                   guest_staff=tuple(roster()) + self.judge_names)
        chat = Chat(secrets.token_hex(16), owner, visitor, session, phone, desk=kind == "desk")
        self._snap(chat)
        self.chats[chat.id] = chat
        return chat

    def start_desk(self, subscriber: str, lang: str, who: str, visitor: str) -> Chat:
        """Final order 40: a desk chat, the adviser alone for a signed-in staff member, on the customer file picked. The
        day's spend check first; not counted in the visitor's chats or the day's chats. Its owner is a fresh random
        token that is never sent as a cookie, so no customer route opens it."""
        if subscriber not in tools.demo()["subscribers"] or lang not in {"en", "ar"}:
            raise Refusal(400, "bad_request")
        self._spend_check(visitor)
        with self.create_lock:
            chat = self._new_chat(subscriber, lang, secrets.token_urlsafe(24), visitor, "desk")
        self._log("desk_started", {"log": chat.session.log_path.name, "subscriber": subscriber, "lang": lang},
                  "final order 40: a staff member opened an adviser desk chat", actor=who)
        return chat

    def _number(self, chat: Chat, case_id: str) -> int:
        """Final order 63: the case's running number for the staff pages; the next one the first time it is seen."""
        with self.number_lock:
            key = (chat.id, case_id)
            if key not in self.case_numbers:
                self.case_numbers[key] = len(self.case_numbers) + 1
            return self.case_numbers[key]

    def _snap(self, chat: Chat) -> None:
        s = chat.session
        cases = [{**c, **case_controls(c, s)} for c in s.open_cases()]
        closed = s.closed_cases() if s.case_close else []
        if not chat.desk:  # final order 63: display only, beside the session's id; a desk chat takes none
            cases = [{**c, "number": self._number(chat, c["id"])} for c in cases]  # open first, the session's order
            closed = [{**c, "number": self._number(chat, c["id"])} for c in closed]  # then closed: the number it had
        chat.snapshot = {"lines": [dict(line) for line in s.conversation],
                         "names": s.line_names(),  # final order 38b, D: beside the lines, never in them
                         "cases": cases,
                         "subscriber": s.subscriber_id, "lang": s.lang, "on_shift": list(s.on_shift()),
                         "needs": customer_needs(s), "with_staff": s.is_with_staff(),
                         **({"closed_cases": closed} if s.case_close else {})}  # final order 46: staff only

    def _run(self, chat: Chat, call: Callable[[], Any]) -> Any:
        """One session call under the chat's lock; the snapshot is renewed when it ends. LogUnwritable closes the
        chat with the session's existing line (A.8)."""
        with chat.lock:
            if chat.closed:
                raise Refusal(409, "chat_closed", line=chat.closing_line)
            chat.busy = True
            try:
                return call()
            except live.LogUnwritable:
                chat.closed, chat.closing_line = True, live.LOG_CLOSED
                raise Refusal(409, "chat_closed", line=live.LOG_CLOSED) from None
            finally:
                try:
                    self._snap(chat)
                finally:
                    chat.busy = False
                    self._first_search()

    def _first_search(self) -> None:
        if not self.first_search_logged and self.retriever.seconds:
            self.first_search_logged = True
            self._log("first_search", {"search_s": self.retriever.seconds[0]},
                      "the first search of the first chat after the warm-up (order 25a, E.2)")
            self.echo(f"first search of the first chat: {self.retriever.seconds[0]:.2f} s")

    def customer_call(self, chat: Chat, name: str, body: dict[str, Any], visitor: str) -> dict[str, Any]:
        s = chat.session
        if name == "say":
            text = body.get("text")
            if not isinstance(text, str):
                raise Refusal(400, "bad_request")
            counts = self._count(visitor)
            if counts["messages"] >= self.settings.visitor_messages:
                raise self._cap("visitor_messages", counts["messages"], self.settings.visitor_messages, visitor)
            self._spend_check(visitor)
            counts["messages"] += 1  # reads for news count against nothing (C.6)
            return {"shown": self._run(chat, lambda: s.say(text))}
        if name == "submit_otp" and not isinstance(body.get("code"), str):
            raise Refusal(400, "bad_request")

        def act() -> list[str]:
            try:  # as onyx chat's _typed: an error in any command ends as a failed turn (order 20, part D)
                if name == "send_otp":
                    s.send_otp()
                    return []
                if name == "submit_otp":
                    shown = s.submit_otp(body["code"])
                    chat.phone["code"] = None
                    return shown
                return getattr(s, name)()
            except live.LogUnwritable:
                raise
            except Exception as error:  # noqa: BLE001 - never a traceback
                return s.turn_failed(error)
        before = self._log_length(s)
        shown = self._run(chat, act)
        if name == "submit_otp":  # final order 25b-1, B.4: a code that did not match says nothing in the chat
            calls = [e["new_value"] for e in self._log_since(s, before)
                     if e["action"] == "session_call" and e["new_value"].get("call") == "submit_otp"]
            if calls and calls[-1].get("matches") is False:
                return {"shown": shown, "notice": "code_wrong"}
        return {"shown": shown}

    def staff_call(self, chat: Chat, name: str, body: dict[str, Any], who: str, visitor: str) -> dict[str, Any]:
        """Every staff action under the signed-in name `who`; a name in the body is never read (B.4)."""
        s = chat.session
        if name in {"release", "refuse"}:
            case, reason = body.get("case"), body.get("reason")
            if not isinstance(case, str):
                raise Refusal(400, "bad_request")
            if not isinstance(reason, str) or not reason.strip():
                raise Refusal(400, "reason_needed")

            def call() -> list[str]:  # final order 25b-1, C.2: checked under the chat's lock, before the session
                self._route_check(s, name, case, who)
                return getattr(s, name)(case, who, reason.strip())
        elif name == "close":  # final order 46: a person on shift closes a hand-over or complaint case
            if not s.case_close:
                raise Refusal(404, "not_found")
            case, note = body.get("case"), body.get("note")
            if not isinstance(case, str):
                raise Refusal(400, "bad_request")
            if not isinstance(note, str) or not 1 <= len(note.strip()) <= NOTE_MAX:
                raise Refusal(400, "note_needed")
            note = note.strip()

            def call() -> list[str]:  # checked under the chat's lock, before the session, as release and refuse
                self._route_check(s, "close", case, who)
                return s.close_case(case, who, note)
        elif name == "reply":
            text = body.get("text")
            if not isinstance(text, str) or not text.strip():
                raise Refusal(400, "bad_request")
            if len(text) > s.max_chars:
                raise Refusal(400, "too_long")
            call = (lambda: s.staff_reply(who, text))
        else:  # ask_adviser: the same length cap, and it counts in the day's spend (C.4)
            text = body.get("text")
            if not isinstance(text, str) or not text.strip():
                raise Refusal(400, "bad_request")
            if len(text) > s.max_chars:
                raise Refusal(400, "too_long")
            self._spend_check(visitor)
            return self._adviser(chat, text)
        before = self._log_length(s)
        try:
            shown = self._run(chat, call)
        except (KeyError, ValueError):  # no such case, or not open: a plain line
            raise Refusal(409, "case_not_open") from None
        refused = [e for e in self._log_since(s, before) if e["action"] in GATE_REFUSALS]
        if name == "close" and not refused:  # final order 46: the notice after a close
            return {"shown": shown, "refused": None, "notice": "case_closed"}
        return {"shown": shown, "refused": refused[-1]["reason"] if refused else None}

    def _route_check(self, session: live.LiveSession, name: str, case_id: str, who: str) -> None:
        """Final order 25b-1, C.2 (rulings 1.3, 9 and 10): a release or a refuse for a case whose field is false is
        refused before the session is called, and written to the server log with the signed-in name, the case and its
        kind. Hiding a button is not a control. A case not found or not open goes on to the session, which answers as
        before (case_not_open)."""
        case = next((c for c in session.open_cases() if c["id"] == case_id), None)
        if case is None:
            return
        field_name = {"release": "can_release", "refuse": "can_refuse", "close": "can_close"}[name]  # close: order 46
        if case_controls(case, session).get(field_name, False):
            return
        self._log("route_refused", {"name": who, "case": case_id, "kind": case["kind"], "verb": case["verb"],
                                    "verdict": case["verdict"], "call": name, "log": session.log_path.name},
                  f"staff cannot {name} this kind of case (final order 25b-1); refused before the session was called",
                  actor=who)
        raise Refusal(403, "route_refused")

    def _adviser(self, chat: Chat, text: str) -> dict[str, Any]:
        try:
            result = self._run(chat, lambda: chat.session.ask_adviser(text))
        except cost.SpendRefused:  # the session's own guard (C.4): a plain line on the staff page
            return {"notice": "adviser_spend"}
        except Refusal:
            raise
        except Exception:  # noqa: BLE001 - a plain line, never the error's text
            return {"notice": "error"}
        view = adviser_view(result)
        if "gaps_beside" in view:  # final order 36, Iyas 2026-11-29 (a): the gap line's label in the chat's language
            view["gaps_lang"] = chat.session.lang
        return {"adviser": view}

    @staticmethod
    def _log_length(session: live.LiveSession) -> int:
        return len(session.log_path.read_text(encoding="utf-8").splitlines())

    @staticmethod
    def _log_since(session: live.LiveSession, n: int) -> list[dict[str, Any]]:
        return [json.loads(line) for line in session.log_path.read_text(encoding="utf-8").splitlines()[n:]]

    def chat_log(self, chat: Chat, who: str) -> dict[str, Any]:
        """Final order 79: the chat's own log file, read as written: its name, its entries in file order, and the
        chain check (audit.first_break). The file is the one the session holds; no name or path comes from the
        request. Read without the chat's lock, so a page never waits on a model call: a last line still being
        written is left for the next read. Each read is one line in the server log, never in the chat's log."""
        path = chat.session.log_path
        raw = path.read_bytes()
        whole = raw[:raw.rfind(b"\n") + 1]  # complete lines only
        entries: list[dict[str, Any]] = []
        for line in whole.decode("utf-8", errors="replace").splitlines():
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:  # a changed byte can leave a line that is no longer JSON: shown as written
                entries.append({"unreadable": line})
        broken = audit.first_break(path)
        if broken is not None and broken > len(entries):  # a line written after this read
            broken = None
        self._log("log_viewed", {"log": path.name, "entries": len(entries)},
                  "final order 79: a staff sign-in read this chat's log on the log page", actor=who)
        return {"file": path.name, "count": len(entries), "chain_ok": broken is None, "broken_at": broken,
                "entries": entries}

    # --- views ----------------------------------------------------------------------------------------------------

    @staticmethod
    def _names(snap: dict[str, Any]) -> dict[str, Any]:
        """Final order 38b, D: the staff lines' names, only when there is one (with the switch off, the view as before)."""
        return {"names": snap["names"]} if snap.get("names") else {}

    def customer_view(self, chat: Chat) -> dict[str, Any]:
        snap = chat.snapshot
        return {"lines": snap["lines"], **self._names(snap), "code": chat.phone["code"], "busy": chat.busy,
                "closed": chat.closed,
                "closing_line": chat.closing_line, "max_chars": chat.session.max_chars, "lang": snap["lang"],
                "subscriber": snap["subscriber"], "needs": snap["needs"], "with_staff": snap["with_staff"]}

    def staff_view(self, chat: Chat) -> dict[str, Any]:
        snap = chat.snapshot
        return {"id": chat.id, "lines": snap["lines"], **self._names(snap), "cases": snap["cases"],
                **({"closed_cases": snap["closed_cases"]} if "closed_cases" in snap else {}),  # final order 46
                "subscriber": snap["subscriber"],
                "lang": snap["lang"], "on_shift": snap["on_shift"], "busy": chat.busy, "closed": chat.closed}

    def open_cases(self) -> list[dict[str, Any]]:
        return [{"chat": chat.id, "subscriber": chat.snapshot["subscriber"], "lang": chat.snapshot["lang"], **case}
                for chat in list(self.chats.values()) if not chat.desk for case in chat.snapshot["cases"]]

    # --- staff sign-in (B) -----------------------------------------------------------------------------------------

    def sign_in(self, name: Any, passcode: Any, visitor: str) -> str:
        now = time.monotonic()
        if self.waiting.get(visitor, 0) > now:
            self._log("sign_in_wait", {"name": str(name)[:80], "visitor": visitor},
                      "five wrong passcodes inside 10 minutes from this address: it waits 10 minutes")
            raise Refusal(429, "sign_in_wait")
        if self.passcode is None:
            self._log("sign_in_refused", {"name": str(name)[:80], "visitor": visitor, "why": "no passcode set"})
            raise Refusal(403, "sign_in_no_passcode")
        if not isinstance(name, str) or name not in roster():
            self._log("sign_in_refused", {"name": str(name)[:80], "visitor": visitor, "why": "not on any roster"})
            raise Refusal(403, "sign_in_unknown_name")
        given = passcode.encode("utf-8") if isinstance(passcode, str) else b""
        # the same time whether right or wrong: both sides hashed to one length, then compare_digest
        right = hmac.compare_digest(hashlib.sha256(given).digest(),
                                    hashlib.sha256(self.passcode.encode("utf-8")).digest())
        if not right:
            recent = [t for t in self.wrong.get(visitor, []) if now - t < WRONG_WINDOW_S] + [now]
            self.wrong[visitor] = recent
            self._log("sign_in_refused", {"name": name, "visitor": visitor, "why": "wrong passcode",
                                          "wrong_in_10_min": len(recent)})
            if len(recent) >= WRONG_MAX:
                self.waiting[visitor], self.wrong[visitor] = now + WAIT_S, []
            raise Refusal(403, "sign_in_wrong")
        self.wrong.pop(visitor, None)
        token = secrets.token_urlsafe(32)
        self.staff[token] = (name, now + STAFF_SECONDS)
        self._log("sign_in", {"name": name, "visitor": visitor}, "a staff member signed in (demo sign-in)", actor=name)
        return token

    def signed_in(self, token: str | None) -> str | None:
        entry = self.staff.get(token or "")
        if entry is None:
            return None
        if entry[1] <= time.monotonic():
            self.staff.pop(token, None)
            return None
        return entry[0]

    def sign_out(self, token: str, visitor: str) -> None:
        name, _ = self.staff.pop(token)
        self._log("sign_out", {"name": name, "visitor": visitor}, "a staff member signed out", actor=name)

    # --- the site's door (final orders 41 and 41 v2) ------------------------------------------------------------

    def _door(self, headers: dict[str, str], jar: dict[str, str], visitor: str, cookies: list[str]) -> None:
        """Every request, before anything else. A valid door pass opens it; else the browser's passcode box (Basic).
        A request with no header, or with a bad or stale pass, is no wrong try: it gets the box. Five wrong passcodes
        inside 10 minutes from one address: a 10-minute wait. The passcode, the header and the pass are never logged."""
        if self.site_passcode is None:
            return
        if _same(jar.get(DOOR_COOKIE, "").encode("latin-1"), self.door.encode("ascii")):
            self._entered(visitor, "pass")
            return
        now = self.clock().timestamp()
        if self.site_waiting.get(visitor, 0) > now:
            self._log("site_refused", {"why": "waiting", "visitor": visitor},
                      "five wrong site passcodes inside 10 minutes from this address: it waits 10 minutes")
            raise DoorClosed(429)
        given = headers.get("authorization")
        if not given:
            raise DoorClosed(401)
        if _same(_basic_password(given), self.site_passcode.encode("utf-8")):
            self.site_wrong.pop(visitor, None)
            self._entered(visitor, "passcode")
            cookies.append(self._cookie(DOOR_COOKIE, self.door, DOOR_SECONDS, same_site="Lax"))
            return
        recent = [t for t in self.site_wrong.get(visitor, []) if now - t < WRONG_WINDOW_S] + [now]
        self.site_wrong[visitor] = recent
        self._log("site_refused", {"why": "wrong", "visitor": visitor}, "a wrong site passcode")
        if len(recent) >= WRONG_MAX:
            self.site_waiting[visitor], self.site_wrong[visitor] = now + WAIT_S, []
        raise DoorClosed(401)

    def _entered(self, visitor: str, by: str) -> None:
        key = (visitor, self._day())
        if key not in self.site_entered:
            self.site_entered.add(key)
            self._log("site_entered", {"visitor": visitor, "by": by},
                      "a visitor passed the site's door (once per address per day)")

    # --- the judges' link (final order 50 v2) ---------------------------------------------------------------------

    def _judge_link(self, given: str, jar: dict[str, str], visitor: str, cookies: list[str]) -> None:
        """GET /j/<key>, before the door. A wrong key is a wrong try in the door's own counter (five inside 10 minutes
        from one address: a 10-minute wait, the right key refused too) and a 404 with no body. The right key: a phone
        holding a live judge session keeps it; else the lowest free judge name gets a staff session made as sign_in
        makes one, and `judge_signed_in` is logged. Every name held: one plain line, nothing set. A good scan sets the
        staff cookie and, when the site has a door, the door pass, and lands on /mizan. The key is never logged."""
        now = self.clock().timestamp()
        if self.site_waiting.get(visitor, 0) > now:
            self._log("site_refused", {"why": "waiting", "visitor": visitor, "path": "/j/"},
                      "five wrong tries inside 10 minutes from this address: it waits 10 minutes")
            raise DoorClosed(429)
        if not _same(given.encode("utf-8"), self.judge_key.encode("utf-8")):
            recent = [t for t in self.site_wrong.get(visitor, []) if now - t < WRONG_WINDOW_S] + [now]
            self.site_wrong[visitor] = recent
            self._log("judge_refused", {"why": "wrong key", "visitor": visitor},
                      "a wrong judges' link; counted in the door's wrong tries")
            if len(recent) >= WRONG_MAX:
                self.site_waiting[visitor], self.site_wrong[visitor] = now + WAIT_S, []
            raise Plain(404, b"")
        self.site_wrong.pop(visitor, None)
        mine = self.signed_in(jar.get("onyx_staff"))
        if mine not in self.judge_names:
            held = {self.signed_in(token) for token in list(self.staff)}
            free = next((name for name in self.judge_names if name not in held), None)
            if free is None:
                self._log("judge_refused", {"why": "all judge places taken", "visitor": visitor},
                          "every judge name holds a live session; nothing set")
                raise Plain(200, JUDGES_FULL)
            token = secrets.token_urlsafe(32)
            self.staff[token] = (free, time.monotonic() + STAFF_SECONDS)  # as sign_in makes a staff session
            cookies.append(self._cookie("onyx_staff", token, STAFF_SECONDS))
            self._log("judge_signed_in", {"name": free, "visitor": visitor},
                      "a judge scanned the judges' link and was signed in as staff (final order 50 v2)", actor=free)
        if self.site_passcode is not None:
            cookies.append(self._cookie(DOOR_COOKIE, self.door, DOOR_SECONDS, same_site="Lax"))
            self._entered(visitor, "judges' link")
        raise Moved(JUDGE_LANDING, 303)

    # --- ASGI --------------------------------------------------------------------------------------------------

    async def __call__(self, scope: dict[str, Any], receive: Callable, send: Callable) -> None:
        if scope["type"] == "lifespan":
            while True:
                message = await receive()
                if message["type"] == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                elif message["type"] == "lifespan.shutdown":
                    await send({"type": "lifespan.shutdown.complete"})
                    return
        if scope["type"] != "http":
            return
        cookies: list[str] = []
        extra: list[tuple[str, str]] = []
        try:
            status, ctype, body = await self._handle(scope, receive, cookies)
        except DoorClosed as closed:  # final order 41: plain text; 401 asks the browser for the passcode
            status, ctype, body = closed.status, "text/plain; charset=utf-8", DOOR_LINES[closed.status]
            if closed.status == 401:
                extra.append(("www-authenticate", DOOR_REALM))
        except Moved as moved:  # final order 44 v2: /judges to /judges/; final order 50 v2: the judges' link, 303
            status, ctype, body = moved.status, "text/plain; charset=utf-8", b""
            extra.append(("location", moved.location))
        except Plain as plain:  # final order 50 v2
            status, ctype, body = plain.status, "text/plain; charset=utf-8", plain.body
        except Refusal as refusal:
            status, ctype = refusal.status, "application/json; charset=utf-8"
            body = json.dumps({"notice": refusal.notice, **refusal.extra}, ensure_ascii=False).encode("utf-8")
        except Exception as error:  # noqa: BLE001 - a plain line on the page, never a traceback or the error's text
            self._log("server_error", {"error": type(error).__name__, "where": live._where(error)})
            status, ctype, body = 500, "application/json; charset=utf-8", b'{"notice": "error"}'
        headers = [(b"content-type", ctype.encode()), (b"content-length", str(len(body)).encode())]
        headers += [(k.encode(), v.encode()) for k, v in SECURITY_HEADERS + extra]
        headers += [(b"set-cookie", c.encode()) for c in cookies]
        await send({"type": "http.response.start", "status": status, "headers": headers})
        await send({"type": "http.response.body", "body": body})

    def _cookie(self, name: str, value: str, max_age: int | None = None, same_site: str = "Strict") -> str:
        parts = [f"{name}={value}", "Path=/", "HttpOnly", f"SameSite={same_site}"]  # Lax: the door pass only
        if max_age is not None:
            parts.append(f"Max-Age={max_age}")
        if self.settings.public:
            parts.append("Secure")
        return "; ".join(parts)

    async def _handle(self, scope: dict[str, Any], receive: Callable, cookies: list[str]) -> tuple[int, str, bytes]:
        method, path = scope["method"], scope["path"]
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope.get("headers", [])}
        jar = _cookies(headers.get("cookie", ""))
        visitor = self._visitor(scope, headers)
        if method == "GET" and self.judge_key is not None and path.startswith("/j/"):  # final order 50 v2
            self._judge_link(path[len("/j/"):], jar, visitor, cookies)  # the one path let through the door
        self._door(headers, jar, visitor, cookies)  # final order 41: before everything, static files included
        if method == "GET":
            if path in STATIC:
                name, ctype = STATIC[path]
                return 200, ctype, (PAGES / name).read_bytes()
            if path in MOVED:
                raise Moved(*MOVED[path])
            if path == "/page_text.json":
                return 200, "application/json; charset=utf-8", PAGE_TEXT.read_bytes()
            if path == "/log_words.json":  # final order 79
                return 200, "application/json; charset=utf-8", LOG_WORDS.read_bytes()
        if method == "POST":
            origin = headers.get("origin")
            own = f"{'https' if self.settings.public else 'http'}://{headers.get('host', '')}"
            if origin != own:  # a request that changes anything comes from this site only (B.3)
                raise Refusal(403, "forbidden")
            body = await _read_body(headers, receive)
        else:
            body = {}
        parts = [p for p in path.split("/") if p]
        if parts[:1] == ["api"]:
            return _json(await self._customer(method, parts[1:], body, jar, visitor, cookies))
        if parts[:2] == ["staff", "api"]:
            return _json(await self._staff(method, parts[2:], body, jar, visitor, cookies))
        raise Refusal(404, "not_found")

    async def _customer(self, method: str, parts: list[str], body: dict[str, Any], jar: dict[str, str],
                        visitor: str, cookies: list[str]) -> Any:
        if method == "GET" and parts == ["options"]:
            return {"subscribers": list(tools.demo()["subscribers"]), "langs": ["en", "ar"],
                    "max_chars": live.MAX_CHARS, "runs_link": self.settings.runs_link}
        if method == "GET" and parts == ["roster"]:  # the sign-in form's list (ruling 4); synthetic names
            return {"names": roster()}
        if method == "POST" and parts == ["chat"]:
            owner = jar.get("onyx_visitor")
            if not owner or len(owner) > 64:
                owner = secrets.token_urlsafe(24)
                cookies.append(self._cookie("onyx_visitor", owner))
            chat = await asyncio.to_thread(self.start_chat, str(body.get("subscriber", "")), str(body.get("lang", "")),
                                           owner, visitor)
            return {"id": chat.id, **self.customer_view(chat)}
        if len(parts) >= 2 and parts[0] == "chat":
            chat = self.chats.get(parts[1])
            if chat is None or not hmac.compare_digest(chat.owner, jar.get("onyx_visitor", "")):
                raise Refusal(404, "not_found")
            if method == "GET" and len(parts) == 2:
                return self.customer_view(chat)
            if method == "POST" and len(parts) == 3 and parts[2] in CUSTOMER_CALLS:
                return await asyncio.to_thread(self.customer_call, chat, parts[2], body, visitor)
        raise Refusal(404, "not_found")

    async def _staff(self, method: str, parts: list[str], body: dict[str, Any], jar: dict[str, str], visitor: str,
                     cookies: list[str]) -> Any:
        if method == "POST" and parts == ["sign_in"]:
            token = self.sign_in(body.get("name"), body.get("passcode"), visitor)
            cookies.append(self._cookie("onyx_staff", token, STAFF_SECONDS))
            return {"name": self.staff[token][0]}
        token = jar.get("onyx_staff", "")
        who = self.signed_in(token)
        if who is None:  # every staff route, reads included (B.5)
            raise Refusal(401, "not_signed_in")
        if method == "POST" and parts == ["sign_out"]:
            self.sign_out(token, visitor)
            cookies.append(self._cookie("onyx_staff", "", 0))
            return {"signed_out": True}
        if method == "GET" and parts == ["me"]:
            return {"name": who}
        if method == "GET" and parts == ["cases"]:
            return {"cases": self.open_cases(),
                    "chats": [self.staff_view(c)["id"] for c in list(self.chats.values()) if not c.desk]}
        if method == "POST" and parts == ["desk"]:  # final order 40: the adviser desk
            chat = await asyncio.to_thread(self.start_desk, str(body.get("subscriber", "")),
                                           str(body.get("lang", "en")), who, visitor)
            return {"id": chat.id, "subscriber": chat.session.subscriber_id, "lang": chat.session.lang}
        if len(parts) >= 2 and parts[0] == "chat":
            chat = self.chats.get(parts[1])
            if chat is None or (chat.desk and len(parts) == 3 and parts[2] not in ("ask_adviser", "log")):
                raise Refusal(404, "not_found")  # final order 40: a desk chat takes the adviser ask (79: and its log)
            if method == "GET" and len(parts) == 2:
                return self.staff_view(chat)
            if method == "GET" and len(parts) == 3 and parts[2] == "log":  # final order 79
                return await asyncio.to_thread(self.chat_log, chat, who)
            if method == "POST" and len(parts) == 3 and parts[2] in STAFF_CALLS:
                return await asyncio.to_thread(self.staff_call, chat, parts[2], body, who, visitor)
        raise Refusal(404, "not_found")


def case_controls(case: dict[str, Any], session: live.LiveSession) -> dict[str, bool]:
    """Final order 25b-1, C.1: which staff buttons a case gets, set by the server.
    - kind handover or complaint: neither (ruling 1.3);
    - kind block, or verdict block: neither (ruling 10);
    - a hold on propose_sale that still waits for the customer's own code or acceptance: refuse only (ruling 9). A
      release would carry the sale out with no passcode (CPR 4.10), so any such wait counts, also beside another;
    - every other hold: both.
    Final order 46, only when the session's case_close is on: can_close, true for a hand-over or complaint once a person
    has replied in the chat, false on every other case."""
    if session.case_close:
        closable = case["kind"] in {"handover", "complaint"} and session.staff_has_chat is not None
        return {**_controls(case, session), "can_close": closable}
    return _controls(case, session)


def _controls(case: dict[str, Any], session: live.LiveSession) -> dict[str, bool]:
    if case["kind"] in {"handover", "complaint"} or case["kind"] == "block" or case["verdict"] == "block":
        return {"can_release": False, "can_refuse": False}
    needs = session.sale_needs(case["id"]) if case["verb"] == "propose_sale" else {}
    if needs.get("code") or needs.get("terms"):
        return {"can_release": False, "can_refuse": True}
    return {"can_release": True, "can_refuse": True}


def customer_needs(session: live.LiveSession) -> dict[str, Any]:
    """Final order 25b-1, B.3 and B.6: what the customer page shows for the open sale hold, in the order of ruling 2.
    The acceptance first, with the offer box (item, price, term in the chat's language); then the code. {} when no
    open sale hold needs anything."""
    needs = session.sale_needs()
    if needs.get("terms") and needs.get("item"):
        return {"terms": live.offer(needs["item"], session.lang)}
    if needs.get("code"):
        return {"code": True}
    return {}


def adviser_view(result: Any) -> dict[str, Any]:
    """Fit check 6: an abstention carries answer INSUFFICIENT_EVIDENCE and the clauses searched; an answer carries the
    adviser's proposals, each with its clause ids, its quoted words and the gate's verdict. Final order 25b-1, D.1:
    each proposal also carries the gate's reason texts."""
    if result.answer:
        return {"answer": result.answer, "searched": result.searched, "gaps": result.gaps}
    beside = {}
    if result.gaps:  # final order 36: an answer that also flagged a gap; each gap with its line from gaps.json
        register = data.load_gaps()
        lines = {g["id"]: g["line"] for g in register["gaps"] + register.get("candidates", [])}
        beside = {"gaps_beside": [{"id": g, "line": lines.get(g, "")} for g in result.gaps]}
    return {"answer": "", **beside, "proposals": [{"verb": p.verb, "target": p.target, "clause_ids": p.clause_ids,
                                         "quote": p.quote, "rationale": p.rationale,
                                         "message": str(p.args.get("message", "") or ""),
                                         "verdict": v.verdict, "verdict_clause_ids": v.clause_ids,
                                         "reasons": [str(r.get("text", "")) for r in v.reasons],
                                         "sources": live.sources_for(p.clause_ids)}  # final order 61
                                        for p, v in result.verdicts],
            "held_for_a_person": result.pending is not None}


def _cookies(header: str) -> dict[str, str]:
    jar = {}
    for part in header.split(";"):
        name, sep, value = part.strip().partition("=")
        if sep:
            jar[name] = value
    return jar


def _basic_password(header: str) -> bytes:
    """The password of an `Authorization: Basic` header (any user name); b"" when the header is not one."""
    scheme, _, token = header.strip().partition(" ")
    if scheme.lower() != "basic":
        return b""
    try:
        decoded = base64.b64decode(token.strip(), validate=True)
    except (ValueError, binascii.Error):
        return b""
    return decoded.partition(b":")[2]


def _json(value: Any) -> tuple[int, str, bytes]:
    return 200, "application/json; charset=utf-8", json.dumps(value, ensure_ascii=False).encode("utf-8")


async def _read_body(headers: dict[str, str], receive: Callable) -> dict[str, Any]:
    """At most BODY_MAX bytes, refused before anything is read as JSON; the body must be one JSON object."""
    try:
        declared = int(headers.get("content-length", "0") or 0)
    except ValueError:
        raise Refusal(400, "bad_request") from None
    if declared > BODY_MAX:
        raise Refusal(413, "too_big")
    raw, more = b"", True
    while more:
        message = await receive()
        if message["type"] == "http.disconnect":
            raise Refusal(400, "bad_request")
        raw += message.get("body", b"")
        more = message.get("more_body", False)
        if len(raw) > BODY_MAX:
            raise Refusal(413, "too_big")
    if not raw.strip():
        return {}
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise Refusal(400, "bad_request") from None
    if not isinstance(value, dict):
        raise Refusal(400, "bad_request")
    return value


# --- command line ---------------------------------------------------------------------------------------------------

def run_server(app: App, host: str, port: int) -> None:
    import uvicorn

    # no access log: it would print each visitor's address and each chat's id
    uvicorn.run(app, host=host, port=port, access_log=False, log_level="warning", proxy_headers=False,
                server_header=False, lifespan="on")


def _cli(args) -> int:
    from onyx import model as model_mod

    sandbox, ours = bool(getattr(args, "sandbox", False)), bool(getattr(args, "live", False))
    public = bool(getattr(args, "public", False))
    if sandbox and ours:
        print("--sandbox and --live: choose one; not started")
        return 2
    if sandbox and not args.out:
        print("--sandbox needs --out (a folder of Sandbox logs only); not started")
        return 2
    passcode = staff_passcode()
    if public and sandbox:
        print("--public is refused on the ITU Sandbox model; not started")
        return 2
    if public and (passcode is None or len(passcode) < PASSCODE_MIN):
        print(f"--public needs ONYX_STAFF_PASSCODE set ({PASSCODE_MIN} characters or more); not started")
        return 2
    site = site_passcode()  # final order 41: the door in front of the whole site
    if public and (site is None or len(site) < SITE_PASSCODE_MIN):
        print(f"--public needs ONYX_SITE_PASSCODE set ({SITE_PASSCODE_MIN} characters or more); not started")
        return 2
    if public and site == passcode:
        print("--public needs ONYX_SITE_PASSCODE different from ONYX_STAFF_PASSCODE; not started")
        return 2
    judges = int(getattr(args, "judges", 0))  # final order 50 v2
    key = judge_key() if judges else None
    refused = judge_refusal(judges, key, passcode, site)
    if refused is not None:
        print(refused)
        return 2
    chat_usd = float(getattr(args, "chat_usd", live.SPEND_CAP_USD))
    if not 0 < chat_usd <= args.day_usd:
        print(f"--chat-usd must be more than 0 and at most --day-usd ({args.day_usd:g}); not started")
        return 2
    settings = Settings(out=Path(args.out or "runs/local/app"), mode="sandbox" if sandbox else "live" if ours else "mock",
                        public=public, visitor_chats=args.visitor_chats, visitor_messages=args.visitor_messages,
                        day_chats=args.day_chats, day_usd=args.day_usd, runs_link=args.runs_link,
                        chat_usd=chat_usd)
    provider = model_mod.SANDBOX_PROVIDER if sandbox else ""
    other = live.folder_providers(settings.out) - {provider}
    if other:
        print(f"{settings.out} holds logs of another provider ({', '.join(sorted(p or 'our key' for p in other))}); "
              "not started")
        return 2
    try:
        app = App(settings, passcode=passcode, echo=print, site_passcode=site, judges=judges, judge_key=key)
    except model_mod.MissingModelKey as missing:
        print(missing)
        return 2
    except Exception as refused:  # noqa: BLE001 - one line, no traceback (the index is missing or stale)
        print(f"{type(refused).__name__}: {refused}")
        return 2
    host = "0.0.0.0" if public else "127.0.0.1"
    print(f"Mizan demo server (SYNTHETIC operator and subscribers), {settings.mode} model; logs in {settings.out}; "
          f"http://{'<this host>' if public else '127.0.0.1'}:{args.port}/ (customer), /staff (staff)")
    if passcode is None:
        print("No ONYX_STAFF_PASSCODE set: the staff page refuses every sign-in.")
    run_server(app, host, args.port)
    return 0


def register(subparsers) -> None:
    parser = subparsers.add_parser("serve", help="the demo server: customer chat and staff page (final order 25a)")
    parser.add_argument("--live", action="store_true", help="call the real model on our key (costs money)")
    parser.add_argument("--sandbox", action="store_true", help="call the ITU Sandbox model (needs --out)")
    parser.add_argument("--out", help="the log folder (default runs/local/app/)")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--public", action="store_true",
                        help="listen on every address (needs a staff passcode of 12+ characters and a different site "
                             "passcode of 8+; not on the Sandbox)")
    parser.add_argument("--visitor-chats", type=int, default=3, help="new chats per visitor per UTC day")
    parser.add_argument("--visitor-messages", type=int, default=30, help="messages per visitor per UTC day")
    parser.add_argument("--day-chats", type=int, default=40, help="new chats per UTC day, whole server")
    parser.add_argument("--day-usd", type=float, default=5.0, help="spend per UTC day, whole server, our key")
    parser.add_argument("--chat-usd", type=float, default=live.SPEND_CAP_USD, help="spend per chat, our key")
    parser.add_argument("--runs-link", default=RUNS_LINK, help="the recorded runs page named in a cap notice")
    parser.add_argument("--judges", type=int, default=0,
                        help=f"judge places for the judges' link /j/<ONYX_JUDGE_KEY>, 0 to {JUDGES_MAX} (default 0: no "
                             "link)")
    parser.set_defaults(func=_cli)
