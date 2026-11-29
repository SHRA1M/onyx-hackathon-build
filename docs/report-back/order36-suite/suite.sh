#!/bin/bash
# usage: suite.sh <out.log> [ignore-file]
cd "$(dirname "$0")/../../.."
out="$1"; ign="$2"; : > "$out"
for f in tests/test_*.py; do
  [ "$f" = "$ign" ] && continue
  line=$(uv run pytest -q -p no:cacheprovider "$f" 2>&1 | grep -E "passed|failed|error|skipped|no tests" | tail -1)
  echo "$f | $line" >> "$out"
done
echo "DONE" >> "$out"
