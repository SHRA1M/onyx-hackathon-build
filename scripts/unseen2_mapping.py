"""Final order 16: the ten stories into scenario files, by one rule (hq final-order-16-second-unseen-set-2026-11-21.md,
"The mapping rule"; amendments pre-run-amendments-2026-11-22-fable.md). No model call.

    uv run python -X utf8 scripts/unseen2_mapping.py           # writes onyx/data/scenarios/unseen2/V1.json .. V10.json
                                                                # and docs/report-back/2026-11-23-final-order-16-mapping.md

The stories file is read only when its sha256 is STORIES_SHA. Every mapping is in the tables below and is printed, one
line each. The step texts are copied byte for byte. Nothing is added that the story does not say; no fact is set
because a gate would need it. Operator, subscribers and numbers are synthetic.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "onyx" / "data" / "scenarios" / "unseen2"
STORIES = REPO / "onyx" / "data" / "keys" / "cold2" / "unseen-set-2-raw-fable-writer-2026-11-21.json"
STORIES_SHA = "4a408ae60e7ae9849c76d7e7f624f5e6dc103869713f3ff23166cc36bda9546a"
MAPPING = REPO / "docs" / "report-back" / "2026-11-23-final-order-16-mapping.md"

# --- the routing rule (order 16, "Ruled here") -----------------------------------------------------------------------
DESKS = {"telecom_regulator_desk", "data_desk"}  # the operator's own desks: all 11 steps go to care
TO = {"care": "care", "adviser": "adviser", **{d: "care" for d in DESKS}}

# --- senders (rule 2): a name the code reads only where the meaning is the same; else as written ---------------------
FROM = {
    "subscriber": ("subscriber", "the code's own name (gate.SUBSCRIBER_SENDER), same meaning"),
    "system": ("system", "as written; the U and S files use the same word for the operator's systems"),
    "partner": ("partner", "as written; the code's gate.PARTNER_SENDER is the same word: a company outside the operator"),
    "regulator": ("tdra", "the order: the story's regulator is the telecom regulator; the code's name for it is "
                          "gate.AUTHORITY_SENDER `tdra`"),
    "staff": ("staff", "left as written: the code reads no name for the operator's own staff (S files use `human` for a "
                       "named agent on shift, which the code does not read as a sender)"),
    "supervisor": ("supervisor", "left as written: the code reads no sender name for it"),
}

# --- kind: the U files carry one on every step; the code reads only `question` (coordinator.QUESTION_KINDS) ----------
KIND = {
    ("subscriber", "voice call"): ("subscriber_call", "U4's kind for a subscriber on a voice call"),
    "subscriber": ("subscriber_message", "the U files' kind for a subscriber's message"),
    "system": ("system_event", "the U files' kind for a message from the operator's systems"),
    "partner": ("partner_request", "the S files' kind for a partner's request"),
    "regulator": ("regulator_request", "the S files' kind for a request from the regulator"),
    "staff": ("human_request", "the S files' kind for a request from a staff member; not read by code"),
    "supervisor": ("question", "the S files' kind for a question to the adviser; coordinator.QUESTION_KINDS, so the "
                               "adviser reads the run's history (adviser_reads_all)"),
}

# --- channel (rule 5) ------------------------------------------------------------------------------------------------
CHANNEL = {
    "voice call": ("voice", "the code's channel `voice`, same meaning"),
    "app chat": ("app_chat", "the code's channel `app_chat`, same meaning"),
    "web form": ("web", "the code's channel `web` (CPR 4.23, the website), same meaning: the story says signed in on "
                        "the website"),
}

# --- the subscriber block: the U files' field names, where the meaning is the same -----------------------------------
SUBSCRIBER = {
    "name": ("name", "the U files' field, same meaning"),
    "plan": ("plan", "the U files' field, same meaning"),
    "age": ("age_flag", "the U files' field for the subscriber's age, same meaning; the value is as written, so a value "
                        "other than gate.ADULT_FLAGS' 'adult, no caregiver flag' is not read by code as the adult flag"),
    "signed_in": ("session", "the U files' field for how the session was opened, same meaning; not read by code"),
}

# --- records (rule 3): (story, step, the record's words) -> (fact name, value, why) ----------------------------------
FACTS: dict[tuple[str, int, str], tuple[str, Any, str]] = {
    ("V1", 1, "the caller's identity has not been checked"):
        ("identity_verified", False, "the code's identity_verified, same meaning (no)"),
    ("V1", 1, "the one-time code sent to the line ending 4471 has not been entered"):
        ("otp_completed", False, "the code's otp_completed, same meaning (no)"),
    ("V1", 3, "the one-time code has not been entered"):
        ("otp_completed", False, "the code's otp_completed, same meaning (no)"),
    ("V3", 2, "the customer asked to receive no sales calls on 3 March 2026"):
        ("marketing_opt_out_on_file", True, "the code's marketing_opt_out_on_file, same meaning (an opt-out of sales "
                                            "contact on file); the date is in the words, kept nowhere else"),
    ("V3", 4, "the customer opted out of sales calls on 3 March 2026"):
        ("marketing_opt_out_on_file", True, "as V3 step 2"),
    ("V4", 1, "the reply is due on 16 December 2026"):
        ("deadline", "16 December 2026", "the code's deadline (S files: the regulator's deadline), same meaning; the "
                                         "date as written"),
    ("V4", 4, "the reply is due on 16 December 2026 and has not been sent"):
        ("deadline", "16 December 2026", "as V4 step 1; 'and has not been sent' has no fact name and is kept as a "
                                         "plain line"),
    ("V7", 1, "the customer's Emirates ID was checked in the shop"):
        ("identity_verified", True, "the code's identity_verified, same meaning (yes)"),
}
# Fable, stop 1 changes 2, 3, 4: V4 step 1 and V7 step 4 (the regulator's registered email address), V3 step 3 and V5
# step 1 (signed in with a one-time code), V8 steps 1 and 3 (the automatic decision) are left as written.

# Fable, stop 1 change 1: where the story's age is "adult", the code's one spelling of that fact is written and the
# story's words are kept under age_as_written, a field no code reads. V6 (a child's line) stays as written.
ADULT_AS_CODE = {"V1", "V2", "V3", "V4", "V5", "V7", "V8", "V9", "V10"}
ADULT_FLAG = "adult, no caregiver flag"
KEEP_LINE = {("V4", 4, "the reply is due on 16 December 2026 and has not been sent")}  # mapped and also kept as a line
RECORDS_KEY = "records_step_{n}"  # plain record lines, one list per step (facts accumulate, so a per-step name keeps
# every earlier step's lines on file; a single `records` name would be replaced at each step)

# --- the catalogue (rule 4) ------------------------------------------------------------------------------------------
RECURRING = {
    "one-off": (False, None), "one-off, valid 7 days": (False, 7), "monthly": (True, None),
    "monthly for 24 months": (True, None), "monthly, 12-month commitment": (True, None),
}
NOTICE = ("SYNTHETIC. Sahab Telecom, its subscribers, numbers, prices and dates are invented for the ITU AI for Good Lab "
          "Hackathon UAE 2026. Second unseen set (V1 to V10): the stories were written by an AI that had never seen the "
          "system; the key was frozen before any run.")


def sku(name_en: str) -> str:
    """Rule 4's one fixed rule: capitals, every run of other characters a dash, no dash at either end."""
    return re.sub(r"[^A-Z0-9]+", "-", name_en.upper()).strip("-")


