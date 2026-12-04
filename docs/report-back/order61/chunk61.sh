#!/bin/bash
# Final order 61 (copy of order 57's chunk57.sh): every test file that reads a changed file, listed in
# files-to-run.txt, one pytest process per file, the main folder's Python with playwright laid over it.
# usage: chunk61.sh <out.log>
cd "$(dirname "$0")/../../.."
out="$1"
PY=/d/Projects/engineering/onyx-hackathon-build/.venv/Scripts/python.exe
export PYTHONPATH="$(pwd -W)" PYTHONIOENCODING=utf-8
for f in $(grep "^tests/" docs/report-back/order61/files-to-run.txt); do
  line=$(timeout 900 uv run --no-project --python "$PY" --with playwright==1.57.0 python -m pytest -q -p no:cacheprovider "$f" 2>&1 | grep -E "passed|failed|error|skipped|no tests" | tail -1)
  echo "$f | $line" >> "$out"
done
echo "CHUNK DONE" >> "$out"
