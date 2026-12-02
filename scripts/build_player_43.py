"""Final order 43 v2 (hq, 2026-12-01; stop 1 ruled the same day): the step player for the recorded unseen run V7.

Reads the two V7 logs, the scenario file (its title), gaps.json (gap names) and rules.json (clause labels and quoted
words). Checks each log's hash chain with onyx.audit.first_break; a broken chain stops the build with its line number.
Writes docs/player/: index.html, player.css, player.js (every page word, English, from the order's list) and data.js
(the steps). Run again, it writes the same bytes (the build date is the only input that is not a file; pass --date).

Every piece of text the page shows from a source is stored as {"t": text, "p": path}; the path names where the text
sits ("<log line>:new_value/text", "rules:<id>/quote", "gaps:<id>/line"), so tests/test_player_43.py can read each
one back from its source and compare. No model is called; nothing under onyx/, runs/ or kb/ is written.

    uv run python scripts/build_player_43.py [--date YYYY-MM-DD]
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from onyx.audit import first_break  # noqa: E402  (the repo's own chain check)

OUT = REPO / "docs" / "player"
RUNS = {"en": "runs/freeze-2026-11-30-v/unseen2/V7/run1.jsonl",
        "ar": "runs/freeze-2026-11-30-v/unseen2/V7/ar/run1.jsonl"}
SCENARIO = "onyx/data/scenarios/unseen2/V7.json"
GAPS = "onyx/data/gaps.json"
RULES = "onyx/data/rules.json"

STEP_ACTIONS = ("release_event", "tool_check_failed", "propose", "grievance_expressed", "gate", "abstain")
RELEASE_CAPTIONS = {"subscriber_message": "from_customer", "system_event": "from_system",
                    "question": "to_adviser", "regulator_request": "from_regulator"}
VERDICTS = {"allow": "allowed", "hold": "held", "block": "blocked"}
STAMPS = {"allow": "sent", "hold": "held_not_sent", "block": "blocked_not_sent"}
REASON_KINDS = ("check", "quote", "obligation", "design_basis")
TOOL_ARGS = "model_response/choices/0/message/tool_calls/0/function/arguments"
TOOL_NAME = "model_response/choices/0/message/tool_calls/0/function/name"


class Stop(Exception):
    """A line the page cannot draw with the order's parts: the build stops and names it."""


# --- reading a value back by its path (the test uses the same walker on the source files) ----------------------

def walk(obj: Any, path: str) -> Any:
    for part in [p for p in path.split("/") if p]:
        if part == "#json":
            obj = json.loads(obj)
        elif isinstance(obj, list):
            obj = obj[int(part)]
        else:
            obj = obj[part]
    return obj


def as_text(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)


def resolve(ref: str, logs: dict[int, dict], rules: dict[str, dict], gaps: dict[str, dict], scenario: dict) -> str:
    """The text at a path, from the log line, rules.json, gaps.json or the scenario file it names."""
    head, _, rest = ref.partition(":")
    if head == "rules":
        rid, _, key = rest.rpartition("/")
        return as_text(rules[rid][key])
    if head == "gaps":
        gid, _, key = rest.rpartition("/")
        return as_text(gaps[gid][key])
    if head == "scenario":
        return as_text(walk(scenario, rest))
    return as_text(walk(logs[int(head)], rest))


# --- building the steps ---------------------------------------------------------------------------------------

