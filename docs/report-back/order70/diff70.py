import json, re, sys, pathlib
def load(p):
    t = pathlib.Path(p).read_text(encoding="utf-8"); return json.loads(t[len("window.JUDGES = "):-2])
a, b = load(sys.argv[1]), load(sys.argv[2])
print("top keys changed:", [k for k in a if k != "sections" and a[k] != b[k]])
print("fixed before:", a["fixed"][-80:]); print("fixed after: ", b["fixed"][-80:])
for sa, sb in zip(a["sections"], b["sections"]):
    for k in sa:
        if sa[k] != sb[k] and k != "blocks" and k != "folds": print("CHANGED", sa["id"], k)
    if sa["id"] != "standards":
        print(sa["id"], "identical" if sa == sb else "DIFFERS")
s0a, s0b = a["sections"][0], b["sections"][0]
print("standards: blocks", len(s0a["blocks"]), "->", len(s0b["blocks"]))
for fa, fb in zip(s0a["folds"], s0b["folds"]):
    print(f"  fold: {len(fa['blocks'])} -> {len(fb['blocks'])} blocks | {fa['name']!r} -> {fb['name']!r}")
for k in ("short", "tiles", "drawing", "lead", "menu"):
    print(f"  standards {k}:", "unchanged" if s0a[k] == s0b[k] else "CHANGED")
num = re.compile(r"\d")
ta = [x for x in s0a["blocks"] if x["t"] == "table"]; tb = [x for x in s0b["blocks"] if x["t"] == "table"]
print("tables:", len(ta), "->", len(tb))
bad = 0
for x, y in zip(ta, tb):
    print("  rows", len(x["rows"]), "->", len(y["rows"]), "| links same:", x.get("links") == y.get("links"), "| notes same:", x.get("notes") == y.get("notes"))
    for r1, r2 in zip(x["rows"], y["rows"]):
        for c1, c2 in zip(r1, r2):
            if c1 != c2 and re.fullmatch(r"[\d.,%/ ]+", c1): bad += 1; print("    NUMBER CELL CHANGED", c1, c2)
print("no table cell number changed" if bad == 0 else f"{bad} number cells changed")
for i, (x, y) in enumerate(zip(s0a["blocks"], s0b["blocks"])):
    if x != y: print(f"  block {i} {x['t']}: changed")
