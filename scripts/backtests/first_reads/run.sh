#!/bin/sh
# the run that counts (Dec 31; the first read a wrong draft file, PLAN.md)
exec ~/draft_lab/venv/bin/python -W ignore "$(dirname "$0")/lab.py" "$(cd "$(dirname "$0")/../../.." && pwd)" ~/more_raw/ftn ~/dec22_raw/pbp ~/draft_lab/raw/draft_picks.csv --real
