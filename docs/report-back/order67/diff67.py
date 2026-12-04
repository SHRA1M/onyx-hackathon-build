"""Order 67, done means 5: the data.js diff against a base (default origin/final), by script.

Prints: the top-level keys that differ (the stamp line only expected); per section, whether the short line, tiles and
drawing are the same; every block added or removed (by its words); and, table by table, that no number in any data cell
changed (columns paired as the order says: the ITU texts table drops document_id, its other cells keep their numbers).

    python diff67.py [base]
"""
import json
import re
import subprocess
import sys

REPO = r"D:\Projects\engineering\onyx-judges"
base = sys.argv[1] if len(sys.argv) > 1 else "origin/final"
old = subprocess.run(["git", "show", f"{base}:docs/judges/data.js"], cwd=REPO, capture_output=True, text=True,
                     encoding="utf-8").stdout
new = open(REPO + r"\docs\judges\data.js", encoding="utf-8").read()
o = json.loads(old[len("window.JUDGES = "):].rstrip().rstrip(";"))
n = json.loads(new[len("window.JUDGES = "):].rstrip().rstrip(";"))
print("base:", base)
print("top-level keys that differ:", [k for k in o if o[k] != n.get(k) and k != "sections"])
print("  fixed old:", o["fixed"])
print("  fixed new:", n["fixed"])


def label(b):
    if b["t"] in ("h", "h2", "p"):
        return f"{b['t']}: {b['text'][:100]}"
    if b["t"] == "table":
        return f"table columns: {b['columns']}"
    if b["t"] == "ul":
        return f"ul: {[i[:50] for i in b['items']]}"
    return b["t"]


NUM = re.compile(r"\d+(?:[.,]\d+)*")
bad = 0
same_all = True
for so, sn in zip(o["sections"], n["sections"]):
    sid = so["id"]
    same = {k: so[k] == sn[k] for k in ("short", "tiles", "drawing", "lead", "menu")}
    same_all &= all(same.values())
    print(f"\n## {sid}: short line, tiles, drawing, lead, menu the same: {same}")
    print(f"   fold names old: {[f['name'] for f in so['folds']]}")
    if [f["name"] for f in so["folds"]] != [f["name"] for f in sn["folds"]]:
        print(f"   fold names new: {[f['name'] for f in sn['folds']]}")
    ob, nb = so["blocks"], sn["blocks"]
    for b in ob:
        if b not in nb:
            print(f"   - {label(b)}")
    for b in nb:
        if b not in ob:
            print(f"   + {label(b)}")
    ot = [b for b in ob if b["t"] == "table"]
    nt = [b for b in nb if b["t"] == "table"]
    if len(ot) != len(nt):
        print(f"   TABLE COUNT CHANGED: {len(ot)} -> {len(nt)}")
        bad += 1
        continue
    for i, (a, c) in enumerate(zip(ot, nt)):
        if a["columns"] and a["columns"][0] == "document_id":  # the ITU texts table: order 67 step 2's pairing
            pairs = {1: 0, 3: 3, 4: 4}
        else:
            pairs = {k: k for k in range(len(a["rows"][0]))}
        if len(a["rows"]) != len(c["rows"]):
            print(f"   table {i + 1}: ROW COUNT {len(a['rows'])} -> {len(c['rows'])}")
            bad += 1
            continue
        changed = []
        for r, (ra, rc) in enumerate(zip(a["rows"], c["rows"])):
            for k, m in pairs.items():
                if NUM.findall(ra[k]) != NUM.findall(rc[m]):
                    changed.append((r + 1, k + 1, ra[k][:60], rc[m][:60]))
        cells = sum(1 for ra, rc in zip(a["rows"], c["rows"]) for k, m in pairs.items() if ra[k] != rc[m])
        print(f"   table {i + 1}: {len(a['rows'])} rows; cells whose words changed: {cells}; "
              f"cells whose numbers changed: {len(changed)}")
        for x in changed:
            print(f"     NUMBER CHANGED row {x[0]} col {x[1]}: {x[2]!r} -> {x[3]!r}")
        bad += len(changed)
print()
print("short lines, tiles and drawings of all ten sections unchanged:" , same_all)
print("no table cell number changed" if bad == 0 else f"TABLE NUMBERS CHANGED: {bad}")
