#!/usr/bin/env python3
"""Schedule Edge v2 confirmation (sched_edge_v2/PLAN.md). Frozen forms, 2014-2025 walk-forward; 2026 with --veto."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
import sys; sys.argv_=sys.argv[:]
from se_dev import rc,fitp,POS,KEY
import numpy as np, pandas as pd
VETO='--veto' in sys.argv; SEAS=[2026] if VETO else list(range(2014,2026)); NB=3000; rng=np.random.default_rng(14); al=.10/2
E=pd.read_pickle((LAB+'/se.pkl')).reset_index(drop=True)
for c in E.columns:
    if c not in ('tm','opp','pos'): E[c]=pd.to_numeric(E[c],errors='coerce').astype(float)
E['fpan']=E.fpa*E.n/(E.n+4); E['prevn']=E.prev*4/(E.n+4); E['homec']=E.home-.5; E['spr_est']=E.me-E.med-(E.omk-E.dmk); E['dspr']=E.imp-E.oimp
NOL=['fpan','prevn','dmk','homec','dome','spr_est']; LIN=['fpan','prevn','dimp','dspr','homec','dome']; SE={'QB':[.118,.469],'RB':[.225,.273],'WR':[.162,.617],'TE':[.180,.265]}
def cmp(r,b,lab):
    d=(r-b).dropna(); wk=d.groupby(level=[0,1]).mean().values; ix=rng.integers(0,len(wk),(NB,len(wk))); lo,hi=np.percentile(wk[ix].mean(1),[100*al/2,100*(1-al/2)]); s=d.groupby(level=0).mean(); bad=[]
    for p in POS: q=d.xs(p,level=3).groupby(level=[0,1]).mean().values; ix=rng.integers(0,len(q),(NB,len(q))); bad.append(np.percentile(q[ix].mean(1),100*(1-al/2))<0)
    ok=lo>0 and (s>0).sum()>=(8 if len(SEAS)==12 else 1) and not any(bad)
    print(f"{lab:34s} {b.mean():.3f} -> {r.mean():.3f} ({d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]), seasons better {(s>0).sum()}/{len(SEAS)} | "+' '.join(f'{p} {b.xs(p,level=3).mean():.3f}->{r.xs(p,level=3).mean():.3f}' for p in POS)+('  PASS' if ok else '  no')); return ok
print(f"# Schedule Edge v2, {'2026 veto' if VETO else 'confirmation 2014-2025, walk-forward'}")
N=E[(E.yr>=2002)].copy(); N['x']=0.
A=N[N.yr.isin(SEAS)].copy(); A['new']=np.nan; A['line']=0
for S in SEAS:
    tn=N[(N.yr<S)&(N.ah>=1)]; tl=N[(N.yr<S)&(N.ah==0)&N.dimp.notna()&N.dspr.notna()]
    te=A[(A.yr==S)&(A.ah>=1)]; A.loc[te.index,'new']=fitp(tn,te,NOL)[0]; te=A[(A.yr==S)&(A.ah==0)&A.dimp.notna()&A.dspr.notna()]; A.loc[te.index,'new']=fitp(tl,te,LIN)[0]; A.loc[te.index,'line']=1
a=A[A.ah>=1]; cmp(rc(a,'new'),rc(a,'fpa'),'no line, 1-3 weeks ahead')
for h in (1,2,3): x=a[a.ah==h]; cmp(rc(x,'new'),rc(x,'fpa'),f'   {h} week(s) ahead')
for l,m in (('   as of weeks 2-4',a.t<5),('   as of weeks 5-9',(a.t>=5)&(a.t<10)),('   as of weeks 10+',a.t>=10)): x=a[m]; cmp(rc(x,'new'),rc(x,'fpa'),l)
b=A[A.line==1].copy(); b['page']=[SE[p][0]*x+SE[p][1]*y for p,x,y in zip(b.pos,b.fpa,b.dimp)]; print(); cmp(rc(b,'new'),rc(b,'page'),'next game, line posted')
# the next-4-weeks view: the page sorts by average raw points allowed
W=A.groupby(['yr','t','tm','pos']).agg(res=('res','mean'),new=('new','mean'),fpa=('fpa','mean'),ng=('w','size')).reset_index(); W=W[W.ng>=3]; W['w']=W.t; print(); cmp(rc(W,'new'),rc(W,'fpa'),'next 4 weeks, as the page sorts it')
def gap(c): 
    o={}
    for p in POS:
        v=[]
        for k,g in W[W.pos==p].groupby(['yr','t']):
            if len(g)>=24: s=g.sort_values(c); v.append(s.tail(8).res.mean()-s.head(8).res.mean())
        o[p]=round(float(np.mean(v)),2)
    return o
print('easiest 8 minus hardest 8 schedules, next 4 weeks, real points a game vs own average: page',gap('fpa'),'| v2',gap('new'))
if not VETO:
    f=N[(N.ah>=1)&(N.yr<=2025)]; g=N[(N.ah==0)&(N.yr<=2025)&N.dimp.notna()&N.dspr.notna()]
    print('\nweights fit on 2002-2025, for the page'); [print('  no line',p,w) for p,w in fitp(f,f,NOL)[1].items()]; [print('  line   ',p,w) for p,w in fitp(g,g,LIN)[1].items()]
