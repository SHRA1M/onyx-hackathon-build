"""Final order 49, step 4: each Documents link's address opened once (30 s, 2 tries); its status printed."""
import json, sys, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
text = (REPO / "docs/judges/data.js").read_text(encoding="utf-8")
data = json.loads(text[len("window.JUDGES = "):-2])
std = next(s for s in data["sections"] if s["id"] == "standards")
t = next(b for b in std["blocks"] if b["t"] == "table")
seen = {}
for parts in t["links"]["rows"]:
    for x in parts:
        if isinstance(x, dict):
            seen.setdefault(x["url"], []).append(x["text"])
print(f"[links] {sum(len(v) for v in seen.values())} links, {len(seen)} distinct addresses", flush=True)
for url, names in seen.items():
    result = ""
    for attempt in (1, 2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                result = f"opened, HTTP {r.status}, {r.headers.get('Content-Type', '')}"
                break
        except Exception as e:  # noqa: BLE001
            result = f"not opened (try {attempt}): {type(e).__name__}: {e}"
    print(f"[link] {' / '.join(sorted(set(names)))} | {url} | {result}", flush=True)
