"""Final order 6, part A: the context table, built from the sources on disk by `scripts/build_context.py`.

Per document a short name (the manifest `title` cut at the first comma or opening bracket; `title_ar` as written).
Per document and article the article's heading, English and Arabic, copied from the source's own text with the page it
sits on; a heading that is not in the source word for word is left out. Per chunk the first 40 words of its parent
clause where `kb/chunks-full/` holds one. Nothing is typed by hand, translated or written from memory.

The context only changes the string an index embeds (`embedded`). The quoted clause text, `retrieval._corpus()` and
every chunk stay as they are.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Iterable

from onyx import kb

CONTEXT = kb.KB_DIR / "context.json"
PARENT_WORDS = 40  # Fable's cap, final order 6
SEPARATOR = " > "
# The order's table: the parts each variant puts in front of the clause, per language side.
VARIANTS = {"ctx1-bge-m3": ("short",), "ctx2-bge-m3": ("short", "heading"),
            "ctx3-bge-m3": ("short", "heading", "parent")}
_ARABIC = re.compile(r"[؀-ۿ]")
_BROKEN = re.compile(r"[ﭐ-﷿ﹰ-﻿�]")  # presentation forms or a replacement mark: a broken layer
_TERMINAL = (".", ":", ";", "؛", "،")


def short_name(title: str) -> str:
    """The manifest title cut at the first comma or opening bracket."""
    return re.split(r"[,(]", title, maxsplit=1)[0].strip()


def parent_of(clause: str) -> str | None:
    """4.22.1 has 4.22; 34(1) has 34; an article or a named clause has none."""
    if m := re.fullmatch(r"(\d+(?: bis)?)\(\d+\)", clause):
        return m.group(1)
    if re.fullmatch(r"\d+(\.\d+)+", clause):
        return clause.rsplit(".", 1)[0]
    return None


def first_words(text: str, n: int = PARENT_WORDS) -> str:
    return " ".join(text.split()[:n])


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _compact(text: str) -> str:
    return re.sub(r"\s+", "", text)


def _is_arabic(text: str) -> bool:
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(bool(_ARABIC.match(c)) for c in letters) / len(letters) > 0.5


def _title_case(line: str) -> bool:
    """Most longer words capitalised, as headings are and first sentences are not."""
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z'’-]*", line) if len(w) > 3]
    return not words or sum(w[0].isupper() for w in words) / len(words) >= 0.5


def _continues(line: str, arabic: bool) -> bool:
    """A wrapped heading's next line: short, no closing stop, no number, and heading-like."""
    text = line.strip()
    if not text or len(text) >= 60 or text.endswith(_TERMINAL) or text[0].isdigit() or "===" in text:
        return False
    return _is_arabic(text) and not _BROKEN.search(text) if arabic else (text[0].islower() or _title_case(text))


# --- pages -------------------------------------------------------------------------------------------------------------

Page = tuple[int, str]  # (PDF page index, line)


def pdf_lines(path: Path) -> list[Page]:
    """Every line of the source with its PDF page index, as the chunks count pages; pypdf, as `kb chunk` reads TDRA
    Arabic."""
    import pypdf

    return [(number, line) for number, page in enumerate(pypdf.PdfReader(path).pages, 1)
            for line in (page.extract_text() or "").splitlines()]


def text_lines(path: Path) -> list[Page]:
    return [(1, line) for line in kb.read_text(path).splitlines()]


def source_lines(path: Path) -> list[Page]:
    return pdf_lines(path) if path.suffix == ".pdf" else text_lines(path)


# --- headings ------------------------------------------------------------------------------------------------------------

def _marker(article: str) -> re.Pattern[str]:
    """`Article (4)`, `Article 4-`, `Article (79) BIS`: the article's own heading line, never a cross-reference such as
    `Article (5) of this Resolution` or `Article 6.1,`."""
    number, bis = article.split()[0], " bis" in article
    tail = r"\s*BIS\b[^A-Za-z]*" if bis else r"(?!\s*BIS)"
    return re.compile(rf"^\s*Article\s*\(?\s*{number}\s*\)?{tail}(?![.\d;,])\s*(?:[-–]\s*)?(?P<rest>.*)$")


