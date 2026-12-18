#!/usr/bin/env python3
"""Stage 1 weather lab, data step: game-window weather for every regular-season game 2021-2026 (Open-Meteo's free
Archive API, no key), written to OUT_DIR/weather_hist.csv.gz (+ .parquet when pyarrow is there). Read-only on the repo.

Three sources, same window and stadium (each written to its own file):
  realized  archive-api.open-meteo.com/v1/archive (ERA5): what the weather was            -> weather_hist.csv.gz
  hforecast historical-forecast-api.open-meteo.com/v1/forecast: archived forecasts, BUT stitched from the first few hours
            of each model run (short lead), so near-realized, not a pregame forecast; adds precipitation_probability
                                                                                             -> weather_hforecast.csv.gz
  prevrun   previous-runs-api.open-meteo.com/v1/forecast: the same models at fixed leads of 1 and 2 days (GFS from 2021,
            the rest from 2024): the zero-lookahead pregame test           -> weather_prevrun.csv.gz
Window: kickoff (nflverse gameday + gametime, US Eastern) to kickoff + 3h15m; the hourly rows whose hour overlaps it.
Per game: rain_mm (sum of hourly rain), snow_cm (sum of hourly snowfall), wind_mph (mean sustained 10 m wind; gusts left
out on purpose), temp_f (mean), n_hours, plus nflverse's own roof / wind / temp for comparison and this lookup's roof.
Every game is fetched, indoor ones too (cheap, and the lab decides what counts as indoor). Runs on GitHub Actions
(.github/workflows/proj-weather-lab.yml) because the lab workspace can't reach the host.

usage: python scripts/backtests/proj_weather_lab/fetch_weather.py GAMES_CSV OUT_DIR
"""
import gzip, json, os, sys, time, http.client, ssl, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import pandas as pd

GAMES, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "stadiums.json")))
API = {"realized": "https://archive-api.open-meteo.com/v1/archive", "hforecast": "https://historical-forecast-api.open-meteo.com/v1/forecast",
       "prevrun": "https://previous-runs-api.open-meteo.com/v1/forecast"}
if os.environ.get("OM_TEST_BASE"): API = {k: os.environ["OM_TEST_BASE"] + "/" + k for k in API}   # e.g. http://127.0.0.1:8891   # tests: a local mock server
BASE = ["rain", "snowfall", "wind_speed_10m", "temperature_2m"]   # 4 variables: the free tier weighs requests by variables and days
HOURLY = {"realized": BASE, "hforecast": BASE + ["precipitation_probability"],
          "prevrun": [f"{v}_previous_day{d}" for d in (1, 2) for v in BASE]}
WHICH = (sys.argv[3].split(",") if len(sys.argv) > 3 else ["realized", "hforecast", "prevrun"])
SEASONS = range(2021, 2027)   # the lab's window (PLAN.md): the seasons the walk-forward panel scores
ET = ZoneInfo("America/New_York")

g = pd.read_csv(GAMES, low_memory=False)
g = g[(g.game_type == "REG") & g.season.isin(SEASONS)].copy()
g["sid"] = [S["by_name"].get(n, i) for i, n in zip(g.stadium_id, g.stadium)]
miss = sorted(set(g.sid) - set(S["ids"]))
if miss: sys.exit(f"stadiums missing from stadiums.json: {miss}")
g["ko_utc"] = [datetime.strptime(f"{d} {t}", "%Y-%m-%d %H:%M").replace(tzinfo=ET).astimezone(timezone.utc) for d, t in zip(g.gameday, g.gametime)]
now = datetime.now(timezone.utc)
played = g[g.ko_utc < now - timedelta(days=2)]   # the archive lags a few days behind
print(f"{len(g)} regular-season games {min(SEASONS)}-{max(SEASONS)}; {len(played)} at least 2 days old (fetched)")

STREAK = [0]   # consecutive 429s: three in a row = the hour / day quota is spent; the source stops and publishes what it has
CONN = {}      # (Dec 17, third version) one kept-alive HTTPS connection per host: the second run lost 32 requests to TLS
               # handshake timeouts (60 s each), opening a new connection for every game
def _conn(host, fresh=False):
    if fresh or host not in CONN:
        try: CONN[host].close()
        except Exception: pass
        CONN[host] = (http.client.HTTPConnection(host, timeout=30) if host.startswith("127.") else
                      http.client.HTTPSConnection(host, timeout=30, context=ssl.create_default_context()))
    return CONN[host]
def fetch(src, lat, lon, start, end, tries=5):
    q = urllib.parse.urlencode(dict(latitude=lat, longitude=lon, start_date=start, end_date=end, timezone="GMT",
                                    hourly=",".join(HOURLY[src]), wind_speed_unit="mph", temperature_unit="fahrenheit", precipitation_unit="mm"))
    u = urllib.parse.urlparse(API[src]); host = u.netloc
    for k in range(tries):
        try:
            c = _conn(host, fresh=k > 0)
            c.request("GET", f"{u.path}?{q}", headers={"User-Agent": "dynasty-trade-calc weather lab", "Connection": "keep-alive"})
            r = c.getresponse(); body = r.read()
            if r.status == 200: STREAK[0] = 0; return json.loads(body)
            print(f"  retry {k + 1}: HTTP {r.status}", flush=True)
            if r.status == 429:
                STREAK[0] += 1
                if STREAK[0] >= 3: return "quota"
                time.sleep(65)
            else: time.sleep(3 * (k + 1))
        except Exception as e:
            print(f"  retry {k + 1}: {type(e).__name__}: {e}", flush=True); time.sleep(3 * (k + 1))
    return None

