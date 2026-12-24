"""Raw files for lab.py: python3 fetch.py RAW_DIR. Nothing here is committed (public files, about 400 MB while it runs, 120 MB kept)."""
import os, subprocess, sys
import pandas as pd
RAW = sys.argv[1]; os.makedirs(RAW, exist_ok=True)
NFL = "https://github.com/nflverse/nflverse-data/releases/download"
ST = "https://raw.githubusercontent.com/ThompsonJamesBliss/WeatherData/master/data"   # hourly station readings during every game, 2000-2020
LAB = "https://github.com/calverrd/dynasty-trade-calc/releases/download/proj-lab-weather"   # the Projections lab's weather, 2021-2026 (Open-Meteo, CC BY 4.0)


def get(url, name):
    p = os.path.join(RAW, name)
    if not os.path.exists(p):
        subprocess.run(["curl", "-gsfL", "-m", "300", "--retry", "3", "-o", p + ".part", url], check=True); os.replace(p + ".part", p)
    return p


get(f"{NFL}/schedules/games.csv", "games.csv")
for f in ("games_weather.csv", "games.csv"):
    get(f"{ST}/{f}", "station_" + f)
for f in ("weather_hist.csv.gz", "weather_hforecast.csv.gz", "weather_prevrun.csv.gz"):
    get(f"{LAB}/{f}", f)
for y in range(2000, 2027):
    get(f"{NFL}/stats_player/stats_player_week_{y}.csv", f"stats_player_week_{y}.csv")
    get(f"{NFL}/stats_team/stats_team_week_{y}.csv", f"stats_team_week_{y}.csv")
    note = os.path.join(RAW, f"wx_{y}.csv")   # the stadium's own weather note, one a game, from the play-by-play
    if not os.path.exists(note):
        p = get(f"{NFL}/pbp/play_by_play_{y}.parquet", f"pbp_{y}.parquet")
        d = pd.read_parquet(p, columns=["game_id", "season_type", "week", "weather"])
        d[d.season_type == "REG"].groupby("game_id", as_index=False).first().to_csv(note, index=False); os.remove(p)
print("raw files ready:", RAW)