class Builder:
    def __init__(self, lines: list[dict], rules: dict[str, dict], gaps: dict[str, dict]) -> None:
        self.lines, self.rules, self.gaps = lines, rules, gaps

    def w(self, n: int, path: str) -> dict:
        value = walk(self.lines[n - 1], path)
        if value is None:
            raise Stop(f"line {n}: nothing at {path}")
        return {"t": as_text(value), "p": f"{n}:{path}"}

    def rule_words(self, rid: str) -> dict | None:
        if rid not in self.rules:
            return None
        return {"label": {"t": self.rules[rid]["label"], "p": f"rules:{rid}/label"},
                "quote": {"t": self.rules[rid]["quote"], "p": f"rules:{rid}/quote"}}

    def reason(self, n: int, i: int, r: dict, lang: str) -> dict:
        base = f"new_value/reasons/{i}"
        kind = r.get("kind")
        if kind not in REASON_KINDS:
            raise Stop(f"line {n}: reason {i} of kind {kind!r}")
        if kind == "quote":  # the reason is itself the clause's quoted words, as the gate logged them
            out = {"label": self.w(n, f"{base}/label"), "quote": self.w(n, f"{base}/en")}
            if lang == "ar" and r.get("ar"):
                out["ar"] = self.w(n, f"{base}/ar")
            return out
        out = {"text": self.w(n, f"{base}/text")}
        if kind == "design_basis":  # a clause of a design source, not of rules.json: named as logged
            out["label"] = self.w(n, f"{base}/source")
            out["clause"] = self.w(n, f"{base}/clause")
        elif r.get("clause"):
            words = self.rule_words(r["clause"])
            if words:
                out.update(words)
        return out

    def acts(self, n: int, proposals_path: str) -> list[dict]:
        acts = []
        for i, p in enumerate(walk(self.lines[n - 1], proposals_path)):
            act = {"verb": self.w(n, f"{proposals_path}/{i}/verb"),
                   "clauses": [self.w(n, f"{proposals_path}/{i}/clause_ids/{j}") for j in range(len(p["clause_ids"]))]}
            acts.append(act)
        return acts

    def build(self, lang: str) -> list[dict]:
        steps: list[dict] = []
        incoming: dict | None = None
        boxes: list[dict] = []          # the AI's proposed messages in this turn, with the proposal they came from
        skipped = 0
        for n, line in enumerate(self.lines, start=1):
            action = line["action"]
            if action not in STEP_ACTIONS:
                skipped += 1
                continue
            nv = line.get("new_value") or {}
            step: dict[str, Any] = {"line": n, "hash": line["hash"], "skipped": skipped, "right": {}}
            skipped = 0
            right = step["right"]
            if action == "release_event":
                kind = nv.get("kind")
                if kind not in RELEASE_CAPTIONS:
                    raise Stop(f"line {n}: release kind {kind!r} has no caption on the list")
                incoming = {"from": RELEASE_CAPTIONS[kind], "w": self.w(n, "new_value/text")}
                boxes = []
                step["caption"] = RELEASE_CAPTIONS[kind]
                right["type"] = "none"
            elif action == "propose" and nv.get("proposals"):
                verbs = [p["verb"] for p in nv["proposals"]]
                step["caption"] = "ai_reply" if "draft_reply" in verbs else "ai_act"
                for i, p in enumerate(nv["proposals"]):
                    if isinstance(p.get("args"), dict) and p["args"].get("message"):
                        boxes.append({"w": self.w(n, f"new_value/proposals/{i}/args/message"), "stamp": None,
                                      "proposal": p})
                right.update(type="proposal", acts=self.acts(n, "new_value/proposals"))
            elif action == "propose":
                self.broken(n, line, step, boxes)
            elif action == "tool_check_failed":
                step["caption"] = "broke_form"
                right.update(type="broke", errors=[self.w(n, f"new_value/errors/{i}")
                                                   for i in range(len(nv["errors"]))])
            elif action == "grievance_expressed":
                step["caption"] = "complaint"
                right.update(type="complaint", reason=self.w(n, "reason"))
            elif action == "gate":
                verdict = line.get("verdict")
                if verdict not in VERDICTS:
                    raise Stop(f"line {n}: verdict {verdict!r}")
                step["caption"] = "decides"
                judged = line.get("old_value") or {}
                hit = [b for b in boxes if b["proposal"] == judged]
                if judged.get("args", {}).get("message") and len(hit) != 1:
                    raise Stop(f"line {n}: the reply judged is not one proposed in this turn")
                for b in hit:
                    b["stamp"] = STAMPS[verdict]
                right.update(type="gate", verdict=VERDICTS[verdict],
                             reasons=[self.reason(n, i, r, lang) for i, r in enumerate(nv["reasons"])],
                             acts=[{"verb": self.w(n, "old_value/verb"),
                                    "clauses": [self.w(n, f"old_value/clause_ids/{j}")
                                                for j in range(len(judged.get("clause_ids") or []))]}])
            elif action == "abstain":
                step["caption"] = "adviser_answers"
                for g in nv["gaps"]:
                    if g not in self.gaps:
                        raise Stop(f"line {n}: gap {g} not in gaps.json")
                right.update(type="abstain",
                             searched=[{"label": self.w(n, f"new_value/searched/{i}/label"),
                                        "says": self.w(n, f"new_value/searched/{i}/says")}
                                       for i in range(len(nv["searched"]))],
                             gaps=[{"id": self.w(n, f"new_value/gaps/{i}"),
                                    "name": {"t": self.gaps[g]["line"], "p": f"gaps:{g}/line"}}
                                   for i, g in enumerate(nv["gaps"])])
            if incoming is None:
                raise Stop(f"line {n}: a step before anything came in")
            step["left"] = {"incoming": incoming,
                            "boxes": [{k: v for k, v in b.items() if k != "proposal"} for b in boxes]}
            steps.append(json.loads(json.dumps(step)))  # a snapshot: later stamps do not reach back
        return steps

    def broken(self, n: int, line: dict, step: dict, boxes: list[dict]) -> None:
        """Stop 1 ruling, answer 3: a propose line with 0 proposals is drawn from its own model_response, each part
        only if read by its plain key; nothing guessed, repaired or filled in."""
        if not line.get("model_response"):
            raise Stop(f"line {n}: a propose line with no proposals and no model_response")
        try:
            verb = walk(line, TOOL_NAME)
        except (KeyError, IndexError, TypeError):
            verb = None
        try:
            args = walk(line, f"{TOOL_ARGS}/#json")
        except (KeyError, IndexError, TypeError, ValueError):
            args = None
        right = step["right"]
        right["type"] = "proposal"
        if isinstance(verb, str) and verb:
            step["caption"] = "ai_reply" if verb == "draft_reply" else "ai_act"
            act: dict[str, Any] = {"verb": self.w(n, TOOL_NAME), "clauses": []}
            if isinstance(args, dict) and isinstance(args.get("clause_ids"), list):
                act["clauses"] = [self.w(n, f"{TOOL_ARGS}/#json/clause_ids/{j}")
                                  for j in range(len(args["clause_ids"]))]
            right["acts"] = [act]
        else:
            step["caption"] = "broke_form"
            right["acts"] = []
        if isinstance(args, dict) and isinstance(args.get("message"), str) and args["message"]:
            words = self.w(n, f"{TOOL_ARGS}/#json/message")
        else:
            words = self.w(n, "model_response")
        boxes.append({"w": words, "stamp": "thrown_away", "broken": True, "proposal": None})


