import json,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression
d=json.load(open(__import__('sys').argv[1]))
LL=lambda y,p:-(y*np.log(np.clip(p,1e-3,1-1e-3))+(1-y)*np.log(1-np.clip(p,1e-3,1-1e-3)))
def auc(y,p): a,b=p[y==1],p[y==0]; return ((a[:,None]>b[None]).mean()+.5*(a[:,None]==b[None]).mean()) if len(a) and len(b) else np.nan
lg=lambda p:np.log(np.clip(p,.002,.998)/(1-np.clip(p,.002,.998)))
rng=np.random.default_rng(3); print('built',d['built'],'last done',d['last_done'])
for p,v in d['pos'].items():
    X=pd.DataFrame(v['players']); 
    if p=='WR': print('fields',list(X.columns))
    X=X[(X.yr.between(2011,2023))&X.now.notna()&X.best.notna()&X.settled.astype(bool)].copy(); y=(X.best>=v['mark']).astype(float).values; q=X.now.values/100
    base={}
    for n,c in (('pre-draft odds only',['l']),('rookie PPG only',['ppg']),('both',['l','ppg'])):
        X['l']=lg(X.pd.fillna(X.pd.median())/100); o=np.zeros(len(X))
        for c_ in X.yr.unique():
            tr,te=(X.yr!=c_).values,(X.yr==c_).values; Z=X[c].fillna(0).values.astype(float); mu,sd=Z[tr].mean(0),Z[tr].std(0)+1e-9; o[te]=LogisticRegression(C=1.).fit((Z[tr]-mu)/sd,y[tr]).predict_proba((Z[te]-mu)/sd)[:,1]
        base[n]=o
    s=LogisticRegression(C=1e6).fit(lg(q)[:,None],y).coef_[0][0]
    print(f"\n{p} {v['mark']}+: n {len(X)} hits {int(y.sum())} | log loss {LL(y,q).mean():.3f} base rate {LL(y,np.full(len(y),y.mean())).mean():.3f} | AUC {auc(y,q):.3f} | slope {s:.2f} | said {q.mean():.1%} did {y.mean():.1%}")
    for n,o in base.items():
        dl=LL(y,q)-LL(y,o); cl=X.yr.unique(); S=np.array([[dl[(X.yr==c).values].sum(),(X.yr==c).sum()] for c in cl]); i=rng.integers(0,len(cl),(5000,len(cl))); m=S[i,0].sum(1)/S[i,1].sum(1); print(f"   vs {n}: {LL(y,o).mean():.3f} (AUC {auc(y,o):.3f}); model minus it {dl.mean():+.4f} [90% {np.quantile(m,.05):+.4f}, {np.quantile(m,.95):+.4f}]")
    print('   said/did: '+'; '.join(f"{a}-{b}% {q[m].mean():.0%}/{y[m].mean():.0%} (n {m.sum()})" for a,b in ((0,10),(10,25),(25,50),(50,75),(75,101)) for m in [(X.now.between(a,b,inclusive='left')).values] if m.any()))
    print('   era said/did: '+'; '.join(f"{a}-{b} {q[m].mean():.0%}/{y[m].mean():.0%}" for a,b in ((2011,2015),(2016,2019),(2020,2023)) for m in [X.yr.between(a,b).values]))
    X['q'],X['y']=q,y; w=X.assign(miss=LL(y,q)).sort_values('miss',ascending=False).head(5); print('   biggest misses: '+', '.join(f"{a} {b} said {c:.0%} best {e}" for a,b,c,e in zip(w.n,w.yr,w.q,w.best)))
