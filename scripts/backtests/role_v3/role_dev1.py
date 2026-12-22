import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from sklearn.linear_model import Ridge; from sklearn.ensemble import HistGradientBoostingRegressor
A=pd.read_pickle((LAB+'/role_new.pkl')); A=A[(A.nf>=1)].copy(); DEV=range(2013,2020)
IN=['snpp','rsh','tsh','aysh','ppr']; RAW=[f'{c}_{h}' for c in IN for h in ('4','s')]
def feats(A,k=4.0):
    A=A.copy(); s=k/(A.n+k)          # how thin his season still is: 0.8 after 1 game, 0.5 after 4, 0.2 after 16
    A['thin']=s; A['has_py']=(A.py_g.fillna(0)>=4).astype(float); py=A.py_ppg.where(A.py_g>=4)
    A['lp']=np.log(A['pick']); A['young']=(A.yr<=3).astype(float)
    # prior: last season's points a game; players without one start from a line on draft slot (fit below as separate terms)
    A['py0']=py.fillna(0); A['py_t']=A.py0*s; A['nopy']=1-A.has_py; A['nopy_t']=A.nopy*s; A['lp_y']=A.lp*A.young; A['lp_yt']=A.lp_y*s; A['lp_n']=A.lp*A.nopy; A['lp_nt']=A.lp_n*s; A['young_t']=A.young*s
    A['pyx0']=A.py_xfp.where(A.py_g>=4).fillna(0); A['pyx_t']=A.pyx0*s
    for c in RAW: A[c+'_t']=A[c]*s
    A['snpp_d']=A.snpp_2-A.snpp_s; A['tsh_d']=A.tsh_2-A.tsh_s; A['rsh_d']=A.rsh_2-A.rsh_s
    return A
SETS={'refit 2 inputs':['v4','vs'],'raw 10':RAW,'raw + thin':RAW+['thin']+[c+'_t' for c in RAW],
 'raw + last season':RAW+['py0','has_py'],'raw + last season x thin':RAW+['thin','py0','py_t','nopy','nopy_t'],
 'v + last season x thin':['v4','vs','thin','py0','py_t','nopy','nopy_t'],
 '... + draft slot':RAW+['thin','py0','py_t','nopy','nopy_t','young','young_t','lp_y','lp_yt','lp_n','lp_nt'],
 '... + slot + thin inputs':RAW+['thin','py0','py_t','nopy','nopy_t','young','young_t','lp_y','lp_yt','lp_n','lp_nt']+[c+'_t' for c in RAW],
 '... + trend':RAW+['thin','py0','py_t','nopy','nopy_t','young','young_t','lp_y','lp_yt','lp_n','lp_nt','snpp_d','tsh_d','rsh_d'],
 '... + xFP':RAW+['thin','py0','py_t','nopy','nopy_t','young','young_t','lp_y','lp_yt','lp_n','lp_nt','xfp_4','xfp_s','pyx0','pyx_t']}
def rfit(tr,te,cs,a=30.0):
    X0,X1=tr[cs].values.astype(float),te[cs].values.astype(float); w=tr.nf.values; mu=np.average(X0,axis=0,weights=w); sd=np.sqrt(np.average((X0-mu)**2,axis=0,weights=w))+1e-9
    return np.clip(Ridge(alpha=a).fit((X0-mu)/sd,tr.nxt,sample_weight=w).predict((X1-mu)/sd),0,None)
def hfit(tr,te,cs): return np.clip(HistGradientBoostingRegressor(max_depth=4,learning_rate=.04,max_iter=200,min_samples_leaf=150,l2_regularization=20,random_state=1).fit(tr[cs],tr.nxt,sample_weight=tr.nf).predict(te[cs]),0,None)
def score(D,cols,base='live'):
    from scipy.stats import spearmanr
    print(f"{'':28s}"+''.join(f"{p:>28s}" for p in ('RB','WR','TE'))); print(f"{'':28s}"+"   dMSE    miss   bias  rank "*3)
    for c in cols:
        o=f'{c:28s}'
        for p in ('RB','WR','TE'):
            g=D[D.position==p]; w=g.nf; e=g[c]-g.nxt; b=g[base]-g.nxt; o+=f" {np.average(e**2-b**2,weights=w):+7.3f} {np.average(np.abs(e),weights=w):6.3f} {np.average(e,weights=w):+6.2f} {spearmanr(g[c],g.nxt)[0]:.3f}"
        print(o)
if __name__=='__main__':
    A=feats(A); D=A[A.season.isin(DEV)]; R=[]
    for S in DEV:
        for p in ('RB','WR','TE'):
            tr,te=D[(D.season!=S)&(D.position==p)],D[(D.season==S)&(D.position==p)].copy()
            for n,cs in SETS.items(): te[n]=rfit(tr,te,cs)
            full=SETS['... + slot + thin inputs']+['n','py_snp','yr']; te['boosting']=hfit(tr,te,full); te['ridge+boost']=(te['... + draft slot']+te.boosting)/2; R.append(te)
    R=pd.concat(R); R.to_pickle((LAB+'/role_dev1.pkl')); C=['live']+list(SETS)+['boosting','ridge+boost']
    print('development 2013-2019, each season held out, every forecast from his first game;',len(R),'forecasts'); score(R,C); print('\nafter 1-3 games'); score(R[R.n<=3],C); print('\nafter 4-8'); score(R[R.n.between(4,8)],['live','refit 2 inputs','raw 10','v + last season x thin','... + draft slot','ridge+boost']); print('\nafter 9+'); score(R[R.n>=9],['live','refit 2 inputs','raw 10','v + last season x thin','... + draft slot','ridge+boost'])
