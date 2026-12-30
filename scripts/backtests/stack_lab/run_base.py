"""Step 0: ours, walk-forward by season, by the live recipe. Must print the recorded miss (4.7005 on 2022-2026 Week 14, 25,131 rows) before anything new is tried."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys,time; sys.path[:0]=[_HERE]
from plib import *
d=frame(); T=d['train'].copy(); T=T.loc[:,~T.columns.duplicated()]
res=[]
for S in range(2016,2027):
    t0=time.time(); tr,te=T[T.season<S],T[T.season==S]
    p=predict_ppr(tr,te,d); res.append(te[['player_id','season','week','position','team','opp','ppr']].assign(proj=p)); print(S,len(te),round(np.abs(p-te.ppr).mean(),4),round(time.time()-t0),flush=True)
R=pd.concat(res); R.to_pickle((LAB+'/base_oof.pkl'))
X=R[R.season.between(2022,2026)]
print('2022-2026 MAE',round(np.abs(X.proj-X.ppr).mean(),4),X.groupby('position').apply(lambda g:round(np.abs(g.proj-g.ppr).mean(),4)).to_dict(), 'n',len(X))
X=X[~((X.season==2026)&(X.week>14))]; print('through 2026 W14',round(np.abs(X.proj-X.ppr).mean(),4),X.groupby('position').apply(lambda g:round(np.abs(g.proj-g.ppr).mean(),4)).to_dict(),'n',len(X))
