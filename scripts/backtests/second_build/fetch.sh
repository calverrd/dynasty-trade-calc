#!/bin/bash
# Raw files for the second build, into $SB_RAW: nflverse on GitHub, ffopportunity, DynastyProcess ids. Files already there are kept. Then: python3 fetch_sleeper.py
mkdir -p "$SB_RAW" && cd "$SB_RAW" || exit 1
REL=https://github.com/nflverse/nflverse-data/releases/download
g() { [ -s "$2" ] || { curl -sSfL --retry 4 --retry-delay 3 --max-time 300 -o "$2.tmp" "$1" && mv "$2.tmp" "$2"; } || echo "MISSING $2"; }
g https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv games.csv
g $REL/players/players.csv players.csv
g $REL/draft_picks/draft_picks.csv draft_picks.csv
g https://raw.githubusercontent.com/dynastyprocess/data/master/files/db_playerids.csv db_playerids.csv
for y in $(seq 1999 2026); do g $REL/stats_player/stats_player_week_$y.csv stats_$y.csv; done
for y in $(seq 2012 2026); do g $REL/snap_counts/snap_counts_$y.csv snaps_$y.csv; g $REL/injuries/injuries_$y.csv inj_$y.csv; g https://github.com/ffverse/ffopportunity/releases/download/latest-data/ep_weekly_$y.csv ep_$y.csv; done
g $REL/pbp/play_by_play_2026.csv.gz pbp_2026.csv.gz
