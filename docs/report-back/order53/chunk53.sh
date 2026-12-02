#!/bin/bash
# Order 53: order 46's chunk46.sh (repo Python by full path, PYTHONPATH = worktree, one pytest process per file)
# with playwright layered on as order 40c's chunk.sh does, so tests/test_adviser_desk_chats_40c.py runs.
# usage: chunk53.sh <worktree> <out.log> <first> <last>
cd "$1"; out="$2"; i=0
PY=/d/Projects/engineering/onyx-hackathon-build/.venv/Scripts/python.exe
export PYTHONPATH="$(pwd -W)" PYTHONIOENCODING=utf-8
for f in tests/test_*.py; do
  i=$((i+1)); { [ $i -lt "$3" ] || [ $i -gt "$4" ]; } && continue
  line=$(timeout 900 uv run --no-project --python $PY --with playwright==1.57.0 python -m pytest -q -p no:cacheprovider "$f" 2>&1 | grep -E "passed|failed|error|skipped|no tests" | tail -1)
  echo "$f | $line" >> "$out"
done
echo "CHUNK DONE $3-$4" >> "$out"
