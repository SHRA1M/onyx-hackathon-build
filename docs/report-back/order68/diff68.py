"""Order 68, step 3: the data.js diff by script. Old = HEAD's docs/judges/data.js; new = the built file."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, "tests")
REPO = Path(".")
old_t = subprocess.run(["git", "show", "HEAD:docs/judges/data.js"], capture_output=True, text=True, encoding="utf-8").stdout
new_t = (REPO / "docs/judges/data.js").read_text(encoding="utf-8")
load = lambda t: json.loads(t[len("window.JUDGES = "):-2])
old, new = load(old_t), load(new_t)
for k in sorted(set(old) | set(new)):
    if k != "sections" and old.get(k) != new.get(k):
        print(f"[top] {k}: changed\n    old: {old.get(k)}\n    new: {new.get(k)}")
import test_judges_42 as T
for so, sn in zip(old["sections"], new["sections"]):
    for key in sorted(set(so) | set(sn)):
        if so.get(key) == sn.get(key):
            continue
        if sn["id"] == "foreign" and key == "blocks":
            same = T._without_68(sn["blocks"]) == so["blocks"]
            added = [b for b in sn["blocks"] if b not in so["blocks"]]
            print(f"[foreign] blocks: without order 68's blocks equal to old: {same}; blocks added: {len(added)}: "
                  + ", ".join(b["t"] + (":" + b["text"][:40] if "text" in b else "") for b in added))
        elif sn["id"] == "foreign" and key == "folds":
            print(f"[foreign] folds old: {[(f['name'], f['heading'], f['blocks']) for f in so['folds']]}")
            print(f"[foreign] folds new: {[(f['name'], f['heading'], f['blocks']) for f in sn['folds']]}")
        else:
            print(f"[OTHER] {sn['id']}.{key} changed")
print("[sections] other sections changed: " + str(sum(so != sn for so, sn in zip(old["sections"], new["sections"])
                                                      if sn["id"] != "foreign")))
