"""Order 68, step 1: the fit check, printed item by item. Reads only; edits nothing."""
import csv, importlib.util, json, re, subprocess, sys
from pathlib import Path

REPO = Path(r"D:\Projects\engineering\onyx-judges")
HQ = Path(r"D:\Projects\hq\mizan\ai-for-good-hackathon")
ORDER = HQ / "final-order-68-global-frameworks-table-2026-12-04.md"
spec = importlib.util.spec_from_file_location("g", REPO / "scripts" / "build_judges_42.py")
GEN = importlib.util.module_from_spec(spec); spec.loader.exec_module(GEN)


def sh(*a):
    return subprocess.run(list(a), cwd=REPO, capture_output=True, text=True).stdout.strip()


def norm(t):
    return re.sub(r"\s+", " ", t).strip()


def at(rel, pat, base=REPO):
    """Every line of a file matching pat, as file:line: text."""
    out = []
    for n, l in enumerate((base / rel).read_text(encoding="utf-8").splitlines(), 1):
        if re.search(pat, l):
            out.append(f"{rel}:{n}: {l.strip()[:150]}")
    return out


def show(tag, lines):
    print(f"  {tag}")
    for l in lines:
        print(f"      {l}")


print("[1] origin/final head:", sh("git", "rev-parse", "--short", "origin/final"),
      "| PR #83:", sh("gh", "pr", "view", "83", "--json", "state", "-q", ".state"),
      "| git status:", sh("git", "status", "--porcelain") or "clean", flush=True)

# --- 2 and 3: the word lines -----------------------------------------------------------------------------------------
lines = ORDER.read_text(encoding="utf-8").splitlines()
start = lines.index("## The words")
words = {}
for i in range(start, len(lines)):
    m = re.fullmatch(r"([A-Z]\d+)(?: \((\w+)\))?:", lines[i].strip())
    if m:
        j = next(k for k in range(i + 1, len(lines)) if lines[k].strip())
        words[m.group(1)] = (j + 1, lines[j].strip(), m.group(2))
ref = "hq:" + ORDER.name
for k, (n, t, _) in words.items():
    ok = GEN.starts_at(ref, n, t)
    print(f"[2] {k}: line {n}: copy check {'found' if ok else 'NOT FOUND'}", flush=True)
print(f"[2] word lines: {len(words)}", flush=True)
hits = [(k, w) for k, (_, t, _) in words.items() for w in GEN.FORBIDDEN if re.search(rf"(?i)\b{re.escape(w)}\b", t)]
print(f"[3] FORBIDDEN {GEN.FORBIDDEN}: hits {hits or 'none'}", flush=True)

# --- 4: the quotes -----------------------------------------------------------------------------------------------------
FILES = {"IMDA": HQ / "standards-text/global-2026-10-17/imda-agentic-ai-v1.5.txt",
         "AI50": HQ / "standards-text/global-2026-10-17/eu-ai-act-art50-art113-20260727.txt",
         "AI14": REPO / "kb/sources/global/eu-ai-act-2026-07-27-art14-26.txt",
         "GDPR": HQ / "standards-text/global-2026-10-17/gdpr-art22.txt"}
def rd(p):
    try:
        return p.read_text(encoding="utf-8"), "utf-8"
    except UnicodeDecodeError:
        return p.read_bytes().decode("cp1252"), "cp1252"
texts = {}
for k, p in FILES.items():
    t, enc = rd(p); texts[k] = norm(t); print(f"[4] {k}: {p} read as {enc}", flush=True)
found = 0
for k, (n, t, src) in words.items():
    if k.startswith("Q"):
        ok = norm(t) in texts[src]
        found += ok
        print(f"[4] {k} in {FILES[src].name}: {'found' if ok else 'MISSING'}", flush=True)
print(f"[4] quotes found: {found} of 9", flush=True)

