"""Final order 42b, step 1: the fit check, printed before any edit. Reads only.

    python -X utf8 docs/report-back/order42b-shots/fit_check_42b.py
"""

from __future__ import annotations

import glob
import hashlib
import json
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def line(rel: str, n: int) -> str:
    return (REPO / rel).read_text(encoding="utf-8").splitlines()[n - 1].strip()


def show(rel: str, *ns: int) -> None:
    for n in ns:
        print(f"      {rel}:{n}: {line(rel, n)[:150]}")


def main() -> None:
    page = json.loads((REPO / "docs/judges/data.js").read_text(encoding="utf-8")[len("window.JUDGES = "):-2])
    S = {s["id"]: s for s in page["sections"]}

    print("[fit 1] head and tracked changes")
    print("    head:", subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip())
    st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=REPO, capture_output=True,
                        text=True).stdout.strip()
    print("    tracked changes:", st or "none")
    for rel in ["docs/report.md", "docs/annex.md", "docs/site/index.html"]:
        print(f"    sha256 {rel}: {hashlib.sha256((REPO / rel).read_bytes()).hexdigest()}")

    print("[fit 2] the outline, per section: block number, type, heading")
    for s in page["sections"]:
        print(f"  == {s['menu']}")
        for i, b in enumerate(s["blocks"]):
            head = b.get("text", "")[:80] if b["t"] in ("h", "h2") else ""
            print(f"    {i:2} {b['t']:5} {head}")

    print("[fit 3] the cells the short lines and tiles read")
    err = [b for b in S["errors"]["blocks"] if b["t"] == "table"][0]
    for r in (0, 1):
        print(f"    Error scenarios, first table, row {r + 1}: en={err['rows'][r][3]!r} ar={err['rows'][r][4]!r}")
    law = [b for b in S["law"]["blocks"] if b["t"] == "table"][0]
    print("    The law followed, first table, row VERIFIED:", next(r for r in law["rows"] if r[0] == "VERIFIED"),
          "columns", law["columns"])
    std = next(b["text"] for b in S["standards"]["blocks"] if b["t"] == "p" and b["text"].startswith("Of the 13"))
    print("    Standards sentence:", std)
    fl = [i for b in S["foreign"]["blocks"] if b["t"] == "ul" for i in b["items"]]
    print("    Foreign rules sentence:", next(i for i in fl if i.startswith("The live adviser answers only")))
    gl = [i for b in S["gaps"]["blocks"] if b["t"] == "ul" for i in b["items"]]
    print("    Gaps sentence:", next(i for i in gl if i.startswith("We found 15 gaps in the law")))
    gt = [b for b in S["gaps"]["blocks"] if b["t"] == "table"][0]
    print("    Gaps table: rows", len(gt["rows"]), "of which id begins 'gap-':",
          sum(r[0].startswith("gap-") for r in gt["rows"]))
    lim = S["limits"]["blocks"]
    print("    Dialect sentence:", lim[1]["text"])
    print("    Known limits list: items", len(lim[2]["items"]))
    fig = S["figures"]["blocks"][0]
    for r in (0, 1):
        print(f"    Figures row {r + 1}: {fig['rows'][r][0]!r} | {fig['rows'][r][1]!r}")
    print("    Figures row beginning 'Gaps:':", next(r[0] for r in fig["rows"] if r[0].startswith("Gaps:")))
    sec = S["security"]["blocks"]
    print("    Security first table rows:", len(sec[0]["rows"]))
    print("    Security 'Not built' list:", next(b["items"] for b in sec if b["t"] == "ul"))
    kbt = [b for b in S["kb"]["blocks"] if b["t"] == "table"]
    print("    KB first table:", kbt[0]["columns"], kbt[0]["rows"][0])
    print("    KB second table, row Held-out set A:", [c[:60] for c in kbt[1]["rows"][0]])
    ag = S["agents"]["blocks"][0]
    print("    Agents first table, where it runs:", [(r[0], r[3]) for r in ag["rows"]])
    print("    Agents sentence:", next(b["text"] for b in S["agents"]["blocks"] if b["t"] == "p"
                                         and b["text"].startswith("Mizan is not the agents")))
    st1 = S["standards"]["blocks"][1]
    for r in st1["rows"]:
        print(f"    Standards first table: {r[0]!r} | {r[1]!r}")

    print("[fit 4] Foreign rules: distinct endings of 'where used'")
    ft = S["foreign"]["blocks"][1]
    ends = set()
    for r in ft["rows"]:
        for part in r[2].split(" | "):
            if part != "none":
                ends.add(part.rsplit(": ", 1)[-1])
    for e in sorted(ends):
        print("    ending:", e)
    print(f"    endings: {len(ends)}; rows with no foreign rule (cell 'none', no ending): "
          f"{[r[0] for r in ft['rows'] if r[2] == 'none']}")

    print("[fit 5] the map, each claim against the repo")
    gate = (REPO / "onyx/gate.py").read_text(encoding="utf-8")
    m = re.search(r'^ALLOW, HOLD, BLOCK, INSUFFICIENT = (.+)$', gate, flags=re.M)
    print("  (a) verdicts gate.py can return:", m.group(1))
    show("onyx/gate.py", 32, 3)
    ch = [json.loads(x) for p in sorted(glob.glob(str(REPO / "kb/chunks/*.jsonl")))
          for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]
    print(f"  (b) chunks: {len(ch)}; documents with at least one chunk: {len({c['document_id'] for c in ch})}"
          f" -> {'yes' if len(ch) == 161 else 'no'} (161)")
    live = (REPO / "onyx/live.py").read_text(encoding="utf-8")
    agents = sorted(set(re.findall(r'_step\("([a-z_]+)"', live)))
    print(f"  (c) yes: the live app (onyx/live.py) builds steps only for {agents}; tdra and data_office are not called")
    show("onyx/live.py", 594, 599)
    print("      onyx/data/mandates.json 'where it runs' on the page:",
          [(r[0], r[3]) for r in ag["rows"] if r[0] in ("tdra", "data_office")])
    print("  (d) yes: every proposal, the adviser's too, goes to the gate: quote verbatim, clause VERIFIED, deadline "
          "from rules.json")
    show("onyx/coordinator.py", 1, 2)
    show("onyx/gate.py", 3, 4, 5, 6)
    imports = [x for x in gate.splitlines()[:31] if x.startswith(("import", "from"))]
    print(f"  (e) yes: gate.py imports {imports}; no model module")
    show("onyx/gate.py", 1)
    print("  (f) yes: a hold opens a case; open cases are the staff page's list")
    show("onyx/live.py", 707, 708, 998)
    show("onyx/server.py", 302, 618)
    print("  (g) yes: the adviser is shown the whole chat (adviser_reads_all, on in live; the coordinator keeps the "
          "last 200 messages)")
    show("onyx/live.py", 91, 596, 598)
    show("onyx/coordinator.py", 29)
    print("  (h) per verdict other than allow, in the live app:")
    print("      hold: yes, the customer sees a fixed sentence from onyx/data/live_text.json; a 'hold' case opens")
    show("onyx/live.py", 707, 708, 709, 710, 711, 712, 550)
    print("      block: yes, the customer sees the fixed 'blocked' sentence; a 'block' case opens")
    show("onyx/live.py", 713, 714, 716, 719, 291)
    print("      insufficient_evidence: yes, it falls to the same else branch as block: fixed sentence, 'block' case")
    show("onyx/live.py", 713, 714)
    print("      every open case is on the staff page (open_cases, status open), block cases included:")
    show("onyx/live.py", 1006)
    show("onyx/pages/staff.js", 44, 62)
    print("  (i) yes: release and refuse are staff calls on a case; reply is a staff call on any chat; a block has "
          "no release (gate.override), and a sale waiting for the customer's code is refuse only (ruling 9); a "
          "hand-over case has neither button and is answered by reply")
    show("onyx/server.py", 67, 373, 387, 389, 637, 639, 641, 642)
    show("onyx/live.py", 920, 935, 956)
    show("onyx/gate.py", 1402, 1408)

    print("[fit 6] Y.3172 node names in a tracked file")
    rel = "kb/chunks/itu-t-y3172.jsonl"
    text = json.loads((REPO / rel).read_text(encoding="utf-8").splitlines()[1])["text_en"]
    names = dict(re.findall(r"• (\w+) \(([a-z ]+)\)", text))
    for code in ["SRC", "C", "PP", "M", "P", "D", "SINK"]:
        print(f"    {code}: {rel}:2 ({names[code]})" if code in names else f"    {code}: not found")

    print("[fit 7] onyx/pages/page.css colours for allow, hold, block")
    css = (REPO / "onyx/pages/page.css").read_text(encoding="utf-8")
    for name in ["allow", "hold", "block"]:
        hits = [(n + 1, l.strip()) for n, l in enumerate(css.splitlines()) if f"--{name}:" in l]
        for n, l in hits:
            val = re.search(rf"--{name}: ([^;]+);", l).group(1)
            print(f"    {name}: {val} (onyx/pages/page.css:{n})")


if __name__ == "__main__":
    main()
