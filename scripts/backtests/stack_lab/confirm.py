#!/usr/bin/env python3
"""Stack lab confirmation (PLAN.md freeze). Walk-forward: each season's curve, correction and "ours" fit on earlier seasons only.
2022-2025 first; 2026 Weeks 1-15 only with --veto (run after the 2022-2025 verdict is written down)."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from mixlib import *
VETO='--veto' in sys.argv; SEAS=[2026] if VETO else [2022,2023,2024,2025]; NB=3000; rng=np.random.default_rng(22); K=2; WE=0.35
d=frame(); F=inputs(d); G=pd.read_pickle((LAB+'/g3.pkl'))
FE=['sl','oursf','gap','has_ours']+LINE+F+['ep','epgap','ecr_sd']
def fr(tr,te,f,a):
    o=pd.Series(0.0,index=te.index)
    for p in POS:
        t=tr[tr.position==p]; m=te.position==p; ff=[c for c in f if t[c].notna().any() and t[c].nunique()>1]; r=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=a)); r.fit(t[ff],t.ppr-t.base); o[m]=r.predict(te.loc[m,ff])
    return o
def fh(tr,te,f):
    f=f+['isQB','isRB','isWR']; h=HistGradientBoostingRegressor(max_depth=3,learning_rate=.03,max_iter=150,min_samples_leaf=200,l2_regularization=50.,random_state=42).fit(tr[f],tr.ppr-tr.base); return pd.Series(h.predict(te[f]),index=te.index)
R=[]
for S in SEAS:
    tr,te=G[G.season<S].copy(),G[G.season==S].copy(); tc=tr[tr.season>=2020]; tr['ep']=curve(tc,tr); te['ep']=curve(tc,te)
    for x in (tr,te): x['E']=(x.inc+WE*(x.ep-x.inc)).fillna(x.inc); x['base']=x.E; x['epgap']=x.ep-x.sl
    te['E+']=te.E+(fr(tr,te,FE,3000.)+fh(tr,te,FE))/2; te['W']=mix(tr,te,['sl','oursf'])[0]; R.append(te)
R=pd.concat(R).reset_index(drop=True); R.to_pickle((LAB+'/confirm%s.pkl')%('_2026' if VETO else ''))
def boot(dv,grp):
    s=pd.DataFrame({'g':grp.values,'d':dv.values}).groupby('g').d.agg(['sum','count']); a,b=s['sum'].values,s['count'].values; ix=rng.integers(0,len(a),(NB,len(a))); return a[ix].sum(1)/b[ix].sum(1)
def rng_(dv,G,al):
    best=None
    for nm,g in (('player',G.player_id),('season-week',G.season*100+G.week)):
        b=boot(dv,g); lo,hi=np.percentile(b,[100*al/2,100*(1-al/2)]); 
        if best is None or hi-lo>best[1]-best[0]: best=(lo,hi,nm)
    return best
al=0.10/K
print(f"# Stack lab {'2026 veto (Weeks 1-15)' if VETO else 'confirmation 2022-2025'}: {len(R)} player-games, Sleeper projected > 0 and on the field; {R.ep.notna().mean():.0%} with a consensus rank; ranges {100*(1-al):.0f}%, wider of player / season-week clusters")
rep(R,['inc','sl','oursf','W','E','E+'])
def verdict(c,base='inc'):
    dv=(R[c]-R.ppr)**2-(R[base]-R.ppr)**2; lo,hi,nm=rng_(dv,R,al); se={s:dv[R.season==s].mean() for s in SEAS}
    print(f"\n{c} against {base}: squared error {dv.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] ({nm} clusters); seasons better {sum(v<0 for v in se.values())}/{len(SEAS)}")
    bad=[]
    for p in POS:
        m=R.position==p; l,h,_=rng_(dv[m],R[m],al); print(f"   {p}: {dv[m].mean():+.3f} [{l:+.3f}, {h:+.3f}] n {m.sum()}"); bad.append(l>0)
    b=(bmae(R,c)-bmae(R,base)); a1,b1,n,la,lb=ss(R,c,base); print(f"   bias-matched miss {b:+.4f}; start/sit {a1:.4f} vs {b1:.4f} ({n} pairs), points lost per pair {la:.3f} vs {lb:.3f}")
    return dv.mean()<0 and hi<0,sum(v<0 for v in se.values()),any(bad),b<=0,a1>=b1
for c in ['E','E+']:
    v=verdict(c); s=verdict(c,'sl')
    if not VETO: ok=v[0] and v[1]>=3 and not v[2] and v[3] and v[4] and s[0]; print(f"=> {c}: conditions 1 {v[0]} | 2 {v[1]>=3 and not v[2]} | 3 {v[3]} | 4 {v[4]} | 5 (beats Sleeper) {s[0]} -> {'PASS (2026 veto next)' if ok else 'NO PASS'}")
v=verdict('E+','E'); print('=> E+ over E:', 'earns its complexity' if v[0] else 'not shown to beat E')
b=pd.cut(R.sl,[0,3,6,10,15,40]); print('\nshown minus actual, by Sleeper band:'); print(R.groupby(b).apply(lambda g:pd.Series({c:round((g[c]-g.ppr).mean(),2) for c in ['sl','inc','E','E+']}|{'n':len(g)})).to_string())
w=pd.cut(R.week,[0,4,8,12,18]); dv=(R.E-R.ppr)**2-(R.inc-R.ppr)**2; print('\nE by week slice:',dv.groupby(w).mean().round(3).to_dict())
x=R[R.ep.notna()]; dv=(x.E-x.ppr)**2-(x.inc-x.ppr)**2; print('ranked rows only:',round(dv.mean(),4),'n',len(x)); print('average move |E - today|:',round((R.E-R.inc).abs().mean(),2),'points; moved 1+ point:',f"{((R.E-R.inc).abs()>=1).mean():.0%}")
