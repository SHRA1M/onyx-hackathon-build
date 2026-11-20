"""Final order 8: family completion. The family rule on each clause id shape, the wrapper (the first k unchanged, no
clause twice, only the call's documents, a unit over 6 not added), the name, the held-out rows. No model, no index."""

from __future__ import annotations

import json

import pytest

from onyx import __main__, kb, retrieval, runs
from onyx.agents.base import chunk_id


def _c(doc: str, clause: str) -> dict:
    return {"document_id": doc, "clause": clause, "article": clause.split(".")[0], "text_en": f"{doc} {clause} words",
            "text_ar": ""}


# --- part A: the rule ---------------------------------------------------------------------------------------------

@pytest.mark.parametrize("clause, bracketed, unit", [
    ("4.22.1", set(), "4.22"), ("22.1.2", set(), "22.1"), ("3.1.1.2.2", set(), "3.1.1.2"),  # dotted, three or more
    ("4.22", set(), "4.22"), ("4.10", set(), "4.10"),  # dotted, two
    ("18(4)", set(), "18"), ("34(1)", set(), "34"),  # a number with a bracket
    ("22", {"22"}, "22"),  # a bare number beside its bracketed partner
    ("22", set(), None), ("79 bis", {"79"}, None), ("consent", set(), None),  # anything else
])
def test_the_unit_of_each_clause_id_shape(clause, bracketed, unit):
    assert retrieval.unit_of(clause, bracketed) == unit


def test_a_family_is_the_same_document_and_unit_in_file_order_and_a_lone_clause_has_none():
    chunks = [_c("a", "4.22"), _c("a", "4.10"), _c("a", "4.22.1"), _c("b", "4.22.2"), _c("a", "4.22.4"),
              _c("a", "22"), _c("a", "22(1)"), _c("a", "17"), _c("a", "79 bis")]
    family = retrieval.family_of(chunks)
    assert family["a:4.22"] == family["a:4.22.1"] == family["a:4.22.4"] == ["a:4.22", "a:4.22.1", "a:4.22.4"]
    assert family["a:22"] == ["a:22", "a:22(1)"]
    assert "b:4.22.2" not in family and "a:4.10" not in family and "a:17" not in family and "a:79 bis" not in family


def test_a_unit_over_six_clauses_is_not_a_family_and_is_reported():
    chunks = [_c("a", f"5.1.{n}") for n in range(1, 8)] + [_c("a", "6.1"), _c("a", "6.1.1")]
    assert "a:5.1.1" not in retrieval.family_of(chunks)
    assert retrieval.oversized_units(chunks) == {("a", "5.1"): [f"a:5.1.{n}" for n in range(1, 8)]}
    assert retrieval.family_of(chunks)["a:6.1"] == ["a:6.1", "a:6.1.1"]


# --- part B: the wrapper ------------------------------------------------------------------------------------------

CHUNKS = [_c("a", "4.22"), _c("a", "4.22.1"), _c("a", "4.22.4"), _c("a", "18(1)"), _c("a", "18(4)"), _c("a", "9"),
          _c("b", "2.1"), _c("b", "2.1.1"), _c("a", "4.10")] + [_c("a", f"5.1.{n}") for n in range(1, 8)]


def _inner(ids):
    by_id = {chunk_id(c): c for c in CHUNKS}
    return lambda query, documents, k: [by_id[i] for i in ids if by_id[i]["document_id"] in documents][:k]


def test_the_first_k_are_the_inner_retrievers_k_in_order_then_families_in_hit_order():
    inner = _inner(["a:18(4)", "a:4.22.1", "a:9", "a:4.10"])
    got = [chunk_id(c) for c in retrieval.FamilyRetriever(inner, CHUNKS)("q", ["a", "b"], 4)]
    assert got[:4] == ["a:18(4)", "a:4.22.1", "a:9", "a:4.10"]
    assert got[4:] == ["a:18(1)", "a:4.22", "a:4.22.4"]


def test_no_clause_twice():
    inner = _inner(["a:4.22", "a:4.22.1", "a:4.22.4"])
    got = [chunk_id(c) for c in retrieval.FamilyRetriever(inner, CHUNKS)("q", ["a"], 3)]
    assert got == ["a:4.22", "a:4.22.1", "a:4.22.4"]
    assert len(got) == len(set(got))


def test_family_members_stay_in_the_documents_of_the_call():
    inner = _inner(["b:2.1", "a:4.22"])
    got = [chunk_id(c) for c in retrieval.FamilyRetriever(inner, CHUNKS)("q", ["a"], 8)]
    assert got == ["a:4.22", "a:4.22.1", "a:4.22.4"]


def test_a_unit_over_six_is_not_added():
    inner = _inner(["a:5.1.3"])
    assert [chunk_id(c) for c in retrieval.FamilyRetriever(inner, CHUNKS)("q", ["a"], 8)] == ["a:5.1.3"]


def test_on_the_real_chunks_no_unit_is_over_six_and_the_largest_family_is_five():
    chunks = list(kb.iter_chunks())
    assert retrieval.oversized_units(chunks) == {}
    assert max(len(f) for f in retrieval.family_of(chunks).values()) == 5


# --- the name -----------------------------------------------------------------------------------------------------

def test_the_name_is_offered_and_the_default_stays_shipped():
    assert runs.RETRIEVERS == ("shipped", "hybrid-e5-base", "hybrid-bge-m3", "ctx2-bge-m3", "fam-ctx2-bge-m3")


def test_named_retriever_wraps_the_inner_index(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(retrieval, "_dense_live", lambda short, *a: seen.append(short) or _inner(["a:4.22"]))
    built = retrieval.named_retriever("fam-ctx2-bge-m3", bilingual_dir=tmp_path)
    assert isinstance(built, retrieval.FamilyRetriever) and seen == ["ctx2-bge-m3"]


def test_an_unknown_name_is_refused_by_the_command_line(capsys):
    with pytest.raises(SystemExit):
        __main__.main(["record", "--source", "live", "--retriever", "fam-bm25"])
    assert "invalid choice" in capsys.readouterr().err


# --- part D: the held-out rows ------------------------------------------------------------------------------------

def test_heldout_scores_the_whole_list_handed_lengths_and_a_same_length_plain_row(tmp_path):
    entries = [{"id": "X1", "lang": "en", "text": "t", "agent": "care",
                "targets": ["tdra-cpr-v2-en:4.22", "tdra-cpr-v2-en:4.22.1"]}]
    path = tmp_path / "set.json"
    path.write_text(json.dumps(entries), encoding="utf-8")
    asked = []

    def plain(query, documents, k):
        asked.append(k)
        return [kb.get_chunk("tdra-cpr-v2-en", "4.22.1")]

    family = retrieval.FamilyRetriever(plain)
    result = retrieval.heldout(path, {"ctx2-bge-m3": plain, "fam-ctx2-bge-m3": family}, out=tmp_path / "o.json",
                               log=lambda line: None, same_length=("ctx2-bge-m3", "fam-ctx2-bge-m3"))
    fam = result["names"]["fam-ctx2-bge-m3"]
    assert fam["found"]["en"] == {"hits": 2, "n": 2}
    assert result["names"]["ctx2-bge-m3"]["found"]["en"] == {"hits": 1, "n": 2}
    assert fam["handed"]["en"]["n"] == 2 and fam["length"]["en"]["clauses_max"] == len(fam["lists"]["X1"])
    added = len(fam["lists"]["X1"]) - 1
    same = result["same_length"]
    assert same["m"] == added and same["k"] == retrieval.K + added and same["name"] in result["names"]
    assert asked[-1] == retrieval.K + added
