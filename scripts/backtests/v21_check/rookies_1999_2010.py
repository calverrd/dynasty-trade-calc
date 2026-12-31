import sys; BASE = sys.argv[1]      # a folder with the copies README.md describes
# season end, classes 1999-2010, log(pick) as the draft-day odds, each class held out: the shipped form and the patched one, and what each part does
import sys, os, warnings, importlib.util, numpy as np, pandas as pd
warnings.filterwarnings('ignore'); H=BASE + '/r1a/scripts/backtests/rookies_v2'
def load(n,p): s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
A=load('fa',H+'/forms.py'); B=load('fb',BASE + '/r1b/scripts/backtests/rookies_v2/forms.py')
src=open(BASE + '/r1b/scripts/backtests/rookies_v2/forms.py').read()
def var(n,*r):
    s=src
    for a,b in r: assert s.count(a)>=1,(n,a[:50]); s=s.replace(a,b)
    q=BASE + f'/v_{n}.py'; open(q,'w').write(s); return load('v_'+n,q)
g=open(H+'/forms.py').read(); a1='np.column_stack([T.prior.values, a]), np.column_stack([Q.prior.values, b])'; assert g.count(a1)==1
open(BASE + '/v_avail.py','w').write(g.replace(a1,'np.column_stack([T.prior.values, a, T.A.values]), np.column_stack([Q.prior.values, b, Q.A.values])')); AV=load('v_avail',BASE + '/v_avail.py')
M=dict(shipped=A,avail_only=AV,patch=B)
def go(era,prior_of,label):
    for pos in ('WR','RB','TE','QB'):
        R=pd.read_csv(f'{H}/{pos.lower()}_rookies.csv'); W=pd.read_csv(f'{H}/{pos.lower()}_weeks.csv'); R=R[R.yr.between(*era)].sort_values(['yr','pick']).reset_index(drop=True); W=W[W.yr.between(*era)]; assert R.yr.max()<=2023
        out={}
        for n,F in M.items():
            S=F.SPEC[pos]; j=S['rungs'].index(S['head']); E=F.after(R,W,F.FINAL,S); pr=prior_of(pos,R); P=np.zeros(len(R)); m=(E.gP>=2).values
            for c in sorted(R.yr.unique()):
                q=(R.yr==c).values; E2=E.assign(prior=pr[c]) if isinstance(pr,dict) else E.assign(prior=pr); r=F.paths(S)(E2[~q].reset_index(drop=True),E2[q].reset_index(drop=True)); P[q]=(r['main'] if isinstance(r,dict) else r)[:,j]
            out[n]=P
        y=(R.hit.values>=S['head']-1e-9)*1; yr=R.yr.values; l={n:A.ll(y,p) for n,p in out.items()}
        line=f"{label} {pos} n {m.sum()} hits {y[m].sum()} | "+"  ".join(f"{n} {l[n][m].mean():.4f} auc {A.auc(y[m],out[n][m]):.3f}" for n in M)
        for n in ('avail_only','patch'):
            d=(l[n]-l['shipped'])[m]; lo,hi=A.boot(d,yr[m]); c=pd.Series(d).groupby(yr[m]).sum(); i=np.argsort(d)[:1]; w=c.idxmin(); d2=d[yr[m]!=w]; line+=f"\n      {n}: {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] {int((c<0).sum())}/{len(c)}; without its best class ({w}) {d2.mean():+.4f}"
        print(line,flush=True)
go((1999,2010),lambda p,R:-np.log(R.pick.values.astype(float)),'1999-2010')
