"""Final order 76, done means 2 (order 75's script, rebuilt): the table for hq and Iyas. For every step of the six stories, both languages, each
chain line and beside it the log line it came from; then the reasons table alone. Built with replay_viewer.chain,
the function the page uses, and checked line by line against the built page docs/replay/served/index.html.
usage: uv run python docs/report-back/order76/chain_lines_76.py   (writes chain-lines.md beside this file)
No model call. SYNTHETIC operator, subscribers and numbers."""

from __future__ import annotations

import re
import sys
from html import unescape
from pathlib import Path

from onyx import data, modeldown, replay_page, replay_viewer as rv, runs

HERE = Path(__file__).resolve().parent
PAGE = (rv.kb.REPO / "docs" / "replay" / "served" / "index.html").read_text(encoding="utf-8")


def page_lines(sid: str, lang: str, n: int) -> list[str]:
    block = PAGE.split(f'<div class="run" data-sid="{sid}" data-lang="{lang}"', 1)[1]
    step = re.search(rf'<article class="step" data-n="{n}".*?</article>', block, re.S).group(0)
    chain = re.search(r'<ol class="chain">(.*?)</ol>', step, re.S).group(1)
    out = []
    for li in re.findall(r'<li class="chain-line[^"]*"[^>]*>(.*?)</li>', chain, re.S):
        li = re.sub(r'<div class="chat said".*', "", li, flags=re.S)  # line 1: the sentence, not the bubble
        li = re.sub(r'<p class="written">.*?</p>', "", li, flags=re.S)
        out.append(" ".join(unescape(re.sub(r"<[^>]+>", "", li)).split()))
    return out


def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def main() -> int:
    stories = []
    for sid in replay_page.SCENARIOS:
        scenario = data.load_scenario(sid)
        for lang in runs.LANGS:
            path = rv.source(sid, lang)
            stories.append((sid, lang, rv._rel(path), scenario, rv._steps(runs._events(path)), {}))
    events = modeldown.replay_events(rv.WHATIF_RUN, rv.MODELDOWN_AT)
    down = next(e for e in events if e["action"] == "model_unavailable")
    extra = {rv.MODELDOWN_AT: (f" Here the AI call fails after {down['new_value']['attempts']} tries, and {rv.CODE} "
                               "writes a hand-over to a staff member instead.")}
    stories.append(("model-down-S2", "en", f"{rv._rel(rv.WHATIF_RUN)} (replayed, the call at step 3 fails)",
                    data.load_scenario("S2"), rv._steps(events), extra))

    out = ["# Order 76: every chain line beside the log line it came from", "",
           "Built by `docs/report-back/order76/chain_lines_76.py` with `replay_viewer.chain` (the page's own function) "
           "and checked line by line against the built page. Made-up operator, customers and numbers. The model-down "
           "story has one run (English); its Arabic button shows the same run.", ""]
    used: dict[str, tuple[str, list[str]]] = {}
    mismatches = lines = 0
    for sid, lang, run, scenario, steps, more in stories:
        out += [f"## {sid}, {'English' if lang == 'en' else 'Arabic'}", "", f"Run: `{run}`", ""]
        total = len(scenario["steps"])
        for n in sorted(k for k in steps if k):
            sender = next(s["from"] for s in scenario["steps"] if s["n"] == n)
            plain = rv.STEP_LINES[("S2" if sid.startswith("model-down") else sid, n)] + more.get(n, "")
            items = rv.chain(steps[n], sender, plain, f"{sid} step {n} {lang}")
            shown = page_lines(sid, lang, n)
            out += [f"### Step {n} of {total}", "", "| # | Chain line | From the log |", "|---|---|---|"]
            for i, it in enumerate(items, 1):
                want = f"{i}. {it['text']}"
                same = i <= len(shown) and shown[i - 1] == want
                mismatches += not same
                lines += 1
                out.append(f"| {i} | {cell(it['text'])}{'' if same else ' **(page differs)**'} | {cell(it['source'])} |")
                if it["kind"] == "gate" and it["verdict"] in (rv.gate.HOLD, rv.gate.BLOCK):
                    logged = it["source"].split("reason used: ", 1)[1]
                    used.setdefault(it["reason"], (logged, []))[1].append(f"{sid}-{n} {lang}")
            mismatches += len(shown) != len(items)
            out.append("")
    out += ["## The reasons table alone", "",
            "Allowed: the fixed reason \"The checks passed.\" Not enough evidence: the fixed reason \"No checked law was "
            "quoted word for word.\" Held or Blocked: one plain reason per logged `check` reason, below.", "",
            "| Logged reason (gate, kind, text) | Plain reason in the chain | Steps that use it |", "|---|---|---|"]
    for name, part, plain in rv.CHAIN_REASONS:
        logged, where = used.get(plain, (f"[{name}|check] ...{part}...", []))
        out.append(f"| {cell(logged)} | {cell(plain)} | {', '.join(where) or 'none'} |")
    (HERE / "chain-lines.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print(f"stories: {len(stories)} runs, chain lines: {lines}, lines that differ from the page: {mismatches}, "
          f"reasons: {len(rv.CHAIN_REASONS)}, used: {len(used)}")
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
