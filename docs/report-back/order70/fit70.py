import re, sys, json, pathlib
order = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
keys = [f"W{i}" for i in range(1,44)] + ["W44a"] + [f"W{i}" for i in range(45,55)]
start = order.index("## The words")
found = {}
for i in range(start, len(order)):
    m = re.fullmatch(r"(W\d+a?):", order[i])
    if m: found[m.group(1)] = (i+3, order[i+2])  # 1-based: text sits two lines below the key
print("[1.2] texts found:", len(found), "expected", len(keys), "missing", [k for k in keys if k not in found])
for k in keys: print(f"  {k}: line {found[k][0]}")
FORBIDDEN = ["Mizan connects", "connected to the database", "our agents", "works in", "72 hours", "perfect"]
hits = [(k, w) for k in keys for w in FORBIDDEN if re.search(rf"(?i)\b{re.escape(w)}\b", found[k][1])]
print("[1.3] forbidden hits:", hits)
