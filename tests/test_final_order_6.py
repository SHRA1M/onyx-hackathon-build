"""Final order 6: the context table, the three index variants, the pick, the reranker rows, the held-out command.
No model, no index: every test runs on fixed text, fake encoders or the committed record."""

from __future__ import annotations

import json

import pytest

from onyx import context, kb


# --- part A: the rules of the context table ---------------------------------------------------------------------------

@pytest.mark.parametrize("title, short", [
    ("TDRA Consumer Protection Regulations, Version 2.0 (issued 25 July 2023)", "TDRA Consumer Protection Regulations"),
    ("ITU-T Y.3172 (06/2019) Architectural framework", "ITU-T Y.3172"),
    ("Federal Decree-Law No. 26 of 2025 Regarding Child Digital Safety",
     "Federal Decree-Law No. 26 of 2025 Regarding Child Digital Safety"),
])
def test_the_short_name_is_the_title_cut_at_the_first_comma_or_bracket(title, short):
    assert context.short_name(title) == short


@pytest.mark.parametrize("clause, parent", [("4.22.1", "4.22"), ("4.22", "4"), ("34(1)", "34"), ("79 bis", None),
                                             ("17", None), ("consent", None), ("3.1.6.1.1", "3.1.6.1")])
def test_the_parent_clause(clause, parent):
    assert context.parent_of(clause) == parent


def test_the_parent_text_is_its_first_40_words():
    text = " ".join(f"w{i}" for i in range(60))
    assert context.first_words(text) == " ".join(f"w{i}" for i in range(40))


PDPL = [(9, "Article (22) "), (9, "Cross-Border Transfer and Sharing of Personal Data for Processing Purposes if a "),
        (9, "Proper Protection Level is Available "), (9, "1. Personal Data may be transferred outside the State"),
        (10, "Article (4) of this Decree-Law applies."), (11, "Article (4) "),
        (11, "Cases of Processing Personal Data without the Consent of its Owner "),
        (11, "It is prohibited to process Personal Data without the consent of its owner. The following cases"),
        (12, "Article (72) "), (12, "A penalty of imprisonment for a period not exceeding (1) year and a fine")]


def test_an_article_heading_is_the_title_line_and_its_wrap():
    assert context.english_heading(PDPL, "22") == (
        "Cross-Border Transfer and Sharing of Personal Data for Processing Purposes if a Proper Protection Level is "
        "Available", 9)


def test_a_cross_reference_is_not_the_heading_and_the_first_sentence_is_not_joined():
    assert context.english_heading(PDPL, "4") == (
        "Cases of Processing Personal Data without the Consent of its Owner", 11)


def test_an_article_without_a_title_has_no_heading():
    assert context.english_heading(PDPL, "72") is None


def test_a_heading_on_the_marker_line_and_its_lowercase_wrap():
    lines = [(10, "Article 26- Use of the Arabic language in statements, advertisements, "), (10, "and contracts "),
             (10, "The data, advertisements, and contracts related to the Consumer shall be")]
    assert context.english_heading(lines, "26") == (
        "Use of the Arabic language in statements, advertisements, and contracts", 10)


CPR = [(2, "4. Subscriber’s Agreement to Receive and/or Pay for Licensee Provided Services ............ 13 "),
       (2, "5. Provision of Information to Consumers .............. 20 "),
       (5, "4 Unless specified otherwise, this pre-contact information shall be"),
       (14, "4. Subscriber’s Agreement to Receive  and/or Pay for  "), (14, "Licensee Provided Services "),
       (14, "Special Provisions relating to Large Business Subscribers "),
       (14, "4.1. The following sub-articles of this Article 4 shall not be mandatory")]


def test_a_numbered_heading_is_joined_only_as_far_as_its_contents_line_runs():
    assert context.english_heading(CPR, "4") == (
        "Subscriber’s Agreement to Receive and/or Pay for Licensee Provided Services", 14)


def test_a_footnote_or_a_contents_line_is_not_a_heading():
    assert context.english_heading(CPR, "5") is None


