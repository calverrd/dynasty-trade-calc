#!/usr/bin/env python3
"""tests/proj/fixtures/mix_parity.json: 70 player-games of 2026 (no names; the last 6 sit exactly on a cut point of a tree) with the correction scikit-learn's own fitted objects give, with consensus ranks (made up) in and with every rank missing, so the test compares scripts/proj/mix.py with the model that was scored, not with itself.
usage: python3 make_fixture.py REPO"""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, json, os; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from mixlib import *
REPO=sys.argv[1]; WE=0.35; d=frame(); F=inputs(d); G=pd.read_pickle((LAB+'/g3.pkl')); FE=['sl','oursf','gap','has_ours']+LINE+F+['ep','epgap','ecr_sd']; FH=FE+['isQB','isRB','isWR']
tr,te=G[G.season<=2025].copy(),G[G.season==2026].copy(); tc=tr[tr.season>=2020]
for x in (tr,te): x['ep']=curve(tc,x); x['E']=(x.inc+WE*(x.ep-x.inc)).fillna(x.inc); x['epgap']=x.ep-x.sl; x['base']=x.E
h=HistGradientBoostingRegressor(max_depth=3,learning_rate=.03,max_iter=150,min_samples_leaf=200,l2_regularization=50.,random_state=42).fit(tr[FH],tr.ppr-tr.base); R={}
for p in POS:
    t=tr[tr.position==p]; ff=[c for c in FE if t[c].notna().any() and t[c].nunique()>1]; R[p]=(ff,make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=3000.)).fit(t[ff],t.ppr-t.base))
def corr(x):
    lin=pd.Series(0.,index=x.index)
    for p in POS:
        k=x.position==p
        if k.any(): lin[k]=R[p][1].predict(x.loc[k,R[p][0]])
    return (lin+h.predict(x[FH]))/2
# (Jan 1 2027) every rank in the file is made up: the real ones were FantasyPros', and this file is public. The model and its answers are the real ones
rng=np.random.default_rng(127); k=te.ecr.notna(); te.loc[k,'ecr']=np.round(rng.uniform(1,te.position.map(dict(QB=32,RB=60,WR=80,TE=32)).astype(float)[k]),1); te.loc[k,'ecr_sd']=np.round(rng.uniform(.8,9,int(k.sum())),2)
te['ep']=curve(tc,te); te['E']=(te.inc+WE*(te.ep-te.inc)).fillna(te.inc); te['epgap']=te.ep-te.sl; te['base']=te.E
te=te[te.has_ours.astype(bool)]; sys.path.insert(0,os.path.join(REPO,'scripts/proj')); import mix; m=mix.load_model(); num=lambda x: x.reindex(columns=m['features']).apply(pd.to_numeric,errors='coerce').to_numpy(float)
def strict(X):   # the trees with x < cut instead of x <= cut: rows where that changes the answer sit exactly on a cut point
    out=np.full(len(X),float(m['trees_base']))
    for t in m['trees']:
        f,th,ml,lt,rt,v=(np.asarray(a) for a in t); at=np.zeros(len(X),dtype=int)
        for _ in range(12):
            leaf=f[at]<0; x=X[np.arange(len(X)),np.where(leaf,0,f[at])]; at=np.where(leaf,at,np.where(np.where(np.isnan(x),ml[at].astype(bool),x<th[at]),lt[at],rt[at]))
        out+=v[at]
    return out
tie=np.abs(strict(num(te))-mix._trees(m,num(te))); ties=te.iloc[np.argsort(-tie)[:6]]; print('exact ties kept:',np.round(np.sort(tie)[::-1][:6],4))
s=pd.concat([g.sample(16,random_state=3) for _,g in te.groupby('position')]+[ties]); n=s.assign(ep=np.nan,epgap=np.nan,ecr_sd=np.nan)
cv=lambda v: None if pd.isna(v) else float(v)
rows=[dict(position=a.position,ecr=cv(a.ecr),today=cv(a.inc),mixed=cv(a.E),x={c:cv(a[c]) for c in FH},correction=float(c1),correction_no_ranks=float(c2)) for (_,a),c1,c2 in zip(s.iterrows(),corr(s),corr(n))]
f=os.path.join(REPO,'tests/proj/fixtures/mix_parity.json'); os.makedirs(os.path.dirname(f),exist_ok=True); json.dump(dict(what=__doc__.split('\n')[0],rows=rows),open(f,'w'),separators=(',',':')); print(f,os.path.getsize(f)//1024,'KB',len(rows),'rows')