def _english_part(rest: str) -> str:
    """'Conditions of License ( المادة3 ) شروط الرخصة' -> 'Conditions of License' (the licence is bilingual)."""
    match = _ARABIC.search(rest)
    head = rest[:match.start()] if match else rest
    return re.sub(r"\s*\(\s*$", "", head).strip()


def _article_heading(lines: list[Page], article: str) -> tuple[str, int] | None:
    pattern = _marker(article)
    for i, (page, line) in enumerate(lines):
        m = pattern.match(line)
        if not m or "...." in line:
            continue
        rest = _english_part(m.group("rest"))
        if rest and (rest[0].islower() or rest.startswith("of ")):
            continue
        j = i + 1
        if not rest:
            while j < len(lines) and not lines[j][1].strip():
                j += 1
            if j >= len(lines):
                return None
            candidate = lines[j][1].strip()
            if (len(candidate) >= 120 or candidate.endswith(_TERMINAL) or candidate[0].isdigit()
                    or not _title_case(candidate) or _is_arabic(candidate)):
                return None  # the article has no title
            rest, j = candidate, j + 1
        while j < len(lines) and _continues(lines[j][1], arabic=False):
            rest, j = f"{rest} {lines[j][1].strip()}", j + 1
        return squash(rest), page
    return None


def _toc_title(lines: list[Page], number: str) -> str | None:
    toc = re.compile(rf"^\s*{re.escape(number)}\.?\s+(?P<title>[A-Z‘].*?)\s*\.{{3,}}[\s.]*\d+\s*$")
    for _, line in lines:
        if m := toc.match(line):
            return squash(m.group("title"))
    return None


def _decimal_heading(lines: list[Page], article: str, window: int = 12) -> tuple[str, int] | None:
    """`4. Subscriber’s Agreement ...`, `7 High-level architectural requirements`: a numbered line followed by its
    first sub-clause, never a contents line or a footnote. A heading wrapped over lines is joined only as far as the
    contents line of the same number says it runs."""
    number = article.split()[0]
    head = re.compile(rf"^\s*{number}\.?\s+(?P<rest>[A-Z‘].*?)\s*$")
    child = re.compile(rf"^\s*{number}\.\d")
    toc = _toc_title(lines, number)
    for i, (page, line) in enumerate(lines):
        m = head.match(line)
        if not m or "...." in line or re.search(r"\s\d+\s*$", line):
            continue
        if toc and not _compact(toc).startswith(_compact(m.group("rest"))[:12]):
            continue  # a footnote of the same number
        if not toc and not any(child.match(l) for _, l in lines[i + 1:i + 1 + window]):
            continue
        rest, j = m.group("rest"), i + 1
        while toc and j < len(lines) and lines[j][1].strip() and \
                _compact(toc).startswith(_compact(f"{rest} {lines[j][1]}")):
            rest, j = f"{rest} {lines[j][1].strip()}", j + 1
        if toc and not _compact(toc).startswith(_compact(rest)):  # the body runs past its contents line
            while j < len(lines) and _continues(lines[j][1], arabic=False):
                rest, j = f"{rest} {lines[j][1].strip()}", j + 1
        return squash(rest), page
    return None


def english_heading(lines: list[Page], article: str) -> tuple[str, int] | None:
    if not re.match(r"\d", article):
        return None  # a named passage (the WAM guide) has no article
    return _article_heading(lines, article) or _decimal_heading(lines, article)


