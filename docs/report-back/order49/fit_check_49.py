"""Final order 49, step 1: the fit check, printed before any edit. Reads only; writes nothing."""
import csv, hashlib, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
NAMES = {  # the order's table: name in the cell -> manifest document_id
    "CPR v2.0 EN": "tdra-cpr-v2-en", "AR": "tdra-cpr-v2-ar", "CPR": "tdra-cpr-v2-en",
    "Telecom Law 3/2003": "telecom-law-3-2003-en", "Licence 2/2026": "licence-2-2026", "licence": "licence-2-2026",
    "PDPL": "pdpl-45-2021-en", "Cabinet 56/2024": "cabinet-56-2024-en", "QoS v3.0": "qos-v3-en",
    "Y.3172": "itu-t-y3172", "Readiness 2.0": "itu-readiness-2-0", "IMDA": "imda-mgf-agentic-v1-5",
    "EU AI Act": "eu-ai-act-2026-07-27", "GDPR": "gdpr-art22", "COPPA": "coppa-16cfr312-5"}
NO_LINK = ["all KB rows", "`kb/export/`"]

def git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()

print("[fit 1] head", git("rev-parse", "HEAD"), "branch", git("branch", "--show-current"))
print("[fit 1] tracked changes:", git("status", "--porcelain", "--untracked-files=no") or "none")
for f in ["docs/report.md", "docs/annex.md", "docs/site/index.html"]:
    print("[fit 1] sha256", hashlib.sha256((REPO / f).read_bytes()).hexdigest(), f)

lines = (REPO / "docs/report.md").read_text(encoding="utf-8").splitlines()
cells = []
for n in range(60, 68):
    c = [x.strip() for x in lines[n - 1].strip().strip("|").split("|")][3]
    cells.append(c)
    print(f"[fit 2] report.md:{n} | {c}")

man = {}
with open(REPO / "kb/manifest.csv", encoding="utf-8", newline="") as fh:
    for r in csv.DictReader(fh):
        man[r["document_id"]] = r
names = sorted(NAMES, key=len, reverse=True)
pat = re.compile("|".join(re.escape(n) for n in names))
stops, found = [], []
for c in cells:
    rest = c
    for nl in NO_LINK:
        rest = rest.replace(nl, " " * len(nl))
    for m in pat.finditer(rest):
        found.append((c, m.group(0)))
    leftover = pat.sub("", rest)
    leftover = re.sub(r"\b[A-Z]?\d[0-9A-Za-z().]*", "", leftover)  # clause numbers such as 9.2.4, 7(5), T1(2a)
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z.]*", leftover) if w not in ("and", "both")]
    if words:
        stops.append(f"cell {c!r}: words left unmatched {words}")
seen = set()
for c, name in found:
    doc = NAMES[name]
    if (name, doc) in seen:
        continue
    seen.add((name, doc))
    r = man.get(doc)
    if r is None:
        stops.append(f"{name}: row {doc} missing"); print(f"[fit 3] {name} -> {doc}: ROW MISSING"); continue
    print(f"[fit 3] {name} -> {doc} | {r['title']} | {r['status']} | {r['url']}")
    if not r["url"]:
        stops.append(f"{name}: empty url")
    if r["status"] != "VERIFIED":
        stops.append(f"{name}: status {r['status']}")
for nl in NO_LINK:
    print(f"[fit 3] {nl}: no link (order, ruling 3); in cells: {sum(nl in c for c in cells)}")
print("[fit 3] STOP:" if stops else "[fit 3] no stop", *stops, sep="\n  ")

for rel in ["scripts/build_judges_42.py"] + [str(p.relative_to(REPO)).replace("\\", "/")
                                             for p in sorted((REPO / "docs/judges").glob("*"))]:
    for i, l in enumerate((REPO / rel).read_text(encoding="utf-8").splitlines(), 1):
        if re.search(r"Regulator agents|play TDRA|the regulator|two more AI agents", l):
            t = l.strip()
            if "<svg" in t:  # the map's svg string: print the box's own pieces only
                for m in re.finditer(r'<rect x=\\"230\\"[^\n]*?dasharray:6 4\\"/>|<text[^<]*?>(Regulator agents|AI agents that play[^<]*|in our recorded[^<]*)</text>|<line[^<]*?y1=\\"114\\"[^<]*?/>', t):
                    print(f"[fit 4] {rel}:{i} (map svg) {m.group(0)}")
            else:
                print(f"[fit 4] {rel}:{i} {t}")

tests = (REPO / "tests/test_judges_42.py").read_text(encoding="utf-8")
for m in re.finditer(r"^def (test_\w+)\(.*?(?=^def |\Z)", tests, re.S | re.M):
    body = m.group(0)
    if re.search(r"map|svg|MAP_|standards|Documents|lines\b|reg\b|42C|BEFORE_42C|committed|same_bytes|word for word", body):
        print(f"[fit 5] {m.group(1)}")
sys.exit(1 if stops else 0)
