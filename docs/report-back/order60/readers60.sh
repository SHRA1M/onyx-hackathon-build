#!/usr/bin/env bash
# Final order 60, done means 5: every test file that reads a changed file (chat.js, page.css, page_text.json, the
# pages folder), one pytest process per file, one line each, written as it goes.
cd "$(dirname "$0")/../../.."
PY=/d/Projects/engineering/onyx-hackathon-build/.venv/Scripts/python.exe
LOG=docs/report-back/order60/readers.log
: > "$LOG"
while read -r f; do
  start=$(date +%s)
  last=$(PYTHONPATH=. timeout 900 $PY -X utf8 -m pytest -q -p no:cacheprovider "$f" 2>&1 | grep -E "passed|failed|error|skipped|no tests ran" | tail -1)
  echo "$f: $last ($(( $(date +%s) - start )) s)" >> "$LOG"
done < docs/report-back/order60/readers-files.txt
echo "all done" >> "$LOG"