def arabic_heading(lines: list[Page], article: str, window: int = 6) -> tuple[str, int] | None:
    """`المادة (4)` then its title line; or `4. <title>` followed by `4.1.` (the CPR). The licence's bilingual line
    gives its Arabic title after the bracketed `المادة`. A line from a broken text layer is left out."""
    if not re.match(r"\d", article):
        return None
    number, bis = article.split()[0], " bis" in article
    marker = re.compile(rf"^\s*المادة\s*\(\s*{number}\s*\)\s*(?P<bis>مكرر\S*)?.*$")
    bilingual = re.compile(rf"^\s*Article\s*\(\s*{number}\s*\).*?\)\s*(?P<title>[؀-ۿ][^()]*)$")
    numbered = re.compile(rf"^\s*{number}\.\s+(?P<rest>.+?)\s*$")
    child = re.compile(rf"^\s*{number}\.1\.")
    for i, (page, line) in enumerate(lines):
        if "...." in line:
            continue
        if (m := bilingual.match(line)) and not bis:
            return _clean_ar(m.group("title"), page)
        if (m := marker.match(line)) and bool(m.group("bis")) == bis and _compact(line).startswith("المادة"):
            j = i + 1
            while j < len(lines) and not lines[j][1].strip():
                j += 1
            if j >= len(lines):
                return None
            title = lines[j][1].strip()
            if len(title) >= 100 or title.endswith(_TERMINAL) or title[0].isdigit() or not _is_arabic(title):
                return None
            j += 1
            while j < len(lines) and _continues(lines[j][1], arabic=True):
                title, j = f"{title} {lines[j][1].strip()}", j + 1
            return _clean_ar(title, page)
        if (m := numbered.match(line)) and _is_arabic(m.group("rest")) and not m.group("rest").endswith("؛") \
                and any(child.match(l) for _, l in lines[i + 1:i + 1 + window]):
            return _clean_ar(m.group("rest"), page)
    return None


def _clean_ar(title: str, page: int) -> tuple[str, int] | None:
    title = squash(title)
    return None if not title or _BROKEN.search(title) else (title, page)


def in_source(text: str, lines: list[Page], page: int) -> bool:
    """The heading check: the words, spaces aside, stand on that page of the source."""
    return _compact(text) in _compact("\n".join(line for p, line in lines if p == page))


# --- the table ---------------------------------------------------------------------------------------------------------

def _rows(manifest: Path) -> dict[str, dict[str, str]]:
    with manifest.open(encoding="utf-8", newline="") as f:
        return {row["document_id"]: row for row in csv.DictReader(f)}


