"""Final order 7: the miss-table script on 2 queries with a fake retriever (no index, no model)."""

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "retrieval_misses.py"


def _load():
    spec = importlib.util.spec_from_file_location("retrieval_misses", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _chunk(doc, clause, article, en="one two three", ar=""):
    return {"document_id": doc, "clause": clause, "article": article, "text_en": en, "text_ar": ar}


def test_two_queries_with_a_fake_retriever():
    m = _load()
    chunks = {f"d:{i}": _chunk("d", str(i), "1" if i < 3 else str(i), ar="عربي" if i != 2 else "")
              for i in range(1, 41)}
    chunks["x:1"] = _chunk("x", "1", "1")
    targets = {"S9-1": ["d:2", "d:30", "x:1"]}
    queries = [{"step": "S9-1", "lang": lang, "text": f"q {lang}", "documents": ["d"]} for lang in ("en", "ar")]
    order = [f"d:{i}" for i in (1, 3, 4, 5, 6, 7, 8, 9, 2) + tuple(range(10, 41))]  # d:2 at 9, d:30 at 30

    def fake(q):
        return order if q["lang"] == "en" else ["d:2", *[c for c in order if c != "d:2"]]  # Arabic finds d:2 first

    rankings = m.rank_all({name: fake for name in m.NAMES}, queries)
    table = {"headings": {"d": {"1": {"en": {"text": "H"}}}}, "parents": {"d:30": {"clause": "3"}}}
    report = m.build(rankings, targets, queries, {"S9-1": "care"}, {"S9-1": {"d:30"}}, chunks, table, {"d:2"})

    fig = report["figures"]["ctx2-bge-m3"]
    assert (fig[8]["en"]["found"], fig[8]["ar"]["found"]) == (0, 1)
    assert (fig[8]["en"]["handed"], fig[8]["ar"]["handed"]) == (1, 2)  # d:30 is in the mandate list
    assert (fig[12]["en"]["found"], fig[30]["en"]["found"]) == (1, 2)
    assert report["cost"][8]["en"] == {"mean": 24.0, "max": 24}  # 8 clauses of 3 English words
    assert report["cost"][8]["ar"]["max"] == 3 + 7 * 4  # d:2 has no Arabic; the other 7 add one word each

    rows = report["rows"]
    assert [(r["lang"], r["target"], r["in_mandate"]) for r in rows] == [
        ("en", "d:2", False), ("en", "x:1", False), ("ar", "x:1", False), ("en", "d:30", True), ("ar", "d:30", True)]
    first = rows[0]
    assert (first["rank"], first["english_only"], first["same_article_top8"]) == (9, True, ["d:1"])
    assert (first["heading_en"], first["heading_ar"], first["parent"]) == (True, False, False)
    assert rows[1]["rank"] is None and not rows[1]["in_scope"]
    assert rows[3]["parent"] and rows[3]["rank"] == 30

    nh, al = report["counts"]["not_handed"], report["counts"]["all_misses"]
    assert nh["rows"] == 3 and al["rows"] == 5
    assert nh["rank_band"] == {"9 to 12": 1, "13 to 20": 0, "21 to 50": 0, "over 50": 2}
    assert al["rank_band"]["21 to 50"] == 2
    assert nh["english_only_asked_in_arabic"] == 0 and nh["same_article_found"] == 1
    assert al["by_query"] == {"S9-1 en": 3, "S9-1 ar": 2}
    assert report["per_query"] == [{"query": "S9-1", "lang": "en", "targets": 3, "found_at_8": 0},
                                   {"query": "S9-1", "lang": "ar", "targets": 3, "found_at_8": 1}]
    assert report["entries_in_queries_over_8"] == 0

    text = m.render(report, {name: {lang: {"found": fig[8][lang]["found"], "handed": fig[8][lang]["handed"]}
                                    for lang in ("en", "ar")} for name in m.NAMES})
    assert text.splitlines()[0].startswith("All figures are on the tuning set")
    assert "| S9-1 | en | care |" in text