def test_the_bilingual_licence_line_gives_both_headings():
    lines = [(22, "Article (9) Relationship with Customers ( المادة9 ) العلاقة مع المشتركين"),
             (22, "9.1 Customer Relations 9.1  علاقات المشتركين")]
    assert context.english_heading(lines, "9") == ("Relationship with Customers", 22)
    assert context.arabic_heading(lines, "9") == ("العلاقة مع المشتركين", 22)


def test_an_arabic_article_heading_and_a_broken_text_layer():
    lines = [(5, "المادة (4) "), (5, " حالات معالجة البيانات الشخصية بدون موافقة صاحبها  "),
             (5, "يُحظر معالجة البيانات الشخصية دون موافقة صاحبها، وتُستثنى أي من الحالات التالية من هذا الحظر وتعتبر")]
    assert context.arabic_heading(lines, "4") == ("حالات معالجة البيانات الشخصية بدون موافقة صاحبها", 5)
    broken = [(5, "المادة (4) "), (5, "ﺣﺎﻻت ﻣﻌﺎﻟﺠﺔ")]
    assert context.arabic_heading(broken, "4") is None


def test_an_arabic_numbered_heading_needs_its_first_sub_clause():
    lines = [(3, "4. موافقة المشترك على تلقي الخدمات"), (3, "أحكام خاصة تتعلق بالمشتركين"), (3, "4.1.  لا تكون المواد"),
             (9, "5.5؛"), (9, "5. تقديم المعلومات إلى المستهلكين")]
    assert context.arabic_heading(lines, "4") == ("موافقة المشترك على تلقي الخدمات", 3)
    assert context.arabic_heading(lines, "5") is None


def test_the_heading_check_ignores_spacing_only():
    lines = [(14, "4. Subscriber’s Agreement to Receive  and/or Pay for  "), (14, "Licensee Provided Services ")]
    assert context.in_source("Subscriber’s Agreement to Receive and/or Pay for Licensee Provided Services", lines, 14)
    assert not context.in_source("Subscriber’s Agreement", lines, 13)
    assert not context.in_source("Subscriber Agreement", lines, 14)


TABLE = {"documents": {"d": {"en": "Law", "ar": "قانون"}},
         "headings": {"d": {"4": {"en": {"text": "Rights", "page": 1}, "ar": {"text": "حقوق", "page": 1}}}},
         "parents": {"d:4.1": {"clause": "4", "en": "Parent words"}}}


def test_each_variant_embeds_its_parts_per_language_and_leaves_missing_ones_out():
    chunk = {"document_id": "d", "article": "4", "clause": "4.1", "text_en": "Clause text.", "text_ar": "نص البند."}
    assert context.embedded(chunk, "ctx1-bge-m3", TABLE) == "Law > Clause text.\nقانون > نص البند."
    assert context.embedded(chunk, "ctx2-bge-m3", TABLE) == "Law > Rights > Clause text.\nقانون > حقوق > نص البند."
    assert context.embedded(chunk, "ctx3-bge-m3", TABLE) == (
        "Law > Rights > Parent words > Clause text.\nقانون > حقوق > نص البند.")


def test_an_english_only_chunk_gets_its_arabic_parts_on_the_arabic_side():
    chunk = {"document_id": "d", "article": "4", "clause": "4.2", "text_en": "Clause text.", "text_ar": ""}
    assert context.embedded(chunk, "ctx2-bge-m3", TABLE) == "Law > Rights > Clause text.\nقانون > حقوق"


def test_the_clause_text_itself_is_never_changed():
    chunk = {"document_id": "x", "article": "1", "clause": "1", "text_en": "Only text.", "text_ar": ""}
    assert context.embedded(chunk, "ctx3-bge-m3", TABLE) == "Only text."


# --- part A: the committed table ----------------------------------------------------------------------------------------

