"""Final order 25b-1, A.1, B.1 and C.3: copy every string of the order from the strings file into
onyx/data/live_text.json and onyx/data/page_text.json, by code. The builder writes no Arabic and retypes none.

    uv run python scripts/words_buttons_25b1.py [--strings PATH] [--check]

--check rewrites nothing and fails when a copied value differs from the strings file. The old entries of both files
(`sentences`, `why`, `units`, every English label not named in the strings file) are left as they are."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
STRINGS = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\order-25b-1-strings-2026-11-26-fable.json")
LIVE_TEXT = REPO / "onyx" / "data" / "live_text.json"
PAGE_TEXT = REPO / "onyx" / "data" / "page_text.json"
AGREED = "agreed 2026-11-20 (customer-sentences-draft-2026-11-20.html)"
NEW = "new, order 25b-1"


def _strip_about(value: dict) -> dict:
    return {k: v for k, v in value.items() if k != "about"}


def live_entries(strings: dict) -> dict:
    """The five entries live_text.json gains, each marked unchecked with its source."""
    sentences = {}
    for name, s in strings["sentences"].items():
        sentences[name] = {"n": s["n"], "en": s["en"], "ar": s["ar"], "checked": False,
                           "source": NEW if s.get("new") else AGREED}
    term = {name: {**v, "checked": False, "source": NEW} for name, v in _strip_about(strings["sale_term"]).items()}
    units = {"about": strings["units"]["about"]}  # the note on the form for 2 business days (part F shows it)
    for name, v in _strip_about(strings["units"]).items():
        units[name] = {"en": v["en"], "ar": v["ar"], "checked": False,
                       "source": NEW if v.get("new") else "agreed 2026-11-20 except the form for 2 (strings file note)"}
    reasons = {name: {**v, "checked": False, "source": NEW} for name, v in _strip_about(strings["block_reasons"]).items()}
    people = {**_strip_about(strings["people"]), "checked": False, "source": NEW}
    return {"sentences_v2": sentences, "sale_term": term, "unit_forms": units, "block_reasons": reasons,
            "people": people}


def page_entries(strings: dict, old: dict) -> dict:
    """page_text.json with the strings file's customer labels (Arabic added, English replaced where given, new ones
    added) and the staff labels (English only)."""
    out = {k: dict(v) for k, v in old.items()}
    for name, v in _strip_about(strings["page_text"]).items():
        entry = out.setdefault(name, {})
        for lang in ("en", "ar"):
            if lang in v:
                entry[lang] = v[lang]
    for name, v in _strip_about(strings["staff_page_text"]).items():
        out.setdefault(name, {})["en"] = v["en"]
    return out


def dump_live(value: dict) -> str:
    return json.dumps(value, ensure_ascii=False, indent=1) + "\n"


def dump_page(value: dict) -> str:
    rows = (" " + json.dumps(k) + ": " + json.dumps(v, ensure_ascii=False) for k, v in value.items())
    return "{\n" + ",\n".join(rows) + "\n}\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strings", type=Path, default=STRINGS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    strings = json.loads(args.strings.read_text(encoding="utf-8"))
    live_text = json.loads(LIVE_TEXT.read_text(encoding="utf-8"))
    page_text = json.loads(PAGE_TEXT.read_text(encoding="utf-8"))
    new_live = {**live_text, **live_entries(strings)}
    new_page = page_entries(strings, page_text)
    texts = {LIVE_TEXT: dump_live(new_live), PAGE_TEXT: dump_page(new_page)}
    if args.check:
        stale = [p.name for p, t in texts.items() if p.read_text(encoding="utf-8") != t]
        print("stale: " + ", ".join(stale) if stale else "both files equal the strings file")
        return 1 if stale else 0
    for path, text in texts.items():
        path.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {path.relative_to(REPO).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
