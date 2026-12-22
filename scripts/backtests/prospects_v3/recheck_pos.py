"""Independent recheck of the RB, TE and QB grades. Written from the description at the top of pos_model.py; shares no code with it (own solver, own scaling, own fills, own AUC). Reads only <pos>_inputs.csv and <pos>_odds.csv."""
import os, numpy as np, pandas as pd
from scipy.optimize import minimize
H=os.path.dirname(os.path.abspath(__file__))
def logistic(X,y,C):
    n,p=X.shape; s=np.where(y,1.,-1.)
    def f(v): m=s*(X@v[:p]+v[p]); l=np.logaddexp(0,-m); g=-s/(1+np.exp(m)); return C*l.sum()+.5*v[:p]@v[:p], np.r_[C*(X.T@g)+v[:p], C*g.sum()]
    return minimize(f,np.r_[np.zeros(p),np.log((y.mean()+1e-3)/(1-y.mean()+1e-3))],jac=True,method='L-BFGS-B',options=dict(maxiter=5000,ftol=1e-14,gtol=1e-9)).x[:p]
def shift(z,hits):
    lo,hi=-40.,40.
    for _ in range(200): m=(lo+hi)/2; lo,hi=(m,hi) if (1/(1+np.exp(-(m+z)))).sum()<hits else (lo,m)
    return (lo+hi)/2
def std(train,x): return (x-np.nanmean(train))/np.nanstd(train,ddof=1)
def features(pos,tr,D):
    a=D[tr]; col=lambda n: D[n].values.astype(float); t=lambda n: a[n].values.astype(float); L,R,Q=np.log(col('pick')),np.log(col('rank')+2),np.sqrt(col('pick'))
    if pos=='QB': d=std(L[tr],L); e=[col('rush_share'),col('log_starts')]
    else: d=(std(L[tr],L)+std(R[tr],R)+std(Q[tr],Q))/3
    if pos=='RB': rs=np.where(np.isnan(col('site_rs'))&(D.yr.values<2011),col('rs6'),col('site_rs')); nf=np.where(np.isnan(col('no_forty')),.3,col('no_forty'))*(col('pick')>105); e=[rs,nf,col('wyd_car')]
    if pos=='TE':
        ms=np.where(np.isnan(col('site_ms'))&(D.yr.values<2011),col('ys6'),col('site_ms')); k=np.column_stack([std(ms[tr],ms),std(t('ryd_adj'),col('ryd_adj')),std(t('rs_best'),col('rs_best'))]); e=[np.nanmean(k,1),np.where(np.isnan(col('wt')),np.nan,np.maximum(col('wt')-258,0))]
    out=[d]
    for x in e: ok=tr&~np.isnan(x); b=np.cov(d[ok],x[ok])[0,1]/np.var(d[ok],ddof=1); out.append(np.where(np.isnan(x),x[ok].mean()+b*(d-d[ok].mean()),x))
    return np.column_stack(out)
def predict(pos,D,tr,marks,C,cols=None):
    F=features(pos,tr,D); F=F if cols is None else F[:,cols]; m,s=F[tr].mean(0),F[tr].std(0); Z=(F-m)/s; y=D.best_two.values; w=[]
    for k in marks: h=y[tr]>=k-1e-9; w.append(logistic(Z[tr],h,C) if h.sum()>=2 else None)
    P=np.zeros((len(D),len(marks)))
    for j in range(len(marks)):
        near=[w[i] for i in (j-1,j,j+1) if 0<=i<len(marks) and w[i] is not None] or [[v for v in w if v is not None][-1]]; b=np.mean(near,0); z=Z@b; hits=max((y[tr]>=marks[j]-1e-9).sum(),.5); P[:,j]=1/(1+np.exp(-(shift(z[tr],hits)+z)))
        if j: P[:,j]=np.minimum(P[:,j],P[:,j-1])
    return P
def auc(p,y): r=pd.Series(p).rank().values; n=y.sum(); return (r[y].sum()-n*(n+1)/2)/(n*(~y).sum())
for pos,marks,C,head in (('RB',list(range(4,21,2)),1.,14),('TE',list(range(4,19,2)),.5,12),('QB',list(range(10,27,2)),.5,20)):
    D=pd.read_csv(os.path.join(H,f'{pos.lower()}_inputs.csv')); D=D[D.yr>=2011].reset_index(drop=True); done=D.yr.values<=2023; P=np.full((len(D),len(marks)),np.nan)
    for c in range(2011,2024): P[D.yr.values==c]=predict(pos,D,done&(D.yr.values!=c),marks,C)[D.yr.values==c]
    P[~done]=predict(pos,D,done,marks,C)[~done]; j=marks.index(head); y=D.best_two.values; ll=lambda k,q: -(np.where(y[done]>=k-1e-9,np.log(np.clip(q,1e-4,1-1e-4)),np.log(1-np.clip(q,1e-4,1-1e-4)))).mean()
    O=pd.read_csv(os.path.join(H,f'{pos.lower()}_odds.csv')); m=D[['yr','pick','name']].assign(mine=100*P[:,j]).merge(O[['yr','pick','name',f'two_p{head}']],on=['yr','pick','name']); assert len(m)==len(D)==len(O)
    print(f"{pos}: {done.sum()} finished, {int((y[done]>=head-1e-9).sum())} at {head}+ | log loss {head}+ {ll(head,P[done,j]):.4f}, all marks {np.mean([ll(k,P[done,i]) for i,k in enumerate(marks)]):.4f}, AUC {auc(P[done,j],y[done]>=head-1e-9):.3f} | largest gap to {pos.lower()}_odds.csv: {(m.mine-m[f'two_p{head}']).abs().max():.3f} points over {len(m)} players")
