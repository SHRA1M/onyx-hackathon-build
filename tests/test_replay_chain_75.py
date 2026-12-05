"""Final order 75: each replay step tells what happened, line by line (final order 76: four fixes, at the end). Read from the built page,
docs/replay/served/index.html, against the run logs it was built from; no browser, no model call.
Each test prints what it counted. SYNTHETIC operator, subscribers and numbers."""

from __future__ import annotations

import json
import re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

from onyx import gate, kb, modeldown, replay_viewer, runs

PAGE = (kb.REPO / "docs" / "replay" / "served" / "index.html").read_text(encoding="utf-8")
BEFORE = {"steps": 62, "quotes": 600, "source links": 738}  # order 74's page (5be5889)
WORD = {gate.ALLOW: "Allowed", gate.HOLD: "Held for a staff member", gate.BLOCK: "Blocked",
        gate.INSUFFICIENT: "Not enough evidence"}
# the order's own fixed sentences (sections A and B); "records" in the hold line is a word, not the gate's name
FIXED = ("This run's log records no approval.",)


class _Text(HTMLParser):
    """The text of one chain, the message bubble left out (a logged message keeps its own words)."""

    def __init__(self) -> None:
        super().__init__()
        self.depth, self.skip, self.out = 0, 0, []

    def handle_starttag(self, tag, attrs):
        if tag == "div":
            self.depth += 1
            if self.skip or "chat said" in (dict(attrs).get("class") or ""):
                self.skip += 1

    def handle_endtag(self, tag):
        if tag == "div":
            self.depth -= 1
            if self.skip:
                self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def _text(html: str) -> str:
    p = _Text()
    p.feed(html)
    return " ".join("".join(p.out).split())


def _runs() -> list[tuple[str, str, str]]:
    """(sid, lang, html of the run block) for the six stories."""
    return re.findall(r'<div class="run" data-sid="([^"]+)" data-lang="([^"]+)" data-run="[^"]+">(.*?)'
                      r'(?=<div class="run" |<details class="about">)', PAGE, re.S)


def _log(sid: str, lang: str) -> dict[int, list[dict]]:
    if sid.startswith("model-down"):
        events = modeldown.replay_events(replay_viewer.WHATIF_RUN, replay_viewer.MODELDOWN_AT)
    else:
        events = runs._events(replay_viewer.source(sid, lang))
    return replay_viewer._steps(events)


def _chains() -> list[tuple[str, str, int, str]]:
    out = []
    for sid, lang, block in _runs():
        for n, step in re.findall(r'<article class="step" data-n="(\d+)".*?>(.*?)</article>', block, re.S):
            m = re.search(r'<ol class="chain">(.*?)</ol>', step, re.S)
            out.append((sid, lang, int(n), m.group(1) if m else ""))
    return out


def test_1_every_step_has_a_chain_of_seven_lines_or_fewer():
    chains = _chains()
    sizes = {}
    for sid, lang, n, chain in chains:
        lines = re.findall(r'<li class="chain-line', chain)
        sizes[len(lines)] = sizes.get(len(lines), 0) + 1
        assert lines, (sid, lang, n)
        assert len(lines) <= 7, (sid, lang, n, len(lines))
    print(f"steps with a chain: {len(chains)} (in {len(_runs())} runs); lines per chain: {dict(sorted(sizes.items()))}")
    assert len(chains) == BEFORE["steps"]  # 5 stories x 2 languages, and model-down's one run


def test_1_each_chain_has_its_heading_and_starts_with_the_step_sentence():
    for sid, lang, block in _runs():
        for n, total, step in re.findall(r'<article class="step" data-n="(\d+)" data-total="(\d+)">(.*?)</article>',
                                         block, re.S):
            assert f'<h3 class="chain-head">Step {n} of {total}: what happened</h3>' in step, (sid, lang, n)
            first = re.search(r'<li class="chain-line chain-start">(.*?)</li>', step, re.S).group(1)
            plain = unescape(re.search(r'<p class="plain-step">(.*?)</p>', first, re.S).group(1))
            plain = re.sub(r"<[^>]+>", "", plain)
            assert plain.startswith("1. ") and not re.match(r"1\. \d+\.", plain), (sid, n, plain)
            assert '<div class="chat said"' in first


def test_1_every_gate_event_has_its_verdict_in_a_chain_line():
    events = lines = 0
    for sid, lang, n, chain in _chains():
        logged = [e["verdict"] for e in _log(sid, lang)[n] if e["action"] == "gate"]
        shown = re.findall(r'<li class="chain-line chain-gate" data-verdict="([^"]+)" data-count="(\d+)">'
                           r'<span class="num">\d+\.</span> [^<]+: <span class="answer [\w-]+">([^<]+)</span>',
                           chain)
        expanded = [v for v, k, _ in shown for _ in range(int(k))]
        groups = [f"{v} x{k}" for v, k, _ in shown if int(k) > 1]
        print(f"{sid} {lang} step {n}: gate events {logged}; chain gate lines {[v for v, _, _ in shown]}"
              + (f"; groups {groups}" if groups else ""))
        assert expanded == logged, (sid, lang, n)
        assert all(word == WORD[v] for v, _, word in shown), (sid, lang, n)
        events, lines = events + len(logged), lines + len(shown)
    print(f"gate events: {events}, chain gate lines after grouping: {lines}")
    assert events == 87 and lines < events  # order 74 showed 87 decisions; some now group


