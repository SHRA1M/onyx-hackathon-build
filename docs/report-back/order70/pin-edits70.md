# Test pin edits, old and new
```
--- OLD
    i = blocks.index({"t": "h", "text": "ITU's reference code"})
    return blocks
+++ NEW
    i = blocks.index({"t": "h", "text": W70["W44a"]})  # final order 70: the heading in first-grade words
    return blocks

--- OLD
        _cols67("W20"),  # final order 67, step 2: the third row in plain words
+++ NEW
        _cols70("W49"),  # final order 70, step 2: the third row in first-grade words

--- OLD
    assert blocks[i + 1] == {"t": "p", "text": W64[32]}  # final order 64: W32 replaces W4
    t = blocks[i + 2]
    assert t["t"] == "table" and t["columns"] == [W67["W1"], W67["W2"], W59[5], W64[33], W64[34]]  # final order 67
+++ NEW
    assert blocks[i + 1] == {"t": "p", "text": W70["W28"]}  # final order 70: W28 replaces order 64's W32
    t = blocks[i + 2]
    assert t["t"] == "table" and t["columns"] == [W67["W1"], W67["W2"], W59[5], W70["W29"], W70["W30"]]  # order 70

--- OLD
        assert rows[n][3] == W64[37] and rows[n][4], n
    assert {n: rows[n][3] for n in (1, 13)} == {1: W64[36], 13: W64[36]}
+++ NEW
        assert rows[n][3] == W70["W33"] and rows[n][4], n  # final order 70: W31 to W33 replace W64[35] to W64[37]
    assert {n: rows[n][3] for n in (1, 13)} == {1: W70["W32"], 13: W70["W32"]}

--- OLD
        assert rows[n][3] == W64[35] and rows[n][4] == W64[44 + n], n
+++ NEW
        assert rows[n][3] == W70["W31"] and rows[n][4] == W64[44 + n], n

--- OLD
    for n in range(1, 58):
        assert json.dumps(W64[n], ensure_ascii=False)[1:-1] in text, n
+++ NEW
    for n in [n for n in range(1, 58) if not (n <= 29 or 32 <= n <= 37)]:  # final order 70 replaced W1 to W29, W32 to W37
        assert json.dumps(W64[n], ensure_ascii=False)[1:-1] in text, n

--- OLD
    assert blocks[1] == {"t": "p", "text": W64[1]}
    t = blocks[2]
    assert t["columns"] == [W64[2], W64[3], W64[4], W64[5]] and len(t["rows"]) == 8
+++ NEW
    assert blocks[1] == {"t": "p", "text": W70["W2"]}  # final order 70: W2, columns W3, cells W4 to W27
    t = blocks[2]
    assert t["columns"] == _cols70("W3") and len(t["rows"]) == 8

--- OLD
        assert row[:3] == [W64[6 + i], W64[14 + i], W64[22 + i]], i
+++ NEW
        assert row[:3] == [W70[f"W{4 + i}"], W70[f"W{12 + i}"], W70[f"W{20 + i}"]], i

--- OLD
    assert [n for n in rows if marks[n] == W64[35]] == [6, 7, 8, 10, 11]
    assert [n for n in rows if marks[n] == W64[36]] == [1, 13]
    assert [n for n in rows if marks[n] == W64[37]] == [2, 3, 4, 5, 9, 12]
+++ NEW
    assert [n for n in rows if marks[n] == W70["W31"]] == [6, 7, 8, 10, 11]  # final order 70: W31 to W33
    assert [n for n in rows if marks[n] == W70["W32"]] == [1, 13]
    assert [n for n in rows if marks[n] == W70["W33"]] == [2, 3, 4, 5, 9, 12]

--- OLD
    for key, text in W67.items():
        if key in column_lines:
+++ NEW
    replaced_70 = {"W3", "W4", "W5", "W6", "W8", "W9", "W10", "W11", "W12", "W13", "W15", "W16", "W17", "W18a", "W20",
                   "W22", "W23", "W24", "W25", "W26"}  # final order 70 replaced these; pinned gone by test_70_...
    for key, text in W67.items():
        if key in replaced_70:
            continue
        if key in column_lines:

--- OLD
    col = t["columns"].index(W64[5])
+++ NEW
    col = t["columns"].index(_cols70("W3")[3])  # final order 70: the column's new name

```
