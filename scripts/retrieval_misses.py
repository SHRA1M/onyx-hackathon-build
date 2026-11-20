"""Final order 7: the retrieval miss table. A measurement on the tuning set, read-only, no model call, no index built.

For bge-m3, ctx2-bge-m3 and ctx3-bge-m3, every tuning query (28 key steps, English and Arabic) is re-asked of the index
already on disk for its top 50 within the step agent's documents. From those rankings: entries found and handed at
k = 8, 12, 16, 20, 30; the words a wider ctx2 list costs; one row per entry ctx2 misses at k = 8; counts over those rows;
targets per query. k = 8 must equal the committed figures (eval/retrieval.json), or nothing is written.

Run one query first:  uv run python -X utf8 scripts/retrieval_misses.py --one S1-1
Then the batch:       uv run python -X utf8 scripts/retrieval_misses.py
Writes docs/report-back/2026-11-20-final-order-7-miss-table.md and .json beside it. Nothing else is written.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Callable

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from onyx import context, kb, retrieval  # noqa: E402
from onyx.agents.base import chunk_id  # noqa: E402
from onyx.eval import tuning_scores  # noqa: E402

NAMES = ("bge-m3", "ctx2-bge-m3", "ctx3-bge-m3")
PICKED = "ctx2-bge-m3"
KS = (8, 12, 16, 20, 30)
DEPTH = 50
LANGS = ("en", "ar")
BANDS = (("9 to 12", 9, 12), ("13 to 20", 13, 20), ("21 to 50", 21, 50))
OUT = kb.REPO / "docs" / "report-back" / "2026-11-20-final-order-7-miss-table.md"

Ranker = Callable[[dict[str, Any]], list[str]]  # a query (step, lang, text, documents) to chunk ids, best first


def log(line: str) -> None:
    print(line, flush=True)


# --- the rankings ----------------------------------------------------------------------------------------------------

def index_ranker(name: str) -> Ranker:
    """The index on disk, asked as StoredQueryRetriever asks it (the stored query vector, the step's documents), for
    the top 50, or the whole scope if smaller. Refuses an index that is missing or holds other chunks."""
    folder = retrieval.BILINGUAL_DIR / name
    collection = retrieval._collection(folder)
    if collection is None:
        raise SystemExit(f"{name}: index missing at {folder}; not rebuilt (order 7: stop and ask)")
    retrieval._require_current(collection, name, "do not rebuild; stop and ask", retrieval.context_corpus(name))
    vectors = json.loads((folder / retrieval.META).read_text(encoding="utf-8"))["query_vectors"]

    def rank(q: dict[str, Any]) -> list[str]:
        docs = q["documents"]
        where = {"document_id": {"$in": docs}} if len(docs) > 1 else {"document_id": docs[0]}
        size = len(collection.get(where=where, include=[])["ids"])
        return collection.query(query_embeddings=[vectors[q["text"]]], n_results=min(DEPTH, size),
                                where=where)["ids"][0]
    return rank


def rank_all(rankers: dict[str, Ranker], queries: list[dict[str, Any]]) -> dict[str, dict[str, dict[str, list[str]]]]:
    out: dict[str, dict[str, dict[str, list[str]]]] = {name: {} for name in rankers}
    for i, q in enumerate(queries, 1):
        for name, rank in rankers.items():
            out[name].setdefault(q["step"], {})[q["lang"]] = rank(q)
        log(f"query {i} of {len(queries)}: {q['step']} {q['lang']} ranked by {', '.join(rankers)}")
    return out


# --- the tables --------------------------------------------------------------------------------------------------------

def _of(n: int, total: int) -> str:
    return f"{n} of {total} ({n / total:.3f})" if total else "none"


def wide_figures(rankings: dict[str, dict[str, list[str]]], targets: dict[str, list[str]],
                 mandates: dict[str, set[str]]) -> dict[int, dict[str, dict[str, int]]]:
    """Per k and language: entries found in the top k, and handed (top k or the agent's mandate list)."""
    out = {}
    for k in KS:
        cells = {lang: {"found": 0, "handed": 0, "n": 0} for lang in LANGS}
        for step, entries in targets.items():
            for lang in LANGS:
                top = set(rankings[step][lang][:k])
                for c in entries:
                    cells[lang]["found"] += c in top
                    cells[lang]["handed"] += c in top or c in mandates[step]
                    cells[lang]["n"] += 1
        out[k] = cells
    return out


def shown_words(chunk: dict[str, Any], lang: str) -> int:
    """Words of a clause as the agent shows it (Agent.retrieve): English text, plus the Arabic text for an Arabic
    query."""
    text = chunk["text_en"] + (" " + chunk["text_ar"] if lang == "ar" and chunk["text_ar"] else "")
    return len(text.split())


def list_cost(rankings: dict[str, dict[str, list[str]]], chunks: dict[str, dict[str, Any]]) -> dict[int, dict[str, Any]]:
    """Per k and language: over the queries, the mean and the largest total words of the clauses in the top k."""
    out = {}
    for k in KS:
        out[k] = {}
        for lang in LANGS:
            totals = [sum(shown_words(chunks[c], lang) for c in by_lang[lang][:k]) for by_lang in rankings.values()]
            out[k][lang] = {"mean": round(sum(totals) / len(totals), 1), "max": max(totals)}
    return out


def miss_rows(rankings: dict[str, dict[str, list[str]]], targets: dict[str, list[str]], queries: dict[tuple, dict],
              agents: dict[str, str], mandates: dict[str, set[str]], chunks: dict[str, dict[str, Any]],
              table: dict[str, Any], english_only: set[str]) -> list[dict[str, Any]]:
    """One row per (query, target entry) not in the top 8: the entries not handed first, then the rest."""
    rows = []
    for step, entries in targets.items():
        for lang in LANGS:
            ranking = rankings[step][lang]
            for c in entries:
                if c in ranking[:8]:
                    continue
                chunk = chunks[c]
                same = [h for h in ranking[:8] if h != c and chunks[h]["document_id"] == chunk["document_id"]
                        and chunks[h]["article"] == chunk["article"]]
                heading = table["headings"].get(chunk["document_id"], {}).get(chunk["article"], {})
                rows.append({
                    "query": step, "lang": lang, "agent": agents[step], "text": queries[step, lang]["text"],
                    "target": c, "rank": ranking.index(c) + 1 if c in ranking else None,
                    "english_only": c in english_only, "in_mandate": c in mandates[step],
                    "top3": ranking[:3], "same_article_top8": same,
                    "heading_en": "en" in heading, "heading_ar": "ar" in heading, "parent": c in table["parents"],
                    "document": chunk["document_id"],
                    "in_scope": chunk["document_id"] in queries[step, lang]["documents"]})
    return [r for r in rows if not r["in_mandate"]] + [r for r in rows if r["in_mandate"]]


def band(rank: int | None) -> str:
    if rank is None:
        return "over 50"
    return next(label for label, lo, hi in BANDS if lo <= rank <= hi)


def row_counts(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {"rows": len(rows),
            "rank_band": {label: sum(band(r["rank"]) == label for r in rows)
                          for label in [b[0] for b in BANDS] + ["over 50"]},
            "english_only_asked_in_arabic": sum(r["english_only"] and r["lang"] == "ar" for r in rows),
            "same_article_found": sum(bool(r["same_article_top8"]) for r in rows),
            "by_document": dict(Counter(r["document"] for r in rows).most_common()),
            "by_agent": dict(Counter(r["agent"] for r in rows).most_common()),
            "by_query": dict(Counter(f"{r['query']} {r['lang']}" for r in rows).most_common())}


def per_query(rankings: dict[str, dict[str, list[str]]], targets: dict[str, list[str]]) -> list[dict[str, Any]]:
    return [{"query": step, "lang": lang, "targets": len(entries),
             "found_at_8": sum(c in rankings[step][lang][:8] for c in entries)}
            for step, entries in targets.items() for lang in LANGS]


def build(rankings: dict[str, dict[str, dict[str, list[str]]]], targets: dict[str, list[str]],
          queries: list[dict[str, Any]], agents: dict[str, str], mandates: dict[str, set[str]],
          chunks: dict[str, dict[str, Any]], table: dict[str, Any], english_only: set[str]) -> dict[str, Any]:
    picked = rankings[PICKED]
    by_key = {(q["step"], q["lang"]): q for q in queries}
    rows = miss_rows(picked, targets, by_key, agents, mandates, chunks, table, english_only)
    queries_ = per_query(picked, targets)
    return {"figures": {name: wide_figures(r, targets, mandates) for name, r in rankings.items()},
            "cost": list_cost(picked, chunks),
            "rows": rows,
            "counts": {"not_handed": row_counts([r for r in rows if not r["in_mandate"]]),
                       "all_misses": row_counts(rows)},
            "per_query": queries_,
            "entries_in_queries_over_8": sum(q["targets"] for q in queries_ if q["targets"] > 8)}


# --- the file ----------------------------------------------------------------------------------------------------------

def _cell(text: str) -> str:
    return " ".join(str(text).split()).replace("|", "\\|")


def _yn(v: bool) -> str:
    return "yes" if v else "no"


def _table(header: list[str], rows: list[list[Any]]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header),
            *("| " + " | ".join(_cell(c) for c in row) + " |" for row in rows), ""]


def render(report: dict[str, Any], committed: dict[str, dict[str, dict[str, int]]]) -> str:
    f, n = report["figures"][PICKED], report["figures"][PICKED][8]["en"]["n"]
    nh, al = report["counts"]["not_handed"], report["counts"]["all_misses"]
    biggest = sorted([(v, f"not handed, rank {k}") for k, v in nh["rank_band"].items()]
                     + [(v, f"not handed, document {k}") for k, v in nh["by_document"].items()]
                     + [(v, f"not handed, agent {k}") for k, v in nh["by_agent"].items()]
                     + [(nh["english_only_asked_in_arabic"], "not handed, English-only target asked in Arabic"),
                        (nh["same_article_found"], "not handed, a clause of the same article in the top 8")],
                     key=lambda x: -x[0])[:3]
    lines = [f"All figures are on the tuning set ({n} entries per language, {len(report['per_query'])} queries), "
             "not held out.", "",
             "# Final order 7: the retrieval miss table (2026-11-20)", "",
             f"1. ctx2 at 8: found en {_of(f[8]['en']['found'], n)}, ar {_of(f[8]['ar']['found'], n)}; handed en "
             f"{_of(f[8]['en']['handed'], n)}, ar {_of(f[8]['ar']['handed'], n)}.",
             f"2. ctx2 at 16: found en {_of(f[16]['en']['found'], n)}, ar {_of(f[16]['ar']['found'], n)}; handed en "
             f"{_of(f[16]['en']['handed'], n)}, ar {_of(f[16]['ar']['handed'], n)}.",
             f"3. Not handed to the model at 8 (ctx2): {nh['rows']} of {2 * n} entries; all misses at 8: {al['rows']}.",
             "4. Three largest counts in part 4: " + "; ".join(f"{label} {v}" for v, label in biggest) + ".",
             "5. Not run: no held-out query, no reranker, no model call, no index rebuilt, no whole-scope ranking past "
             f"{DEPTH} (a target past rank {DEPTH} or outside the agent's documents shows as \">50\").", "",
             "## 1. Wider result lists", "",
             "Found: the target clause is in the top k. Handed: in the top k or in the step agent's mandate list. "
             "k = 8 is checked against the committed lists (eval/retrieval.json):", ""]
    lines += _table(["Name", "Committed found en / ar", "Here found en / ar", "Committed handed en / ar",
                     "Here handed en / ar"],
                    [[name, f"{committed[name]['en']['found']} / {committed[name]['ar']['found']}",
                      f"{fig[8]['en']['found']} / {fig[8]['ar']['found']}",
                      f"{committed[name]['en']['handed']} / {committed[name]['ar']['handed']}",
                      f"{fig[8]['en']['handed']} / {fig[8]['ar']['handed']}"]
                     for name, fig in report["figures"].items()])
    for what in ("found", "handed"):
        lines += [f"### {what.capitalize()}", ""]
        rows = []
        for name, fig in report["figures"].items():
            for k in KS:
                c = fig[k]
                both = c["en"][what] + c["ar"][what]
                rows.append([name, k, _of(c["en"][what], n), _of(c["ar"][what], n), _of(both, 2 * n)])
        lines += _table(["Name", "k", "English", "Arabic", "Both"], rows)
    lines += ["## 2. What a wider list costs (ctx2)", "",
              "Per query, the total words of the k clauses as the agent shows them (English text; an Arabic query adds "
              "the Arabic text). Mean and largest over the 28 queries of each language.", ""]
    lines += _table(["k", "English mean", "English largest", "Arabic mean", "Arabic largest"],
                    [[k, c["en"]["mean"], c["en"]["max"], c["ar"]["mean"], c["ar"]["max"]]
                     for k, c in report["cost"].items()])
    lines += [f"## 3. Every entry ctx2 misses at 8 ({al['rows']} rows: {nh['rows']} not handed first, then "
              f"{al['rows'] - nh['rows']} in the mandate list)", "",
              "Rank is within the agent's documents; \">50\" means past 50 or outside them "
              f"({sum(not r['in_scope'] for r in report['rows'])} of the {al['rows']} targets are outside them). "
              "\"Same article\" uses the chunk's `article` field in kb/chunks/: for the CPR that is the first number "
              "(4.22.1 and 4.4.3 are both article 4).", ""]
    lines += _table(["Query", "Lang", "Agent", "Query text", "Target", "Rank", "English-only", "In mandate", "Top 3",
                     "Same article in top 8", "Heading en", "Heading ar", "Parent"],
                    [[r["query"], r["lang"], r["agent"], r["text"], r["target"], r["rank"] or ">50",
                      _yn(r["english_only"]), _yn(r["in_mandate"]), ", ".join(r["top3"]),
                      "yes: " + ", ".join(r["same_article_top8"]) if r["same_article_top8"] else "no",
                      _yn(r["heading_en"]), _yn(r["heading_ar"]), _yn(r["parent"])] for r in report["rows"]])
    lines += ["## 4. Counts over those rows", ""]
    lines += _table(["Count", "Not handed", "All misses"],
                    [*([f"rank {k}", nh["rank_band"][k], al["rank_band"][k]] for k in al["rank_band"]),
                     ["English-only target asked in Arabic", nh["english_only_asked_in_arabic"],
                      al["english_only_asked_in_arabic"]],
                     ["a clause of the same article in the top 8", nh["same_article_found"], al["same_article_found"]]])
    for key, title in (("by_document", "Document"), ("by_agent", "Agent")):
        lines += _table([title, "Not handed", "All misses"],
                        [[k, nh[key].get(k, 0), v] for k, v in al[key].items()])
    targets_of = {f"{q['query']} {q['lang']}": q for q in report["per_query"]}
    lines += _table(["Query", "Targets", "Found at 8", "Not handed", "All misses"],
                    [[k, targets_of[k]["targets"], targets_of[k]["found_at_8"], nh["by_query"].get(k, 0), v]
                     for k, v in al["by_query"].items()])
    lines += ["## 5. Queries with many targets (ctx2, k = 8)", ""]
    lines += _table(["Query", "Lang", "Targets", "Found at 8"],
                    [[q["query"], q["lang"], q["targets"], q["found_at_8"]]
                     for q in sorted(report["per_query"], key=lambda q: (-q["targets"], q["query"], q["lang"]))])
    over = [q for q in report["per_query"] if q["targets"] > 8]
    lines += [f"Entries in queries with more than 8 targets: {report['entries_in_queries_over_8']} of {2 * n} "
              f"({len(over)} queries); these cannot all fit in 8.", ""]
    return "\n".join(lines)


# --- main --------------------------------------------------------------------------------------------------------------

def committed_figures(record: dict[str, Any], targets: dict[str, list[str]]) -> dict[str, dict[str, dict[str, int]]]:
    out = {}
    for name in NAMES:
        s = tuning_scores(record[name]["lists"], targets)
        out[name] = {lang: {"found": s["recall_at_8"][lang]["hits"], "handed": s["handed"][lang]["hits"]}
                     for lang in LANGS}
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--one", help="rank one key step (both languages), print its rows, write nothing")
    args = parser.parse_args()

    record = retrieval.load_record()
    if record["inputs_sha256"] != retrieval.inputs_hash():
        raise retrieval.StaleMeasurement("eval/retrieval.json is of other chunks, queries or scope")
    targets, queries, agents = retrieval.targets(), retrieval.queries(), retrieval.step_agents()
    mandates = {step: set(retrieval.mandate_of(agent)) for step, agent in agents.items()}
    chunks = {chunk_id(c): c for c in kb.iter_chunks()}
    table, english_only = context.load(), retrieval.english_only()
    rankers = {name: index_ranker(name) for name in NAMES}
    log(f"indexes open: {', '.join(NAMES)}; {len(queries)} queries, {sum(map(len, targets.values()))} entries per language")

    if args.one:
        mine = [q for q in queries if q["step"] == args.one]
        rankings = rank_all(rankers, mine)
        rows = miss_rows(rankings[PICKED], {args.one: targets[args.one]}, {(q["step"], q["lang"]): q for q in mine},
                         agents, mandates, chunks, table, english_only)
        for lang in LANGS:
            same = rankings[PICKED][args.one][lang][:8] == record[PICKED]["lists"][args.one][lang]
            log(f"{args.one} {lang}: ctx2 top 8 equals the committed list: {same}")
        for r in rows:
            log(json.dumps(r, ensure_ascii=False))
        return 0

    rankings = rank_all(rankers, queries)
    committed = committed_figures(record, targets)
    report = build(rankings, targets, queries, agents, mandates, chunks, table, english_only)
    ok = True
    for name in NAMES:
        here = {lang: {"found": report["figures"][name][8][lang]["found"],
                       "handed": report["figures"][name][8][lang]["handed"]} for lang in LANGS}
        log(f"k=8 {name}: committed {committed[name]}  here {here}")
        ok &= here == committed[name]
    if not ok:
        log("STOP: k = 8 does not reproduce the committed figures; nothing written")
        return 1
    handed_total = committed[PICKED]["en"]["handed"] + committed[PICKED]["ar"]["handed"]
    log(f"not handed rows: {report['counts']['not_handed']['rows']} (246 - {handed_total} = {246 - handed_total})")
    OUT.write_text(render(report, committed), encoding="utf-8", newline="\n")
    OUT.with_suffix(".json").write_text(
        json.dumps({"set": "tuning", **{k: report[k] for k in ("rows", "counts", "per_query",
                                                                   "entries_in_queries_over_8", "cost", "figures")}},
                   ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    log(f"wrote {OUT} and {OUT.with_suffix('.json').name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
