#!/usr/bin/env bash
# Final order 44 v2, step 6: the walk scripts fit check 5 named, on the mock, one after another; each last line printed.
cd "$(dirname "$0")/../../.."
PY=/d/Projects/engineering/onyx-hackathon-build/.venv/Scripts/python.exe
OUT=docs/report-back/order44v2/walks
mkdir -p "$OUT"
LOGS="$TEMP/walks44-$(date +%s)"
for s in shots_adviser_desk_40 shots_bigger_pages_38 shots_close_case_46 shots_closed_cases_48 shots_handover_38b \
         walk_adviser_desk_chats_40c walk_beside_gap_36 walk_held_answer_36 walk_look_mic walk_site_door_41 walk_words_buttons walk_four_tabs_44; do
  mkdir -p "$LOGS/$s"
  start=$(date +%s)
  PYTHONPATH=. timeout 600 uv run --no-project --python $PY --with playwright==1.57.0 python -X utf8 scripts/$s.py --logs "$LOGS/$s" > "$OUT/$s.log" 2>&1
  code=$?
  echo "$s exit $code ($(( $(date +%s) - start )) s): $(grep -v '^\s*$' "$OUT/$s.log" | tail -1 | cut -c1-300)"
done
echo "all walks done"
