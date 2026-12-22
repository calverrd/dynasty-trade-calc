"""What the missing Combine ids did. python3 looks/combine_ids.py RAW  ->  looks/combine_ids.txt and right_flags_2024_2026.csv (Dec 22 2026, after Fable's third review)

pos_build_inputs.py finds a player's Combine row by his id. The Combine file has no id for some players, so their row was missed: a back who ran a forty was flagged as having none, and a weight came from a roster
instead of the Combine. This finds those rows by name and class and scores RB and TE again. Nothing locked, graded or shown changes: it is the size of the fault, and the odds the locked file would have held.
"""
import os, re, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.join(HERE, ".."); sys.path.insert(0, UP); import pos_model as PM, january_exam_pos as X
from wr_build_inputs import NFLV, Raw
L = []; raw = Raw(sys.argv[1])
def say(s=""): print(s); L.append(s)
def key(s): return re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", "", str(s).lower()))


c = raw.csv(f"{NFLV}/combine/combine.csv", "combine.csv"); c = c[c.pfr_id.isna()].assign(k=lambda d: d.player_name.map(key)); G = []
for pos, at in (("RB", ["RB", "FB"]), ("TE", ["TE"])):
    row = c[c.pos.isin(at)].drop_duplicates(["season", "k"]).set_index(["season", "k"]); D = PM.load(pos); D = D[D.yr >= 2005].reset_index(drop=True); R = D.copy(); f, w = ([row[n].get((y, key(p)), np.nan) for y, p in zip(D.yr, D.name)] for n in ("forty", "wt")); R["ran"], R["cw"] = f, w; S = PM.SPEC[pos]; M, h = S["marks"], S["head"]
    if pos == "RB": hit = R.ran.notna() & (R.no_forty == 1); R.loc[hit, "no_forty"] = 0.0; R["nf_d3"] = R.no_forty.fillna(.3) * (R.pick > 105); hit &= R.pick > 105; say(f"RB: {hit.sum()} Day 3 backs of classes 2005-2026 flagged as having no Combine forty who ran one"); [say(f"  {r.yr} {r.name:20s} pick {int(r.pick):3d}  {r.ran:.2f}") for r in R[hit].itertuples(name="r")]
    else: R["wt"] = R.cw.where(R.cw.notna(), R.wt); R["heavy"] = (R.wt - 258).clip(lower=0); hit = (R.heavy != D.heavy) & (R.heavy.notna() | D.heavy.notna()); say(f"\nTE: {hit.sum()} tight ends of classes 2005-2026 whose pounds over 258 change"); [say(f"  {r.yr} {r.name:20s} pick {int(r.pick):3d}  used {'nothing' if np.isnan(o) else int(o)}, Combine {int(r.wt)}") for r, o in zip(R[hit].itertuples(name="r"), D.wt[hit])]
    hit &= R.yr > 2023; A, B = (PM.on(d[d.yr.between(PM.FIRST, PM.LAST)].reset_index(drop=True), "two") for d in (D, R)); a, b = (PM.on(d[d.yr.between(*PM.CHECK)].reset_index(drop=True), "two") for d in (D, R)); say(f"  error, best two seasons average, as built -> put right:")
    for n, f in (("v3", PM.new(S)), ("current form", PM.others(pos)["current"])):
        g, k = PM.grade(A, PM.held_out(A, f), M), PM.grade(B, PM.held_out(B, f), M); u, v = PM.grade(a, f(A, a), M), PM.grade(b, f(B, b), M); say(f"    {n:13s} 2011-2023 at {h}+ {g[h].mean():.4f} -> {k[h].mean():.4f}, all marks {g['all'].mean():.4f} -> {k['all'].mean():.4f}; 2005-2010 at {h}+ {u[h].mean():.4f} -> {v[h].mean():.4f}")
    old = set(D[D.yr <= 2023].gsis.dropna()); q = {k: v for k, v in X.points(pos, raw, 2025).items() if k[0] in old}; E, N = X.exam_odds(pos, D, q, 2026), X.exam_odds(pos, R, q, 2026); F = pd.read_csv(X.FROZEN); F = F[F.pos == pos].reset_index(drop=True)
    o = [k for k in E if k in F and E[k].dtype == float and k != "pick"]; say(f"  the locked {pos} odds made again: largest gap {np.nanmax(np.abs(E[o].values - F[o].values)):.6f}"); m = N.name.isin(R[hit].name).values; j = f"new_{h}"; z = f"current_{h}"
    say(f"  locked odds at {h}+ over the seasons each class will have had -> put right"); [say(f"    {r.yr} {r.name:16s} v3 {100 * getattr(r, j):4.1f}% -> {100 * getattr(s, j):4.1f}%   current form {100 * getattr(r, z):4.1f}% -> {100 * getattr(s, z):4.1f}%") for r, s in zip(F[m].itertuples(), N[m].itertuples())]
    d = np.abs(N[j] - F[j])[~m]; say(f"  everyone else in the locked file: largest change {100 * d.max():.2f} points ({F.name[d.idxmax()]}), typical {100 * d.median():.2f}"); G.append(N)
G = pd.concat(G, ignore_index=True); p = os.path.join(UP, "right_flags_2024_2026.csv"); G.to_csv(p, index=False); say(f"\nwrote right_flags_2024_2026.csv ({len(G)} players), sha256 {X.sha(p)}"); open(os.path.join(HERE, "combine_ids.txt"), "w").write("\n".join(L) + "\n")
