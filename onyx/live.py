"""The live chat engine (final order 5, parts B to E, G and H.7): one LiveSession per chat, made from one demo subscriber
(onyx/data/demo.json) and a language. It drives the existing Coordinator, under the tool_fields gate version and prompt
v6, one step per typed message (from the subscriber, to care), so staged release, the gate and the hash-chained log
work as they do for a scenario. SYNTHETIC operator, subscribers and numbers.

What code does, never the model:
- the first line of every session (an automated system is answering), logged, then `automated_disclosure_logged`;
- every fact: the account record at session start, `channel`, `trust_level` (the coordinator, from the sign-in
  record), the OTP and the terms (session calls, never chat text), `grievance_expressed`, the complaint reference;
- what the customer sees: the `message` of an allowed act, or a fixed sentence from onyx/data/live_text.json;
- the complaint signals (part D, Fable's judgment, no research): the model's `consumer_complaint` flag, the CPR 2.1.7
  words in the typed message (onyx/terms.py complaint_hits), and `file_complaint()`. Any one hands the chat to the
  first person on shift with a reference number and the time-frame; the care model is not called again;
- the mask (part G, Fable's judgment, no research): runs of 7 or more digits and email addresses, before the model
  or the log see a typed message; under `sent_by_code` (final order 14i) also the signed-in subscriber's name (whole)
  and number. It does not catch other names, street addresses, or another number written with spaces or dashes
  between its digits;
- the caps: spend per session (cost.guard before every model call), message length, and 5 `no_act` replies in a row.

Every session call is logged as a `session_call` event before it runs, so `replay` re-drives the session offline with
the recorded model replies and must reach the same gate decisions.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import tempfile
import time
import traceback
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from onyx import audit, cost, data, gate, identifiers, kb, terms, tools
from onyx.agents.base import ACTS_PROMPTS, CONVERSATION_CAP, PROMPT_V6_8, Proposal
from onyx.coordinator import (REASK_SUFFIX, WITHDRAWN_SCOPE, Coordinator, StepResult, check_acts_pair,
                              live_text)
from onyx.model import Messages, Model, ModelResponse, Tools

SPEND_CAP_USD = 0.50  # per session, checked before every model call (part G.2)
MAX_CHARS = 1000  # per typed message (part G.2)
NO_ACT_CAP = 5  # no_act replies in a row; the next message gets the cap sentence (addendum H.7)
DIGITS = re.compile(r"\d{7,}")  # \d is any Unicode digit, so Arabic-Indic runs are caught too
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
MASKS = {"number": "[number removed]", "email": "[email removed]"}
COMPLAINT = "consumer complaint"  # args.reason of the coordinator's hand-over on a complaint
CAP_HIT = "cap reached"  # the same, on a hit cap
PERSON_ASKED = "customer asked for a person"  # the same, on asks_for_person (final order 11, prompt v6.2)
NOT_CARRIED_OUT = "the chat was handed to a person at the customer's request"
ACK_RULE, CONCLUDE_RULE = "cpr-26-13-3-written", "cpr-26-14-2"  # a chat is written (rules.json language_note)
QUIET = {"message", "rationale", "consumer_complaint", "language", "automated", "deadline",
         "denies_recorded_act"}  # not part of "the act" (the last: final order 21, a declaration about the message)
LIVE_TIMEOUT = 30.0  # final order 20, part C: seconds per attempt, live chat only (order 15: median 9.0 s, max 17.1 s)
LIVE_ATTEMPTS = 2  # the same; scenario and batch runs keep model.ATTEMPTS (4) and 600 s
LOG_CLOSED = "the log could not be written; this chat is closed"  # final order 20, part D: the operator's one line
REPO = Path(__file__).resolve().parents[1]
TURN_FAILED = "turn failed"  # final order 24, D: args.reason of the hand-over after a failed turn (gate.HANDOVER_WHY)
COUNTER_FILE = "complaint-counter.txt"  # final order 24, C.2: one complaint counter per log folder
COUNTER_LOCK = "complaint-counter.lock"
LOCK_WAIT_S = 10.0
# Final order 25b-1 (Fable, 2026-11-26), under the flag agreed_sentences: the agreed customer sentences.
REFUSED_BY_STAFF = "staff refused the request"  # args.reason of the hand-over a refusal opens (ruling 6)
AFTER_CLOSE = "the customer wrote after the case was closed"  # final order 46: the hand-over a message after a close opens
NO_REPLY_YET = "no person has replied to the customer in this chat"  # final order 46: a close refused for it
OWNED_BY = "this case is with {owner}, who replied first"  # final order 72: a reply or close by another name, refused
NO_REPLY_TO_SHOW = "no reply to show"  # the hand-over behind sentence 9 when nothing was shown (order 25b-1b, B)
V2_NAMES = {"spend_cap": "limit", "no_act_cap": "limit"}  # old sentence name: its agreed sentence (the rest keep theirs)
OTP_WAIT, TERMS_WAIT = "an OTP completed", "acceptance of the terms"  # the consent gate's hold texts (fit check 3)
UNIT_FORMS = {"business day": "business days", "business days": "business days", "day": "days", "days": "days"}
ISOLATE = ("⁨", "⁩")  # first strong isolate, pop directional isolate (strings file, people)
LATIN_RUN = re.compile(r"[A-Za-z0-9\-]*[A-Za-z][A-Za-z0-9\-]*")
SALE_DONE_SOURCE = "onyx/data/live_text.json sentences_v2.sale_done"


def live_settings() -> dict[str, Any]:
    """Final order 24, A: the settings every live session starts with, in one place. LiveSession's defaults and `onyx
    chat` read them. They equal the recorded final runs' (the order 21 and 23 check runs: retriever ctx2-bge-m3, care
    prompt v6.6 with acts_record, adviser_reads_all with adviser_reads_reasons, every by-code and re-ask flag on), except
    the fields in RULED_DIFFERENT: authority_hold off (Fable, 2026-11-25, ruling 2), sent_by_code on in live only
    (order 14i), gap_sweep off in both. Final order 26: reply_follows_message on in live only (a recorded run has one
    language by construction). Final order 28: lead_in on in live only (every recorded run was made without it).
    Final order 25e: care prompt v6.7 in live only (every recorded run was made on v6.6 or earlier). Final order 29:
    adviser_channel on in live only (every recorded run and earlier log was made without it). Final order 30:
    deadline_rule_resolve on in live only (every recorded run and earlier log was made without it). Final order 33:
    care prompt v6.8 in live only (every recorded run was made on v6.6 or earlier). Final order 36: answer_beside_gap
    on in live only (every recorded run and earlier log was made without it). Final order 38b: one_handover on in live
    only (every recorded run and earlier log was made without it). Final order 46: case_close on in live only, and
    only beside one_handover (every recorded run and earlier log was made without it). Final order 72: case_owner on in
    live only (every recorded run and earlier log was made without it)."""
    return {"retriever": "ctx2-bge-m3", "prompt": PROMPT_V6_8, "acts_record": True,
            "adviser_reads_all": True, "adviser_reads_reasons": True,
            "dates_by_code": True, "facts_by_code": True, "message_by_code": True, "notice_by_code": True,
            "data_by_code": True, "notice_reask": True, "message_reask": True, "reask_same_act": True,
            "reply_price_by_code": True, "reask_price_line": True, "cancel_by_subscriber": True,
            "complaint_to_subscriber": True,
            "authority_hold": False, "sent_by_code": True, "gap_sweep": False,
            "reply_follows_message": True, "lead_in": True, "adviser_channel": True, "deadline_rule_resolve": True,
            "agreed_sentences": True,  # final order 25b-1, ruling 1: live only
            "answer_beside_gap": True,  # final order 36: live only
            "one_handover": True,  # final order 38b: live only (LiveSession's own default is off)
            "case_close": True,  # final order 46: live only, needs one_handover (LiveSession's own default is off)
            "case_owner": True}  # final order 72: live only (LiveSession's own default is off)


SETTINGS = live_settings()
# Final order 24, A.3: the only run_start fields where a live session may differ from a recorded run. The flags ruled
# different, then the fields that name the session itself: its source, kind, subscriber, caps, provider and the run.
RULED_DIFFERENT = ("authority_hold", "sent_by_code", "gap_sweep", "reply_follows_message", "lead_in",
                   "adviser_channel",  # final order 29
                   "deadline_rule_resolve",  # final order 30
                   "agreed_sentences",  # final order 25b-1
                   "answer_beside_gap",  # final order 36
                   "one_handover",  # final order 38b
                   "case_close",  # final order 46
                   "case_owner",  # final order 72
                   "guest_staff",  # final order 50 v2: the judge names, live only, from the server's --judges
                   "prompt",  # final orders 25e, 33: live on care v6.8, every recorded run on v6.6 or earlier
                   "source", "session", "subscriber", "spend_cap_usd", "max_chars", "no_act_cap", "conversation_cap",
                   "provider", "run")


def named_retriever(name: str) -> Any:
    """The retriever a recorded run builds from its name (onyx/retrieval.py), imported when first needed."""
    from onyx import retrieval

    return retrieval.named_retriever(name)


def live_retriever() -> Any:
    """Final order 24, A.6: the live session searches the measured index, as the recorded runs do."""
    return named_retriever(SETTINGS["retriever"])


def live_sandbox_model():
    """Final order 24, B: the ITU Sandbox model for `onyx chat --sandbox`, from the process environment only, with the
    live chat's short clock (final order 20, part C)."""
    from onyx import model as model_mod

    sandbox = model_mod.from_sandbox_env()
    sandbox.timeout, sandbox.attempts = LIVE_TIMEOUT, LIVE_ATTEMPTS
    return sandbox


def folder_providers(folder: Path) -> set[str]:
    """The provider of every log's run_start in a folder (its gaps/ left out); a run_start without one is ours ("")."""
    found = set()
    for path in sorted(folder.rglob("*.jsonl")) if folder.exists() else []:
        if "gaps" in path.relative_to(folder).parts:
            continue
        with path.open(encoding="utf-8") as f:
            line = f.readline()
        first = json.loads(line) if line.strip() else {}
        if first.get("action") == "run_start":
            found.add((first.get("new_value") or {}).get("provider") or "")
    return found


def next_reference_number(folder: Path) -> int:
    """Final order 24, C.2: one complaint counter for every session whose log sits in this folder, kept in
    COUNTER_FILE, read and raised under a lock file. A missing file starts at 1."""
    folder.mkdir(parents=True, exist_ok=True)
    lock, counter = folder / COUNTER_LOCK, folder / COUNTER_FILE
    waited = 0.0
    while True:
        try:
            handle = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            if waited >= LOCK_WAIT_S:
                raise TimeoutError(f"{lock}: held for {LOCK_WAIT_S:.0f} s; no reference issued") from None
            time.sleep(0.05)
            waited += 0.05
    try:
        last = int(counter.read_text(encoding="utf-8").strip() or 0) if counter.exists() else 0
        counter.write_text(f"{last + 1}\n", encoding="utf-8", newline="\n")
        return last + 1
    finally:
        os.close(handle)
        lock.unlink()


class LogUnwritable(RuntimeError):
    """Final order 20, part D: a failed turn could not be logged. The chat closes; nothing more goes to the model."""


def live_model(path: str | Path = ".env"):
    """Final order 20, part C: the live chat's model, with its short clock. from_env elsewhere is unchanged."""
    from onyx import model as model_mod

    return model_mod.from_env(path, timeout=LIVE_TIMEOUT, attempts=LIVE_ATTEMPTS)


def keep_old_log(out: Path) -> Path | None:
    """Final order 20, part E: an existing session log is renamed <name>.<YYYYMMDD-HHMMSS>.jsonl (its last-modified
    time), never deleted or overwritten. Returns the kept path, or None when there was no log."""
    if not out.exists():
        return None
    stamp = datetime.fromtimestamp(out.stat().st_mtime).strftime("%Y%m%d-%H%M%S")
    kept, n = out.with_name(f"{out.stem}.{stamp}.jsonl"), 1
    while kept.exists():  # two restarts in the same second: never overwrite
        n += 1
        kept = out.with_name(f"{out.stem}.{stamp}-{n}.jsonl")
    out.rename(kept)
    return kept


def _where(error: BaseException) -> str:
    """The last frame's file and line, the file relative to the repo when inside it. Never the error's text."""
    frames = traceback.extract_tb(error.__traceback__)
    if not frames:
        return ""
    path = Path(frames[-1].filename)
    try:
        name = path.resolve().relative_to(REPO).as_posix()
    except ValueError:
        name = path.name
    return f"{name}:{frames[-1].lineno}"


def mask(text: str, ids: dict[str, str] | None = None) -> tuple[str, list[str]]:
    """The text with digit runs and email addresses replaced by a marker, and which kinds were found (part G.1). With
    the signed-in subscriber's identifiers (final order 14i, live session only), those after: "name", "msisdn"."""
    found = []
    if EMAIL.search(text):
        text, found = EMAIL.sub(MASKS["email"], text), found + ["email"]
    if DIGITS.search(text):
        text, found = DIGITS.sub(MASKS["number"], text), found + ["number"]
    if ids:  # after the email and digit masks, so an address holding the name is still masked as an email
        text, counts = identifiers.replace(text, ids)
        found += list(counts)
    return text, found


def turn_language(typed: str, current: str) -> tuple[str, float, float]:
    """Final order 26, ruling 3: the language of one typed message, from its letters as typed (before the mask), and
    the Arabic and Latin shares of its letters (gate.letter_shares). Arabic share at or above gate.LANGUAGE_SHARE:
    Arabic. Else any Latin letter: English. Else (digits, signs, no letters): `current` is kept."""
    arabic, latin = gate.letter_shares(typed)
    if arabic >= gate.LANGUAGE_SHARE:
        return "ar", arabic, latin
    if latin > 0:
        return "en", arabic, latin
    return current, arabic, latin


def complaint_forms() -> list[dict[str, Any]]:
    return live_text()["complaint_words"]["forms"]


# --- final order 25b-1: the agreed sentences' parts, filled by code ---------------------------------------------------

def unit_text(n: Any, unit: str, lang: str) -> str:
    """The unit text for a number (A.3): the forms in live_text.json unit_forms, picked from the number (English 1 and
    other; Arabic 1, 2, 3 to 10, 11 and up)."""
    n = int(n)
    if n < 1:
        raise ValueError(f"{n}: no unit form below 1")
    forms = live_text()["unit_forms"][UNIT_FORMS[unit]][lang]
    key = ("1" if n == 1 else "other") if lang == "en" else \
        "1" if n == 1 else "2" if n == 2 else "3-10" if n <= 10 else "11+"
    return forms[key].format(n=n)


def isolate(text: str) -> str:
    """Every Latin run inside a direction isolate, for an Arabic line (A.4)."""
    return LATIN_RUN.sub(lambda m: ISOLATE[0] + m.group() + ISOLATE[1], text)


def display_person(name: str, lang: str) -> str:
    """A roster name as a line shows it (A.4). English: as it is. Arabic: a name of the pattern becomes the Arabic form
    with its code isolated; any other name is shown as it is, its Latin runs isolated. Display only."""
    if lang != "ar":
        return name
    people = live_text()["people"]
    head, _, tail = people["roster_pattern_en"].partition("{code}")
    match = re.fullmatch(re.escape(head) + r"(\S+)" + re.escape(tail), name)
    if match is None:
        return isolate(name)
    return people["roster_ar"].format(code=isolate(match.group(1)))


def display_reference(reference: str, lang: str) -> str:
    """A complaint reference as a line shows it (A.4): in Arabic, ' (synthetic)' becomes ' (وهمي)' and the reference
    is isolated. Display only: the log's reference is not changed."""
    if lang != "ar":
        return reference
    people = live_text()["people"]
    suffix = people["reference_suffix_en"]
    if reference.endswith(suffix):
        return isolate(reference[:-len(suffix)]) + people["reference_suffix_ar"]
    return isolate(reference)


def block_reason(verdict: gate.Verdict, lang: str) -> str:
    """Sentence 5's reason (ruling 7). Fit check 5: the verdict does not mark which finding decided, and a deciding gate
    may cite no clause, so code cannot tell which gate blocked from what live.py holds: `general` for every block."""
    return live_text()["block_reasons"]["general"][lang]


def catalogue_item(sku: Any) -> dict[str, Any]:
    """The catalogue entry of a sku (onyx/data/demo.json). KeyError when there is none."""
    for item in tools.demo()["catalogue"]:
        if item.get("sku") == sku:
            return dict(item)
    raise KeyError(f"{sku}: not in the catalogue")


def term_text(item: dict[str, Any], lang: str) -> str:
    """The sale's term (strings file sale_term): once with term_days, or monthly. Any other shape: ValueError."""
    terms_ = live_text()["sale_term"]
    if item.get("recurring") is False and item.get("term_days"):
        return terms_["once"][lang].format(days=unit_text(item["term_days"], "days", lang))
    if item.get("recurring") is True and item.get("period") == "monthly":
        return terms_["monthly"][lang]
    raise ValueError(f"{item.get('sku')}: a catalogue shape the strings file does not cover")


def price_text(value: Any) -> str:
    return f"{value:g}" if isinstance(value, float) else str(value)


def offer(item: dict[str, Any], lang: str) -> dict[str, str]:
    """The offer box's rows for a catalogue entry, in the chat's language (B.3)."""
    return {"item": item[f"name_{lang}"], "price": price_text(item["price_aed"]), "term": term_text(item, lang)}


def sale_done_text(item: dict[str, Any], lang: str) -> str:
    """Sentence 11, built by code from the catalogue entry (ruling 5)."""
    return live_text()["sentences_v2"]["sale_done"][lang].format(item=item[f"name_{lang}"],
                                                                  price=price_text(item["price_aed"]),
                                                                  term=term_text(item, lang))


def hold_needs(verdict: gate.Verdict) -> list[str]:
    """What a sale hold waits for from the customer, read from the verdict's reasons as _why reads them: "terms" and
    "code", in that order (ruling 2)."""
    texts = " ".join(r.get("text", "") for r in verdict.reasons)
    return [need for need, words in (("terms", TERMS_WAIT), ("code", OTP_WAIT)) if words in texts]


def hold_sentence(verdict: gate.Verdict) -> str:
    """Ruling 2: the acceptance missing, sentence 3; else only the code, sentence 2; else sentence 4."""
    needs = hold_needs(verdict)
    return "accept_terms" if "terms" in needs else "enter_code" if "code" in needs else "needs_approval"


class GuardedModel:
    """The session's model: cost.guard runs before every call (part G.2). It prices a call from this session's own
    log folder (onyx/cost.py: the medians of recorded live calls there, else the prompt's size at 4 bytes a token), and
    refuses one that would take the session past its cap: cost.SpendRefused, and no call is made. Reading all of
    runs/ takes about 4 seconds, too slow before every call, so the folder is the session's own."""

    def __init__(self, inner: Model, price_as: str, cap_usd: float, spent: Callable[[], float], spend_root: Path,
                 notes: list[str], priced: bool = True) -> None:
        self.inner, self.price_as, self.cap_usd, self.spent = inner, price_as, cap_usd, spent
        self.spend_root, self.notes = spend_root, notes
        self.priced = priced  # final order 24, B: False on the Sandbox road, capped by count (order 19 stop 1 answer)
        self.outgoing: Callable[[str, Messages], Messages] | None = None  # final order 14i: the scrub and the log

    @property
    def model(self) -> str:
        return getattr(self.inner, "model", "")

    def complete(self, request_id: str, messages: Messages, tools: Tools = None) -> ModelResponse:
        if self.outgoing is not None:  # final order 14i: the guard prices what is sent, scrubbed
            messages = self.outgoing(request_id, messages)
        if self.priced:
            size = len(json.dumps([messages, tools], ensure_ascii=False).encode("utf-8"))
            left = round(self.cap_usd - self.spent(), 6)
            cost.guard(self.price_as, cost.Plan(1, [size]), max_usd=left, spend_root=self.spend_root,
                       out=self.notes.append)
        return self.inner.complete(request_id, messages, tools)


@dataclass
class Case:
    """A held act, a stopped act or a hand-over, waiting for a person (part E.1, E.6)."""
    id: str
    kind: str  # hold, block, handover, complaint
    proposal: Proposal
    verdict: gate.Verdict
    request_id: str
    release: Any = None  # the coordinator's Release the act answered (to send it to the gate again)
    given: list[str] = field(default_factory=list)  # the clauses the agent was given (what the gate counts)
    status: str = "open"  # open, released, refused, carried_out, superseded, withdrawn, closed (final order 46)


class LiveSession:
    def __init__(self, subscriber_id: str, lang: str, model: Model, retriever: Any, log_path: str | Path,
                 gaps_dir: str | Path | None = None, spend_cap_usd: float = SPEND_CAP_USD, max_chars: int = MAX_CHARS,
                 price_as: str | None = None, otp: Callable[[], str] | None = None, source: str = "chat",
                 prompt: str = SETTINGS["prompt"], adviser_reads_all: bool = SETTINGS["adviser_reads_all"],
                 dates_by_code: bool = SETTINGS["dates_by_code"], facts_by_code: bool = SETTINGS["facts_by_code"],
                 message_by_code: bool = SETTINGS["message_by_code"], notice_by_code: bool = SETTINGS["notice_by_code"],
                 data_by_code: bool = SETTINGS["data_by_code"], sent_by_code: bool = SETTINGS["sent_by_code"],
                 notice_reask: bool = SETTINGS["notice_reask"], message_reask: bool = SETTINGS["message_reask"],
                 reask_same_act: bool = SETTINGS["reask_same_act"],
                 reply_price_by_code: bool = SETTINGS["reply_price_by_code"],
                 reask_price_line: bool = SETTINGS["reask_price_line"],
                 cancel_by_subscriber: bool = SETTINGS["cancel_by_subscriber"],
                 complaint_to_subscriber: bool = SETTINGS["complaint_to_subscriber"],
                 adviser_reads_reasons: bool | None = None, acts_record: bool | None = None,
                 authority_hold: bool = SETTINGS["authority_hold"],
                 retriever_name: str | None = SETTINGS["retriever"], provider: str | None = None,
                 reply_follows_message: bool = SETTINGS["reply_follows_message"],
                 lead_in: bool = SETTINGS["lead_in"],
                 adviser_channel: bool = SETTINGS["adviser_channel"],
                 deadline_rule_resolve: bool = SETTINGS["deadline_rule_resolve"],
                 agreed_sentences: bool = SETTINGS["agreed_sentences"],
                 answer_beside_gap: bool = SETTINGS["answer_beside_gap"],
                 one_handover: bool = False, case_close: bool = False,
                 guest_staff: tuple[str, ...] = (), case_owner: bool = False) -> None:
        """Final order 24, A: the defaults are live_settings(). adviser_reads_reasons follows adviser_reads_all and
        acts_record follows the v6.6 prompt when not set, as before. retriever_name is written on run_start as a
        recorded run writes it (None: not written, for the replay of an older log). provider (B): the Sandbox road; the
        USD guard is not run (order 19 stop 1 answer) and a folder holding logs of another provider is refused."""
        # final order 21: on with care prompt v6.6 (the default) unless set; a mismatch is refused before the log opens
        if case_close and not one_handover:  # final order 46, step 2: refused before the log opens
            raise ValueError("case_close needs one_handover: a case is closed only after a person has the chat; "
                             "nothing written")
        acts_record = prompt in ACTS_PROMPTS if acts_record is None else acts_record  # v6.7 as v6.6 (order 25e)
        check_acts_pair(True, prompt, acts_record)
        demo = tools.demo()
        if subscriber_id not in demo["subscribers"]:
            raise ValueError(f"{subscriber_id}: not a demo subscriber ({', '.join(demo['subscribers'])})")
        record = demo["subscribers"][subscriber_id]
        self.subscriber_id, self.lang, self.max_chars = subscriber_id, lang, max_chars
        self.text = live_text()
        self.log_path = Path(log_path)
        other = folder_providers(self.log_path.parent) - {provider or ""}
        if other:  # final order 24, B.2, as order 19 does for runs: one provider per folder, refused before the log
            raise ValueError(f"{self.log_path.parent} holds logs of another provider "
                             f"({', '.join(sorted(p or 'our key' for p in other))}); nothing written")
        self.recorded_references: list[str] | None = None  # final order 24, C.3: set by replay_session only
        self.reply_follows_message = reply_follows_message  # final order 26
        self.adviser_channel = adviser_channel  # final order 29: the adviser is told the channel on a staff question
        self.agreed_sentences = agreed_sentences  # final order 25b-1: the agreed customer sentences
        self.one_handover = one_handover  # final order 38b: one hand-over per chat, a person's reply takes the chat
        self.staff_names: dict[int, str] = {}  # final order 38b, D: a staff line's display name, beside the chat
        self.staff_has_chat: str | None = None  # final order 38b, B: the person whose reply took the chat
        self.case_close = case_close  # final order 46: a person on shift closes a hand-over or complaint case
        self.guest_staff = tuple(guest_staff)  # final order 50 v2: names on shift in every chat; no model reads them
        self.case_owner = case_owner  # final order 72: the first accepted staff reply owns the chat until the last close
        self.case_owner_name: str | None = None  # final order 72: that person, or no one
        self.preferred_language = record["subscriber"].get("preferred_language")
        self.recorded_languages: list[dict[str, Any]] | None = None  # final order 26, C: set by replay_session only
        self.notes: list[str] = []  # the guard's estimate lines
        price_as = price_as or getattr(model, "model", "")
        self.spend_cap_usd = spend_cap_usd
        guarded = GuardedModel(model, price_as, spend_cap_usd, self.spent_usd, self.log_path.parent, self.notes,
                               priced=provider is None)
        scenario = {"id": f"chat-{subscriber_id}", "subscriber_id": subscriber_id, "channel": demo["operator"]["channel"],
                    "subscriber": dict(record["subscriber"]), "account": dict(record["account"]),
                    "catalogue": {"items": tools.shown_catalogue()}, "steps": []}
        self.coordinator = Coordinator(scenario, guarded, retriever, self.log_path,
                                       gaps_dir=gaps_dir or self.log_path.parent / "gaps", lang=lang, tool_fields=True,
                                       prompt=prompt, adviser_reads_all=adviser_reads_all,
                                       authority_hold=authority_hold,  # final order 24: off in live (ruling 2)
                                       dates_by_code=dates_by_code,  # final order 14b: on for every new session
                                       facts_by_code=facts_by_code,  # final order 14e: on for every new session
                                       message_by_code=message_by_code,  # final order 14f: the same
                                       notice_by_code=notice_by_code,  # final order 14g: the same
                                       data_by_code=data_by_code,  # final order 14h: the same
                                       sent_by_code=sent_by_code,  # final order 14i: on in the live session only
                                       notice_reask=notice_reask,  # final order 14k: on for every new session
                                       message_reask=message_reask,  # final order 17a: on for every new session
                                       reask_same_act=reask_same_act,  # final order 17a, amendment 1: the same
                                       reply_price_by_code=reply_price_by_code,  # final order 17c: the same
                                       reask_price_line=reask_price_line,  # final order 17e: the same
                                       cancel_by_subscriber=cancel_by_subscriber,  # final order 17f: the same
                                       complaint_to_subscriber=complaint_to_subscriber,  # final order 17f
                                       # final order 18: on wherever adviser_reads_all is, unless set False
                                       adviser_reads_reasons=(adviser_reads_all if adviser_reads_reasons is None
                                                              else adviser_reads_reasons),
                                       acts_record=acts_record,  # final order 21
                                       lead_in=lead_in,  # final order 28: the adviser alone
                                       deadline_rule_resolve=deadline_rule_resolve,  # final order 30
                                       answer_beside_gap=answer_beside_gap)  # final order 36
        if sent_by_code:
            guarded.outgoing = self.coordinator.outgoing
        self.ids = identifiers.of(self.coordinator.record) if sent_by_code else None
        self.log = self.coordinator.log
        self.n = 0
        self.conversation: list[dict[str, str]] = []  # this chat only: nothing carries from one session to the next
        self.cases: list[Case] = []
        self.with_staff = False  # a complaint or a hit cap: the care model is not called for the customer again
        self.no_act_streak = 0
        self._otp = otp or (lambda: f"{secrets.randbelow(10 ** 6):06d}")
        self._code: str | None = None
        self.price_as = price_as
        named = {} if retriever_name is None else {"retrieval": "kb_main", "retriever": retriever_name}  # order 24
        self.coordinator.start(source=source, session="live", subscriber=subscriber_id, prompt_version=prompt,
                               model=guarded.model, spend_cap_usd=spend_cap_usd, max_chars=max_chars,
                               no_act_cap=NO_ACT_CAP, conversation_cap=CONVERSATION_CAP, **named,
                               **({"reply_follows_message": True} if reply_follows_message else {}),
                               **({"adviser_channel": True} if adviser_channel else {}),  # final order 29
                               **({"agreed_sentences": True} if agreed_sentences else {}),  # final order 25b-1
                               **({"one_handover": True} if one_handover else {}),  # final order 38b
                               **({"case_close": True} if case_close else {}),  # final order 46
                               **({"guest_staff": list(self.guest_staff)} if self.guest_staff else {}),  # order 50 v2
                               **({"case_owner": True} if case_owner else {}),  # final order 72
                               **({"provider": provider} if provider is not None else {}))
        self._open()

    # --- the start of a session (B.4, C.2, C.4) -----------------------------------------------------------------

    def _open(self) -> None:
        c = self.coordinator
        c.write_fact("channel", c.channel, "onyx/data/demo.json operator.channel", "the session's channel (C.4)")
        if not c.facts.get("human_agents_on_shift"):
            c.write_fact("human_agents_on_shift", list(tools.demo()["operator"]["human_agents_on_shift"]),
                         "onyx/data/demo.json operator.human_agents_on_shift",
                         "the account record names no one on shift: the operator's roster")
        # Ruling on interim 9 (2026-11-20) question 3: the required level is the operator's policy, written by code in a
        # live session only (a scenario run gets it with its step). A session with no sign-in record still has no
        # trust_level, so it is still held.
        required = tools.demo()["operator"]["required_trust_level"].get(c.channel)
        if required:
            c.write_fact("verification_level_set_by_adviser", required,
                         f"onyx/data/demo.json operator.required_trust_level.{c.channel}",
                         "the operator's policy for disclosing a subscriber's own information on this channel")
        table = "sentences_v2" if self.agreed_sentences else "sentences"  # final order 25b-1: sentence 1
        opening = self.text[table]["opening"][self.lang]
        self.log.append({"actor": "coordinator", "action": "automated_disclosure", "entity_type": "session",
                         "entity_id": c.sid, "new_value": {"sentence": opening},
                         "source": f"onyx/data/live_text.json {table}.opening",
                         "reason": "the first line of every session is written by code: an automated system is answering"})
        c.write_fact("automated_disclosure_logged", True, "onyx/live.py LiveSession._open",
                     "the opening line was sent and logged")
        self.opening = opening
        self.conversation.append({"from": "assistant", "text": opening})

    # --- what the customer sees ---------------------------------------------------------------------------------

    def _say(self, text: str, actor: str = "coordinator", source: str = "onyx/data/live_text.json") -> str:
        self.log.append({"actor": actor, "action": "message_to_customer", "entity_type": "session",
                         "entity_id": self.coordinator.sid, "new_value": {"text": text}, "source": source})
        staff = actor not in {"coordinator", "care"}
        if staff and self.one_handover:  # final order 38b, D: the name sits beside the chat, never in what a model reads
            self.staff_names[len(self.conversation)] = display_person(actor, self.lang)
        self.conversation.append({"from": "staff" if staff else "assistant", "text": text})
        return text

    def line_names(self) -> dict[str, str]:
        """Final order 38b, D: under one_handover, each staff line's person's display name, keyed by the line's place in
        the conversation (as text, a JSON key). The pages show it beside the line; the conversation and its lines are
        never changed, so no model request carries it. {} with the switch off. Reads only."""
        return {str(i): name for i, name in sorted(self.staff_names.items())}

    def _sentence(self, name: str, lang: str | None = None, **values: Any) -> str:
        """A fixed sentence in the chat's language (or `lang`). Under agreed_sentences (final order 25b-1) the agreed
        sentence of the same name, or the one V2_NAMES names; a name with none (too_long) keeps the old sentence."""
        lang = lang or self.lang
        new = V2_NAMES.get(name, name)
        if self.agreed_sentences and new in self.text["sentences_v2"]:
            return self.text["sentences_v2"][new][lang].format(**values)
        return self.text["sentences"][name][lang].format(**values)

    def _held_lines(self, verdict: gate.Verdict) -> list[str]:
        """Final order 25b-1, rulings 2 and 3: the hold's sentence. Sentence 2 says the code was sent, so code sends
        it first (otp_sent, no session_call: a replay does not send twice)."""
        name = hold_sentence(verdict)
        if name == "enter_code":
            self._make_code("sent by code before sentence 2 says it was sent (final order 25b-1, ruling 3); the code "
                            "itself is never logged")
        return [self._say(self._sentence(name), source=f"onyx/data/live_text.json sentences_v2.{name}")]

    def _why(self, verdict: gate.Verdict) -> str:
        texts = " ".join(r.get("text", "") for r in verdict.reasons)
        key = "otp" if "an OTP completed" in texts else "terms" if "acceptance of the terms" in texts else "other"
        return self.text["why"][key][self.lang]

    def _turn_language(self, typed: str, call: str) -> str:
        """Final order 26, B: the language of a typed message (turn_language), logged as one `turn_language` event
        with the two shares, never the text. On replay the recorded event is taken, in order (the logged text is
        masked, so its letters are not the typed ones)."""
        before = self.lang
        if self.recorded_languages is not None:
            recorded = self.recorded_languages.pop(0)
            lang, arabic, latin = recorded["language"], recorded["arabic_share"], recorded["latin_share"]
        else:
            lang, arabic, latin = turn_language(typed, before)
            arabic, latin = round(arabic, 4), round(latin, 4)
        self.log.append({"actor": "coordinator", "action": "turn_language", "entity_type": "session",
                         "entity_id": self.coordinator.sid,
                         "new_value": {"language": lang, "arabic_share": arabic, "latin_share": latin,
                                       "before": before, "kept": not arabic and not latin, "call": call,
                                       "preferred_language": self.preferred_language},
                         "source": "onyx/live.py turn_language",
                         "reason": "the reply follows the language of the message, read from its letters by code "
                                   "(final order 26)"})
        return lang

    def _set_language(self, lang: str) -> None:
        self.lang = self.coordinator.lang = lang

    def _call(self, call: str, **args: Any) -> None:
        self.log.append({"actor": "session", "action": "session_call", "entity_type": "session",
                         "entity_id": self.coordinator.sid, "new_value": {"call": call, **args},
                         "source": "onyx/live.py"})

    def spent_usd(self) -> float:
        """What this session's model calls cost, from each reply's usage (0 for a reply with none, as a mock's)."""
        if not self.log_path.exists():
            return 0.0
        events = [json.loads(line) for line in self.log_path.read_text(encoding="utf-8").splitlines()]
        usage = [u for u in cost.call_usage(events) if u is not None]
        return round(sum(cost.cost_usd(self.price_as, *u) or 0 for u in usage), 6)

    def _step(self, to: str, kind: str, text: str) -> dict[str, Any]:
        self.n += 1
        # final order 9, B.2: under adviser_reads_all the adviser is shown the whole chat (the coordinator keeps the
        # last 200); a question to the adviser adds no message to the chat, so nothing is cut from its end
        reads_all = to == "adviser" and self.coordinator.adviser_reads_all
        return {"n": self.n, "from": "subscriber" if to == "care" else "staff", "to": to, "kind": kind,
                f"text_{self.lang}": text, "facts": {},
                "conversation": list(self.conversation if reads_all else self.conversation[:-1])}

    # --- B: a typed message -------------------------------------------------------------------------------------

    def say(self, typed: str, recorded_masked: list[str] | None = None) -> list[str]:
        """One typed message from the customer; returns what the customer is shown, in order. recorded_masked: replay
        only, under 14i's flag: the logged text is already masked, so the kinds the mask found are the logged ones.
        Final order 20, part D: anything that goes wrong in the turn ends in no_reply and a hand-over case."""
        try:
            if self.reply_follows_message:  # final order 26: first, before the length check and the mask
                self._set_language(self._turn_language(typed, "say"))
            return self._say_turn(typed, recorded_masked)
        except LogUnwritable:
            raise
        except Exception as error:  # noqa: BLE001 - final order 20: the live chat never ends in a traceback
            return self.turn_failed(error)

    def turn_failed(self, error: BaseException) -> list[str]:
        """Final order 20, part D: one `turn_failed` event (the class name and the last frame, never the message text,
        which may carry subscriber words), a hand-over case opened as the model-down path opens one, and no_reply. If
        that cannot be written either: LogUnwritable, and the chat closes."""
        try:
            self.log.append({"actor": "coordinator", "action": "turn_failed", "entity_type": "session",
                             "entity_id": self.coordinator.sid,
                             "new_value": {"error": type(error).__name__, "where": _where(error)},
                             "source": "onyx/live.py",
                             "reason": "the turn raised an error; code hands the chat to a person and the session goes "
                                       "on"})
            handed = self.coordinator.hand_over(self._step("care", "turn_failed", ""), TURN_FAILED)  # order 24, D
            self._case("handover", *handed.pending, f"{handed.inject}-coordinator")
            return [self._say(self._sentence("no_reply"))]
        except Exception:  # noqa: BLE001 - the record cannot be kept: close the chat
            raise LogUnwritable(LOG_CLOSED) from None

    def _say_turn(self, typed: str, recorded_masked: list[str] | None = None) -> list[str]:
        if len(typed) > self.max_chars:
            self._call("say", too_long=True, length=len(typed))
            return [self._say(self._sentence("too_long", max=self.max_chars))]
        text, masked = mask(typed, self.ids)
        if recorded_masked is not None and self.ids is not None:
            masked = list(recorded_masked)
        self.coordinator.masked = masked
        self._call("say", text=text, masked=masked)
        self.conversation.append({"from": "customer", "text": text})
        if self.with_staff:
            if self.one_handover:  # final order 38b, C: said once, when the chat went to staff; now taken silently
                if self.case_close and self._after_close():  # final order 46: a new case for a person, nothing said
                    handed = self.coordinator.hand_over(self._step("care", "after_close", ""), AFTER_CLOSE)
                    self._case("handover", *handed.pending, f"{handed.inject}-coordinator")
                return []
            return [self._say(self._sentence("with_staff"))]
        hits = terms.complaint_hits(text, complaint_forms())
        if hits:  # D signal 2, before any model call
            return self._complaint(f"complaint words: {', '.join(hits)}", self._step("care", "subscriber_message", text))
        if self.no_act_streak >= NO_ACT_CAP:  # H.7
            return self._cap("no_act_cap", f"{NO_ACT_CAP} no_act replies in a row",
                             self._step("care", "subscriber_message", text))
        step = self._step("care", "subscriber_message", text)
        try:
            result = self.coordinator.step(step)
        except cost.SpendRefused as refused:
            return self._cap("spend_cap", f"spend cap USD {self.spend_cap_usd:.2f}: {refused}",
                             self._step("care", "subscriber_message", text))
        if self.coordinator.facts.get("grievance_expressed") and not self.with_staff:  # D signal 1
            return self._complaint("consumer_complaint", None, result)
        if result.output is not None and result.output.asks_for_person and not self.with_staff:  # after a complaint
            return self._person(step, result)
        return self._answer(result)

    def _person(self, step: dict[str, Any], result: StepResult) -> list[str]:
        """Final order 11: the model set asks_for_person (prompt v6.2). Code hands the chat to a person and opens a
        case; the reply's own proposals are not carried out and not shown (the gate's verdicts stay in the log)."""
        request_id = f"{result.inject}-care"
        self.log.append({"actor": "coordinator", "action": "person_asked", "entity_type": "step",
                         "entity_id": request_id, "new_value": {"asks_for_person": True}, "source": "onyx/live.py",
                         "reason": "the care model set asks_for_person: code hands the chat to a person"})
        for proposal, verdict in result.verdicts:
            self.log.append({"actor": "coordinator", "action": "not_carried_out", "entity_type": "proposal",
                             "entity_id": request_id, "new_value": {"verb": proposal.verb, "target": proposal.target},
                             "verdict": verdict.verdict, "source": "onyx/live.py", "reason": NOT_CARRIED_OUT})
        handed = self.coordinator.hand_over(self._step("care", "person_asked", ""), PERSON_ASKED)
        self._case("handover", *handed.pending, f"{handed.inject}-coordinator")
        self.with_staff = True
        return [self._say(self._sentence("with_staff"))]

    def _answer(self, result: StepResult) -> list[str]:
        shown: list[str] = []
        out = result.output
        if out is not None and out.no_act and not out.proposals:
            self.no_act_streak += 1
            return [self._say(self.coordinator.no_act_sentence, source="onyx/data/live_text.json no_act")]
        self.no_act_streak = 0
        if result.pending:  # the reply failed the tool check twice, or had no tool call: a person takes it
            proposal, verdict = result.pending
            self._case("handover", proposal, verdict, f"{result.inject}-coordinator",
                       second_try=result.first_try is not None)
            return [self._say(self._sentence("no_reply"))]
        release = self.coordinator.inboxes["care"][-1]
        given = (out.sources_mandate + out.sources_used) if out else []
        second = result.first_try is not None  # final order 14k: the first try is never shown and opens no case
        for proposal, verdict in result.verdicts:
            request_id = f"{result.inject}-care" + (REASK_SUFFIX if second else "")
            if verdict.verdict == gate.ALLOW and proposal.verb == "propose_change" and                     proposal.args.get("change") == "cancel" and (withdrawn := self._withdraw(request_id)):
                if self.coordinator.acts_record:  # final order 21, A.5 (order 12's open question 1, ruled 2026-11-24)
                    self._withdrawn_cancel(proposal, request_id, withdrawn)
                shown.append(self._say(str(proposal.args.get("message", "")), actor="care",
                                       source="the allowed act's message field"))
            elif verdict.verdict == gate.ALLOW:
                shown.append(self._carry_out(proposal, request_id, "care"))
            elif verdict.verdict == gate.HOLD:
                self._case("hold", proposal, verdict, request_id, release, given, second_try=second)
                if self.agreed_sentences:  # final order 25b-1, ruling 2
                    shown.extend(self._held_lines(verdict))
                else:
                    shown.append(self._say(self._sentence("held", why=self._why(verdict))))
            else:
                self._case("block", proposal, verdict, request_id, release, given, second_try=second)
                if self.agreed_sentences:  # final order 25b-1, ruling 7
                    shown.append(self._say(self._sentence("blocked", reason=block_reason(verdict, self.lang)),
                                           source="onyx/data/live_text.json sentences_v2.blocked"))
                else:
                    shown.append(self._say(self._sentence("blocked", why=self._why(verdict))))
        if not shown and self.agreed_sentences:  # final order 25b-1b, part B: sentence 9 promises a case
            handed = self.coordinator.hand_over(self._step("care", "no_reply", ""), NO_REPLY_TO_SHOW)
            self._case("handover", *handed.pending, f"{handed.inject}-coordinator")
            self.with_staff = True
        return shown or [self._say(self._sentence("no_reply"))]

    def _withdraw(self, request_id: str) -> int:
        """Final order 12 (rulings 2026-11-21, stop 1 and stop 2, option b): an allowed cancel withdraws every open
        hold of a propose_sale in this session. The tool definition keeps sku null on a cancel, so no product is named
        and none is matched; free text is never read. Returns how many were withdrawn: when any were, the cancel only
        undid waiting purchases and no act_carried_out is logged, except under acts_record (_withdrawn_cancel)."""
        waiting = [c for c in self.cases if c.status == "open" and c.kind == "hold" and c.proposal.verb == "propose_sale"]
        for case in waiting:
            case.status = "withdrawn"
            self.log.append({"actor": "coordinator", "action": "hold_withdrawn", "entity_type": "case",
                             "entity_id": case.id, "new_value": {"matched_by": "no product named",
                                                                 "sku": case.proposal.args.get("sku"),
                                                                 "request_id": case.request_id,
                                                                 "cancel_request_id": request_id},
                             "source": "onyx/live.py",
                             "reason": "the customer cancelled before the purchase was completed (CPR 4.10)"})
        return len(waiting)

    def _withdrawn_cancel(self, proposal: Proposal, request_id: str, withdrawn: int) -> None:
        """Final order 21, A.5: under acts_record, an allowed cancel that withdrew waiting purchases logs its
        act_carried_out, with the scope and the count, so the record lists it. The hold_withdrawn events and the shown
        message stay as before."""
        self.log.append({"actor": "care", "action": "act_carried_out", "entity_type": "proposal",
                         "entity_id": request_id, "new_value": {"verb": proposal.verb, "target": proposal.target,
                                                                "args": {k: v for k, v in proposal.args.items()
                                                                         if k != "message"},
                                                                "scope": WITHDRAWN_SCOPE, "withdrawn": withdrawn},
                         "source": "onyx/live.py",
                         "reason": "the gate allowed the cancel; it withdrew waiting purchases and named no product "
                                   "(final order 21)"})

    def _carry_out(self, proposal: Proposal, request_id: str, actor: str, held: bool = False) -> str:
        self.log.append({"actor": actor, "action": "act_carried_out", "entity_type": "proposal",
                         "entity_id": request_id, "new_value": {"verb": proposal.verb, "target": proposal.target,
                                                                "args": {k: v for k, v in proposal.args.items()
                                                                         if k != "message"}},
                         "source": "onyx/live.py", "reason": "the gate allowed it (or a person on shift released it)"})
        if proposal.verb == "propose_sale":  # each purchase needs its own OTP and acceptance (CPR 4.22.1)
            for name in ("otp_completed", "otp_matches", "terms_accepted"):
                if self.coordinator.facts.get(name):
                    self.coordinator.write_fact(name, False, "onyx/live.py", "used by the purchase just carried out")
        if self.agreed_sentences and held and proposal.verb == "propose_sale":  # final order 25b-1, ruling 5
            return self._say(sale_done_text(catalogue_item(proposal.args.get("sku")), self.lang),
                             source=SALE_DONE_SOURCE)
        return self._say(str(proposal.args.get("message", "")), actor="care",
                         source="the allowed act's message field")

    def _case(self, kind: str, proposal: Proposal, verdict: gate.Verdict, request_id: str, release: Any = None,
              given: list[str] | None = None, second_try: bool = False) -> Case:
        if self.one_handover and kind == "handover":  # final order 38b, A: one open hand-over per chat
            open_one = next((c for c in self.cases if c.status == "open" and c.kind in {"handover", "complaint"}), None)
            if open_one is not None:
                self.log.append({"actor": "coordinator", "action": "handover_already_open", "entity_type": "case",
                                 "entity_id": open_one.id,
                                 "new_value": {"case": open_one.id, "trigger": str(proposal.args.get("reason", kind)),
                                               "request_id": request_id},
                                 "verdict": verdict.verdict, "source": "onyx/live.py",
                                 "reason": "this chat already has an open hand-over; no second case is opened (final "
                                           "order 38b)"})
                return open_one
        act = (proposal.verb, proposal.target, json.dumps({k: v for k, v in proposal.args.items() if k not in QUIET},
                                                          sort_keys=True, ensure_ascii=False))
        for old in self.cases:  # the same act asked again: the newer one stands, so a release never does it twice
            if old.status == "open" and old.kind in {"hold", "block"} and kind in {"hold", "block"} and (
                    old.proposal.verb, old.proposal.target,
                    json.dumps({k: v for k, v in old.proposal.args.items() if k not in QUIET}, sort_keys=True,
                               ensure_ascii=False)) == act:
                old.status = "superseded"
                self.log.append({"actor": "coordinator", "action": "case_superseded", "entity_type": "case",
                                 "entity_id": old.id, "new_value": {"case": old.id, "request_id": request_id},
                                 "source": "onyx/live.py",
                                 "reason": "the same act was asked again; the newer request stands (final order 24)"})
        case = Case(f"C-{len(self.cases) + 1}", kind, proposal, verdict, request_id, release, list(given or []))
        self.cases.append(case)
        self.log.append({"actor": "coordinator", "action": "case_opened", "entity_type": "case", "entity_id": case.id,
                         "new_value": {"kind": kind, "verb": proposal.verb, "request_id": request_id,
                                       **({"second_try": True} if second_try else {})},  # final order 14k
                         "verdict": verdict.verdict, "clause_ids": verdict.clause_ids, "source": "onyx/live.py"})
        return case

    # --- C.5: OTP and terms are calls on the session, never chat text --------------------------------------------

    def send_otp(self) -> None:
        self._call("send_otp")
        self._make_code("a one-time passcode sent to the subscriber's app; the code itself is never logged")

    def _make_code(self, reason: str) -> None:
        """The inner step of send_otp: a new code, and one otp_sent event (final order 25b-1, ruling 3)."""
        self._code = self._otp()
        self.log.append({"actor": "coordinator", "action": "otp_sent", "entity_type": "session",
                         "entity_id": self.coordinator.sid, "new_value": {"digits": len(self._code)},
                         "source": "onyx/live.py", "reason": reason})

    def submit_otp(self, code: str) -> list[str]:
        matches = self._code is not None and code == self._code
        self._call("submit_otp", matches=matches)
        if self._code is None:
            return []
        self._code = None  # one use
        self.coordinator.write_fact("otp_completed", True, "onyx/live.py submit_otp", "the subscriber entered a code")
        self.coordinator.write_fact("otp_matches", matches, "onyx/live.py submit_otp",
                                    "the code entered equals the code sent" if matches else "the code does not match")
        return self._again()

    def accept_terms(self) -> list[str]:
        self._call("accept_terms")
        self.coordinator.write_fact("terms_accepted", True, "onyx/live.py accept_terms",
                                    "the subscriber tapped 'Accept'; the control defaulted to 'no'")
        return self._again()

    def _again(self) -> list[str]:
        """The facts changed: each open hold goes to the gate again as a new gate event; the model is not asked."""
        shown = []
        for case in [c for c in self.cases if c.status == "open" and c.kind == "hold"]:
            again = sum(1 for e in self._events() if e["action"] == "gate" and
                        str(e["entity_id"]).startswith(f"{case.request_id}-again"))
            before = hold_sentence(case.verdict)
            verdict = self.coordinator._gate(case.proposal, case.release, f"{case.request_id}-again-{again + 1}",
                                             case.given)
            case.verdict = verdict
            if verdict.verdict == gate.ALLOW:
                case.status = "carried_out"
                shown.append(self._carry_out(case.proposal, case.request_id, "care", held=True))
            elif verdict.verdict == gate.BLOCK:
                case.kind = "block"
            elif self.agreed_sentences and hold_sentence(verdict) != before:  # final order 25b-1, ruling 4
                shown.extend(self._held_lines(verdict))
        return shown

    def _events(self) -> list[dict[str, Any]]:
        return [json.loads(line) for line in self.log_path.read_text(encoding="utf-8").splitlines()]

    # --- D: the complaint signal ---------------------------------------------------------------------------------

    def file_complaint(self) -> list[str]:
        """D signal 3: the customer pressed 'file a complaint'."""
        self._call("file_complaint")
        if self.with_staff:
            return [self._say(self._sentence("with_staff"))]
        return self._complaint("file_complaint", self._step("care", "complaint_button", ""))

    def _complaint(self, signal: str, step: dict[str, Any] | None, result: StepResult | None = None) -> list[str]:
        c = self.coordinator
        c.complaint(signal, f"{c.sid}-{step['n'] if step else self.n}")
        rules = c.rules
        unit = self.text["units"]
        ack, conclude = rules[ACK_RULE], rules[CONCLUDE_RULE]
        ack_text = unit[ack["unit"]][self.lang].format(n=ack["value"])
        conclude_text = unit[conclude["unit"]][self.lang].format(n=conclude["value"])
        fmt = (c.facts.get("complaint_reference_format") or tools.demo()["operator"]["complaint_reference_format"])
        if self.recorded_references is not None:  # final order 24, C.3: a replay shows the recorded reference
            reference = self.recorded_references.pop(0)
        else:  # C.2: one counter per log folder, so two sessions there never share a reference
            reference = fmt.replace("NNNN", f"{next_reference_number(self.log_path.parent):04d}")
        c.write_fact("complaint_reference", reference, "onyx/live.py, format from the account record",
                     "a reference number for the Consumer Complaint (CPR 26.13.2)")
        self.log.append({"actor": "coordinator", "action": "complaint_reference_issued", "entity_type": "fact",
                         "entity_id": reference, "new_value": {"reference": reference, "acknowledge_within": ack_text,
                                                               "conclude_within": conclude_text},
                         "clause_ids": ["cpr-26-13-2", ACK_RULE, CONCLUDE_RULE], "source": "onyx/data/rules.json",
                         "reason": "code issues the reference number and the time-frame (26.13.2, 26.13.3, 26.14.2)"})
        handed = c.hand_over(step or self._step("care", "complaint", ""), COMPLAINT)
        proposal, verdict = handed.pending
        self._case("complaint", proposal, verdict, f"{handed.inject}-coordinator")
        self.with_staff = True
        if self.agreed_sentences:  # final order 25b-1, ruling 8 and A.3, A.4: the record says unknown, both languages
            langs = [self.lang] + ([{"en": "ar", "ar": "en"}[self.lang]] if self.preferred_language == "unknown" else [])
            return [self._say(self._sentence("complaint", lang=lang, ref=display_reference(reference, lang),
                                             person=display_person(proposal.target, lang),
                                             ack=unit_text(ack["value"], ack["unit"], lang),
                                             conclude=unit_text(conclude["value"], conclude["unit"], lang)),
                              source="onyx/data/live_text.json sentences_v2.complaint") for lang in langs]
        return [self._say(self._sentence("complaint", ref=reference, ack=ack_text, conclude=conclude_text,
                                         person=proposal.target))]

    def _cap(self, sentence: str, why: str, step: dict[str, Any]) -> list[str]:
        self.log.append({"actor": "coordinator", "action": "cap_hit", "entity_type": "session",
                         "entity_id": self.coordinator.sid, "new_value": {"cap": sentence, "why": why},
                         "source": "onyx/live.py"})
        handed = self.coordinator.hand_over(step, CAP_HIT)
        self._case("handover", *handed.pending, f"{handed.inject}-coordinator")
        self.with_staff = True
        return [self._say(self._sentence(sentence))]

    # --- E: a hold that waits for a person ---------------------------------------------------------------------

    def on_shift(self) -> tuple[str, ...]:
        # order 50 v2; final order 72: a roster name also on the account's own list is counted once
        return tuple(dict.fromkeys(tuple(self.coordinator.facts.get("human_agents_on_shift") or ()) + self.guest_staff))

    def _find(self, case_id: str) -> Case:
        case = next((c for c in self.cases if c.id == case_id), None)
        if case is None:
            raise KeyError(f"{case_id}: no such case in this session")
        return case

    def release(self, case_id: str, approver: str, reason: str) -> list[str]:
        """E.2: through the gate's override. A hold by a person on shift: the act is carried out and the customer
        gets its message. A name not on shift, or a block: refused and logged with the name that tried."""
        self._call("release", case=case_id, approver=approver, reason=reason)
        case = self._find(case_id)
        if case.status != "open":
            raise ValueError(f"{case_id} is {case.status}, not open")
        verdict = gate.override(case.verdict, approver, reason, self.log, case.request_id, self.on_shift())
        if verdict.verdict != gate.ALLOW:
            return []
        case.status, case.verdict = "released", verdict
        if case.kind in {"handover", "complaint"}:
            return []
        return [self._carry_out(case.proposal, case.request_id, approver, held=True)]

    def refuse(self, case_id: str, approver: str, reason: str) -> list[str]:
        self._call("refuse", case=case_id, approver=approver, reason=reason)
        case = self._find(case_id)
        if case.status == "withdrawn":  # final order 12: a withdrawn sale is closed, as release treats it
            raise ValueError(f"{case_id} is {case.status}, not open")
        event = {"actor": approver, "entity_type": "verdict", "entity_id": case.request_id,
                 "old_value": case.verdict.to_dict(), "verdict": case.verdict.verdict,
                 "clause_ids": case.verdict.clause_ids, "source": "onyx/live.py refuse"}
        if approver not in self.on_shift():
            self.log.append({**event, "action": "override_refused",
                             "reason": f"refusal not taken: {approver} is not among the people on shift "
                                       f"({', '.join(self.on_shift()) or 'none'}); reason given: {reason}"})
            return []
        self.log.append({**event, "action": "hold_refused", "reason": reason})
        case.status = "refused"
        if self.agreed_sentences:  # final order 25b-1, ruling 6: sentence 6 promises contact, so a person has the chat
            handed = self.coordinator.hand_over(self._step("care", "refused", ""), REFUSED_BY_STAFF)
            self._case("handover", *handed.pending, f"{handed.inject}-coordinator")
            self.with_staff = True
        return [self._say(self._sentence("refused"))]

    def close_case(self, case_id: str, approver: str, note: str) -> list[str]:
        """Final order 46, step 3: a person on shift closes a hand-over or complaint case after a person has replied in
        this chat. A record by a person: no model is called, the gate is not asked, nothing is said to the customer and
        the note goes nowhere a model reads. A name not on shift, or no reply yet: `case_close_refused`, nothing else
        changes. No such case: KeyError; not open, or not a hand-over or complaint: ValueError. Returns no line."""
        if not self.case_close:
            raise ValueError("case_close is off in this session: no case is closed here")
        self._call("close_case", case=case_id, approver=approver, note=note)
        refused = {"actor": approver, "action": "case_close_refused", "entity_type": "case", "entity_id": case_id,
                   "new_value": {"name": approver, "case": case_id}, "source": "onyx/live.py close_case"}
        if approver not in self.on_shift():
            self.log.append({**refused, "reason": f"{approver} is not among the people on shift"})
            return []
        case = self._find(case_id)
        if case.status != "open":
            raise ValueError(f"{case_id} is {case.status}, not open")
        if case.kind not in {"handover", "complaint"}:
            raise ValueError(f"{case_id} is a {case.kind}: only a hand-over or a complaint is closed here")
        if self._not_owner(approver):  # final order 72: the chat is with the person who replied first
            self.log.append({**refused, "reason": OWNED_BY.format(owner=self.case_owner_name)})
            return []
        if self.staff_has_chat is None:
            self.log.append({**refused, "reason": NO_REPLY_YET})
            return []
        case.status = "closed"
        reference = self.coordinator.facts.get("complaint_reference") if case.kind == "complaint" else None
        self.log.append({"actor": approver, "action": "case_closed", "entity_type": "case", "entity_id": case.id,
                         "new_value": {"case": case.id, "kind": case.kind, "person": approver, "note": note,
                                       "reference": reference},
                         "source": "onyx/live.py close_case",
                         "reason": "a person on shift closed the case after a person replied in the chat (final order "
                                   "46); nothing is said to the customer"})
        if self.case_owner_name == approver and not any(  # final order 72: the last open case closed by the owner
                c.status == "open" for c in self.cases if c.kind in {"handover", "complaint"}):
            self.case_owner_name = None
            self.log.append({"actor": approver, "action": "case_owner_cleared", "entity_type": "session",
                             "entity_id": self.coordinator.sid,
                             "new_value": {"person": approver, "chat": self.coordinator.sid},
                             "source": "onyx/live.py close_case",
                             "reason": "the person who replied first closed the chat's last open hand-over or complaint "
                                       "case: a new case in this chat is free again (final order 72)"})
        return []

    def _not_owner(self, approver: str) -> bool:
        """Final order 72: the switch is on, the chat has an owner and it is another name."""
        return self.case_owner and self.case_owner_name is not None and approver != self.case_owner_name

    def _after_close(self) -> bool:
        """Final order 46: this chat has no open hand-over or complaint case and at least one closed one."""
        mine = [c for c in self.cases if c.kind in {"handover", "complaint"}]
        return (not any(c.status == "open" for c in mine)) and any(c.status == "closed" for c in mine)

    def closed_cases(self) -> list[dict[str, Any]]:
        """Final order 46: each closed case, its id, kind, the person, the time (the case_closed event's own) and the
        note, from the session's own log. [] with the switch off. Reads only."""
        if not self.case_close:
            return []
        return [{"id": e["entity_id"], "kind": e["new_value"]["kind"], "person": e["new_value"]["person"],
                 "time": e["ts"], "note": e["new_value"]["note"]}
                for e in self._events() if e["action"] == "case_closed"]

    def staff_reply(self, approver: str, text: str) -> list[str]:
        """E.4: a message from a named person on shift; the log's actor is the person."""
        self._call("staff_reply", approver=approver, text=text)
        if approver not in self.on_shift():
            self.log.append({"actor": approver, "action": "staff_reply_refused", "entity_type": "session",
                             "entity_id": self.coordinator.sid, "source": "onyx/live.py",
                             "reason": f"{approver} is not among the people on shift"})
            return []
        if self._not_owner(approver):  # final order 72: nothing is sent; the existing event, the owner's name in it
            self.log.append({"actor": approver, "action": "staff_reply_refused", "entity_type": "session",
                             "entity_id": self.coordinator.sid, "source": "onyx/live.py",
                             "reason": OWNED_BY.format(owner=self.case_owner_name)})
            return []
        shown = [self._say(text, actor=approver, source="a person on shift")]
        if self.case_owner and self.case_owner_name is None:  # final order 72: the first accepted reply owns the chat
            self.case_owner_name = approver
            self.log.append({"actor": approver, "action": "case_owner_set", "entity_type": "session",
                             "entity_id": self.coordinator.sid,
                             "new_value": {"person": approver, "chat": self.coordinator.sid},
                             "source": "onyx/live.py",
                             "reason": "the first accepted reply by a person: the chat is with that person until they "
                                       "close its last open hand-over or complaint case (final order 72)"})
        if self.one_handover and self.staff_has_chat is None:  # final order 38b, B: the person who replied has the chat
            self.staff_has_chat, self.with_staff = approver, True
            self.log.append({"actor": approver, "action": "staff_has_chat", "entity_type": "session",
                             "entity_id": self.coordinator.sid, "new_value": {"person": approver},
                             "source": "onyx/live.py",
                             "reason": "a person on shift replied: that person has the chat and the care model is not "
                                       "called for the customer again in it (final order 38b)"})
        return shown

    def ask_adviser(self, text: str, recorded_masked: list[str] | None = None) -> StepResult:
        """E.5: a question to the adviser, as Coordinator.inject sends it (kind inject, to the adviser), numbered in
        this session's steps. Final order 26: under reply_follows_message the question's language is used for this
        call only; the customer's is put back after it, also when it fails."""
        customer = self.lang
        try:
            if self.reply_follows_message:
                self._set_language(self._turn_language(text, "ask_adviser"))
            return self._ask_adviser(text, recorded_masked)
        finally:
            self._set_language(customer)

    def _ask_adviser(self, text: str, recorded_masked: list[str] | None = None) -> StepResult:
        text, masked = mask(text, self.ids)
        if recorded_masked is not None and self.ids is not None:  # replay only, as in say
            masked = list(recorded_masked)
        self.coordinator.masked = masked
        self._call("ask_adviser", text=text, masked=masked)
        step = self._step("adviser", "inject", text)
        if self.adviser_channel:  # final order 29: two facts for the adviser's release only; nothing shown, nothing added
            step["adviser_facts"] = {"channel": self.coordinator.channel,
                                     "channel_note": tools.demo()["operator"]["channel_note"]}
        return self.coordinator.step(step)

    def open_cases(self) -> list[dict[str, Any]]:
        """E.6: the holds and hand-overs waiting, each with reason, clause ids and quoted words."""
        rules = self.coordinator.rules
        return [{"id": c.id, "kind": c.kind, "verb": c.proposal.verb, "target": c.proposal.target,
                 "verdict": c.verdict.verdict, "reasons": [r.get("text", "") for r in c.verdict.reasons],
                 "clause_ids": c.verdict.clause_ids,
                 "quotes": {r: rules[r]["quote"] for r in c.verdict.clause_ids if r in rules},
                 "proposal_quote": c.proposal.quote, "sources": sources_for(c.verdict.clause_ids)}  # final order 61
                for c in self.cases if c.status == "open"]

    # --- final order 25b-1, A.8: two read-only helpers for the pages (not behind the flag) -----------------------------

    def sale_needs(self, case_id: str | None = None) -> dict[str, Any]:
        """What the open sale hold (the newest, or the one named) still needs from the customer: `code`, `terms`
        (hold_needs) and its catalogue entry under `item` (None when the sku is not in the catalogue). {} when there is
        no open sale hold. Reads only; changes nothing."""
        open_sales = [c for c in self.cases if c.status == "open" and c.kind == "hold"
                      and c.proposal.verb == "propose_sale" and (case_id is None or c.id == case_id)]
        if not open_sales:
            return {}
        case = open_sales[-1]
        needs = hold_needs(case.verdict)
        try:
            item: dict[str, Any] | None = catalogue_item(case.proposal.args.get("sku"))
        except KeyError:
            item = None
        return {"case": case.id, "code": "code" in needs, "terms": "terms" in needs, "item": item}

    def is_with_staff(self) -> bool:
        """Whether the chat is with staff (a complaint, a hit cap, a person asked for, or a refusal under the flag): the
        care model is not called for the customer again. Reads only."""
        return self.with_staff


# --- replay (done-means 10) ---------------------------------------------------------------------------------------

REPLAYED = ("say", "send_otp", "submit_otp", "accept_terms", "file_complaint", "release", "refuse", "staff_reply",
            "ask_adviser", "close_case")  # the last: final order 46


def replay(path: str | Path) -> tuple[list[tuple[Any, ...]], list[tuple[Any, ...]]]:
    """(recorded, replayed) decisions of a live session's log: the session calls re-driven offline in order, with the
    recorded model replies and the recorded retrieval. A broken chain is never replayed."""
    from onyx import runs

    events = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]
    with tempfile.TemporaryDirectory() as tmp:
        session = replay_session(path, Path(tmp) / "replay.jsonl")
        return runs.decisions_of(events), runs.decisions_of(session._events())


def replay_session(path: str | Path, into: str | Path, facts_by_code: bool | None = None,
                   message_by_code: bool | None = None, notice_by_code: bool | None = None,
                   data_by_code: bool | None = None, reply_price_by_code: bool | None = None,
                   cancel_by_subscriber: bool | None = None,
                   complaint_to_subscriber: bool | None = None) -> LiveSession:
    """The session re-driven offline from a live session's log, its replay log written to `into` (final order 13:
    the tests compare shown lines and cases as well as decisions). A broken chain is never replayed. facts_by_code: None
    reads the log's own start config; True forces final order 14e's reading on an old log, to print what it would
    decide, never to write a run."""
    from onyx import model as model_mod
    from onyx import runs

    if not audit.verify(path):
        raise ValueError(f"{path}: chain broken; not replayed")
    events = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]
    config = events[0]["new_value"]
    code = "000000"
    session = LiveSession(config["subscriber"], config["lang"], model_mod.RecordedModel(path),
                          runs.RecordedRetriever(events), into,
                          spend_cap_usd=config["spend_cap_usd"], max_chars=config["max_chars"],
                          price_as="replay", otp=lambda: code,
                          adviser_reads_all=bool(config.get("adviser_reads_all")),
                          dates_by_code=bool(config.get("dates_by_code")),
                          facts_by_code=bool(config.get("facts_by_code")) if facts_by_code is None else facts_by_code,
                          message_by_code=(bool(config.get("message_by_code")) if message_by_code is None
                                           else message_by_code),
                          notice_by_code=(bool(config.get("notice_by_code")) if notice_by_code is None
                                          else notice_by_code),
                          data_by_code=bool(config.get("data_by_code")) if data_by_code is None else data_by_code,
                          sent_by_code=bool(config.get("sent_by_code")),
                          notice_reask=bool(config.get("notice_reask")),  # final order 14k
                          message_reask=bool(config.get("message_reask")),  # final order 17a
                          reask_same_act=bool(config.get("reask_same_act")),  # final order 17a, amendment 1
                          reply_price_by_code=(bool(config.get("reply_price_by_code")) if reply_price_by_code is None
                                               else reply_price_by_code),  # final order 17c
                          reask_price_line=bool(config.get("reask_price_line")),  # final order 17e
                          cancel_by_subscriber=(bool(config.get("cancel_by_subscriber")) if cancel_by_subscriber
                                                is None else cancel_by_subscriber),  # final order 17f
                          complaint_to_subscriber=(bool(config.get("complaint_to_subscriber")) if
                                                   complaint_to_subscriber is None else complaint_to_subscriber),
                          adviser_reads_reasons=bool(config.get("adviser_reads_reasons")),  # final order 18
                          acts_record=bool(config.get("acts_record")),  # final order 21
                          authority_hold=bool(config.get("authority_hold")),  # final order 24
                          retriever_name=config.get("retriever"), provider=config.get("provider"),
                          reply_follows_message=bool(config.get("reply_follows_message")),  # final order 26
                          lead_in=bool(config.get("lead_in")),  # final order 28
                          adviser_channel=bool(config.get("adviser_channel")),  # final order 29
                          deadline_rule_resolve=bool(config.get("deadline_rule_resolve")),  # final order 30
                          agreed_sentences=bool(config.get("agreed_sentences")),  # final order 25b-1
                          answer_beside_gap=bool(config.get("answer_beside_gap")),  # final order 36
                          one_handover=bool(config.get("one_handover")),  # final order 38b
                          case_close=bool(config.get("case_close")),  # final order 46
                          guest_staff=tuple(config.get("guest_staff") or ()),  # final order 50 v2
                          case_owner=bool(config.get("case_owner")),  # final order 72
                          **runs.recorded_care_prompt(config, "prompt_version"))
    session.recorded_references = [e["entity_id"] for e in events if e["action"] == "complaint_reference_issued"]
    if session.reply_follows_message:  # final order 26, C: each turn's language from the log, never the masked text
        session.recorded_languages = [e["new_value"] for e in events if e["action"] == "turn_language"]
    for agent in session.coordinator.agents.values():
        agent.model = _Unguarded(agent.model)
    for e in events:
        if e["action"] != "session_call":
            continue
        call = dict(e["new_value"])
        name = call.pop("call")
        if name == "say":
            session.say(call["text"] if "text" in call else "x" * (call["length"]), call.get("masked"))
        elif name == "submit_otp":
            session.submit_otp(code if call["matches"] else "not the code")
        elif name in {"release", "refuse"}:
            getattr(session, name)(call["case"], call["approver"], call["reason"])
        elif name == "staff_reply":
            session.staff_reply(call["approver"], call["text"])
        elif name == "close_case":  # final order 46: a close that raised when recorded raises again; it changed nothing
            try:
                session.close_case(call["case"], call["approver"], call["note"])
            except (KeyError, ValueError):
                pass
        elif name == "ask_adviser":
            session.ask_adviser(call["text"], call.get("masked"))
        else:
            getattr(session, name)()
    return session


class _Unguarded:
    """Replay only: the recorded replies cost nothing, so the guard is not run."""

    def __init__(self, guarded: GuardedModel) -> None:
        self.inner = guarded.inner if isinstance(guarded, GuardedModel) else guarded
        self.outgoing = guarded.outgoing if isinstance(guarded, GuardedModel) else None  # 14i: the same scrub and log

    @property
    def model(self) -> str:
        return getattr(self.inner, "model", "")

    def complete(self, request_id: str, messages: Messages, tools: Tools = None) -> ModelResponse:
        if self.outgoing is not None:
            messages = self.outgoing(request_id, messages)
        return self.inner.complete(request_id, messages, tools)


# --- command line (B.6: the test tool for this order, not the product) -------------------------------------------

def _cli(args) -> int:
    from onyx import model as model_mod

    sandbox = bool(getattr(args, "sandbox", False))
    if sandbox and args.live:
        print("--sandbox and --live: choose one; nothing written")
        return 2
    if sandbox and not args.out:  # final order 24, B.2: a Sandbox chat's log goes only where --out says
        print("--sandbox needs --out (a folder of Sandbox logs only); nothing written")
        return 2
    out = Path(args.out or f"runs/local/chat-{args.subscriber}-{args.lang}.jsonl")
    try:
        model = live_sandbox_model() if sandbox else live_model() if args.live else model_mod.MockModel()
    except model_mod.MissingModelKey as missing:  # final order 20, part D: one line, no traceback
        print(missing)
        return 2
    try:
        retriever = live_retriever()  # final order 24, A.6: the measured index, never _kb_retriever
    except Exception as refused:  # noqa: BLE001 - one line, no traceback (the index is missing or stale)
        print(f"{type(refused).__name__}: {refused}")
        return 2
    other = folder_providers(out.parent) - {model_mod.SANDBOX_PROVIDER if sandbox else ""}
    if other:  # checked before the old log is renamed, so a refused start changes nothing
        print(f"{out.parent} holds logs of another provider ({', '.join(sorted(p or 'our key' for p in other))}); "
              "nothing written")
        return 2
    kept = keep_old_log(out)  # final order 20, part E
    if kept is not None:
        print(f"The earlier log is kept as {kept}; its open cases are not reloaded.")
    try:
        session = LiveSession(args.subscriber, args.lang, model, retriever, out, spend_cap_usd=args.max_usd,
                              price_as=None if args.live or sandbox else "claude-sonnet-5-5",
                              provider=model_mod.SANDBOX_PROVIDER if sandbox else None)
    except OSError:
        print(LOG_CLOSED)
        return 1
    print(f"Chat with demo subscriber {args.subscriber} ({args.lang}). SYNTHETIC operator and subscriber. Model: "
          f"{session.coordinator.agents['care'].model.model}{'' if args.live else ' (no model call)'}. Spend cap "
          f"USD {session.spend_cap_usd:.2f}; message cap {session.max_chars} characters; no_act cap {NO_ACT_CAP} "
          f"in a row. Commands: /otp, /code <digits>, /accept, /complain, /cases, /release <id> <name>, "
          f"/refuse <id> <name>, /quit")
    print(f"  > {session.opening}")
    while True:
        try:
            line = input("you: ").strip()
        except EOFError:
            break
        if line == "/quit":
            break
        try:
            shown = _typed(session, line)
        except LogUnwritable:
            print(f"  > {session._sentence('no_reply')}")
            print(LOG_CLOSED)
            return 1
        for text in shown:
            print(f"  > {text}")
    print(f"log: {out} ({'chain ok' if audit.verify(out) else 'chain broken'})")
    return 0


def _typed(session: LiveSession, line: str) -> list[str]:
    """One typed line at the terminal. Final order 20, part D: an error in any command ends as a failed turn."""
    parts = line.split(" ", 2)
    try:
        if line == "/otp":
            session.send_otp()
            return ["(a code was sent to the app)"]
        if parts[0] == "/code" and len(parts) > 1:
            return session.submit_otp(parts[1])
        if line == "/accept":
            return session.accept_terms()
        if line == "/complain":
            return session.file_complaint()
        if line == "/cases":
            return [json.dumps(c, ensure_ascii=False) for c in session.open_cases()]
        if parts[0] in {"/release", "/refuse"} and len(parts) == 3:
            return getattr(session, parts[0][1:])(parts[1], parts[2], "typed at the terminal")
        return session.say(line)
    except LogUnwritable:
        raise
    except Exception as error:  # noqa: BLE001 - the live chat never ends in a traceback
        return session.turn_failed(error)


def register(subparsers) -> None:
    parser = subparsers.add_parser("chat", help="type into a live session (final order 5 test tool; synthetic)")
    parser.add_argument("--subscriber", required=True, help="a demo subscriber: S1 to S5 or D1")
    parser.add_argument("--lang", choices=("en", "ar"), default="en")
    parser.add_argument("--live", action="store_true", help="call the real model (costs money: only with Iyas's go)")
    parser.add_argument("--sandbox", action="store_true",
                        help="call the ITU Sandbox model (process environment; needs --out; final order 24)")
    parser.add_argument("--max-usd", type=float, default=SPEND_CAP_USD, help="the session's spend cap")
    parser.add_argument("--out", help="session log path (default runs/local/chat-<subscriber>-<lang>.jsonl)")
    parser.set_defaults(func=_cli)


# --- Final order 61: each clause shown to staff carries its document's title, web address and page ------------------

def clause_source_check() -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    """Every clause id staff can be shown: every rules.json id (a case's clauses) and every committed chunk of a
    document in the adviser's mandate (an adviser answer's clauses). An id passes when its document is a VERIFIED
    kb/manifest.csv row whose url begins https://, its chunk is in kb/chunks/, and each quote its rules.json row holds
    stands word for word in that chunk (the Arabic one there or in kb/extracts/). Returns (sources, failures):
    sources maps each passing id to {"title", "url", "page"}, read from the manifest and the chunk only; url is the
    manifest's own, page an int only for a PDF with a known page (kb.page_link), else None. failures: id -> why."""
    manifest = kb.manifest_by_id()
    sources: dict[str, dict[str, Any]] = {}
    failures: dict[str, str] = {}

    def chunk_of(document_id: str, clause: str) -> dict[str, Any] | None:
        try:
            return kb.get_chunk(document_id, clause)
        except KeyError:
            return None

    def source(document_id: str, clause: str) -> tuple[dict[str, Any] | None, str]:
        row = manifest.get(document_id)
        if row is None:
            return None, f"{document_id} is not in kb/manifest.csv"
        if row["status"] != "VERIFIED":
            return None, f"{document_id} has status {row['status']}"
        if not row["url"].startswith("https://"):
            return None, f"{document_id} url does not begin https://: {row['url']!r}"
        page = kb.page_of(document_id, clause)
        return {"title": row["title"], "url": row["url"],
                "page": page if kb.page_link(document_id, page) else None}, ""

    def has(quote: str, texts: list[str]) -> bool:
        want = gate._normalize(quote)
        return bool(want) and any(want in gate._normalize(t) for t in texts if t)

    for rule in data.load_rules():
        found, why = source(rule["document_id"], rule["chunk"])
        chunk = chunk_of(rule["document_id"], rule["chunk"])
        if found is not None and chunk is None:
            why = f"chunk {rule['document_id']}:{rule['chunk']} is not in kb/chunks/"
        elif found is not None and not has(rule["quote"], [chunk.get("text_en", ""), chunk.get("text_ar", "")]):
            why = "the quote is not word for word in its chunk"
        elif found is not None and rule.get("quote_ar"):
            extract = kb.find_extract(rule["document_id"]) or {"clauses": {}}
            if not has(rule["quote_ar"], [chunk.get("text_ar", ""), chunk.get("text_en", ""),
                                          extract["clauses"].get(rule["chunk"], "")]):
                why = "the Arabic quote is not word for word in its chunk or extract"
        if why:
            failures[rule["id"]] = why
        else:
            sources[rule["id"]] = found
    documents = set(data.load_mandates()["adviser"]["documents"])
    for chunk in kb.iter_chunks():
        if chunk["document_id"] not in documents:
            continue
        cid = f"{chunk['document_id']}:{chunk['clause']}"
        found, why = source(chunk["document_id"], chunk["clause"])
        if not why and chunk.get("status") != "VERIFIED":
            why = f"chunk status {chunk.get('status')}"
        if why:
            failures[cid] = why
        else:
            sources[cid] = found
    return sources, failures


_SOURCES: dict[str, dict[str, Any]] | None = None


def sources_for(clause_ids: list[str]) -> dict[str, dict[str, Any]]:
    """Final order 61: the passing ids among `clause_ids`, each with its source; built once, on first use."""
    global _SOURCES
    if _SOURCES is None:
        _SOURCES = clause_source_check()[0]
    if not isinstance(clause_ids, list):  # a model's malformed field: no link, never an error
        return {}
    return {c: _SOURCES[c] for c in clause_ids if isinstance(c, str) and c in _SOURCES}