# --- files ----------------------------------------------------------------------------------------------------

def read_log(rel: str) -> list[dict]:
    path = REPO / rel
    broken = first_break(path)
    if broken is not None:
        raise Stop(f"{rel}: hash chain broken at line {broken}; nothing built")
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()]


def build_data(built: str) -> dict:
    scenario = json.loads((REPO / SCENARIO).read_text(encoding="utf-8"))
    rules = {r["id"]: r for r in json.loads((REPO / RULES).read_text(encoding="utf-8"))["rules"]}
    gaps = {g["id"]: g for g in json.loads((REPO / GAPS).read_text(encoding="utf-8"))["gaps"]}
    runs = {}
    for lang, rel in RUNS.items():
        lines = read_log(rel)
        steps = Builder(lines, rules, gaps).build(lang)
        runs[lang] = {"log": rel, "lines": len(lines), "lang": lang,
                      "date": {"t": lines[0]["ts"][:10], "p": "1:ts"},   # the date only, from run_start
                      "last_hash": lines[-1]["hash"],
                      "title": {"t": scenario["title_en"], "p": "scenario:title_en"},
                      "steps": steps}
    return {"built": built, "runs": runs}


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--date", default=date.today().isoformat(), help="the build date shown at the foot")
    parser.add_argument("--out", default=str(OUT))
    args = parser.parse_args(argv)
    try:
        data = build_data(args.date)
    except Stop as e:
        print(f"stop: {e}")
        return 1
    out = Path(args.out)
    write(out / "data.js", "window.PLAYER_DATA = " + json.dumps(data, ensure_ascii=False, sort_keys=True, indent=1)
          + ";\n")
    for name, text in ASSETS.items():
        write(out / name, text)
    for lang, run in data["runs"].items():
        print(f"{run['log']}: {run['lines']} lines, chain ok, {len(run['steps'])} steps")
    print(f"wrote {', '.join(sorted(['data.js', *ASSETS]))} in {out.relative_to(REPO) if out.is_relative_to(REPO) else out}")
    return 0


