#!/usr/bin/env python3
"""How often January's exam of ESPN's number (PLAN.md) would pass: 600 made-up seasons of 18 weeks drawn from the 71 good weeks of 2022-2025, with the gain as it was seen, with half of it, none of it, and as much harm. Reads lab.py --run's own file; 2026 isn't in it.
usage: SL= REPO= RAW_DIR= LAB_DIR= python3 power.py (the folders of lab.py)"""
import os, sys
import numpy as np, pandas as pd
sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","proj_dec28")]; sys.argv=["cons.py","check"]
import cons as C
R=pd.read_pickle(os.path.expanduser("~/proj_lab/where/third.pkl")); R=R[~((R.season==2023)&(R.week==1))].reset_index(drop=True)
R["d"]=(R.new-R.ppr)**2-(R.now-R.ppr)**2; late=(R.es_raw<=1)&(R.sl>=4); K=R.groupby(["season","week"]).ngroup().values; n=K.max()+1; P=C.POS
D=np.zeros((n,6,2)); S=np.zeros((n,5,3))
for k in range(n):
    q=R[K==k]; D[k,0]=q.d.sum(),len(q); l=q[~late[q.index]]; D[k,5]=l.d.sum(),len(l); a,b,m,_,_=C.ss(q.reset_index(drop=True),"new","now"); S[k,0]=a*m,b*m,m
    for j,p in enumerate(P,1): z=q[q.position==p].reset_index(drop=True); D[k,j]=z.d.sum(),len(z); a,b,m,_,_=C.ss(z,"new","now"); S[k,j]=(a*m,b*m,m) if m else (0,0,0)
print("whole:", 100*(S[:,0,0].sum()-S[:,0,1].sum())/S[:,0,2].sum(), S[:,0,2].sum())
r=np.random.default_rng(4)
def one(D,S):
    s=r.integers(0,n,18); d,c=D[s],S[s]; i=r.integers(0,18,(300,18)); m=d[:,:,0].sum(0)/d[:,:,1].sum(0); b=d[i][...,0].sum(1)/d[i][...,1].sum(1); lo,hi=np.quantile(b,[.025,.975],axis=0); g=(c[:,0,0]-c[:,0,1]).sum()/c[:,0,2].sum(); gb=(c[i][:,:,0,0]-c[i][:,:,0,1]).sum(1)/c[i][:,:,0,2].sum(1)
    return [hi[0]<0, m[0]<=-.09, g>=0, np.quantile(gb,.975)>=0, not (lo[1:5]>0).any(), m[5]<0]
def rep(nm,D,S,N=600): X=np.array([one(D,S) for _ in range(N)]); print(nm,"lines:",X.mean(0).round(3),"| as filed (1,3,5,6):",X[:,[0,2,4,5]].all(1).mean().round(3),"| amended (2,4,5,6):",X[:,[1,3,4,5]].all(1).mean().round(3))
rep("gain as seen",D,S)
def shift(f): Z,T=D.copy(),S.copy(); [Z.__setitem__((slice(None),j,0),Z[:,j,0]+f*(-D[:,j,0].sum()/D[:,j,1].sum())*Z[:,j,1]) for j in range(6)]; [T.__setitem__((slice(None),j,0),T[:,j,0]-f*((S[:,j,0]-S[:,j,1]).sum()/S[:,j,2].sum())*T[:,j,2]) for j in range(5)]; return Z,T
rep("half the gain",*shift(.5)); rep("no gain",*shift(1.)); rep("as bad as it seemed good",*shift(2.))
