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
