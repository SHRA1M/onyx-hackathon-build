"""Final order 28 (Fable, 2026-11-26): a clause that continues its parent's sentence, and the parent's lead-in line.

A clause is a continuation when its English text (the chunk text, which starts after the clause's own number) starts
with a lower-case letter. Its lead-in is its parent clause's text from the start to the first colon, colon included,
when that colon comes before the parent's first child number. When the parent is itself a continuation, the parent's
own lead-in goes in front, joined by one space, the same way. No parent on file, or no such colon: no lead-in. The
Arabic side is the same parent's Arabic text up to its first colon, where the Arabic side exists.

Every lead-in is copied by code from kb/chunks-full/ (maintainer only, gitignored) into kb/lead-in.json (committed), for
the committed clauses (kb/chunks/, the only clauses an agent can be handed). Nothing is typed by hand. The table is
read under the run flag `lead_in`, by the adviser alone (onyx/agents/base.py, Agent.messages_v6). The gate and the
quote check never read it: a quote taken from a lead-in is not in the cited clause's text and fails as before.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable

from onyx import kb
from onyx.context import parent_of

LEAD_IN = kb.KB_DIR / "lead-in.json"
MARK = ("⟨", "⟩")  # the builder's mark: the parent's line, not the clause's own words, not to be quoted
SIDES = ("en", "ar")


def continues(text_en: str) -> bool:
    text = text_en.lstrip()
    return bool(text) and text[0].isalpha() and text[0].islower()


def _child_label(parent: str, child: str) -> str:
    """26.7 -> 26.7.1 is written "26.7.1"; 34 -> 34(1) is written "(1)"."""
    return child if child.startswith(parent + ".") else child[len(parent):]


def _cut(text: str, first_child: str | None) -> str | None:
    colon = text.find(":")
    if colon < 0:
        return None
    if first_child is not None and 0 <= text.find(first_child) < colon:
        return None
    return text[:colon + 1]


class _Full:
    def __init__(self, full: Iterable[dict[str, Any]]) -> None:
        self.by_id: dict[tuple[str, str], dict[str, Any]] = {}
        self.first_child: dict[tuple[str, str], str] = {}
        for c in full:
            key = (c["document_id"], c["clause"])
            self.by_id.setdefault(key, c)
            parent = parent_of(c["clause"])
            if parent is not None:
                self.first_child.setdefault((c["document_id"], parent), _child_label(parent, c["clause"]))

    def lead(self, document_id: str, clause: str, side: str, depth: int = 0) -> str | None:
        parent = parent_of(clause)
        chunk = self.by_id.get((document_id, parent)) if parent is not None else None
        if chunk is None or depth > 10:
            return None
        own = _cut(chunk.get(f"text_{side}") or "", self.first_child.get((document_id, parent)))
        if own is None:
            return None
        if continues(chunk["text_en"]):
            up = self.lead(document_id, parent, side, depth + 1)
            if up:
                own = f"{up} {own}"
        return own


def lead_ins(chunks: Iterable[dict[str, Any]], full: Iterable[dict[str, Any]]) -> dict[str, dict[str, str]]:
    """{chunk id: {clause (the parent), en, ar where found}} for each continuation of `chunks` with an English
    lead-in, its parent looked up in `full`."""
    index, table = _Full(full), {}
    for c in chunks:
        if not continues(c["text_en"]):
            continue
        en = index.lead(c["document_id"], c["clause"], "en")
        if en is None:
            continue
        entry = {"clause": parent_of(c["clause"]), "en": en}
        if ar := index.lead(c["document_id"], c["clause"], "ar"):
            entry["ar"] = ar
        table[f"{c['document_id']}:{c['clause']}"] = entry
    return table


def without(chunks: Iterable[dict[str, Any]], full: Iterable[dict[str, Any]]) -> list[str]:
    """The continuations of `chunks` with no English lead-in, in order."""
    chunks = list(chunks)
    found = lead_ins(chunks, full)
    return [f"{c['document_id']}:{c['clause']}" for c in chunks
            if continues(c["text_en"]) and f"{c['document_id']}:{c['clause']}" not in found]


def _read(folder: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for path in sorted(folder.glob("*.jsonl"))
            for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def committed() -> list[dict[str, Any]]:
    return _read(kb.CHUNKS_DIR)


def full_chunks() -> list[dict[str, Any]]:
    if not kb.CHUNKS_FULL_DIR.exists():
        raise FileNotFoundError(f"{kb.CHUNKS_FULL_DIR}: not on this machine (maintainer only); run `kb chunk` first")
    return _read(kb.CHUNKS_FULL_DIR)


def build() -> dict[str, dict[str, str]]:
    return lead_ins(committed(), full_chunks())


def write(table: dict[str, dict[str, str]], path: Path = LEAD_IN) -> None:
    path.write_text(json.dumps(table, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8",
                    newline="\n")


@lru_cache(maxsize=1)
def _loaded(path: str) -> dict[str, dict[str, str]]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load(path: Path = LEAD_IN) -> dict[str, dict[str, str]]:
    return _loaded(str(path))


def of(chunk_id: str) -> dict[str, str] | None:
    return load().get(chunk_id)


def entry(chunk: dict[str, Any], lang: str) -> str:
    """One entry of the clause list as the adviser reads it under the flag: the lead-in, marked, in front of the
    clause text, on each side that has one. Without a lead-in, the entry as every agent reads it."""
    cid = f"{chunk['document_id']}:{chunk['clause']}"
    found = of(cid) or {}
    open_, close = MARK
    lead = lambda side: f"{open_}{found[side]}{close} " if side in found else ""
    text = f"[{cid}] {lead('en')}{chunk['text_en']}"
    if lang == "ar" and chunk["text_ar"]:
        text += f"\n(Arabic) {lead('ar')}{chunk['text_ar']}"
    return text
