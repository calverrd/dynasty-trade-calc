"""J131's trials on made-up results, run before the plan was filed: how often each rule passes when the average, our odds alone or the room alone carry the truth. No real result is scored.

    SEED=1 N=24 OUT=<folder> python3 trials.py      # five seeds, 360 worlds; then python3 trials.py SUM <folder>
"""
import sys, os, glob; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ARG = sys.argv; sys.argv = ["x"]; import lab, numpy as np, pandas as pd
if "SUM" in ARG:
    T = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(ARG[2], "w131_*.csv"))]); five = (T.e_ours < 0) & (T.e_adp < 0) & (T.o_ours > 0) & (T.o_adp > 0) & (T.o_draft > 0) & (T.e_ours_worst <= .02)
    print(len(T), "worlds"); print(T.groupby("world")[["e_ours", "e_adp", "o_ours", "o_adp", "o_draft"]].mean().mul(100).round(2).to_string())
    for n, r in (("the plan's rule", five), ("and the 95% range under 0 against 2.0", five & (T.e_ours_hi95 < 0)), ("both 95% ranges under 0", (T.e_ours_hi95 < 0) & (T.e_adp_hi95 < 0))): print(f"{n:40s}", T.assign(z=r).groupby("world").z.mean().round(3).to_dict())
    sys.exit()
seed=int(os.environ['SEED']); n=int(os.environ['N']); M=lab.market(); D={p:lab.players(p,M) for p in lab.POS}; rng=np.random.default_rng(seed); made={}; L=lab.L
for p,A in D.items(): six=L.SIX[p]; o,m=L.odds(p,A,A,"two",six),lab.room(A,A,six); made[p]=dict(ours=o,adp=m,both=lab.mix(m,o))
out=[]
for k in ("both","ours","adp"):
    i=0
    while i<n:
      try:
        R=[]
        for p,A in D.items():
            P,six=made[p][k],np.array(L.SIX[p],float); u=rng.random(len(A)); j=(P>u[:,None]).sum(1); B=A.copy(); B["best_two"]=np.where(j>0,six[np.clip(j-1,0,5)]+2*rng.random(len(A))*(j>0),six[0]*np.clip(1-(u-P[:,0])/(1-P[:,0]),0,.999)); R.append(lab.rows(p,B))
        R=pd.concat(R,ignore_index=True); r=dict(world=k)
        for w in("ours","adp"):
            for lv in (95,90,80): x=lab.error(R,f"e_{w}","e_both",lv/100); r[f"e_{w}_hi{lv}"]=x["hi"]
            r[f"e_{w}"]=x["all"]; r[f"e_{w}_n"]=x["better"]; r[f"e_{w}_worst"]=max(x["each"].values())
        for w in("ours","adp","draft"): x=lab.order(R,f"s_{w}","s_both"); r[f"o_{w}"]=x["gain"]; r[f"o_{w}_lo"]=x["lo"]; r[f"o_{w}_n"]=x["better"]
        out.append(r); i+=1
      except ValueError: continue
pd.DataFrame(out).to_csv(os.path.join(os.environ['OUT'],f'w131_{seed}.csv'),index=False)
