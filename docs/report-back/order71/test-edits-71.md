### helper

Old:
```
UNDONE = _undo_67(_undo_70(_undo_71({sid: s["blocks"] for sid, s in SECTIONS.items()})))
```
New:
```
UNDONE = _undo_67(_undo_70(_undo_71({sid: s["blocks"] for sid, s in SECTIONS.items()})))


def _flat(blocks: list[dict]) -> list[dict]:
    """Final order 71: the blocks with each "more" block's blocks laid in its place."""
    return [x for b in blocks for x in (_flat(b["blocks"]) if b["t"] == "more" else [b])]


_GAPS_FLAT = _flat(SECTIONS["gaps"]["blocks"])
_FOREIGN = _GAPS_FLAT[_GAPS_FLAT.index({"t": "h", "text": W71["F0"]}):]  # final order 71: was section "foreign"
```

### section list: foreign -> merged section

Old:
```
SECTIONS["foreign"]["blocks"]
```
New:
```
_FOREIGN
```

### gaps table columns

Old:
```
    [t] = _tables("gaps", _cols67("W47"))
```
New:
```
    [t] = _tables("gaps", W71["G2"].split(" | "))  # final order 71: the table G2
```

### menu

Old:
```
    assert [s["menu"] for s in PAGE["sections"]] == [
        "Standards", "Error scenarios", "The law followed", "Foreign rules", "Gaps in the law", "Dialect and limits",
        "Figures", "Security", "Knowledge base and search", "Agents and reuse"]
    assert PAGE["menu_break_after"] == 6
```
New:
```
    assert [s["menu"] for s in PAGE["sections"]] == [  # final order 71: two sections become one, M1
        "Standards", "Error scenarios", "The law followed", "Policy gaps and foreign rules", "Dialect and limits",
        "Figures", "Security", "Knowledge base and search", "Agents and reuse"]
    assert PAGE["menu_break_after"] == 5
```

### short lines: the two old sections' lines leave SHORT

Old:
```
    "foreign": "Where UAE law has a gap, this page names the foreign rule that sits beside it. A foreign rule is a design "
               "basis in the code, or in the documents only. {}",
    "gaps": "We found 15 gaps in UAE law for AI customer service. Each one is listed with the UAE clauses nearest to it "
            "and the foreign rules that cover it. When the adviser notes a gap, staff see it beside its answer.",

```
New:
```

```

### short lines: foreign rules from the merged section

Old:
```
    rules = [x for x in b["foreign"] if x["t"] == "rules"][0]
```
New:
```
    rules = [x for x in _FOREIGN if x["t"] == "rules"][0]
```

### short lines: gaps is M2

Old:
```
        "foreign": SHORT["foreign"].format(_one(b["foreign"], "The live adviser answers only from clauses marked VERIFIED")),
        "gaps": SHORT["gaps"],
```
New:
```
        "gaps": W71["M2"],  # final order 71: the merged section's short line
```

### 42b: old gaps section block list

Old:
```
    gone = [i for i in before["gaps"][0]["items"] if i.startswith(("We found 15 gaps in the law.", "It finds 10 of 14"))]
    assert len(gone) == 2
    assert UNDONE["gaps"] == [{"t": "ul", "items": [i for i in before["gaps"][0]["items"] if i not in gone]},
                                          *before["gaps"][1:]]

```
New:
```
    # final order 71: the Gaps section is merged; its list lines left the page (test_71 pins them gone)

```

### 42b: foreign block order

Old:
```
    fb, fn = before["foreign"], _FOREIGN
    fn = _without_68(fn)  # final order 68: its line P0 and its new fold are taken off; the rest is pinned as before
    assert [b["t"] for b in fn] == ["h", "p", "rules", "src", "ul"] and fn[0] == fb[0] and fn[4] == fb[3]
    assert fn[3]["paths"] == ["onyx/data/gaps.json", "kb/manifest.csv", "kb/local-sources.json", "onyx/gate.py"]
```
New:
```
    fb = before["foreign"]  # final order 71: fold 2 of the merged section, P0 and order 68's fold taken off
    fn = [b for b in _FOREIGN[:_FOREIGN.index({"t": "h", "text": W71["H0"]})] if b != {"t": "p", "text": W68["P0"]}]
    assert [b["t"] for b in fn] == ["h", "p", "rules", "p", "src", "ul"] and fn[0] == {"t": "h", "text": W71["F0"]}
    assert fn[5] == fb[3]
    assert fn[4]["paths"] == ["onyx/data/gaps.json", "kb/manifest.csv", "kb/local-sources.json", "onyx/gate.py"]
```