# --- the page's own files (words in player.js only) -----------------------------------------------------------

INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mizan: recorded test run V7</title>
<link rel="stylesheet" href="player.css">
</head>
<body>
<header class="banner">
<p class="demo" id="fixed-1"></p>
<p id="fixed-2"></p>
</header>
<main>
<div class="top">
<div class="switch" id="switch"></div>
<h1 id="title" dir="auto"></h1>
</div>
<div class="where">
<p class="skipped" id="skipped" hidden></p>
<div class="caption-row"><h2 id="caption"></h2><span class="count" id="count"></span>
<nav class="nav"><button id="back" class="plain" type="button"></button><button id="next" type="button"></button></nav></div>
<p class="proof mono" id="proof"></p>
</div>
<div class="panes">
<section class="panel pane" aria-labelledby="h-chat"><h2 id="h-chat"></h2><div id="chat"></div></section>
<section class="panel pane" aria-labelledby="h-code"><h2 id="h-code"></h2><div id="code"></div></section>
</div>
<footer class="foot" id="foot"></footer>
</main>
<script src="data.js"></script>
<script src="player.js"></script>
</body>
</html>
"""

PLAYER_CSS = """/* Final order 43 v2: the step player. Colours and fonts are the values of onyx/pages/page.css, copied; the fonts
   are the one copy in docs/site/fonts/. Sizes as order 38: 20 px body text. */