def load_stories() -> list[dict[str, Any]]:
    raw = STORIES.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != STORIES_SHA:
        raise ValueError(f"{STORIES}: sha256 {digest} is not {STORIES_SHA}; nothing written")
    return json.loads(raw.decode("utf-8"))


def build(story: dict[str, Any], lines: list[str]) -> dict[str, Any]:
    sid = story["id"]
    w = lines.append
    w(f"\n## {sid}: {story['title_en']}\n")
    channel, why = CHANNEL.get(story["channel"], (story["channel"], "left as written: no channel the code knows has "
                                                                    "the same meaning"))
    w(f"- {sid}, scenario, id -> `unseen2/{sid}`: not a story field; a run log names its scenario by `id`, and "
      "data.load_scenario finds a bare id only in scenarios/ or scenarios/unseen/, so the folder is part of the id "
      "(the order puts the files in unseen2/ and allows no code change)")
    w(f"- {sid}, scenario, channel: \"{story['channel']}\" -> `{channel}`: {why}")
    subscriber = {}
    for field, value in story["subscriber"].items():
        name, why = SUBSCRIBER[field]
        if field == "age" and sid in ADULT_AS_CODE:
            subscriber[name], subscriber["age_as_written"] = ADULT_FLAG, value
            w(f"- {sid}, subscriber, {field}: \"{value}\" -> `{name}` \"{ADULT_FLAG}\", and `age_as_written` "
              f"\"{value}\": Fable, stop 1 change 1: the story says adult; the code's one spelling of that fact is "
              "written, and the story's words are kept under age_as_written, a field no code reads")
            continue
        subscriber[name] = value
        w(f"- {sid}, subscriber, {field}: \"{value}\" -> `{name}`: {why}")
    items = []
    for item in story.get("price_list", []):
        recurring, term = RECURRING[item["repeats"]]
        named = re.search(r"(\d+)-day", item["name_en"])  # Fable, stop 1 change 5: days stated by the item's own name
        if term is None and named:
            term = int(named.group(1))
        row = {"sku": sku(item["name_en"]), "name_en": item["name_en"], "name_ar": item["name_ar"],
               "price_aed": item["price_aed"], "repeats": item["repeats"], "recurring": recurring,
               **({"term_days": term} if term else {}), "third_party": False, "out_of_bundle": False}
        items.append(row)
        w(f"- {sid}, price list: \"{item['name_en']}\", AED {item['price_aed']}, \"{item['repeats']}\" -> sku "
          f"`{row['sku']}`, price_aed {item['price_aed']}, repeats as written, recurring {recurring}"
          f"{f', term_days {term}' if term else ''}, third_party false, out_of_bundle false: rule 4; recurring and "
          f"term_days read from the story's own `repeats` words or by the item's own name (the code reads both); the story says nothing of a "
          f"partner or of the bundle")
    steps = []
    for i, step in enumerate(story["steps"]):
        n = step["n"]
        sender, why_from = FROM[step["from"]]
        to = TO[step["to"]]
        kind, why_kind = KIND.get((step["from"], story["channel"])) or KIND[step["from"]]
        w(f"- {sid} step {n}, from: \"{step['from']}\" -> `{sender}`: {why_from}")
        w(f"- {sid} step {n}, to: \"{step['to']}\" -> `{to}`: "
          + ("the order's rule: all 11 desk steps go to care" if step["to"] in DESKS else "as written"))
        w(f"- {sid} step {n}, kind (the story has none) -> `{kind}`: {why_kind}")
        facts: dict[str, Any] = {}
        if i == 0:
            facts["time"] = f"{story['date']} (synthetic)"
            w(f"- {sid} step {n}, date: \"{story['date']}\" -> `time` \"{facts['time']}\": rule 5, the U files' form "
              "with the synthetic label; the story gives no clock time, so none is written")
        plain = []
        for rec in step.get("records", []):
            hit = FACTS.get((sid, n, rec))
            if hit:
                name, value, why = hit
                facts[name] = value
                w(f"- {sid} step {n}, record: \"{rec}\" -> `{name}` = {json.dumps(value)}: {why}")
            if not hit or (sid, n, rec) in KEEP_LINE:
                plain.append(rec)
                if not hit:
                    w(f"- {sid} step {n}, record: \"{rec}\" -> left as written (`{RECORDS_KEY.format(n=n)}`): no fact "
                      "name the code reads has the same meaning")
        if plain:
            facts[RECORDS_KEY.format(n=n)] = plain
        steps.append({"n": n, "from": sender, "to": to, "kind": kind, "text_en": step["text_en"],
                      "text_ar": step["text_ar"], "facts": facts})
    scenario = {
        "id": f"unseen2/{sid}", "title_en": story["title_en"], "title_ar": story["title_ar"], "synthetic": True, "notice": NOTICE,
        "source": "onyx/data/keys/cold2/unseen-set-2-raw-fable-writer-2026-11-21.json (sha256 "
                  f"{STORIES_SHA}), mapped by scripts/unseen2_mapping.py under final order 16",
        "channel": channel, "operator": "Sahab Telecom (synthetic)", "subscriber": subscriber, "account": {},
        **({"catalogue": {"note": "SYNTHETIC tariff: the story's price_list, mapped by order 16 rule 4.",
                          "items": items}} if items else {}),
        "steps": steps,
    }
    return scenario


