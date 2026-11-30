"""Order 37, done-means 4: every order 35b freeze log and every after-36 log, chain and replay, on the branch head.
Uses scripts/rerecord_order35.py's own replay_equal (the check order 36 printed). Prints one line per folder, flushed."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "scripts")]
import rerecord_order35 as r35  # noqa: E402
from onyx import audit  # noqa: E402

total = bad = 0
rows = [(part, r35.FOLDERS[part], r35.logs_of(part, r35.RUNS)) for part in r35.PARTS]
for name, part in zip(r35.AFTER_36, ("1b", "1c")):
    rows.append((part, name, sorted(p for p in (r35.RUNS / name).glob("*.jsonl")
                                    if p.name not in r35.NOT_LOGS and not p.name.startswith("server-"))))
for part, folder, logs in rows:
    results = [(audit.verify(p), r35.replay_equal(p, part)) for p in logs]
    wrong = [p.name for p, (ok, eq) in zip(logs, results) if not ok or eq != "equal"]
    total += len(logs); bad += len(wrong)
    print(f"{folder} (part {part}): {len(logs)} logs, chain whole and replay equal {len(logs) - len(wrong)}, "
          f"not {len(wrong)} {wrong or ''}", flush=True)
print(f"ALL: {total} logs, {total - bad} whole and equal, {bad} not", flush=True)
