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
        "{n} bookkeeping lines not shown", "Proof: log line {n} of {m}, fingerprint {h}", "The AI proposed",
        "Clauses the AI cited", "The adviser found no rule that answers this",
        "The AI's reply broke the required form. The code threw it away. Nothing from it went further.",
        "The code marked this chat as a complaint", "A message from the customer",
        "An alert from the company's own system", "A staff member asks the adviser", "A notice from the regulator",
        "The AI proposes a reply", "The AI proposes an act", "The AI's reply broke the form",
        "The code marks a complaint", "The code decides", "The adviser answers",
        # stop 1 ruling, 2026-12-01: three added
        "Thrown away: not sent",
        "Taken from this log line's record of the model's reply. The code refused it before the gate.",
        "1 bookkeeping line not shown",
        # order 43b, 2026-12-01: the story in parts, the plain layer, the proof box
        "One story, {m} parts. Everything on this page happens to the same customer.",
        "The customer writes", "The company's own system sends an alert", "A staff member asks the adviser",
        "The regulator writes", "Part {n}: {name}", "Part {p} of {q}",
        "How to read this page: on the left, what happened. On the right, what the code decided and why. The AI proposes. The code decides.",
        "The code checked this and let it through.", "The code stopped this. A person must decide.",
        "The code refused this. It was not sent.", "Why",
        "This chat is a complaint. The rules do not allow an AI to handle a complaint conversation. A person must take over.",
        "The reply named an amount of money that is not a listed price and not an amount on the customer's account.",
        "This reply is addressed to the regulator, not to the customer. A person must approve it before it goes.",
        "Noting a gap in the law changes nothing for the customer. No rule stops it.",
        "What the company must do next", "Design basis: a foreign framework, not UAE law",
        "Show the full record", "Hide the full record", "The AI wants to:", "send this reply",
        "note a gap in the law", "Proof that this run is real",
        "Every step of the run was written to a log file as it happened. Each line carries a fingerprint (a hash) made from that line and the line before it. If a line were changed, added or removed later, the fingerprints would stop matching. This page checked all of them when it was built, and they match. That shows the log was not altered. It does not show the date; the date comes from the repository's history.",
        "The log file:", "Lines in the log:", "Page built on:",
        # order 43b, amendment 1
        "This is a test. The customer's message, the company's alert, the staff member's question and the regulator's notice were written ahead of time and are played by the test script. Only the AI's replies and the code's decisions were made during the run. Mizan is not connected to a real fraud system here.",
        "The recording stops at the code's decision. In the live app the customer is then told that a person will take over. That is shown live, not on this page."}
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


# --- Final order 43b (hq, 2026-12-01): the player explains itself --------------------------------------------------

PART_KINDS = {"subscriber_message": "part_customer", "system_event": "part_system", "question": "part_adviser",
              "regulator_request": "part_regulator"}


def _expected_why(line: dict) -> list[str]:
    """Order 43b step 3.2: the plain sentences a gate line's own fields call for, in the order's order."""
    reasons = line["new_value"]["reasons"]
    checks = [r for r in reasons if r["kind"] == "check"]
    out = []
    if any(r.get("gate") == "complaint_gate" and r.get("clause") == "cpr-26-7-2" for r in checks):
        out.append("why_complaint")
    if any(r.get("gate") == "message_gate" and r.get("clause") == "cpr-5-3" for r in checks):
        out.append("why_money")
    if line["verdict"] == "hold" and any(r.get("gate") == "recipient_gate" for r in checks):
        out.append("why_regulator")
    if line["verdict"] == "allow" and len(reasons) == 1 and reasons[0]["kind"] == "check" \
            and reasons[0].get("gate") == "base":
        out.append("why_gap")
    return out


def test_every_gate_step_has_the_plain_sentences_its_fields_call_for(tmp_path):
    _build(tmp_path)
    seen = 0
    for lang, run in _data(tmp_path)["runs"].items():
        lines = _log(run["log"])
        for step in run["steps"]:
            if step["right"]["type"] != "gate":
                continue
            line = lines[step["line"] - 1]
            want = _expected_why(line)
            assert want, (lang, step["line"])
            plain = step["right"]["plain"]
            assert [w["s"] for w in plain["why"]] == want, (lang, step["line"])
            assert plain["line"] == {"allow": "verdict_allow", "hold": "verdict_hold", "block": "verdict_block"}[
                line["verdict"]]
            obligations = [r["text"] for r in line["new_value"]["reasons"] if r["kind"] == "obligation"]
            assert [w["t"] for w in plain["must"]] == obligations
            design = [(r["source"], r["text"]) for r in line["new_value"]["reasons"] if r["kind"] == "design_basis"]
            assert [(d["source"]["t"], d["text"]["t"]) for d in plain["design"]] == design
            seen += 1
    assert seen == 10, seen


