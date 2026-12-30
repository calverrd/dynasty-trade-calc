"""One row a game: the weather measured during it, and its classes (PLAN.md). Shared by lab.py and inputs.py."""
import numpy as np
import pandas as pd
WIN = pd.Timedelta(minutes=195)          # kickoff to kickoff + 3h15m, as scripts/proj/weather.py (N131)
MM, INCH, COLD_SNOW = 25.4, 12.7, 34     # half an inch of snow = 12.7 mm deep = 1.27 mm of water at 10 to 1; anything falling at 34 °F or colder is snow
CHANCE = r"chance|possib|likely|expect|no rain|earlier|after|ending|in (?:the )?area|forecast|%"   # a note about what might come, or has gone, isn't weather during the game


def load(RAW):
    g = pd.read_csv(f"{RAW}/games.csv", low_memory=False); g = g[(g.game_type == "REG") & g.home_score.notna() & (g.season >= 2000)].copy()
    n = pd.concat([pd.read_csv(f"{RAW}/wx_{y}.csv") for y in range(2000, 2027)])[["game_id", "weather"]]; g = g.merge(n, on="game_id", how="left")
    # 2000-2020: station hours, the game's local time. A reading is the moment it's stamped; the rain in it fell in the hour before
    w = pd.read_csv(f"{RAW}/station_games_weather.csv", low_memory=False); t = pd.read_csv(f"{RAW}/station_games.csv")
    w["t"] = pd.to_datetime(w.TimeMeasure, errors="coerce"); t["ko"] = pd.to_datetime(t.TimeStartGame, errors="coerce"); w = w.merge(t[["game_id", "ko"]], on="game_id")
    now = w[(w.t >= w.ko - pd.Timedelta(minutes=30)) & (w.t <= w.ko + WIN)]; fell = w[(w.t > w.ko) & (w.t <= w.ko + WIN + pd.Timedelta(minutes=45))]
    s = now.groupby("game_id").agg(temp_s=("Temperature", "mean"), wind_s=("WindSpeed", "mean")).join(fell.groupby("game_id").agg(
        rain_s=("Precipitation", lambda x: x.sum(min_count=1)), snow_s=("EstimatedCondition", lambda x: x.astype(str).str.contains("Snow").any())), how="outer")
    s["rain_s"] *= MM; g = g.merge(s, left_on=pd.to_numeric(g.old_game_id, errors="coerce"), right_index=True, how="left").drop(columns="key_0", errors="ignore")
    h = pd.read_csv(f"{RAW}/weather_hist.csv.gz")[["game_id", "rain_mm", "snow_cm", "wind_mph", "temp_f"]]; g = g.merge(h, on="game_id", how="left")
    new = g.season >= 2021
    g["mm"] = g.rain_s.where(~new, g.rain_mm); g["wind_m"] = g.wind_s.where(~new, g.wind_mph); g["temp_m"] = g.temp_s.where(~new, g.temp_f)
    txt = g.weather.fillna("").str.replace(r"Temp:.*", "", regex=True).str.lower(); sure = ~txt.str.contains(CHANCE)
    note_snow = txt.str.contains("snow|flurr|sleet|wintry") & sure
    g["note_rain"] = txt.str.contains("rain|shower|drizzl|storm") & sure & ~note_snow; g["has_note"] = txt.str.strip().ne("")
    fall = g.mm.fillna(0) > 0
    snow = note_snow | g.snow_s.fillna(False).astype(bool) | (g.snow_cm.fillna(0) > 0) | (fall & (g.temp_m <= COLD_SNOW))
    deep = (g.snow_cm.fillna(0) * 10).where(new, (g.mm.fillna(0) * 10))   # mm of snow
    out = g.roof.isin(["outdoors", "open"]); known = out & g.mm.notna() & g.temp_m.notna() & g.wind_m.notna(); dry = known & ~fall & ~snow
    C = {"Heavy rain": known & ~snow & (g.mm >= 6), "Rain": known & ~snow & (g.mm >= 1) & (g.mm < 6), "A little rain": known & ~snow & fall & (g.mm < 1),
         "Heavy snow": known & snow & (deep >= INCH), "Snow": known & snow & (deep < INCH),
         "Wind 20+": known & (g.wind_m >= 20), "Wind 15-19": known & (g.wind_m >= 15) & (g.wind_m < 20), "Wind 10-14": known & (g.wind_m >= 10) & (g.wind_m < 15),
         "20F or colder": dry & (g.temp_m <= 20), "21-32F": dry & (g.temp_m > 20) & (g.temp_m <= 32), "Above 85F": dry & (g.temp_m > 85),
         "Fair": dry & (g.wind_m < 10) & g.temp_m.between(40, 85), "Indoors": g.roof.isin(["dome", "closed"])}
    X = {"Rain 1+ mm, 2000-2017": known & ~snow & (g.mm >= 1) & (g.season <= 2017), "Rain 1+ mm, 2018-2026": known & ~snow & (g.mm >= 1) & (g.season >= 2018),
         "Rain 1+ mm with wind 15+": known & ~snow & (g.mm >= 1) & (g.wind_m >= 15), "Fair, Weeks 14-18": C["Fair"] & (g.week >= 14)}
    f = pd.read_csv(f"{RAW}/weather_hforecast.csv.gz")[["game_id", "rain_mm", "pop_max", "temp_f", "snow_cm"]].add_suffix("_fc").rename(columns={"game_id_fc": "game_id"}); g = g.merge(f, on="game_id", how="left")
    wet = ((g.pop_max_fc >= 50) | (g.rain_mm_fc >= 1)) & (g.snow_cm_fc.fillna(0) == 0) & (g.temp_f_fc > COLD_SNOW)
    X["Rain forecast on game day, 2022-2026"] = out & (g.season >= 2022) & wet
    return g, known, C, X