def test_the_committed_table_covers_the_chunks_and_every_heading_names_its_page():
    table = context.load()
    chunks = list(kb.iter_chunks())
    found = context.counts(table, chunks)
    assert found["chunks"] == 161 and found["short_name"] == 161
    assert found["heading_en"] >= 0.75 * 161  # the order's stop line
    for by_article in table["headings"].values():
        for entry in by_article.values():
            for lang, heading in entry.items():
                assert heading["text"] and heading["page"] >= 1 and heading["file"]
                assert (lang == "ar") == context._is_arabic(heading["text"])
    for cid, parent in table["parents"].items():
        assert all(len(parent[lang].split()) <= 40 for lang in ("en", "ar") if lang in parent)


# --- part B: the three context indexes --------------------------------------------------------------------------------

from onyx import retrieval  # noqa: E402
from onyx.agents.base import chunk_id  # noqa: E402

REVISION = "5617a9f61b028005a4858fdac845db406aefb181"  # eval/retrieval.json["bge-m3"]["revision"], read 2026-11-20


def _hash_loader(calls):
    embed = kb.HashEmbedding()

    def load(name, revision):
        calls.append((name, revision))
        return lambda prefix, texts: embed([prefix + t for t in texts])
    return load


def test_a_context_index_embeds_the_variant_string_at_the_recorded_bge_m3_revision(tmp_path):
    calls = []
    out = tmp_path / "ctx2-bge-m3"
    assert retrieval.build_context_index("ctx2-bge-m3", out=out, load=_hash_loader(calls)) == 0
    assert calls == [("BAAI/bge-m3", REVISION)]
    held = retrieval._collection(out).get(include=["documents"])
    corpus = retrieval.context_corpus("ctx2-bge-m3")
    assert dict(zip(held["ids"], held["documents"])) == {cid: c["text"] for cid, c in corpus.items()}
    meta = json.loads((out / retrieval.META).read_text(encoding="utf-8"))
    assert meta["embedder"] == "BAAI/bge-m3" and meta["revision"] == REVISION
    assert meta["command"].endswith("retrieval-index --model BAAI/bge-m3 --context ctx2-bge-m3")
    assert len(meta["query_vectors"]) == len({q["text"] for q in retrieval.queries()})


def test_a_context_index_never_changes_the_clause_text_the_baseline_embeds():
    base = retrieval._corpus()
    for variant in retrieval.CONTEXT_VARIANTS:
        corpus = retrieval.context_corpus(variant)
        assert set(corpus) == set(base)
        for cid, c in corpus.items():
            chunk = kb.get_chunk(*cid.split(":", 1))
            assert chunk["text_en"].strip() in c["text"]
            assert chunk["text_ar"].strip() in c["text"]


def test_refresh_measures_each_context_index_and_its_fusion_with_the_table_hash(tmp_path):
    index = tmp_path / "index-bilingual"
    retrieval.build_context_index("ctx1-bge-m3", out=index / "ctx1-bge-m3", load=_hash_loader([]))
    record = tmp_path / "retrieval.json"
    retrieval.refresh(record, chroma_dir=tmp_path / "no-chroma", bilingual_dir=index)
    written = json.loads(record.read_text(encoding="utf-8"))
    assert {"ctx1-bge-m3", "hybrid-ctx1-bge-m3"} <= set(written) and "ctx2-bge-m3" not in written
    assert written["ctx1-bge-m3"]["context_sha256"] == retrieval.context_hash("ctx1-bge-m3")


def test_the_command_line_takes_a_context_variant(capsys):
    from onyx import __main__
    with pytest.raises(SystemExit):
        __main__.main(["retrieval-index", "--model", "BAAI/bge-m3", "--context", "ctx9"])
    assert "ctx1-bge-m3" in capsys.readouterr().err


# --- part B: the tuning tables and the pick ---------------------------------------------------------------------------

from onyx import eval as onyx_eval  # noqa: E402


