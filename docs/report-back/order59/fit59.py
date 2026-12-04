"""Order 59, step 1: fit check prints 2 and 3. Each W line's number in the order, found there by the generator's C/starts_at."""
import importlib.util, re, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("g", REPO / "scripts" / "build_judges_42.py")
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
ref = "hq:final-order-59-judges-page-plain-words-2026-12-03.md"
lines = g.lines_of(ref)
heads = [i for i, l in enumerate(lines) if re.match(r"^W\d+", l)]
bad = 0
for i in heads:
    w = lines[i].split()[0].rstrip(":")
    n = next(j for j in range(i + 1, len(lines)) if lines[j].strip()) + 1
    text = lines[n - 1].strip()
    ok = g.starts_at(ref, n, text)
    hits = [f for f in g.FORBIDDEN if re.search(rf"(?i)\b{re.escape(f)}\b", text)]
    bad += (not ok) + bool(hits)
    print(f"{w}: line {n}, starts_at {ok}, forbidden {hits or 'none'}: {text[:70]}", flush=True)
print(f"word lines: {len(heads)}, not found or forbidden: {bad}", flush=True)
sys.exit(1 if bad or len(heads) != 27 else 0)
