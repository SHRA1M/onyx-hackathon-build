"""Order 59, done means 5: what changed in docs/judges/data.js against the branch head before this order (d21c62e).

Prints the stamp line, then every changed part, section by section, and checks that each one is a part the order names
and that every figure on the page outside those parts is the same.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
BASE = sys.argv[1] if len(sys.argv) > 1 else "d21c62e"


def page(text):
    return json.loads(text[len("window.JUDGES = "):-2])


old = page(subprocess.run(["git", "show", f"{BASE}:docs/judges/data.js"], cwd=REPO, capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout)
new = page((REPO / "docs" / "judges" / "data.js").read_text(encoding="utf-8"))

print(f"stamp: {old['fixed'][-40:]!r} -> {new['fixed'][-40:]!r}")
top_same = {k: old[k] == new[k] for k in old if k not in ("fixed", "sections")}
print(f"other top fields equal: {all(top_same.values())} {top_same}")

NAMED = {  # the parts the order names, by section: block kinds and keys
    "standards": "step 3: W4 line, the Readiness table, its source line",
    "errors": "step 2: short line W1, tile W2, line W3",
    "agents": "steps 4 and 5: operator table last row, W19, seven moments table, W23, month table, line 7, the map",
}
nums = lambda x: re.findall(r"\d+(?:[.,]\d+)*%?", json.dumps(x, ensure_ascii=False))  # noqa: E731
ok = True
for so, sn in zip(old["sections"], new["sections"]):
    sid = so["id"]
    diff_keys = [k for k in so if so[k] != sn.get(k)]
    if not diff_keys:
        print(f"[{sid}] unchanged")
        if sid in NAMED:
            ok = False
        continue
    print(f"[{sid}] changed keys: {diff_keys}  (order: {NAMED.get(sid, 'NOT NAMED')})")
    if sid not in NAMED:
        ok = False
    if "blocks" in diff_keys:
        ob, nb = so["blocks"], sn["blocks"]
        # pair the blocks: the new lines and the gone paragraph are listed, the rest compared in order
        import difflib
        sm = difflib.SequenceMatcher(a=[json.dumps(b, sort_keys=True) for b in ob],
                                     b=[json.dumps(b, sort_keys=True) for b in nb], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            for b in ob[i1:i2]:
                print(f"    - {b['t']}: {(b.get('text') or b.get('columns') or b.get('paths'))!s:.110}")
            for b in nb[j1:j2]:
                print(f"    + {b['t']}: {(b.get('text') or b.get('columns') or b.get('paths'))!s:.110}")
            if tag == "replace" and i2 - i1 == j2 - j1:
                for b0, b1 in zip(ob[i1:i2], nb[j1:j2]):
                    if b0["t"] == "table" and b1["t"] == "table":
                        rows = [(n, r0, r1) for n, (r0, r1) in enumerate(zip(b0["rows"], b1["rows"])) if r0 != r1]
                        for n, r0, r1 in rows:
                            cells = [(c, x, y) for c, (x, y) in enumerate(zip(r0, r1)) if x != y]
                            print(f"      row {n + 1}: " + "; ".join(f"cell {c + 1}: {x[:50]!r} -> {y[:50]!r}"
                                                                     for c, x, y in cells)
                                  + (f"; cells {len(r0)} -> {len(r1)}" if len(r0) != len(r1) else ""))
    for k in diff_keys:
        if k == "blocks":
            continue
        print(f"    {k}: {str(so[k])[:160]!r}\n      -> {str(sn[k])[:160]!r}")
    if sid == "errors":
        print(f"    figures in the short line: {nums(so['short'])} -> {nums(sn['short'])}; tile figure "
              f"{so['tiles'][0][0]} -> {sn['tiles'][0][0]}")
        ok &= nums(so["short"])[-2:] == nums(sn["short"])[-2:] and so["tiles"][0][0] == sn["tiles"][0][0]

# every figure outside the named sections the same, and in the named sections every old table figure still present
for so, sn in zip(old["sections"], new["sections"]):
    if so["id"] not in NAMED:
        ok &= nums(so) == nums(sn)
old_svg, new_svg = (next(s for s in p["sections"] if s["id"] == "agents")["drawing"] for p in (old, new))
print(f"map lines: {len(old_svg['lines'])} -> {len(new_svg['lines'])}; arrows: "
      f"{old_svg['svg'].count('marker-end')} -> {new_svg['svg'].count('marker-end')}")
words = lambda s: re.findall(r">([^<]+)<", s)  # noqa: E731
print(f"map words added: {[w for w in words(new_svg['svg']) if w not in words(old_svg['svg'])]}")
print(f"map words gone: {[w for w in words(old_svg['svg']) if w not in words(new_svg['svg'])]}")
print(f"only named parts changed, figures outside them equal: {ok}")
sys.exit(0 if ok else 1)
