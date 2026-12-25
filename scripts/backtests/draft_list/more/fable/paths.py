"""Where things are for these scripts. Set RAW (nflverse stats_player_week_YYYY.csv and draft_picks.csv) and DP (a clone of
github.com/dynastyprocess/data with its history) in the environment. Everything else is in the repo."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.abspath(os.path.join(HERE, "..", "..", "..")); ROOT = os.path.abspath(os.path.join(BT, "..", ".."))
RAW = os.environ.get("RAW", "RAW"); DP = os.environ.get("DP", "DP")
