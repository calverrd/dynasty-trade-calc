"""Where our K and D/ST numbers stand (no choice is made here): against Sleeper's projections and the weekly expert consensus on the same team-weeks. Ours = the kicker form that passed (K2) and the
live D/ST form, both refit for each season on earlier seasons only. usage: RAW_DIR=... LAB_DIR=... python3 bench.py"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forms
from forms import *
T = pd.read_pickle(f"{LAB}/kd/mix.pkl"); full = pd.read_pickle(f"{LAB}/kd/table.pkl"); forms.D2[:] = ["dimp", "own_d", "opp_d"]   # the live D/ST inputs, no spread
T = T.merge(full.assign(d1=walk(full, "d", range(2018, 2027)))[["season", "week", "tm", "d1"]], on=["season", "week", "tm"]); L = []; say = lambda t="": (print(t, flush=True), L.append(str(t)))
cen = lambda t, v, b: v - v.groupby([t.season, t.week]).transform("mean") + t.groupby(["season", "week"])[b].transform("mean")
say("# Our K and D/ST numbers against Sleeper's and the experts' on the same team-weeks (Weeks 3+; standard scoring). Pairs: of two teams the same week, the one ranked higher scored more. Ranges 95%, week clusters, 3,000 draws")
for p, ours, nm in (("k", "k2", "Kickers"), ("d", "d1", "D/ST")):
    for lab, a, b in (("2018-2025", 2018, 2025), ("2026 Weeks 3-15", 2026, 2026)):
        t = T[T.season.between(a, b) & T[p].notna() & T[ours].notna() & (T.week <= (15 if a == 2026 else 18))]
        u = t[t[f"sl_{p}"].notna()].copy(); u["o"] = u[f"sl_{p}"]; say(line(f"{nm}, {lab}, vs Sleeper", compare(u, ours, "o", p)))
        u = t[t[f"ec_{p}"].notna()].copy(); u["o"] = cen(u, -.1 * u[f"ec_{p}"] * (1 if p == "k" else 1.8), ours); say(line(f"{nm}, {'Oct 2020-2025' if a == 2018 else lab}, vs experts", compare(u, ours, "o", p)))
u = T[T.season.between(2023, 2025) & T.week.between(4, 18) & T.k.notna() & T.sl_k.notna()].copy(); u["o"] = u.sl_k; say("\nThe report card's window (2023-2025, Weeks 4-18):"); say(line("Kickers vs Sleeper", compare(u, "k2", "o", "k")))
u = T[T.season.between(2023, 2025) & T.week.between(4, 18) & T.d.notna() & T.sl_d.notna()].copy(); u["o"] = u.sl_d; say(line("D/ST vs Sleeper", compare(u, "d1", "o", "d")))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "bench.txt"), "w").write("\n".join(L) + "\n")
