#!/usr/bin/env python3
"""Written after the choosing step printed (Dec 28 2026): does the per-game input path find a signal? The filed self-test only used the simple path. Also how alike each input is to his points. No odds scored. Same environment as lab.py"""
import os,sys; sys.argv=["lab.py",""]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lab as Z, numpy as np
cc=lambda a,b: float(round(np.corrcoef(a,b)[0,1],2))
D=Z.load(); A={p:{Z.F.FINAL:Z.state(D[p][0],D[p][1],Z.F.FINAL,Z.F.SPEC[p])} for p in Z.POS}; F=Z.F.FINAL; r=np.random.default_rng(3)
X={}
for p in Z.POS:
    a=A[p][F]; n=a.gP.clip(lower=1).values; sig=.5*a.nx.values+r.normal(size=len(a))*2+5
    X[p]={F:a.assign(s_xfp=sig*n, v_xfp=4.0, s_fd=(r.normal(size=len(a))*2+5)*n, v_fd=4.0, s_share=a.pts/50, v_share=a['var']/2500)}
for c in (2015,2020): print(c,"per-game path: made-up signal, noise, his own points under another name:",{k:float(round(v,1)) for k,v in Z.gains(D,X,c,["xfp","fd","share"]).items()})
for p in Z.POS:
    a=A[p][F]; m=(a.gP>=2); S=Z.F.SPEC[p]; q=a[m].assign(prior=a.prior[m]); print(p,"correlation with his shown points / with the average of Years 2-3:",{s:(cc(Z.column(q,q,s,S)[0]+1e-12*np.arange(len(q)),Z.F.shown(q,q,S)[0]),cc(Z.column(q,q,s,S)[0]+1e-12*np.arange(len(q)),q.nx)) for s in Z.SIG}, "points:",cc(Z.F.shown(q,q,S)[0],q.nx))