# --- 5: the facts --------------------------------------------------------------------------------------------------
mand = json.loads((REPO / "onyx/data/mandates.json").read_text(encoding="utf-8"))
print("[5a] agents with a verb list in onyx/data/mandates.json: " +
      ", ".join(f"{a} {len(v.get('verbs', []))}" for a, v in mand["agents"].items()), flush=True)
show("refused by code:", at("onyx/gate.py", r"is outside the \{.*\} mandate"))
show("[5b] held for a person:", at("onyx/gate.py", r"^def (complaint_gate|disconnection_gate|disclosure_recipient_gate)")
     + at("onyx/gate.py", r"a human review of the automated decision is open|not a named human on shift|"
                          r"A disclosure to a recipient the fields do not identify is held")
     + at("onyx/live.py", r"def release\(self, case_id: str, approver: str, reason: str\)|gate\.override\(")
     + at("onyx/gate.py", r'"actor": approver|"gate": "override", "kind": "override", "approver": approver'))
show("[5c] deny_by_default:", at("onyx/gate.py", r'verb \{p\.verb\} has no gate; held for a human|# alone; a verb not listed'))
imda = norm(GEN.__dict__.get("x", "") or "")
gate_src = (REPO / "onyx/gate.py").read_text(encoding="utf-8")
sys.path.insert(0, str(REPO))
from onyx import gate  # noqa: E402
print(f"  gate.IMDA_2_2_2['text'] == Q3: {norm(gate.IMDA_2_2_2['text']) == norm(words['Q3'][1])} (onyx/gate.py:37)",
      flush=True)
page = (REPO / "docs/judges/data.js").read_text(encoding="utf-8")
code_hits = []
for p in list((REPO / "onyx").rglob("*.py")) + list((REPO / "onyx").rglob("*.js")) + list((REPO / "onyx").rglob("*.html")):
    for n, l in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if re.search(r"(?i)override.?rate|human response time|response.?time|overrides? per", l):
            code_hits.append(f"{p.relative_to(REPO).as_posix()}:{n}: {l.strip()[:140]}")
print(f"[5d] page data.js 'override rate'/'response time': "
      f"{len(re.findall(r'(?i)override.?rate|response.?time', page))}", flush=True)
show("code and data under onyx/ naming them:", code_hits)
data = json.loads(page[len("window.JUDGES = "):-2])
by = {s["id"]: s["blocks"] for s in data["sections"]}
fig = [b for b in by["figures"] if b["t"] == "table"][0]["rows"]
err = [b for b in by["errors"] if b["t"] == "table"][0]["rows"]
caught, points = GEN._num(r"^caught: (\d+)$", fig[0][0]), GEN._num(r"^stopping points: (\d+)$", fig[0][1])
allowed, tried = GEN._num(r"^allowed (\d+),", fig[1][0]), GEN._num(r"proposals tried (\d+)$", fig[1][1])
b = sum(int(GEN._num(r"^B (\d+)", err[r][c])) for r in (0, 1) for c in (3, 4))
en, ar = GEN._num(r"\bW (\d+)", err[1][3]), GEN._num(r"\bW (\d+)", err[1][4])
print(f"[5e] Figures row 1: {fig[0][:2]} | row 2: {fig[1][:2]}", flush=True)
print(f"[5e] Error scenarios rows 1-2, en/ar: {[r[:5] for r in err[:2]]}", flush=True)
print(f"[5e] caught {caught} of points {points}; tried {tried}, allowed {allowed}; B both unseen sets {b}; "
      f"second set W en {en}, ar {ar} (same cells as the short lines)", flush=True)
show("[5f] the gate's imports (no model client):", at("onyx/gate.py", r"^(from|import) ") + at("onyx/gate.py", r"^\"\"\"The gate"))
show("[5g] first line by code, and the sale hold:", at("onyx/live.py", r"the first line of every session")
     + at("onyx/gate.py", r"state that an automated system is selling, before any purchase step"))
