#!/usr/bin/env python3
"""Schedule Edge v2 form B with "dome" as the page can know it: a coming game under a retractable roof counts as indoors whatever the roof later did (nflverse
posts open / closed only after the game). 1) does the confirmed result hold on 2014-2025 and 2026; 2) the weights for the page, fit on 2002-2025.
usage: python3 se_final.py [OUT.json]"""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
import sys, json; ARG=sys.argv[1:]; sys.argv=sys.argv[:1]
from se_dev import rc,POS
import numpy as np, pandas as pd
E=pd.read_pickle((LAB+'/se_loo.pkl')).reset_index(drop=True); g=pd.read_csv((RAW_+'/games.csv'),low_memory=False); g=g[(g.game_type=='REG')&(g.season>=1999)]; FIX={'OAK':'LV','SD':'LAC','STL':'LA','LAR':'LA','JAC':'JAX'}
for c in E.columns:
    if c not in ('tm','opp','pos'): E[c]=pd.to_numeric(E[c],errors='coerce').astype(float)
can={}   # roof as known before kickoff
for r in g.itertuples():
    for t in (r.home_team,r.away_team): can[(r.season,r.week,FIX.get(t,t))]=float(r.roof in('dome','closed','open'))
E['can']=[can.get((int(a),int(b),c),0.) for a,b,c in zip(E.yr,E.w,E.tm)]; print('coming games where the two definitions differ:',int((E.can!=E.dome).sum()),'of',len(E)); E['r_dome_old']=E.r_dome; E['r_dome']=E.r_dome+E.can-E.dome
NOL=['l_fpan','l_prevn','r_dmk','r_homec','r_dome','r_spr_est']; LIN=['l_fpan','l_prevn','dimp','r_dspr','r_homec','r_dome']; KEY=['yr','t','w','pos']; SE={'QB':[.118,.469],'RB':[.225,.273],'WR':[.162,.617],'TE':[.180,.265]}
def dm(df,cs): return df[cs]-df.groupby(KEY)[cs].transform('mean')
def fit(tr,cs,lam=2000.):
    W={}
    for p in POS: a=tr[tr.pos==p]; X=dm(a,cs).values; sd=X.std(0)+1e-9; y=dm(a,['res']).values[:,0]; W[p]=np.linalg.solve((X/sd).T@(X/sd)+lam*np.eye(len(cs)),(X/sd).T@y)/sd
    return W
def ap(te,W,cs):
    o=pd.Series(0.,index=te.index)
    for p in POS: m=te.pos==p; o[m]=dm(te[m],cs).values@W[p]
    return o
N=E[E.yr>=2002].copy(); rng=np.random.default_rng(14)
def run(SEAS,tag):
    A=N[N.yr.isin(SEAS)].copy(); A['new']=np.nan
    for S in SEAS:
        tn=N[(N.yr<S)&(N.ah>=1)]; tl=N[(N.yr<S)&(N.ah==0)&N.dimp.notna()&N.dspr.notna()]; te=A[(A.yr==S)&(A.ah>=1)]; A.loc[te.index,'new']=ap(te,fit(tn,NOL),NOL); te=A[(A.yr==S)&(A.ah==0)&A.dimp.notna()&A.dspr.notna()]; A.loc[te.index,'new']=ap(te,fit(tl,LIN),LIN)
    def cmp(r,b,lab): d=(r-b).dropna(); wk=d.groupby(level=[0,1]).mean().values; ix=rng.integers(0,len(wk),(3000,len(wk))); lo,hi=np.percentile(wk[ix].mean(1),[.833,99.167]); s=d.groupby(level=0).mean(); print(f"{tag} {lab:28s} {b.mean():.3f} -> {r.mean():.3f} ({d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]) seasons better {(s>0).sum()}/{len(s)} | "+' '.join(f'{p} {b.xs(p,level=3).mean():.3f}->{r.xs(p,level=3).mean():.3f}' for p in POS))
    a=A[A.ah>=1]; cmp(rc(a,'new'),rc(a,'fpa'),'no line, 1-3 weeks ahead'); W=A.groupby(['yr','t','tm','pos']).agg(res=('res','mean'),new=('new','mean'),fpa=('fpa','mean'),ng=('w','size')).reset_index(); W=W[W.ng>=3]; W['w']=W.t; cmp(rc(W,'new'),rc(W,'fpa'),'next 4 weeks')
    v=N[N.yr.isin(SEAS)&(N.ah>=1)]; print(tag,'calibration, no line: slope of real points on the edge',' '.join(f"{p} {np.polyfit(A[(A.ah>=1)&(A.pos==p)].new,dm(A[(A.ah>=1)&(A.pos==p)],['res']).res,1)[0]:.2f}" for p in POS),'| next 4',' '.join(f"{p} {np.polyfit(W[W.pos==p].new,W[W.pos==p].res-W[W.pos==p].groupby(['yr','t']).res.transform('mean'),1)[0]:.2f}" for p in POS)); return A
run(list(range(2014,2026)),'2014-2025'); A26=run([2026],'2026     ')
f=N[(N.ah>=1)&(N.yr<=2025)]; l=N[(N.ah==0)&(N.yr<=2025)&N.dimp.notna()&N.dspr.notna()]; O=dict(order=dict(none=NOL,line=LIN),none={p:[round(float(x),4) for x in w] for p,w in fit(f,NOL).items()},line={p:[round(float(x),4) for x in w] for p,w in fit(l,LIN).items()})
print(json.dumps(O,indent=0)); json.dump(O,open(ARG[0] if ARG else (LAB+'/se_w2.json'),'w')); A26.to_pickle((LAB+'/se_2026_new.pkl'))
# what an easy schedule was worth: easiest 8 minus hardest 8 next-4-week schedules, real points a game for the group against its own average
def gaps(SEAS):
    B=N[N.yr.isin(SEAS)].copy(); B['new']=np.nan
    for S in SEAS:
        tn=N[(N.yr<S)&(N.ah>=1)]; tl=N[(N.yr<S)&(N.ah==0)&N.dimp.notna()&N.dspr.notna()]; te=B[(B.yr==S)&(B.ah>=1)]; B.loc[te.index,'new']=ap(te,fit(tn,NOL),NOL); te=B[(B.yr==S)&(B.ah==0)&B.dimp.notna()&B.dspr.notna()]; B.loc[te.index,'new']=ap(te,fit(tl,LIN),LIN)
    W=B.groupby(['yr','t','tm','pos']).agg(res=('res','mean'),new=('new','mean'),fpa=('fpa','mean'),ng=('w','size')).reset_index(); W=W[W.ng>=3]
    for c in ('fpa','new'):
        o={}
        for p in POS:
            v=[(s.tail(8).res.mean()-s.head(8).res.mean(),s.tail(8)[c].mean()-s.head(8)[c].mean()) for _,g in W[W.pos==p].groupby(['yr','t']) if len(g)>=24 for s in [g.sort_values(c)]]; v=np.array(v); o[p]=(round(v[:,0].mean(),2),round(v[:,1].mean(),2))
        print(SEAS[0],'-',SEAS[-1],'easiest 8 minus hardest 8, next 4 weeks: (real points, what the rating said)',c,o)
gaps(list(range(2014,2026))); gaps([2026])