@pytest.mark.parametrize("found, picked", [
    ({"bge-m3": 81, "ctx1-bge-m3": 82, "ctx2-bge-m3": 90, "ctx3-bge-m3": 91}, "ctx2-bge-m3"),  # within 2, fewer parts
    ({"bge-m3": 89, "ctx1-bge-m3": 85, "ctx2-bge-m3": 91, "ctx3-bge-m3": 80}, "bge-m3"),
    ({"bge-m3": 80, "ctx1-bge-m3": 85, "ctx2-bge-m3": 88, "ctx3-bge-m3": 91}, "ctx3-bge-m3"),  # 3 ahead
    ({"bge-m3": 80, "ctx1-bge-m3": 80, "ctx2-bge-m3": 70, "ctx3-bge-m3": 70}, "bge-m3"),
])
def test_the_pick_follows_the_rule(found, picked):
    assert retrieval.pick(found) == picked


def _committed():
    """The record as it was before this order: no context, fusion-of-context or reranker sections."""
    record = retrieval.load_record()
    added = {*retrieval.CONTEXT_VARIANTS, *(f"hybrid-{v}" for v in retrieval.CONTEXT_VARIANTS), "reranker"}
    return {k: v for k, v in record.items() if k not in added and not k.startswith(retrieval.RERANK_PREFIXES)}


def _with_context(record, lists=None, variant="ctx1-bge-m3"):
    record = json.loads(json.dumps(record))
    lists = lists or record["bge-m3"]["lists"]
    record[variant] = {"embedder": "BAAI/bge-m3", "revision": REVISION, "build_seconds": 1.0, "command": "built",
                       "context_sha256": retrieval.context_hash(variant), "lists": lists}
    record[f"hybrid-{variant}"] = {**record[variant], "lists": record["hybrid-bge-m3"]["lists"]}
    return record


def test_the_existing_sections_print_the_same_with_the_tuning_rows_added():
    record = _committed()
    before = onyx_eval.retrieval_section(record)
    after = onyx_eval.retrieval_section(_with_context(record))
    assert after[:len(before)] == before
    assert any(line.startswith("### Tuning set") for line in after[len(before):])
    assert "tuning" not in onyx_eval.retrieval_results(record) or any(
        n in record for n in retrieval.CONTEXT_VARIANTS)


def test_the_tuning_figures_from_the_committed_lists():
    record = _with_context(_committed())
    tuning = onyx_eval.retrieval_results(record)["tuning"]
    base = tuning["rows"]["bge-m3"]
    assert (base["recall_at_8"]["en"]["hits"], base["recall_at_8"]["ar"]["hits"]) == (42, 39)  # 0.34 / 0.32
    assert base["recall_at_8"]["en"]["n"] == base["recall_at_8"]["ar"]["n"] == 123
    assert base["english_only_ar"]["n"] == 46
    for row in tuning["rows"].values():  # the mandate list can only add
        for lang in ("en", "ar"):
            assert row["handed"][lang]["hits"] >= row["recall_at_8"][lang]["hits"]
    assert tuning["found"]["bge-m3"] == tuning["found"]["ctx1-bge-m3"] == 81
    assert tuning["picked"] == "bge-m3"  # a tie goes to fewer parts


def test_a_mandate_clause_counts_as_handed_even_when_retrieval_misses_it():
    targets = retrieval.targets()
    empty = {step: {"en": [], "ar": []} for step in targets}
    scores = onyx_eval.tuning_scores(empty, targets)
    assert scores["recall_at_8"]["pooled"]["hits"] == 0
    agents = retrieval.step_agents()
    expected = sum(c in retrieval.mandate_of(agents[s]) for s, chunks in targets.items() for c in chunks)
    assert scores["handed"]["en"]["hits"] == scores["handed"]["ar"]["hits"] == expected


def test_a_context_row_of_another_table_is_stale(monkeypatch):
    record = _with_context(_committed())
    record["ctx1-bge-m3"]["context_sha256"] = "0" * 64
    with pytest.raises(retrieval.StaleMeasurement, match="ctx1-bge-m3"):
        onyx_eval.retrieval_results(record)


