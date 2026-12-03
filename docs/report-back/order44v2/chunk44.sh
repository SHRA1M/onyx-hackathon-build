#!/bin/bash
# Final order 44 v2 (copy of order 55's chunk55.sh): the full suite in this worktree, one pytest process per tests/test_*.py file, the main folder's
# Python with playwright laid over it (so test_adviser_desk_chats_40c.py runs). usage: chunk44.sh <out.log> <first> <last>
cd "$(dirname "$0")/../../.."
out="$1"; i=0
PY=/d/Projects/engineering/onyx-hackathon-build/.venv/Scripts/python.exe
export PYTHONPATH="$(pwd -W)"
for f in tests/test_*.py; do
  i=$((i+1)); { [ $i -lt "$2" ] || [ $i -gt "$3" ]; } && continue
  line=$(timeout 900 uv run --no-project --python "$PY" --with playwright==1.57.0 python -m pytest -q -p no:cacheprovider "$f" 2>&1 | grep -E "passed|failed|error|skipped|no tests" | tail -1)
  echo "$f | $line" >> "$out"
done
echo "CHUNK DONE $2-$3" >> "$out"