### 42b: break in the merged section

Old:
```
    b = copy.deepcopy(base); [x for x in b["foreign"] if x["t"] == "rules"][0]["rows"][0]["foreign"][0]["tag"] = "in the gate"
```
New:
```
    b = copy.deepcopy(base); [x for x in b["gaps"] if x["t"] == "rules"][0]["rows"][0]["foreign"][0]["tag"] = "in the gate"
```

### 42c: lead line

Old:
```
    [lead] = [b["text"] for b in _without_68(_FOREIGN) if b["t"] == "p"]  # final order 68
```
New:
```
    [lead] = [b["text"] for b in _without_68(_FOREIGN[:_FOREIGN.index({"t": "h", "text": W71["H0"]})])
              if b["t"] == "p" and b["text"] != W71["F1"]]  # final order 68; order 71: F1 and the fold H0 apart
```

### 59: rows 7, 8 mark and row 10 section name

Old:
```
    for n in (6, 7, 8, 10, 11):  # final order 64: W35 and the order's plain words (W45 to W57)
        assert rows[n][3] == W70["W31"] and rows[n][4] == W64[44 + n], n
```
New:
```
    for n in (6, 7, 8, 10, 11):  # final order 64: W35 and the order's plain words (W45 to W57)
        rename = (f'the section "{W71["M1"]}"', 'the section "Gaps in the law"')  # final order 71, step 5 B
        assert rows[n][3] == (W71["D1"] if n in (7, 8) else W70["W31"]), n  # final order 71: rows 7, 8 are D1
        assert rows[n][4].replace(*rename) == W64[44 + n], n
```

### 64: W64[54] names the merged section

Old:
```
    for n in [n for n in range(1, 58) if not (n <= 29 or 32 <= n <= 37)]:  # final order 70 replaced W1 to W29, W32 to W37
        assert json.dumps(W64[n], ensure_ascii=False)[1:-1] in text, n
```
New:
```
    for n in [n for n in range(1, 58) if not (n <= 29 or 32 <= n <= 37)]:  # final order 70 replaced W1 to W29, W32 to W37
        want = W64[n].replace('the section "Gaps in the law"', f'the section "{W71["M1"]}"')  # final order 71, 5 B
        assert json.dumps(want, ensure_ascii=False)[1:-1] in text, n
```

### 64: marks of rows 7, 8

Old:
```
    assert [n for n in rows if marks[n] == W70["W31"]] == [6, 7, 8, 10, 11]  # final order 70: W31 to W33
```
New:
```
    assert [n for n in rows if marks[n] == W70["W31"]] == [6, 10, 11]  # final order 70: W31 to W33
    assert [n for n in rows if marks[n] == W71["D1"]] == [7, 8]  # final order 71: recorded test chats
```

### 67: the old Gaps section's words

Old:
```
    for key, text in W67.items():
        if key in replaced_70:
            continue
```
New:
```
    replaced_71 = {"W37", "W43", "W45", "W46", "W47"}  # final order 71: the Gaps section's lines; pinned gone by test_71
    for key, text in W67.items():
        if key in replaced_70 or key in replaced_71:
            continue
```

### 70: W42 replaced

Old:
```
    for key, text in W70.items():
        if key in ("W3", "W37"):
```
New:
```
    for key, text in W70.items():
        if key == "W42":
            continue  # final order 71: the fingerprint line is replaced by D9 and D10 (pinned gone by test_71)
        if key in ("W3", "W37"):
```

### 42c: rules columns

