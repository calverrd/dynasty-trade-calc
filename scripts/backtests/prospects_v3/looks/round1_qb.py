import numpy as np, pandas as pd, pm, engine as E, sys
from sklearn.linear_model import LogisticRegression
M=[10,12,14,16,18,20,22,24,26]; h=20; ih=M.index(h)
def load():
    D=pd.read_csv('../qb_inputs.csv'); D['lp']=np.log(D.pick); D['lr']=np.log(D['rank']+2); D['sq']=np.sqrt(D.pick); D['best']=D.best_two; return D
def current(T,Q):
    P=[]
    for k in M:
        c=['lp','rush_share']; md=T[c].median(); X,Y=T[c].fillna(md),Q[c].fillna(md); mu,sd=X.mean(),X.std(ddof=0)+1e-9; y=T.best.values>=k-1e-9; P.append(LogisticRegression(C=.3,max_iter=2000).fit((X-mu)/sd,y).predict_proba((Y-mu)/sd)[:,1] if y.any() else np.full(len(Q),.5/(len(y)+1)))
    return np.minimum.accumulate(np.column_stack(P),1)
z=lambda s:(s-s.mean())/s.std()
if __name__=='__main__':
    D=load(); D=D[(D.status=='finished')&(D.yr>=2005)].reset_index(drop=True); D['pass_eff']=pd.concat([z(D.aya_best),z(D.cmp_final),z(D.td_final)],axis=1).mean(axis=1); A=D[D.yr>=2011].reset_index(drop=True); yr=A.yr.values; ALL=np.ones(len(A),bool)
    N=['rush_share','pass_eff','aya_best','int_final','log_starts','age','seasons','ed3','log_hs','wt']; X=E.Data(A,N,M); base={'draft slot':pm.held_out(A,pm.slot(M)),'current':pm.held_out(A,current)}; C=pm.grade(A,base['current'],M)
    fw={n:pm.held_out(A,f,2015) for n,f in (('draft slot',pm.slot(M)),('current',current))}; ok=yr>=2015; AF=A[ok].reset_index(drop=True)
    def show(n,P,F=None,W=None):
        g=pm.grade(A,P,M); a,b=pm.compare(g[h],C[h],yr),pm.compare(g['all'],C['all'],yr); q=pm.grade(AF,F[ok],M) if F is not None else None
        print(f"  {n:34s} 20+ {g[h].mean():.4f} ({100*a[0]/C[h].mean():+5.1f}% [{a[1]:+.4f},{a[2]:+.4f}] {a[3]:2d}/13)  all {g['all'].mean():.4f} ({100*b[0]/C['all'].mean():+5.1f}% [{b[1]:+.4f},{b[2]:+.4f}] {b[3]:2d}/13)  AUC 20+ {pm.auc(A,P,M,h):.3f} 16+ {pm.auc(A,P,M,16):.3f}  16+ {g[16].mean():.4f}"+(f" | fwd {q[h].mean():.4f} {q['all'].mean():.4f}" if q is not None else '')+(f" | w {np.round(W,2)}" if W is not None else ''))
    def fwd(c,f,cc,sp):
        P=np.full((len(A),len(M)),np.nan)
        for y in range(2015,2024): p,_=X.run(yr<y,c,f,cc,sp); P[yr==y]=p[yr==y]
        return P
    for n,p in base.items(): show(n,p,fw[n])
    print(' form'); 
    for f in (0,2,1):
        for c in (['rush_share'],[]): show(f"form {f} {'+ rushing share' if c else 'draft only'}",X.loco(ALL,c,f,.5,1),fwd(c,f,.5,1),X.run(ALL,c,f,.5,1)[1][ih])
    print(' one input on top (form 2)'); 
    for c in N[1:]: show('+ '+c,X.loco(ALL,['rush_share',c],2,.5,1),fwd(['rush_share',c],2,.5,1),X.run(ALL,['rush_share',c],2,.5,1)[1][ih])
