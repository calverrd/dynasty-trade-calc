import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from slib import *
d=frame(); G=load(); F=inputs(d); D=G[G.season<=2021].copy().reset_index(drop=True)
print('dev rows',len(D),D.season.value_counts().sort_index().to_dict())
grid=np.arange(0,1.001,.05)
def W(tr,te):
    o=pd.Series(0.0,index=te.index)
    for p in POS:
        t=tr[tr.position==p]; e=[((t.sl+w*t.gap-t.ppr)**2).mean() for w in grid]; w=grid[int(np.argmin(e))]; m=te.position==p; o[m]=te.sl[m]+w*te.gap[m]
    return o
def L(tr,te):
    o=pd.Series(0.0,index=te.index)
    for p in POS:
        t=tr[tr.position==p]; m=te.position==p; A=np.c_[np.ones(len(t)),t.sl,t.gap]; b=np.linalg.lstsq(A,t.ppr,rcond=None)[0]; o[m]=np.c_[np.ones(m.sum()),te.sl[m],te.gap[m]]@b
    return o
FE=['sl','oursf','gap','has_ours']+LINE+F
def ridge(tr,te,a=300.0,perpos=True,feats=FE):
    o=pd.Series(0.0,index=te.index)
    for p in POS:
        t=tr[tr.position==p]; m=te.position==p; r=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=a)); ff=[c for c in feats if t[c].notna().any() and t[c].nunique()>1]; r.fit(t[ff],t.ppr-t.base); o[m]=te.base[m]+r.predict(te.loc[m,ff])
    return o
def hgb(tr,te,depth=3,lr=.03,it=150,leaf=200,l2=50.,perpos=False,feats=FE):
    f=feats+['isQB','isRB','isWR']; mk=lambda: HistGradientBoostingRegressor(max_depth=depth,learning_rate=lr,max_iter=it,min_samples_leaf=leaf,l2_regularization=l2,random_state=42)
    if not perpos: h=mk().fit(tr[f],tr.ppr-tr.base); return te.base+h.predict(te[f])
    o=pd.Series(0.0,index=te.index)
    for p in POS:
        t=tr[tr.position==p]; m=te.position==p; ff=[c for c in feats if t[c].notna().any() and t[c].nunique()>1]; o[m]=te.base[m]+mk().fit(t[ff],t.ppr-t.base).predict(te.loc[m,ff])
    return o
R=[]
for S in range(2018,2022):
    tr,te=D[D.season!=S].copy(),D[D.season==S].copy(); te['W']=W(tr,te); tr['base']=W(tr,tr); te['base']=te.W
    te['L']=L(tr,te); te['ridge300']=ridge(tr,te); te['ridge3000']=ridge(tr,te,3000.); te['hgb']=hgb(tr,te); te['hgb_pp']=hgb(tr,te,perpos=True); te['hgb_big']=hgb(tr,te,depth=4,it=300,leaf=100); te['hgb_small']=hgb(tr,te,depth=2,it=150)
    te['avg']=(te.ridge3000+te.hgb)/2; R.append(te)
R=pd.concat(R); R['base2']=R.W; rep(R,['inc','sl','W','L','ridge300','ridge3000','hgb','hgb_pp','hgb_big','hgb_small','avg'])
for c in ['W','L','hgb','avg']: a,b,n,la,lb=ss(R,c,'inc'); print(c,'start/sit %.4f vs inc %.4f on %d pairs, points lost %.3f vs %.3f'%(a,b,n,la,lb))
R.to_pickle((LAB+'/dev1.pkl'))
