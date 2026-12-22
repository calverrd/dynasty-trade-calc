import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from mixlib import *
d=frame(); F=inputs(d); G=pd.read_pickle((LAB+'/g3.pkl')).merge(pd.read_pickle((LAB+'/ours2.pkl')),on=['player_id','season','week'],how='left')
WE=0.35
# player's history of beating Sleeper's number (as-of, across seasons, last ~6 games weighted), and the position's running miss this season
G=G.sort_values(['player_id','season','week']).reset_index(drop=True); G['r0']=G.ppr-G.sl
G['res_ew']=G.groupby('player_id').r0.transform(lambda x:x.shift(1).ewm(halflife=6,min_periods=1).mean()); G['res_n']=G.groupby('player_id').cumcount().clip(upper=20); G['res_sh']=(G.res_ew*G.res_n/(G.res_n+6)).fillna(0)
wk=G.groupby(['season','position','week']).r0.agg(['sum','count']).reset_index().sort_values('week'); wk['cs']=wk.groupby(['season','position'])['sum'].transform(lambda x:x.shift(1).cumsum()); wk['cn']=wk.groupby(['season','position'])['count'].transform(lambda x:x.shift(1).cumsum()); wk['posbias']=(wk.cs/(wk.cn+300)).fillna(0)
G=G.merge(wk[['season','position','week','posbias']],on=['season','position','week'],how='left')
G['ours2f']=np.where(G.inpool,G.ours2,G.sl); G['gap2']=G.ours2f-G.sl
D=G[G.season<=2021].copy().reset_index(drop=True)
FE=['sl','oursf','gap','has_ours']+LINE+F+['ep','epgap','ecr_sd']
def fr(tr,te,f,a):
    o=pd.Series(0.0,index=te.index)
    for p in POS:
        t=tr[tr.position==p]; m=te.position==p; ff=[c for c in f if t[c].notna().any() and t[c].nunique()>1]; r=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=a)); r.fit(t[ff],t.ppr-t.base); o[m]=r.predict(te.loc[m,ff])
    return o
def fh(tr,te,f,**k):
    f=f+['isQB','isRB','isWR']; q=dict(max_depth=3,learning_rate=.03,max_iter=150,min_samples_leaf=200,l2_regularization=50.,random_state=42); q.update(k); h=HistGradientBoostingRegressor(**q).fit(tr[f],tr.ppr-tr.base); return pd.Series(h.predict(te[f]),index=te.index)
R=[]
for S in range(2018,2022):
    tr,te=D[D.season!=S].copy(),D[D.season==S].copy(); tc=tr[tr.season>=2020]
    for x in (tr,te):
        x['ep']=curve(tc,x); x['E']=(x.inc+WE*(x.ep-x.inc)).fillna(x.inc); x['epgap']=x.ep-x.sl
        x['inc2']=x.sl+x.w*x.gap2; x['E2']=(x.inc2+WE*(x.ep-x.inc2)).fillna(x.inc2)
    def step(base,f):
        tr['base']=tr[base]; te['base']=te[base]; return te[base]+(fr(tr,te,f,3000.)+fh(tr,te,f))/2
    te['E+']=step('E',FE); f2=[{'oursf':'ours2f','gap':'gap2'}.get(c,c) for c in FE]
    te['E2+']=step('E2',f2); te['E+both']=step('E2',FE+['ours2f','gap2']); te['E+res']=step('E',FE+['res_sh','res_n']); te['E+pb']=step('E',FE+['posbias']); te['E+all']=step('E2',f2+['res_sh','res_n','posbias']); R.append(te)
R=pd.concat(R); rep(R,['inc','inc2','E','E2','E+','E2+','E+both','E+res','E+pb','E+all']); print('\nagainst E+'); rep(R,['E2+','E+both','E+res','E+pb','E+all'],base='E+')
