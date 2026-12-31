import sys; BASE = sys.argv[1]      # a folder with the copies README.md describes
# Prospects: the live forms retrained on B2S (p2a) against Patch 2 (p2b). Classes through 2023 only; the 2024-2026 rows are dropped before anything is fit
import sys, os, warnings, numpy as np, pandas as pd, importlib.util
warnings.filterwarnings('ignore'); from sklearn.metrics import roc_auc_score as AU
def load(n,root):
    sys.argv=['x',root]; h=root+'/scripts/backtests/prospects_v3'; sys.path[:0]=[h]; 
    for m in ('pos_model','wr_model_v3'): sys.modules.pop(m,None)
    s=importlib.util.spec_from_file_location(n,h+'/live_on_b2s.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.path.remove(h); return m
O,N=load('o',BASE + '/p2a'),load('n',BASE + '/p2b'); L=lambda y,p:-(y*np.log(np.clip(p,1e-3,1-1e-3))+(1-y)*np.log(1-np.clip(p,1e-3,1-1e-3)))
def boot(d,yr): c=np.unique(yr); S=np.array([[d[yr==k].sum(),(yr==k).sum()] for k in c]); i=np.random.default_rng(11).integers(0,len(c),(20000,len(c))); z=S[i,0].sum(1)/S[i,1].sum(1); return np.quantile(z,.05),np.quantile(z,.95)
for pos in ('WR','RB','TE'):
    S=O.SPEC[pos]; h=S['head']; mk=[S['second'],h,S['top']]; j=1; D={}
    for n,V in (('live',O),('patch',N)): F,_=V.frame(pos); F=F[F.yr<=2023].sort_values(['yr','pick'],kind='stable').reset_index(drop=True); D[n]=(V,F)
    for split in ('LOCO 2011-23','WF 2015-23','OOS 2005-10'):
        P={}
        for n,(V,F) in D.items():
            A=F[F.yr>=2011].reset_index(drop=True); B=F[F.yr.between(2005,2010)].reset_index(drop=True)
            if split[0]=='O': P[n]=V.odds(pos,A,B,'two',mk)[:,j]; T=B
            else: ys=range(2011,2024) if split[0]=='L' else range(2015,2024); T=A[A.yr>=ys[0]].reset_index(drop=True); P[n]=np.concatenate([V.odds(pos,A[A.yr!=y] if split[0]=='L' else A[A.yr<y],A[A.yr==y],'two',mk)[:,j] for y in ys])
        y=(T.best_two.values>=h-1e-9)*1.; yr=T.yr.values; d=L(y,P['patch'])-L(y,P['live']); lo,hi=boot(d,yr); c=pd.Series(d).groupby(yr).sum(); b=np.argmin(d); keep=np.arange(len(d))!=b; k=int(round(sum(y))); top=lambda p:int(y[np.argsort(-p,kind='stable')[:k]].sum())
        print(f"{pos} {split} n {len(y)} hits {int(y.sum())} | live {L(y,P['live']).mean():.4f} auc {AU(y,P['live']):.3f} top{k} {top(P['live'])} | patch {L(y,P['patch']).mean():.4f} auc {AU(y,P['patch']):.3f} top{k} {top(P['patch'])} | {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] {int((c<0).sum())}/{len(c)}; without {(T.n.where(T.n.notna(),T.name))[b]} {d[keep].mean():+.4f}; without {c.idxmin()} {d[yr!=c.idxmin()].mean():+.4f}",flush=True)