def _code_names() -> set[str]:
    mandates = json.loads((kb.REPO / "onyx" / "data" / "mandates.json").read_text(encoding="utf-8"))
    verbs = {v["verb"] for agent in mandates["agents"].values() for v in agent["verbs"]}
    source = (kb.REPO / "onyx" / "gate.py").read_text(encoding="utf-8")
    gates = set(re.findall(r'"([a-z_]+_gate)"', source)) | {"deny_by_default", "base", "records"}
    return verbs | gates


def test_1_no_code_name_of_an_act_or_a_gate_in_any_chain():
    names = _code_names()
    print(f"code names checked ({len(names)}): {sorted(names)}")
    words = {w for w in names if "_" not in w}  # base, records, route, cite: also plain English words
    print(f"plain-word names, not checked in line 1 (order 74's step sentence, kept word for word): {sorted(words)}")
    for sid, lang, n, chain in _chains():
        text = _text(chain)
        for fixed in FIXED:
            text = text.replace(fixed, "")
        start = _text(re.search(r'<li class="chain-line chain-start">.*?</li>', chain, re.S).group(0))
        rest = text.replace(start, "", 1)
        found = [w for w in names if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", rest)]
        found += [w for w in names - words if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", start)]
        assert not found, (sid, lang, n, found, text)
        assert "Mizan's decision:" not in chain and "INSUFFICIENT" not in text and "VERIFIED" not in text


def test_1_counts_equal_order_74s_page():
    now = {"steps": PAGE.count('<article class="step"'), "quotes": PAGE.count("<q "),
           "source links": PAGE.count('class="src"')}
    print(f"order 74: {BEFORE}\nnow: {now}")
    assert now == BEFORE


def test_1_the_decision_row_is_gone_from_view():
    assert "Mizan's decision:" not in PAGE and 'class="decisions"' not in PAGE and 'class="d-label"' not in PAGE
    shown = [s for s in replay_viewer.DECIDED.values() if s in unescape(PAGE)]
    print(f"order 74's four decision sentences still on the served page: {shown}")
    assert not shown


def test_1_held_and_blocked_lines_carry_a_plain_reason_from_the_table():
    table = {plain for _, _, plain in replay_viewer.CHAIN_REASONS}
    used = {}
    for sid, lang, n, chain in _chains():
        for verdict, body in re.findall(r'data-verdict="([^"]+)" data-count="\d+">(.*?)</li>', chain, re.S):
            reason = unescape(re.sub(r"<[^>]+>", "", body)).split(f"{WORD[verdict]}. ", 1)[1]
            reason = re.sub(r" \(\d+ times\)\.$", ".", reason)
            if verdict in (gate.HOLD, gate.BLOCK):
                assert reason in table, (sid, lang, n, reason)
                used.setdefault(reason, []).append(f"{sid}-{n} {lang}")
            else:
                assert reason == replay_viewer.FIXED_REASONS[verdict], (sid, lang, n, reason)
    for reason, where in used.items():
        print(f"{reason} <- {where}")
    assert set(used) == table  # every reason in the table is used


def test_1_the_reasons_table_keeps_the_rules():
    names = _code_names()
    logged_texts = {r["text"] for sid in ("S1", "S2", "S3", "S4", "S5") for lang in runs.LANGS
                    for steps in [_log(sid, lang)] for evs in steps.values() for e in evs if e["action"] == "gate"
                    for r in e["new_value"].get("reasons", []) if r.get("kind") == "check"}
    logged_texts |= {r["text"] for evs in _log("model-down-S2", "en").values() for e in evs if e["action"] == "gate"
                     for r in e["new_value"].get("reasons", []) if r.get("kind") == "check"}
    for gate_name, part, plain in replay_viewer.CHAIN_REASONS:
        logged = [x for x in logged_texts if part in x]
        assert logged, part
        words = plain.split()
        print(f"{len(words):2} words: {plain}")
        assert len(words) <= 18, plain
        assert gate_name in names and not any(re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", plain) for w in names)
        label = re.search(r"\(([^()]*(?:\([^()]*\))?[^()]*)\)\.$", plain)
        if label:  # the clause the logged reason names, as rules.json labels it
            number = label.group(1).rsplit(" ", 1)[-1]
            assert all(f"({number}" in x or f" {number} " in x or f"; {number}" in x for x in logged), (plain, logged)


# ---- final order 76: a closing line for a stop, the act's name on a gate line, the heading folded, two reasons reworded


def _lines(chain: str) -> list[str]:
    return [" ".join(unescape(re.sub(r"<[^>]+>", "", re.sub(r'<div class="chat said".*', "", li, flags=re.S))).split())
            for li in re.findall(r'<li class="chain-line[^"]*"[^>]*>(.*?)</li>', chain, re.S)]


def _chain(sid: str, lang: str, n: int) -> list[str]:
    return next(_lines(c) for s, l, k, c in _chains() if (s, l, k) == (sid, lang, n))


def _steps_html() -> list[tuple[str, str, int, str]]:
    return [(sid, lang, int(n), step) for sid, lang, block in _runs()
            for n, step in re.findall(r'<article class="step" data-n="(\d+)".*?>(.*?)</article>', block, re.S)]


def test_76_s2_step3_gate_lines_name_their_act():
    en, ar = _chain("S2", "en", 3), _chain("S2", "ar", 3)
    print("\n".join(["S2 step 3 en:", *en, "S2 step 3 ar:", *ar]))
    assert en[3:] == ["4. Change or cancel a service: Blocked. No personal notice and warning has been given to the "
                      "customer yet (CPR 22.1.1).",
                      "5. Send a reply: Blocked. This is a complaint, and an AI may not handle a complaint (CPR 26.7.2).",
                      "6. A staff member got the case."]
    assert ar[3:] == ["4. Mizan's gate: Blocked. This is a complaint, and an AI may not handle a complaint (CPR 26.7.2).",
                      "5. A staff member got the case."]  # one act: Mizan's gate stays


def test_76_a_gate_line_names_its_act_when_the_step_has_more_than_one():
    named = kept = 0
    for sid, lang, n, chain in _chains():
        verbs = [(e.get("old_value") or {}).get("verb") or e["entity_id"]
                 for e in _log(sid, lang)[n] if e["action"] == "gate"]
        leads = re.findall(r'<li class="chain-line chain-gate"[^>]*><span class="num">\d+\.</span> ([^<]+): <span', chain)
        if len(set(verbs)) > 1:
            want = []
            for v in verbs:
                name = replay_viewer.CHAIN_ACTS[v]
                want.append(name[0].upper() + name[1:])
            assert set(leads) == set(want) and "Mizan's gate" not in leads, (sid, lang, n, leads, want)
            named += 1
        else:
            assert all(lead == "Mizan's gate" for lead in leads), (sid, lang, n, leads)
            kept += 1
    print(f"steps whose gate lines name their act: {named}; steps that keep Mizan's gate: {kept}")
    assert named and kept


def test_76_a_stop_with_no_hand_over_closes_with_it_did_not_go_ahead():
    closed, nothing = [], []
    for sid, lang, n, chain in _chains():
        lines, gates = _lines(chain), [e for e in _log(sid, lang)[n] if e["action"] == "gate"]
        handover = any(replay_viewer._is_handover(g) for g in gates)
        hold = any(g["verdict"] == gate.HOLD for g in gates)
        if gates and not handover and not hold and gates[-1]["verdict"] in (gate.BLOCK, gate.INSUFFICIENT):
            assert lines[-1].endswith(". It did not go ahead."), (sid, lang, n, lines)
            closed.append(f"{sid}-{n} {lang}")
        else:
            assert not lines[-1].endswith("It did not go ahead."), (sid, lang, n, lines)
        if not gates:
            nothing.append(f"{sid}-{n} {lang}")
            assert not re.search(r"got the case|It waits|It went ahead|did not go ahead", lines[-1]), (sid, lang, n)
    print(f"closed with 'It did not go ahead.': {closed}\nnothing decided, no closing line: {nothing}")
    assert {"S3-3 en", "S3-3 ar", "S5-6 en", "S5-6 ar", "S5-3 ar", "S4-2 ar"} <= set(closed)
    assert "S4-3 ar" in nothing


def test_76_the_handed_heading_is_folded_where_the_chain_ends_with_the_hand_over():
    assert PAGE.count("Handed to staff member") == 2  # the same two as order 75: nothing deleted
    folded = 0
    for sid, lang, n, step in _steps_html():
        chain = re.search(r'<ol class="chain">(.*?)</ol>', step, re.S).group(1)
        view, fold = step.split('<div class="folds">', 1)
        if _lines(chain)[-1].endswith("A staff member got the case."):
            assert "Handed to staff member" not in view, (sid, lang, n)
            first = fold.split('<details class="fold gates-off', 1)[0].lstrip()
            assert first.startswith('<details class="fold reasons">') and "Handed to staff member" in first, (sid, lang, n)
            assert "<q " in first.split("Handed to staff member", 1)[1], (sid, lang, n)  # with its law quotes
            folded += 1
            print(f"{sid} step {n} {lang}: heading in the first fold, with its law quotes")
    assert folded == 2


def test_76_two_reasons_reworded():
    table = [plain for _, _, plain in replay_viewer.CHAIN_REASONS]
    assert "No exception applies, so nothing may be charged without the customer's clear order (CPR 4.3)." in table
    assert "The deadline the AI wrote is not in the form of a checked rule." in table
    assert not any(t.startswith(("None of the exceptions", "The deadline given")) for t in table)
    assert "None of the exceptions" not in PAGE and "The deadline given" not in PAGE
    assert sum("personal notice" in t for t in table) == 1
