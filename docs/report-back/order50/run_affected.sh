#!/bin/sh
# Final order 50 v2, done means 5: each test file of fit check 8, one per process, one at a time. One line per file.
cd "$(dirname "$0")/../../.."
PY=/d/Projects/engineering/onyx-hackathon-build/.venv/Scripts/python.exe
for f in $(cat docs/report-back/order50/affected-list.md | tr -d '\r'); do
  line=$(PYTHONPATH=. timeout 900 $PY -m pytest "$f" -q -p no:cacheprovider 2>&1 | tail -1)
  echo "$f: $line"
done
echo "ALL DONE"
