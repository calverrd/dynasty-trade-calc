import rk, numpy as np, pandas as pd, sys
from rk import *
N=100; rng=np.random.default_rng(5)
for pos,lams in (('QB',(.2,.4)),('TE',(.1,.15))):
    A,S,cols=setup(pos); j=S['rungs'].index(S['head']); m=(A.gP>=2).values; y=(A.hit.values>=S['head']-1e-9).astype(int); yr=A.yr.values; W=pd.read_csv(V+f'{pos.lower()}_weeks.csv'); W=W[W.yr.between(2011,2023)]
    w=W[(W.box=='P') if S['how']=='played' else W.box.isin(list('PSB'))].copy(); w['pts']=num(w.pts).fillna(0); w=w.sort_values(['yr','pick','k']); w['lag']=w.groupby(['yr','pick']).k.transform('max')-w.k; key=pd.MultiIndex.from_frame(A[['yr','pick']]); G=w.groupby(['yr','pick']).ngroup().values
    pri={c:prior(A,cols['live'],S,[k for k in np.unique(yr) if k!=c]) for c in np.unique(yr)}
    def score(col,kind):
        P=np.zeros(len(A)); f=form(S,kind,col)
        for c in np.unique(yr): B=A.copy(); B['prior']=pri[c]; P[yr==c]=f(B[yr!=c],B[yr==c])['main'][:,j]
        return F.ll(y,P)[m].mean()
    def put(p,lam,nm): e=np.exp(-lam*w.lag.values); q=pd.DataFrame({'yr':w.yr.values,'pick':w.pick.values,'n':p*e,'d':e}).groupby(['yr','pick'])[['n','d']].sum(); v=(q.n/q.d).reindex(key).values; A[nm]=np.where(np.isnan(v),A.ppg,v)
    b=score(None,'live'); print(f'{pos}: base {b:.4f}')
    for lam in lams:
        put(w.pts.values,lam,'x'); R={k:score('x',k)-b for k in('raw','sh')}; nul={'raw':[],'sh':[]}
        for i in range(N):
            o=np.lexsort((rng.random(len(w)),G)); put(w.pts.values[o],lam,'x')
            for k in nul: nul[k].append(score('x',k)-b)
        print(f'  lam {lam}: '+'; '.join(f"{'no pull' if k=='raw' else 'pulled'} {R[k]:+.4f}, his own games in random order do as well {sum(np.array(nul[k])<=R[k])}/{N} (their median {np.median(nul[k]):+.4f})" for k in nul),flush=True)
