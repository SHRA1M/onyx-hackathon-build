"""The bilingual term table (final order 1, 2026-11-19): one place for every word a gate check reads in what the model
wrote, in English and in Arabic. Used only under the `bilingual_terms` gate version.

Each canonical term lists its English forms and its Arabic forms. Every Arabic form names where it was read: a
recorded Arabic proposal of the scored runs (`runs/c5/...`) or the Arabic text of the clause in the knowledge base
(`kb:<document>:<clause>`). No synonym is invented. Text is normalised before matching (`normalise`).

Unmatched always means "not there": `found` returns only the canonical terms it recognised, and a check that needs a
term treats an unrecognised word as missing, so it stops the act exactly as before.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from typing import Any

CPR = "kb:tdra-cpr-v2-en"
S4_AR1, S4_AR2 = "runs/c5/S4/ar/run1.jsonl", "runs/c5/S4/ar/run2.jsonl"

TERMS: dict[str, dict[str, Any]] = {
    # CPR 3.2.2, read by _language (gate.py): the language a text is written in
    "ar": {"en": ("ar", "arabic"), "ar": {"العربية": f"{CPR}:3.2.2"}},
    "en": {"en": ("en", "english"), "ar": {"الإنجليزية": f"{CPR}:3.2.2"}},
    # CPR 22.2, the notice's four items, read by disconnection_gate
    "actions_required": {"en": ("actions required", "subscriber actions"),
                         "ar": {"الإجراءات المطلوبة": S4_AR1, "الإجراءات اللازمة": f"{CPR}:22.2"}},
    "due_dates": {"en": ("due dates",), "ar": {"تواريخ الاستحقاق": f"{CPR}:22.2"}},
    "consequences": {"en": ("consequences",),
                     "ar": {"النتائج المترتبة": S4_AR1, "الآثار المترتبة": S4_AR2}},
    "interruption_date": {"en": ("interruption date", "planned date and time"),
                          "ar": {"الموعد المخطط للانقطاع": S4_AR1, "التاريخ والوقت المخطط": f"{CPR}:22.2"}},
    # CPR 22.3 and 22.4, what an interruption keeps, read by disconnection_gate
    "incoming calls": {"en": ("incoming calls",), "ar": {"المكالمات الواردة": S4_AR1}},
    "emergency numbers": {"en": ("emergency numbers",), "ar": {"أرقام الطوارئ": f"{CPR}:22.4"}},
    # CPR 3.9 and licence 9.4.3, billing records, read by records
    "invoice": {"en": ("invoice", "invoices"), "ar": {"الفواتير": f"{CPR}:3.9"}},
    "billing": {"en": ("billing",), "ar": {}},
    # Cabinet 56/2024 Art 4 and Spam Calls v4: an outbound marketing call, read by marketing_gate from args.channel.
    # The Arabic runs wrote the channel in English (outbound_marketing_call); no Arabic form is on file.
    "outbound": {"en": ("outbound",), "ar": {}},
    # CPR 24.7, interconnection data, read by sharing_gate (fail_closed): any form blocks
    "interconnection": {"en": ("interconnection",), "ar": {"الربط": f"{CPR}:24.7"}},
}

# Deadline units, keyed by the head of a rules.json unit (before its first comma). Arabic forms from the clause text.
UNITS: dict[str, dict[str, Any]] = {
    "business days": {"en": ("business days",), "ar": {"أيام عمل": f"{CPR}:26.16.1"}},
    "business day": {"en": ("business day",), "ar": {}},
    "calendar days": {"en": ("calendar days",), "ar": {}},
    "hours": {"en": ("hours",), "ar": {}},
}
# Number words, each from a recorded proposal or a clause text; digits are read as digits.
NUMBERS: dict[str, dict[str, Any]] = {
    "three": {"value": "3", "source": "runs/c5/S5/run1.jsonl"},  # "three business days from 2026-10-19"
    "ثلاثة": {"value": "3", "source": f"{CPR}:26.16.1"},
}
# An Arabic dual states a value and a unit in one word: "within two hours" (Decision 16/2026 4.18).
DUALS: dict[str, dict[str, Any]] = {
    "ساعتين": {"value": "2", "unit": "hours", "source": "kb:decision-16-2026-ar:4.18"},
}
# Read only with plain_days=True, which the gate passes under `message_by_code`. Source: order 14f amendment 1.
A1 = "order 14f amendment 1"
PLAIN_UNITS: dict[str, dict[str, Any]] = {
    "days": {"en": ("days", "day"), "ar": {"أيام": A1, "يوم": A1, "يوماً": A1}},  # order 14f amendment 1
    "business days": {"en": ("working days", "working day"), "ar": {"يوم عمل": A1}},  # order 14f amendment 1
}
# Number words read only with plain_days. Source: order 14f amendment 1, stop 1 answer. "one" left out on purpose.
A1S1 = "order 14f amendment 1, stop 1 answer"
PLAIN_NUMBERS: dict[str, dict[str, Any]] = {
    **{w: {"value": v, "source": A1S1} for w, v in (("two", "2"), ("four", "4"), ("five", "5"), ("six", "6"),
                                                    ("seven", "7"), ("eight", "8"), ("nine", "9"), ("ten", "10"))},
    **{w: {"value": v, "source": A1S1} for w, v in (("أربعة", "4"), ("خمسة", "5"), ("ستة", "6"), ("سبعة", "7"),
                                                    ("ثمانية", "8"), ("تسعة", "9"), ("عشرة", "10"))},
}
PLAIN_DUALS: dict[str, dict[str, Any]] = {  # order 14f amendment 1
    "يومين": {"value": "2", "unit": "days", "source": A1},
    "يومان": {"value": "2", "unit": "days", "source": A1},
}

_DIACRITICS = re.compile("[ؐ-ًؚ-ٰٟۖ-ۭـ]")
_FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه",
                       **{chr(0x0660 + d): str(d) for d in range(10)}, **{chr(0x06F0 + d): str(d) for d in range(10)}})
_PROCLITIC = "[وفبلك]?"  # one attached conjunction or preposition before an Arabic word: بالعربية, والإنجليزية


def normalise(text: Any) -> str:
    """Lower case; underscores and hyphens to spaces; Arabic diacritics and tatweel off; alef forms to bare alef,
    alef maqsura to yaa, taa marbuta to haa; Arabic-Indic digits to Western; spaces collapsed."""
    text = _DIACRITICS.sub("", str(text or "")).translate(_FOLD).lower()
    return re.sub(r"\s+", " ", re.sub(r"[_\-]", " ", text)).strip()


def _arabic(form: str) -> bool:
    return any("؀" <= c <= "ۿ" for c in form)


def _body(form: str) -> str:
    """The form as a regex ending at a word boundary, an Arabic form with one optional proclitic before it."""
    escaped = re.escape(normalise(form))
    return (_PROCLITIC if _arabic(form) else "") + escaped + r"(?!\w)"


def _pattern(form: str) -> str:
    return r"(?<!\w)" + _body(form)


def _forms(entry: dict[str, Any]) -> list[str]:
    return [*entry["en"], *entry["ar"]]


def texts(values: Any) -> list[str]:
    """Every item the model wrote, as normalised text: a string as written, anything else as its JSON text."""
    items = values if isinstance(values, list) else [values]
    return [normalise(v if isinstance(v, str) else json.dumps(v, sort_keys=True, ensure_ascii=False))
            for v in items if v not in (None, "")]


def found(values: Any, canonical: Iterable[str]) -> set[str]:
    """The canonical terms (from those asked for) that any item names, by one of its listed forms or by the canonical
    token itself. A word no form matches is not there."""
    written = texts(values)
    hits = set()
    for term in canonical:
        forms = [term, *_forms(TERMS[term])]
        if any(re.search(_pattern(f), t) for f in forms for t in written):
            hits.add(term)
    return hits


def stated_deadlines(text: Any, plain_days: bool = False) -> set[tuple[str, str]]:
    """Every (value, unit) the text states: a number (digits or a listed word) followed by a listed unit form, or an
    Arabic dual. Units are the heads of the rules.json units. With plain_days (order 14f amendment 1) the forms in
    PLAIN_UNITS and PLAIN_DUALS are read too, and one number takes one unit: the longest form read after it."""
    t = normalise(text)
    numbers = {normalise(w): n["value"] for w, n in {**NUMBERS, **(PLAIN_NUMBERS if plain_days else {})}.items()}
    number = "|".join([r"\d+(?:\.\d+)?", *map(re.escape, sorted(numbers, key=len, reverse=True))])
    units = [(u, f) for u, e in UNITS.items() for f in _forms(e)]
    if plain_days:
        units += [(u, f) for u, e in PLAIN_UNITS.items() for f in _forms(e)]
    readings: list[tuple[int, int, str, str]] = []
    for unit, form in units:
        for m in re.finditer(rf"(?<!\w)({number})\s*(?:\(\s*\d+\s*\.?\s*\)\s*)?{_body(form)}", t):
            readings.append((m.start(1), m.end(), numbers.get(m.group(1), m.group(1)), unit))
    if plain_days:
        longest: dict[int, int] = {}
        for start, end, _, _ in readings:
            longest[start] = max(end, longest.get(start, end))
        readings = [r for r in readings if r[1] == longest[r[0]]]
    stated = {(value, unit) for _, _, value, unit in readings}
    for word, dual in [*DUALS.items(), *(PLAIN_DUALS.items() if plain_days else [])]:
        if re.search(_pattern(word), t):
            stated.add((dual["value"], dual["unit"]))
    return stated


_ARTICLE = "(?:ال|ل)?"  # the article after the proclitic: الشكوى, للشكوى and وللشكوى (ل + ال is written لل)


def complaint_hits(text: Any, forms: Iterable[dict[str, Any]]) -> list[str]:
    """Final order 5, part D signal 2 (Stop 1 ruling question 6): the complaint forms the text names. A 'stem' form
    matches at the start of a word, an Arabic one with a conjunction (و, ف) and one proclitic before it; a 'word' form
    matches a whole word, an Arabic one with those and the article before it. Fable's judgment, no research: a false hit costs one
    hand-over."""
    t = normalise(text)
    hits = []
    for row in forms:
        form = normalise(row["form"])
        lead = ("[وف]?" + _PROCLITIC + (_ARTICLE if row["match"] == "word" else "")) if _arabic(row["form"]) else ""
        tail = r"(?!\w)" if row["match"] == "word" else ""
        if re.search(r"(?<!\w)" + lead + re.escape(form) + tail, t):
            hits.append(row["form"])
    return hits


def unit_head(unit: str) -> str:
    return unit.split(",")[0].strip()


def exact(values: Any, canonical: Iterable[str]) -> set[str]:
    """(fail_closed) The canonical terms an item equals whole, after normalising: one of its listed forms or the
    canonical token. A sentence, a negation or an object around the term is not a match."""
    written = set(texts(values))
    return {term for term in canonical
            if any(normalise(f) in written for f in [term, *_forms(TERMS[term])])}


def unit_of(text: Any) -> str:
    """(fail_closed) The rules.json unit head a unit text names whole, by a listed form; '' when none."""
    if not isinstance(text, str):
        return ""
    t = normalise(text)
    return next((unit for unit, entry in UNITS.items() if any(normalise(f) == t for f in [unit, *_forms(entry)])), "")