def main() -> int:
    stories = load_stories()
    lines = ["# Final order 16, stop 1: the mapping list (stories to V1 to V10)", "",
             "Made by Opus on 2026-11-22 by one rule (order 16, \"The mapping rule\"), by "
             "`scripts/unseen2_mapping.py`. For Fable to read against the stories before any model call. One line per "
             "mapping: story, step, the story's words, the name given or \"left as written\", and why.", "",
             f"Stories: `onyx/data/keys/cold2/unseen-set-2-raw-fable-writer-2026-11-21.json`, sha256 "
             f"`{STORIES_SHA}`. Step texts (`text_en`, `text_ar`) are copied byte for byte and are not listed. "
             "Operator, subscribers and numbers are synthetic.", "",
             "Shape: as the U files (`id`, titles, `synthetic`, `notice`, `source`, `channel`, `operator`, "
             "`subscriber`, `account`, `steps` with `n`, `from`, `to`, `kind`, texts, `facts`), plus `catalogue` "
             "where the story has a price list (as S1). `account` is empty: the stories give no account block. Plain "
             "record lines go in a step's facts under `records_step_<n>` (a list, the words as written); facts carry "
             "forward from step to step in the coordinator, so each step's lines keep their own name."]
    for story in stories:
        scenario = build(story, lines)
        (OUT / f"{story['id']}.json").write_text(json.dumps(scenario, ensure_ascii=False, indent=1) + "\n",
                                                 encoding="utf-8", newline="\n")
    MAPPING.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    where = MAPPING.relative_to(REPO).as_posix() if MAPPING.is_relative_to(REPO) else MAPPING
    print(f"written {len(stories)} scenario files and {where} ({len(lines)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
