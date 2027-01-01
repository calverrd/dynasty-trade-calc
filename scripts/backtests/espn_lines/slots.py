#!/usr/bin/env python3
"""A reading after J153, no look: where in the week the gain of 2018-2021 sits (the checker's finding, Jan 1 2027, rebuilt here with other code). The slots were chosen after the run was seen, so nothing is passed or failed by them.
usage: python3 slots.py GAMES.csv > out/slots.txt      # GAMES.csv: nflverse's games file, for the kickoff times"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); from stamp import stamp      # noqa: E402
import pandas as pd, numpy as np      # noqa: E402,E401
print(stamp(__file__))
R=pd.read_pickle(os.path.expanduser("~/proj_lab/where/lines.pkl")); g=pd.read_csv(sys.argv[1]); g=g[(g.game_type=="REG")&g.season.between(2018,2025)]
T=pd.concat([g[["season","week","weekday","gametime",k]].rename(columns={k:"team"}) for k in ("home_team","away_team")]); fix={"LAR":"LA","OAK":"LV","SD":"LAC","STL":"LA","WSH":"WAS","JAC":"JAX"}; T["team"]=T.team.replace(fix); R=R.assign(tm=R.team.replace(fix)).merge(T.rename(columns={"team":"tm"}),on=["season","week","tm"],how="left"); print("no game found",R.gametime.isna().mean())
h=R.gametime.str[:2].astype(float); R["slot"]=np.where((R.weekday=="Sunday")&(h<=13),"early Sunday",np.where(R.weekday=="Thursday","Thursday","other")); R["d"]=(R.new-R.ppr)**2-(R.now-R.ppr)**2; R["ds"]=(R.es-R.ppr)**2-(R.sl-R.ppr)**2
rng=np.random.default_rng(1)
def ci(z,c="d"):
    q=z.groupby(["season","week"])[c].agg(["sum","size"]).values; i=rng.integers(0,len(q),(4000,len(q))); b=q[i,0].sum(1)/q[i,1].sum(1); return f"{z[c].mean():+.3f} [95% {np.percentile(b,2.5):+.3f}, {np.percentile(b,97.5):+.3f}] n {len(z)}"
for y in ((2018,2021),(2022,2025)):
    z=R[R.season.between(*y)]
    for s in ("early Sunday","Thursday","other"): print(y,s,ci(z[z.slot==s]),"| seasons",[round(x,2) for x in z[z.slot==s].groupby("season").d.mean()])
e=R[R.slot=="early Sunday"]; a=pd.concat([e[e.season<=2021],R[R.season>=2022]]); s=a.groupby("season").d.mean(); print("like for like by season",s.round(2).tolist(),"mean",round(s.mean(),3),"sd of mean",round(s.std()/len(s)**.5,3))
e=R[(R.slot=="early Sunday")&(R.season<=2021)]; print("early Sunday by position",{p:round(x.d.mean(),3) for p,x in e.groupby("position")})
