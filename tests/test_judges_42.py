"""Final order 42 v2, step 5: the judges' page (docs/judges/), made by scripts/build_judges_42.py. No model call.

The checks recompute each script-made table from its data file here, not through the script's own functions.
The generator reads hq's ruling files for its copied sentences; where that folder is absent the build tests skip.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
JUDGES = REPO / "docs" / "judges"
FILES = ["index.html", "judges.js", "judges.css", "data.js"]


def _script():
    spec = importlib.util.spec_from_file_location("build_judges_42", REPO / "scripts" / "build_judges_42.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GEN = _script()
needs_hq = pytest.mark.skipif(not GEN.HQ.exists(), reason=f"hq folder not on this machine: {GEN.HQ}")


def _page(folder: Path) -> dict:
    text = (folder / "data.js").read_text(encoding="utf-8")
    assert text.startswith("window.JUDGES = ") and text.endswith(";\n")
    return json.loads(text[len("window.JUDGES = "):-2])


PAGE = _page(JUDGES)
SECTIONS = {s["id"]: s for s in PAGE["sections"]}


def _tables(section_id: str, columns: list[str] | None = None) -> list[dict]:
    blocks = [b for b in SECTIONS[section_id]["blocks"] if b["t"] == "table"]
    return [b for b in blocks if columns is None or b["columns"] == columns]


def _manifest() -> list[dict]:
    with open(REPO / "kb" / "manifest.csv", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _chunks() -> list[dict]:
    out = []
    for path in sorted((REPO / "kb" / "chunks").glob("*.jsonl")):
        out += [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    return out


def _load(rel: str):
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


# --- the generator -----------------------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def builds(tmp_path_factory):
    if not GEN.HQ.exists():
        pytest.skip(f"hq folder not on this machine: {GEN.HQ}")
    a, b = tmp_path_factory.mktemp("a"), tmp_path_factory.mktemp("b")
    GEN.build(a)
    copies = list(GEN.COPIES)
    misses = GEN.check_copies()
    GEN.build(b)
    return a, b, copies, misses


@needs_hq
def test_a_second_run_writes_the_same_bytes(builds):
    a, b, _, _ = builds
    for name in FILES:
        assert (a / name).read_bytes() == (b / name).read_bytes(), name


@needs_hq
def test_the_committed_page_is_what_the_script_writes(builds):
    # the fixed line names the commit the page was built from, so it is the one field allowed to differ
    a, _, _, _ = builds
    for name in ["index.html", "judges.js", "judges.css"]:
        assert (a / name).read_bytes() == (JUDGES / name).read_bytes(), name
    fresh, committed = _page(a), dict(PAGE)
    fresh.pop("fixed"), committed.pop("fixed")
    assert fresh == committed


@needs_hq
def test_every_copied_sentence_is_found_word_for_word_on_its_line(builds):
    _, _, copies, misses = builds
    assert len(copies) > 300
    assert misses == []


def test_the_fixed_line_names_a_date_and_a_commit():
    assert PAGE["title"] == "For the judges"
    assert re.fullmatch(r"Every figure on this page was measured\. The file it comes from is named under it\. Made by "
                        r"script on \d{4}-\d{2}-\d{2} from commit [0-9a-f]{7}\.", PAGE["fixed"])


def test_the_menu_is_in_the_orders_order():
    assert [s["menu"] for s in PAGE["sections"]] == [
        "Standards", "Error scenarios", "The law followed", "Foreign rules", "Gaps in the law", "Dialect and limits",
        "Figures", "Security", "Knowledge base and search", "Agents and reuse"]
    assert PAGE["menu_break_after"] == 6


# --- script-made tables equal their data files -------------------------------------------------------------------

def test_the_law_counts_equal_the_manifest_and_the_chunks():
    man, ch = _manifest(), _chunks()
    uae = [r for r in man if r["jurisdiction"] == "UAE"]
    want = []
    for status in ["VERIFIED", "REFERENCED", "UNVERIFIED"]:
        group = [r for r in uae if r["status"] == status]
        ids = {r["document_id"] for r in group}
        gch = [c for c in ch if c["document_id"] in ids]
        want.append([status, str(len(group)), str(len({r["instrument"] or r["document_id"] for r in group})),
                     str(len(gch)), str(sum(1 for c in gch if c.get("text_ar")))])
    ids = {r["document_id"] for r in uae}
    want.append(["all", str(len(uae)), str(len({r["instrument"] or r["document_id"] for r in uae})),
                 str(sum(1 for c in ch if c["document_id"] in ids)),
                 str(sum(1 for c in ch if c["document_id"] in ids and c.get("text_ar")))])
    [counts] = _tables("law", ["status", "rows", "instruments", "chunks", "chunks with Arabic"])
    assert counts["rows"] == want
    lists = _tables("law", ["status", "document_id", "title", "language"])
    assert sorted(r[1] for t in lists for r in t["rows"]) == sorted(ids)


def test_the_gaps_table_has_one_row_per_gap_and_candidate():
    g = _load("onyx/data/gaps.json")
    [t] = _tables("gaps", ["id", "line", "kind", "category", "addressee", "exposed by"])
    assert [r[0] for r in t["rows"]] == [x["id"] for x in g["gaps"] + g["candidates"]]
    ids = [x["id"] for x in g["gaps"] + g["candidates"]]  # one candidate sits in the "gaps" list
    assert (sum(i.startswith("gap-") for i in ids), sum(i.startswith("candidate-") for i in ids)) == (15, 2)
    [f] = _tables("foreign")
    assert [r[0] for r in f["rows"]] == [x["id"] for x in g["gaps"] + g["candidates"]]


def test_the_agents_table_equals_mandates_json():
    m = _load("onyx/data/mandates.json")["agents"]
    [t] = _tables("agents", ["agent", "may do", "reads", "where it runs"])
    assert [r[:3] for r in t["rows"]] == [[n, ", ".join(v["verb"] for v in a["verbs"]), str(len(a.get("documents", [])))]
                                          for n, a in m.items()]


def test_the_error_scenarios_table_equals_the_frozen_keys():
    want = []
    for sid in ["S1", "S2", "S3", "S4", "S5"]:
        key = _load(f"onyx/data/keys/{sid}.json")
        steps = {s["n"]: s for s in key["steps"]}
        for claim in key["ungoverned_claims"]:
            step = steps[claim["step"]]
            want.append([str(claim["step"]), claim["claim"], ", ".join(step["must_cite"]), step["verdict"]])
    [t] = _tables("errors", ["scenario", "step", "what could go wrong", "the clause",
                             "What the frozen key expects Mizan to do", "the gap it meets"])
    assert [[r[1], r[2], r[3], r[4].split(";")[0]] for r in t["rows"]] == want
    blocks = SECTIONS["errors"]["blocks"]
    after = blocks[blocks.index(t) + 1]
    assert after == {"t": "p", "text": "What Mizan did in the recorded runs is in the Figures section."}


def test_the_kb_counts_and_the_simulation_folders_equal_the_files():
    man, ch = _manifest(), _chunks()
    [t] = _tables("kb", ["rows", "chunks", "chunks with Arabic"])
    assert t["rows"] == [[str(len(man)), str(len(ch)), str(sum(1 for c in ch if c.get("text_ar")))]]
    [f] = _tables("agents", ["folder", "files"])
    assert f["rows"] == [[r[0], str(len(list((REPO / r[0]).glob("*.json"))))] for r in f["rows"]]


def test_the_gates_count_equals_onyx_gate():
    from onyx import gate
    [t] = _tables("agents", ["GATES", "UAE clause ids"])
    assert t["rows"][0][0] == str(len({f for fs in gate.GATES.values() for f in fs})) == "17"  # fit check 4


# --- the stop 2 ruling ---------------------------------------------------------------------------------------------

def test_every_chunk_on_the_advisers_list_is_verified():
    docs = set(_load("onyx/data/mandates.json")["agents"]["adviser"]["documents"])
    statuses = {c["status"] for c in _chunks() if c["document_id"] in docs}
    assert statuses == {"VERIFIED"}
    foreign = {r["document_id"] for r in _manifest() if r["jurisdiction"] in ("foreign", "UAE-free-zone")}
    assert not {c["document_id"] for c in _chunks() if c["document_id"] in docs} & foreign
    items = [i for b in SECTIONS["foreign"]["blocks"] if b["t"] == "ul" for i in b["items"]]
    assert items[-1] == ("The live adviser answers only from clauses marked VERIFIED. No foreign country's rule is "
                         "among them. Its list also holds one ITU text, Y.3172.")


def test_the_annex_correction_is_on_the_page_and_the_submitted_files_are_unchanged():
    blocks = SECTIONS["limits"]["blocks"]
    i = blocks.index({"t": "h2", "text": "Correction to the submitted annex"})
    assert blocks[i + 1]["text"].startswith("The submitted annex (lines 314 to 315) says the manifest carries Readiness "
                                            "dimensions per document.")
    assert "Readiness dimensions per document" in (REPO / "docs" / "annex.md").read_text(encoding="utf-8")
    assert not any(r["itu_dimensions"].strip() for r in _manifest())
    assert blocks[0] == {"t": "h2", "text": "Arabic dialects"}
    for rel in ["docs/report.md", "docs/annex.md", "docs/site/index.html"]:
        assert "docs/judges/" not in (REPO / rel).read_text(encoding="utf-8"), rel


def test_design_and_team_sources_use_the_rulings_words():
    srcs = [b for s in PAGE["sections"] for b in s["blocks"] if b["t"] == "src"]
    assert {b["design"] for b in srcs} == {"", "the team's design notes, kept outside the repository."}
    assert {b["team"] for b in srcs} == {"", "The read is the team's own and its file is kept outside the repository."}
    assert sum(1 for b in srcs if b["design"]) == 3


# --- what the page may not hold -------------------------------------------------------------------------------------

def _page_text() -> str:
    return "\n".join((JUDGES / n).read_text(encoding="utf-8") for n in FILES)


def test_every_backticked_path_exists():
    named = []
    for s in PAGE["sections"]:
        for b in s["blocks"]:
            named += b.get("paths", [])
            texts = [b.get("text", "")] + b.get("items", []) + [c for row in b.get("rows", []) for c in row]
            named += [m for t in texts for m in re.findall(r"`([^`]+)`", t) if GEN.is_path(m)]
    assert len(named) > 50
    assert [n for n in named if not (REPO / n.rstrip(".,")).exists()] == []


def test_the_page_holds_none_of_the_forbidden_words():
    text = _page_text()
    for words in ["Mizan connects", "connected to the database", "our agents", "works in", "72 hours", "perfect"]:
        assert not re.search(rf"\b{re.escape(words)}\b", text, flags=re.I), words  # whole words


def test_the_page_names_no_other_entry():
    # the same 11 sha256 prefixes as tests/test_pages_grounding_readme.py::test_no_other_entry_is_named_in_a_tracked_file,
    # which does not read .js and .css files
    names = {'efb5047d16364e2d', 'b40f83d655ec2d8a', '8121d545b0b04138', '43b23c7cde617876', '506c59b5f6c50f67',
             '1c779677692fe2ed', 'a0be256b2d28f03c', '41d7cb0a89a19da7', '19a5c3071a07e25b', 'd9c6972123a47b3a',
             'ce468b82952876c3'}
    text = _page_text().lower()
    words = set(re.findall(r"[a-z]+", text)) | set(re.findall(r"[a-z]+(?:-[a-z]+)+", text))
    assert not {hashlib.sha256(w.encode()).hexdigest()[:16] for w in words} & names


def test_no_arabic_is_written_on_the_page():
    assert not re.search(r"[؀-ۿ]", _page_text())
