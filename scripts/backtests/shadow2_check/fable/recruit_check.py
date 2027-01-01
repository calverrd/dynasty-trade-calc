import contextlib, io, os, sys, numpy as np, pandas as pd
R=sys.argv[1]; os.environ["REPO_DIR"]=R; f=f"{R}/reviews/prospect_shadow_2/run_shadow_8.py"; S=open(f).read(); N={"__file__":f,"__name__":"x"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(S[:S.index("# TEST #2")],"load","exec"),N)
RC=N["RC"]; print("recruit file seasons:",int(RC.season.min()),"-",int(RC.season.max()),"| rows",len(RC))
A=pd.concat([N[p][["yr","n","rc_yr","rc_pct","rc_unrated"]].assign(pos=p) for p in ("WR","RB","TE","QB")]); assert A.yr.max()<=2023
print("share with no rating, by draft class:",(A.groupby("yr").rc_unrated.mean()*100).round(0).astype(int).to_dict())
by=N["rc_by_nn"]; norm=N["norm"]
k=[sum(1 for c in by.get(norm(n),[]) if y-6<=c[0]<=y-2) for n,y in zip(A.n,A.yr)]; k=np.array(k)
print("matched players:",int((k>0).sum()),"| with 2+ recruits of that name in the window (the highest-rated one is taken):",int((k>1).sum()))
QB=N["QB"]; print("QB classes:",QB.groupby("yr").size().to_dict()); print("QB 20+ hits by class:",QB.groupby("yr")["up"].sum().to_dict())
