#!/bin/bash
# January 10 grading run (shadow): PropLine Phase 3 and the short-lead WR rain grade on 2026 Weeks 15-18.
# Run after Week 18 is final and data/ has refreshed. RAW_DIR needs games.csv, db_playerids.csv and nflverse's
# stats_<season>.csv for 2023-2026 (scripts/proj/build_proj.py's cache, or the nflverse release files).
# usage: bash scripts/backtests/jan_grade/run_jan10.sh RAW_DIR
set -euo pipefail
RAW="${1:?RAW_DIR}"; REPO="$(cd "$(dirname "$0")/../../.." && pwd)"; OUT="$REPO/scripts/backtests/jan_grade/out"
mkdir -p "$OUT"
python3 -I "$REPO/tests/proj/test_jan_graders.py"
for w in 15 16 17 18; do
  f="$REPO/data/propslog/2026-w$w.json.gz"
  if [ ! -f "$f" ]; then echo "Week $w: no props log"; continue; fi
  python3 -I "$REPO/tests/proj/check_props_match.py" "$f" "$RAW/db_playerids.csv" "$REPO/data/sleeper-names.json" || echo "Week $w: props id match below the 98% bar (names above)"
done
python3 -I "$REPO/scripts/backtests/jan_grade/grade_props.py" "$REPO" "$RAW" 2026 15-18 "$OUT/props_2026_w15_18.txt"
python3 -I "$REPO/scripts/backtests/jan_grade/grade_rain.py" "$REPO" "$RAW" 2026 15-18 "$OUT/rain_2026_w15_18.txt"