@font-face { font-family: "IBM Plex Sans"; src: url("../site/fonts/IBMPlexSans-Regular.woff2") format("woff2"); font-weight: 400; font-display: swap; }
@font-face { font-family: "IBM Plex Sans"; src: url("../site/fonts/IBMPlexSans-SemiBold.woff2") format("woff2"); font-weight: 600; font-display: swap; }
@font-face { font-family: "IBM Plex Sans"; src: url("../site/fonts/IBMPlexSans-Bold.woff2") format("woff2"); font-weight: 700; font-display: swap; }
@font-face { font-family: "IBM Plex Sans Arabic"; src: url("../site/fonts/IBMPlexSansArabic-Regular.woff2") format("woff2"); font-weight: 400; font-display: swap; }
@font-face { font-family: "IBM Plex Sans Arabic"; src: url("../site/fonts/IBMPlexSansArabic-SemiBold.woff2") format("woff2"); font-weight: 600; font-display: swap; }
@font-face { font-family: "IBM Plex Sans Arabic"; src: url("../site/fonts/IBMPlexSansArabic-Bold.woff2") format("woff2"); font-weight: 700; font-display: swap; }
@font-face { font-family: "IBM Plex Mono"; src: url("../site/fonts/IBMPlexMono-Regular.woff2") format("woff2"); font-weight: 400; font-display: swap; }
:root { color-scheme: light; --navy: #172846; --gold: #f1a716; --bg: #f8f6f4; --panel: #ffffff; --ink: #151b24;
  --muted: #5d646f; --line: #dadee5; --hold: #914f2f; --allow: #1a7f37; --block: #c62828; --bubble-in: #ffffff;
  --bubble-out: #eef1f6; }
@supports (color: oklch(0 0 0)) {
  :root { --navy: oklch(0.28 0.06 260); --gold: oklch(0.78 0.16 76); --bg: oklch(0.975 0.004 80);
    --panel: oklch(1 0 0); --ink: oklch(0.22 0.02 260); --muted: oklch(0.5 0.02 260); --line: oklch(0.9 0.01 260);
    --hold: oklch(0.5 0.1 45); --bubble-out: oklch(0.95 0.01 260); }
}
[hidden] { display: none !important; }
html { -webkit-text-size-adjust: 100%; font-size: 125%; }
body { margin: 0; background: var(--bg); color: var(--ink); line-height: 1.5; overflow-x: hidden;
  font-family: "IBM Plex Sans", "IBM Plex Sans Arabic", "Segoe UI", system-ui, -apple-system, Helvetica, Arial, sans-serif; }
[lang="ar"] { font-family: "IBM Plex Sans Arabic", "IBM Plex Sans", "Segoe UI", "Geeza Pro", "Noto Naskh Arabic",
  Tahoma, Arial, sans-serif; }
.mono { font-family: "IBM Plex Mono", Consolas, "Courier New", monospace; }
.banner { background: var(--navy); color: #ffffff; padding: 0.6rem 1rem; border-bottom: 3px solid var(--gold); }
.banner p { margin: 0.1rem auto; max-width: 1440px; overflow-wrap: anywhere; }
.banner .demo { font-weight: 600; }
main { max-width: 1440px; margin: 0.8rem auto; padding: 0 1rem; box-sizing: border-box; }
h1, h2, h3 { color: var(--navy); line-height: 1.3; }
h1 { font-size: 1.35rem; margin: 0; }
h2 { font-size: 1.1rem; margin: 0 0 0.5rem; }
.top { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem 1rem; margin-bottom: 0.5rem; }
.switch button[aria-pressed="false"] { background: var(--panel); color: var(--navy); border: 1px solid var(--line); }
.where { margin-bottom: 0.5rem; }
.caption-row { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.3rem 1rem; }
.caption-row h2 { font-size: 1.5rem; margin: 0; }
.count { color: var(--muted); font-weight: 600; }
.proof, .skipped { margin: 0.15rem 0; color: var(--muted); font-size: 0.85rem; overflow-wrap: anywhere; }
.panes { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 1rem; align-items: start; }
@media (max-width: 900px) { .panes { grid-template-columns: minmax(0, 1fr); } }
.panel { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 1rem; }
.pane { min-width: 0; }
.msg { border: 1px solid var(--line); border-radius: 6px; padding: 0.5rem 0.75rem; margin: 0 0 0.75rem;
  background: var(--bubble-out); }
.msg .who { display: block; font-size: 0.8rem; color: var(--muted); font-weight: 600; }
.said { margin: 0.2rem 0 0; white-space: pre-wrap; overflow-wrap: anywhere; font-size: 1.1rem; }
.box { border: 1px solid var(--line); border-inline-start: 4px solid var(--navy); border-radius: 6px;
  padding: 0.5rem 0.75rem; margin: 0 0 0.75rem; background: var(--bubble-in); }
.box .who { display: block; font-size: 0.8rem; color: var(--muted); font-weight: 600; }
.stamp { display: inline-block; margin-top: 0.4rem; padding: 0.1rem 0.5rem; border: 2px solid currentColor;
  border-radius: 4px; font-weight: 700; }
.stamp.sent { color: var(--allow); } .stamp.held_not_sent { color: var(--hold); }
.stamp.blocked_not_sent, .stamp.thrown_away { color: var(--block); }
.note { margin: 0.3rem 0 0; color: var(--muted); font-size: 0.85rem; }
.verdict { font-size: 2.4rem; font-weight: 700; margin: 0 0 0.5rem; line-height: 1.1; }
.verdict.allowed { color: var(--allow); } .verdict.held { color: var(--hold); } .verdict.blocked { color: var(--block); }
.lead { font-size: 1.2rem; font-weight: 600; margin: 0 0 0.6rem; color: var(--navy); }
ul.list { list-style: none; padding: 0; margin: 0 0 0.8rem; }
ul.list li { padding: 0.35rem 0; border-top: 1px solid var(--line); overflow-wrap: anywhere; }
ul.list li:first-child { border-top: 0; }
.label { font-weight: 600; color: var(--navy); }
.quote { display: block; color: var(--muted); font-style: italic; }
.sub { font-size: 0.85rem; color: var(--muted); font-weight: 600; margin: 0.6rem 0 0.2rem; }
.clamp { max-height: 9.5em; overflow: hidden; }
button.more { font-size: 0.8rem; padding: 0.1rem 0.6rem; background: var(--panel); color: var(--navy);
  border: 1px solid var(--line); }
button { font: inherit; font-weight: 600; cursor: pointer; padding: 0.45rem 0.95rem; border-radius: 6px;
  border: 1px solid var(--navy); background: var(--navy); color: #ffffff; margin-block: 0.25rem;
  margin-inline: 0 0.4rem; }
button:disabled { opacity: 0.55; cursor: not-allowed; }
button.plain { background: var(--panel); color: var(--navy); border: 1px solid var(--line); }
button:focus-visible, a:focus-visible { outline: 3px solid var(--navy); outline-offset: 2px; }
.nav { display: flex; margin-inline-start: auto; }
.nav button { font-size: 1.2rem; padding: 0.5rem 1.6rem; }
.foot { border-top: 1px solid var(--line); margin-top: 0.6rem; padding-top: 0.5rem; color: var(--muted);
  font-size: 0.85rem; overflow-wrap: anywhere; }
.foot p { margin: 0.15rem 0; }
a { color: var(--navy); }
"""

PLAYER_JS = r"""// Final order 43 v2: the step player. Every word the page adds is here, in WORDS, from the order's list (and the
// stop 1 ruling's three changes). Every other word comes from data.js, copied from the log. No network read.
"use strict";
const WORDS = {
  fixed1: "Recorded test run of an unseen scenario, drawn from the run's own log. Run on {date} on the final system. No model is called on this page.",
  fixed2: "Second unseen set: first run 2026-11-23. This is the 2026-11-29 run. The system was not changed against this scenario.",
  chat: "The chat", code: "What the code decided", wanted: "What the AI wanted to say",
  sent: "Sent", held_not_sent: "Held: not sent", blocked_not_sent: "Blocked: not sent",
  thrown_away: "Thrown away: not sent",
  thrown_note: "Taken from this log line's record of the model's reply. The code refused it before the gate.",
  allowed: "Allowed", held: "Held", blocked: "Blocked",
  en: "English run", ar: "Arabic run", step: "Step {n} of {m}", next: "Next", back: "Back", more: "show more",
  skipped: "{n} bookkeeping lines not shown", skipped1: "1 bookkeeping line not shown",
  proof: "Log line {n} of {m}, hash {h}",
  chain: "Hash chain checked when this page was built: every line follows the one before",
  proposed: "The AI proposed", cited: "Clauses the AI cited",
  abstain: "The adviser found no rule that answers this",
  broke: "The AI's reply broke the required form. The code threw it away. Nothing from it went further.",
  complaint: "The code marked this chat as a complaint",
  from_customer: "A message from the customer", from_system: "An alert from the company's own system",
  to_adviser: "A staff member asks the adviser", from_regulator: "A notice from the regulator",
  ai_reply: "The AI proposes a reply", ai_act: "The AI proposes an act", broke_form: "The AI's reply broke the form",
  complaint_cap: "The code marks a complaint", decides: "The code decides", adviser_answers: "The adviser answers",
};
const CAPTIONS = { complaint: "complaint_cap" };
const DATA = window.PLAYER_DATA;
const state = { lang: "en", i: 0 };
const $ = (id) => document.getElementById(id);
const fill = (s, v) => s.replace(/\{(\w+)\}/g, (_, k) => v[k]);

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}
// A piece of log text: drawn right to left when it is Arabic (dir=auto), marked lang=ar in the Arabic run.
function logText(tag, cls, w, run) {
  const e = el(tag, cls, w.t);
  e.dir = "auto";
  if (run.lang === "ar" && /[؀-ۿ]/.test(w.t)) e.lang = "ar";
  e.dataset.p = w.p;
  return e;
}
// A long text is cut only by "show more", which shows the rest.
function clampable(node) {
  const wrap = el("div");
  wrap.appendChild(node);
  node.classList.add("clamp");
  const more = el("button", "more", WORDS.more);
  more.type = "button";
  more.hidden = true;
  more.addEventListener("click", () => { node.classList.remove("clamp"); more.hidden = true; });
  wrap.appendChild(more);
  requestAnimationFrame(() => { if (node.scrollHeight > node.clientHeight + 2) more.hidden = false; else node.classList.remove("clamp"); });
  return wrap;
}

function drawChat(step, run) {
  const box = $("chat");
  box.replaceChildren();
  const inc = step.left.incoming;
  const m = el("div", "msg");
  m.appendChild(el("span", "who", WORDS[inc.from]));
  m.appendChild(clampable(logText("p", "said", inc.w, run)));
  box.appendChild(m);
  for (const b of step.left.boxes) {
    const d = el("div", "box");
    d.appendChild(el("span", "who", WORDS.wanted));
    d.appendChild(clampable(logText("p", "said", b.w, run)));
    if (b.stamp) d.appendChild(el("span", "stamp " + b.stamp, WORDS[b.stamp]));
    if (b.broken) d.appendChild(el("p", "note", WORDS.thrown_note));
    box.appendChild(d);
  }
}

function drawActs(box, acts, run) {
  for (const a of acts) {
    box.appendChild(el("p", "sub", WORDS.proposed));
    box.appendChild(logText("p", "label mono", a.verb, run));
    if (a.clauses.length) {
      box.appendChild(el("p", "sub", WORDS.cited));
      const ul = el("ul", "list");
      for (const c of a.clauses) { const li = el("li"); li.appendChild(logText("span", "mono", c, run)); ul.appendChild(li); }
      box.appendChild(ul);
    }
  }
}

function drawCode(step, run) {
  const box = $("code");
  box.replaceChildren();
  const r = step.right;
  if (r.type === "gate") {
    box.appendChild(el("p", "verdict " + r.verdict, WORDS[r.verdict]));
    const ul = el("ul", "list");
    for (const x of r.reasons) {
      const li = el("li");
      if (x.text) li.appendChild(logText("span", "", x.text, run));
      if (x.label) { if (x.text) li.appendChild(document.createElement("br")); li.appendChild(logText("span", "label", x.label, run));
        if (x.clause) { li.appendChild(document.createTextNode(" ")); li.appendChild(logText("span", "label", x.clause, run)); } }
      if (x.quote) li.appendChild(logText("span", "quote", x.quote, run));
      if (x.ar) li.appendChild(logText("span", "quote", x.ar, run));
      ul.appendChild(li);
    }
    box.appendChild(ul);
    drawActs(box, r.acts, run);
  } else if (r.type === "proposal") {
    drawActs(box, r.acts, run);
  } else if (r.type === "broke") {
    box.appendChild(el("p", "lead", WORDS.broke));
    const ul = el("ul", "list");
    for (const e of r.errors) { const li = el("li"); li.appendChild(logText("span", "mono", e, run)); ul.appendChild(li); }
    box.appendChild(ul);
  } else if (r.type === "complaint") {
    box.appendChild(el("p", "lead", WORDS.complaint));
    box.appendChild(logText("p", "", r.reason, run));
  } else if (r.type === "abstain") {
    box.appendChild(el("p", "lead", WORDS.abstain));
    const ul = el("ul", "list");
    for (const s of r.searched) {
      const li = el("li");
      li.appendChild(logText("span", "label", s.label, run));
      li.appendChild(logText("span", "quote", s.says, run));
      ul.appendChild(li);
    }
    box.appendChild(ul);
    const gl = el("ul", "list");
    for (const g of r.gaps) {
      const li = el("li");
      li.appendChild(logText("span", "label mono", g.id, run));
      li.appendChild(logText("span", "quote", g.name, run));
      gl.appendChild(li);
    }
    box.appendChild(gl);
  }
}

function draw() {
  const run = DATA.runs[state.lang];
  const step = run.steps[state.i];
  const m = run.steps.length;
  $("fixed-1").textContent = fill(WORDS.fixed1, { date: run.date.t });
  $("fixed-2").textContent = WORDS.fixed2;
  $("title").textContent = run.title.t;
  for (const b of document.querySelectorAll("#switch button")) b.setAttribute("aria-pressed", String(b.dataset.lang === state.lang));
  const sk = $("skipped");
  sk.replaceChildren();
  if (step.skipped > 0) {
    const a = el("a", "", step.skipped === 1 ? WORDS.skipped1 : fill(WORDS.skipped, { n: step.skipped }));
    a.href = "../../" + run.log;
    sk.appendChild(a);
    sk.hidden = false;
  } else sk.hidden = true;
  $("caption").textContent = WORDS[CAPTIONS[step.caption] || step.caption];
  $("count").textContent = fill(WORDS.step, { n: state.i + 1, m });
  $("proof").textContent = fill(WORDS.proof, { n: step.line, m: run.lines, h: step.hash.slice(0, 12) });
  drawChat(step, run);
  drawCode(step, run);
  $("back").disabled = state.i === 0;
  $("next").disabled = state.i === m - 1;
  const foot = $("foot");
  foot.replaceChildren();
  const p1 = el("p", "mono");
  const a = el("a", "", run.log);
  a.href = "../../" + run.log;
  p1.appendChild(a);
  foot.appendChild(p1);
  foot.appendChild(el("p", "mono", fill(WORDS.proof, { n: run.lines, m: run.lines, h: run.last_hash.slice(0, 12) })));
  foot.appendChild(el("p", "", WORDS.chain));
  foot.appendChild(el("p", "mono", DATA.built));
}

function go(d) {
  const m = DATA.runs[state.lang].steps.length;
  const i = Math.min(m - 1, Math.max(0, state.i + d));
  if (i !== state.i) { state.i = i; draw(); window.scrollTo(0, 0); }
}

function init() {
  $("h-chat").textContent = WORDS.chat;
  $("h-code").textContent = WORDS.code;
  $("next").textContent = WORDS.next;
  $("back").textContent = WORDS.back;
  for (const lang of ["en", "ar"]) {
    const b = el("button", "", WORDS[lang]);
    b.type = "button";
    b.dataset.lang = lang;
    b.addEventListener("click", () => { state.lang = lang; state.i = 0; draw(); });
    $("switch").appendChild(b);
  }
  $("next").addEventListener("click", () => go(1));
  $("back").addEventListener("click", () => go(-1));
  document.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight") go(1);
    else if (e.key === "ArrowLeft") go(-1);
  });
  draw();
}
init();
"""

ASSETS = {"index.html": INDEX_HTML, "player.css": PLAYER_CSS, "player.js": PLAYER_JS}

if __name__ == "__main__":
    raise SystemExit(main())
