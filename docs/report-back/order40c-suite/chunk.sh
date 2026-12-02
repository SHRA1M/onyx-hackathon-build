#!/bin/bash
# Final order 40c: order 37's chunk.sh with playwright on the path, so tests/test_adviser_desk_chats_40c.py runs
# (without it, that one file skips). usage: chunk.sh <out.log> <first> <last>, one pytest process per file.
cd "$(dirname "$0")/../../.."
out="$1"; i=0
for f in tests/test_*.py; do
  i=$((i+1)); [ $i -lt "$2" ] || [ $i -gt "$3" ] && continue
  line=$(uv run --with playwright==1.57.0 pytest -q -p no:cacheprovider "$f" 2>&1 | grep -E "passed|failed|error|skipped|no tests" | tail -1)
  echo "$f | $line" >> "$out"
done