def _with_reranker(record, rerank_lists, median):
    record = _with_context(record)
    picked = "bge-m3"
    for prefix in retrieval.RERANK_PREFIXES:
        record[prefix + picked] = {"index": picked, "context_sha256": retrieval.context_hash(picked),
                                   "lists": rerank_lists}
    record["reranker"] = {"model": retrieval.RERANKER, "revision": "r", "index": picked,
                          "load_seconds": {"bge-m3": 1.0, "reranker": 2.0}, "memory_mb": 3000.0,
                          "disk_mb": {"bge-m3": 2200.0, "reranker": 2200.0},
                          "seconds": {picked: {"median": 0.1, "slowest": 0.2},
                                      **{p + picked: {"median": median, "slowest": median * 2}
                                         for p in retrieval.RERANK_PREFIXES}}}
    return record


def test_the_reranker_is_kept_only_when_both_languages_rise_and_the_median_is_within_3_seconds():
    targets = retrieval.targets()
    perfect = {step: {"en": chunks[:8], "ar": chunks[:8]} for step, chunks in targets.items()}
    kept = onyx_eval.retrieval_results(_with_reranker(_committed(), perfect, 1.0))["tuning"]["reranker"]["kept"]
    assert all(k["kept"] for k in kept.values())
    slow = onyx_eval.retrieval_results(_with_reranker(_committed(), perfect, 3.5))
    assert not any(k["kept"] for k in slow["tuning"]["reranker"]["kept"].values())
    assert "tried, not kept: median over 3.0 s" in "\n".join(onyx_eval.tuning_lines(slow["tuning"]))
    same = _committed()["bge-m3"]["lists"]
    flat = onyx_eval.retrieval_results(_with_reranker(_committed(), same, 1.0))["tuning"]
    assert not any(k["kept"] for k in flat["reranker"]["kept"].values())
    text = "\n".join(onyx_eval.tuning_lines(flat))
    assert "recall@8 does not rise in both languages" in text and "Tuning set" in text


# --- part C: the reranker rows, on a fake index and a fake scorer -----------------------------------------------------

def test_the_reranker_rows_rank_by_score_within_scope_and_time_every_row(tmp_path):
    out = tmp_path / "bge-m3"
    retrieval.build_context_index("ctx1-bge-m3", out=out, load=_hash_loader([]))
    embed = kb.HashEmbedding()
    corpus = retrieval.context_corpus("ctx1-bge-m3")
    favourite = {cid: len(c["text"]) for cid, c in corpus.items()}  # the longest string scores highest
    by_text = {c["text"]: favourite[cid] for cid, c in corpus.items()}
    scored = []

    def score(query, passages):
        scored.append(len(passages))
        return [float(by_text[p]) for p in passages]
    lines = []
    lists, timing = retrieval.rerank_measure("ctx1-bge-m3", retrieval._collection(out), lambda t: embed([t])[0],
                                             score, log=lines.append)
    assert set(lists) == {"rerank30-ctx1-bge-m3", "rerankall-ctx1-bge-m3"}
    assert set(timing) == {"ctx1-bge-m3", "rerank30-ctx1-bge-m3", "rerankall-ctx1-bge-m3"}
    assert all(t["slowest"] >= t["median"] >= 0 for t in timing.values())
    assert len(lines) == len(retrieval.queries())  # one line per query
    for q in retrieval.queries():
        whole = lists["rerankall-ctx1-bge-m3"][q["step"]][q["lang"]]
        scope = [cid for cid, c in corpus.items() if c["document_id"] in q["documents"]]
        assert whole == sorted(scope, key=lambda c: (-favourite[c], c))[:8]
        top30 = lists["rerank30-ctx1-bge-m3"][q["step"]][q["lang"]]
        assert len(top30) <= 8 and all(c in scope for c in top30)
    assert max(scored) <= 161 and 30 in scored  # a whole scope is up to 143 chunks


def test_the_pick_counts_from_the_record_lists():
    found = retrieval.found_by(_with_context(_committed()))
    assert found == {"bge-m3": 81, "ctx1-bge-m3": 81}


# --- part D: names the recorder accepts --------------------------------------------------------------------------------

