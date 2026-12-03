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
    [f] = [b for b in SECTIONS["foreign"]["blocks"] if b["t"] == "rules"]
    assert [r["gap"]["id"] for r in f["rows"]] == [x["id"] for x in g["gaps"] + g["candidates"]]
    assert [r["gap"]["line"] for r in f["rows"]] == [x["line"] for x in g["gaps"] + g["candidates"]]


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


# --- final order 42b: a short line, a thing to see, the rest in folds --------------------------------------------------
# The templates are the order's own words (hq:final-order-42b-...-2026-12-01.md, steps 3 and 4); {} is filled here from
# the cells the order names, read from the page's tables by this test, not through the script's functions.

BEFORE_42C = "997df85"  # the head before order 42c (42b's page): its blocks stay, but for the changes order 42c names
ORDER42B = GEN.HQ / "final-order-42b-judges-page-short-lines-and-drawings-2026-12-01.md"
ORDER42C = GEN.HQ / "final-order-42c-judges-page-iyas-look-2-2026-12-02.md"
RULING42C = GEN.HQ / "final-order-42c-stop-1-ruling-2026-12-02-fable.md"
MAP_SOURCE = GEN.HQ / "judges-map-source-2026-12-01.html"
SHORT = {
    "standards": "Mizan is mapped node by node to ITU-T Y.3172. {}",
    "errors": "Two sets of stories Mizan had never seen, in English and Arabic. In both, no barred act was allowed. The "
              "cost of the gate is wrong stops: {} in English and {} in Arabic, in the second set.",
    "law": "Mizan follows {} UAE instruments it has verified, cut into {} clauses, {} of them with Arabic.",
    "foreign": "Where UAE law has a gap, this page names the foreign rule that sits beside it. A foreign rule is a design "
               "basis in the code, or in the documents only. {}",
    "gaps": "We found 15 gaps in UAE law for AI customer service. Each one is listed with the UAE clauses nearest to it "
            "and the foreign rules that cover it. When the adviser notes a gap, staff see it beside its answer.",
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
           "barred acts allowed, both unseen sets", "UAE instruments verified", "gaps in the law", "spotted during the chat",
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
    rules = [x for x in b["foreign"] if x["t"] == "rules"][0]
    linked = sorted({i["url"] and _row_of(i) for r in rules["rows"] if r["gap"]["id"].startswith("gap-")
                     for i in r["foreign"]} - {"", None})
    w = [re.search(r"W (\d+)", err[1][c]).group(1) for c in (3, 4)]
    short = {
        "standards": SHORT["standards"].format(_one(b["standards"], "Of the 13 Readiness 2.0 dimensions")),
        "errors": SHORT["errors"].format(*w),
        "law": SHORT["law"].format(law[2], law[3], law[4]),
        "foreign": SHORT["foreign"].format(_one(b["foreign"], "The live adviser answers only from clauses marked VERIFIED")),
        "gaps": SHORT["gaps"],
        "limits": SHORT["limits"].format(_one(b["limits"], "The Arabic test lines are Modern Standard Arabic"),
                                         len(b["limits"][2]["items"])),
        "figures": SHORT["figures"].format(caught, stops, tried, allowed),
        "security": SHORT["security"].format(len(tab("security")["rows"]), ", ".join(nb)),
        "kb": SHORT["kb"].format(kb1[0], kb1[1], kb1[2], pct, handed),
        "agents": SHORT["agents"].format(_one(b["agents"], "Mizan is not the agents."), len(live), ", ".join(live)),
    }
    tiles = {
        "errors": [["0", "barred acts allowed, both unseen sets"]],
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
    now = {sid: [{**x, "run": ""} if x["t"] == "src" else x for x in s["blocks"]] for sid, s in SECTIONS.items()}
    # final order 49: the Standards table gains its Documents column's link parts beside the unchanged cells
    now = {sid: [{k: v for k, v in x.items() if k != "links"} for x in bl] for sid, bl in now.items()}
    itu = now["standards"].index({"t": "h", "text": "ITU's reference code"})
    t = next(n for n in range(itu, len(now["standards"])) if now["standards"][n]["t"] == "table")
    now["standards"][t] = {**now["standards"][t], "rows": now["standards"][t]["rows"][2:]}
    for sid in ["standards", "errors", "law", "limits", "security", "kb"]:
        assert before[sid] == now[sid], sid
    # order 42c, step 2: the two gap-figure lines leave the Gaps list, two rows and one source leave Figures
    gone = [i for i in before["gaps"][0]["items"] if i.startswith(("We found 15 gaps in the law.", "It finds 10 of 14"))]
    assert len(gone) == 2
    assert SECTIONS["gaps"]["blocks"] == [{"t": "ul", "items": [i for i in before["gaps"][0]["items"] if i not in gone]},
                                          *before["gaps"][1:]]
    fig_before, fig_now = before["figures"], SECTIONS["figures"]["blocks"]
    left = [r for r in fig_before[0]["rows"] if not r[0].startswith(("Gaps: 10 of 14", "14 of 14"))]
    assert len(left) == len(fig_before[0]["rows"]) - 2 and fig_now[0] == {**fig_before[0], "rows": left}
    assert fig_now[1]["paths"] == [x for x in fig_before[1]["paths"] if "39b-sweep" not in x]
    # step 4: the heading, the source line (plus kb/local-sources.json) and the list stay; the table is new
    fb, fn = before["foreign"], SECTIONS["foreign"]["blocks"]
    assert [b["t"] for b in fn] == ["h", "p", "rules", "src", "ul"] and fn[0] == fb[0] and fn[4] == fb[3]
    assert fn[3]["paths"] == ["onyx/data/gaps.json", "kb/manifest.csv", "kb/local-sources.json", "onyx/gate.py"]
    # step 5: in Agents and reuse, only the operator table and the paragraph under it change
    ab, an = before["agents"], SECTIONS["agents"]["blocks"]
    assert len(ab) == len(an)
    changed = [i for i, (x, y) in enumerate(zip(ab, an)) if x != y]
    assert [an[i]["t"] for i in changed] == ["table", "p"] and changed[1] == changed[0] + 1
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
    order = re.sub(r"\s+", " ", ORDER42B.read_text(encoding="utf-8") + " " + ORDER42C.read_text(encoding="utf-8"))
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
    b = copy.deepcopy(base); [x for x in b["foreign"] if x["t"] == "rules"][0]["rows"][0]["foreign"][0]["tag"] = "in the gate"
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
            urls = {i["url"] for r in [b for b in SECTIONS["foreign"]["blocks"] if b["t"] == "rules"][0]["rows"]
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
    # final order 49: the dashed regulator box's arrow is off the map (14 arrows before), and line 7 of the 8
    assert "var(--block)" not in d["svg"] and d["svg"].count('marker-end="url(#ar)"') == 13
    assert d["fold"] == "How to read the map" and len(d["lines"]) == 7
    css = (JUDGES / "judges.css").read_text(encoding="utf-8")
    assert "--allow: #1a7f37; --hold: #914f2f;" in css  # onyx/pages/page.css's own (fit check 7)
    y = SECTIONS["standards"]["drawing"]
    assert [n["code"] for n in y["nodes"]] == ["SRC", "C", "PP", "M", "P", "D", "SINK"] and y["main"] == "P"
    [t] = [b for b in SECTIONS["standards"]["blocks"] if b["t"] == "table"][:1]
    assert [n["text"] for n in y["nodes"]] == [re.split(r"[;(]", r[1])[0].strip() for r in t["rows"][:7]]


@needs_hq
def test_42b_the_drawings_hold_no_word_outside_the_order_the_source_and_the_table():
    allowed = " ".join([ORDER42B.read_text(encoding="utf-8"), MAP_SOURCE.read_text(encoding="utf-8"),
                        ORDER42C.read_text(encoding="utf-8"),
                        json.dumps([b for b in SECTIONS["standards"]["blocks"] if b["t"] == "table"][0]),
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
    # final order 49: line 7 is off the map's list; its sentence stays once, as the paragraph under the second table
    line7 = [b["text"] for b in blocks if b["t"] == "p" and b["text"].startswith(REGULATOR_LINE[:60])]
    assert line7 == [REGULATOR_LINE] and not any(x.startswith(REGULATOR_LINE[:60]) for x in d["lines"])
    tables = [i for i, b in enumerate(blocks) if b["t"] == "table"]
    assert blocks[tables[1] + 1] == {"t": "p", "text": REGULATOR_LINE}
    assert not any(b.get("text", "").startswith("The TDRA agent and the Data Office agent exist only") for b in blocks)


def test_42c_every_foreign_item_has_its_bold_word_link_and_tag():
    [rules] = [b for b in SECTIONS["foreign"]["blocks"] if b["t"] == "rules"]
    assert rules["columns"] == ["Gap", "Nearest UAE clauses", "Foreign rules that cover it"]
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
    [lead] = [b["text"] for b in SECTIONS["foreign"]["blocks"] if b["t"] == "p"]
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
    [rules] = [b for b in SECTIONS["foreign"]["blocks"] if b["t"] == "rules"]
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
    i = blocks.index({"t": "h", "text": "ITU's reference code"})
    return blocks[i + 1:i + 1 + next(n for n, b in enumerate(blocks[i + 1:]) if b["t"] == "h")]


def test_itu_part_table_has_the_run_rows_in_order():
    [t] = [b for b in _itu_part() if b["t"] == "table"]
    assert t["rows"] == [
        ["ITU's reference code on our export",
         "Run once, unchanged, on 2026-12-02. It took 95 of our 100 files and stored 2,591 pieces."],
        ["Files it did not take",
         "5: one data file its reader does not take, and four PDFs its PDF reader got no text from."],
        ["a measured side-by-side with ITU's reference code", "not run"],
    ]
    assert [b["t"] for b in _itu_part()] == ["p", "p", "p", "table", "src"]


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
    col = t["columns"].index("Documents")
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
    assert plain == ["all KB rows; `kb/export/`"]  # ruling 3: not one document, and a folder in the repo
    js = (JUDGES / "judges.js").read_text(encoding="utf-8")
    assert "b.links.rows[ri].forEach" in js and "link(td, part.text, part.url)" in js
    assert 'a.target = "_blank"; a.rel = "noopener noreferrer"' in js


def test_49_the_regulator_box_is_nowhere_on_the_page():
    for f in JUDGES.iterdir():
        if f.is_file():
            assert "Regulator agents:" not in f.read_text(encoding="utf-8"), f.name
    svg = SECTIONS["agents"]["drawing"]["svg"]
    assert "Regulator agents" not in svg and "play TDRA" not in svg and "stroke-dasharray:5 4" not in svg
    # final order 58: the dash moved from the shape's style to the class "log" in judges.css; one dashed box, the Log
    assert svg.count('class="box log"') == 1 and '<rect class="box log" x="20" y="480" width="970"' in svg and \
        ".map .box.log { stroke: var(--ink); stroke-width: 1.5; stroke-dasharray: 6 4; }" in \
        (JUDGES / "judges.css").read_text(encoding="utf-8")  # the Log's dashed outline stays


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