Old:
```
    assert rules["columns"] == ["Gap", "Nearest UAE clauses", "Foreign rules that cover it"]
```
New:
```
    assert rules["columns"] == W71["F2"].split(" | ")  # final order 71: the columns F2
```

### 64: row 10 names the merged section

Old:
```
    assert [rows[n][4] for n in range(1, 14)] == [W64[n] for n in range(45, 58)]
```
New:
```
    rename = (f'the section "{W71["M1"]}"', 'the section "Gaps in the law"')  # final order 71, step 5 B
    assert [rows[n][4].replace(*rename) for n in range(1, 14)] == [W64[n] for n in range(45, 58)]
```

### 68: the fold heading H0

Old:
```
    i = next((n for n, b in enumerate(out) if b == {"t": "h", "text": W68["H1"]}), len(out))
    return out[:i]
```
New:
```
    i = next((n for n, b in enumerate(out) if b in ({"t": "h", "text": W68["H1"]}, {"t": "h", "text": W71["H0"]})),
             len(out))  # final order 71: the fold's heading is H0
    return out[:i]
```

### 68: the fold heading H0 (2)

Old:
```
    return blocks[blocks.index({"t": "h", "text": W68["H1"]}):]
```
New:
```
    return blocks[blocks.index({"t": "h", "text": W71["H0"]}):]  # final order 71: the fold's heading is H0
```

### 68: block order of the merged section

Old:
```
    first = next(n for n, b in enumerate(blocks) if b["t"] in ("rules", "table"))
    assert blocks[first]["t"] == "rules" and blocks[first - 1] == {"t": "p", "text": W68["P0"]}
    assert [b["t"] for b in blocks] == ["h", "p", "p", "rules", "src", "ul", "h", "p", "p", "table", "p", "src"]
    assert [f["name"] for f in SECTIONS["foreign"]["folds"]] == [blocks[0]["text"], W68["H1"]]  # the fold takes H1
```
New:
```
    first = next(n for n, b in enumerate(blocks) if b["t"] in ("rules", "table"))
    # final order 71: F1 above the table; the lead line and P0 behind the button F3, after it; H4's lines after H3's table
    assert blocks[first]["t"] == "rules" and blocks[first - 1] == {"t": "p", "text": W71["F1"]}
    assert blocks[first + 2] == {"t": "p", "text": W68["P0"]}
    assert [b["t"] for b in blocks] == ["h", "p", "rules", "p", "p", "src", "ul", "h", "p", "p", "table", "p", "p", "src"]
    assert [f["name"] for f in SECTIONS["gaps"]["folds"]] == [W71["G0"], W71["F0"], W71["H0"]]
```

### 68: the fold's lines and columns

Old:
```
    assert [b.get("text") for b in fold if b["t"] in ("h", "p")] == [W68["H1"], W68["P1"], W68["P2"], W68["P3"]]
    assert fold[-1]["paths"] == ["kb/manifest.csv", "onyx/gate.py", "onyx/live.py", "onyx/data/mandates.json"]
    [t] = [b for b in fold if b["t"] == "table"]
    assert t["columns"] == C68 and len(C68) == 5
```
New:
```
    # final order 71: H0, H1, H2, then H5 and H6 behind the button H4; the columns H3
    assert [b.get("text") for b in fold if b["t"] in ("h", "p")] == [W71[k] for k in ("H0", "H1", "H2", "H5", "H6")]
    assert fold[-1]["paths"] == ["kb/manifest.csv", "onyx/gate.py", "onyx/live.py", "onyx/data/mandates.json"]
    [t] = [b for b in fold if b["t"] == "table"]
    assert t["columns"] == W71["H3"].split(" | ") and len(C68) == 5
```

### 68: links are a list

Old:
```
    assert t["links"]["col"] == 0
    for n, (parts, doc) in enumerate(zip(t["links"]["rows"], rows), 1):
```
New:
```
    assert t["links"][0]["col"] == 0  # final order 71: links in two columns, column 1's first
    for n, (parts, doc) in enumerate(zip(t["links"][0]["rows"], rows), 1):
```