from onyx import runs  # noqa: E402
from onyx.agents import AGENTS  # noqa: E402


def _encoder(asked):
    embed = kb.HashEmbedding()

    def encode(model_name, revision, text):
        asked.append((model_name, revision, text))
        return embed([text])[0]
    return encode


def test_a_context_name_is_its_dense_index_alone_and_encodes_an_unseen_query_live(tmp_path):
    retrieval.build_context_index("ctx2-bge-m3", out=tmp_path / "ctx2-bge-m3", load=_hash_loader([]))
    asked = []
    dense = retrieval.named_retriever("ctx2-bge-m3", bilingual_dir=tmp_path, encode_query=_encoder(asked))
    documents = AGENTS["care"].documents_of()
    hits = dense("a sentence no key step holds", documents, 8)
    assert asked == [("BAAI/bge-m3", REVISION, "a sentence no key step holds")]
    assert len(hits) == 8 and all(h["document_id"] in documents for h in hits)
    assert all(h == kb.get_chunk(h["document_id"], h["clause"]) for h in hits)  # the quoted chunk, unchanged


def test_a_context_name_whose_index_is_missing_is_refused_with_its_build_command(tmp_path):
    with pytest.raises(runs.RetrieverRefused, match="--context ctx3-bge-m3"):
        retrieval.named_retriever("ctx3-bge-m3", bilingual_dir=tmp_path)


def test_a_reranker_row_reranks_the_dense_top_30_or_the_whole_scope(tmp_path, monkeypatch):
    retrieval.build_context_index("ctx1-bge-m3", out=tmp_path / "ctx1-bge-m3", load=_hash_loader([]))
    monkeypatch.setattr(retrieval, "load_record", lambda *a: {"reranker": {"index": "ctx1-bge-m3", "revision": "r"}})
    corpus = retrieval.context_corpus("ctx1-bge-m3")
    length = {c["text"]: len(c["text"]) for c in corpus.values()}
    loaded, sizes = [], []

    def reranker(revision):
        loaded.append(revision)

        def score(query, passages):
            sizes.append(len(passages))
            return [float(length[p]) for p in passages]
        return score
    documents = AGENTS["care"].documents_of()
    whole = retrieval.named_retriever("rerankall-ctx1-bge-m3", bilingual_dir=tmp_path, encode_query=_encoder([]),
                                      reranker=reranker)
    hits = [f"{h['document_id']}:{h['clause']}" for h in whole("unseen text", documents, 8)]
    scope = [cid for cid, c in corpus.items() if c["document_id"] in documents]
    assert hits == sorted(scope, key=lambda c: (-len(corpus[c]["text"]), c))[:8]
    top30 = retrieval.named_retriever("rerank30-ctx1-bge-m3", bilingual_dir=tmp_path, encode_query=_encoder([]),
                                      reranker=reranker)
    assert len(top30("unseen text", documents, 8)) == 8
    assert loaded == ["r", "r"] and sizes == [len(scope), 30]


def test_a_reranker_row_not_measured_on_that_index_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(retrieval, "load_record", lambda *a: {"reranker": {"index": "bge-m3", "revision": "r"}})
    with pytest.raises(runs.RetrieverRefused, match="retrieval-rerank"):
        retrieval.named_retriever("rerank30-ctx1-bge-m3", bilingual_dir=tmp_path)


# --- part D: the held-out command, on a synthetic file ----------------------------------------------------------------

SYNTHETIC = kb.REPO / "tests" / "heldout-synthetic.json"


