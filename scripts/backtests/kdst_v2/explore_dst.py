"""D/ST input sets against the live formula, 2006-2017 (development only; see explore.py). usage: RAW_DIR=... LAB_DIR=... python3 explore_dst.py > out/explore_dst_2006_2017.txt"""
import os
import numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
RAW=os.environ['RAW_DIR']; L=os.environ['LAB_DIR']+'/kd'
def pairs(d,p,y,grp=('season','week')):
    """per-week (concordant, comparable) counts"""
    out={}
    for k,g in d.groupby(list(grp)):
        a,b=g[p].values,g[y].values; i,j=np.triu_indices(len(a),1); da,db=a[i]-a[j],b[i]-b[j]; m=(db!=0)&(da!=0); out[k]=((da[m]*db[m]>0).sum(),m.sum())
    return pd.DataFrame(out,index=['c','n']).T
def cmp(d,a,b,y,k=1,seed=1,nb=3000):
    """a minus b: pairs right (points), squared error, abs error; week clusters"""
    rng=np.random.default_rng(seed); A,B=pairs(d,a,y),pairs(d,b,y); g=d.groupby(['season','week']); se=pd.DataFrame({'q':(d[a]-d[y])**2-(d[b]-d[y])**2,'n':1.0}).groupby([d.season,d.week]).sum()
    ix=rng.integers(0,len(A),(nb,len(A))); pa=A.c.values[ix].sum(1)/A.n.values[ix].sum(1); pb=B.c.values[ix].sum(1)/B.n.values[ix].sum(1); q=(5/k,100-5/k)
    dp=100*(pa-pb); ds=se.q.values[ix].sum(1)/se.n.values[ix].sum(1)
    s=lambda D:D.groupby(level=0).sum(); sa,sb=s(A),s(B); by=100*(sa.c/sa.n-sb.c/sb.n); sq=se.groupby(level=0).sum(); bq=sq.q/sq.n
    ma=lambda c:np.abs(d[c]-d[y]).mean(); mm=lambda c:np.abs(d[c]-(d[c]-d[y]).mean()-d[y]).mean()
    return dict(n=len(d),pa=100*A.c.sum()/A.n.sum(),pb=100*B.c.sum()/B.n.sum(),dp=100*(A.c.sum()/A.n.sum()-B.c.sum()/B.n.sum()),lo=np.percentile(dp,q[0]),hi=np.percentile(dp,q[1]),yrs=f"{(by>0).sum()}/{len(by)}",dq=se.q.sum()/se.n.sum(),qlo=np.percentile(ds,q[0]),qhi=np.percentile(ds,q[1]),qy=f"{(bq<0).sum()}/{len(bq)}",mae=(ma(a),ma(b)),mm=(mm(a),mm(b)))
def show(lab,r): print(f"{lab:34s} pairs {r['pa']:.2f} vs {r['pb']:.2f}  {r['dp']:+.2f} [{r['lo']:+.2f},{r['hi']:+.2f}] {r['yrs']:>5s} | sq {r['dq']:+.3f} [{r['qlo']:+.3f},{r['qhi']:+.3f}] {r['qy']:>5s} | miss {r['mae'][0]:.3f} vs {r['mae'][1]:.3f}, matched {r['mm'][0]:.3f} vs {r['mm'][1]:.3f}",flush=True)
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import HistGradientBoostingRegressor as H
f=pd.read_pickle(L+'/feat0.pkl'); b=pd.read_pickle(L+'/base.pkl')
d=f.merge(b[['season','week','tm','live_d','src']].rename(columns={'tm':'opp'}),on=['season','week','opp']); d=d[(d.season>=2000)&(d.week>=3)&d.live_d.notna()].copy()
d['sp']=-d.spread; d['dh']=1-d.home; d['dome']=(d.roof=='dome').astype(float); d['late']=(d.week>=13).astype(float); d['mnf']=(d.weekday=='Monday').astype(float); d['tnf']=(d.weekday=='Thursday').astype(float); d['rd']=(d.orest-d.rest).clip(-7,7)
lg=d.lg_dpts; Y=d.dpts-lg; d['imp2']=(d.imp-22)**2/10; d['lowimp']=(17-d.imp).clip(lower=0); d['hiimp']=(d.imp-26).clip(lower=0)
def wf(F,mk,yrs=range(2006,2018),wt=None,y=Y):
    p=pd.Series(np.nan,index=d.index)
    for S in yrs:
        tr=d.season<S; te=d.season==S; m=mk(); X=d.loc[tr,F]; w=None if wt is None else 0.5**((S-1-d.season[tr])/wt)
        if hasattr(m,'steps'): m.fit(X,y[tr],**({} if w is None else {m.steps[-1][0]+'__sample_weight':w}))
        else: m.fit(X,y[tr],sample_weight=w)
        p[te]=m.predict(d.loc[te,F])
    return p
R=lambda a=200.: (lambda: make_pipeline(StandardScaler(),Ridge(a)))
G=lambda: H(max_depth=3,learning_rate=0.03,max_iter=150,min_samples_leaf=150,l2_regularization=20.,random_state=0)
line=['imp','sp','dh','dome']; own=['D_dpts','O_dpts']; parts=['D_d_sack','O_d_sack','D_d_int','O_d_int','D_pab','O_pab','O_fl','D_fl']; eff=['D_pepa','O_pepa','D_hit','O_hit','D_db','O_db','D_epa','O_epa']
D=d[d.season.between(2006,2017)]
sets={'implied total only':['imp'],'line + place':line,'line + own/opp points':line+own,'line + parts':line+parts,'line + own + parts':line+own+parts,'line + parts + efficiency':line+parts+eff,'all + calendar':line+own+parts+eff+['late','mnf','tnf','rd','div','imp2','lowimp','hiimp','total']}
print('D/ST, dev 2006-2017 (walk-forward ridge), against the live formula; rows',len(D))
for k,F in sets.items():
    for wt in (None,6):
        p=wf(F,R(),wt=wt)+lg; D=d[d.season.between(2006,2017)].assign(p=p); show(k+(' hl6' if wt else ''),cmp(D,'p','live_d','dpts'))
for k in ('line + parts','line + parts + efficiency','all + calendar'):
    p=wf(sets[k],G)+lg; D=D.assign(p=p); show('trees: '+k,cmp(D,'p','live_d','dpts')); q=wf(sets[k],R())+lg; D=D.assign(p=(p+q)/2); show('avg: '+k,cmp(D,'p','live_d','dpts'))
