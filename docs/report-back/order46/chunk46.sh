#!/bin/bash
# usage: chunk46.sh <worktree> <out.log> <first> <last>  one pytest process per tests/test_*.py file
cd "$1"; out="$2"; i=0
PY=/d/Projects/engineering/onyx-hackathon-build/.venv/Scripts/python.exe
export PYTHONPATH="$(pwd -W)"
for f in tests/test_*.py; do
  i=$((i+1)); { [ $i -lt "$3" ] || [ $i -gt "$4" ]; } && continue
  line=$(timeout 900 $PY -m pytest -q -p no:cacheprovider "$f" 2>&1 | grep -E "passed|failed|error|skipped|no tests" | tail -1)
  echo "$f | $line" >> "$out"
done
echo "CHUNK DONE $3-$4" >> "$out"