OUTNAME = {"realized": "weather_hist", "hforecast": "weather_hforecast", "prevrun": "weather_prevrun"}
def agg(w):
    """Window sums (rain mm, snowfall cm, precipitation mm), means (wind mph, temp F) and the max precipitation
    probability, for every variable the source returned (prevrun: one set per lead, suffix _d1 / _d2)."""
    out = {}
    for c in w.columns:
        if c in ("time", "t"): continue
        base, suf = (c.split("_previous_day")[0], "_d" + c.split("_previous_day")[1]) if "_previous_day" in c else (c, "")
        x = pd.to_numeric(w[c], errors="coerce")
        name = {"rain": "rain_mm", "snowfall": "snow_cm", "precipitation": "precip_mm", "wind_speed_10m": "wind_mph",
                "temperature_2m": "temp_f", "precipitation_probability": "pop_max"}.get(base, base) + suf
        if not len(w) or x.isna().all(): out[name] = None
        elif base in ("rain", "snowfall", "precipitation"): out[name] = round(float(x.sum()), 2)
        elif base == "precipitation_probability": out[name] = round(float(x.max()), 0)
        else: out[name] = round(float(x.mean()), 1)
    return out

bad = []
for src in WHICH:
    played_src = played[played.ko_utc >= datetime(2022, 1, 1, tzinfo=timezone.utc)] if src == "hforecast" else played
    rows, calls, failed = [], 0, []
    todo = played_src[[S["ids"][x][2] != "dome" for x in played_src.sid]]   # fixed roofs need no weather (the lab zeroes them)
    print(f"[{src}] {len(todo)} games to fetch (fixed-roof domes skipped)", flush=True)
    for gid, grp in todo.groupby("game_id"):   # one game a request: its own date(s), about one call on the free tier
        sid = grp.sid.iloc[0]; lat, lon, _ = S["ids"][sid]
        start = grp.ko_utc.iloc[0].strftime("%Y-%m-%d"); end = (grp.ko_utc.iloc[0] + timedelta(hours=3, minutes=15)).strftime("%Y-%m-%d")
        d = fetch(src, lat, lon, start, end); calls += 1
        if d == "quota": print(f"[{src}] rate limit hit 3 times in a row after {calls} calls: stopping this source (partial file)", flush=True); failed.append("quota"); break
        if calls % 50 == 0: print(f"[{src}] {calls} calls, {len(rows)} games, {len(failed)} failed", flush=True)
        if calls % 200 == 0: pd.DataFrame(rows).to_csv(os.path.join(OUT, OUTNAME[src] + ".partial.csv.gz"), index=False, compression="gzip")
        time.sleep(0 if os.environ.get("OM_TEST_BASE") else 0.2)   # about 5 a second, well inside the free tier's limits
        if not d or "hourly" not in d: failed.append(gid); continue
        H = pd.DataFrame(d["hourly"]); H["t"] = pd.to_datetime(H.time).dt.tz_localize("UTC")
        for r in grp.itertuples():
            a, b = r.ko_utc, r.ko_utc + timedelta(hours=3, minutes=15)
            w = H[(H.t + pd.Timedelta(hours=1) > a) & (H.t < b)]   # hour rows [t, t+1h) that overlap the window
            rows.append(dict(game_id=r.game_id, season=r.season, week=r.week, home_team=r.home_team, away_team=r.away_team, sid=sid,
                             roof_lookup=S["ids"][sid][2], roof_nflverse=r.roof, wind_nflverse=r.wind, temp_nflverse=r.temp,
                             ko_utc=a.strftime("%Y-%m-%dT%H:%MZ"), n_hours=len(w),
                             **agg(w)))
    W = pd.DataFrame(rows)
    os.makedirs(OUT, exist_ok=True)
    W.to_csv(os.path.join(OUT, OUTNAME[src] + ".csv.gz"), index=False, compression="gzip")
    try: W.to_parquet(os.path.join(OUT, OUTNAME[src] + ".parquet"), index=False); pq = "and .parquet"
    except Exception as e: pq = f"(no parquet: {e})"
    dis = W[((W.roof_lookup == "dome") & ~W.roof_nflverse.isin(["dome", "closed"])) | ((W.roof_lookup == "open") & W.roof_nflverse.isin(["dome", "closed"]))]
    print(f"[{src}] {len(W)} games written {pq}; {calls} API calls; failed games: {len(failed)}")
    print(f"roof disagreements (lookup vs nflverse): {len(dis)}: " + "; ".join(f"{r.game_id} {r.sid} lookup {r.roof_lookup} nflverse {r.roof_nflverse}" for r in dis.itertuples()))
    o = W if src != "realized" else W[W.roof_nflverse.isin(["outdoors", "open"]) & W.wind_nflverse.notna()]
    if len(o) and src == "realized": print(f"check vs nflverse on {len(o)} outdoor games with nflverse wind: mean |wind diff| {abs(o.wind_mph - o.wind_nflverse).mean():.1f} mph, mean |temp diff| {abs(o.temp_f - o.temp_nflverse).mean():.1f} F")

    if "quota" in failed or len(failed) > 0.02 * max(1, len(todo)): bad.append(src)   # a few lost games are fine; a quota stop or 2%+ is not
if bad: sys.exit(f"failed sources: {bad}")
