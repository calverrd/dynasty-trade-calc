"""Inputs only, no fantasy points: how the weather sources agree, and how good past forecasts were. python3 inputs.py RAW_DIR"""
import os, sys
import pandas as pd
from games import load
RAW, HERE = sys.argv[1], os.path.dirname(os.path.abspath(__file__)); g, known, C, _ = load(RAW); L = []


def say(*a): s = " ".join(str(x) for x in a); print(s); L.append(s)
def pc(x): return f"{round(100 * x)}%"


o = g[known]
for nm, q in (("station readings 2000-2020", o[o.season <= 2020]), ("reanalysis 2021-2026", o[o.season >= 2021])):
    n = q[q.has_note]; r = n[n.note_rain]; say(f"{nm}: {len(q)} outdoor games; any rain or snow {pc((q.mm > 0).mean())}, 1+ mm {pc((q.mm >= 1).mean())}, 6+ mm {pc((q.mm >= 6).mean())}")
    say(f"   the stadium's note says rain in {len(r)}: 1+ mm measured in {pc((r.mm >= 1).mean())}; no note of rain and 1+ mm measured: {int(((n.mm >= 1) & ~n.note_rain).sum())} of {len(n) - len(r)}")
    k = q[q.wind.notna()]; say(f"   wind during the game {k.wind_m.mean():.1f} mph, noted at kickoff {k.wind.mean():.1f}, correlation {k[['wind_m', 'wind']].corr().iloc[0, 1]:.2f}")
f = pd.read_csv(f"{RAW}/weather_hforecast.csv.gz")[["game_id", "rain_mm", "wind_mph", "pop_max"]].merge(o[o.season >= 2022][["game_id", "mm", "wind_m"]], on="game_id"); f = f[f.rain_mm.notna()]
p = pd.read_csv(f"{RAW}/weather_prevrun.csv.gz")[["game_id", "rain_mm_d1", "wind_mph_d1", "rain_mm_d2"]].merge(o[["game_id", "mm", "wind_m"]], on="game_id")


def flag(d, m, real, nm): say(f"   {nm}: {int(m.sum())} games, and it did in {pc(real[m].mean())}; of the {int(real.sum())} where it did, called {pc(m[real].mean())}")


say(f"game-day forecasts, 2022-2026, {len(f)} outdoor games (1+ mm measured = it rained)"); q = f[f.pop_max.notna()]
flag(f, f.rain_mm >= 1, f.mm >= 1, "1+ mm called"); flag(f, f.rain_mm >= 6, f.mm >= 6, "6+ mm called, 6+ fell"); say(f"   {len(q)} of them have a chance of rain on file")
for k in (30, 50, 70): flag(q, q.pop_max >= k, q.mm >= 1, f"chance {k}%+")
flag(q, (q.pop_max >= 50) | (q.rain_mm >= 1), q.mm >= 1, "chance 50%+ or 1+ mm"); say("   the amounts here are the lab's: large-scale rain without showers, which the tab adds")
for c, nm in (("rain_mm_d1", "a day ahead"), ("rain_mm_d2", "two days ahead")):
    d = p[p[c].notna()]; say(f"forecasts {nm}, 2024-2026, {len(d)} outdoor games"); flag(d, d[c] >= 1, d.mm >= 1, "1+ mm called"); flag(d, d[c] >= 6, d.mm >= 6, "6+ mm called, 6+ fell")
d = p[p.wind_mph_d1.notna()]; flag(d, d.wind_mph_d1 >= 15, d.wind_m >= 15, "wind 15+ mph called a day ahead")
say("wind called on game day, against what was measured: " + "; ".join(f"{a}-{b} mph: {len(x)} games, {x.wind_m.mean():.1f}" for a, b in ((0, 8), (8, 10), (10, 12), (12, 15), (15, 20), (20, 99)) for x in [f[(f.wind_mph >= a) & (f.wind_mph < b)]] if len(x)))
open(f"{HERE}/out/inputs.txt", "w").write("\n".join(L) + "\n")
