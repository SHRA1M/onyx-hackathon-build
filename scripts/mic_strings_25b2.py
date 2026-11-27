"""Final order 25b-2: copy the six mic strings, en and ar, by code from the strings file into onyx/data/page_text.json.
No string is typed here. Run: uv run python scripts/mic_strings_25b2.py"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from words_buttons_25b1 import dump_page, page_entries  # noqa: E402

STRINGS = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\order-25b-2-strings-2026-11-27-fable.json")
PAGE_TEXT = REPO / "onyx" / "data" / "page_text.json"


def main() -> int:
    strings = json.loads(STRINGS.read_text(encoding="utf-8"))
    old = json.loads(PAGE_TEXT.read_text(encoding="utf-8"))
    new = page_entries({"page_text": strings["page_text"], "staff_page_text": {}}, old)
    added = [k for k in new if k not in old]
    PAGE_TEXT.write_bytes(dump_page(new).encode("utf-8"))
    print(f"added {len(added)} keys: {added}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
