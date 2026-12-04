#!/bin/bash
# Final order 50 v2, done means 5 (finish): the 6 page-test files that skip without Playwright, run with it
# (as order48/chunk48.sh does). One pytest process per file, one line per file, flushed.
cd "$(dirname "$0")/../../.."
PY=/d/Projects/engineering/onyx-hackathon-build/.venv/Scripts/python.exe
export PYTHONPATH="$(pwd -W)"
for f in tests/test_adviser_desk_chats_40c.py tests/test_case_numbers_63.py tests/test_closed_cases_number_48.py \
         tests/test_fit_screens_65.py tests/test_staff_adviser_layout_57.py tests/test_staff_plain_61.py; do
  line=$(timeout 900 uv run --no-project --python $PY --with playwright==1.57.0 python -m pytest -q -p no:cacheprovider "$f" 2>&1 | grep -E "passed|failed|error|skipped|no tests" | tail -1)
  echo "$f | $line"
done
echo "ALL DONE"
