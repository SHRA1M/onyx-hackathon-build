"""Final order 61, step 2: the clause check. Every clause id that can be shown to staff (every rules.json id; every
committed chunk of a document in the adviser's mandate) is checked by onyx.live.clause_source_check, the one check the
server also uses: its document a VERIFIED kb/manifest.csv row with an https url; each quote word for word in its
stored text. This script also checks each id's chunk against the maintainer copy in kb/chunks-full/ (the stored text
the order names), prints the page, then calls each distinct web address once (one test call first; 30 s; 2 tries).

Run: python scripts/check_clause_sources_61.py [--no-web]
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from onyx import data, gate, kb, live  # noqa: E402

TIMEOUT, TRIES = 30, 2


def full_chunk(document_id: str, clause: str) -> dict | None:
    path = kb.CHUNKS_FULL_DIR / f"{document_id}.jsonl"
    if not path.exists():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            if row["clause"] == clause:
                return row
    return None


def status(url: str) -> str:
    last = ""
    for _ in range(TRIES):
        request = urllib.request.Request(url, method="GET", headers={"User-Agent": "Mozilla/5.0 (link check)"})
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                return str(response.status)
        except urllib.error.HTTPError as error:
            last = str(error.code)
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            last = f"no answer ({type(error).__name__}: {getattr(error, 'reason', error)})"
    return last


def main() -> int:
    sources, failures = live.clause_source_check()
    rules = {r["id"]: r for r in data.load_rules()}
    checked = len(sources) + len(failures)
    print(f"ids checked: {checked} ({len(rules)} rules.json ids, {checked - len(rules)} adviser chunk ids)")
    print(f"ids passing: {len(sources)}")
    print(f"ids failing: {len(failures)}")
    for cid, why in sorted(failures.items()):
        print(f"  FAIL {cid}: {why}")

    # The stored text: each passing id's chunk, and each rule's quote, against kb/chunks-full/.
    full_misses = []
    for cid in sorted(sources):
        if cid in rules:
            document_id, clause = rules[cid]["document_id"], rules[cid]["chunk"]
        else:
            document_id, _, clause = cid.partition(":")
        committed = kb.get_chunk(document_id, clause)
        full = full_chunk(document_id, clause)
        if full is None:
            full_misses.append(f"{cid}: no chunk {document_id}:{clause} in kb/chunks-full/")
        elif gate._normalize(full.get("text_en", "")) != gate._normalize(committed.get("text_en", "")):
            # The text layer's spaces inside a word ("anti-\ncompetitive" read as "anti- competitive", "pur suant"):
            # kb/chunks/ joined them in the quote audit of 2026-10-21 (commit 3346010); kb/chunks-full/ keeps the raw.
            same = full.get("text_en", "").replace(" ", "").replace("\n", "") == \
                committed.get("text_en", "").replace(" ", "").replace("\n", "")
            quoted = cid in rules and gate._normalize(rules[cid]["quote"]) in gate._normalize(full.get("text_en", ""))
            full_misses.append(f"{cid}: kb/chunks-full/ differs from kb/chunks/ "
                               + ("only by spaces inside words (the raw text layer); " if same else "IN WORDS; ")
                               + ("" if cid not in rules else "the quote is word for word in kb/chunks-full/ too"
                                  if quoted else "the quote stands in kb/chunks/ (the gate's text), not in the raw "
                                                 "kb/chunks-full/ copy"))
        elif cid in rules and gate._normalize(rules[cid]["quote"]) not in (
                gate._normalize(full.get("text_en", "")) + " | " + gate._normalize(full.get("text_ar", ""))):
            full_misses.append(f"{cid}: the quote is not in kb/chunks-full/")
    print(f"kb/chunks-full/ cross-check: {len(sources) - len(full_misses)} of {len(sources)} equal")
    for miss in full_misses:
        print(f"  NOTE {miss}")

    with_page = sum(1 for s in sources.values() if s["page"])
    print(f"pages: {with_page} passing ids carry a PDF page (#page=N); {len(sources) - with_page} open at the start")
    print("each passing id: id | page | title | url")
    for cid in sorted(sources):
        s = sources[cid]
        print(f"  {cid} | {s['page'] or '-'} | {s['title']} | {s['url']}")

    if "--no-web" in sys.argv:
        print("web addresses: not called (--no-web)")
        return 0
    urls = sorted({s["url"] for s in sources.values()})
    print(f"web addresses: {len(urls)} distinct; one test call first ({TIMEOUT} s, {TRIES} tries)", flush=True)
    first = status(urls[0])
    print(f"  test call {first} {urls[0]}", flush=True)
    for url in urls[1:]:
        print(f"  {status(url)} {url}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
