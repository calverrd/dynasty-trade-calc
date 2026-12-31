#!/bin/sh
# the one real run
exec ~/draft_lab/venv/bin/python -W ignore "$(dirname "$0")/lab.py" "$(cd "$(dirname "$0")/../../.." && pwd)" ~/more_raw/ftn ~/dec22_raw/pbp ~/more_raw/draft_picks.csv --real
