import json, subprocess, sys
REPO = r"D:\Projects\engineering\onyx-judges"
base = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
old = subprocess.run(["git", "show", f"{base}:docs/judges/data.js"], cwd=REPO, capture_output=True, text=True, encoding="utf-8").stdout
new = open(REPO + r"\docs\judges\data.js", encoding="utf-8").read()
ol, nl = old.splitlines(), new.splitlines()
print("data.js lines old/new:", len(ol), len(nl))
o, n = json.loads(old[len("window.JUDGES = "):].rstrip().rstrip(";")), json.loads(new[len("window.JUDGES = "):].rstrip().rstrip(";"))
print("top-level keys that differ:", [k for k in o if o[k] != n.get(k) and k != "sections"])
for so, sn in zip(o["sections"], n["sections"]):
    keys = [k for k in so if so[k] != sn.get(k)]
    if keys:
        print(f"section {so['id']}: keys that differ {keys}")
        if "folds" in keys:
            print("  fold names the same:", [f["name"] for f in so["folds"]] == [f["name"] for f in sn["folds"]])
        print("  drawing the same:", so.get("drawing") == sn.get("drawing"), "| short line the same:", so["short"] == sn["short"])
s_o = next(s for s in o["sections"] if s["id"] == "standards")["blocks"]
s_n = next(s for s in n["sections"] if s["id"] == "standards")["blocks"]
print("standards blocks old/new:", len(s_o), len(s_n))
for i, b in enumerate(s_n):
    tag = b.get("text", "")[:60] if b["t"] in ("h", "p") else (b.get("columns") if b["t"] == "table" else b["t"])
    same = b in s_o
    print(f"  {i:2} {b['t']:5} {'same' if same else 'NEW/CHANGED'}  {tag}")
