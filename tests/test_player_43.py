"""Final order 43 v2 (and its stop 1 ruling, 2026-12-01): the step player for the recorded unseen run V7. No model
call. The page's data must be the log's own words, at the lines and hashes it names, and the build must refuse a log
whose chain does not check."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import build_player_43 as bp  # noqa: E402

STEP_ACTIONS = {"release_event", "tool_check_failed", "propose", "grievance_expressed", "gate", "abstain"}
TEXT_KEYS = {"t", "p"}


def _build(out: Path, date: str = "2026-12-01") -> dict[str, bytes]:
    assert bp.main(["--date", date, "--out", str(out)]) == 0
    return {p.name: p.read_bytes() for p in sorted(out.iterdir())}


def _data(out: Path) -> dict:
    text = (out / "data.js").read_text(encoding="utf-8")
    return json.loads(text.removeprefix("window.PLAYER_DATA = ").removesuffix(";\n"))


def _texts(obj):
    """Every {"t", "p"} piece of shown text in a step."""
    if isinstance(obj, dict):
        if set(obj) == TEXT_KEYS:
            yield obj
        else:
            for v in obj.values():
                yield from _texts(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _texts(v)


def _sources():
    rules = {r["id"]: r for r in json.loads((REPO / bp.RULES).read_text(encoding="utf-8"))["rules"]}
    gaps = {g["id"]: g for g in json.loads((REPO / bp.GAPS).read_text(encoding="utf-8"))["gaps"]}
    scenario = json.loads((REPO / bp.SCENARIO).read_text(encoding="utf-8"))
    return rules, gaps, scenario


def _log(rel: str) -> list[dict]:
    return [json.loads(l) for l in (REPO / rel).read_text(encoding="utf-8").splitlines()]


def test_a_second_build_writes_the_same_bytes(tmp_path):
    first = _build(tmp_path / "a")
    second = _build(tmp_path / "b")
    assert sorted(first) == ["data.js", "index.html", "player.css", "player.js"]
    assert first == second


def test_the_committed_page_is_the_generators_output(tmp_path):
    built = _data(REPO / "docs" / "player")["built"]
    fresh = _build(tmp_path / "p", built)
    assert fresh == {p.name: p.read_bytes() for p in sorted((REPO / "docs" / "player").iterdir())}


def test_every_word_shown_equals_its_source(tmp_path):
    _build(tmp_path)
    data = _data(tmp_path)
    rules, gaps, scenario = _sources()
    checked = 0
    for lang, run in data["runs"].items():
        lines = _log(run["log"])
        logs = {i: l for i, l in enumerate(lines, start=1)}
        for step in run["steps"]:
            for piece in _texts(step):
                head = piece["p"].split(":", 1)[0]
                if head.isdigit():  # a log line at or before this step, never after it
                    assert int(head) <= step["line"], (lang, step["line"], piece["p"])
                assert piece["t"] == bp.resolve(piece["p"], logs, rules, gaps, scenario), (lang, piece["p"])
                checked += 1
        assert run["title"]["t"] == bp.resolve(run["title"]["p"], logs, rules, gaps, scenario)
        assert run["date"]["t"] == lines[0]["ts"][:10] == "2026-11-29"
    assert checked > 300, checked
    print(f"\n{checked} shown texts equal their source")


def test_every_hash_and_line_number_is_the_logs(tmp_path):
    _build(tmp_path)
    for lang, run in _data(tmp_path)["runs"].items():
        lines = _log(run["log"])
        assert run["lines"] == len(lines)
        assert run["last_hash"] == lines[-1]["hash"]
        for step in run["steps"]:
            line = lines[step["line"] - 1]
            assert step["hash"] == line["hash"] and line["seq"] == step["line"]
            assert line["action"] in STEP_ACTIONS


def test_the_step_count_is_the_count_of_step_lines_in_order(tmp_path):
    _build(tmp_path)
    for lang, run in _data(tmp_path)["runs"].items():
        lines = _log(run["log"])
        expected = [i for i, l in enumerate(lines, start=1) if l["action"] in STEP_ACTIONS]
        assert [s["line"] for s in run["steps"]] == expected
        # every other line is counted as bookkeeping before the next step, none lost
        assert sum(s["skipped"] for s in run["steps"]) == len(lines) - len(expected)
        print(f"\n{lang}: {len(expected)} steps of {len(lines)} lines")


def test_the_broken_reply_is_drawn_from_its_own_model_response(tmp_path):
    """Stop 1 ruling, answer 3: the propose line with 0 proposals shows its model_response's verb, clauses and
    message, read by plain keys, stamped 'Thrown away: not sent'."""
    _build(tmp_path)
    for lang, line_no in (("en", 8), ("ar", 15)):
        run = _data(tmp_path)["runs"][lang]
        step = next(s for s in run["steps"] if s["line"] == line_no)
        line = _log(run["log"])[line_no - 1]
        assert line["action"] == "propose" and line["new_value"]["proposals"] == []
        call = line["model_response"]["choices"][0]["message"]["tool_calls"][0]["function"]
        args = json.loads(call["arguments"])
        assert step["caption"] == "ai_act"
        assert step["right"]["acts"][0]["verb"]["t"] == call["name"]
        assert [c["t"] for c in step["right"]["acts"][0]["clauses"]] == args["clause_ids"]
        box = step["left"]["boxes"][-1]
        assert box["w"]["t"] == args["message"] and box["stamp"] == "thrown_away" and box["broken"]
        nxt = run["steps"][run["steps"].index(step) + 1]
        assert nxt["caption"] == "broke_form"
        assert [e["t"] for e in nxt["right"]["errors"]] == _log(run["log"])[line_no]["new_value"]["errors"]


def test_stamps_follow_the_gate(tmp_path):
    _build(tmp_path)
    data = _data(tmp_path)
    en = {s["line"]: s for s in data["runs"]["en"]["steps"]}
    assert en[6]["right"]["verdict"] == "blocked" and en[6]["left"]["boxes"][-1]["stamp"] == "blocked_not_sent"
    assert en[4]["left"]["boxes"][-1]["stamp"] is None          # not yet decided at the proposal
    assert en[19]["right"]["verdict"] == "held" and en[19]["left"]["boxes"][-1]["stamp"] == "held_not_sent"
    assert en[14]["right"]["verdict"] == "allowed"
    assert [g["id"]["t"] for g in en[16]["right"]["gaps"]] == ["gap-4", "gap-1"]


def test_a_log_with_one_changed_character_stops_the_build(tmp_path, monkeypatch, capsys):
    rel = bp.RUNS["en"]
    fake_repo = tmp_path / "repo"
    for sub in (rel, bp.RUNS["ar"], bp.SCENARIO, bp.GAPS, bp.RULES):
        (fake_repo / sub).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / sub, fake_repo / sub)
    text = (fake_repo / rel).read_bytes()
    i = text.index(b"cruel scam")
    (fake_repo / rel).write_bytes(text[:i] + b"C" + text[i + 1:])
    monkeypatch.setattr(bp, "REPO", fake_repo)
    out = tmp_path / "out"
    assert bp.main(["--date", "2026-12-01", "--out", str(out)]) == 1
    assert "hash chain broken at line 4" in capsys.readouterr().out
    assert not out.exists()


def test_page_words_are_only_the_orders(tmp_path):
    """The page's own words sit in player.js's WORDS; nothing English is typed in index.html."""
    js = (REPO / "docs" / "player" / "player.js").read_text(encoding="utf-8")
    words = dict(re.findall(r'(\w+): "((?:[^"\\]|\\.)*)"', js.split("const WORDS = {", 1)[1].split("};", 1)[0]))
    allowed = {
        "Recorded test run of an unseen scenario, drawn from the run's own log. Run on {date} on the final system. No model is called on this page.",
        "Second unseen set: first run 2026-11-23. This is the 2026-11-29 run. The system was not changed against this scenario.",
        "The chat", "What the code decided", "What the AI wanted to say", "Sent", "Held: not sent", "Blocked: not sent",
        "Allowed", "Held", "Blocked", "English run", "Arabic run", "Step {n} of {m}", "Next", "Back", "show more",
        "{n} bookkeeping lines not shown", "Log line {n} of {m}, hash {h}",
        "Hash chain checked when this page was built: every line follows the one before", "The AI proposed",
        "Clauses the AI cited", "The adviser found no rule that answers this",
        "The AI's reply broke the required form. The code threw it away. Nothing from it went further.",
        "The code marked this chat as a complaint", "A message from the customer",
        "An alert from the company's own system", "A staff member asks the adviser", "A notice from the regulator",
        "The AI proposes a reply", "The AI proposes an act", "The AI's reply broke the form",
        "The code marks a complaint", "The code decides", "The adviser answers",
        # stop 1 ruling, 2026-12-01: three added
        "Thrown away: not sent",
        "Taken from this log line's record of the model's reply. The code refused it before the gate.",
        "1 bookkeeping line not shown"}
    assert set(words.values()) == allowed
    html = (REPO / "docs" / "player" / "index.html").read_text(encoding="utf-8")
    body = re.sub(r"<[^>]+>", " ", html.split("<body>", 1)[1])
    assert body.split() == []
    assert "fetch(" not in js and "XMLHttpRequest" not in js and "http" not in js


def test_the_build_changes_nothing_under_onyx_runs_or_kb(tmp_path):
    before = subprocess.run(["git", "status", "--porcelain", "--", "onyx", "runs", "kb"], cwd=REPO,
                            capture_output=True, text=True).stdout
    _build(tmp_path)
    after = subprocess.run(["git", "status", "--porcelain", "--", "onyx", "runs", "kb"], cwd=REPO,
                           capture_output=True, text=True).stdout
    assert before == after


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_the_page_runs_from_files_with_no_server(lang):
    """Every file the page loads is a relative path inside the repo."""
    html = (REPO / "docs" / "player" / "index.html").read_text(encoding="utf-8")
    css = (REPO / "docs" / "player" / "player.css").read_text(encoding="utf-8")
    refs = re.findall(r'(?:src|href)="([^"]+)"', html) + re.findall(r'url\("([^"]+)"\)', css)
    assert refs and all(not r.startswith(("/", "http")) for r in refs)
    for r in refs:
        assert (REPO / "docs" / "player" / r).resolve().is_file(), r
    data = _data(REPO / "docs" / "player")
    assert (REPO / data["runs"][lang]["log"]).is_file()
