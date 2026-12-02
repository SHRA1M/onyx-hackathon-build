"""Order 42d, check 3: the numbers 95, 100, 2,591 and 5 on the page equal the order's. Run from the repo root."""
import json
import re
from pathlib import Path

ORDER = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon\final-order-42d-judges-page-itu-run-2026-12-02.md")
o = ORDER.read_text(encoding="utf-8").splitlines()
t = Path("docs/judges/data.js").read_text(encoding="utf-8")
page = json.loads(t[len("window.JUDGES = "):-2])
std = next(s for s in page["sections"] if s["id"] == "standards")["blocks"]
i = std.index({"t": "h", "text": "ITU's reference code"})
table = next(b for b in std[i:] if b["t"] == "table")
for n, (row, line) in enumerate(zip(table["rows"][:2], (23, 29)), 1):
    num = lambda s: re.findall(r"\d[\d,]*", s)
    print(f"row {n} page : {num(row[1])}")
    print(f"row {n} order: {num(o[line - 1])} (line {line})")
    print(f"row {n} equal: {num(row[1]) == num(o[line - 1])}")
src = next(b for b in std[i:] if b["t"] == "src")
print("source line:", "Source:", ", ".join(src["paths"]) + ".", src["team"], src["run"])
