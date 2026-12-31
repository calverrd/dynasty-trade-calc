"""Second check of the prospect shadow run. Rules for the breakout repair: PLAN2.md. usage: python3 -W ignore check2.py REPO CFB_RAW_DIR   (the raw dir as reviews/prospect_shadow_2/phase1_5_3_2.py leaves it)
WR expected points with the decay picked inside each fold; what columns of random numbers cost the QB model; the breakout repair."""
import contextlib, io, os, sys
import numpy as np, pandas as pd
R, RAW = os.path.abspath(sys.argv[1]), sys.argv[2]; os.environ["REPO_DIR"] = R; f = f"{R}/reviews/prospect_shadow_2/phase1_5_3_2.py"; S = open(f).read(); sys.argv = [f, RAW]
a=S.index("    # 200-trial whole-search shuffle across EPA_GRID"); b=S.index("    # Y1-3 14+ LL"); N={"__file__":f,"__name__":"x"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(S[:a].replace("for _ in range(200)","for _ in range(1)")+S[b:],"p1","exec"),N)
g=lambda k:N[k]; Y,yr,X0,ep,cy,ms,G=g("Y_WR_B2S"),g("yrs_wr"),g("X_wr0"),g("ep_ex"),g("cy_ex"),g("ms_ex"),g("EPA_GRID"); L,rps,st,fmt=g("loco_b2s_irls"),g("rps_vec"),g("class_stats"),g("fmt_st"); W=g("WR"); assert W.yr.max()<=2023
X=lambda d:np.column_stack([X0,np.where(np.isfinite(ep),ep*d**(cy-1),np.nan),ms]); base=rps(L(yr,X0,Y),Y); full={d:L(yr,X(d),Y) for d in G}
new=np.zeros(len(yr)); pick={}
for c in np.unique(yr):
    tr=yr!=c; r={d:rps(L(yr[tr],X(d)[tr],Y[tr]),Y[tr]).mean() for d in G}; d=min(r,key=r.get); pick[int(c)]=d; new[~tr]=rps(full[d][~tr],Y[~tr])
D=new-base; o=np.argsort(D); print("WR expected points, decay picked inside each fold:",fmt(st(yr,D)),"| without its best three %+.4f"%D[o[3:]].mean(),list(W.n.iloc[o[:3]]),"| 2011-16 %+.4f, 2017-23 %+.4f"%(D[yr<=2016].mean(),D[yr>2016].mean()),"| picks",pd.Series(pick).value_counts().to_dict())
for d in(.7,.8): q=rps(full[d],Y)-base; o=np.argsort(q); print(f"   fixed {d}:",fmt(st(yr,q)),"| without its best three %+.4f"%q[o[3:]].mean())
# QB: what do columns with nothing in them cost?
Q,q0,yq=g("QB"),g("X_qb0"),g("yrs_qb"); y=Q["up"].values; lr,ll=g("loco_lr"),g("ll_rows"); b0=ll(y,lr(yq,q0,y,C=.3)[0]); rng=np.random.default_rng(7)
for n in(1,2):
    t=[];w=[]
    for _ in range(200):
        Z=[rng.random(len(y))]+([(rng.random(len(y))<.14)*1.] if n==2 else []); d=ll(y,lr(yq,np.column_stack([q0]+Z),y,C=.3)[0])-b0; t.append(d.mean()); w.append((pd.Series(d).groupby(yq).mean()<0).sum())
    print(f"QB, {n} column(s) of random numbers, 200 draws: mean {np.mean(t):+.4f}, middle 90% [{np.percentile(t,5):+.4f}, {np.percentile(t,95):+.4f}]; share at +0.0062 or worse {np.mean(np.array(t)>=.0062):.0%}; share better in 0 classes {np.mean(np.array(w)==0):.0%}, in 3 or fewer {np.mean(np.array(w)<=3):.0%}")
# breakout: games with a catch, or games played?
wgs,WRG=g("wgs"),g("WRG"); tg=WRG.groupby(["season","team_id"]).game_id.nunique(); us=g("UP").groupby(["season","player_id"]).games.max(); fl=W[(W.eb_gp_215==1)&(W.eb==0)]; k=[]
for nm,yy,bd in zip(fl.n,fl.yr,fl.birth):
    s=wgs[(wgs.nk==N["norm"](nm))&(wgs.season>=yy-6)&(wgs.season<yy)&(wgs.games>=6)&(wgs.gp_ys>=.2)].sort_values("season").iloc[0]; h=WRG[(WRG.season==s.season)&(WRG.athlete_id==s.athlete_id)]; T=tg.get((s.season,h.team_id.iloc[0])); u=us.get((s.season,s.athlete_id),np.nan); k.append((nm,int(s.season),int(s.games),u,int(T),round(s.gp_ys,3)))
k=pd.DataFrame(k,columns=["n","season","catch_games","target_games","team_games","share"]); print(f"Breakout flips to early: {len(k)}; games without a catch in that season: mean {(k.team_games-k.catch_games).mean():.1f}; of them, had a target in at least one game without a catch: {(k.target_games>k.catch_games).sum()}; only 1 or 2 games short: {(k.team_games-k.catch_games<=2).sum()}; none short: {(k.team_games==k.catch_games).sum()}")
# the repair (PLAN2.md)
w2 = wgs.merge(us.rename("tgt_games").reset_index().rename(columns={"player_id": "athlete_id"}), on=["season", "athlete_id"], how="left"); k2 = np.maximum(w2.tgt_games.fillna(0), w2.games) / w2.games; w2["gp_ys"] = w2.ry / (w2.tm_ry * k2); w2["games"] = np.maximum(w2.tgt_games.fillna(0), w2.games)
i, j = S.index("wr_bo_gp = []"), S.index('flips = int((WR["eb_gp_215"]'); N["wgs"] = w2; old = W.eb_gp_215.copy(); exec(compile(S[i:j], "repair", "exec"), N); e = W.eb_gp_215; assert (e != old).any()
print(f"Breakout, games with a target counted: early for {int(((e == 1) & (W.eb == 0)).sum())} the live input doesn't have, not early for {int(((e == 0) & (W.eb == 1)).sum())} it does")
y = W.y13_14.values; Xn = W[["log_rank", "ed", "eb_gp_215"]].values; p0, v0 = lr(yr, X0, y, C=.2); p1, v1 = lr(yr, Xn, y, C=.2); m = np.isfinite(v0)
print("   Years 1-3 14+ log loss:", fmt(st(yr, ll(y, p1) - ll(y, p0))), "| walk-forward %+.4f" % (ll(y, v1) - ll(y, v0))[m].mean()); print("   best-two RPS:          ", fmt(st(yr, rps(L(yr, Xn, Y), Y) - base)))
