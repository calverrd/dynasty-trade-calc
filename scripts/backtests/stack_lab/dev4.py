import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from mixlib import *
d=frame(); F=inputs(d); G=pd.read_pickle((LAB+'/g3.pkl')); D=G[G.season<=2021].copy().reset_index(drop=True)
WE=0.35
FE=['sl','oursf','gap','has_ours']+LINE+F
def fr(tr,te,f,a):
    o=pd.Series(0.0,index=te.index)
    for p in POS:
        t=tr[tr.position==p]; m=te.position==p; ff=[c for c in f if t[c].notna().any() and t[c].nunique()>1]; r=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=a)); r.fit(t[ff],t.ppr-t.base); o[m]=r.predict(te.loc[m,ff])
    return o
def fh(tr,te,f):
    f=f+['isQB','isRB','isWR']; h=HistGradientBoostingRegressor(max_depth=3,learning_rate=.03,max_iter=150,min_samples_leaf=200,l2_regularization=50.,random_state=42).fit(tr[f],tr.ppr-tr.base); return pd.Series(h.predict(te[f]),index=te.index)
R=[]
for S in (2020,2021):
    tr,te=D[D.season!=S].copy(),D[D.season==S].copy(); tc=tr[tr.season>=2020]; tr['ep']=curve(tc,tr); te['ep']=curve(tc,te)
    for x in (tr,te): x['E']=(x.inc+WE*(x.ep-x.inc)).fillna(x.inc); x['base']=x.E; x['epgap']=x.ep-x.sl
    f=FE+['ep','epgap','ecr_sd']; r3,r10,h=fr(tr,te,f,3000.),fr(tr,te,f,10000.),fh(tr,te,f)
    te['E_r3000']=te.E+r3; te['E_r10000']=te.E+r10; te['E_hgb']=te.E+h; te['E_avg']=te.E+(r3+h)/2; te['E_half']=te.E+(r3+h)/4
    small=['sl','oursf','ep','gap','epgap','ecr_sd','has_ours']; te['E_small']=te.E+fr(tr,te,small,300.); R.append(te)
R=pd.concat(R); rep(R,['inc','E','E_r3000','E_r10000','E_hgb','E_avg','E_half','E_small'])
print('\nagainst E:'); rep(R,['E_r3000','E_r10000','E_hgb','E_avg','E_half','E_small'],base='E')
b=pd.cut(R.sl,[0,3,6,10,15,40]); print('\nbias by Sleeper band (shown minus actual):'); print(R.groupby(b).apply(lambda g:pd.Series({c:round((g[c]-g.ppr).mean(),2) for c in ['sl','inc','E','E_avg']}|{'n':len(g)})).to_string())
for c in ['E','E_avg']: a,b,n,la,lb=ss(R,c,'inc'); print(c,'start/sit %.4f vs inc %.4f on %d pairs, points lost %.3f vs %.3f'%(a,b,n,la,lb))
