"""Audit, not a new search: Prospects 2.0 shortlist re-run on the repo's inputs. yr <= 2023 only."""
import sys, numpy as np, pandas as pd
D='/tmp/fa/m/scripts/backtests/prospects_v3/'; rng=np.random.default_rng(7)
def ll(y,p): p=np.clip(p,1e-6,1-1e-6); return -(y*np.log(p)+(1-y)*np.log(1-p))
def auc(y,p): a,b=p[y==1],p[y==0]; return ((a[:,None]>b[None]).mean()+.5*(a[:,None]==b[None]).mean())
def logit(X,y,C):
    X1=np.column_stack([np.ones(len(X)),X]); w=np.zeros(X1.shape[1]); R=np.diag([0]+[1/C]*X.shape[1])
    for _ in range(30):
        p=1/(1+np.exp(-np.clip(X1@w,-30,30))); g=X1.T@(p-y)+R@w; H=(X1*(p*(1-p))[:,None]).T@X1+R+1e-9*np.eye(len(w)); s=np.linalg.solve(H,g); w-=s
        if abs(s).max()<1e-7: break
    return w
def fit(Xt,y,Xe,C):
    med=np.nanmedian(Xt,0); med=np.where(np.isfinite(med),med,0); a=np.where(np.isnan(Xt),med,Xt); b=np.where(np.isnan(Xe),med,Xe); mu,sd=a.mean(0),a.std(0,ddof=1); sd=np.where(sd<1e-9,1,sd); w=logit((a-mu)/sd,y,C); return 1/(1+np.exp(-np.clip(w[0]+((b-mu)/sd)@w[1:],-30,30)))
def loco(X,y,yr,C):
    p=np.zeros(len(y))
    for c in np.unique(yr): m=yr==c; p[m]=fit(X[~m],y[~m],X[m],C)
    return p
def wf(X,y,yr,C,first=2016):
    p=np.full(len(y),np.nan)
    for c in range(first,2024): m=yr==c; p[m]=fit(X[yr<c],y[yr<c],X[m],C)
    return p
def ci(d,yr,n=4000):
    u=np.unique(yr); S=np.array([[d[yr==c].sum(),(yr==c).sum()] for c in u]); i=np.random.default_rng(3).integers(0,len(u),(n,len(u))); z=S[i,0].sum(1)/S[i,1].sum(1); return np.percentile(z,[5,95]).round(4),(d_mean:=d.mean())
num=lambda s: pd.to_numeric(s,errors='coerce')