def test_heldout_prints_the_sha256_first_and_writes_its_own_file(tmp_path):
    import hashlib
    first = {"care": ["tdra-cpr-v2-en:4.10", "tdra-cpr-v2-en:4.11", "tdra-cpr-v2-en:3.3"]}

    def perfect(query, documents, k):
        return [kb.get_chunk(*c.split(":", 1)) for c in first["care"]]

    def empty(query, documents, k):
        return []
    lines = []
    out = tmp_path / "retrieval-heldout.json"
    result = retrieval.heldout(SYNTHETIC, {"perfect": perfect, "empty": empty}, out=out, log=lines.append)
    assert lines[0] == f"heldout-synthetic.json: sha256 {hashlib.sha256(SYNTHETIC.read_bytes()).hexdigest()}"
    assert result["names"]["perfect"]["recall_at_8"] == {"en": {"hits": 3, "n": 3}, "ar": {"hits": 1, "n": 1}}
    assert result["names"]["empty"]["recall_at_8"] == {"en": {"hits": 0, "n": 3}, "ar": {"hits": 0, "n": 1}}
    assert json.loads(out.read_text(encoding="utf-8")) == result


def test_heldout_never_writes_the_123_entry_record(tmp_path):
    before = retrieval.RECORD.read_bytes()
    with pytest.raises(ValueError, match="never"):
        retrieval.heldout(SYNTHETIC, {}, out=retrieval.RECORD)
    assert retrieval.RECORD.read_bytes() == before


def test_heldout_refuses_a_target_that_is_not_a_chunk(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps([{"id": "X", "lang": "en", "text": "t", "agent": "care", "targets": ["no:1"]}]),
                   encoding="utf-8")
    with pytest.raises(ValueError, match="no:1"):
        retrieval.heldout(bad, {}, out=tmp_path / "o.json")


def test_heldout_measures_shipped_bge_m3_the_pick_and_only_a_kept_reranker():
    record = _with_reranker(_committed(), _committed()["bge-m3"]["lists"], 1.0)
    assert retrieval.heldout_names(record) == ["shipped", "bge-m3"]  # picked is bge-m3 here; the reranker not kept
    targets = retrieval.targets()
    perfect = {step: {"en": chunks[:8], "ar": chunks[:8]} for step, chunks in targets.items()}
    record = _with_reranker(_committed(), perfect, 1.0)
    assert retrieval.heldout_names(record) == ["shipped", "bge-m3", "rerank30-bge-m3", "rerankall-bge-m3"]


def test_a_stopped_reranker_run_resumes_from_its_partial_file_and_can_run_one_row(tmp_path):
    out = tmp_path / "ctx1-bge-m3"
    retrieval.build_context_index("ctx1-bge-m3", out=out, load=_hash_loader([]))
    embed = kb.HashEmbedding()
    calls = []

    def score(query, passages):
        calls.append(len(passages))
        return [float(len(p)) for p in passages]
    partial = tmp_path / "partial.json"
    collection = retrieval._collection(out)
    first, _ = retrieval.rerank_measure("ctx1-bge-m3", collection, lambda t: embed([t])[0], score,
                                        log=lambda line: None, prefixes=("rerank30-",), partial=partial)
    assert set(first) == {"rerank30-ctx1-bge-m3"} and partial.exists()
    asked = len(calls)
    assert asked == len(retrieval.queries()) and all(n <= 30 for n in calls)  # no whole-scope pairs
    lines = []
    again, timing = retrieval.rerank_measure("ctx1-bge-m3", collection, lambda t: embed([t])[0], score,
                                             log=lines.append, prefixes=("rerank30-",), partial=partial)
    assert len(calls) == asked and lines == [] and again == first  # resumed: nothing asked twice
    assert set(timing) == {"ctx1-bge-m3", "rerank30-ctx1-bge-m3"}


def test_a_row_not_run_is_printed_as_not_run():
    targets = retrieval.targets()
    perfect = {step: {"en": chunks[:8], "ar": chunks[:8]} for step, chunks in targets.items()}
    record = _with_reranker(_committed(), perfect, 1.0)
    del record["rerankall-bge-m3"], record["reranker"]["seconds"]["rerankall-bge-m3"]
    record["reranker"]["not_run"] = ["rerankall-bge-m3"]
    tuning = onyx_eval.retrieval_results(record)["tuning"]
    assert set(tuning["reranker"]["kept"]) == {"rerank30-bge-m3"}
    assert "Not run: rerankall-bge-m3" in "\n".join(onyx_eval.tuning_lines(tuning))
