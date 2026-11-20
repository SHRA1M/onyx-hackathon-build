"""Final order 8: family completion measured. No model call, no index built.

  uv run python -X utf8 scripts/family_measure.py tuning
      Part A (the families, printed and written beside the report-back) and part C on the tuning set: ctx2-bge-m3 from
      the index on disk, with and without family completion, and the plain list at the same length. The first 8 of
      every family list must equal the committed ctx2 list, or nothing is written. Writes the `family` section of
      eval/retrieval.json (no other key changes) and docs/report-back/2026-11-20-final-order-8-tuning.md.

  uv run python -X utf8 scripts/family_measure.py heldout
      After `retrieval-heldout`: part D's table from eval/retrieval-heldout.json and the kept line (part D.4), written
      to docs/report-back/2026-11-20-final-order-8-heldout.md.

One log line per query as it goes.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from onyx import data, kb, retrieval  # noqa: E402
from onyx.agents.base import chunk_id  # noqa: E402
from onyx.eval import wilson  # noqa: E402

PICKED = "ctx2-bge-m3"
FAM = retrieval.FAMILY_PREFIX + PICKED
LANGS = ("en", "ar")
OUT = kb.REPO / "docs" / "report-back"
FAMILIES_FILE = OUT / "2026-11-20-final-order-8-families.md"
TUNING_FILE = OUT / "2026-11-20-final-order-8-tuning.md"
HELDOUT_FILE = OUT / "2026-11-20-final-order-8-heldout.md"
SET_A_SENTENCE = ("Held-out set A: 39 messages written by an AI model that had not seen the clauses; the clauses were "
                  "marked before any search. Not the same measure as the tuning set.")
WORD_LIMIT = 1.5  # Fable, final order 8 part D.4


def log(line: str) -> None:
    print(line, flush=True)


def _of(hits: int, n: int) -> str:
    lo, hi = wilson(hits, n) or (0.0, 0.0)
    return f"{hits} of {n} ({hits / n:.2f}), {lo:.2f} to {hi:.2f}"


def _table(header: list[str], rows: list[list[Any]]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header),
            *("| " + " | ".join(str(c) for c in row) + " |" for row in rows), ""]


# --- part A ------------------------------------------------------------------------------------------------------------

def families_listing(chunks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen, out = set(), []
    for members in retrieval.family_of(chunks).values():
        if members[0] not in seen:
            seen.add(members[0])
            doc = members[0].split(":", 1)[0]
            out.append({"document": doc, "unit": None, "clauses": members})
    units = {tuple(m): unit for (doc, unit), m in retrieval._units(chunks).items()}
    for f in out:
        f["unit"] = units[tuple(f["clauses"])]
    return out


# --- part C ------------------------------------------------------------------------------------------------------------

def count(lists: dict[str, dict[str, list[str]]], targets: dict[str, list[str]], extra: dict[str, set[str]] | None,
          lang: str) -> int:
    return sum(c in lists[step][lang] or (extra is not None and c in extra[step])
               for step, entries in targets.items() for c in entries)


def lengths(lists: dict[str, dict[str, list[str]]], chunks: dict[str, dict[str, Any]]) -> dict[str, Any]:
    out = {}
    for lang in LANGS:
        sizes = [len(by[lang]) for by in lists.values()]
        words = [sum(retrieval.shown_words(chunks[c], lang) for c in by[lang]) for by in lists.values()]
        out[lang] = {"clauses_mean": round(sum(sizes) / len(sizes), 2), "clauses_max": max(sizes),
                     "words_mean": round(sum(words) / len(words), 1), "words_max": max(words),
                     "words_total": sum(words), "queries": len(words)}
    return out


def tuning() -> int:
    chunks_list = list(kb.iter_chunks())
    chunks = {chunk_id(c): c for c in chunks_list}
    oversized = retrieval.oversized_units(chunks_list)
    families = families_listing(chunks_list)
    log(f"part A: {len(families)} families of 2 or more; largest {max(len(f['clauses']) for f in families)}; "
        f"units over {retrieval.FAMILY_CAP}: {len(oversized)}")
    for key, members in oversized.items():
        log(f"  over {retrieval.FAMILY_CAP}: {key} {members}")
    if oversized:
        log("STOP: a unit over the cap (order 8: stop and ask); nothing written")
        return 1

    record = retrieval.load_record()
    if record["inputs_sha256"] != retrieval.inputs_hash():
        raise retrieval.StaleMeasurement("eval/retrieval.json is of other chunks, queries or scope")
    folder = retrieval.BILINGUAL_DIR / PICKED
    collection = retrieval._collection(folder)
    if collection is None:
        log(f"STOP: {PICKED} index missing at {folder}; not rebuilt")
        return 1
    retrieval._require_current(collection, PICKED, "do not rebuild; stop and ask", retrieval.context_corpus(PICKED))
    vectors = json.loads((folder / retrieval.META).read_text(encoding="utf-8"))["query_vectors"]
    stored = retrieval.StoredQueryRetriever(collection, vectors)
    fam = retrieval.FamilyRetriever(stored, chunks_list)
    committed = record[PICKED]["lists"]
    queries = retrieval.queries()
    targets, agents = retrieval.targets(), retrieval.step_agents()

    fam_lists: dict[str, dict[str, list[str]]] = {}
    for i, q in enumerate(queries, 1):
        got = [chunk_id(c) for c in fam(q["text"], q["documents"], retrieval.K)]
        fam_lists.setdefault(q["step"], {})[q["lang"]] = got
        same = got[:retrieval.K] == committed[q["step"]][q["lang"]]
        log(f"fam {i}/{len(queries)} {q['step']} {q['lang']}: {len(got)} clauses, first 8 equal committed: {same}")
        if not same:
            log("STOP: the first 8 differ from the committed ctx2 list; nothing written")
            return 1
    added = [len(by[lang]) - len(committed[step][lang]) for step, by in fam_lists.items() for lang in LANGS]
    mean_added = sum(added) / len(added)
    m = math.ceil(mean_added)
    k_same = retrieval.K + m
    same_name = f"{PICKED}@{k_same}"
    plain_lists: dict[str, dict[str, list[str]]] = {}
    for i, q in enumerate(queries, 1):
        plain_lists.setdefault(q["step"], {})[q["lang"]] = [chunk_id(c) for c in stored(q["text"], q["documents"],
                                                                                          k_same)]
        log(f"plain k={k_same} {i}/{len(queries)} {q['step']} {q['lang']}")

    mandates = {step: set(retrieval.mandate_of(agent)) for step, agent in agents.items()}
    family = retrieval.family_of(chunks_list)
    mandate_fams = {step: m_ | {x for c in m_ for x in family.get(c, ())} for step, m_ in mandates.items()}
    rows = {PICKED: committed, FAM: fam_lists, same_name: plain_lists}
    figures = {}
    for name, lists in rows.items():
        figures[name] = {"found": {lang: count(lists, targets, None, lang) for lang in LANGS},
                         "handed": {lang: count(lists, targets, mandates, lang) for lang in LANGS},
                         "length": lengths(lists, chunks)}
        if name != same_name:
            figures[name]["handed_mandate_families"] = {lang: count(lists, targets, mandate_fams, lang)
                                                        for lang in LANGS}
    n = {lang: sum(len(v) for v in targets.values()) for lang in LANGS}

    the_52 = []
    for step, entries in targets.items():
        for lang in LANGS:
            for c in entries:
                if c not in committed[step][lang] and c not in mandates[step]:
                    the_52.append({"query": step, "lang": lang, "agent": agents[step], "target": c,
                                   "handed_now": c in fam_lists[step][lang]})
    care = data.load_mandates()["care"]["verbs"]
    care_clauses = {f"{c['document_id']}:{c['chunk']}": v["verb"] for v in care for c in v["clause_ids"]}
    care_rows = [{**r, "care_verb": care_clauses[r["target"]]} for r in the_52 if r["target"] in care_clauses]

    section = {"order": "final order 8, 2026-11-20", "set": "tuning", "inputs_sha256": record["inputs_sha256"],
               "cap": retrieval.FAMILY_CAP, "families": families, "mean_added": round(mean_added, 3), "m": m,
               "same_length": same_name, "n": n, "figures": figures,
               "lists": {FAM: fam_lists, same_name: plain_lists}, "not_handed_at_8": the_52,
               "not_handed_in_care_verbs": care_rows}
    before = retrieval.RECORD.read_text(encoding="utf-8")
    record["family"] = section
    after = json.dumps(record, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if {k: v for k, v in json.loads(after).items() if k != "family"} != \
            {k: v for k, v in json.loads(before).items() if k != "family"}:
        log("STOP: an existing key of eval/retrieval.json would change; nothing written")
        return 1
    retrieval.RECORD.write_text(after, encoding="utf-8", newline="\n")
    FAMILIES_FILE.write_text(render_families(families, oversized), encoding="utf-8", newline="\n")
    TUNING_FILE.write_text(render_tuning(section), encoding="utf-8", newline="\n")
    log(f"m = ceil({mean_added:.3f}) = {m}; same-length k = {k_same}")
    log(f"wrote the family section of {retrieval.RECORD.name}, {FAMILIES_FILE.name}, {TUNING_FILE.name}")
    return 0


def render_families(families: list[dict[str, Any]], oversized: dict) -> str:
    largest = max(len(f["clauses"]) for f in families)
    lines = ["# Final order 8, part A: the families (2026-11-20)", "",
             f"Families of 2 or more: {len(families)}. Largest: {largest} clauses "
             f"({', '.join(f['document'] + ' ' + f['unit'] for f in families if len(f['clauses']) == largest)}). "
             f"Units over {retrieval.FAMILY_CAP} clauses: {len(oversized)}.", "",
             "From the clause ids in kb/chunks/ by the rule of part A, in file order.", ""]
    lines += _table(["Document", "Unit", "Size", "Clauses"],
                    [[f["document"], f["unit"], len(f["clauses"]), ", ".join(c.split(":", 1)[1] for c in f["clauses"])]
                     for f in families])
    return "\n".join(lines)


def render_tuning(s: dict[str, Any]) -> str:
    f, n, same = s["figures"], s["n"], s["same_length"]
    both = n["en"] + n["ar"]
    lines = ["All figures on this page are on the tuning set (123 entries per language, 56 queries), not held out.", "",
             "# Final order 8, part C: family completion on the tuning set (2026-11-20)", ""]
    for what, title, names in (("found", "1. Found (tuning set)", (PICKED, FAM)),
                               ("handed", "2. Handed (tuning set): in the list or the step agent's mandate list",
                                (PICKED, FAM)),
                               ("handed_mandate_families", "3. Handed with the mandate clauses' families added "
                                "(tuning set; a measurement only, nothing built)", (PICKED, FAM))):
        lines += [f"## {title}", ""]
        lines += _table(["Name", "English", "Arabic", "Both"],
                        [[name, _of(f[name][what]["en"], n["en"]), _of(f[name][what]["ar"], n["ar"]),
                          _of(f[name][what]["en"] + f[name][what]["ar"], both)] for name in names])
    lines += ["## 4. Length per query (tuning set; words as final order 7 part 2 counted them)", ""]
    lines += _table(["Name", "Lang", "Clauses mean", "Clauses largest", "Words mean", "Words largest"],
                    [[name, lang, f[name]["length"][lang]["clauses_mean"], f[name]["length"][lang]["clauses_max"],
                      f[name]["length"][lang]["words_mean"], f[name]["length"][lang]["words_max"]]
                     for name in (PICKED, FAM, same) for lang in LANGS])
    lines += [f"## 5. The same-length plain list (tuning set): m = ceil({s['mean_added']}) = {s['m']}, "
              f"k = {retrieval.K + s['m']}", ""]
    lines += _table(["Name", "Found English", "Found Arabic", "Found both", "Words mean en", "Words mean ar"],
                    [[name, _of(f[name]["found"]["en"], n["en"]), _of(f[name]["found"]["ar"], n["ar"]),
                      _of(f[name]["found"]["en"] + f[name]["found"]["ar"], both),
                      f[name]["length"]["en"]["words_mean"], f[name]["length"]["ar"]["words_mean"]]
                     for name in (FAM, same)])
    rows = s["not_handed_at_8"]
    lines += [f"## 6. The {len(rows)} not handed at 8 (tuning set): handed now by {FAM}: "
              f"{sum(r['handed_now'] for r in rows)} of {len(rows)}", ""]
    lines += _table(["Query", "Lang", "Agent", "Target", "Handed now"],
                    [[r["query"], r["lang"], r["agent"], r["target"], "yes" if r["handed_now"] else "no"]
                     for r in rows])
    care = s["not_handed_in_care_verbs"]
    lines += [f"## 7. Of those {len(rows)}, targets in any of the care agent's verb lists (mandates.json): "
              f"{len(care)} (tuning set; a count only, nothing built)", ""]
    lines += _table(["Query", "Lang", "Agent", "Target", "Care verb"],
                    [[r["query"], r["lang"], r["agent"], r["target"], r["care_verb"]] for r in care])
    return "\n".join(lines)


# --- part D ------------------------------------------------------------------------------------------------------------

def _pooled_words(length: dict[str, Any]) -> float:
    total = sum(length[lang]["words_total"] for lang in LANGS)
    return total / sum(length[lang]["queries"] for lang in LANGS)


def heldout_report() -> int:
    record = retrieval.load_record()
    s = record["family"]
    h = json.loads(retrieval.HELDOUT.read_text(encoding="utf-8"))
    names, same = h["names"], h["same_length"]["name"]
    n = {lang: names[PICKED]["found"][lang]["n"] for lang in LANGS}
    both = n["en"] + n["ar"]
    def found_both(name: str) -> int:
        return sum(names[name]["found"][lang]["hits"] for lang in LANGS)

    def words_mean(name: str) -> float:
        w = names[name]["words"]
        return sum(w.values()) / len(w)

    lines = [SET_A_SENTENCE, "", f"# Final order 8, part D: held-out set A ({h['file']}, sha256 {h['queries_sha256']})",
             "", f"Same-length plain list: m = ceil({h['same_length']['mean_added']}) = {h['same_length']['m']}, "
             f"k = {h['same_length']['k']}.", "", "## Found (held-out set A)", ""]
    order = ["shipped", "bge-m3", PICKED, FAM, same]
    lines += _table(["Name", "k", "English", "Arabic", "Both"],
                    [[name, names[name]["k"], _of(names[name]["found"]["en"]["hits"], n["en"]),
                      _of(names[name]["found"]["ar"]["hits"], n["ar"]), _of(found_both(name), both)]
                     for name in order])
    lines += ["## Handed, with the care agent's mandate list (held-out set A)", ""]
    lines += _table(["Name", "English", "Arabic", "Both"],
                    [[name, _of(names[name]["handed"]["en"]["hits"], n["en"]),
                      _of(names[name]["handed"]["ar"]["hits"], n["ar"]),
                      _of(sum(names[name]["handed"][lang]["hits"] for lang in LANGS), both)] for name in (PICKED, FAM)])
    lines += ["## Length per query (held-out set A)", ""]
    lines += _table(["Name", "Lang", "Clauses mean", "Clauses largest", "Words mean", "Words largest"],
                    [[name, lang, *(names[name]["length"][lang][k] for k in ("clauses_mean", "clauses_max",
                                                                             "words_mean", "words_max"))]
                     for name in (PICKED, FAM, same) for lang in LANGS])

    tf = s["figures"]
    t_fam, t_same = (sum(tf[x]["found"][lang] for lang in LANGS) for x in (FAM, s["same_length"]))
    a_fam, a_same = found_both(FAM), found_both(same)
    t_ratio = _pooled_words(tf[FAM]["length"]) / _pooled_words(tf[PICKED]["length"])
    a_ratio = words_mean(FAM) / words_mean(PICKED)
    one, two, three = t_fam > t_same, a_fam > a_same, t_ratio <= WORD_LIMIT and a_ratio <= WORD_LIMIT
    kept = one and two and three
    verdict = (f"{FAM}: {'kept' if kept else 'not kept'}. "
               f"(1) tuning set, both languages: found with families {t_fam} vs same-length plain list "
               f"{s['same_length']} {t_same}: {'more' if one else 'not more'}; "
               f"(2) set A, both languages: {a_fam} vs {same} {a_same}: {'more' if two else 'not more'}; "
               f"(3) mean words with families over top 8 alone: tuning set {t_ratio:.2f}, set A {a_ratio:.2f}, "
               f"limit {WORD_LIMIT}: {'within' if three else 'over'}.")
    lines += ["## Kept, by rule (part D.4)", "", verdict, ""]
    HELDOUT_FILE.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    log(verdict)
    log(f"wrote {HELDOUT_FILE}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("part", choices=("tuning", "heldout"))
    args = parser.parse_args()
    return tuning() if args.part == "tuning" else heldout_report()


if __name__ == "__main__":
    sys.exit(main())
