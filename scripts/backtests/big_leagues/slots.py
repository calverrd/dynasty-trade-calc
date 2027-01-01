#!/usr/bin/env python3
"""J158, after Fable's check 42 (a reading): the price of this year's first in leagues with divisions, by the chances of each slot (F) and of each place in the overall table (E), against what the slot the team really got was worth.
usage: python3 slots.py SLOTS.jsonl[,...]"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); from stamp import stamp
d = pd.concat([pd.read_json(x, lines=True) for x in sys.argv[1].split(",")], ignore_index=True); rms = lambda x, c: ((x[c] - x["T"]) ** 2).mean() ** .5; print(stamp(__file__))
print("Points off, root mean squared. S: the page today (the standings' slot); S2: the standings' slot with each division's best among the playoff teams; E: by the chances of each place (J158); F: by the chances of each slot (the mend)")
for nm, x in (("15 or more teams with divisions", d[d.kind == "big"]), ("10 to 14 teams with divisions", d[d.kind == "div"])):
    for w, y in (("Weeks 1 to 3", x[x.k < 4]), ("Weeks 4 to 12", x[x.k > 3])):
        e = pd.DataFrame(dict(lg=y.lg, a=(y.F - y["T"]) ** 2, b=(y.E - y["T"]) ** 2)).groupby("lg").sum().values; i = np.random.default_rng(158).integers(0, len(e), (4000, len(e))); z = e[i].sum(1); r = 100 * (1 - np.sqrt(z[:, 0] / z[:, 1])); lo, hi = np.percentile(r, [2.5, 97.5])
        print(f"{nm}, after {w}: {y.lg.nunique()} league seasons, {len(y)} team-weeks | S {rms(y, 'S'):.0f}, S2 {rms(y, 'S2'):.0f}, E {rms(y, 'E'):.0f}, F {rms(y, 'F'):.0f} | F closer than S {100 * (1 - rms(y, 'F') / rms(y, 'S')):.1f}%, than E {100 * (1 - rms(y, 'F') / rms(y, 'E')):.1f}% [95% {lo:.1f}, {hi:.1f}], better in {sum(rms(g, 'F') < rms(g, 'E') for _, g in y.groupby('s'))} of {y.s.nunique()} seasons")
    y = x[(x.under == 1) & (x.k > 3)]; print(f"  the teams in from below the table's cut, Weeks 4 to 12: {y.groupby(['lg']).ngroups} league seasons, price by place {y.E.mean():.0f}, by slot {y.F.mean():.0f}, worth {y['T'].mean():.0f}")
