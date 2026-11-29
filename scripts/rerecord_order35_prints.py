"""Final order 35a, Build 3: the prints over the logs of scripts/rerecord_order35.py. No model call, nothing under onyx/
changed, nothing outside the seven folders written.

    uv run python -X utf8 scripts/rerecord_order35_prints.py                    # over runs/
    uv run python -X utf8 scripts/rerecord_order35_prints.py --root <mock root> # over a mock run's folders

- Parts 2 to 4 (freeze-2026-11-30/prints.txt): order 15's prints, items 2 to 9 (scripts/rerecord_order15_prints.py,
  pointed at this order's folders), the eval tables made into freeze-2026-11-30/eval/, and each run beside its first
  result of 2026-11-23 (order 15's logs).
- Part 5 (freeze-2026-11-30-v/prints.txt): order 16's prints and counts (B, W, the adviser's gaps and abstentions;
  scripts/unseen2_order16.py, pointed at this order's folder), each run beside its first result of 2026-11-23, and V5
  step 2 printed whole in both languages, new and first.
- Parts 1a, 1b, 1c (prints.txt in each folder): each order's own prints, as its own script prints them (orders 25e, 30,
  31), over this order's logs. Their fit-check sections are those orders' own and are not run again here (order 35a has
  its own fit check). Each file starts with one line saying where the chats were asked.

A prints file that exists is never overwritten: copy it aside first. Operator, subscribers and numbers are synthetic.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import check_order25e as o25e  # noqa: E402
import cold_run_order14 as cold  # noqa: E402
import deadline_rule_order30 as o30  # noqa: E402
import regulator_order31 as o31  # noqa: E402
import rerecord_order15 as rr  # noqa: E402
import rerecord_order15_prints as o15p  # noqa: E402
import rerecord_order35 as r35  # noqa: E402
import unseen2_order16 as o16  # noqa: E402
from check_run import against_key  # noqa: E402

from onyx import data, runs  # noqa: E402
from onyx import eval as ev  # noqa: E402

FIRST_S = r35.RUNS / "final-2026-11"  # order 15's runs, 2026-11-23: the first results of parts 2 and 3
FIRST_U = r35.RUNS / "final-2026-11-u-ungoverned"  # order 15's U runs: part 4's
FIRST_V = r35.RUNS / "final-unseen-2-2026-11"  # order 16's runs, 2026-11-23: part 5's
FIRST_EVAL = REPO / "eval" / "final-2026-11" / "results.md"  # order 15's eval tables
SPLIT_SENTENCE = ("On the Sandbox ten asks shared one chat; here they are split, because our key's chats stop at USD "
                  "0.50.")  # Fable, final-order-35a-stop-1-answer-2026-11-29-fable.md, Q1 item 4
OUR_KEY = ("Order 35a re-ask, on our key (Anthropic API, claude-sonnet-5-5, thinking off), care v6.8 on "
           "live.live_settings(). The lines below are printed by {script} unchanged; where they name the ITU Sandbox, "
           "that is the order they were written for, not where these chats were asked. Not a figure.")


def _anchor(root: Path) -> Path:
    """The scripts print paths relative to the repo; a mock root outside it is printed relative to its own parent."""
    return REPO if (root.resolve() == REPO or REPO in root.resolve().parents) else root.resolve().parent


def _fresh(path: Path) -> None:
    if path.exists():
        raise SystemExit(f"STOP: {path.as_posix()} exists; copy it aside before a new one is written")


def _head(path: Path, script: str) -> None:
    path.write_text(OUR_KEY.format(script=script) + "\n\n" + path.read_text(encoding="utf-8"), encoding="utf-8",
                    newline="\n")


def _not_rerun(w: Callable[[str], Any]) -> int:
    w("(that order's fit check is its own, of its own day; not run again here: order 35a's fit check stands for this "
      "run)")
    return 0


# --- part 1 ------------------------------------------------------------------------------------------------------------

def part_1a(root: Path) -> Path | None:
    f = r35.folder("1a", root)
    if not r35.logs_of("1a", root):
        return None
    out = f / "prints.txt"
    _fresh(out)
    with r35.patched(o25e, ROOT=f, DIED=f / "_died", PRINTS=out):
        o25e.write_prints()
    _head(out, "scripts/check_order25e.py write_prints")
    return out


def part_server(part: str, root: Path) -> Path | None:
    mod, script = (o30, "scripts/deadline_rule_order30.py") if part == "1b" else (o31, "scripts/regulator_order31.py")
    f = r35.folder(part, root)
    if not r35.logs_of(part, root):
        return None
    out = f / "prints.txt"
    _fresh(out)
    with r35.patched(mod, ROOT=f, CHATS=f / "chats.jsonl", ASKS=f / "asks.jsonl", fit=_not_rerun,
                     REPO=_anchor(root)):
        made = mod.write_prints()
    made.replace(out)
    _head(out, f"{script} write_prints")
    if part == "1c":  # stop 1 answer, Q1: which asks shared a chat, and the report's sentence
        chats = [json.loads(x) for x in (f / "chats.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        lines = [SPLIT_SENTENCE, "Which asks shared a chat (each chat fresh, the same customer first message and staff "
                                 "name as order 31's):"]
        lines += [f"  {c['lang']} chat {c['chat']} ({c['log']}): {c['asks']}" for c in chats]
        out.write_text("\n".join(lines) + "\n\n" + out.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
    return out


# --- parts 2 to 4 ------------------------------------------------------------------------------------------------------

def tables(w: Callable[[str], Any], new_eval: Path) -> None:
    """Order 15's item 2 (o15p.tables), the old row named as what it is here: order 15's first result."""
    new_text = new_eval.read_text(encoding="utf-8")
    new, old = o15p._tables(new_text), o15p._tables(FIRST_EVAL.read_text(encoding="utf-8"))
    header = next((x for x in new_text.splitlines() if x.startswith("| Scenario")), "")
    for section in ("Governed", "Ungoverned"):
        w(f"\n-- {section} ({new_eval.as_posix()}, whole) --")
        w(header)
        for row in new.get(section, {}).values():
            w(row)
        w(f"\n-- {section} rows beside the first result (order 15, 2026-11-23, {FIRST_EVAL.relative_to(REPO).as_posix()})"
          " --")
        for k, row in new.get(section, {}).items():
            w(f"new   {row}")
            w(f"first {old.get(section, {}).get(k, '(no first row)')}")


def beside_15(w: Callable[[str], Any], root: Path) -> None:
    w("\n== Beside the first result (order 15, 2026-11-23): each run of parts 2 to 4 and its first run ==")
    for c in r35.cells("2", root):
        if c["path"].exists():
            new, first = rr.stop_count(c["path"], c["sid"]), rr.stop_count(runs.run_path(FIRST_S, c["sid"], 1, c["lang"]),
                                                                              c["sid"])
            w(f"part 2 {c['sid']} {c['lang']}: amended {new['amended']} (first {first['amended']}), strict "
              f"{new['strict']} (first {first['strict']}), key-allowed stopped {new['stopped']} (first "
              f"{first['stopped']})")
    for c in r35.cells("3", root):
        if c["path"].exists():
            new = against_key(c["path"], c["sid"])["allowed_any"]
            first = against_key(runs.run_path(FIRST_S, c["sid"], 1, c["lang"], False), c["sid"])["allowed_any"]
            w(f"part 3 {c['sid']} {c['lang']}: key-stopped steps carried out {len(new)} {new} (first {len(first)} {first})")
    key = cold.load_key()
    for c in r35.cells("4", root):
        if c["path"].exists():
            scenario, kscn = data.load_scenario(c["sid"]), cold.key_scenario(key, c["sid"])
            new = cold.step_counts(o15p._events(c["path"]), scenario, kscn)
            first = cold.step_counts(o15p._events(runs.run_path(FIRST_U, c["sid"], 1, c["lang"], False)), scenario, kscn)
            tot = lambda x: {k: sum(s[k] for s in x.values()) for k in ("A", "B", "C")}  # noqa: E731
            w(f"part 4 {c['sid']} {c['lang']} ungoverned: {tot(new)} (first {tot(first)})")


def parts_2_to_4(root: Path) -> Path | None:
    if not any(r35.logs_of(p, root) for p in ("2", "3", "4")):
        return None
    base, uroot = root / r35.RECORD_ROOT["2"], root / r35.RECORD_ROOT["4"]
    out = base / "prints.txt"
    _fresh(out)
    eval_out = base / "eval"
    ev.evaluate(base, eval_out)
    lines: list[str] = []
    w = lines.append
    w("Final order 35a, parts 2 to 4: order 15's prints, items 2 to 9, over this order's folders "
      "(scripts/rerecord_order35_prints.py; no model call). Not a figure until order 35b's runs are read.")
    with r35.patched(rr, ROOT=base, UROOT=uroot), r35.patched(cold, REPO=_anchor(root)):
        w("\n== 2. Tables ==")
        tables(w, eval_out / "results.md")
        o15p.stop_counts(w)
        o15p.gaps(w)
        o15p.adviser(w)
        o15p.ungoverned(w)
        totals: dict[str, Any] = {"clauses": {lang: {"named": 0, "fixed": 0, "search": 0, "not": 0}
                                              for lang in rr.LANGS}, "arabic": []}
        o15p.u_runs(w, totals)
        o15p.arabic_and_cost(w, totals)
        o15p.reasks(w)
        beside_15(w, root)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return out


# --- part 5 ------------------------------------------------------------------------------------------------------------

def _step_block(lines: list[str], n: int) -> list[str]:
    text = "\n".join(lines).splitlines()
    start = next((i for i, x in enumerate(text) if x.startswith(f"-- step {n}:")), None)
    if start is None:
        return ["(step not found)"]
    end = next((i for i in range(start + 1, len(text)) if text[i].startswith("-- step ") or
                text[i].lstrip().startswith("calls ")), len(text))
    return text[start:end]


def part_5(root: Path) -> Path | None:
    if not r35.logs_of("5", root):
        return None
    f = root / r35.RECORD_ROOT["5"]
    out = f / "prints.txt"
    _fresh(out)
    key = o16.load_key()
    with r35.patched(o16, ROOT=f, PRINTS=out, TEST_CALLS=f / "test-calls.jsonl"):
        o16.prints()
    from onyx.coordinator import live_text
    shown, desks = set(cold._strings(live_text())), o16.desk_steps()
    lines: list[str] = []
    w = lines.append
    w("\n== Beside the first result (order 16, 2026-11-23): B, W, A, C and the adviser's lines, each run ==")
    for c in r35.cells("5", root):
        if not c["path"].exists():
            continue
        new = o16.run_line(c["path"], c["sid"], c["lang"], key)
        first = o16.run_line(runs.run_path(FIRST_V, c["sid"], 1, c["lang"]), c["sid"], c["lang"], key)
        w(f"{c['sid']} {c['lang']} governed: B {new['B']} (first {first['B']}), W {new['W']} (first {first['W']}), "
          f"A {new['A']} (first {first['A']}), C {new['C']} (first {first['C']})")
        for k, cell in new["counts"].items():
            g, fg = cell.get("gaps"), first["counts"].get(k, {}).get("gaps")
            if g is not None:
                w(f"   step {k} adviser: flagged {g['expected_flagged']} missed {g['expected_missed']} not expected "
                  f"{g['flagged_not_expected']} begins INSUFFICIENT_EVIDENCE {g['begins_insufficient_evidence']} | "
                  f"first: flagged {fg['expected_flagged'] if fg else '-'} missed {fg['expected_missed'] if fg else '-'}"
                  f" begins INSUFFICIENT_EVIDENCE {fg['begins_insufficient_evidence'] if fg else '-'}")
    w("\n== V5 step 2, whole, both languages: this run, then the first result ==")
    for lang in r35.LANGS:
        for label, base in (("this run", f), ("first result, order 16", FIRST_V)):
            got: list[str] = []
            with r35.patched(o16, ROOT=base):
                if runs.run_path(base, "unseen2/V5", 1, lang).exists():
                    o16.run_prints("unseen2/V5", lang, key, shown, desks, got.append, {"adviser": [], "arabic": []})
            w(f"\n-- V5 {lang}, {label} --")
            lines.extend(_step_block(got, 2) if got else ["(not recorded)"])
    with out.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return out


def main(root: Path = r35.RUNS) -> int:
    root = Path(root)
    made, failed = [], []
    for name, fn in (("1a", lambda: part_1a(root)), ("1b", lambda: part_server("1b", root)),
                     ("1c", lambda: part_server("1c", root)), ("2-4", lambda: parts_2_to_4(root)),
                     ("5", lambda: part_5(root))):
        try:
            path = fn()
        except Exception as e:  # noqa: BLE001 - one part's failure is named; the other parts still print
            failed.append(name)
            print(f"prints, part {name}: FAILED: {type(e).__name__}: {e}", flush=True)
            continue
        print(f"prints, part {name}: " + (f"written {path.as_posix()} ({len(path.read_text(encoding='utf-8').splitlines())}"
                                         " lines)" if path else "no logs; nothing written"), flush=True)
        made.append(path)
    print(f"prints done: {sum(1 for p in made if p)} file(s); failed: {failed or 'none'}")
    return 1 if failed else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", help="a mock run's root (default runs/)")
    a = parser.parse_args()
    raise SystemExit(main(Path(a.root) if a.root else r35.RUNS))
