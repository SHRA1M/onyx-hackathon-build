"""Final order 36, A.5: copy the gap line's label, en and ar, by code from the order into onyx/data/page_text.json under
`adviser_gap_beside`. The builder writes no Arabic and retypes none: both strings are read from the order's // block.

    uv run python -X utf8 scripts/label_beside_gap_36.py [--replace]

--replace: the key is already in page_text.json and the order's line has since changed (Iyas's eye-check,
2026-11-29, `final-order-36-label-change-2026-11-29-iyas.md` in hq); its value is replaced in place, on its own line.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ORDER = REPO / "docs" / "work-orders" / "2026-11-29-final-order-36-answer-beside-gap.md"
PAGE_TEXT = REPO / "onyx" / "data" / "page_text.json"
KEY = "adviser_gap_beside"


def label() -> dict[str, str]:
    """The en and ar lines of the order's one // block that holds them, after their `en: ` and `ar: ` prefixes."""
    lines = ORDER.read_text(encoding="utf-8").splitlines()
    en = [x[4:] for x in lines if x.startswith("en: ")]
    ar = [x[4:] for x in lines if x.startswith("ar: ")]
    if len(en) != 1 or len(ar) != 1:
        raise SystemExit(f"the order holds {len(en)} en and {len(ar)} ar label lines, not one each; nothing written")
    return {"en": en[0], "ar": ar[0]}


def main(replace: bool = False) -> None:
    text = PAGE_TEXT.read_text(encoding="utf-8")
    words = json.loads(text)
    value = label()
    if words.get(KEY) == value:
        print(f"{KEY}: already equal to the order; nothing written")
        return
    if KEY in words and replace:
        old = next(x for x in text.splitlines() if x.startswith(f' "{KEY}":'))
        line = f' "{KEY}": {json.dumps(value, ensure_ascii=False)},'
        PAGE_TEXT.write_text(text.replace(old + "\n", line + "\n", 1), encoding="utf-8", newline="\n")
        assert json.loads(PAGE_TEXT.read_text(encoding="utf-8"))[KEY] == value
        print(f"{KEY} replaced in {PAGE_TEXT.relative_to(REPO).as_posix()}, copied from the order: en {len(value['en'])} "
              f"characters, ar {len(value['ar'])} characters")
        return
    if KEY in words:
        raise SystemExit(f"{KEY} is in page_text.json with another value; nothing written")
    # one line added after adviser_answer, in the file's own one-entry-per-line form
    anchor = next(x for x in text.splitlines() if x.startswith(' "adviser_answer":'))
    line = f' "{KEY}": {json.dumps(value, ensure_ascii=False)},'
    PAGE_TEXT.write_text(text.replace(anchor + "\n", anchor + "\n" + line + "\n", 1), encoding="utf-8", newline="\n")
    assert json.loads(PAGE_TEXT.read_text(encoding="utf-8"))[KEY] == value
    print(f"{KEY} added to {PAGE_TEXT.relative_to(REPO).as_posix()}, copied from the order: en {len(value['en'])} "
          f"characters, ar {len(value['ar'])} characters")


if __name__ == "__main__":
    main(replace="--replace" in sys.argv[1:])
