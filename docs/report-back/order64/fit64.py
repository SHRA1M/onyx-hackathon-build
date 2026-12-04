"""Order 64 fit check, items 2 to 5 and 8 (1, 6, 7 are git/grep and printed separately)."""
import re, sys
from pathlib import Path
sys.path.insert(0, r"D:\Projects\engineering\onyx-judges\scripts")
import build_judges_42 as g

HQ = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon")
ORDER = HQ / "final-order-64-judges-page-tables-explain-themselves-2026-12-03.md"
lines = ORDER.read_text(encoding="utf-8").splitlines()
norm = lambda s: re.sub(r"\s+", " ", s).strip()

# 2. W lines
W = {}
for i, l in enumerate(lines):
    m = re.fullmatch(r"W(\d+):", l.strip())
    if m:
        j = i + 1
        while not lines[j].strip():
            j += 1
        W[int(m.group(1))] = (j + 1, lines[j].strip())
print("2. W lines found:", len(W), sorted(W) == list(range(1, 58)))
ref = "hq:" + ORDER.name
miss = 0
for n in range(1, 58):
    line, text = W[n]
    ok = g.starts_at(ref, line, text)
    miss += not ok
    print(f"   W{n}: line {line}, copy check {'found' if ok else 'MISS'}")
print("   misses:", miss)

# 3. forbidden
hits = [(n, f) for n, (_, t) in W.items() for f in g.FORBIDDEN if f in t]
print("3. forbidden phrases in the words:", hits or "none", "| list:", g.FORBIDDEN)

# 4. quotes
itu = norm((HQ / "standards-text/itu-ai-readiness-report-2-0-2026-01.txt").read_text(encoding="utf-8"))
act = (HQ / "readiness-actor-sentences-2026-12-03-opus.md").read_text(encoding="utf-8")
quotes = re.findall(r'^\d+\. "(.*?)"\s*\n\s*\(page (\d+)', act, re.M | re.S)
print(f"4. quotes in the actor file: {len(quotes)}")
bad = 0
for n in range(38, 45):
    text = W[n][1]
    for frag, page in re.findall(r'"([^"]+)" \(page (\d+)\)', text) + \
            [(f, p) for f, p in re.findall(r'"([^"]+)" and "[^"]+" \(page (\d+)\)', text)]:
        found = norm(frag) in itu
        pages = sorted({p for q, p in quotes if norm(frag) in norm(q)})
        ok = found and page in pages
        bad += not ok
        print(f"   W{n}: \"{frag}\" in ITU text: {found}; page given {page}; actor-file pages {pages}: {'OK' if ok else 'MISS'}")
print("   quote misses:", bad)

# 5. menu and heading
for name in ["Knowledge base and search", "Gaps in the law", "Dialect and limits"]:
    print(f"5. menu has \"{name}\":", name in g.MENU)
rep = Path(r"D:\Projects\engineering\onyx-judges\docs\report.md").read_text(encoding="utf-8").splitlines()
print("5. report.md heading 'What is different':", [i + 1 for i, l in enumerate(rep) if l.lstrip("#").strip() == "What is different" or "What is different" in l])

# 8. hq background line 110
bg = (HQ.parent / "mizan-background.md").read_text(encoding="utf-8").splitlines()
s = "demo day starts the server with `--chat-usd 10 --day-usd 50 --visitor-chats 20`"
print("8. mizan-background.md line 110 holds the sentence:", s in bg[109])