def _chunks(folder: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for path in sorted(folder.glob("*.jsonl"))
            for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def english_source(sources: Path, document_id: str) -> Path | None:
    return next((p for p in (sources / f"{document_id}.pdf", sources / f"{document_id}.txt") if p.exists()), None)


def arabic_sources(sources: Path, rows: dict[str, dict[str, str]], document_id: str) -> list[Path]:
    """The Arabic source of the same instrument, or the document itself when it is bilingual or Arabic."""
    row = rows[document_id]
    if "ar" in row["language"].split(","):
        own = english_source(sources, document_id)
        return [own] if own else []
    paired = [r for r in rows.values() if r["instrument"] == row["instrument"] and r["language"] == "ar"]
    return [p for r in paired if (p := sources / f"{r['document_id']}.pdf").exists()]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(sources: Path, chunks_full: Path, chunks: Path = kb.CHUNKS_DIR,
          manifest: Path = kb.KB_DIR / "manifest.csv", log: Any = print) -> dict[str, Any]:
    rows, committed, full = _rows(manifest), _chunks(chunks), {}
    for c in _chunks(chunks_full):
        full[(c["document_id"], c["clause"])] = c
    documents, headings, parents, read, checks = {}, {}, {}, {}, []
    for document_id in sorted({c["document_id"] for c in committed}):
        row = rows[document_id]
        documents[document_id] = {"en": short_name(row["title"]),
                                  **({"ar": row["title_ar"].strip()} if row["title_ar"].strip() else {})}
        en_path = english_source(sources, document_id)
        en_lines = source_lines(en_path) if en_path else []
        ar_paths = arabic_sources(sources, rows, document_id)
        ar_lines = [(p, source_lines(p)) for p in ar_paths]
        for path in ([en_path] if en_path else []) + ar_paths:
            read[path.name] = _sha(path)
        for article in sorted({c["article"] for c in committed if c["document_id"] == document_id}, key=_order):
            entry: dict[str, Any] = {}
            if en_lines and (found := english_heading(en_lines, article)):
                text, page = found
                ok = in_source(text, en_lines, page)
                checks.append((document_id, article, "en", text, page, ok))
                if ok:
                    entry["en"] = {"text": text, "page": page, "file": en_path.name}
            for path, lines in ar_lines:
                if found := arabic_heading(lines, article):
                    text, page = found
                    ok = in_source(text, lines, page)
                    checks.append((document_id, article, "ar", text, page, ok))
                    if ok:
                        entry["ar"] = {"text": text, "page": page, "file": path.name}
                        break
            if entry:
                headings.setdefault(document_id, {})[article] = entry
    for c in committed:
        clause = parent_of(c["clause"])
        if clause and (parent := full.get((c["document_id"], clause))):
            words = {lang: first_words(parent[f"text_{lang}"]) for lang in ("en", "ar") if parent[f"text_{lang}"].strip()}
            if words:
                parents[f"{c['document_id']}:{c['clause']}"] = {"clause": clause, **words}
    for document_id, article, lang, text, page, ok in checks:
        log(f"heading {'found' if ok else 'NOT FOUND'}: {document_id} {article} {lang} p. {page}")
    log(f"heading check: {sum(c[5] for c in checks)} found, {sum(not c[5] for c in checks)} not found")
    return {"documents": documents, "headings": headings, "parents": parents, "sources_sha256": read,
            "parent_words": PARENT_WORDS}


def _order(article: str) -> tuple[int, str]:
    m = re.match(r"\d+", article)
    return (int(m.group()) if m else 10**6, article)


def write(table: dict[str, Any], path: Path = CONTEXT) -> None:
    path.write_text(json.dumps(table, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8",
                    newline="\n")


def load(path: Path = CONTEXT) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def counts(table: dict[str, Any], chunks: Iterable[dict[str, Any]]) -> dict[str, int]:
    """Chunks with a short name, an English heading, an Arabic heading, a parent."""
    chunks = list(chunks)
    heading = lambda c, lang: lang in table["headings"].get(c["document_id"], {}).get(c["article"], {})
    return {"chunks": len(chunks),
            "short_name": sum(c["document_id"] in table["documents"] for c in chunks),
            "heading_en": sum(heading(c, "en") for c in chunks),
            "heading_ar": sum(heading(c, "ar") for c in chunks),
            "parent": sum(f"{c['document_id']}:{c['clause']}" in table["parents"] for c in chunks)}


# --- the embedded string -------------------------------------------------------------------------------------------------

def parts(chunk: dict[str, Any], table: dict[str, Any], lang: str) -> dict[str, str]:
    """The context parts one language side has; a part that does not exist is not there."""
    cid = f"{chunk['document_id']}:{chunk['clause']}"
    found = {"short": table["documents"].get(chunk["document_id"], {}).get(lang, ""),
             "heading": table["headings"].get(chunk["document_id"], {}).get(chunk["article"], {}).get(lang, {}).get("text", ""),
             "parent": table["parents"].get(cid, {}).get(lang, "")}
    return {k: v for k, v in found.items() if v}


def embedded(chunk: dict[str, Any], variant: str, table: dict[str, Any]) -> str:
    """`short name > article heading > parent text > clause`, English side then Arabic side, as `kb ingest` joins
    the two texts. The clause text is the chunk's own, unchanged."""
    sides = []
    for lang in ("en", "ar"):
        have = parts(chunk, table, lang)
        sides.append(SEPARATOR.join([*(have[p] for p in VARIANTS[variant] if p in have),
                                     *([chunk[f"text_{lang}"]] if chunk[f"text_{lang}"] else [])]))
    return "\n".join(side for side in sides if side).strip()


def context_parts(variant: str) -> int:
    """The number of parts a name adds: the tie rule's 'fewer parts'."""
    return len(VARIANTS.get(variant, ()))
