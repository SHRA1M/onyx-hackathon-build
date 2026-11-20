"""Final order 6, part A: build kb/context.json from the sources on disk, print the heading check and the counts, and
write the full table (short names and headings, both languages, with pages) as a Markdown file.

    uv run python -X utf8 scripts/build_context.py --sources <kb/sources> --chunks-full <kb/chunks-full> --table <file.md>

The sources and the full chunks are git-ignored; another worktree's copies may be read, never written.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from onyx import context, kb  # noqa: E402


def table_markdown(table: dict) -> str:
    lines = ["# Context table, final order 6 part A", "",
             "Built by `scripts/build_context.py` from the sources on disk; nothing typed, translated or checked by a "
             "person. Arabic is source text, used only inside the embedded string.", "",
             "## Short names", "", "| Document | English | Arabic |", "|---|---|---|"]
    lines += [f"| {d} | {n['en']} | {n.get('ar', '')} |" for d, n in sorted(table["documents"].items())]
    lines += ["", "## Article headings", "", "| Document | Article | English | Page | Arabic | Page (file) |",
              "|---|---|---|---|---|---|"]
    for document_id, by_article in sorted(table["headings"].items()):
        for article, entry in sorted(by_article.items(), key=lambda kv: context._order(kv[0])):
            en, ar = entry.get("en", {}), entry.get("ar", {})
            lines.append(f"| {document_id} | {article} | {en.get('text', '')} | {en.get('page', '')} | "
                         f"{ar.get('text', '')} | {f'{ar['page']} ({ar['file']})' if ar else ''} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", default=str(kb.SOURCES_DIR))
    parser.add_argument("--chunks-full", default=str(kb.CHUNKS_FULL_DIR))
    parser.add_argument("--out", default=str(context.CONTEXT))
    parser.add_argument("--table", help="the Markdown table for the report-back")
    args = parser.parse_args(argv)
    table = context.build(Path(args.sources), Path(args.chunks_full))
    context.write(table, Path(args.out))
    found = context.counts(table, kb.iter_chunks())
    n = found["chunks"]
    print(f"chunks with a short name: {found['short_name']} of {n}")
    print(f"chunks with an English heading: {found['heading_en']} of {n}")
    print(f"chunks with an Arabic heading: {found['heading_ar']} of {n}")
    print(f"chunks with a parent: {found['parent']} of {n}")
    if args.table:
        Path(args.table).write_text(table_markdown(table), encoding="utf-8", newline="\n")
        print(f"table written to {args.table}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