kill = []
for p in list((REPO / "onyx").rglob("*.py")) + list((REPO / "onyx").rglob("*.js")) + list((REPO / "onyx").rglob("*.html")):
    for n, l in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if re.search(r"(?i)kill.?switch|stop all|halt|emergency stop|stop button|pause all|stop the system", l):
            kill.append(f"{p.relative_to(REPO).as_posix()}:{n}: {l.strip()[:140]}")
show("[5h] a stop-everything control under onyx/ (none expected):", kill or ["none"])
show("[5i] the chain:", at("onyx/audit.py", r"^hash = sha256|GENESIS =|def verify"))
aud = at("onyx/audit.py", r"(?i)retention|retain|keep|storage|period|days|months|years|expire|delete|unlink|remove|rotate|mtime|timedelta")
show("[5i] keeping period for the log in onyx/audit.py (none expected):", aud or ["none"])
dele = []
for p in (REPO / "onyx").rglob("*.py"):
    for n, l in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if re.search(r"(?i)\bunlink\(|os\.remove|rmtree|\.rmdir\(|st_mtime|getmtime|timedelta|truncate\(|rotat", l):
            dele.append(f"{p.relative_to(REPO).as_posix()}:{n}: {l.strip()[:150]}")
show("[5i] code under onyx/ that deletes files or acts on file dates (each judged below):", dele or ["none"])
ret = []
for n, l in enumerate((REPO / "onyx/gate.py").read_text(encoding="utf-8").splitlines(), 1):
    if 1055 <= n <= 1082 and re.search(r"(?i)retention|retain|keep", l):
        ret.append(f"onyx/gate.py:{n}: {l.strip()[:150]}  [not a miss, by this ruling]")
show("[5i] the records check (customer records, lines in a verdict):", ret)
show("[5j] disconnection held on 18(4), GDPR 22(3) named:", at("onyx/gate.py", r"held while a human review is open|"
     r"GDPR 22\(3\) as the global example|reasons = \[_basis\(g, GDPR_22_3\)\]|pdpl-18-4\"\)\]\)"))
s4 = [p.relative_to(REPO).as_posix() for p in (REPO / "onyx/data").rglob("*S4*") if "human_review_open" in
      p.read_text(encoding="utf-8", errors="replace")]
print(f"  S4 files holding human_review_open: {s4}", flush=True)
show("[5k] docs/gaps.md line 7:", [f"docs/gaps.md:7: {(REPO / 'docs/gaps.md').read_text(encoding='utf-8').splitlines()[6]}"])
man = list(csv.DictReader(open(REPO / "kb/manifest.csv", encoding="utf-8", newline="")))
foreign = {r["document_id"] for r in man if r["jurisdiction"] in ("foreign", "UAE-free-zone")}
adviser = set(json.loads((REPO / "onyx/data/mandates.json").read_text(encoding="utf-8"))["agents"]["adviser"]["documents"])
print(f"  foreign or free-zone rows on the adviser list (onyx/data/mandates.json agents.adviser.documents): {sorted(adviser & foreign) or 'none'}", flush=True)
print(f"  adviser line on the page: {GEN.ADVISER_LINE!r}", flush=True)
print(f"  framework rows: " + "; ".join(f"{r['document_id']} {r['jurisdiction']} {r['status']}" for r in man
                                        if r["document_id"] in ("imda-mgf-agentic-v1-5", "eu-ai-act-2026-07-27",
                                                                "eu-ai-act-2026-07-27-art14-26", "gdpr-art22")), flush=True)
# --- 6 and 7 -------------------------------------------------------------------------------------------------------
show("[6] tests that pin the Foreign rules section's blocks:",
     at("tests/test_judges_42.py", r'\["h", "p", "rules", "src", "ul"\]|\[lead\] = \[b\["text"\] for b in SECTIONS\["foreign"\]|'
                                   r'assert UNDONE\[sid\] == before\[sid\]\["blocks"\]'))
bg = (HQ.parent / "mizan-background.md").read_text(encoding="utf-8").splitlines()
print(f"[7] hq mizan-background.md:110: {bg[109]}", flush=True)
