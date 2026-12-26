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
    assert [s["menu"] for s in PAGE["sections"]] == [  # final order 71: two sections become one, M1
        "Standards", "Error scenarios", "The law followed", "Policy gaps and foreign rules", "Dialect and limits",
        "Figures", "Security", "Knowledge base and search", "Agents and reuse"]
    assert PAGE["menu_break_after"] == 5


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
    want.append([W67["W41"], str(len(uae)), str(len({r["instrument"] or r["document_id"] for r in uae})),
                 str(sum(1 for c in ch if c["document_id"] in ids)),
                 str(sum(1 for c in ch if c["document_id"] in ids and c.get("text_ar")))])
    [counts] = _tables("law", _cols67("W40"))
    assert counts["rows"] == want
    lists = _tables("law", _cols67("W42"))
    assert sorted(r[1] for t in lists for r in t["rows"]) == sorted(ids)


def test_the_gaps_table_has_one_row_per_gap_and_candidate():
    g = _load("onyx/data/gaps.json")
    [t] = _tables("gaps", W71["G2"].split(" | "))  # final order 71: the table G2
    assert [r[0] for r in t["rows"]] == [x["id"] for x in g["gaps"] + g["candidates"]]
    ids = [x["id"] for x in g["gaps"] + g["candidates"]]  # one candidate sits in the "gaps" list
    assert (sum(i.startswith("gap-") for i in ids), sum(i.startswith("candidate-") for i in ids)) == (15, 2)
    [f] = [b for b in _FOREIGN if b["t"] == "rules"]
    assert [r["gap"]["id"] for r in f["rows"]] == [x["id"] for x in g["gaps"] + g["candidates"]]
    assert [r["gap"]["line"] for r in f["rows"]] == [x["line"] for x in g["gaps"] + g["candidates"]]


def test_the_agents_table_equals_mandates_json():
    m = _load("onyx/data/mandates.json")["agents"]
    [t] = _tables("agents", _cols67("W68"))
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
    [t] = _tables("errors", _cols67("W36"))
    assert [[r[1], r[2], r[3], r[4].split(";")[0]] for r in t["rows"]] == want
    blocks = SECTIONS["errors"]["blocks"]
    after = blocks[blocks.index(t) + 1:blocks.index(t) + 3]  # final order 67: W38 first
    assert after == [{"t": "p", "text": W67["W38"]},
                     {"t": "p", "text": "What Mizan did in the recorded runs is in the Figures section."}]


def test_the_kb_counts_and_the_simulation_folders_equal_the_files():
    man, ch = _manifest(), _chunks()
    [t] = _tables("kb", _cols67("W58"))
    assert t["rows"] == [[str(len(man)), str(len(ch)), str(sum(1 for c in ch if c.get("text_ar")))]]
    [f] = _tables("agents", _cols67("W75"))
    assert f["rows"] == [[r[0], str(len(list((REPO / r[0]).glob("*.json"))))] for r in f["rows"]]


def test_the_gates_count_equals_onyx_gate():
    from onyx import gate
    [t] = _tables("agents", _cols67("W72"))
    assert t["rows"][0][0] == str(len({f for fs in gate.GATES.values() for f in fs})) == "17"  # fit check 4


# --- the stop 2 ruling ---------------------------------------------------------------------------------------------

def test_every_chunk_on_the_advisers_list_is_verified():
    docs = set(_load("onyx/data/mandates.json")["agents"]["adviser"]["documents"])
    statuses = {c["status"] for c in _chunks() if c["document_id"] in docs}
    assert statuses == {"VERIFIED"}
    foreign = {r["document_id"] for r in _manifest() if r["jurisdiction"] in ("foreign", "UAE-free-zone")}
    assert not {c["document_id"] for c in _chunks() if c["document_id"] in docs} & foreign
    items = [i for b in _FOREIGN if b["t"] == "ul" for i in b["items"]]
    assert items[-1] == ("The live adviser answers only from clauses marked VERIFIED. No foreign country's rule is "
                         "among them. Its list also holds one ITU text, Y.3172.")


