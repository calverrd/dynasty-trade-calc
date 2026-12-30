"""Two ways to put the live WR, RB and TE models on B2S: retrain the same form on it, or keep the live fit (career-long hits) as the order and only turn its odds into B2S odds. Dec 22 2026. They come out level; the tab uses the plain retrain (live_on_b2s.py)."""
import json, sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
import os; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','..',''); sys.path.insert(0,R+'scripts/predraft'); sys.path.insert(0,R+'scripts/backtests/prospects_v3')
import pos_model as PM, wr_model_v3 as W
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score as au
from wr_model import fit as wfit
import rbte_model as RT
V=R+'scripts/backtests/prospects_v3/'
def live(p): d=json.load(open(R+f'data/predraft-{p}.json')); f=pd.DataFrame(d['rows'],columns=d['fields']); f['k']=f.pk.where(f.pk.notna(),f.bd); return f[f.k.notna()],d
lg=lambda p: np.log(np.clip(p,1e-4,1-1e-4)/(1-np.clip(p,1e-4,1-1e-4)))
MK={'WR':([10,12,14,16,18,20],14,12),'RB':([10,12,14,16,18,20],14,12),'TE':([8,10,12,14,16,18],12,10)}
def frame(pos):
    I=pd.read_csv(V+f'{pos.lower()}_inputs.csv'); f,_=live(pos.lower()); D=I.merge(f.drop(columns=['yr','n','k']).assign(yr2=f.yr,k2=f.k),left_on=['yr','pick'],right_on=['yr2','k2'],how='left',suffixes=('','_l'))
    D['lp']=np.log(D.pick); D['lr']=np.log(D['rank']+2)
    if pos=='WR': J=W.load(V+'wr_inputs.csv'); D['x2'],D['x3']=J.ed.values,J.eb.values; D['X']=list(np.column_stack([D.lr,D.x2,D.x3]))
    if pos=='RB': P=PM.load('RB'); nf=D.nf.where(D.nf.notna(),P.no_forty.fillna(.3)); D['X']=list(np.column_stack([D.lp,P.rs,nf*(D.pick>105)]))
    if pos=='TE': P=PM.load('TE'); wt=D.wt_l if 'wt_l' in D else D.wt; wt=wt.where(D.yr>=2011,P.wt); D['X']=list(np.column_stack([D.lp,(wt.astype(float)-258).clip(lower=0),P.ms.clip(upper=.22)]))
    return D
def odds(pos,T,Q,label,marks):
    """the live form fit on T for a label, odds for Q at each mark"""
    X,Y=np.stack(T.X.values).astype(float),np.stack(Q.X.values).astype(float); b=T[f'best_{label}'].values; out=[]
    if pos=='RB':
        A=np.vstack([X,Y]); n=len(X); tr=np.arange(len(A))<n; b2=np.r_[np.log1p(T.best_two.values),np.full(len(Y),np.nan)]; ys=[np.r_[(b>=k-1e-9)*1.,np.full(len(Y),np.nan)] for k in marks]; yr=np.r_[T.yr.values,Q.yr.values+1000]
        o,_,_,_=RT.calibrated(A,b2,yr,ys,tr,~tr); return np.minimum.accumulate(np.column_stack(o)/100,1)
    for k in marks:
        y=b>=k-1e-9; c=[0,1,2] if pos=='WR' or k>12 else [0,1]; md=np.nanmedian(X,0); Xf,Yf=(np.where(np.isnan(M),md,M)[:,c] for M in (X,Y)); mu,sd=Xf.mean(0),Xf.std(0)+1e-9
        out.append(LogisticRegression(C=.2 if pos=='WR' else .3,max_iter=2000).fit((Xf-mu)/sd,y).predict_proba((Yf-mu)/sd)[:,1] if y.sum()>=2 else np.full(len(Y),.5/(len(y)+1)))
    return np.minimum.accumulate(np.column_stack(out),1)
def rescale(pos,T,Q,marks,h):
    """the live fit (career-long hits) kept as the order; one logistic per mark turns its log-odds into B2S odds, learned from scores held out inside the training classes"""
    s=np.full(len(T),np.nan)
    for y in T.yr.unique(): k=(T.yr==y).values; s[k]=lg(odds(pos,T[~k],T[k],'any',[h])[:,0])
    q=lg(odds(pos,T,Q,'any',[h])[:,0]); b=T.best_two.values
    return np.minimum.accumulate(np.column_stack([LogisticRegression(C=1.0).fit(s[:,None],b>=k-1e-9).predict_proba(q[:,None])[:,1] if (b>=k-1e-9).sum()>=2 else np.full(len(Q),.5/(len(b)+1)) for k in marks]),1)
if __name__=='__main__':
    for pos in ('WR','RB','TE'):
        D=frame(pos); marks,h,s2=MK[pos]; j=marks.index(h); A,O=(D[D.yr.between(*x)].reset_index(drop=True) for x in ((2011,2023),(2005,2010)))
        for nm,B,go in (('2011-2023, held out',A,lambda f: np.vstack([f(A[A.yr!=y],A[A.yr==y]) for y in sorted(A.yr.unique())])),('2005-2010',O,lambda f: f(A,O))):
            B=B.sort_values('yr',kind='stable') if nm[:4]=='2011' else B; yb=B.best_two.values; Y=np.column_stack([(yb>=k-1e-9)*1. for k in marks]); P={'retrained on B2S':go(lambda T,Q:odds(pos,T,Q,'two',marks)),'live order, rescaled':go(lambda T,Q:rescale(pos,T,Q,marks,h))}
            L={k:PM.loss(Y,p) for k,p in P.items()}; d=L['live order, rescaled']-L['retrained on B2S']; c=PM.compare(d[:,j],0*d[:,j],B.yr.values); ca=PM.compare(d.mean(1),0*d[:,j],B.yr.values)
            print(f"{pos} {nm}: "+' | '.join(f"{k}: error {h}+ {L[k][:,j].mean():.4f}, all {L[k].mean():.4f}, AUC {au(yb>=h-1e-9,P[k][:,j]):.3f}, max {100*P[k][:,j].max():.0f}%, said {P[k][:,j].sum():.0f} hits" for k in P)+f" | rescaled minus retrained {c[0]:+.4f} [{c[1]:+.4f}, {c[2]:+.4f}], all {ca[0]:+.4f} [{ca[1]:+.4f}, {ca[2]:+.4f}] | hits {int((yb>=h-1e-9).sum())}")
