"""Final order 14f amendment 1, fit-check lines 2 to 4: day forms after numbers in every recorded message, number
words or week/month forms (printed for Fable only), and term_days per catalogue item. No model call.

    uv run python -X utf8 scripts/plain_days_fitcheck_14f_a1.py"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from onyx import terms, tools  # noqa: E402

DAY_FORMS = ["working days", "working day", "days", "day", "أيام", "يوم", "يوماً"]
WEEK_MONTH = ["week", "weeks", "month", "months", "أسبوع", "أسبوعين", "أسابيع", "شهر", "شهرين", "أشهر", "شهور"]
NUM_WORDS_EN = ("one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fourteen|fifteen|twenty|thirty|"
                "sixty|ninety")
NUM_WORDS_AR = ("واحد|اثنين|اثنان|ثلاث|ثلاثه|اربع|اربعه|خمس|خمسه|ست|سته|سبع|سبعه|ثماني|ثمانيه|تسع|تسعه|عشر|عشره|"
                "عشرين|عشرون|ثلاثين|ثلاثون|ستين|تسعين")


def messages() -> list[str]:
    out = []
    for p in sorted((REPO / "runs").rglob("*.jsonl")):
        for line in p.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("action") != "propose" or not isinstance(e.get("new_value"), dict):
                continue
            for prop in e["new_value"].get("proposals") or []:
                args = prop.get("args") if isinstance(prop, dict) else None
                if isinstance(args, dict) and isinstance(args.get("message"), str):
                    out.append(args["message"])
    return out


def main() -> int:
    msgs = messages()
    print(f"recorded messages (any verb): {len(msgs)}")
    norm = [terms.normalise(m) for m in msgs]
    print("\nline 2: digits directly before a day form (count per form, then distinct phrases)")
    per_form, phrases = Counter(), Counter()
    for t in norm:
        for form in sorted(DAY_FORMS, key=len, reverse=True):
            f = terms.normalise(form)
            pre = "[وفبلك]?" if terms._arabic(form) else ""
            for m in re.finditer(rf"(?<![\w.])(\d+)\s*{pre}{re.escape(f)}(?!\w)", t):
                per_form[form] += 1
                phrases[m.group(0)] += 1
    for form in DAY_FORMS:
        print(f"  {form}: {per_form[form]}")
    for ph, n in phrases.most_common():
        print(f"  {n:4d}  {ph}")
    other = Counter()
    for t in norm:
        for m in re.finditer(r"(?<![\w.])\d+\s*(\w+)", t):
            w = m.group(1)
            if re.fullmatch(r"(يوم\w*|ايام\w*|day\w*|\w*يوم)", w) and w not in {terms.normalise(x) for x in DAY_FORMS}:
                other[m.group(0)] += 1
    print("  other day-like words after digits (not in The forms):", dict(other) or "none")
    print("\nline 3 (print only, for Fable): up to 20 phrases each")
    words = Counter()
    for t in norm:
        for m in re.finditer(rf"(?<!\w)({NUM_WORDS_EN}|{NUM_WORDS_AR})\s+(?:{'|'.join(map(re.escape, map(terms.normalise, DAY_FORMS)))})(?!\w)", t):
            words[m.group(0)] += 1
    print("  number word before a day form:")
    for ph, n in words.most_common(20):
        print(f"  {n:4d}  {ph}")
    wm = Counter()
    wmf = "|".join(map(re.escape, map(terms.normalise, sorted(WEEK_MONTH, key=len, reverse=True))))
    for t in norm:
        for m in re.finditer(rf"(?<!\w)(\d+|{NUM_WORDS_EN}|{NUM_WORDS_AR})\s+(?:{wmf})(?!\w)", t):
            wm[m.group(0)] += 1
    print("  number before a week or month form:")
    for ph, n in wm.most_common(20):
        print(f"  {n:4d}  {ph}")
    print("\nline 4: term_days per catalogue item")
    cat = tools.demo().get("catalogue") or []
    for item in cat:
        print(f"  {item.get('sku')}: {item.get('term_days')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