def test_the_annex_correction_is_on_the_page_and_the_submitted_files_are_unchanged():
    blocks = SECTIONS["limits"]["blocks"]
    i = blocks.index({"t": "h2", "text": "Correction to the submitted annex"})
    assert blocks[i + 1] == {"t": "p", "text": W67["W48"]}  # final order 67, step 6
    assert blocks[i + 2]["text"].startswith("The submitted annex (lines 314 to 315) says the manifest carries Readiness "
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
    missing = sorted({n for n in named if not (REPO / n.rstrip(".,")).exists()})
    assert [n for n in missing if not n.startswith("kb/sources/")] == []
    if missing:  # order 81: fetched sources are kept out of the repo by design (.gitignore)
        pytest.skip(f"fetched, gitignored, not on this machine: {', '.join(missing)} (python -m onyx kb fetch)")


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


# --- final order 42b: a short line, a thing to see, the rest in folds --------------------------------------------------
# The templates are the order's own words (hq:final-order-42b-...-2026-12-01.md, steps 3 and 4); {} is filled here from
# the cells the order names, read from the page's tables by this test, not through the script's functions.

BEFORE_42C = "997df85"  # the head before order 42c (42b's page): its blocks stay, but for the changes order 42c names
ORDER42B = GEN.HQ / "final-order-42b-judges-page-short-lines-and-drawings-2026-12-01.md"
ORDER42C = GEN.HQ / "final-order-42c-judges-page-iyas-look-2-2026-12-02.md"
RULING42C = GEN.HQ / "final-order-42c-stop-1-ruling-2026-12-02-fable.md"
MAP_SOURCE = GEN.HQ / "judges-map-source-2026-12-01.html"
ORDER59 = GEN.HQ / "final-order-59-judges-page-plain-words-2026-12-03.md"


def _w59() -> dict[int, str]:
    """Final order 59's "The words": the line after each "Wn:" heading, read from the order here, not through the script
    (where the hq folder is absent, the script's own table stands in)."""
    if not ORDER59.exists():
        return {n: t for n, (_, t) in GEN._W59.items()}
    lines = ORDER59.read_text(encoding="utf-8").splitlines()
    out = {}
    for i, line in enumerate(lines):
        m = re.match(r"^W(\d+)", line)
        if m:
            out[int(m.group(1))] = next(x for x in lines[i + 1:] if x.strip()).strip()
    assert sorted(out) == list(range(1, 28))
    return out


W59 = _w59()
ORDER64 = GEN.HQ / "final-order-64-judges-page-tables-explain-themselves-2026-12-03.md"


def _w64() -> dict[int, str]:
    """Final order 64's "The words", read from the order (the script's own table where the hq folder is absent)."""
    if not ORDER64.exists():
        return {n: t for n, (_, t) in GEN._W64.items()}
    lines = ORDER64.read_text(encoding="utf-8").splitlines()
    out = {int(m.group(1)): next(x for x in lines[i + 1:] if x.strip()).strip()
           for i, line in enumerate(lines) if (m := re.fullmatch(r"W(\d+):", line.strip()))}
    assert sorted(out) == list(range(1, 58))
    return out


W64 = _w64()
ORDER67 = GEN.HQ / "final-order-67-evidence-page-plain-words-2026-12-04.md"
PRE_67 = "e8759a8"  # final's head when order 67 was built: the page before it


def _w67() -> dict[str, str]:
    """Final order 67's "The words" (W18 and W18a are two words), read from the order (the script's own table where
    the hq folder is absent)."""
    if not ORDER67.exists():
        return {k: t for k, (_, t) in GEN._W67.items()}
    lines = ORDER67.read_text(encoding="utf-8").splitlines()
    out = {m.group(1): next(x for x in lines[i + 1:] if x.strip()).strip()
           for i, line in enumerate(lines) if (m := re.fullmatch(r"(W\d+[a-z]?):", line.strip()))}
    assert len(out) == 78
    return out


W67 = _w67()


def _cols67(key: str) -> list[str]:
    return W67[key].split(" | ")


# Final order 67: what each placed word stood in for on the page before it (PRE_67). Added lines are dropped; replaced
# lines, column names and cells are put back. _undo_67 of today's page equals that page (test_67_...), so the older
# tests below compare the page before order 67 with their own baselines, as they did.
_ADDED_67 = ["W4", "W5", "W15", "W22", "W23", "W24", "W25", "W27", "W18", "W35", "W38", "W21", "W39", "W30", "W43",
             "W37", "W48", "W49", "W44", "W29", "W51", "W53", "W62", "W62b", "W63", "W69", "W70", "W71", "W74", "W77"]
_LINES_67 = {
    "W3": "The other ITU texts used",
    "W16": "Our own pipeline; ITU's folder layout for the export only (decided 2026-10-14)",
    "W17": ("Text comes out of the PDFs with `pypdf`; PyMuPDF and pdfium were rejected because they reverse the lam-alef "
            "ligature in TDRA's and the federal portal's Arabic text layers."),
    "W18a": ("Each document is split at its own clause numbering (4.22.3, 26.7.2, Art 18(4)), so one chunk is one legal "
             "unit with its article, clause number, PDF page and text in each language"),
    "W26": "nothing has been submitted",
    "W31": "The U runs with the gate off are a baseline, not a second cold test.",
    "W32": "The key was written by Fable on 2026-11-21, before the first run, by someone who knows the system.",
    "W33": "Every step of U1 to U7 goes to the care agent.",
    "W34": "The first results of V1 to V10 are those of 2026-11-23, and they are never replaced.",
    "W45": 'certainty is "not on the official portal, checked <date>", never "does not exist"',
    "W46": "a gap noted by the adviser is shown beside its answer on the staff page (order 36)",
    "W55": "What is in the KB.",
    "W57": "108 manifest rows, one per document, 86 instruments.",
    "W59": "How a document is cut into chunks.",
    "W60": "Clause headings are decimal numbers at line start (26.7.2).",
    "W61": "Cosine space; one document per clause, so a hit is a citation.",
    "W56": ("the index shipped in November uses `all-MiniLM-L6-v2`; the live chat uses `ctx2-bge-m3`; the fixed lists "
            "per agent come first"),
    "W66": "It is given the mandate clauses of its verbs (mandates.json) first, then the retrieved chunks, deduplicated",
    "W67": "passes only if its quote (20+ characters) is verbatim in a chunk the proposing agent retrieved",
    "W65": "Target 0.40 / 0.30: missed in English by one entry",
    "W73": ("Method: every `rules.json` id that appears as a quoted string in `onyx/gate.py`; all 97 are UAE rows of "
            "`kb/manifest.csv`."),
}
_COLUMNS_67 = {
    "W6": ["document_id", "title", "status", "gaps", "in onyx/ (not gaps.json)"], "W19": [],
    "W28": ["set", "run start", "runs", "en", "ar"],
    "W36": ["scenario", "step", "what could go wrong", "the clause", "What the frozen key expects Mizan to do",
            "the gap it meets"],
    "W40": ["status", "rows", "instruments", "chunks", "chunks with Arabic"],
    "W42": ["status", "document_id", "title", "language"],
    "W47": ["id", "line", "kind", "category", "addressee", "exposed by"],
    "W50": ["the figure", "of how many", "measured on what", "run start", "the file"],
    "W52": ["the control", "what the code does", "the test file", "the figure"],
    "W54": ["which layers are shipped", "which are not"],
    "W58": ["rows", "chunks", "chunks with Arabic"],
    "W64": ["set", "search alone", "handed"],
    "W68": ["agent", "may do", "reads", "where it runs"],
    "W72": ["GATES", "UAE clause ids"],
    "W75": ["folder", "files"],
}
_REMOVED_67 = "A allowed key step, B barred act allowed, C allowed but unclassified"  # stood right after W59[3]


def _filled_67() -> dict[str, str]:
    """W57 and W73 as placed: their numbers filled from the files here."""
    man = _manifest()
    return {"W57": W67["W57"].format(rows=len(man), instruments=len({r["instrument"] or r["document_id"] for r in man})),
            "W73": W67["W73"].format(n=97)}


def _undo_67(sections: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """The blocks of each section as they stood before final order 67."""
    placed = {**{k: W67[k] for k in _LINES_67}, **_filled_67()}
    back = {placed[k]: old for k, old in _LINES_67.items()}
    added = {W67[k] for k in _ADDED_67}
    columns = {tuple(_cols67(k)): old for k, old in _COLUMNS_67.items()}
    man = {r["title"]: r for r in _manifest()}
    status = {W67["W12"]: "VERIFIED", W67["W13"]: "REFERENCED"}
    out = {}
    for sid, blocks in sections.items():
        new = []
        for b in blocks:
            if b["t"] == "p" and b["text"] in added:
                continue
            b = dict(b)
            if b["t"] in ("p", "h") and b["text"] in back:
                b["text"] = back[b["text"]]
            if b["t"] == "ul":
                b["items"] = [back.get(i, i) for i in b["items"]]
            if b["t"] == "table":
                cols = tuple(b["columns"])
                if cols[:2] == (W67["W1"], W67["W2"]):
                    b["columns"] = ["id", "name", *b["columns"][2:]]
                elif cols in columns:
                    b["columns"] = columns[cols]
                if cols == tuple(_cols67("W6")):  # the ITU texts: document_id back, the other cells as they were
                    b["rows"] = [[man[r[0]]["document_id"], r[0], status[r[2]], r[3].replace("Gap ", "gap-"),
                                  "none" if r[4] == W67["W14"] else r[4]] for r in b["rows"]]
                elif cols == tuple(_cols67("W19")):
                    b["rows"] = [*b["rows"][:2], ["a measured side-by-side with ITU's reference code", "not run"]]
                elif cols == tuple(_cols67("W40")):
                    b["rows"] = [["all" if r[0] == W67["W41"] else r[0], *r[1:]] for r in b["rows"]]
            new.append(b)
            if b == {"t": "p", "text": W59[3]}:
                new.append({"t": "p", "text": _REMOVED_67})
        out[sid] = new
    return out


ORDER70 = GEN.HQ / "final-order-70-evidence-page-first-grade-words-2026-12-04.md"
PRE_70 = "0f67444"  # final's head when order 70 was built: the page before it
W70_KEYS = [f"W{n}" for n in range(1, 44)] + ["W44a"] + [f"W{n}" for n in range(45, 55)]


def _w70() -> dict[str, str]:
    """Final order 70's "The words" (54 texts, W44a a key of its own), read from the order by key, the text two lines
    below it (the script's own table where the hq folder is absent)."""
    if not ORDER70.exists():
        return {k: t for k, (_, t) in GEN._W70.items()}
    lines = ORDER70.read_text(encoding="utf-8").splitlines()
    start = lines.index("## The words")
    out = {m.group(1): lines[i + 2] for i in range(start, len(lines)) if (m := re.fullmatch(r"(W\d+a?):", lines[i]))}
    assert list(out) == W70_KEYS
    return out


W70 = _w70()


def _cols70(key: str) -> list[str]:
    return W70[key].split(" | ")


def _gap_lines_before_70() -> list[str]:
    """The three lines of docs/gaps.md that the fold "Addressed to ITU" showed before order 70, read here."""
    gl = (REPO / "docs" / "gaps.md").read_text(encoding="utf-8").splitlines()

    def rec(gap: str) -> str:
        head = gl.index(next(x for x in gl if x.startswith(f"## {gap}:")))
        line = next(x for x in gl[head:] if x.startswith("**Recommendation.** "))
        return line[len("**Recommendation.** "):]
    cell = gl[25].split(" | ")[1]  # line 26 is a table row; the fold showed the first sentence of its second cell
    return [cell[:cell.index(". ") + 1], rec("gap-8"), rec("gap-12")]


# Final order 70: what each placed word stood in for on the page before it (PRE_70). Lines, headings, column names and
# cells are put back; the four lines of "Addressed to ITU" become the eight it held. _undo_70 of today's page equals
# that page (test_70_...), and _undo_67 is applied on top of it, so the older tests compare the pages they did.
_LINES_70 = {"W1": "Mapping with ITU-T Y.3172, Readiness 2.0 Report, and domain-specific policies", "W2": W64[1],
             "W28": W64[32], "W34": W67["W3"], "W35": W67["W4"], "W36": W67["W5"], "W44a": "ITU's reference code",
             "W45": W67["W15"], "W46": W67["W16"], "W47": W67["W17"], "W48": W67["W18a"], "W50": "Addressed to ITU"}
_CELLS_70 = {**{f"W{4 + i}": W64[6 + i] for i in range(8)}, **{f"W{12 + i}": W64[14 + i] for i in range(8)},
             **{f"W{20 + i}": W64[22 + i] for i in range(8)}, "W31": W64[35], "W32": W64[36], "W33": W64[37],
             "W38": W67["W8"], "W39": W67["W9"], "W40": W67["W10"], "W41": W67["W11"], "W42": W67["W12"],
             "W43": W67["W13"]}
_COLUMNS_70 = {"W3": [W64[2], W64[3], W64[4], W64[5]], "W37": _cols67("W6")}


def _undo_70(sections: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """The blocks of each section as they stood before final order 70 (it changed the Standards section only)."""
    back = {W70[k]: old for k, old in _LINES_70.items()}
    cells = {W70[k]: old for k, old in _CELLS_70.items()}
    columns = {tuple(_cols70(k)): old for k, old in _COLUMNS_70.items()}
    g26, g8, g12 = _gap_lines_before_70()
    addressed = [W67["W22"], W67["W23"], g26, W67["W24"], g8, W67["W25"], g12, W67["W26"]]
    out = {}
    for sid, blocks in sections.items():
        new = []
        for b in blocks:
            b = dict(b)
            if b["t"] == "p" and b["text"] == W70["W51"]:
                new += [{"t": "p", "text": x} for x in addressed]
                continue
            if b["t"] == "p" and b["text"] in (W70["W52"], W70["W53"], W70["W54"]):
                continue
            if b["t"] in ("p", "h") and b["text"] in back:
                b["text"] = back[b["text"]]
            if b["t"] == "table":
                cols = tuple(b["columns"])
                if cols in columns:
                    b["columns"] = columns[cols]
                elif cols[3:] == (W70["W29"], W70["W30"]):
                    b["columns"] = [*b["columns"][:3], W64[33], W64[34]]
                rows = [[cells.get(c, c) for c in r] for r in b["rows"]]
                b["rows"] = [_cols67("W20") if r == _cols70("W49") else r for r in rows]
            new.append(b)
        out[sid] = new
    return out


ORDER71 = GEN.HQ / "final-order-71-policy-gaps-page-and-clickable-proofs-2026-12-04.md"
PRE_71 = "fc6ba66"  # final's head when order 71 was built: the page before it


def _w71() -> dict[str, str]:
    """Final order 71's "The words", read from the order: a key line ("M1:") and the text under it; under the three
    per-gap headings, one "gap-id: text" line each, keyed "miss:", "who:" and "where:" (the script's own table where the
    hq folder is absent)."""
    if not ORDER71.exists():
        return {k: t for k, (_, t) in GEN._W71.items()}
    lines = ORDER71.read_text(encoding="utf-8").splitlines()
    start, end = lines.index("## The words"), lines.index("## Done means (shown in the report-back, with output)")
    heads = {"### What is missing": "miss", "### Who it touches": "who", "### Where our tests show it": "where"}
    out, sub_, i = {}, None, start + 1
    while i < end:
        line = lines[i]
        sub_ = next((v for k, v in heads.items() if line.startswith(k)), sub_)
        if sub_ is None and (m := re.fullmatch(r"([A-Z]\d+):", line)):
            i += 1
            while not lines[i].strip():
                i += 1
            out[m.group(1)] = lines[i]
        elif sub_ and (m := re.match(r"(gap-\d+|candidate-[a-z0-9-]+): (.+)$", line)):
            out[f"{sub_}:{m.group(1)}"] = m.group(2)
        i += 1
    return out


W71 = _w71()


def _undo_71(sections: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """Every section but the merged one ("gaps"), as it stood before final order 71: the new link fields, row ids and
    code buttons taken off, E1 and the fold on the AI that stops answering taken out, and the old words of the cells
    and the heading this order names put back. The old "foreign" and "gaps" sections are left out of both sides."""
    back = {W71["E0"]: "the scenarios we built against", W71["D1"]: W70["W31"], W71["D9"]: W70["W42"],
            W71["D10"]: W70["W42"]}
    rename = (f'the section "{W71["M1"]}"', 'the section "Gaps in the law"')
    out = {}
    for sid, blocks in sections.items():
        if sid == "gaps":
            continue
        new = []
        for b in blocks:
            if b == {"t": "h", "text": W71["A0"]}:
                break  # the fold on the AI that stops answering is the section's last
            if b == {"t": "p", "text": W71["E1"]}:
                continue
            b = dict(b)
            if isinstance(b.get("links"), list):
                del b["links"]
            b.pop("ids", None)
            if b["t"] == "h" and b["text"] in back:
                b["text"] = back[b["text"]]
            if b["t"] == "table":
                b["rows"] = [[back.get(c, c).replace(*rename) for c in r] for r in b["rows"]]
            new.append(b)
        out[sid] = new
    return out


UNDONE = _undo_67(_undo_70(_undo_71({sid: s["blocks"] for sid, s in SECTIONS.items()})))


def _flat(blocks: list[dict]) -> list[dict]:
    """Final order 71: the blocks with each "more" block's blocks laid in its place."""
    return [x for b in blocks for x in (_flat(b["blocks"]) if b["t"] == "more" else [b])]


_GAPS_FLAT = _flat(SECTIONS["gaps"]["blocks"])
_FOREIGN = _GAPS_FLAT[_GAPS_FLAT.index({"t": "h", "text": W71["F0"]}):]  # final order 71: was section "foreign"
SHORT = {
    "standards": "Mizan is mapped node by node to ITU-T Y.3172. {}",
    "errors": "We tested Mizan on two sets of chats it had never seen, in English and Arabic. It did not let one forbidden "
              "action through. The price: in the second set it stopped a safe action by mistake {} times in English and "
              "{} times in Arabic.",  # final order 59, W1
    "law": "Mizan follows {} UAE instruments it has verified, cut into {} clauses, {} of them with Arabic.",
    "limits": "{} {} known limits are listed below.",
    "figures": "Every place where the gate can stop a step is tested: {} of {} caught. {} random proposals were thrown at "
               "it: {} allowed.",
    "security": "{} controls are in place, each named with what the code does. Not built: {}.",
    "kb": "{} documents on the list, {} clauses, {} with Arabic. Mizan's code picks the law for each case, not the AI: a "
          "search plus fixed lists per kind of act. On questions it had not seen, {} of the needed clauses reached the "
          "agent ({}).",
    "agents": "{} {} agents run in the live app: {}.",
}
FOLD_NAMES = {"gaps": "The gaps, one by one", "limits": "Known limits", "figures": "Every figure, with its file",
              "security": "The controls, one by one", "agents": "The agents and what each may do"}
OWN_42B = ["Open all", "Close all", "The table is in the first fold below.", "How to read the map", "Hold or Block",
           "not sent; a person handles it",
           "Two results: Allow sends it. Hold or Block stops it, and a person on the staff page handles it. A hold waits "
           "for the person's yes or no. A block is never sent as the AI wrote it.",
           "forbidden actions let through, in both unseen sets", "UAE instruments verified", "gaps in the law", "spotted during the chat",
           "stopping points caught", "random proposals allowed", "clauses handed to the AI, unseen questions",
           "controls in place", "not built, listed below", "documents", "handed to the AI", *FOLD_NAMES.values()]


def _row_of(item: dict) -> str:
    """The manifest row of a foreign item, by its title and url (read here, not through the script)."""
    rows = [r["document_id"] for r in _manifest() if r["title"] == item["title"] and r["url"] == item["url"]]
    assert len(rows) == 1, item["title"]
    return rows[0]


def _texts(blocks: list[dict]) -> list[str]:
    return [b["text"] for b in blocks if b["t"] == "p"] + [i for b in blocks if b["t"] == "ul" for i in b["items"]]


def _one(blocks: list[dict], start: str) -> str:
    [t] = [t for t in _texts(blocks) if t.startswith(start)]
    return t


def _x_of_y(cell: str) -> str:
    return re.match(r"(\d+ of \d+)", cell).group(1)


def _want_short_and_tiles() -> tuple[dict[str, str], dict[str, list[list[str]]]]:
    b = {sid: s["blocks"] for sid, s in SECTIONS.items()}
    tab = lambda sid, n=0: [x for x in b[sid] if x["t"] == "table"][n]  # noqa: E731
    err = tab("errors")["rows"]
    law = next(r for r in tab("law")["rows"] if r[0] == "VERIFIED")
    fig = tab("figures")["rows"]
    kb1, kb2 = tab("kb")["rows"][0], next(r for r in tab("kb", 1)["rows"] if r[0].startswith("Held-out set A"))
    nb = [x for x in b["security"] if x["t"] == "ul"][0]["items"]
    live = [r[0] for r in tab("agents")["rows"] if r[3] == "the live app"]
    caught, stops = fig[0][0].split(": ")[1], fig[0][1].split(": ")[1]
    allowed, tried = re.search(r"allowed (\d+)", fig[1][0]).group(1), re.search(r"tried (\d+)", fig[1][1]).group(1)
    handed = _x_of_y(kb2[2])
    got, need = map(int, handed.split(" of "))
    pct = f"{round(100 * got / need)}%"
    assert pct == "95%" and _x_of_y(kb2[1]) == "26 of 97"  # the fold keeps search alone apart
    reached = f"of the law clauses needed reached the agent ({handed}), on questions it had not seen"
    rules = [x for x in _FOREIGN if x["t"] == "rules"][0]
    linked = sorted({i["url"] and _row_of(i) for r in rules["rows"] if r["gap"]["id"].startswith("gap-")
                     for i in r["foreign"]} - {"", None})
    w = [re.search(r"W (\d+)", err[1][c]).group(1) for c in (3, 4)]
    short = {
        "standards": SHORT["standards"].format(_one(b["standards"], "Of the 13 Readiness 2.0 dimensions")),
        "errors": SHORT["errors"].format(*w),
        "law": SHORT["law"].format(law[2], law[3], law[4]),
        "gaps": W71["M2"],  # final order 71: the merged section's short line
        "limits": SHORT["limits"].format(_one(b["limits"], "The Arabic test lines are Modern Standard Arabic"),
                                         len(b["limits"][2]["items"])),
        "figures": SHORT["figures"].format(caught, stops, tried, allowed),
        "security": SHORT["security"].format(len(tab("security")["rows"]), ", ".join(nb)),
        "kb": SHORT["kb"].format(kb1[0], kb1[1], kb1[2], pct, handed),
        "agents": SHORT["agents"].format(_one(b["agents"], "Mizan is not the agents."), len(live), ", ".join(live)),
    }
    tiles = {
        "errors": [["0", "forbidden actions let through, in both unseen sets"]],  # final order 59, W2
        "law": [[law[2], "UAE instruments verified"], [law[3], "clauses"], [law[4], "with Arabic"]],
        "gaps": [["15", "gaps in the law"], [str(len(linked)), "foreign rules that cover them"]],
        "figures": [[f"{caught} of {stops}", "places where the gate can stop a step: all tested, all caught"],
                    [f"{allowed} of {tried}", "random made-up steps let through"], [pct, reached]],
        "security": [[str(len(tab("security")["rows"])), "controls in place"], [str(len(nb)), "not built, listed below"]],
        "kb": [[kb1[0], "documents"], [kb1[1], "clauses"], [pct, reached]],
    }
    return short, tiles


def test_42b_every_block_before_the_order_is_still_there_in_order_inside_a_fold():
    import subprocess
    try:
        old = subprocess.run(["git", "show", f"{BEFORE_42C}:docs/judges/data.js"], cwd=REPO, capture_output=True,
                             text=True, encoding="utf-8", check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip(f"commit {BEFORE_42C} not in this clone")
    before = {s["id"]: s["blocks"] for s in json.loads(old[len("window.JUDGES = "):-2])["sections"]}
    # order 42d: every source line gains the key "run" (empty but one), and the ITU table gains two rows on top
    before = {sid: [{**x, "run": ""} if x["t"] == "src" else x for x in bl] for sid, bl in before.items()}
    # final order 67: its words undone first (_undo_67, pinned by test_67_...), so the page before it is compared
    now = {sid: [{**x, "run": ""} if x["t"] == "src" else x for x in bl] for sid, bl in UNDONE.items()}
    # final order 49: the Standards table gains its Documents column's link parts beside the unchanged cells
    now = {sid: [{k: v for k, v in x.items() if k not in ("links", "notes")} for x in bl] for sid, bl in now.items()}
    itu = now["standards"].index({"t": "h", "text": "ITU's reference code"})
    t = next(n for n in range(itu, len(now["standards"])) if now["standards"][n]["t"] == "table")
    now["standards"][t] = {**now["standards"][t], "rows": now["standards"][t]["rows"][2:]}
    # final order 59, steps 2 and 3: W3 and W4 are new lines; the Readiness table and its source line are rewritten
    # (pinned by test_59_...); everything else in the two sections stays as before
    now = {sid: [x for x in bl if not (x["t"] == "p" and x["text"] in (W59[3], W59[4], W64[1], W64[31], W64[32]))]
           for sid, bl in now.items()}
    # final order 64, step 2: the mapping table is rewritten (pinned by test_64_...); its place and the rest stay
    m = next(n for n, x in enumerate(now["standards"]) if x["t"] == "table")
    assert now["standards"][m]["columns"] == [W64[2], W64[3], W64[4], W64[5]]
    now["standards"][m] = next(x for x in before["standards"] if x["t"] == "table")
    r13 = now["standards"].index({"t": "h", "text": "All 13 Readiness 2.0 dimensions"})
    assert before["standards"][r13] == now["standards"][r13]
    assert now["standards"][r13 + 1]["columns"] == ["id", "name", W59[5], W64[33], W64[34]]
    now["standards"][r13 + 1:r13 + 3] = before["standards"][r13 + 1:r13 + 3]
    for sid in ["standards", "errors", "law", "limits", "security", "kb"]:
        assert before[sid] == now[sid], sid
    # order 42c, step 2: the two gap-figure lines leave the Gaps list, two rows and one source leave Figures
    # final order 71: the Gaps section is merged; its list lines left the page (test_71 pins them gone)
    fig_before, fig_now = before["figures"], UNDONE["figures"]
    left = [r for r in fig_before[0]["rows"] if not r[0].startswith(("Gaps: 10 of 14", "14 of 14"))]
    assert len(left) == len(fig_before[0]["rows"]) - 2 and fig_now[0] == {**fig_before[0], "rows": left}
    assert fig_now[1]["paths"] == [x for x in fig_before[1]["paths"] if "39b-sweep" not in x]
    # step 4: the heading, the source line (plus kb/local-sources.json) and the list stay; the table is new
    fb = before["foreign"]  # final order 71: fold 2 of the merged section, P0 and order 68's fold taken off
    fn = [b for b in _FOREIGN[:_FOREIGN.index({"t": "h", "text": W71["H0"]})] if b != {"t": "p", "text": W68["P0"]}]
    assert [b["t"] for b in fn] == ["h", "p", "rules", "p", "src", "ul"] and fn[0] == {"t": "h", "text": W71["F0"]}
    assert fn[5] == fb[3]
    assert fn[4]["paths"] == ["onyx/data/gaps.json", "kb/manifest.csv", "kb/local-sources.json", "onyx/gate.py"]
    # step 5: in Agents and reuse, only the operator table and the paragraph under it change
    # final order 59, steps 4 and 5: the paragraph under it leaves (line 7 is back in the map's list), W19 and W23 are
    # new lines, and the seven moments' and the month's tables change their headings (and row 7's event)
    ab, an = before["agents"], UNDONE["agents"]
    an = [x for x in an if not (x["t"] == "p" and x["text"] in (W59[19], W59[23]))]
    [gone_p] = [i for i, x in enumerate(ab) if x["t"] == "p" and x["text"].startswith("The TDRA agent and the Data Office")]
    ab = ab[:gone_p] + ab[gone_p + 1:]
    assert len(ab) == len(an)
    changed = [i for i, (x, y) in enumerate(zip(ab, an)) if x != y]
    assert [an[i]["t"] for i in changed] == ["table", "table", "table"] and changed[0] == gone_p - 1
    for s in PAGE["sections"]:
        folded = [i for f in s["folds"] for i in f["blocks"]]
        assert s["lead"] + folded == list(range(len(s["blocks"]))), s["id"]  # each block once, none moved
        for f in s["folds"]:
            first = s["blocks"][f["blocks"][0]]
            if f["heading"] is None:
                assert f["name"] == FOLD_NAMES[s["id"]] and first["t"] not in ("h", "h2")
            else:
                assert f["heading"] == f["blocks"][0] and f["name"] == first["text"]
            assert all(s["blocks"][i]["t"] not in ("h", "h2") for i in f["blocks"][1:])
    assert {s["id"]: s["lead"] for s in PAGE["sections"] if s["lead"]} == {"limits": [0, 1]}
    lim = SECTIONS["limits"]
    assert lim["blocks"][0]["text"] == "Arabic dialects" and lim["short"].startswith(lim["blocks"][1]["text"])


def test_42b_short_lines_and_tiles_equal_the_order_and_their_cells():
    short, tiles = _want_short_and_tiles()
    assert {sid: s["short"] for sid, s in SECTIONS.items()} == short
    assert {sid: s["tiles"] for sid, s in SECTIONS.items() if s["tiles"]} == tiles
    err = [b for b in SECTIONS["errors"]["blocks"] if b["t"] == "table"][0]["rows"]
    assert all(r[c].startswith("B 0") for r in err[:2] for c in (3, 4))  # the condition under the tile "0"


@needs_hq
def test_42b_new_words_are_the_orders():
    order = re.sub(r"\s+", " ", ORDER42B.read_text(encoding="utf-8") + " " + ORDER42C.read_text(encoding="utf-8") + " " +
                   ORDER59.read_text(encoding="utf-8"))  # final order 59: W1 and W2 replace two of 42b's texts
    order = order.replace("**", "")
    for words in OWN_42B + [p for t in SHORT.values() for p in t.split("{}") if p.strip(" .")]:
        assert words.strip() in order, words


def test_42b_a_false_condition_or_a_missing_cell_stops_the_build():
    import copy
    base = {sid: s["blocks"] for sid, s in SECTIONS.items()}
    GEN.short_lines(copy.deepcopy(base))  # as built: no stop
    breaks = []
    b = copy.deepcopy(base); [x for x in b["errors"] if x["t"] == "table"][0]["rows"][1][3] = "B 1, W 4"; breaks.append(b)
    b = copy.deepcopy(base); [x for x in b["gaps"] if x["t"] == "table"][0]["rows"].pop(0); breaks.append(b)
    b = copy.deepcopy(base); [x for x in b["kb"] if x["t"] == "table"][1]["rows"][0][2] = "93 of 97 (0.96)"; breaks.append(b)
    b = copy.deepcopy(base); [x for x in b["kb"] if x["t"] == "table"][1]["rows"][0][0] = "another set"; breaks.append(b)
    b = copy.deepcopy(base); [x for x in b["gaps"] if x["t"] == "rules"][0]["rows"][0]["foreign"][0]["tag"] = "in the gate"
    breaks.append(b)
    for broken in breaks:
        with pytest.raises(GEN.Stop):
            GEN.short_lines(broken)


def test_42b_folds_start_closed_and_open_state_is_not_kept():
    js = (JUDGES / "judges.js").read_text(encoding="utf-8")
    assert 'btn.setAttribute("aria-expanded", "false")' in js and "body.hidden = true" in js
    assert "localStorage" not in js and "sessionStorage" not in js
    assert "animation" not in (JUDGES / "judges.css").read_text(encoding="utf-8")
    assert "transition" not in (JUDGES / "judges.css").read_text(encoding="utf-8")


def test_42b_the_page_loads_nothing_from_the_network():
    for name in FILES:
        text = (JUDGES / name).read_text(encoding="utf-8")
        if name == "data.js":  # order 42c: the foreign rules table links its sources; nothing is loaded from them
            urls = {i["url"] for r in [b for b in _FOREIGN if b["t"] == "rules"][0]["rows"]
                    for i in r["uae"] + r["foreign"] if i["url"]}
            text = re.sub(r'"url": "https://[^"]+"', "", text)
            assert urls and all(u in {r["url"] for r in _manifest()} for u in urls)
        assert not re.search(r"https?:|//[a-z0-9]", text, flags=re.I), name
    assert set(re.findall(r'url\("([^"]+)"\)', (JUDGES / "judges.css").read_text(encoding="utf-8"))) <= {
        f"../site/fonts/IBMPlex{n}.woff2" for n in ["Sans-Regular", "Sans-SemiBold", "Sans-Bold", "Mono-Regular"]}


def test_42b_the_map_has_two_results_and_the_counted_numbers():
    d = SECTIONS["agents"]["drawing"]
    ch = _chunks()
    texts = re.findall(r">([^<]+)<", d["svg"])
    assert "Hold or Block" in texts and "Block" not in texts and "never sent" not in texts and "Hold" not in texts
    assert "Library" not in texts and "Knowledge base" in texts
    assert f"{len(ch)} clauses, {len({c['document_id'] for c in ch})} documents" in texts
    # final order 59: the dashed regulator box's arrow is back on the map (13 without it), and line 7 of the 8;
    # final order 77: one more, the gates' checked answer to the staff page (15)
    assert "var(--block)" not in d["svg"] and d["svg"].count('marker-end="url(#ar)"') == 15
    assert d["fold"] == "How to read the map" and len(d["lines"]) == 8
    css = (JUDGES / "judges.css").read_text(encoding="utf-8")
    assert "--allow: #1a7f37; --hold: #914f2f;" in css  # onyx/pages/page.css's own (fit check 7)
    y = SECTIONS["standards"]["drawing"]
    assert [n["code"] for n in y["nodes"]] == ["SRC", "C", "PP", "M", "P", "D", "SINK"] and y["main"] == "P"
    rows = GEN.report_rows()  # final order 64: the report's own table; the page's table is in plain words now
    assert [n["text"] for n in y["nodes"]] == [re.split(r"[;(]", r[1])[0].strip() for r in rows[:7]]


@needs_hq
def test_42b_the_drawings_hold_no_word_outside_the_order_the_source_and_the_table():
    allowed = " ".join([ORDER42B.read_text(encoding="utf-8"), MAP_SOURCE.read_text(encoding="utf-8"),
                        ORDER42C.read_text(encoding="utf-8"),
                        json.dumps(GEN.report_rows()),  # final order 64: the report's table, which the drawing reads
                        (REPO / "kb" / "chunks" / "itu-t-y3172.jsonl").read_text(encoding="utf-8")])
    words = lambda t: set(re.findall(r"[A-Za-z][A-Za-z'-]*", t))  # noqa: E731
    pool = words(allowed)
    m, y = SECTIONS["agents"]["drawing"], SECTIONS["standards"]["drawing"]
    shown = " ".join(re.findall(r">([^<]+)<", m["svg"]) + re.findall(r'aria-label="([^"]+)"', m["svg"]) +
                     [m["caption"], m["fold"], *m["lines"], y["caption"]] +
                     [v for n in y["nodes"] + [y["wide"]] for v in n.values()])
    assert words(shown) - pool == set()


# --- final order 42c: Iyas's second look, and the stop 1 ruling --------------------------------------------------------

def test_42c_no_gap_spotting_figure_and_no_old_heading_is_left():
    text = "\n".join(p.read_text(encoding="utf-8") for p in JUDGES.iterdir() if p.is_file())
    for words in ["10 of 14", "14 times", "all 14", "Iyas's picture", "spotted during the chat", "14 of 14"]:
        assert words not in text, words
    [t] = _tables("agents", ["Part of our design", "What is true today", "Mark"])
    first = [r[0] for r in t["rows"]]
    assert first[1].startswith("Front agents on other channels") and first[5].startswith("The same method in another sector")
    assert t["rows"][1][1:] == ["Not built. Only the app chat runs today.", "Design, not built"]
    assert t["rows"][5][2] == "Method carries over; nothing built or tested"


def test_42c_the_map_has_the_coordinator_in_the_middle_and_five_numbered_arrows():
    d = SECTIONS["agents"]["drawing"]
    texts = re.findall(r">([^<]+)<", d["svg"])
    assert "Coordinator" in texts and "plain code that carries every step" in texts
    assert [x for x in texts if x.isdigit()][-5:] == ["1", "2", "3", "4", "5"]
    for words in ["writes", "every suggestion", "every step", "the message", "the reply reaches the customer"]:
        assert words in texts, words
    assert d["lines"][0] == "The customer writes. The coordinator, plain code, takes the message."
    blocks = SECTIONS["agents"]["blocks"]
    # final order 59: line 7 is back in the map's list, the seventh of eight, and is not shown a second time
    line7 = [b["text"] for b in blocks if b["t"] == "p" and b["text"].startswith(REGULATOR_LINE[:60])]
    assert line7 == [] and [x for x in d["lines"] if x.startswith(REGULATOR_LINE[:60])] == [REGULATOR_LINE]
    assert d["lines"][6] == REGULATOR_LINE
    assert not any(b.get("text", "").startswith("The TDRA agent and the Data Office agent exist only") for b in blocks)


def test_42c_every_foreign_item_has_its_bold_word_link_and_tag():
    [rules] = [b for b in _FOREIGN if b["t"] == "rules"]
    assert rules["columns"] == W71["F2"].split(" | ")  # final order 71: the columns F2
    man = {r["document_id"]: r for r in _manifest()}
    names = {"SG": "Singapore", "EU": "European Union", "US": "United States", "CA": "Canada", "ES": "Spain",
             "GB": "United Kingdom", "GB-WLS": "Wales (United Kingdom)", "DE": "Germany", "QA": "Qatar",
             "SA": "Saudi Arabia", "IN": "India", "KW": "Kuwait", "KR": "South Korea"}
    bodies = {"difc-dp-law-5-2020": "DIFC (UAE free zone, not federal)",
              "difc-dp-regulations-v2-2023": "DIFC (UAE free zone, not federal)",
              "adgm-dpr-2021": "ADGM (UAE free zone, not federal)", "3gpp-ts-28-535-v19": "ETSI / 3GPP",
              "etsi-gs-zsm-009-1-v1-1-1": "ETSI"}
    no_row = []
    for r in rules["rows"]:
        tags = [i["tag"] for i in r["foreign"]]
        assert tags == sorted(tags, key=lambda x: x != "used in Mizan's code as a design basis")
        for u in r["uae"]:
            assert man[_row_of(u)]["jurisdiction"] == "UAE" and u["url"]
        for i in r["foreign"]:
            assert i["tag"] in ("used in Mizan's code as a design basis", "in our documents only")
            if not i["url"]:
                no_row.append(i)
                continue
            row = man[_row_of(i)]
            want = (bodies.get(row["document_id"]) or (row["issuer"] if row["jurisdiction"] == "international"
                                                       else names[row["country"]]))
            assert i["who"] == want, row["document_id"]
            assert i["note"] == ("notified 2026-11-02, not in force" if row["document_id"] ==
                                 "india-trai-tccrr-4th-amendment-2026" else "")
    assert [(i["who"], i["title"], i["clauses"], i["end"]) for i in no_row] == [
        ("European Union", "GDPR, Regulation (EU) 2016/679", ["Art 45(1)"], "text held on disk, not on our document list")]
    [lead] = [b["text"] for b in _without_68(_FOREIGN[:_FOREIGN.index({"t": "h", "text": W71["H0"]})])
              if b["t"] == "p" and b["text"] != W71["F1"]]  # final order 68; order 71: F1 and the fold H0 apart
    assert lead == ("Every rule below is marked VERIFIED: text on disk, sha256 matches. One item says otherwise.")


def test_42c_an_unknown_code_a_lost_not_in_force_or_a_second_unlisted_item_stops_the_build(monkeypatch):
    with pytest.raises(GEN.Stop):
        GEN.bold_word({"document_id": "x", "jurisdiction": "foreign", "country": "FR", "issuer": "France"})
    with pytest.raises(GEN.Stop):
        GEN.bold_word({"document_id": "x", "jurisdiction": "UAE-free-zone", "country": "UAE", "issuer": "DMCC"})
    man = {r["document_id"]: r for r in _manifest()}
    gap = {"id": "gap-x", "searched": [], "global_examples": [
        {"document": "India, TRAI Telecom Consumers Complaint Redressal (Fourth Amendment) Regulations 2026",
         "clause": "new reg 3(9)(d)", "file": "kb/sources/global/india-trai-tccrr-4th-amendment-2026.txt",
         "status": "VERIFIED"}]}
    with pytest.raises(GEN.Stop):
        GEN.foreign_cells(gap, man, {})
    gap["global_examples"][0]["document"] += ", notified 2026-11-02, not in force"
    GEN.foreign_cells(gap, man, {})  # with the words: no stop
    monkeypatch.setitem(GEN.FILE_ROWS, ("gdpr-art28-3-art45.txt", "Art 45(1)"), "gdpr-art12-28-33")
    with pytest.raises(GEN.Stop):
        GEN.foreign()  # no item without a row left: "One item says otherwise." would be false


def test_42c_the_tile_count_is_the_rows_linked_from_the_15_gaps():
    [rules] = [b for b in _FOREIGN if b["t"] == "rules"]
    linked = sorted({_row_of(i) for r in rules["rows"] if r["gap"]["id"].startswith("gap-") for i in r["foreign"]
                     if i["url"]})
    assert rules["linked"] == linked
    assert SECTIONS["gaps"]["tiles"][1] == [str(len(linked)), "foreign rules that cover them"]


@needs_hq
def test_42c_new_words_are_the_order_or_the_ruling():
    words = re.sub(r"\s+", " ", (ORDER42C.read_text(encoding="utf-8") + " " +
                                 RULING42C.read_text(encoding="utf-8")).replace("**", ""))
    for w in ["Part of our design", "used in Mizan's code as a design basis", "in our documents only",
              "text held on disk, not on our document list", "One item says otherwise.", "Wales (United Kingdom)",
              "foreign rules that cover them", "random made-up steps let through"]:
        assert w in words, w


# --- order 42d: ITU's reference code was run (stop 1 ruling, way b) -------------------------------------------------

RUN_RECORD = "The run's record is the team's own and is kept outside the repository."


def _itu_part() -> list[dict]:
    blocks = SECTIONS["standards"]["blocks"]
    i = blocks.index({"t": "h", "text": W70["W44a"]})  # final order 70: the heading in first-grade words
    return blocks[i + 1:i + 1 + next(n for n, b in enumerate(blocks[i + 1:]) if b["t"] == "h")]


def test_itu_part_table_has_the_run_rows_in_order():
    [t] = [b for b in _itu_part() if b["t"] == "table"]
    assert t["rows"] == [
        ["ITU's reference code on our export",
         "Run once, unchanged, on 2026-12-02. It took 95 of our 100 files and stored 2,591 pieces."],
        ["Files it did not take",
         "5: one data file its reader does not take, and four PDFs its PDF reader got no text from."],
        _cols70("W49"),  # final order 70, step 2: the third row in first-grade words
    ]
    assert [b["t"] for b in _itu_part()] == ["p", "p", "p", "p", "table", "src"]  # final order 67: W15 first


def test_itu_source_line_names_the_run_record_and_no_other_line_does():
    [s] = [b for b in _itu_part() if b["t"] == "src"]
    assert s["paths"] == ["docs/annex.md", "kb/export/InputDocs/Inputs.md"]
    assert s["team"] == "The read is the team's own and its file is kept outside the repository."
    assert s["run"] == RUN_RECORD
    srcs = [b for sec in PAGE["sections"] for b in sec["blocks"] if b["t"] == "src"]
    assert sum(1 for b in srcs if b["run"]) == 1
    assert {b["run"] for b in srcs} == {"", RUN_RECORD}
    assert "b.run" in (JUDGES / "judges.js").read_text(encoding="utf-8")


# --- final order 49: document links in the Standards table, the regulator box off the map ----------------------------

REGULATOR_LINE = ("In our recorded test chats S2 to S5, two more AI agents played the regulator: one as TDRA, one as the Data "
                  "Office. They wrote to Mizan directly, with no staff in between, and their steps passed the same gates. "
                  "They are not in the live app.")
DOC_ROWS = {"CPR v2.0 EN": "tdra-cpr-v2-en", "AR": "tdra-cpr-v2-ar", "CPR": "tdra-cpr-v2-en",
            "Telecom Law 3/2003": "telecom-law-3-2003-en", "Licence 2/2026": "licence-2-2026",
            "licence": "licence-2-2026", "PDPL": "pdpl-45-2021-en", "Cabinet 56/2024": "cabinet-56-2024-en",
            "QoS v3.0": "qos-v3-en", "Y.3172": "itu-t-y3172", "Readiness 2.0": "itu-readiness-2-0",
            "IMDA": "imda-mgf-agentic-v1-5", "EU AI Act": "eu-ai-act-2026-07-27", "GDPR": "gdpr-art22",
            "COPPA": "coppa-16cfr312-5"}  # the order's table, written here apart from the script's


def test_49_every_document_name_links_to_its_manifest_url_and_the_two_plain_entries_have_none():
    import csv
    with open(REPO / "kb" / "manifest.csv", encoding="utf-8", newline="") as fh:
        url = {r["document_id"]: r["url"] for r in csv.DictReader(fh)}
    t = [b for b in SECTIONS["standards"]["blocks"] if b["t"] == "table"][0]
    col = t["columns"].index(_cols70("W3")[3])  # final order 70: the column's new name
    assert t["links"]["col"] == col and len(t["links"]["rows"]) == len(t["rows"]) == 8
    names = []
    for row, parts in zip(t["rows"], t["links"]["rows"]):
        assert "".join(x if isinstance(x, str) else x["text"] for x in parts) == row[col]  # the cell's words, unchanged
        for x in parts:
            if isinstance(x, dict):
                assert x["url"] == url[DOC_ROWS[x["text"]]] != "", x
                names.append(x["text"])
            else:
                assert not any(re.search(rf"(?<![\w.]){re.escape(n)}(?!\w)", x) for n in DOC_ROWS), x  # no name left plain
    assert names.count("Y.3172") == 2 and names.count("PDPL") == 3 and names.count("CPR") == 2 and len(names) == 20
    plain = t["links"]["rows"][2]
    assert plain == [W64[30]]  # final order 64: the PP row's cell, in plain words, holds no document name
    js = (JUDGES / "judges.js").read_text(encoding="utf-8")
    assert "b.links.rows[ri].forEach" in js and "link(td, part.text, part.url)" in js
    assert 'a.target = "_blank"; a.rel = "noopener noreferrer"' in js


def test_49_the_regulator_box_is_back_on_the_map():
    # final order 59, step 5 (Iyas, 2026-12-03, reversing order 49): the dashed box, its dashed arrow and its words return
    for f in JUDGES.iterdir():
        if f.is_file():
            assert "Regulator agents:" not in f.read_text(encoding="utf-8"), f.name  # the old one-line wording stays gone
    svg = SECTIONS["agents"]["drawing"]["svg"]
    texts = re.findall(r">([^<]+)<", svg)
    assert texts.count(W59[25]) == 1 and texts.count(W59[26]) == 1 and texts.count(W59[27]) == 1
    assert svg.count('<rect class="box reg" x="210" y="30" width="380" height="84"') == 1
    assert svg.count('<line class="ln dash" x1="400" y1="114" x2="400" y2="146" marker-end="url(#ar)"/>') == 1
    css = (JUDGES / "judges.css").read_text(encoding="utf-8")
    assert ".map .box.reg { stroke: var(--ink); stroke-width: 1.5; stroke-dasharray: 6 4; }" in css
    assert ".map .ln.dash { stroke-dasharray: 5 4; }" in css
    # final order 58: the dash moved from the shape's style to the class "log" in judges.css; the Log's outline stays
    assert svg.count('class="box log"') == 1 and '<rect class="box log" x="20" y="480" width="970"' in svg and \
        ".map .box.log { stroke: var(--ink); stroke-width: 1.5; stroke-dasharray: 6 4; }" in css


# --- final order 58: no style is written on an element (the server's content security header refuses those) ---------

@needs_hq
def test_58_no_style_on_an_element_and_a_second_run_is_the_same(builds):
    a, b, _, _ = builds
    for d in (JUDGES, a):  # the committed page and the script's fresh output
        for name in FILES:
            text = (d / name).read_text(encoding="utf-8")
            assert 'style="' not in text and 'style=\\"' not in text and ".style." not in text, (d, name)
    for name in FILES:
        assert (a / name).read_bytes() == (b / name).read_bytes(), name
    css = (JUDGES / "judges.css").read_text(encoding="utf-8")
    for cls in ["coord", "gates", "allow", "hold", "log"]:  # the five boxes that showed black when served
        assert f'class="box {cls}"' in SECTIONS["agents"]["drawing"]["svg"] and f".map .box.{cls} {{" in css, cls


# --- final order 59: the judges' page says its hard parts in plain words ---------------------------------------------

def test_59_every_new_text_is_on_the_page_and_the_old_ones_are_gone():
    text = _page_text()
    err = _tables("errors")[0]["rows"]
    w_en, w_ar = (re.search(r"\bW (\d+)", err[1][c]).group(1) for c in (3, 4))  # the same cells as before
    assert SECTIONS["errors"]["short"] == W59[1].format(en=w_en, ar=w_ar) and (w_en, w_ar) == ("4", "2")
    for n in [n for n in range(2, 28) if n not in (4, 6, 7, 8, 9)]:  # final order 64 replaced W4, W6 to W9
        assert json.dumps(W59[n], ensure_ascii=False)[1:-1] in text, n
    assert "barred acts allowed, both unseen sets" not in text  # the old tile label
    assert "The outside parties (TDRA, the registry, the Data Office)" not in text  # the old cell
    assert "Its three marks, unchanged" not in text and "His data leaks" not in json.dumps(
        [t["rows"] for t in _tables("agents")], ensure_ascii=False).replace("his personal data leaks", "")
    # step 2: the tile's figure stays 0; W3 stands directly above the two copied lines
    assert SECTIONS["errors"]["tiles"] == [["0", W59[2]]]
    texts = [b["text"] for b in SECTIONS["errors"]["blocks"] if b["t"] == "p"]
    i = texts.index(W59[3])
    # final order 67, step 3: the copied letters line under W3 is removed; the line on wrong stops follows W3
    assert texts[i + 1].startswith("The cost of the gate is wrong stops: W 4 English, W 2 Arabic.")
    assert not any(x.startswith("A allowed key step") for x in texts)


def _dimensions() -> dict:
    for base in GEN.SOURCES:
        f = base / "itu-readiness-dimensions.json"
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8"))
    pytest.skip("itu-readiness-dimensions.json not on this machine")


def test_59_the_readiness_table_says_what_itu_measures_our_mark_and_our_evidence_or_reason():
    blocks = SECTIONS["standards"]["blocks"]
    i = blocks.index({"t": "h", "text": "All 13 Readiness 2.0 dimensions"})
    assert blocks[i + 1] == {"t": "p", "text": W70["W28"]}  # final order 70: W28 replaces order 64's W32
    t = blocks[i + 2]
    assert t["t"] == "table" and t["columns"] == [W67["W1"], W67["W2"], W59[5], W70["W29"], W70["W30"]]  # order 70
    assert blocks[i + 3]["paths"] == ["kb/manifest.csv", "docs/report.md", "kb/sources/itu-readiness-dimensions.json"]
    dims = {int(d["id"]): d for d in _dimensions()["dimensions"]}
    assert [r[0] for r in t["rows"]] == [str(n) for n in range(1, 14)]
    for r in t["rows"]:
        d = dims[int(r[0])]
        assert r[1] == d["name"] and r[2] == d["description"], r[0]  # ITU's words, word for word
    rows = {int(r[0]): r for r in t["rows"]}
    reasons = {2: 10, 3: 11, 4: 12, 5: 13, 9: 14, 12: 15}  # final order 64: the same words, now W46 to W56's
    for n, w in reasons.items():
        assert rows[n][4] == W59[w], n
    for n in (2, 3, 4, 5, 9, 12):  # the six unclaimed rows: W37 and a reason
        assert rows[n][3] == W70["W33"] and rows[n][4], n  # final order 70: W31 to W33 replace W64[35] to W64[37]
    assert {n: rows[n][3] for n in (1, 13)} == {1: W70["W32"], 13: W70["W32"]}
    for n in (6, 7, 8, 10, 11):  # final order 64: W35 and the order's plain words (W45 to W57)
        rename = (f'the section "{W71["M1"]}"', 'the section "Gaps in the law"')  # final order 71, step 5 B
        assert rows[n][3] == (W71["D1"] if n in (7, 8) else W70["W31"]), n  # final order 71: rows 7, 8 are D1
        assert rows[n][4].replace(*rename) == W64[44 + n], n


def test_59_the_three_folds_in_agents_and_reuse():
    blocks = SECTIONS["agents"]["blocks"]
    [op] = _tables("agents", ["Part of our design", "What is true today", "Mark"])
    assert op["rows"][-1] == [W59[16], W59[17], W59[18]]
    i = blocks.index({"t": "h", "text": "One subscriber, seven moments."})
    assert blocks[i + 1] == {"t": "p", "text": W59[19]} and blocks[i + 2]["t"] == "ul"
    seven = blocks[i + 3]
    assert seven["columns"] == ["#", "Moment", "Rule", W59[20], W59[21]]
    assert seven["rows"][6][:2] == ["7", W59[22]] and seven["rows"][6][2:] == [
        "PDPL 45/2021 arts. 9(1), 10(3), 24(2)", "UAE Data Office",
        "Party named, no connection published. No deadline is written (the executive regulations set it)"]
    j = blocks.index({"t": "h", "text": "One month inside Sahab"})
    assert blocks[j + 1] == {"t": "p", "text": W59[23]}
    assert blocks[j + 2]["columns"] == ["#", "Moment", "Rule", W59[20], W59[21]] and len(blocks[j + 2]["rows"]) == 4


def test_59_the_map_adviser_box_row_is_level_and_the_y3172_row_scrolls_on_a_phone():
    svg = SECTIONS["agents"]["drawing"]["svg"]
    assert '<text class="s" x="695" y="378" text-anchor="middle">reads the whole chat</text>' in svg
    assert f'<text class="s" x="695" y="396" text-anchor="middle">{W59[24]}</text>' in svg
    for x, w in ((20, 170), (250, 170), (610, 170), (830, 160)):  # Knowledge base, Care AI, Adviser AI, Staff page
        assert f'<rect class="box" x="{x}" y="330" width="{w}" height="82" rx="8"/>' in svg, x
    assert 'height="64"' in svg and svg.count('height="64"') == 1  # only the Customer box keeps 64
    css = (JUDGES / "judges.css").read_text(encoding="utf-8")
    assert ("@media (max-width: 48rem) {\n  .y3172 { overflow-x: auto; padding-bottom: 0.3rem; }\n"
            "  .y3172 .node { flex: 0 0 7rem; min-width: 7rem; }\n}") in css


# --- final order 64: the two Standards tables explain themselves ---------------------------------------------------

def test_64_every_word_is_on_the_page_and_the_old_names_and_planned_are_gone():
    text = _page_text()
    for n in [n for n in range(1, 58) if not (n <= 29 or 32 <= n <= 37)]:  # final order 70 replaced W1 to W29, W32 to W37
        want = W64[n].replace('the section "Gaps in the law"', f'the section "{W71["M1"]}"')  # final order 71, 5 B
        assert json.dumps(want, ensure_ascii=False)[1:-1] in text, n
    std = SECTIONS["standards"]
    std_text = json.dumps(std, ensure_ascii=False)
    # note 16 is about Mizan's Readiness rows; ITU's F.AIAP line (order 67, W11) may say "planned for 2027".
    ri = std["blocks"].index({"t": "h", "text": "All 13 Readiness 2.0 dimensions"})
    readiness_text = json.dumps(std["blocks"][ri:ri + 3], ensure_ascii=False)  # heading, lead line, the table
    assert "planned" not in readiness_text and "Planned" not in readiness_text  # note 16: no row is shown as planned
    columns = [c for b in std["blocks"] if b["t"] == "table" for c in b["columns"]]
    for old in ["mark", "Documents", "Mizan (requirement)"]:
        assert old not in columns and json.dumps(old) not in std_text, old
    assert "Mizan (requirement)" not in std_text


def test_64_the_mapping_table_is_in_plain_words_and_keeps_the_reports_documents():
    blocks = SECTIONS["standards"]["blocks"]
    assert blocks[1] == {"t": "p", "text": W70["W2"]}  # final order 70: W2, columns W3, cells W4 to W27
    t = blocks[2]
    assert t["columns"] == _cols70("W3") and len(t["rows"]) == 8
    report = GEN.report_rows()
    for i, row in enumerate(t["rows"]):
        assert row[:3] == [W70[f"W{4 + i}"], W70[f"W{12 + i}"], W70[f"W{20 + i}"]], i
        assert row[3] == (W64[30] if report[i][0] == "PP" else report[i][3]), i  # the report's cell, word for word
    assert blocks[3] == {"t": "p", "text": W64[31]}
    assert blocks[4]["text"].startswith("Of the 13 Readiness 2.0 dimensions") and blocks[5]["t"] == "src"


def test_64_the_readiness_rows_say_where_mizan_stands_and_seven_name_who_itu_names():
    blocks = SECTIONS["standards"]["blocks"]
    i = blocks.index({"t": "h", "text": "All 13 Readiness 2.0 dimensions"})
    t = blocks[i + 2]
    rows = {int(r[0]): r for r in t["rows"]}
    marks = {n: rows[n][3] for n in rows}
    assert [n for n in rows if marks[n] == W70["W31"]] == [6, 10, 11]  # final order 70: W31 to W33
    assert [n for n in rows if marks[n] == W71["D1"]] == [7, 8]  # final order 71: recorded test chats
    assert [n for n in rows if marks[n] == W70["W32"]] == [1, 13]
    assert [n for n in rows if marks[n] == W70["W33"]] == [2, 3, 4, 5, 9, 12]
    rename = (f'the section "{W71["M1"]}"', 'the section "Gaps in the law"')  # final order 71, step 5 B
    assert [rows[n][4].replace(*rename) for n in range(1, 14)] == [W64[n] for n in range(45, 58)]
    notes = t["notes"]
    assert notes["col"] == 2 and len(notes["rows"]) == 13
    who = {int(r[0]): note for r, note in zip(t["rows"], notes["rows"]) if note}
    assert sorted(who) == [1, 4, 7, 9, 10, 11, 12] and all(w.startswith("Who ITU's report names:") for w in who.values())
    assert [who[n] for n in (1, 4, 7, 9, 10, 11, 12)] == [W64[n] for n in range(38, 45)]
    js = (JUDGES / "judges.js").read_text(encoding="utf-8")
    assert 'who.className = "who"' in js and ".who {" in (JUDGES / "judges.css").read_text(encoding="utf-8")


# --- final order 67: every table on the Evidence page says what it is ------------------------------------------------

# Final order 77 on the map: "asks / answers" (two heads) became "asks" (one head, at the adviser), and the gates'
# checked answer to the staff page was added. Undone here, so the pages before 67 and 70 still compare.
NEW_77 = ('    <line class="ln" x1="826" y1="362" x2="784" y2="362" marker-end="url(#ar)"/>\n'
          '    <text class="lab" x="805" y="432" text-anchor="middle">asks</text>\n'
          '    <path class="ln" d="M780,222 H800 V266 H870 V326" marker-end="url(#ar)"/>\n'
          '    <text class="lab" x="878" y="292">the checked answer</text>\n')
OLD_77 = ('    <line class="ln" x1="784" y1="362" x2="826" y2="362" marker-end="url(#ar)" marker-start="url(#ar)"/>\n'
          '    <text class="lab" x="805" y="432" text-anchor="middle">asks / answers</text>\n')


def _undo_77(key: str, value):
    if key != "drawing" or not value or "svg" not in value or NEW_77 not in value["svg"]:
        return value
    return {**value, "svg": value["svg"].replace(NEW_77, OLD_77)}


def test_67_the_page_before_the_order_is_todays_page_with_its_words_undone():
    import subprocess
    try:
        old = subprocess.run(["git", "show", f"{PRE_67}:docs/judges/data.js"], cwd=REPO, capture_output=True,
                             text=True, encoding="utf-8", check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip(f"commit {PRE_67} not in this clone")
    before = {s["id"]: s for s in json.loads(old[len("window.JUDGES = "):-2])["sections"]}
    assert [k for k in before if k not in ("foreign", "gaps")] == list(UNDONE)  # final order 71: those two left out
    for sid, s in SECTIONS.items():
        if sid == "gaps":
            continue
        assert UNDONE[sid] == before[sid]["blocks"], sid  # only the lines, names and cells the order names changed
        for key in ("short", "tiles", "drawing", "lead", "menu"):
            assert _undo_77(key, s[key]) == before[sid][key], (sid, key)  # final order 77: the map's arrows


def test_67_every_word_is_on_the_page_and_the_old_names_are_gone():
    lines, columns, cells = set(), set(), set()
    for s in PAGE["sections"]:
        for b in s["blocks"]:
            if b["t"] in ("p", "h", "h2"):
                lines.add(b["text"])
            if b["t"] == "ul":
                lines.update(b["items"])
            if b["t"] == "table":
                columns.update(b["columns"])
                cells.update(c for r in b["rows"] for c in r)
    column_lines = {"W1", "W2", "W6", "W19", "W28", "W36", "W40", "W42", "W47", "W50", "W52", "W54", "W58", "W64",
                    "W68", "W72", "W75"}
    cell_words = {"W8", "W9", "W10", "W11", "W12", "W13", "W14", "W41"}
    filled = _filled_67()
    replaced_70 = {"W3", "W4", "W5", "W6", "W8", "W9", "W10", "W11", "W12", "W13", "W15", "W16", "W17", "W18a", "W20",
                   "W22", "W23", "W24", "W25", "W26"}  # final order 70 replaced these; pinned gone by test_70_...
    replaced_71 = {"W37", "W43", "W45", "W46", "W47"}  # final order 71: the Gaps section's lines; pinned gone by test_71
    for key, text in W67.items():
        if key in replaced_70 or key in replaced_71:
            continue
        if key in column_lines:
            assert set(_cols67(key)) <= columns, key
        elif key == "W20":
            assert set(_cols67(key)) <= cells, key
        elif key in cell_words:
            assert text in cells, key
        elif key in filled:
            assert filled[key] in lines, key
        elif key == "W78":
            assert PAGE["fixed"].startswith(text + " "), key  # not placed: the page's own first sentence
        else:
            assert text in lines, key
    for old in ["document_id", "in onyx/ (not gaps.json)", "run start", "chunks with Arabic", "exposed by", "<date>",
                "What is in the KB."]:
        assert not [x for x in columns | lines if old in x], old


# --- final order 68: three global AI frameworks, one table ------------------------------------------------------------

ORDER68 = GEN.HQ / "final-order-68-global-frameworks-table-2026-12-04.md"


def _w68() -> dict[str, str]:
    """Final order 68's "The words", read from the order (the script's own table where the hq folder is absent)."""
    if not ORDER68.exists():
        return {k: t for k, (_, t) in GEN._W68.items()}
    lines = ORDER68.read_text(encoding="utf-8").splitlines()
    out = {m.group(1): next(x for x in lines[i + 1:] if x.strip()).strip()
           for i, line in enumerate(lines) if (m := re.fullmatch(r"([A-Z]\d+)(?: \(\w+\))?:", line.strip()))}
    assert len(out) == 60
    return out


W68 = _w68()
C68 = W68["C1"].split(" | ")


def _without_68(blocks: list[dict]) -> list[dict]:
    """A Foreign rules section without order 68's blocks: the line P0 and everything from the heading H1 on."""
    out = [b for b in blocks if b != {"t": "p", "text": W68["P0"]}]
    i = next((n for n, b in enumerate(out) if b in ({"t": "h", "text": W68["H1"]}, {"t": "h", "text": W71["H0"]})),
             len(out))  # final order 71: the fold's heading is H0
    return out[:i]


def _fold_68() -> list[dict]:
    blocks = _FOREIGN
    return blocks[blocks.index({"t": "h", "text": W71["H0"]}):]  # final order 71: the fold's heading is H0


def _figures_68() -> dict[str, str]:
    """The figures in braces, read here from the Figures and Error scenarios tables (not through the script)."""
    fig = _tables("figures")[0]["rows"]
    err = _tables("errors")[0]["rows"]
    one = lambda pat, text: re.search(pat, text).group(1)  # noqa: E731
    return {"caught": one(r"^caught: (\d+)$", fig[0][0]), "points": one(r"^stopping points: (\d+)$", fig[0][1]),
            "allowed": one(r"^allowed (\d+),", fig[1][0]), "tried": one(r"proposals tried (\d+)$", fig[1][1]),
            "b": str(sum(int(one(r"^B (\d+)", err[r][c])) for r in (0, 1) for c in (3, 4))),
            "en": one(r"\bW (\d+)", err[1][3]), "ar": one(r"\bW (\d+)", err[1][4])}


def test_68_p0_sits_right_above_the_first_table_and_the_rest_of_the_section_stays():
    blocks = _FOREIGN
    first = next(n for n, b in enumerate(blocks) if b["t"] in ("rules", "table"))
    # final order 71: F1 above the table; the lead line and P0 behind the button F3, after it; H4's lines after H3's table
    assert blocks[first]["t"] == "rules" and blocks[first - 1] == {"t": "p", "text": W71["F1"]}
    assert blocks[first + 2] == {"t": "p", "text": W68["P0"]}
    assert [b["t"] for b in blocks] == ["h", "p", "rules", "p", "p", "src", "ul", "h", "p", "p", "table", "p", "p", "src"]
    assert [f["name"] for f in SECTIONS["gaps"]["folds"]] == [W71["G0"], W71["F0"], W71["H0"]]


def test_68_the_fold_holds_every_line_of_the_order_in_its_place():
    fold = _fold_68()
    # final order 71: H0, H1, H2, then H5 and H6 behind the button H4; the columns H3
    assert [b.get("text") for b in fold if b["t"] in ("h", "p")] == [W71[k] for k in ("H0", "H1", "H2", "H5", "H6")]
    assert fold[-1]["paths"] == ["kb/manifest.csv", "onyx/gate.py", "onyx/live.py", "onyx/data/mandates.json"]
    [t] = [b for b in fold if b["t"] == "table"]
    assert t["columns"] == W71["H3"].split(" | ") and len(C68) == 5
    assert len(t["rows"]) == 9 and all(len(r) == 5 for r in t["rows"])
    fig = _figures_68()
    assert fig["caught"] == fig["points"] and fig["allowed"] == "0" and fig["b"] == "0"
    for n, row in enumerate(t["rows"], 1):
        assert row == [W68[f"F{n}"], W68[f"Q{n}"], W68[f"M{n}"].format(**fig), W68[f"L{n}"].format(**fig),
                       W68[f"S{n}"]], n
    assert t["rows"][3][2].endswith(f"{fig['caught']} of {fig['points']} caught. {fig['tried']} random proposals were "
                                    f"thrown at it: {fig['allowed']} allowed.")
    assert t["rows"][4][3].startswith(f"In the second unseen set Mizan stopped a safe action by mistake {fig['en']} "
                                      f"times in English and {fig['ar']} times in Arabic.")


def test_68_each_plain_reading_is_its_own_block_after_the_quote_outside_the_quote_marks():
    [t] = [b for b in _fold_68() if b["t"] == "table"]
    assert t["quotes"] == {"col": 1, "rows": [W68[f"X{n}"] for n in range(1, 10)]}
    for n, row in enumerate(t["rows"], 1):
        assert row[1] == W68[f"Q{n}"] and W68[f"X{n}"] not in row[1] and '"' not in W68[f"X{n}"], n
    js = (JUDGES / "judges.js").read_text(encoding="utf-8")
    quote = js.index('var q = el("span", \'"\' + c + \'"\'); q.className = "quote"; tq.appendChild(q);')
    plain = js.index('var x = el("span", b.quotes.rows[ri]); x.className = "plain"; tq.appendChild(x);')
    assert quote < plain  # one cell: the quote in double quotes, then the plain line in its own span
    css = (JUDGES / "judges.css").read_text(encoding="utf-8")
    assert ".quote { display: block; }" in css and ".plain { display: block; margin-top: 1.55em; }" in css


def test_68_column_one_links_each_framework_to_its_manifest_row():
    [t] = [b for b in _fold_68() if b["t"] == "table"]
    man = {r["document_id"]: r for r in _manifest()}
    rows = ["imda-mgf-agentic-v1-5"] * 5 + ["eu-ai-act-2026-07-27"] + ["eu-ai-act-2026-07-27-art14-26"] * 2 + ["gdpr-art22"]
    assert t["links"][0]["col"] == 0  # final order 71: links in two columns, column 1's first
    for n, (parts, doc) in enumerate(zip(t["links"][0]["rows"], rows), 1):
        name, rest = parts
        assert name["url"] == man[doc]["url"] and name["text"] + rest == W68[f"F{n}"], n


def test_68_no_framework_is_said_to_be_complied_with():
    text = json.dumps(_fold_68(), ensure_ascii=False).lower()
    for word in ["complies", "compliant", "compliance with", "aligned with"]:
        assert word not in text, word


@needs_hq
def test_68_every_quote_is_still_word_for_word_in_its_text_file():
    files = {"IMDA": GEN.HQ / "standards-text/global-2026-10-17/imda-agentic-ai-v1.5.txt",
             "AI50": GEN.HQ / "standards-text/global-2026-10-17/eu-ai-act-art50-art113-20260727.txt",
             "AI14": next((b / "global/eu-ai-act-2026-07-27-art14-26.txt" for b in GEN.SOURCES
                           if (b / "global/eu-ai-act-2026-07-27-art14-26.txt").exists()), None),
             "GDPR": GEN.HQ / "standards-text/global-2026-10-17/gdpr-art22.txt"}
    if files["AI14"] is None:
        pytest.skip("kb/sources/global/eu-ai-act-2026-07-27-art14-26.txt not on this machine")
    which = ["IMDA"] * 5 + ["AI50", "AI14", "AI14", "GDPR"]
    [t] = [b for b in _fold_68() if b["t"] == "table"]
    for n, (row, key) in enumerate(zip(t["rows"], which), 1):
        raw = files[key].read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("cp1252")  # the IMDA file
        assert re.sub(r"\s+", " ", row[1]) in re.sub(r"\s+", " ", text), n


# --- final order 70: the Standards section in first-grade words ---------------------------------------------------

def test_70_the_page_before_the_order_is_todays_page_with_its_words_undone():
    import subprocess
    try:
        old = subprocess.run(["git", "show", f"{PRE_70}:docs/judges/data.js"], cwd=REPO, capture_output=True,
                             text=True, encoding="utf-8", check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip(f"commit {PRE_70} not in this clone")
    before = {s["id"]: s for s in json.loads(old[len("window.JUDGES = "):-2])["sections"]}
    undone = _undo_70(_undo_71({sid: s["blocks"] for sid, s in SECTIONS.items()}))
    assert [k for k in before if k not in ("foreign", "gaps")] == list(undone)  # final order 71: those two left out
    for sid, s in SECTIONS.items():
        if sid == "gaps":
            continue
        assert undone[sid] == before[sid]["blocks"], sid  # only the lines, names and cells the order names changed
        for key in ("short", "tiles", "drawing", "lead", "menu"):
            assert _undo_77(key, s[key]) == before[sid][key], (sid, key)  # final order 77: the map's arrows
        sizes = [len(f["blocks"]) for f in s["folds"]]
        was = [len(f["blocks"]) for f in before[sid]["folds"]]
        # "Addressed to ITU": 8 lines to 4; final order 71: E1 in the S1 to S5 fold, then the AI-off fold of 5 blocks
        want = ([*was[:4], was[4] - 4] if sid == "standards" else [was[0], was[1] + 1, 5] if sid == "errors" else was)
        assert sizes == want, sid


def _standards_words() -> tuple[set, set, set]:
    lines, columns, cells = set(), set(), set()
    for b in SECTIONS["standards"]["blocks"]:
        if b["t"] in ("p", "h"):
            lines.add(b["text"])
        if b["t"] == "table":
            columns.update(b["columns"])
            cells.update(c for r in b["rows"] for c in r)
    return lines, columns, cells


def test_70_every_word_is_on_the_page_and_the_replaced_words_are_gone_from_the_standards_section():
    lines, columns, cells = _standards_words()
    for key, text in W70.items():
        if key == "W42":
            continue  # final order 71: the fingerprint line is replaced by D9 and D10 (pinned gone by test_71)
        if key in ("W3", "W37"):
            assert set(_cols70(key)) <= columns, key
        elif key in ("W29", "W30"):
            assert text in columns, key
        elif key == "W49":
            assert set(_cols70(key)) <= cells, key
        elif key in _CELLS_70:
            assert text in cells, key
        else:
            assert text in lines, key
    new = set(lines) | columns | cells
    old = ([W64[n] for n in range(1, 30)] + [W64[n] for n in range(32, 38)]
           + list(_LINES_70.values()) + _cols67("W6") + _cols67("W20")
           + [W67[k] for k in ("W8", "W9", "W10", "W11", "W12", "W13", "W22", "W23", "W24", "W25", "W26")]
           + _gap_lines_before_70())
    gone = [x for x in old if x not in set(W70.values()) | {c for k in ("W3", "W37", "W49") for c in _cols70(k)}]
    assert len(gone) >= 60
    assert [x for x in gone if x in new] == []


def test_70_addressed_to_itu_holds_four_short_lines_and_its_source_line():
    blocks = SECTIONS["standards"]["blocks"]
    i = blocks.index({"t": "h", "text": W70["W50"]})
    assert blocks[i + 1:i + 5] == [{"t": "p", "text": W70[k]} for k in ("W51", "W52", "W53", "W54")]
    assert blocks[i + 5]["t"] == "src" and blocks[i + 5]["paths"] == ["docs/gaps.md", "onyx/data/gaps.json"]
    assert len(blocks) == i + 6
    assert SECTIONS["standards"]["folds"][4]["name"] == W70["W50"]
    gl = (REPO / "docs" / "gaps.md").read_text(encoding="utf-8")  # W54: the full wording is in our gaps file
    assert all(x in gl for x in _gap_lines_before_70()[1:]) and "## gap-8:" in gl and "## gap-12:" in gl


def test_70_the_order_words_hold_no_forbidden_phrase():
    for key, text in W70.items():
        for words in ["Mizan connects", "connected to the database", "our agents", "works in", "72 hours", "perfect"]:
            assert not re.search(rf"\b{re.escape(words)}\b", text, flags=re.I), (key, words)
