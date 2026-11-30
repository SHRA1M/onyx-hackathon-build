#!/bin/bash
# usage: chunk.sh <out.log> <first> <last>   (1-based file numbers of tests/test_*.py, one pytest process per file)
cd "$(dirname "$0")/../../.."
out="$1"; i=0
for f in tests/test_*.py; do
  i=$((i+1)); [ $i -lt "$2" ] || [ $i -gt "$3" ] && continue
  line=$(uv run pytest -q -p no:cacheprovider "$f" 2>&1 | grep -E "passed|failed|error|skipped|no tests" | tail -1)
  echo "$f | $line" >> "$out"
done
