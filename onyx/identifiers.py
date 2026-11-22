"""Final order 14i (with the stop 1 answer): the signed-in subscriber's identifiers, found and replaced by code.

The identifiers are the values of the top-level `subscriber` record keys that are in gate.DIRECT_IDENTIFIERS. A name
is matched with its bracketed words dropped, as one whole string, case-insensitive, only where it stands as whole words
(a letter or a digit on either side means no match), never word by word. The msisdn is matched as 14h's account_data
matches it: digits to digits, spaces and `+` dropped, Arabic-Indic digits read as digits. No word list.
"""

from __future__ import annotations

import re
from typing import Any

from onyx import gate

MARKERS = {"name": "[name removed]", "msisdn": "[number removed]"}
REMOVED = "[removed]"
_EDGE = r"[^\W_]"  # a letter or a digit


def of(record: dict[str, Any]) -> dict[str, str]:
    """{key: value} of the subscriber record's direct identifiers, bracketed words dropped, empty values left out."""
    subscriber = record.get("subscriber") if isinstance(record.get("subscriber"), dict) else {}
    found = {}
    for key in sorted(set(subscriber) & gate.DIRECT_IDENTIFIERS):
        value = subscriber[key]
        if isinstance(value, str) and gate._BRACKETED.sub("", value).strip():
            found[key] = " ".join(gate._BRACKETED.sub("", value).split())
    return found


def _pattern(key: str, value: str) -> re.Pattern[str] | None:
    if key == "msisdn":
        number = gate._phone_digits(value)
        if not re.search(r"[0-9]", number):
            return None
        return re.compile(r"(?<![0-9])\+?" + r"[\s+]*".join(re.escape(c) for c in number) + r"(?![0-9])")
    words = r"\s+".join(re.escape(w) for w in value.split())
    return re.compile(rf"(?<!{_EDGE}){words}(?!{_EDGE})", re.IGNORECASE)


def replace(text: str, ids: dict[str, str]) -> tuple[str, dict[str, int]]:
    """The text with each identifier replaced by its marker, and how many of each kind were replaced. Arabic-Indic
    digits are read as digits for the match (one character for one, so the positions hold)."""
    counts: dict[str, int] = {}
    for key, value in ids.items():
        pattern = _pattern(key, value)
        if pattern is None:
            continue
        marker = MARKERS.get(key, REMOVED)
        read = text.translate(gate.ARABIC_INDIC_DIGITS)
        spans = [m.span() for m in pattern.finditer(read)]
        for start, end in reversed(spans):
            text = text[:start] + marker + text[end:]
        if spans:
            counts[key] = len(spans)
    return text, counts


def record_sent(record: dict[str, Any]) -> tuple[dict[str, Any], list[str], list[str]]:
    """Rule 1: the record as it goes into a model's facts (each identifier's value is `[removed]`), the keys sent and
    the keys whose value was removed."""
    ids = of(record)
    out = dict(record)
    if ids:
        out["subscriber"] = {k: (REMOVED if k in ids else v) for k, v in record["subscriber"].items()}
    keys = []
    for part, value in record.items():
        keys += [f"{part}.{k}" for k in value] if part in {"subscriber", "account"} and isinstance(value, dict) \
            else [part]
    return out, sorted(keys), sorted(f"subscriber.{k}" for k in ids)
