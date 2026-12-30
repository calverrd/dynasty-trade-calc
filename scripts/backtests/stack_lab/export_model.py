#!/usr/bin/env python3
"""Writes scripts/proj/mix_model.json: form E+ (PLAN.md), trained on 2018-2025, the model 2026 was checked with. Then reads it back through
scripts/proj/mix.py and compares with scikit-learn on every 2026 row. usage: python3 export_model.py REPO"""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, json, hashlib, os; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from mixlib import *
REPO=sys.argv[1]; sys.path.insert(0,os.path.join(REPO,'scripts/proj')); import mix
WE=0.35; d=frame(); F=inputs(d); G=pd.read_pickle((LAB+'/g3.pkl')); FE=['sl','oursf','gap','has_ours']+LINE+F+['ep','epgap','ecr_sd']; FH=FE+['isQB','isRB','isWR']
LAST=2025; tr,te=G[G.season<=LAST].copy(),G[G.season==LAST+1].copy(); tc=tr[tr.season>=2020]; C={}
for p in POS:
    t=tc[(tc.position==p)&tc.ecr.notna()]; A=basis(t.ecr); b=np.linalg.solve(A.T@A+1e-3*len(t)*np.diag([0,1e-3,1e-3,1e-3]),A.T@t.ppr); C[p]=[float(x) for x in b]
for x in (tr,te): x['ep']=curve(tc,x); x['E']=(x.inc+WE*(x.ep-x.inc)).fillna(x.inc); x['epgap']=x.ep-x.sl; x['base']=x.E
R={}
for p in POS:
    t=tr[tr.position==p]; ff=[c for c in FE if t[c].notna().any() and t[c].nunique()>1]; r=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=3000.)).fit(t[ff],t.ppr-t.base)
    R[p]=dict(f=ff,med=[float(v) for v in r[0].statistics_],mu=[float(v) for v in r[1].mean_],sd=[float(v) for v in r[1].scale_],b=[float(v) for v in r[2].coef_],b0=float(r[2].intercept_))
h=HistGradientBoostingRegressor(max_depth=3,learning_rate=.03,max_iter=150,min_samples_leaf=200,l2_regularization=50.,random_state=42).fit(tr[FH],tr.ppr-tr.base); TR=[]
for it in h._predictors:
    n=it[0].nodes; leaf=n['is_leaf'].astype(bool); TR.append([[int(-1 if l else f) for l,f in zip(leaf,n['feature_idx'])],[float(0 if l else v) for l,v in zip(leaf,n['num_threshold'])],[int(v) for v in n['missing_go_to_left']],[int(v) for v in n['left']],[int(v) for v in n['right']],[float(v if l else 0) for l,v in zip(leaf,n['value'])]])
r6=lambda o: [r6(x) for x in o] if isinstance(o,list) else (float(f'{o:.7g}') if isinstance(o,float) else o)
M=dict(what="scripts/proj/mix.py: the shown projection. Written by scripts/backtests/stack_lab/export_model.py; don't edit by hand.",form='E+ (PLAN.md freeze, Dec 22 2026)',trained=[2018,LAST],rows=len(tr),consensus_from=2020,we=WE,features=FH,curve={p:r6(v) for p,v in C.items()},ridge={p:{k:r6(v) for k,v in x.items()} for p,x in R.items()},trees_base=float(np.ravel(h._baseline_prediction)[0]),trees=[[t[0],t[1],t[2],t[3],t[4],r6(t[5])] for t in TR])   # cut points at full precision: rounding them flips exact ties
f=os.path.join(REPO,'scripts/proj/mix_model.json'); json.dump(M,open(f,'w'),separators=(',',':')); print(f,os.path.getsize(f)//1024,'KB sha256',hashlib.sha256(open(f,'rb').read()).hexdigest()[:16],'trees',len(TR))
# parity with scikit-learn on 2026
m=mix.load_model(f); lin=pd.Series(0.,index=te.index)
for p in POS:
    t=tr[tr.position==p]; k=te.position==p; ff=R[p]['f']; lin[k]=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=3000.)).fit(t[ff],t.ppr-t.base).predict(te.loc[k,ff])
ref=(lin+h.predict(te[FH]))/2; mine=mix.correction(m,te); print('correction, module vs scikit-learn on',len(te),'rows of 2026: largest gap',float(np.abs(ref.values-mine).max()))
Z=pd.read_pickle((LAB+'/nocons.pkl')); Z=Z[Z.season==2026]; print('shown vs the scored E+ on 2026: largest gap',float(np.abs((te.E.values+mine)-Z['E+'].values).max()))
if '--debug' in sys.argv:
    X=te.reindex(columns=m['features']).apply(pd.to_numeric,errors='coerce').to_numpy(float); a=mix._trees(m,X); b=h.predict(te[FH]); print('trees gap',np.abs(a-b).max(),'rows over 1e-4',int((np.abs(a-b)>1e-4).sum()))
    l2=mix.correction(m,te)*2-a; print('ridge gap',np.abs(l2-lin.values).max())
    i=int(np.argmax(np.abs(a-b))); print('row',te.iloc[i][['season','week','position','sid','sl']].to_dict()); print('predict raw via loop on unrounded:')
    M2=dict(m); M2['trees']=TR; M2['trees_base']=float(np.ravel(h._baseline_prediction)[0]); print('unrounded trees gap',np.abs(mix._trees(M2,X)-b).max())
