"""Independent recheck of the headline grade: written from the README's description, shares no code with wr_model_v3.py (own logistic solver, own scaling)."""
import os, sys, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=pd.read_csv(os.path.join(HERE,'wr_inputs.csv')); O=pd.read_csv(os.path.join(HERE,'wr_odds.csv')); D=D[(D.yr>=2005)&(D.yr<=2023)&(D.status=='finished')].reset_index(drop=True)
yr=D.yr.values; marks=range(4,21,2)
def logit(X,y,C=.2):                         # minimise |w|^2/2 + C*logloss by Newton steps, intercept free
    Z=np.c_[np.ones(len(X)),X]; w=np.zeros(Z.shape[1]); R=np.diag([0]+[1.]*X.shape[1])
    for _ in range(60):
        p=1/(1+np.exp(-Z@w)); g=R@w+C*Z.T@(p-y); H=R+C*(Z*(p*(1-p))[:,None]).T@Z; s=np.linalg.solve(H+1e-12*np.eye(len(H)),g); w-=s
        if abs(s).max()<1e-10: break
    return w
def ll(y,p): p=np.clip(p,1e-4,1-1e-4); return -(y*np.log(p)+(1-y)*np.log(1-p))
def new(tr,te):
    lr,sq=np.log(D['rank']+2),np.sqrt(D.pick); z=lambda s:(s-s[tr].mean())/s[tr].std()
    slot=(z(lr)+z(sq))/2; early=(z(D.breakout)+z(D.production))/2; cols=[slot]
    for c in (D.seasons,early):
        k=tr&c.notna().values; b,a=np.polyfit(slot[k],c[k],1); cols.append(c.fillna(a+b*slot))
    X=np.column_stack(cols); X=(X-X[tr].mean(0))/X[tr].std(0); W={k:logit(X[tr],hit(k)[tr]) for k in marks if hit(k)[tr].sum()>=2}; out={}
    for k in marks:
        w=np.mean([W[j][1:] for j in W if abs(j-k)<=4],0) if any(abs(j-k)<=4 for j in W) else W[max(W)][1:]; lo,hi=-30,30; t=max(hit(k)[tr].sum(),.5)
        for _ in range(100): m=(lo+hi)/2; lo,hi=(m,hi) if (1/(1+np.exp(-(m+X[tr]@w)))).sum()<t else (lo,m)
        out[k]=1/(1+np.exp(-(m+X[te]@w)))
    return np.minimum.accumulate(np.column_stack([out[k] for k in marks]),1)
def old(tr,te):
    X=np.column_stack([np.log(D['rank']+2),D.site_early_declare.fillna(D.flag_early_declare),D.site_breakout.fillna(D.flag_breakout)]).astype(float); mu,sd=np.nanmean(X[tr],0),np.nanstd(X[tr],0); X=np.nan_to_num((X-mu)/sd)
    P=[]
    for k in marks:
        y=hit(k)[tr]
        if y.any(): w=logit(X[tr],y); P.append(1/(1+np.exp(-(w[0]+X[te]@w[1:]))))
        else: P.append(np.full(te.sum(),.5/(tr.sum()+1)))
    return np.minimum.accumulate(np.column_stack(P),1)
def jan(tr,te):                               # the planned January best-two model: rank, Breakout Score, early breakout; ridge strength 1; missing = training median; odds sorted
    X=np.column_stack([np.log(D['rank']+2),D.site_breakout_score,D.site_breakout.fillna(D.flag_breakout)]).astype(float); md=np.nanmedian(X[tr],0); X=np.where(np.isnan(X),md,X); X=(X-X[tr].mean(0))/X[tr].std(0); P=[]
    for k in marks:
        y=hit(k)[tr]
        if y.any(): w=logit(X[tr],y,1.); P.append(1/(1+np.exp(-(w[0]+X[te]@w[1:]))))
        else: P.append(np.full(te.sum(),.5/(tr.sum()+1)))
    return -np.sort(-np.column_stack(P),1)
def auc(y,p): r=pd.Series(p).rank().values; n=y.sum(); return (r[y>0].sum()-n*(n+1)/2)/(n*(len(y)-n))
for label in ('two','any'):
    best=D['best_'+label].values; hit=lambda k:(best>=k-1e-9).astype(float); Y=np.column_stack([hit(k) for k in marks])
    def run(models,use):
        P={}
        for n,f in models.items():
            P[n]=np.full((len(D),9),np.nan)
            for c in np.unique(yr[use]): te=yr==c; P[n][te]=f(use&~te,te)
            P[n]=P[n][use]
        return P
    for lab,use,M in (('2011-2023',yr>=2011,dict(new=new,january=jan,current=old)),):
        P=run(M,use); L={n:ll(Y[use],p) for n,p in P.items()}; print(label,lab,int(use.sum()),'WRs |',' | '.join(f"{n}: 14+ {L[n][:,5].mean():.4f} 12+ {L[n][:,4].mean():.4f} all {L[n].mean():.4f} AUC14 {auc(Y[use][:,5],P[n][:,5]):.3f}" for n in P))
        for n in list(M)[1:]: d=L['new']-L[n]; print(f"    new - {n}: 14+ {d[:,5].mean():+.4f}, better in {sum(d[yr[use]==c,5].mean()<0 for c in np.unique(yr[use]))} of {len(np.unique(yr[use]))}; all marks {d.mean():+.4f}, better in {sum(d[yr[use]==c].mean()<0 for c in np.unique(yr[use]))}")
        q=O[(O.yr>=2011)&(O.yr<=2023)].merge(D.loc[use,['yr','pick','name']].assign(mine=100*P['new'][:,5]),on=['yr','pick','name']); print('    largest gap between these odds and wr_odds.csv, in points:',round(float((q[f'{label}_p14']-q.mine).abs().max()),3),'on',len(q))