def test_a_plain_sentence_carries_its_clause_from_the_logs_quote_reason(tmp_path):
    _build(tmp_path)
    for lang, run in _data(tmp_path)["runs"].items():
        lines = _log(run["log"])
        for step in run["steps"]:
            if step["right"]["type"] != "gate":
                continue
            reasons = lines[step["line"] - 1]["new_value"]["reasons"]
            for w in step["right"]["plain"]["why"]:
                clause = {"why_complaint": "cpr-26-7-2", "why_money": "cpr-5-3"}.get(w["s"])
                if clause is None:
                    assert "label" not in w and "quote" not in w
                    continue
                quotes = [i for i, r in enumerate(reasons) if r["kind"] == "quote" and r.get("clause") == clause]
                if quotes:   # the log's own quote reason for that clause
                    assert w["quote"]["p"] == f"{step['line']}:new_value/reasons/{quotes[0]}/en"
                else:        # none in the log (cpr-5-3): the clause's words in rules.json, as the page showed them
                    assert w["quote"]["p"] == f"rules:{clause}/quote"


def test_the_propose_step_says_what_the_ai_wants_in_plain_words(tmp_path):
    _build(tmp_path)
    for run in _data(tmp_path)["runs"].values():
        for step in run["steps"]:
            if step["right"]["type"] == "proposal":
                for act in step["right"]["acts"]:
                    assert act["plain"] == {"draft_reply": "verb_reply", "flag_gap": "verb_gap"}.get(act["verb"]["t"])


def test_the_full_record_still_holds_every_reason_and_act_of_the_line(tmp_path):
    _build(tmp_path)
    for lang, run in _data(tmp_path)["runs"].items():
        lines = _log(run["log"])
        for step in run["steps"]:
            r, n = step["right"], step["line"]
            line = lines[n - 1]
            if r["type"] == "gate":
                reasons = line["new_value"]["reasons"]
                assert len(r["reasons"]) == len(reasons)
                for i, (shown, logged) in enumerate(zip(r["reasons"], reasons)):
                    main = shown.get("text") or shown.get("quote")
                    key = "en" if logged["kind"] == "quote" else "text"
                    assert main["p"] == f"{n}:new_value/reasons/{i}/{key}" and main["t"] == logged[key]
                assert r["acts"][0]["verb"]["t"] == line["old_value"]["verb"]
                assert [c["t"] for c in r["acts"][0]["clauses"]] == line["old_value"].get("clause_ids", [])
            elif r["type"] == "proposal" and line["new_value"]["proposals"]:
                assert [a["verb"]["t"] for a in r["acts"]] == [p["verb"] for p in line["new_value"]["proposals"]]


def test_no_clause_quote_appears_twice_in_one_step(tmp_path):
    """Order 43b: in the plain layer and in the full record, each clause's quoted words show once per step."""
    _build(tmp_path)
    for run in _data(tmp_path)["runs"].values():
        for step in run["steps"]:
            r = step["right"]
            if r["type"] != "gate":
                continue
            record = [x["quote"]["t"] for x in r["reasons"] if "quote" in x]
            plain = [w["quote"]["t"] for w in r["plain"]["why"] if "quote" in w]
            assert len(record) == len(set(record)), step["line"]
            assert len(plain) == len(set(plain)), step["line"]


def test_the_parts_are_the_release_events(tmp_path):
    _build(tmp_path)
    for lang, run in _data(tmp_path)["runs"].items():
        lines = _log(run["log"])
        releases = [(i, l["new_value"]["kind"]) for i, l in enumerate(lines, start=1) if l["action"] == "release_event"]
        assert len(run["parts"]) == len(releases) == 4
        assert [p["name"] for p in run["parts"]] == [PART_KINDS[k] for _, k in releases]
        for p, (line_no, _) in zip(run["parts"], releases):
            assert run["steps"][p["first"]]["line"] == line_no
        current = 0
        for i, step in enumerate(run["steps"]):
            if lines[step["line"] - 1]["action"] == "release_event":
                current += 1
            assert step["part"] == current, (lang, step["line"])


def test_the_proof_box_says_the_orders_words():
    js = (REPO / "docs" / "player" / "player.js").read_text(encoding="utf-8")
    assert ('"Every step of the run was written to a log file as it happened. Each line carries a fingerprint (a hash) '
            'made from that line and the line before it. If a line were changed, added or removed later, the '
            'fingerprints would stop matching. This page checked all of them when it was built, and they match. '
            'That shows the log was not altered. It does not show the date; the date comes from the repository\'s '
            'history."') in js
    assert '"Proof that this run is real"' in js
    assert "Hash chain checked when this page was built" not in js


AMEND_TEST = ("This is a test. The customer's message, the company's alert, the staff member's question and the "
              "regulator's notice were written ahead of time and are played by the test script. Only the AI's replies "
              "and the code's decisions were made during the run. Mizan is not connected to a real fraud system here.")
AMEND_LIVE = ("The recording stops at the code's decision. In the live app the customer is then told that a person will "
              "take over. That is shown live, not on this page.")


def test_amendment_1_lines_are_its_words():
    js = (REPO / "docs" / "player" / "player.js").read_text(encoding="utf-8")
    assert f'"{AMEND_TEST}"' in js and f'"{AMEND_LIVE}"' in js


def test_the_live_app_line_shows_only_with_the_complaint_sentence(tmp_path):
    """Amendment 1, line 2: on a gate step that shows the complaint sentence, and on no other."""
    _build(tmp_path)
    for run in _data(tmp_path)["runs"].values():
        for step in run["steps"]:
            if step["right"]["type"] == "gate":
                plain = step["right"]["plain"]
                assert plain["live"] == ("why_complaint" in [w["s"] for w in plain["why"]]), step["line"]
