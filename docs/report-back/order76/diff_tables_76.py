"""Final order 76, done means 2: every chain line of order 75's table beside order 76's, by story, step and number.
usage: uv run python docs/report-back/order76/diff_tables_76.py   No model call. SYNTHETIC operator and numbers."""

from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def lines(path: Path) -> dict[tuple[str, str, str], str]:
    out, story, step = {}, "", ""
    for row in path.read_text(encoding="utf-8").splitlines():
        if row.startswith("## The reasons table"):
            break
        if row.startswith("## "):
            story = row[3:]
        elif row.startswith("### "):
            step = row[4:]
        elif m := re.match(r"\| (\d+) \| (.*?) \| .* \|$", row):
            out[(story, step, m.group(1))] = m.group(2)
    return out


before, after = lines(HERE.parent / "order75" / "chain-lines.md"), lines(HERE / "chain-lines.md")
changed = [k for k in after if before.get(k) != after[k]]
gone = [k for k in before if k not in after]
for k in changed:
    print(f"{k[0]}, {k[1]}, line {k[2]}\n  before: {before.get(k, '(no line)')}\n  after:  {after[k]}")
for k in gone:
    print(f"{k[0]}, {k[1]}, line {k[2]} gone: {before[k]}")
print(f"chain lines before: {len(before)}, after: {len(after)}, changed: {len(changed)} "
      f"(of them new lines: {sum(k not in before for k in changed)}), gone: {len(gone)}")
